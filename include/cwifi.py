"""
The Wi-Fi of the borne in the wizard (include/cscreen.py wizard_step 'wifi') : the network it is
on now (the one chosen in Raspberry Pi Imager at the first start), kept, or another one chosen
in the list of the networks around (the borne moved), its password typed on the screen (shown
as dots, an eye to read it). The connection made by scripts/raspydarts_wifi.py --add (as root,
the password on its standard input) : refused, the one before is kept
"""

import json
import os
import re
import subprocess
import sys
import threading
import time

import pygame

from include import cpaths, cshapes
from include import cwizard

SCRIPT = os.path.join(cpaths.ROOT_DIR, 'scripts', 'raspydarts_wifi.py')
# The country of the Wi-Fi (its channels) from the language of the game, when none is set yet
COUNTRIES = {'fr': 'FR', 'en': 'GB', 'de': 'DE', 'es': 'ES', 'it': 'IT', 'nl': 'NL'}
HIDDEN = '\0hidden'
RESCAN = '\0rescan'
TEXT = (245, 247, 250)
DIM = (185, 188, 196)
PANEL = (36, 38, 44)


def nmcli(*args, timeout=20, root=False):
    '''
    nmcli, its lines (terse) ; absent or failed : []. root : as root (a search of the networks :
    refused by NetworkManager to a program out of the session of the screen)
    '''
    command = ['sudo', '-n', 'env', 'LC_ALL=C', 'nmcli', *args] if root else ['nmcli', *args]
    try:
        # (in English : yes / no, the states, whatever the language of the system)
        answer = subprocess.run(command, check=False, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                timeout=timeout, env=dict(os.environ, LC_ALL='C'))
    except (OSError, subprocess.TimeoutExpired):
        return []
    if answer.returncode != 0:
        return []
    return answer.stdout.decode('utf-8', errors='replace').splitlines()


def fields(line):
    '''
    The fields of a terse line of nmcli (: separates them, \\: and \\\\ inside a value)
    '''
    return [re.sub(r'\\(.)', r'\1', field) for field in re.split(r'(?<!\\):', line)]


FOUND = []


def device():
    '''
    The Wi-Fi of this borne managed by NetworkManager (wlan0), else None ; once found, kept (nmcli :
    0,3 s on a Pi 3 at each opening of Paramétrage du jeu)
    '''
    if not FOUND:
        FOUND.extend(values[0] for values in map(fields, nmcli('-t', '-f', 'DEVICE,TYPE', 'device'))
                     if len(values) >= 2 and values[1] == 'wifi')
    return FOUND[0] if FOUND else None


def state():
    '''
    Where the borne is now : {'ssid' : the network it is on (or the one set for it, not reached),
    'connected' : True when it is on it, 'cable' : True when a cable links it}
    '''
    found = {'ssid': None, 'connected': False, 'cable': False}
    for values in map(fields, nmcli('-t', '-f', 'DEVICE,TYPE,STATE,CONNECTION', 'device')):
        if len(values) < 4:
            continue
        if values[1] == 'ethernet' and values[2] == 'connected':
            found['cable'] = True
    # (the networks seen last : without --rescan no, nmcli searches them again when its list is
    # older than 30 s, 4 s on a Pi 3)
    for values in map(fields, nmcli('-t', '-f', 'ACTIVE,SSID', 'device', 'wifi', 'list', '--rescan', 'no')):
        if len(values) >= 2 and values[0] == 'yes' and values[1]:
            found['ssid'], found['connected'] = values[1], True
            return found
    # Not on it : the network set (Raspberry Pi Imager, a former choice), the most wanted
    best = None
    for values in map(fields, nmcli('-t', '-f', 'NAME,TYPE,AUTOCONNECT-PRIORITY', 'connection', 'show')):
        if len(values) >= 3 and values[1] == '802-11-wireless':
            priority = int(values[2]) if values[2].lstrip('-').isdigit() else 0
            if best is None or priority > best[0]:
                best = (priority, values[0])
    if best is not None:
        ssid = nmcli('-g', '802-11-wireless.ssid', 'connection', 'show', best[1])
        found['ssid'] = ssid[0] if ssid and ssid[0] else best[1]
    return found


def networks(rescan):
    '''
    The networks around, the strongest first, each once : [(ssid, signal 0-100, secured, in use)]
    '''
    seen = {}
    asked = ('-t', '-f', 'IN-USE,SSID,SIGNAL,SECURITY', 'device', 'wifi', 'list', '--rescan')
    # (a search refused, by its rights : the networks seen last)
    lines = (rescan and nmcli(*asked, 'yes', timeout=40, root=True)) or nmcli(*asked, 'no')
    for values in map(fields, lines):
        if len(values) < 4 or not values[1]:
            continue
        ssid = values[1]
        signal = int(values[2]) if values[2].isdigit() else 0
        secured = values[3].strip() not in ('', '--')
        used = values[0].strip() == '*'
        if ssid not in seen or signal > seen[ssid][1]:
            seen[ssid] = (ssid, signal, secured, used or (ssid in seen and seen[ssid][3]))
    return sorted(seen.values(), key=lambda network: -network[1])


class Connection:
    '''
    The connection to a network (as root : scripts/raspydarts_wifi.py --add, the password on its
    standard input) ; cancel() : stopped (sudo passes the signal on to the script, which puts
    the network before back). run() : ok, auth (the password refused), cancel or fail
    '''

    def __init__(self, ssid, psk, hidden, country):
        self.order = json.dumps({'ssid': ssid, 'psk': psk, 'hidden': hidden, 'country': country})
        self.process = None
        self.cancelled = False

    def run(self):
        try:
            self.process = subprocess.Popen(['sudo', '-n', sys.executable or 'python3', SCRIPT, '--add'],
                                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            if self.cancelled:
                self.process.terminate()
            out, _err = self.process.communicate(self.order.encode('utf-8'), timeout=90)
        except (OSError, subprocess.TimeoutExpired):
            return 'fail'
        said = out.decode('utf-8', errors='replace').split()
        return said[-1] if said and said[-1] in ('ok', 'auth', 'cancel', 'fail') else 'fail'

    def cancel(self):
        self.cancelled = True
        if self.process is not None and self.process.poll() is None:
            try:
                self.process.terminate()
            except OSError:
                pass


# ---------------------------------------------------------------------------- the screens
def step(screen):
    '''
    The step of the wizard : 'next' or cwizard.BACK
    '''
    translate = screen.lang.translate
    now = state()
    while True:
        if now['ssid'] and now['connected']:
            question = translate('wifi-connected').replace('{ssid}', now['ssid'])
            choices = [('keep', 'wifi-keep', None), ('other', 'wifi-other', None)]
        elif now['ssid']:
            question = translate('wifi-not-reached').replace('{ssid}', now['ssid'])
            choices = [('other', 'wifi-other', None), ('keep', 'wifi-keep', None)]
        else:
            question = translate('wifi-cable' if now['cable'] else 'wifi-none')
            choices = [('other', 'wifi-choose', None), ('keep', 'wifi-without', None)]
        answer = cwizard.ask(screen, 'wifi-title', question, choices)
        if answer == cwizard.BACK:
            return cwizard.BACK
        if answer == 'keep':
            screen.logs.info(f"Wizard : Wi-Fi kept ({now['ssid'] or 'none'}, {'connected' if now['connected'] else 'not connected'})")
            return 'next'
        if choose(screen):
            return 'next'
        now = state()


def wait_screen(screen, text, work, cancel=None):
    '''
    work() done meanwhile (a search, a connection), the text shown with dots which move : its
    result. cancel : an Annuler button (touched, Enter, Escape) which calls it ; the wait goes
    on until work() ends (the network before put back)
    '''
    from include import cscreen    # pylint: disable=import-outside-toplevel
    result = {}
    thread = threading.Thread(target=lambda: result.update(value=work()), daemon=True)
    thread.start()
    base = min(screen.res_x, screen.res_y)
    font = screen.font(screen.defaultfontpath, int(base * 0.05))
    dots = 0
    stopping = False
    while thread.is_alive():
        screen.display_background()
        screen.menu_header(screen.lang.translate('wifi-title'))
        shown = screen.lang.translate('wifi-cancelling') if stopping else text
        size, lines = cwizard.wrap(screen, shown, int(base * 0.05), int(screen.res_x * 0.86))
        y = int(screen.res_y * 0.4)
        for line in lines:
            rendered = size.render(line, True, TEXT)
            screen.screen.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, y)))
            y += size.get_linesize()
        rendered = font.render('•' * (dots % 4 + 1), True, cwizard.color(screen, 'menu-selected', (112, 156, 118)))
        screen.screen.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, y + int(base * 0.03))))
        button = None
        if cancel is not None and not stopping:
            button = cwizard.back_button(screen, focused=True, label='wifi-cancel')
        screen.update_screen()
        dots += 1
        if button is None:
            pygame.event.pump()
            thread.join(0.4)
            continue
        key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click'], timeout=400)
        if (isinstance(key, tuple) and button.collidepoint(key)) or key in cscreen.ESCAPE_KEYS + cscreen.ENTER_KEYS + ['space']:
            stopping = True
            cancel()
    return result.get('value')


def country_of(screen):
    language = str(screen.config.get_value('SectionGlobals', 'locale', False) or 'fr')[:2]
    return COUNTRIES.get(language, 'FR')


def choose(screen):
    '''
    The list of the networks around : one chosen, its password typed, joined : True ; Retour : False
    '''
    translate = screen.lang.translate
    found = wait_screen(screen, translate('wifi-searching'), lambda: networks(True))
    selected, first = 0, 0
    while True:
        rows = [(network[0], network) for network in found] + [(HIDDEN, None)]
        selected = selected if selected in (cwizard.BACK, RESCAN) or selected < len(rows) else 0
        zones, first, back_rect, rescan_rect = draw_list(screen, rows, selected, first)
        key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'resize', 'wheel'])
        from include import cscreen    # pylint: disable=import-outside-toplevel
        if key in ('wheel-up', 'wheel-down'):
            key = cscreen.UP_KEYS[0] if key == 'wheel-up' else cscreen.DOWN_KEYS[0]
        if isinstance(key, tuple):
            if back_rect.collidepoint(key):
                return False
            if rescan_rect.collidepoint(key):
                selected, key = RESCAN, 'enter'
            else:
                hit = next((index for index, rect in zones.items() if rect.collidepoint(key)), None)
                if hit is None:
                    continue
                selected, key = hit, 'enter'
        if key in cscreen.ESCAPE_KEYS:
            return False
        if key in cscreen.ENTER_KEYS or key == 'space':
            if selected == cwizard.BACK:
                return False
            if selected == RESCAN:
                found = wait_screen(screen, translate('wifi-searching'), lambda: networks(True))
                selected, first = 0, 0
                continue
            ssid, network = rows[selected]
            if join(screen, None if ssid == HIDDEN else network):
                return True
            continue
        if key in cscreen.UP_KEYS + cscreen.DOWN_KEYS + cscreen.LEFT_KEYS + cscreen.RIGHT_KEYS:
            items = list(zones.items()) + [(cwizard.BACK, back_rect), (RESCAN, rescan_rect)]
            if isinstance(selected, int) and key in cscreen.UP_KEYS + cscreen.DOWN_KEYS:
                # (the list scrolls : the row before or after, even out of sight)
                move = -1 if key in cscreen.UP_KEYS else 1
                if 0 <= selected + move < len(rows):
                    selected += move
                    continue
            selected = screen.spatial_step(items, selected, key)


def join(screen, network):
    '''
    A network chosen (None : a hidden one, its name typed) : its password, the connection ;
    True when the borne is on it
    '''
    translate = screen.lang.translate
    if network is None:
        ssid = screen.input_value_item('string', '', 1, 32, text='wifi-hidden-name')
        if ssid in (False, 'escape') or not str(ssid).strip():
            return False
        ssid, secured, hidden = str(ssid), True, True
    else:
        ssid, _signal, secured, _used = network
        hidden = False
    psk = ''
    if secured:
        # (a hidden network : without a password when none is typed)
        title = translate('wifi-password').replace('{ssid}', ssid)
        psk = screen.input_value_item('string', '', 0 if hidden else 8, 63, text=title, hidden=True)
        if psk in (False, 'escape'):
            return False
    connection = Connection(ssid, psk, hidden, country_of(screen))
    answer = wait_screen(screen, translate('wifi-connecting').replace('{ssid}', ssid), connection.run, cancel=connection.cancel)
    screen.logs.info(f"Wizard : Wi-Fi « {ssid} » : {answer}")
    if answer == 'cancel':
        return False
    if answer == 'ok':
        screen.message([translate('wifi-joined').replace('{ssid}', ssid)], 2500, cwizard.color(screen, 'menu-ok', (90, 190, 110)),
                       'middle', 'big')
        return True
    text = translate('wifi-refused' if answer == 'auth' else 'wifi-failed').replace('{ssid}', ssid)
    screen.message([text], 4000, screen.colorset['menu-ko'], 'middle', 'big')
    return False


def signal_drawing(surface, rect, signal, color):
    '''
    Four bars, as many lit as the signal is strong
    '''
    lit = 1 + min(3, signal // 25)
    width = rect.w / 4
    for index in range(4):
        height = rect.h * (index + 1) / 4
        bar = pygame.Rect(int(rect.x + index * width + width * 0.15), int(rect.bottom - height), max(2, int(width * 0.7)), int(height))
        cshapes.rect(surface, color if index < lit else (80, 82, 90), bar, border_radius=2)


def lock_drawing(surface, rect, color):
    body = pygame.Rect(rect.x, rect.y + rect.h * 0.45, rect.w, rect.h * 0.55)
    cshapes.rect(surface, color, body, border_radius=3)
    cshapes.arc(surface, color, pygame.Rect(rect.x + rect.w * 0.18, rect.y, rect.w * 0.64, rect.h * 0.8), 0, 3.1416,
                    max(2, int(rect.w / 7)))


def draw_list(screen, rows, selected, first):
    '''
    The networks (their signal, a lock when secured, the one in use marked), Réseau masqué, Retour
    and Rechercher à nouveau ; the rows which fit from first (moved so the selected one is seen)
    '''
    translate = screen.lang.translate
    screen.display_background()
    screen.menu_header(translate('wifi-list-title'))
    accent = cwizard.color(screen, 'menu-selected', (112, 156, 118))
    top = int(screen.res_y * 0.15)
    gap = int(screen.res_y * 0.012)
    # (in portrait : from the height, the rows as easy to touch)
    height = int(max(min(screen.res_x, screen.res_y) * 0.085, screen.res_y * 0.055))
    fit = max(1, int((screen.res_y * 0.85 - top) / (height + gap)))
    if isinstance(selected, int):
        first = min(max(first, selected - fit + 1), selected)
    first = max(0, min(first, len(rows) - fit))
    width = int(screen.res_x * 0.86)
    left = (screen.res_x - width) // 2
    font = screen.font(screen.defaultfontpath, int(height * 0.42))
    zones = {}
    for place, index in enumerate(range(first, min(len(rows), first + fit))):
        ssid, network = rows[index]
        rect = pygame.Rect(left, top + place * (height + gap), width, height)
        zones[index] = rect
        cshapes.rect(screen.screen, PANEL, rect, border_radius=14)
        cshapes.rect(screen.screen, accent if index == selected else (90, 92, 100), rect, 6 if index == selected else 2,
                     border_radius=14)
        text_x = rect.x + int(height * 1.2)
        room = rect.right - int(height * 1.2) - text_x
        if network is None:
            label = translate('wifi-hidden')
            color = DIM
        else:
            label = ssid
            color = accent if network[3] else TEXT
            icon = pygame.Rect(rect.x + int(height * 0.3), rect.y + int(height * 0.25), int(height * 0.6), int(height * 0.5))
            signal_drawing(screen.screen, icon, network[1], color)
            if network[2]:
                lock = pygame.Rect(rect.right - int(height * 0.75), rect.y + int(height * 0.25), int(height * 0.4), int(height * 0.5))
                lock_drawing(screen.screen, lock, DIM)
        while label and font.size(label)[0] > room:
            label = label[:-2].rstrip() + '…' if len(label) > 2 else ''
        rendered = font.render(label, True, color)
        screen.screen.blit(rendered, rendered.get_rect(midleft=(text_x, rect.centery)))
    if len(rows) == 1:
        # (nothing found : said above Réseau masqué)
        rendered = font.render(translate('wifi-none-found'), True, DIM)
        screen.screen.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, top + height + 3 * gap)))
    back_rect = cwizard.back_button(screen, focused=selected == cwizard.BACK)
    rescan_rect = cwizard.next_button(screen, focused=selected == RESCAN, label='wifi-rescan')
    screen.update_screen()
    return zones, first, back_rect, rescan_rect
