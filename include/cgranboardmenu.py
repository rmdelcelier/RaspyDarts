"""
Paramètres > Cible Bluetooth : an electronic board by Bluetooth, read by raspydarts_granboard.py
(after the work of Pascal62110).

- A tab for each family of boards (include/cbluetoothboards.py) : each one keeps its board, one board
  only is read by the game.
- Its state at the top, then its use (the game started again with this board, or with the target of
  always).
- Its commands : the search of a board, a try of its hits, a try of its LEDs (greyed while they cannot
  be done).

Drawn as the other screens (Autodarts, Afficheur...) : the colours of the theme, their lines and
their buttons, everything in the middle.
"""

import subprocess
import threading
import time

import pygame

from include import cbganim
from include import cbluetoothboards
from include import cgranboardconfig
from include.cautodartsmenu import button

# The board read by the game (raspydarts_granboard.Inputs), None : the target of always
granboard_inputs = None

VALIDATE = ['escape', 'enter', 'space', 'PLAYERBUTTON', 'BACKUPBUTTON', 'single-click']
# Boards shown on a page of the search
PAGE = 4


def bluetooth_status():
    '''
    The Bluetooth of the Raspberry : True (on), False (off), None (unknown)
    '''
    try:
        result = subprocess.run(["bluetoothctl", "show"], capture_output=True, text=True, timeout=2, check=False)
        if result.returncode != 0:
            return None
        return "Powered: yes" in result.stdout
    except (OSError, subprocess.SubprocessError):
        return None


class Column:
    '''
    The lines of a screen in a column in the middle, between the title and the buttons of the
    bottom, whatever the shape of the screen : heights in lines
    '''

    def __init__(self, screen, lines, top=0.185):
        res_x, res_y = screen.res['x'], screen.res['y']
        self.screen = screen
        top, bottom = int(res_y * top), int(res_y * 0.875)
        self.line = int(min(res_x / 16, res_y / 16, (bottom - top) / lines))
        self.width = int(res_x * (0.56 if res_x > res_y else 0.86))
        self.left = (res_x - self.width) // 2
        self.next = top + (bottom - top - int(lines * self.line)) // 2

    def rect(self, height=1.0, gap=0.25):
        '''
        The rectangle of the next line
        '''
        rect = pygame.Rect(self.left, self.next, self.width, int(height * self.line))
        self.next += int((height + gap) * self.line)
        return rect

    def text(self, text, color, height=0.9, gap=0.2):
        rect = self.rect(height, gap)
        self.screen.blit_text(str(text), rect.x, rect.y, rect.width, rect.height, color)

    def skip(self, height):
        self.next += int(height * self.line)


def from_board(key):
    '''
    An input of the board : a hit (s20 : the inner single) or its button
    '''
    key = str(key)
    return key in ('SB', 'DB', 'BTN_NEXTPLAYER') or (key[:1] in ('S', 's', 'D', 'T') and key[1:].isdigit())


def ask(screen, zones, selected, timeout, tried=False):
    '''
    The next input on these zones : (the selection, 'escape', 'enter' or None). tried : the
    board is being tried, its hits do not move nor validate as in the menus
    '''
    from include.cscreen import DOWN_KEYS, ENTER_KEYS, ESCAPE_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS    # pylint: disable=import-outside-toplevel
    key = screen.rpi.listen_inputs(['arrows', 'fx'], VALIDATE, timeout=timeout)
    if key is False or (tried and from_board(key)):
        return selected, None
    clicked = screen.is_clicked(zones, key)
    if clicked is not False and clicked is not None:
        return clicked, 'enter'
    if key in ESCAPE_KEYS or key == 'escape':
        return selected, 'escape'
    if key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
        return screen.spatial_step(list(zones.items()), selected, key), None
    if key in ENTER_KEYS + ['space']:
        return selected, 'enter'
    return selected, None


def connection(screen):
    '''
    The state of the board : its text, its colour
    '''
    state = getattr(granboard_inputs, '_gb_connection', 'disconnected')
    text = screen.lang.translate('granboard-state') + ' : ' + screen.lang.translate('granboard-' + state)
    tag = {'connected': 'menu-ok', 'connecting': 'menu-warning'}.get(state, 'menu-ko')
    return text, screen.colorset.get(tag) or screen.colorset['menu-ko']


@cbganim.moving
def granboard_menu(screen):
    '''
    The screen of the Bluetooth boards. 'restart' : the board read changed, the game must start again
    '''
    from include import cmenueditor    # pylint: disable=import-outside-toplevel
    tr = screen.lang.translate
    families = list(cbluetoothboards.FAMILIES.values())
    # The zones of the tabs : F-1, F0 (Screen.display_page_tabs), the one of the board used first
    tab_ids = tuple(range(1 - len(families), 1))
    tabs = {f'F{ident}': family for ident, family in zip(tab_ids, families)}
    used = cgranboardconfig.family()
    family = used
    selected = 'mode'
    checked = None
    bluetooth = None
    while True:
        if checked is None or time.monotonic() - checked > 5:
            bluetooth = bluetooth_status()
            checked = time.monotonic()
        active = granboard_inputs is not None and family is used
        connected = active and granboard_inputs._gb_connection == 'connected'
        address = cgranboardconfig.address(family.code)
        warning = screen.colorset.get('menu-warning') or screen.colorset['menu-ko']

        screen.display_background()
        white = screen.text_on_background()
        screen.menu_header(tr('granboard'))
        zones = {}
        shown = next(ident for ident in tab_ids if tabs[f'F{ident}'] is family)
        screen.display_page_tabs([entry.tab for entry in families], tab_ids,
                                 int(selected[1:]) if selected in tabs else None, shown, zones, [])
        commands = [('search', 'granboard-search', not active), ('hits', 'granboard-test-hits', connected)]
        if family.leds:
            commands.append(('leds', 'granboard-test-leds', connected))
        about = tr(f'bluetooth-about-{family.code}') if family.open_search else None
        column = Column(screen, 4.65 + 1.3 * len(commands) + (1.1 if active else 0) + (1.1 if about else 0), top=0.24)
        if about:
            column.text(about, warning)
        if active:
            column.text(*connection(screen))
        column.text(tr('granboard-address') + ' : ' + (address or tr('granboard-no-address')), white if address else warning)
        state = 'granboard-bluetooth-on' if bluetooth else 'granboard-unknown' if bluetooth is None else 'granboard-bluetooth-off'
        column.text(tr('granboard-bluetooth') + ' : ' + tr(state), white if bluetooth else warning)
        column.skip(0.5)
        rect = column.rect(1.05)
        cmenueditor.value_item(screen, rect, tr('granboard-mode'), tr('granboard-mode-on' if active else 'granboard-mode-off'),
                               selected == 'mode')
        zones['mode'] = tuple(rect)
        column.skip(0.5)
        # A greyed command cannot be chosen : never selected, its click ignored
        for name, text, usable in commands:
            rect = column.rect(1.05)
            button(screen, rect, tr(text), selected == name and usable, greyed=not usable)
            if usable:
                zones[name] = tuple(rect)
        zones['back'] = screen.display_button(selected == 'back', 'back', special='escape')
        screen.update_screen()
        if selected not in zones:
            # (the board lost while one of its tries was selected)
            selected = 'mode'
            continue

        selected, done = ask(screen, zones, selected, 1000)
        if done == 'escape' or (done and selected == 'back'):
            return None
        if selected in tabs:
            # Shown as soon as the selection is on it, as the tabs of Paramétrage du jeu
            family = tabs[selected]
            continue
        if not done:
            continue
        if selected == 'search':
            found = select_board(screen, family.code)
            checked = None
            if found:
                cgranboardconfig.remember(family.code, found)
                selected = 'mode'
                screen.message([tr('granboard-saved')], 2500, screen.colorset['menu-ok'], 'middle', 'big')
        elif selected == 'mode':
            if not active and not address:
                screen.message([tr('granboard-search-first')], 2500, screen.colorset['menu-ko'], 'middle', 'big')
                selected = 'search'
            elif screen.wait_validation('granboard-confirm-off' if active else 'granboard-confirm-on'):
                cgranboardconfig.use(None if active else family.code)
                return 'restart'
        elif selected == 'hits':
            test_impacts(screen)
        elif selected == 'leds':
            threading.Thread(target=granboard_inputs.send_round_led, daemon=True).start()
            screen.message([tr('granboard-led-sent')], 2000, None, 'middle', 'big')


@cbganim.moving
def select_board(screen, code):
    '''
    The search of the boards of a family around : the address of the one chosen, None : given up
    '''
    from include.cgranboardscan import scan    # pylint: disable=import-outside-toplevel
    from include.cscreen import ENTER_KEYS, ESCAPE_KEYS    # pylint: disable=import-outside-toplevel
    tr = screen.lang.translate
    family = cbluetoothboards.get(code)
    title = f"{tr('granboard')} : {family.tab}"
    while True:
        screen.display_background()
        white = screen.text_on_background()
        screen.menu_header(title, tr('granboard-search'))
        Column(screen, 1).text(tr('granboard-searching'), white, height=1.0)
        # Retour while it searches (Échap too) : a wrong choice not waited for
        back = {'back': screen.display_button(True, 'back', special='escape')}
        screen.update_screen()

        def given_up():
            key = screen.rpi.listen_inputs(['arrows', 'fx'], VALIDATE, timeout=100)
            if key is False or from_board(key):
                return False
            return key in ('escape', 'enter', 'space') or key in ESCAPE_KEYS + ENTER_KEYS or screen.is_clicked(back, key) == 'back'

        error = False
        try:
            around = scan(10, given_up)
        except Exception as problem:    # pylint: disable=broad-except
            screen.logs.error(f"Bluetooth board : search failed ({problem})")
            around = []
            error = True
        if around is None:
            screen.logs.info("Bluetooth board : search given up")
            return None
        screen.logs.info(f"Bluetooth board : found around {', '.join(sorted(device['name'] for device in around)) or 'nothing'}")
        devices = [device for device in around if family.is_mine(device['name'])]
        # The other devices around, shown if asked : a board of the family whose name is not known yet
        others = family.open_search and len(around) > len(devices)
        # What was touched during the search : not for the answers
        pygame.event.clear()

        page = 0
        selected = 0 if devices else 'again'
        while True:
            screen.display_background()
            white = screen.text_on_background()
            screen.menu_header(title, tr('granboard-choose' if devices else 'granboard-search'))
            shown = devices[page * PAGE:(page + 1) * PAGE]
            entries = [(index, f"{device['name']} - {device['address']}") for index, device in enumerate(shown)]
            if len(devices) > PAGE:
                entries.append(('next', tr('granboard-next-page')))
            if others:
                entries.append(('all', tr('bluetooth-all')))
            entries.append(('again', tr('granboard-again')))
            column = Column(screen, 1.3 * len(entries) + (0 if devices else 1.5))
            if not devices:
                column.text(tr('granboard-error' if error else 'granboard-none'),
                            screen.colorset['menu-ko'] if error else white, height=1.0, gap=0.5)
            zones = {}
            for name, label in entries:
                rect = column.rect(1.05)
                button(screen, rect, label, selected == name)
                zones[name] = tuple(rect)
            zones['back'] = screen.display_button(selected == 'back', 'back', special='escape')
            screen.update_screen()

            selected, done = ask(screen, zones, selected, 5000)
            if done == 'escape' or (done and selected == 'back'):
                return None
            if not done:
                continue
            if selected == 'again':
                break
            if selected == 'all':
                devices, others, page, selected = around, False, 0, 0
                continue
            if selected == 'next':
                page = (page + 1) % ((len(devices) + PAGE - 1) // PAGE)
                continue
            return shown[selected]['address']


def test_impacts(screen):
    '''
    Tester les impacts : the last hit read in big, its points, the red button, those before,
    until Retour
    '''
    inputs = granboard_inputs
    if inputs is None:
        return
    tr = screen.lang.translate
    family = cgranboardconfig.family()
    selected = 'back'

    def reset():
        with inputs.lock:
            inputs.test_history.clear()
            inputs.test_count = 0
            inputs.test_button_count = 0
            inputs.last_raw = ''

    reset()
    while True:
        with inputs.lock:
            history = list(inputs.test_history)
            count = inputs.test_count
            button_count = inputs.test_button_count
        hit = history[-1] if history else '---'
        label, points = hit, {'SB': 25, 'DB': 50}.get(hit, 0)
        if hit == 'BTN_NEXTPLAYER':
            label = tr('granboard-button')
        elif hit[1:].isdigit():
            points = int(hit[1:]) * {'S': 1, 's': 1, 'D': 2, 'T': 3}.get(hit[0], 0)
            if hit[0] == 's':
                label = f"{hit.upper()} ({tr('bluetooth-inner')})"

        screen.display_background()
        white = screen.text_on_background()
        accent = screen.colorset.get('menu-favorite') or white
        screen.menu_header(f"{tr('granboard')} : {family.tab}", tr('granboard-test-hits'))
        column = Column(screen, 13.5 if family.open_search else 12.4)
        column.text(*connection(screen))
        column.skip(0.3)
        column.text(tr('granboard-last-hit'), accent)
        column.text(label, white, height=2.2)
        column.text(tr('granboard-points').replace('{n}', str(points)) if hit != 'BTN_NEXTPLAYER' else 'OK', white, height=0.9, gap=0.5)
        column.text(f"{tr('granboard-hits')} : {count}", white)
        column.text(f"{tr('granboard-button')} : " + (f"OK ({button_count})" if button_count else tr('granboard-button-waiting')),
                    (screen.colorset.get('menu-ok') or white) if button_count else white, gap=0.5)
        column.text(tr('granboard-history'), accent)
        column.text('  '.join('BTN' if item == 'BTN_NEXTPLAYER' else item for item in history) or '---', white, gap=0.5)
        if family.open_search:
            # (what the board really says : to be sent back if a hit is not the right one)
            column.text(f"{tr('bluetooth-frame')} : {inputs.last_raw or '---'}", white)
        rect = column.rect(1.05)
        button(screen, rect, tr('granboard-reset'), selected == 'reset')
        zones = {'reset': tuple(rect), 'back': screen.display_button(selected == 'back', 'back', special='escape')}
        screen.update_screen()

        selected, done = ask(screen, zones, selected, 200, tried=True)
        if done == 'escape' or (done and selected == 'back'):
            return
        if done:
            reset()
