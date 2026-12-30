"""
Wizard of the first start, its easier steps :
- choose_card : the interface card chosen on tiles, as on the installation page of the web site
  (photo of the card when there is one, else a circuit drawn ; its maker), the old cards of
  Jimmy and Joffrey on a second screen, « other card » for a home-made wiring
- learn_buttons : the buttons wired on the extension cards (MCP23017) learnt by pressing them :
  a button pressed is detected, then the segment of its function touched on the target (drawn
  with the functions on its segments), or chosen with the arrows ; SB or DB : done
"""

import math
import os
import subprocess
import sys
import time

import pygame

from include import cconfig
from include import cpaths, cshapes

IMAGES = os.path.join(cpaths.ROOT_DIR, 'images', 'wizard')

# The cards : name, maker, photo (images/wizard/<photo>.jpg) ; names as on the web site
CARDS = {
    'Ch': ('La Chti Raspycard', 'Pascal (ChtiDarts)', 'carte-ch'),
    'Lk': ('Linker', 'Julien', 'carte-linker'),
    'Lk+': ('Linker+', 'Julien', 'carte-linker-plus'),
    'Jt': ('Carte de Julien V1', 'Julien', None),
    'Jt2': ('Carte de Julien V2', 'Julien', None),
    'Mm': ('MM-Workshop DartCab', 'MM-Workshop', 'carte-mm'),
    'MMWVdarts': ('MM-Workshop VDarts', 'MM-Workshop', 'carte-mmwvdarts'),
    'MMWLitBoard': ('MM-Workshop Lit Board V2', 'MM-Workshop', 'carte-mmwlitboard'),
    'Re': ('DartBoard', '', None),
    'Ji': ('RaspyCard', 'Jimmy', None),
    'Jiz': ('RaspyZcard', 'Jimmy', None),
    'Ji3': ('RaspYDartsCard', 'Jimmy', None),
    'Ji2': ('RaspyCard V4', 'Jimmy', None),
    'GB': ('RaspyBoard', 'Jimmy', None),
    'ED': ('ED900', 'Jimmy', None),
    'Jo': ('Cible ED110 7*10', 'Joffrey', None),
    'Jo416': ('Cible Pro 4*16', 'Joffrey', None),
    # (their tiles : BLUETOOTH, their photo and their name on « Vérifions vos paramètres » from here)
    'Gbt': ('GranBoard', '', 'carte-granboard'),
    'Sdb': ('SDB Bluetooth (ED900, Lit Board V2)', '', 'carte-sdb'),
}
CURRENT = ['Ch', 'Lk', 'Lk+', 'Mm', 'MMWVdarts', 'MMWLitBoard', 'Re']

# The boards of LED of the target : name, maker, photo (images/wizard/<photo>.jpg), number of LED ;
# names as on the web site. Any interface card works with any of them : the LED follow this board
LED_BOARDS = {
    'chtileds': ('ChtiLEDs', "Ch'ti Raspycard", 'leds-ch', 227),
    'targetled': ('Targetled / Targetled+', 'Julien', 'leds-jt', 204),
    'mm-ed110': ('ED110 / ED110 Basic', 'MM-Workshop', 'leds-mm', 204),
    'mm-vdarts': ('VDarts', 'MM-Workshop', 'leds-mmwvdarts', 164),
    'mm-litboard': ('Lit Board V2', 'MM-Workshop', 'leds-mmwlitboard', 82),
    # (its LED from the quarters as those of the ED110, 204 without tire : as Olidarts has it)
    'raspyleds': ('RaspyLeds', 'Jimmy', None, 204),
}
HOME_LEDS = 'maison'
# The board of LED that goes with an interface card (else RaspyLeds)
LED_BOARD_OF_CARD = {'Ch': 'chtileds', 'Lk': 'targetled', 'Lk+': 'targetled', 'Mm': 'mm-ed110', 'MMWVdarts': 'mm-vdarts',
                     'MMWLitBoard': 'mm-litboard',
                     'Au': HOME_LEDS}
OLD = ['Ji', 'Jiz', 'Ji3', 'Ji2', 'GB', 'ED', 'Jo', 'Jo416', 'Jt', 'Jt2']
OTHER, OLD_TILE = 'Au', 'old'
# No card : the darts read by the cameras of Autodarts, or an electronic board by Bluetooth
AUTODARTS = 'Ad'
# The Bluetooth boards : their family (include/cbluetoothboards.py)
BLUETOOTH = {'Gbt': 'granboard', 'Sdb': 'sdb'}

# The functions of the buttons on the segments of the target : the 4 directions where they
# point (as the darts in the menus), Valider, Joueur suivant and Annuler on the diagonals, then
# a few more
BUTTON_SEGMENTS = {20: 'PIN_UP', 6: 'PIN_RIGHT', 3: 'PIN_DOWN', 11: 'PIN_LEFT',
                   4: 'PIN_VALIDATE', 2: 'PIN_NEXTPLAYER', 12: 'PIN_CANCEL',
                   16: 'PIN_BACK', 8: 'PIN_GAMEBUTTON', 13: 'PIN_VOLUME_UP',
                   10: 'PIN_VOLUME_DOWN', 17: 'PIN_VOLUME_MUTE', 1: 'PIN_PLUS', 5: 'PIN_MINUS',
                   # The piezo / shock sensor of the board (a dart out of the target) : learnt as a button,
                   # by a knock on the board
                   19: 'PIN_MISSDART'}
# In the order of the target (the arrows go round it)
FUNCTIONS = [BUTTON_SEGMENTS[number] for number in [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
             if number in BUTTON_SEGMENTS]
# Names said by the wizard (what the button does) instead of the short names of the settings
WIZARD_LABELS = {'PIN_CANCEL': 'btnwiz-cancel', 'PIN_BACK': 'btnwiz-back', 'PIN_GAMEBUTTON': 'btnwiz-game'}
# The numbers of the target clockwise from the top
ORDER = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
POLL = 0.02


def color(screen, name, default):
    value = screen.colorset.get(name)
    return tuple(value[:3]) if value else default


def keys_of_events(screen):
    '''
    Keyboard, mouse and touch of the moment : 'up', 'down', 'left', 'right', 'enter', 'escape',
    or a position (x, y) clicked
    '''
    found = []
    events = pygame.event.get()
    # The fingers read here : said to the reading of the inputs (the pointer stays hidden)
    if hasattr(screen, 'finger_seen'):
        screen.finger_seen(events)
    for event in events:
        if event.type == pygame.KEYDOWN:
            names = {pygame.K_UP: 'up', pygame.K_DOWN: 'down', pygame.K_LEFT: 'left', pygame.K_RIGHT: 'right',
                     pygame.K_RETURN: 'enter', pygame.K_KP_ENTER: 'enter', pygame.K_SPACE: 'enter',
                     pygame.K_ESCAPE: 'escape', pygame.K_BACKSPACE: 'escape'}
            if event.key in names:
                found.append(names[event.key])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and not getattr(event, 'touch', False):
            # (a touch : its FINGERUP below, not the mouse event SDL makes of it too)
            found.append(tuple(event.pos))
        elif event.type == getattr(pygame, 'FINGERUP', -1):
            found.append((int(event.x * screen.res_x), int(event.y * screen.res_y)))
    return found


# ---------------------------------------------------------------------------- the cards
def circuit(width, height):
    '''
    A card without photo : a circuit drawn (as on the web site)
    '''
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    board = pygame.Rect(int(width * 0.04), int(height * 0.06), int(width * 0.92), int(height * 0.88))
    cshapes.rect(surface, (29, 90, 56), board, border_radius=int(height * 0.07))
    gold = (217, 180, 74)
    for index in range(12):
        x = board.x + int(board.width * (0.08 + index * 0.072))
        pygame.draw.rect(surface, gold, (x, board.y + int(board.height * 0.06), int(board.width * 0.035), int(board.height * 0.09)))
    chip = pygame.Rect(board.x + int(board.width * 0.12), board.y + int(board.height * 0.38), int(board.width * 0.24), int(board.height * 0.36))
    cshapes.rect(surface, (21, 23, 28), chip, border_radius=4)
    for index in range(5):
        x = chip.x + int(chip.width * (0.12 + index * 0.18))
        cshapes.line(surface, gold, (x, chip.y), (x, chip.y - int(height * 0.04)), 2)
        cshapes.line(surface, gold, (x, chip.bottom), (x, chip.bottom + int(height * 0.04)), 2)
    for index in range(6):
        y = board.y + int(board.height * (0.3 + index * 0.1))
        pygame.draw.rect(surface, (42, 140, 82), (board.x + int(board.width * 0.72), y, int(board.width * 0.18), int(board.height * 0.05)))
    pygame.draw.lines(surface, (127, 208, 143), False, [(chip.right, chip.centery - 6), (board.x + int(board.width * 0.55), chip.centery - 6),
                                                         (board.x + int(board.width * 0.55), board.y + int(board.height * 0.3)),
                                                         (board.x + int(board.width * 0.7), board.y + int(board.height * 0.3))], 2)
    return surface


def symbol(width, height, kind):
    '''
    Tile without card : « other card » (a +) or « old cards » (cards one on the other)
    '''
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    if kind == AUTODARTS:
        # A target and its three cameras around it (Autodarts)
        center = (width // 2, height // 2 + int(height * 0.04))
        radius = int(min(width, height) * 0.3)
        for ring, shade in ((1.0, (40, 40, 44)), (0.78, (200, 60, 60)), (0.62, (230, 225, 210)), (0.42, (40, 140, 70)),
                            (0.12, (200, 60, 60))):
            cshapes.circle(surface, shade, center, max(2, int(radius * ring)))
        for angle in (-90, 30, 150):
            spot = (center[0] + int(radius * 1.45 * math.cos(math.radians(angle))),
                    center[1] + int(radius * 1.3 * math.sin(math.radians(angle))))
            body = pygame.Rect(0, 0, int(radius * 0.5), int(radius * 0.34))
            body.center = spot
            cshapes.rect(surface, (210, 210, 215), body, border_radius=max(2, body.height // 4))
            cshapes.circle(surface, (30, 30, 34), body.center, max(2, body.height // 3))
            cshapes.circle(surface, (90, 160, 230), body.center, max(1, body.height // 6))
    elif kind == OTHER:
        frame = pygame.Rect(int(width * 0.06), int(height * 0.08), int(width * 0.88), int(height * 0.84))
        cshapes.rect(surface, (200, 200, 200), frame, 3, border_radius=int(height * 0.08))
        size = int(min(width, height) * 0.16)
        cshapes.line(surface, (200, 200, 200), (frame.centerx - size, frame.centery), (frame.centerx + size, frame.centery), 6)
        cshapes.line(surface, (200, 200, 200), (frame.centerx, frame.centery - size), (frame.centerx, frame.centery + size), 6)
    else:
        for index, alpha in enumerate((110, 180, 255)):
            card = pygame.Rect(int(width * (0.22 - index * 0.06)), int(height * (0.14 + index * 0.1)), int(width * 0.6), int(height * 0.6))
            cshapes.rect(surface, (29, 90, 56, alpha), card, border_radius=int(height * 0.06))
    return surface


class Tiles:
    '''
    Tiles of a screen of the wizard : a visual, a name, a line under it ; one selected
    '''

    def __init__(self, screen, entries):
        self.screen = screen
        self.entries = entries    # [(code, visual surface maker, name, maker)]
        self.cache = {}

    def visual(self, code, width, height):
        key = (code, width, height)
        if key not in self.cache:
            photo = (CARDS.get(code) or LED_BOARDS.get(code) or (None, None, None))[2]
            # (a photo, or a drawing on a transparent background : .png)
            path = next((os.path.join(IMAGES, f'{photo}.{kind}') for kind in ('png', 'jpg')
                         if photo and os.path.isfile(os.path.join(IMAGES, f'{photo}.{kind}'))), None)
            if path and os.path.isfile(path):
                image = pygame.image.load(path)
                ratio = min(width / image.get_width(), height / image.get_height())
                surface = pygame.transform.smoothscale(image, (int(image.get_width() * ratio), int(image.get_height() * ratio)))
            elif code in (OTHER, OLD_TILE, AUTODARTS, HOME_LEDS):
                surface = symbol(width, height, OTHER if code == HOME_LEDS else code)
            else:
                surface = circuit(width, height)
            self.cache[key] = surface
        return self.cache[key]

    def draw(self, selected, title, subtitle, back=False):
        screen = self.screen
        screen.display_background()
        screen.menu_header(title, subtitle)
        count = len(self.entries)
        columns = 4 if count > 6 else 3
        if screen.res_y > screen.res_x:
            # (portrait : narrower tiles, more rows)
            columns -= 1
        rows = math.ceil(count / columns)
        top = int(screen.res_y * 0.24)
        bottom = int(screen.res_y * 0.85)
        margin = int(screen.res_x * 0.015)
        width = int((screen.res_x * 0.9 - margin * (columns - 1)) / columns)
        height = int((bottom - top - margin * (rows - 1)) / rows)
        left = int((screen.res_x - (width * columns + margin * (columns - 1))) / 2)
        zones = {}
        text = screen.text_on((36, 38, 44))
        for index, (code, name, maker) in enumerate(self.entries):
            row, column = divmod(index, columns)
            rect = pygame.Rect(left + column * (width + margin), top + row * (height + margin), width, height)
            zones[index] = rect
            chosen = index == selected
            cshapes.rect(screen.screen, (36, 38, 44), rect, border_radius=int(height * 0.06))
            cshapes.rect(screen.screen, color(screen, 'menu-selected', (112, 156, 118)) if chosen else (70, 72, 80),
                             rect, 6 if chosen else 2, border_radius=int(height * 0.06))
            visual_h = int(height * 0.62)
            image = self.visual(code, int(width * 0.86), int(visual_h * 0.9))
            screen.screen.blit(image, image.get_rect(center=(rect.centerx, rect.y + int(visual_h * 0.55))))
            screen.blit_text(name, rect.x + 8, rect.y + visual_h, rect.width - 16, int(height * 0.2), color=text)
            if maker:
                screen.blit_text(maker, rect.x + 8, rect.y + visual_h + int(height * 0.19), rect.width - 16, int(height * 0.14),
                                 color=(170, 172, 180))
        # Retour, or Quitter on the first screen (the desktop, the shutdown or cancel) ; the help right of it
        button = 'back' if back else 'quit'
        zones[button] = back_button(screen, focused=selected == button, label='wizard-back' if back else 'wizard-quit')
        help_text = screen.lang.translate('wizard-card-help' if back else 'wizard-card-help-first')
        help_left = zones[button].right + int(screen.res_x * 0.02)
        screen.blit_text(help_text, help_left, zones[button].y, screen.res_x - help_left - int(screen.res_x * 0.02), zones[button].height,
                         color=(170, 172, 180))
        screen.update_screen()
        return zones, columns

    def choose(self, title, subtitle, initial=0, back=False):
        '''
        The code chosen, BACK (when back), or QUIT (the first screen of the wizard : its Quitter
        button or Escape)
        '''
        from include import cscreen    # pylint: disable=import-outside-toplevel
        selected = initial
        zones, _columns = self.draw(selected, title, subtitle, back)
        while True:
            # The inputs of the menus : keyboard, buttons of the cabinet, mouse and touch
            key = self.screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'resize'])
            if isinstance(key, tuple):
                for index, rect in zones.items():
                    if rect.collidepoint(key):
                        return {'back': BACK, 'quit': QUIT}.get(index) or self.entries[index][0]
                continue
            if key in cscreen.ESCAPE_KEYS:
                return BACK if back else QUIT
            if key in cscreen.ENTER_KEYS or key == 'space':
                return {'back': BACK, 'quit': QUIT}.get(selected) or self.entries[selected][0]
            arrows = cscreen.UP_KEYS + cscreen.DOWN_KEYS + cscreen.LEFT_KEYS + cscreen.RIGHT_KEYS
            if key not in arrows and key != 'resize':
                continue
            if key in arrows:
                # The closest tile in the direction, Retour (or Quitter) with them (the last row
                # not full : the column was lost, the button never reached)
                selected = self.screen.spatial_step(list(zones.items()), selected, key)
            zones, _columns = self.draw(selected, title, subtitle, back)


def choose_card(screen, back=False, current=None):
    '''
    The interface card : its code (as the wizard knows them : Ch, Lk, Ji...), 'Au' for another
    card ; BACK (back : after the orientation of the screen), else the first screen of the
    wizard : Quitter instead of Retour. current : the card set now, shown first
    '''
    translate = screen.lang.translate
    main = [(code, CARDS[code][0], CARDS[code][1]) for code in CURRENT]
    main.append((AUTODARTS, translate('wizard-card-autodarts'), translate('wizard-card-autodarts-sub')))
    for code, family in BLUETOOTH.items():
        main.append((code, translate(f'wizard-card-{family}'), translate(f'wizard-card-{family}-sub')))
    main.append((OTHER, translate('wizard-card-other'), translate('wizard-card-other-sub')))
    main.append((OLD_TILE, translate('wizard-card-old'), translate('wizard-card-old-sub')))
    old = [(code, CARDS[code][0], CARDS[code][1]) for code in OLD]
    # (an old card : on its tile, then on it)
    initial = next((index for index, entry in enumerate(main) if entry[0] == (OLD_TILE if current in OLD else current)), 0)
    old_initial = next((index for index, entry in enumerate(old) if entry[0] == current), 0)
    while True:
        code = Tiles(screen, main).choose(translate('wizard-card-title'), translate('wizard-card-sub'), initial, back=back)
        if code == BACK:
            return BACK
        if code == QUIT:
            leave(screen)
            continue
        if code != OLD_TILE:
            return code
        initial = len(main) - 1
        code = Tiles(screen, old).choose(translate('wizard-card-old'), translate('wizard-card-old-sub'), old_initial, back=True)
        if code != BACK:
            return code


def choose_led_board(screen, card):
    '''
    The board of LED of the target (the one of the interface card chosen first) : its code (LED_BOARDS,
    HOME_LEDS : LED wired by hand), or BACK
    '''
    translate = screen.lang.translate
    entries = [(code, name, maker + (' · ' + translate('wizard-leds-count').replace('{n}', str(count)) if count else ''))
               for code, (name, maker, _photo, count) in LED_BOARDS.items()]
    entries.append((HOME_LEDS, translate('wizard-leds-home'), translate('wizard-leds-home-sub')))
    wanted = LED_BOARD_OF_CARD.get(card, 'raspyleds')
    initial = next((index for index, entry in enumerate(entries) if entry[0] == wanted), 0)
    return Tiles(screen, entries).choose(translate('wizard-leds-title'), translate('wizard-leds-sub'), initial, back=True)


def leave(screen):
    '''
    Quitter on the first screen : back to the desktop, the cabinet shut down, or cancel (back to
    the cards). Nothing written : the wizard comes again at the next start
    '''
    answer = ask(screen, 'wizard-quit', 'wizard-quit-question',
                 [('desktop', 'back-to-desktop', None), ('shutdown', 'wizard-quit-shutdown', None),
                  ('cancel', 'wizard-quit-cancel', None)], back=False, initial=2, escape='cancel')
    if answer == 'cancel':
        return
    screen.display_background()
    screen.update_screen()
    if answer == 'shutdown':
        # As the game does it (raspydarts.py : game_type 'shutdown') : by sudo, else poweroff alone
        for command in (['sudo', '-n', 'poweroff'], ['poweroff']):
            if subprocess.call(command, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE) == 0:
                break
    # Out at once, code 0 : RaspyDarts.sh does not start it again (the desktop)
    pygame.quit()
    sys.stdout.flush()
    os._exit(0)    # pylint: disable=protected-access


# ---------------------------------------------------------------------------- the questions
BACK = 'back'
QUIT = 'quit'


def back_button(screen, focused=False, label='wizard-back'):
    '''
    The Retour button (or another label : Quitter) at the bottom left of the screens of the
    wizard : its rectangle
    '''
    rect = pygame.Rect(int(screen.res_x * 0.03), int(screen.res_y * 0.88), int(screen.res_x * 0.16), int(screen.res_y * 0.08))
    cshapes.rect(screen.screen, (60, 62, 68), rect, border_radius=14)
    cshapes.rect(screen.screen, (255, 255, 255) if focused else (110, 112, 120), rect, 5 if focused else 2, border_radius=14)
    screen.blit_text(screen.lang.translate(label), rect.x, rect.y, rect.width, rect.height, color=(240, 240, 240))
    return rect


def next_button(screen, focused=False, label='Next'):
    '''
    The Suivant button at the bottom right of the screens of the wizard (the pair of back_button,
    drawn without the theme : none chosen yet on a new borne) : its rectangle
    '''
    rect = pygame.Rect(int(screen.res_x * 0.81), int(screen.res_y * 0.88), int(screen.res_x * 0.16), int(screen.res_y * 0.08))
    cshapes.rect(screen.screen, (60, 62, 68), rect, border_radius=14)
    cshapes.rect(screen.screen, (255, 255, 255) if focused else (110, 112, 120), rect, 5 if focused else 2, border_radius=14)
    screen.blit_text(screen.lang.translate(label), rect.x, rect.y, rect.width, rect.height, color=(240, 240, 240))
    return rect


def wrap(screen, text, size, width):
    '''
    The lines of a text in this size of the font, none wider than width
    '''
    font = screen.font(screen.defaultfontpath, size)
    lines, line = [], ''
    for word in str(text).split():
        trial = f'{line} {word}'.strip()
        if line and font.size(trial)[0] > width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return font, lines


# ---------------------------------------------------------------------------- the LED of the target
# The rings of a segment, from the bull to the edge of the quarters (fractions of their radius),
# then the bull ; the tire beyond them
RINGS = {'D': (0.88, 1.0), 'SO': (0.6, 0.88), 'T': (0.5, 0.6), 'SI': (0.17, 0.5), 'SB': (0.08, 0.17), 'DB': (0.0, 0.08)}
TIRE_RING = (1.05, 1.2)
# The most LED asked for each part of a target counted by hand
LEDMAP_MOST = {'tire': 10, 'D': 20, 'SO': 30, 'T': 20, 'SI': 30, 'SB': 30, 'DB': 20}
# The time each segment counted stays lit (seconds) ; each segment of the round of the wiring
LEDMAP_STEP = 0.8
LEDMAP_SWEEP = 0.4
LED_COLORS = {'E': (240, 150, 40), 'D': (200, 55, 55), 'T': (200, 55, 55), 'SO': (225, 215, 190), 'SI': (225, 215, 190),
              'SB': (60, 150, 80), 'DB': (200, 55, 55)}
DARK = (25, 26, 30)


def blend(colour, rate):
    '''
    A colour faded towards the background (rate 1 : as it is)
    '''
    return tuple(int(DARK[index] + (colour[index] - DARK[index]) * rate) for index in range(3))


def polar(center, radius, degrees):
    return (center[0] + radius * math.cos(math.radians(degrees)), center[1] + radius * math.sin(math.radians(degrees)))


def segment_angle(segment):
    '''
    The angle of the middle of a segment on the screen (degrees, 20 at the top, clockwise)
    '''
    return -90 + 18 * ORDER.index(segment)


def ring_polygon(center, inner, outer, start, end):
    steps = 6
    return ([polar(center, outer, start + (end - start) * step / steps) for step in range(steps + 1)]
            + [polar(center, inner, end - (end - start) * step / steps) for step in range(steps + 1)])


def target_geometry(rect, tire):
    '''
    The centre of a target drawn in rect and the radius of its quarters (smaller with a tire)
    '''
    center = (rect.centerx, rect.centery)
    outer = min(rect.width, rect.height) / 2 * 0.86
    return center, int(outer / (TIRE_RING[1] if tire else 1.0))


def draw_target(surface, rect, parts, focus=None, numbers=False):
    '''
    A target : the parts it has (cconfig.TARGET_PARTS) in their colours, the others as a ghost ;
    focus : the part shown (E, D, SO, T, SI, SB, DB), the others faded. Returns its centre and the
    radius of its quarters
    '''
    center, radius = target_geometry(rect, 'tire' in parts)

    def shade(colour, part, has):
        if not has:
            return blend(colour, 0.12)
        return colour if focus is None or focus == part else blend(colour, 0.35)

    cshapes.circle(surface, DARK, center, int(radius * (TIRE_RING[1] if 'tire' in parts else 1.0)) + 4)
    if 'tire' in parts:
        for segment in ORDER:
            angle = segment_angle(segment)
            cshapes.polygon(surface, shade((150, 95, 35) if ORDER.index(segment) % 2 else (190, 120, 45), 'E', True),
                                ring_polygon(center, radius * TIRE_RING[0], radius * TIRE_RING[1], angle - 8.6, angle + 8.6))
    # The colours of the ED110 : blue simples with red doubles and triples, cream ones with cream
    # doubles and triples (the 20 blue), a blue simple bull, a red double bull ; dark lines between
    for index, segment in enumerate(ORDER):
        angle = segment_angle(segment)
        for part, (inner, outer) in RINGS.items():
            if part in ('SB', 'DB'):
                continue
            if part in ('D', 'T'):
                # (ED110 : double and treble white where the single is blue, red where it is white)
                colour = (236, 230, 214) if index % 2 == 0 else (205, 45, 50)
            else:
                colour = (35, 125, 205) if index % 2 == 0 else (214, 208, 190)
            polygon = ring_polygon(center, radius * inner, radius * outer, angle - 9, angle + 9)
            cshapes.polygon(surface, shade(colour, part, 'quarters' in parts), polygon)
            cshapes.polygon(surface, shade((30, 32, 36), part, 'quarters' in parts), polygon, 1)
    for part, colour in (('SB', (35, 125, 205)), ('DB', (205, 45, 50))):
        size = max(3, int(radius * RINGS[part][1]))
        cshapes.circle(surface, shade(colour, part, 'bull' in parts), center, size)
        cshapes.circle(surface, (30, 32, 36), center, size, 1)
    if numbers:
        font = pygame.font.Font(None, max(14, int(radius * 0.1)))
        at = radius * (TIRE_RING[0] + TIRE_RING[1]) / 2 if 'tire' in parts else radius * 1.08
        for segment in ORDER:
            label = font.render(str(segment), True, (250, 250, 250) if 'tire' in parts else (200, 200, 205))
            surface.blit(label, label.get_rect(center=polar(center, at, segment_angle(segment))))
    return center, radius


def led_points(center, radius, layout, parts):
    '''
    Where each LED of the chain is drawn : [(x, y)], in the order of the wire
    '''
    chain = cconfig.led_chain(layout, parts)
    groups = {}
    for part, segment, _number in chain:
        groups.setdefault((part, segment), 0)
        groups[(part, segment)] += 1
    seen, points = {}, []
    order = cconfig.segment_order(layout['start'], layout['clockwise'])
    way = 1 if layout['clockwise'] else -1
    for part, segment, _number in chain:
        count = groups[(part, segment)]
        rank = seen.get((part, segment), 0)
        seen[(part, segment)] = rank + 1
        share = (rank + 0.5) / count
        if segment is None:
            # The bull : its LED round it, from the segment the wire comes in by
            inner, outer = RINGS[part]
            if part == 'DB' and count == 1:
                points.append(center)
                continue
            points.append(polar(center, radius * (inner + outer) / 2, segment_angle(order[0]) + way * 360 * share))
            continue
        angle = segment_angle(segment)
        if part == 'E':
            points.append(polar(center, radius * sum(TIRE_RING) / 2, angle + way * (share - 0.5) * 14))
        elif part in ('SO', 'SI'):
            inner, outer = RINGS[part]
            # Along the segment, the way the wire goes (from the edge : outer first)
            index = order.index(segment)
            turn = {'quarters': index % 5, 'zigzag': index, 'same': 0}[layout['path']]
            inward = layout['inward'] if turn % 2 == 0 else not layout['inward']
            fraction = share if inward else 1 - share
            points.append(polar(center, radius * (outer - (outer - inner) * (0.1 + 0.8 * fraction)), angle))
        else:
            inner, outer = RINGS[part]
            points.append(polar(center, radius * (inner + outer) / 2, angle + way * (share - 0.5) * 12))
    return [(part, point) for (part, _segment, _number), point in zip(chain, points)]


def simple_target(surface, center, outer, parts):
    '''
    The target as the first drawings of « Pneu de la cible » had it : the tire (an orange ring),
    the quarters (4 blue quarters), the bull (red) ; the parts without LED as a ghost (their
    outline only). Returns the radius of the quarters
    '''
    orange, blue, red, ghost = (240, 150, 40), (70, 120, 210), (210, 50, 50), (85, 88, 96)
    quarters_r = int(outer * 0.74)
    if 'tire' in parts:
        cshapes.circle(surface, orange, center, outer)
        cshapes.circle(surface, DARK, center, int(outer * 0.8))
    else:
        cshapes.circle(surface, ghost, center, outer, 2)
        cshapes.circle(surface, ghost, center, int(outer * 0.8), 2)
    for quarter in range(4):
        start = math.radians(quarter * 90 + 4)
        points = [center] + [(center[0] + quarters_r * math.cos(start + math.radians(82) * step / 8),
                              center[1] + quarters_r * math.sin(start + math.radians(82) * step / 8)) for step in range(9)]
        if 'quarters' in parts:
            cshapes.polygon(surface, blue, points)
        else:
            cshapes.polygon(surface, ghost, points, 2)
    bull_r = max(6, quarters_r // 4)
    cshapes.circle(surface, DARK, center, bull_r + 5)
    if 'bull' in parts:
        cshapes.circle(surface, red, center, bull_r)
    else:
        cshapes.circle(surface, ghost, center, bull_r, 2)
    return quarters_r


def tire_drawing(kind, tire_first=None):
    '''
    A drawing of an answer of « Pneu de la cible » : the parts of the target with LED
    (cconfig.TIRE_CHOICES : the others as a ghost) ; tire_first given (the order of the wire) :
    the Raspberry, its wire, the parts numbered in the order the wire goes through them
    '''
    parts = cconfig.TIRE_CHOICES[kind]

    def draw(surface, rect):
        if tire_first is None:
            # The parts only, the target in the middle
            outer = int(min(rect.width * 0.46, rect.height * 0.46))
            simple_target(surface, rect.center, outer, parts)
            return
        white = (245, 245, 245)
        # The Raspberry on the left
        pi = pygame.Rect(rect.x, rect.centery - rect.height // 6, rect.width // 5, rect.height // 3)
        cshapes.rect(surface, (29, 110, 60), pi, border_radius=8)
        for index in range(6):
            pygame.draw.rect(surface, (217, 180, 74), (pi.x + 6 + index * (pi.width - 12) // 6, pi.y + 4, max(3, pi.width // 12), 6))
        cshapes.circle(surface, (200, 40, 70), (pi.centerx, pi.centery + 4), max(4, pi.height // 6))
        # The target on the right
        center = (rect.x + int(rect.width * 0.66), rect.centery)
        outer = int(min(rect.width * 0.32, rect.height * 0.46))
        quarters_r = simple_target(surface, center, outer, parts)
        # The order of the wire, and where each part is
        # (plugged last : the tire lower on the left, the wire to it not going through it in line)
        places = {'tire': (center[0] - int(outer * 0.9), center[1]) if tire_first else
                  (center[0] - int(outer * 0.64), center[1] + int(outer * 0.64)),
                  'quarters': (center[0] - int(quarters_r * 0.5), center[1] - int(quarters_r * 0.5)),
                  'bull': center}
        order = [part for part in (['tire', 'quarters', 'bull'] if tire_first else ['quarters', 'bull', 'tire']) if part in parts]
        previous = (pi.right, pi.centery)
        for part in order:
            cshapes.line(surface, white, previous, places[part], 4)
            previous = places[part]
        font = pygame.font.Font(None, max(18, rect.height // 7))
        for number, part in enumerate(order, 1):
            point = places[part]
            cshapes.circle(surface, white, point, max(11, rect.height // 13))
            label = font.render(str(number), True, (20, 20, 24))
            surface.blit(label, label.get_rect(center=point))
    return draw


def led_layout(screen, layout, target=None, last=False):
    '''
    « Configurer mes LED de cible » : the LED of the tire by segment, then of the double, the
    outer simple, the triple, the inner simple, the bull ; where the wire comes in, its way round,
    how it goes from a segment to the next ; each answer seen at once on the target (its LED and
    its wire, a light running along it). target : the GPIO of the LED of the target ({'pin',
    'bri', 'typ'}, as the wizard set it) : the real target lit as the screen shows it (the LED
    counted, then the light along the wire). last : on its last screen (Retour from the step after
    it). Returns the layout (cconfig.DARTCAB_LAYOUT), or BACK
    '''
    tester = None
    if target and str(target.get('pin') or NO_LED) in LED_PINS:
        tester = LedTester(screen.logs)
        tester.start(str(target['pin']), 600, max(1, min(100, number(target.get('bri'), 50))),
                     target.get('typ') if target.get('typ') in ('rgb', 'grb') else 'grb', LED_DMA['target'])
    try:
        return led_layout_screens(screen, layout, tester, last)
    finally:
        if tester is not None:
            tester.stop()


def led_layout_screens(screen, layout, tester, last=False):
    '''
    The screens of led_layout ; tester : the LED of the target lit (LedTester), None : not lit
    '''
    from include import cscreen    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    layout = dict(cconfig.DARTCAB_LAYOUT, **(layout or {}))
    choices = {'tire_first': [(True, 'ledmap-tire-first'), (False, 'ledmap-tire-last')],
               'clockwise': [(True, 'ledmap-cw'), (False, 'ledmap-ccw')],
               'path': [('quarters', 'ledmap-path-quarters'), ('zigzag', 'ledmap-path-zigzag'), ('same', 'ledmap-path-same')],
               'inward': [(True, 'ledmap-edge'), (False, 'ledmap-bull')]}

    def steps():
        names = ['tire'] + (['tire_first'] if layout['tire'] else []) + ['D', 'SO', 'T', 'SI', 'SB', 'DB',
                                                                         'start', 'clockwise', 'path', 'inward', 'summary']
        return names

    def parts_of(shown):
        return cconfig.TARGET_PARTS if shown['tire'] else ('quarters', 'bull')

    position = len(steps()) - 1 if last else 0
    focus = 'next'
    started = time.monotonic()
    # What the real target shows now (its order sent once)
    lit_now = None
    while True:
        names = steps()
        position = min(position, len(names) - 1)
        step = names[position]
        kind = 'count' if step in LEDMAP_MOST else 'choice' if step in choices else step
        if kind == 'choice' and focus not in [value for value, _label in choices[step]] + ['back']:
            focus = layout[step]
        elif kind != 'choice' and focus not in ('minus', 'plus', 'next', 'back'):
            focus = 'next'
        # The target as the answer focused would make it
        shown = dict(layout, **({step: focus} if kind == 'choice' and focus != 'back' else {}))
        parts = parts_of(shown)
        chain = cconfig.led_chain(shown, parts)
        part_shown = {'tire': 'E', 'tire_first': 'E'}.get(step, step if step in RINGS else None)
        # The LED of the part counted lit segment after segment (the bull : one after the other), in
        # the order of the wire ; on the order of the tire, all of them. On the wiring : every segment
        # lit after the other clockwise from the 20, then the bull (the LED the answers give them :
        # on the real target, the light goes round as on the screen when the answers are right)
        groups = []
        period = LEDMAP_STEP
        if step in LEDMAP_MOST:
            for index, (part, segment, _number) in enumerate(chain):
                if part != part_shown:
                    continue
                if groups and segment is not None and chain[groups[-1][-1]][1] == segment:
                    groups[-1].append(index)
                else:
                    groups.append([index])
        elif part_shown is None:
            period = LEDMAP_SWEEP
            groups = [[index for index, (_part, segment, _number) in enumerate(chain) if segment == number]
                      for number in ORDER] + [[index for index, (_part, segment, _number) in enumerate(chain) if segment is None]]
            groups = [group for group in groups if group]
        # The real target as the screen
        if groups:
            wanted = f"steps {period} 255 255 255 " + ';'.join(','.join(str(chain[index][2]) for index in group) for group in groups)
        else:
            wanted = f"lit 255 255 255 {','.join(str(number) for part, _segment, number in chain if part == part_shown)}"
        if wanted != lit_now:
            if tester is not None:
                tester.send(wanted)
            started = time.monotonic()
            lit_now = wanted
        # ---- the screen, drawn once ; the light along the wire drawn over it
        screen.display_background()
        screen.menu_header(translate('ledmap-title'), f"{position + 1} / {len(names)}")
        surface = screen.screen
        text = (245, 247, 250)
        accent = color(screen, 'menu-selected', (112, 156, 118))
        base = min(screen.res_x, screen.res_y)
        landscape = screen.res_x >= screen.res_y
        question = translate(f'ledmap-q-{step}')
        if step == 'summary':
            question = question.replace('{total}', str(len(chain)))
        size = int(base * 0.05)
        font, lines = wrap(screen, question, size, int(screen.res_x * 0.9))
        y = int(screen.res_y * 0.18)
        for line in lines:
            rendered = font.render(line, True, text)
            surface.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, y)))
            y += int(size * 1.15)
        top, bottom = y + int(base * 0.02), int(screen.res_y * 0.86)
        if landscape:
            picture = pygame.Rect(int(screen.res_x * 0.03), top, int(screen.res_x * 0.5), bottom - top)
            panel = pygame.Rect(int(screen.res_x * 0.56), top, int(screen.res_x * 0.4), bottom - top)
        else:
            height = int((bottom - top) * 0.6)
            picture = pygame.Rect(int(screen.res_x * 0.03), top, int(screen.res_x * 0.94), height)
            panel = pygame.Rect(int(screen.res_x * 0.06), top + height, int(screen.res_x * 0.88), bottom - top - height)
        if part_shown is None:
            # The wiring : the round of the yellow light is what the real target must show
            title_h = int(base * 0.05)
            title_font = screen.font(screen.defaultfontpath, int(title_h * 0.8))
            rendered = title_font.render(translate('ledmap-expected'), True, (255, 240, 150))
            surface.blit(rendered, rendered.get_rect(midtop=(picture.centerx, picture.y)))
            picture = pygame.Rect(picture.x, picture.y + title_h, picture.width, picture.height - title_h)
        center, radius = draw_target(surface, picture, parts, part_shown, numbers=True)
        dots = led_points(center, radius, shown, parts)
        points = [point for _part, point in dots]
        dot_r = max(2, int(radius * 0.018))
        if points:
            # The wire comes from outside the target, straight to its first LED
            first = points[0]
            away = math.atan2(first[1] - center[1], first[0] - center[0]) if first != center else math.radians(-90)
            entry = (center[0] + math.cos(away) * radius * 1.32, center[1] + math.sin(away) * radius * 1.32)
            cshapes.line(surface, (200, 200, 205), entry, points[0], 2)
            if len(points) > 1:
                cshapes.lines(surface, (200, 200, 205), False, points, 1)
        for part, point in dots:
            lit = part_shown is None or part == part_shown
            # (a dark edge : seen on the cream parts too)
            cshapes.circle(surface, (20, 20, 24), point, dot_r + (2 if lit else 1))
            cshapes.circle(surface, (255, 255, 255) if lit else (120, 120, 125), point, dot_r + (1 if lit else 0))
        if step == 'start':
            # The segment the wire comes in by, and the way it goes round
            angle = segment_angle(shown['start'])
            outer = radius * (TIRE_RING[1] if shown['tire'] else 1.0)
            cshapes.polygon(surface, accent, ring_polygon(center, radius * 0.17, outer, angle - 9, angle + 9), 4)
        # The numbers of the LED : those lit now (drawn with them), else the first and the last LED
        small = pygame.font.Font(None, max(16, int(base * 0.03)))

        def numbered(group):
            numbers = sorted(chain[index][2] for index in group)
            text_shown = str(numbers[0]) if len(numbers) == 1 else f"{numbers[0]}-{numbers[-1]}"
            middle = points[group[len(group) // 2]]
            label = small.render(text_shown, True, (255, 255, 120))
            box = label.get_rect(midbottom=(middle[0], middle[1] - dot_r - 3))
            cshapes.rect(surface, (20, 20, 24), box.inflate(8, 4), border_radius=4)
            surface.blit(label, box)

        if not groups and chain:
            numbered([0])
            numbered([len(chain) - 1])
        # ---- the panel
        zones = {}

        def under(hint, top_y, colour=(200, 200, 205)):
            '''
            A text of the panel, on as many lines as needed from top_y : the y under it
            '''
            hint_font, hint_lines = wrap(screen, hint, int(base * 0.032), panel.width)
            for line in hint_lines:
                rendered = hint_font.render(line, True, colour)
                surface.blit(rendered, rendered.get_rect(midtop=(panel.centerx, top_y)))
                top_y += hint_font.get_linesize()
            return top_y

        button_h = int(min(panel.height * 0.2, base * 0.09))
        if kind in ('count', 'start'):
            value = shown[step]
            row_y = panel.y + int(panel.height * 0.15)
            unit = panel.width // 5
            label = str(value) if kind == 'start' else f"{value} LED"
            zones['minus'] = pygame.Rect(panel.x, row_y, unit, button_h)
            zones['plus'] = pygame.Rect(panel.right - unit, row_y, unit, button_h)
            screen.blit_text(label, panel.x + unit, row_y, panel.width - 2 * unit, button_h, color=text)
            for name, sign in (('minus', '-'), ('plus', '+')):
                cshapes.rect(surface, (60, 62, 68), zones[name], border_radius=12)
                screen.blit_text(sign, *zones[name], color=text)
            hint = translate('ledmap-touch') if kind == 'start' else translate('ledmap-zero') if step != 'tire' else translate('ledmap-no-tire')
            hy = under(hint, row_y + button_h + int(base * 0.03))
            if kind == 'start':
                under(translate('ledmap-sweep'), hy + int(base * 0.02), (255, 240, 150))
        elif kind == 'choice':
            options = choices[step]
            gap = int(base * 0.02)
            height = min(button_h, int((panel.height - gap * (len(options) - 1)) / len(options)))
            for index, (value, label) in enumerate(options):
                zone = pygame.Rect(panel.x, panel.y + index * (height + gap), panel.width, height)
                zones[value] = zone
                chosen = value == layout[step]
                cshapes.rect(surface, (36, 38, 44), zone, border_radius=14)
                cshapes.rect(surface, accent if chosen else (90, 92, 100), zone, 4 if chosen else 2, border_radius=14)
                label_font, label_lines = wrap(screen, translate(label), int(base * 0.032), zone.width - 24)
                line_h = label_font.get_linesize()
                ly = zone.centery - line_h * len(label_lines) // 2
                for line in label_lines:
                    rendered = label_font.render(line, True, text)
                    surface.blit(rendered, rendered.get_rect(midtop=(zone.centerx, ly)))
                    ly += line_h
            if part_shown is None:
                # (the wiring : what the real target must show)
                under(translate('ledmap-sweep'), zone.bottom + int(base * 0.03), (255, 240, 150))
        else:
            # The summary : the LED of each part, their total
            rows = []
            if shown['tire']:
                rows.append(f"{translate('ledmap-part-tire')} : {shown['tire']} × 20")
            rows += [f"{translate(f'ledmap-part-{name}')} : {shown[name]} × 20" for name in ('D', 'SO', 'T', 'SI')]
            rows += [f"{translate(f'ledmap-part-{name}')} : {shown[name]}" for name in ('SB', 'DB')]
            rows.append(translate('ledmap-total').replace('{total}', str(len(chain))).replace('{last}', str(max(len(chain) - 1, 0))))
            line_h = min(int(panel.height / (len(rows) + 0.5)), int(base * 0.06))
            row_font = screen.font(screen.defaultfontpath, int(line_h * 0.72))
            for index, row in enumerate(rows):
                rendered = row_font.render(row, True, text if index < len(rows) - 1 else (255, 255, 120))
                surface.blit(rendered, (panel.x, panel.y + index * line_h))
        for name, zone in zones.items():
            if focus == name:
                cshapes.rect(surface, (255, 255, 255), zone, 5, border_radius=14)
        if kind != 'choice':
            zones['next'] = next_button(screen, focused=focus == 'next', label='ledwiz-valid' if step == 'summary' else 'Next')
        zones['back'] = back_button(screen, focused=focus == 'back')
        screen.update_screen()
        still = surface.copy()
        # ---- the answers ; the LED lit one segment after the other meanwhile
        while True:
            key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'resize'], timeout=80)
            if key is False or key is None:
                if groups:
                    # The LED of one segment lit after the other
                    surface.blit(still, (0, 0))
                    group = groups[int((time.monotonic() - started) / period) % len(groups)]
                    for index in group:
                        cshapes.circle(surface, (255, 240, 120), points[index], dot_r + 4)
                    if part_shown is not None:
                        numbered(group)
                    screen.update_screen()
                continue
            break
        act = None
        if isinstance(key, tuple):
            hit = next((name for name, zone in zones.items() if zone.collidepoint(key)), None)
            if hit is None and step == 'start' and math.hypot(key[0] - center[0], key[1] - center[1]) > radius * 0.17:
                touched = segment_at(center, radius * (TIRE_RING[1] if shown['tire'] else 1.0), key)
                if touched not in (None, 'B'):
                    layout['start'] = touched
                continue
            if hit is None:
                continue
            focus, act = hit, hit
        elif key in cscreen.ESCAPE_KEYS:
            act = 'back'
        elif key in cscreen.ENTER_KEYS or key == 'space':
            act = focus
        elif key in cscreen.UP_KEYS + cscreen.DOWN_KEYS + cscreen.LEFT_KEYS + cscreen.RIGHT_KEYS:
            focus = screen.spatial_step(list(zones.items()), focus, key)
            continue
        else:
            continue
        if act == 'back':
            if position == 0:
                return BACK
            position -= 1
            focus = None
        elif act in ('minus', 'plus'):
            step_by = 1 if act == 'plus' else -1
            if step == 'start':
                order = list(ORDER)
                layout['start'] = order[(order.index(layout['start']) + step_by) % 20]
            else:
                layout[step] = max(0, min(LEDMAP_MOST[step], layout[step] + step_by))
        elif act == 'next':
            if step == 'summary':
                return layout
            position += 1
            focus = None
        elif kind == 'choice' and act is not None:
            layout[step] = act
            position += 1
            focus = None


def orientation_drawing(rotation):
    '''
    A drawing of the screen for an orientation : landscape, or portrait with the arrow of the way
    the screen was turned (90 : to the left, 270 : to the right) ; the picture in it upright
    '''
    def draw(surface, rect):
        white, grey, frame = (245, 245, 245), (110, 112, 120), (20, 21, 25)
        accent = (112, 200, 130)
        portrait = rotation in (90, 270)
        room = pygame.Rect(rect.x, rect.y, rect.width, int(rect.height * 0.86))
        if portrait:
            height = int(room.height * 0.7)
            width = min(int(height * 9 / 16), int(room.width * 0.42))
        else:
            width = int(room.width * 0.8)
            height = min(int(width * 9 / 16), int(room.height * 0.7))
        screen_rect = pygame.Rect(0, 0, width, height)
        screen_rect.center = (room.centerx, room.centery + int(room.height * (0.1 if portrait else 0.04)))
        # The foot, then the screen and its picture : a sky over a ground, an arrow upwards (its top)
        foot = pygame.Rect(0, 0, max(8, width // 3), max(6, rect.height // 22))
        foot.midtop = (screen_rect.centerx, screen_rect.bottom + max(6, rect.height // 30))
        cshapes.line(surface, grey, (screen_rect.centerx, screen_rect.bottom), foot.midtop, max(4, width // 14))
        cshapes.rect(surface, grey, foot, border_radius=foot.height // 2)
        cshapes.rect(surface, frame, screen_rect, border_radius=10)
        inner = screen_rect.inflate(-max(8, width // 12), -max(8, width // 12))
        pygame.draw.rect(surface, (40, 70, 120), inner)
        ground = pygame.Rect(inner.x, inner.y + inner.height * 3 // 4, inner.width, inner.height - inner.height * 3 // 4)
        pygame.draw.rect(surface, (40, 120, 70), ground)
        size = max(8, min(inner.width, inner.height) // 4)
        tip = (inner.centerx, inner.y + max(6, inner.height // 10))
        cshapes.polygon(surface, white, [tip, (tip[0] - size // 2, tip[1] + size // 2), (tip[0] + size // 2, tip[1] + size // 2)])
        pygame.draw.rect(surface, white, (tip[0] - size // 6, tip[1] + size // 2, max(3, size // 3), size))
        cshapes.rect(surface, white, screen_rect, 3, border_radius=10)
        if not portrait:
            return
        # The arrow of the turn : an arc over the screen, its point on the side it was turned to
        # (its ends beside the top of the screen, its middle over it, all inside the drawing)
        radius = int(min(room.width * 0.7, (screen_rect.y - rect.y) / 0.2))
        arc = pygame.Rect(0, 0, radius * 2, radius * 2)
        arc.center = (screen_rect.centerx, screen_rect.y + int(radius * 0.88))
        thickness = max(5, rect.height // 40)
        start, end = math.radians(55), math.radians(125)
        cshapes.arc(surface, accent, arc, start, end, thickness)
        # (the point : at the left end for a screen turned to the left, else at the right end)
        angle = end if rotation == 90 else start
        point = (arc.centerx + radius * math.cos(angle), arc.centery - radius * math.sin(angle))
        way = -1 if rotation == 90 else 1
        length = max(14, rect.height // 12)
        # (along the arc, the way it turns ; the tangent of the circle)
        tangent = (way * math.sin(angle), way * math.cos(angle))
        normal = (-tangent[1], tangent[0])
        head = (point[0] + tangent[0] * length * 0.6, point[1] + tangent[1] * length * 0.6)
        cshapes.polygon(surface, accent, [head,
                                              (point[0] + normal[0] * length * 0.5, point[1] + normal[1] * length * 0.5),
                                              (point[0] - normal[0] * length * 0.5, point[1] - normal[1] * length * 0.5)])
    return draw


class Turned:
    '''
    The screen of the wizard drawn as it will stand after a turn of the picture (degrees clockwise,
    as the firmware turns it : the orientation of the screen chosen, seen at once on the screen
    already turned) : drawn on a surface of the size turned, then turned onto the screen. The
    background : the one of the screen now, covering the size turned
    '''

    def __init__(self, screen, turn, background):
        self.screen = screen
        self.turn = turn % 360
        self.background = background
        self.size = None

    def __enter__(self):
        if not self.turn:
            return self
        screen = self.screen
        self.saved = (screen.screen, screen.res_x, screen.res_y, screen.res)
        width, height = (screen.res_y, screen.res_x) if self.turn % 180 else (screen.res_x, screen.res_y)
        self.size = (width, height)
        surface = pygame.Surface((width, height))
        if self.background is not None:
            ratio = max(width / self.background.get_width(), height / self.background.get_height())
            cover = pygame.transform.smoothscale(self.background, (int(self.background.get_width() * ratio) + 1,
                                                                   int(self.background.get_height() * ratio) + 1))
            surface.blit(cover, cover.get_rect(center=(width // 2, height // 2)))
        screen.screen = surface
        screen.res_x, screen.res_y = width, height
        screen.res = dict(screen.res, x=width, y=height)
        return self

    def __exit__(self, *_exc):
        if not self.turn:
            return False
        screen = self.screen
        drawn = screen.screen
        screen.screen, screen.res_x, screen.res_y, screen.res = self.saved
        screen.screen.blit(pygame.transform.rotate(drawn, -self.turn), (0, 0))
        return False

    def point(self, position):
        ''' A point of the screen (a touch, a click) : where it is on the picture turned '''
        if not self.turn or self.size is None:
            return position
        x, y = position
        width, height = self.size
        if self.turn == 90:
            return (y, height - 1 - x)
        if self.turn == 270:
            return (width - 1 - y, x)
        return (width - 1 - x, height - 1 - y)


def turned_notice(screen, turn, text, background, wait=4.0):
    ''' A message of the wizard, big, drawn as the screen will stand after the turn '''
    if background is not None:
        screen.screen.blit(background, (0, 0))
    with Turned(screen, turn, background):
        if not turn and background is None:
            screen.display_background()
        size = int(min(screen.res_x, screen.res_y) * 0.065)
        font, lines = wrap(screen, text, size, int(screen.res_x * 0.86))
        y = (screen.res_y - int(size * 1.15) * len(lines)) // 2
        for line in lines:
            rendered = font.render(line, True, (245, 247, 250))
            screen.screen.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, y)))
            y += int(size * 1.15)
    screen.update_screen()
    time.sleep(wait)


# The languages of the game (locales/) : their code, their name in their own language, their flag
LANGUAGES = (('fr_FR', 'Français', 'fr'), ('en_GB', 'English', 'gb'), ('de_DE', 'Deutsch', 'de'),
             ('es_ES', 'Español', 'es'), ('it_IT', 'Italiano', 'it'), ('nl_NL', 'Nederlands', 'nl'))
# Their stripes : vertical (fr, it) or horizontal (de, nl, es : its middle twice as high)
FLAG_STRIPES = {'fr': ('v', ((0, 85, 164), (255, 255, 255), (239, 65, 53))),
                'it': ('v', ((0, 146, 70), (255, 255, 255), (206, 43, 55))),
                'de': ('h', ((0, 0, 0), (221, 0, 0), (255, 206, 0))),
                'nl': ('h', ((174, 28, 40), (255, 255, 255), (33, 70, 139))),
                'es': ('h', ((170, 21, 27), (241, 191, 0), (241, 191, 0), (170, 21, 27)))}


# The language chosen in the wizard before a restart (the orientation of the screen) : the wizard
# goes on in it (raspydarts.py, before the texts are loaded), until it writes the configuration
LANGUAGE_CHOSEN = os.path.join(cpaths.user_dir(), 'langue-assistant')


def chosen_language():
    ''' The language chosen in the wizard before its restart (fr_FR...), None if none '''
    try:
        with open(LANGUAGE_CHOSEN, encoding='utf-8') as source:
            code = source.read().strip()
    except OSError:
        return None
    return code if code in [language for language, _name, _flag in LANGUAGES] else None


def keep_language(code):
    try:
        os.makedirs(os.path.dirname(LANGUAGE_CHOSEN), exist_ok=True)
        with open(LANGUAGE_CHOSEN, 'w', encoding='utf-8') as target:
            target.write(f'{code}\n')
    except OSError:
        pass


def forget_language():
    try:
        os.remove(LANGUAGE_CHOSEN)
    except OSError:
        pass


def flag_drawing(country):
    '''
    The flag of a language, drawn (3:2, framed) in the middle of its place
    '''
    def draw(surface, rect):
        width = min(rect.width, int(rect.height * 1.5))
        height = int(width / 1.5)
        flag = pygame.Rect(0, 0, width, height)
        flag.center = rect.center
        if country == 'gb':
            # The Union Jack : blue, the white then red diagonals, the white then red cross
            canvas = pygame.Surface(flag.size)
            canvas.fill((1, 33, 105))
            thick = max(4, height // 5)
            corners = ((0, 0), (width, height)), ((0, height), (width, 0))
            for start, end in corners:
                cshapes.line(canvas, (255, 255, 255), start, end, thick)
            for start, end in corners:
                cshapes.line(canvas, (200, 16, 46), start, end, max(2, thick // 3))
            pygame.draw.rect(canvas, (255, 255, 255), (width // 2 - thick // 2 - thick // 4, 0, thick + thick // 2, height))
            pygame.draw.rect(canvas, (255, 255, 255), (0, height // 2 - thick // 2 - thick // 4, width, thick + thick // 2))
            pygame.draw.rect(canvas, (200, 16, 46), (width // 2 - thick // 2, 0, thick, height))
            pygame.draw.rect(canvas, (200, 16, 46), (0, height // 2 - thick // 2, width, thick))
            surface.blit(canvas, flag)
        else:
            way, colors = FLAG_STRIPES[country]
            count = len(colors)
            for index, colour in enumerate(colors):
                if way == 'v':
                    part = pygame.Rect(flag.x + flag.width * index // count, flag.y,
                                       flag.width * (index + 1) // count - flag.width * index // count, flag.height)
                else:
                    part = pygame.Rect(flag.x, flag.y + flag.height * index // count, flag.width,
                                       flag.height * (index + 1) // count - flag.height * index // count)
                pygame.draw.rect(surface, colour, part)
        pygame.draw.rect(surface, (20, 21, 25), flag.inflate(4, 4), 3)
    return draw


def ask(screen, title, question, choices, back=True, initial=0, escape=None, leave_button=False, turns=None,
        columns=None, translated=True):
    '''
    A question of the wizard : the question big, its answers side by side (a drawing above the
    label of an answer when it has one), Retour. choices : [(value, label key, drawing or None)].
    Returns the value chosen, or BACK ; escape : the value Escape gives (else BACK when back) ;
    leave_button : Quitter in place of Retour (the first screen of the wizard), QUIT returned ;
    turns(value) : the screen drawn turned for the answer selected (degrees, see Turned) ;
    columns : the answers on rows of so many (else all on one row) ; translated : False when the
    labels are written as they are shown (the names of the languages, each in its own)
    '''
    gone = QUIT if leave_button else BACK
    back = back or leave_button
    from include import cscreen    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    selected = initial
    with_drawings = any(drawing for _value, _label, drawing in choices)
    # (the screen turned : its background taken once, as it is now)
    background = None
    if turns is not None:
        screen.display_background()
        background = screen.screen.copy()
    view = {'turn': turns(choices[initial][0]) if turns is not None else 0, 'now': None}

    def draw():
        if turns is not None and selected != BACK:
            view['turn'] = turns(choices[selected][0])
        if view['turn'] and background is not None:
            screen.screen.blit(background, (0, 0))
        turned = Turned(screen, view['turn'], background)
        view['now'] = turned
        with turned:
            zones, back_rect = paint()
        screen.update_screen()
        return zones, back_rect

    def paint():
        if not view['turn']:
            screen.display_background()
        screen.menu_header(translate(title))
        text = (245, 247, 250)
        accent = color(screen, 'menu-selected', (112, 156, 118))
        # (sizes from the smaller side : the same in portrait as in landscape)
        base = min(screen.res_x, screen.res_y)
        # The question, big, on as many lines as needed
        size = int(base * 0.065)
        font, lines = wrap(screen, translate(question), size, int(screen.res_x * 0.86))
        y = int(screen.res_y * 0.17)
        for line in lines:
            rendered = font.render(line, True, text)
            screen.screen.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, y)))
            y += int(size * 1.15)
        # The answers side by side (on rows of so many : columns)
        per_row = min(len(choices), columns or len(choices))
        rows = -(-len(choices) // per_row)
        gap = int(screen.res_x * 0.03)
        width = min(int(screen.res_x * 0.28), int((screen.res_x * 0.9 - gap * (per_row - 1)) / per_row))
        top = max(y + int(screen.res_y * 0.04), int(screen.res_y * (0.3 if with_drawings else 0.45)))
        height = int(base * (0.5 if with_drawings else 0.2))
        # (the rows between the question and Retour : above it, a small screen too, 640x480)
        height = min(height, int((screen.res_y * (0.84 if rows > 1 else 0.86) - top - gap * (rows - 1)) / rows))
        zones = {}
        for index, (_value, label, drawing) in enumerate(choices):
            row, column = divmod(index, per_row)
            in_row = min(per_row, len(choices) - row * per_row)
            left = int((screen.res_x - (width * in_row + gap * (in_row - 1))) / 2)
            rect = pygame.Rect(left + column * (width + gap), top + row * (height + gap), width, height)
            zones[index] = rect
            chosen = index == selected
            cshapes.rect(screen.screen, (36, 38, 44), rect, border_radius=18)
            cshapes.rect(screen.screen, accent if chosen else (90, 92, 100), rect, 7 if chosen else 2, border_radius=18)
            label_h = int(height * (0.26 if drawing else 1.0))
            if drawing:
                area = pygame.Rect(rect.x + 16, rect.y + 16, rect.width - 32, rect.height - label_h - 24)
                drawing(screen.screen, area)
            label_font, label_lines = wrap(screen, translate(label) if translated else label,
                                           int(base * (0.04 if drawing else 0.07)), rect.width - 30)
            line_h = label_font.get_linesize()
            label_y = rect.bottom - label_h + (label_h - line_h * len(label_lines)) // 2
            for line in label_lines:
                rendered = label_font.render(line, True, text)
                screen.screen.blit(rendered, rendered.get_rect(midtop=(rect.centerx, label_y)))
                label_y += line_h
        back_rect = back_button(screen, focused=selected == BACK, label='wizard-quit' if leave_button else 'wizard-back') if back else None
        return zones, back_rect

    zones, back_rect = draw()
    while True:
        key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'resize'])
        if isinstance(key, tuple):
            key = view['now'].point(key)
            if back_rect is not None and back_rect.collidepoint(key):
                return gone
            hit = next((index for index, rect in zones.items() if rect.collidepoint(key)), None)
            if hit is not None:
                return choices[hit][0]
            continue
        if key in cscreen.ESCAPE_KEYS:
            if escape is not None:
                return escape
            if back:
                return gone
            continue
        if key in cscreen.ENTER_KEYS or key == 'space':
            return gone if selected == BACK else choices[selected][0]
        if key in cscreen.UP_KEYS + cscreen.DOWN_KEYS + cscreen.LEFT_KEYS + cscreen.RIGHT_KEYS:
            # The closest answer in the direction, Retour with them (it was reached by Escape only)
            selected = screen.spatial_step(list(zones.items()) + [(BACK, back_rect)], selected, key)
        elif key != 'resize':
            continue
        zones, back_rect = draw()


# ---------------------------------------------------------------------------- the pins
# The 40 pins of the Raspberry as seen from above, its connector along the top edge : the outer
# row (even pins) above, the inner row (odd pins, pin 1 on the left) below. A number : a GPIO
# (its BCM number, as the settings keep it) ; else what the pin carries
HEADER = {1: '3V3', 2: '5V', 3: 2, 4: '5V', 5: 3, 6: 'GND', 7: 4, 8: 14, 9: 'GND', 10: 15,
          11: 17, 12: 18, 13: 27, 14: 'GND', 15: 22, 16: 23, 17: '3V3', 18: 24, 19: 10, 20: 'GND',
          21: 9, 22: 25, 23: 11, 24: 8, 25: 'GND', 26: 7, 27: 'ID', 28: 'ID', 29: 5, 30: 'GND',
          31: 6, 32: 12, 33: 13, 34: 'GND', 35: 19, 36: 16, 37: 26, 38: 20, 39: 'GND', 40: 21}
# What some GPIO are used for elsewhere (a hint under them) : the extension cards, the LED
PIN_HINTS = {2: 'I2C', 3: 'I2C', 10: 'LED', 12: 'LED', 18: 'LED', 21: 'LED'}
POWER_COLORS = {'5V': (200, 60, 60), '3V3': (230, 140, 50), 'GND': (16, 16, 18), 'ID': (70, 72, 80)}
PIN_COLUMNS = 20


def pick_pins(screen, title, item, names, others, initial=()):
    '''
    The pins of a list of wires (the outputs or the inputs of another card), one after the
    other : the pin of each wire touched on the connector of the Raspberry drawn (or chosen
    with the arrows). Terminer : no other wire ; Retour : the wire before (on the first : the
    step before). item : the key of the name of a wire ('pinwiz-out-item', a « {} » for its
    number) ; others : {pin : short name} of the pins already given (another list) ; initial :
    the pins of this list given before. Returns the pins in the order of the wires, or None
    '''
    from include import cscreen    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    chosen = [str(pin) for pin in initial][:len(names)]
    short = translate(item).format('').strip()[:1].upper()
    # The focus : ['pin', physical number], ['finish'] or ['back']
    focus = ['finish'] if chosen and len(chosen) >= len(names) else ['pin', 11]
    state = {'warning': None}

    def label(index):
        return translate(item).format(index + 1)

    def pin_rect(number):
        column = (number - 1) // 2
        row = 0 if number % 2 == 0 else 1
        gap = int(screen.res_x * 0.004)
        width = int((screen.res_x * 0.94 - gap * (PIN_COLUMNS - 1)) / PIN_COLUMNS)
        height = int(screen.res_y * 0.13)
        left = int((screen.res_x - (width * PIN_COLUMNS + gap * (PIN_COLUMNS - 1))) / 2)
        top = int(screen.res_y * 0.33)
        return pygame.Rect(left + column * (width + gap), top + row * (height + gap), width, height)

    def owner(pin):
        '''
        Who has this GPIO : a short name (this list : S3 ; another : what it gave), else None
        '''
        if str(pin) in chosen:
            return f'{short}{chosen.index(str(pin)) + 1}'
        return others.get(str(pin))

    def draw():
        screen.display_background()
        screen.menu_header(translate(title), translate('pinwiz-sub'))
        text = (245, 247, 250)
        grey = (170, 172, 180)
        accent = color(screen, 'menu-selected', (112, 156, 118))
        # The question : the wire of the moment (or all given)
        if state['warning']:
            question, tint = state['warning'], (235, 90, 90)
        elif len(chosen) < len(names):
            question, tint = translate('pinwiz-question').format(label(len(chosen))), text
        else:
            question, tint = translate('pinwiz-all'), accent
        font = screen.font(screen.defaultfontpath, int(screen.res_y * 0.06))
        rendered = font.render(question, True, tint)
        screen.screen.blit(rendered, rendered.get_rect(center=(screen.res_x // 2, int(screen.res_y * 0.255))))
        zones = {}
        # The connector : the board under it, then its 40 pins
        first, last = pin_rect(2), pin_rect(39)
        board = pygame.Rect(first.x - 14, first.y - 14, last.right - first.x + 28, last.bottom - first.y + 28)
        cshapes.rect(screen.screen, (29, 90, 56), board, border_radius=16)
        small = screen.font(screen.defaultfontpath, int(screen.res_y * 0.022))
        big = screen.font(screen.defaultfontpath, int(screen.res_y * 0.05))
        for number, what in HEADER.items():
            rect = pin_rect(number)
            focused = focus == ['pin', number]
            if isinstance(what, int):
                taken = owner(what)
                mine = str(what) in chosen
                fill = (52, 76, 62) if mine else ((44, 46, 52) if taken else (36, 38, 44))
                cshapes.rect(screen.screen, fill, rect, border_radius=10)
                border = (255, 255, 255) if focused else (accent if mine else (90, 92, 100))
                cshapes.rect(screen.screen, border, rect, 6 if focused else 2, border_radius=10)
                top = small.render('GPIO', True, grey)
                screen.screen.blit(top, top.get_rect(midtop=(rect.centerx, rect.y + 6)))
                value = big.render(str(what), True, text if not taken or mine else (130, 132, 140))
                screen.screen.blit(value, value.get_rect(center=(rect.centerx, rect.centery + 2)))
                under = taken or PIN_HINTS.get(what)
                if under:
                    hint = small.render(under, True, accent if mine else grey)
                    screen.screen.blit(hint, hint.get_rect(midbottom=(rect.centerx, rect.bottom - 5)))
                zones[('pin', number)] = rect
            else:
                inner = rect.inflate(-int(rect.width * 0.3), -int(rect.height * 0.45))
                cshapes.rect(screen.screen, POWER_COLORS[what], inner, border_radius=8)
                cshapes.rect(screen.screen, (90, 92, 100), inner, 1, border_radius=8)
                name = small.render(what, True, (230, 230, 230))
                screen.screen.blit(name, name.get_rect(center=inner.center))
        # The wires and their pins, in rows
        per_row = 8 if len(names) > 10 else max(1, len(names))
        rows = math.ceil(len(names) / per_row)
        gap = int(screen.res_x * 0.008)
        chip_w = int((screen.res_x * 0.8 - gap * (per_row - 1)) / per_row)
        chip_h = int(screen.res_y * 0.06)
        left = int((screen.res_x - (chip_w * per_row + gap * (per_row - 1))) / 2)
        top = int(screen.res_y * (0.66 if rows > 1 else 0.7))
        chip_font = screen.font(screen.defaultfontpath, int(screen.res_y * 0.032))
        for index in range(len(names)):
            row, column = divmod(index, per_row)
            rect = pygame.Rect(left + column * (chip_w + gap), top + row * (chip_h + gap), chip_w, chip_h)
            current = index == len(chosen)
            done = index < len(chosen)
            cshapes.rect(screen.screen, (52, 76, 62) if done else (36, 38, 44), rect, border_radius=chip_h // 2)
            cshapes.rect(screen.screen, (255, 255, 255) if current else (accent if done else (70, 72, 80)), rect,
                             4 if current else 2, border_radius=chip_h // 2)
            words = f"{label(index)} : {chosen[index]}" if done else label(index)
            rendered = chip_font.render(words, True, text if done or current else (150, 152, 160))
            screen.screen.blit(rendered, rendered.get_rect(center=rect.center))
        # Retour, the help, Terminer (once a wire has its pin)
        zones[('back',)] = back_button(screen, focused=focus == ['back'])
        screen.blit_text(translate('wizard-card-help'), int(screen.res_x * 0.2), int(screen.res_y * 0.89),
                         int(screen.res_x * 0.6), int(screen.res_y * 0.06), color=grey)
        rect = pygame.Rect(int(screen.res_x * 0.81), int(screen.res_y * 0.88), int(screen.res_x * 0.16), int(screen.res_y * 0.08))
        enabled = bool(chosen)
        focused = focus == ['finish']
        cshapes.rect(screen.screen, (60, 62, 68) if enabled else (44, 46, 52), rect, border_radius=14)
        cshapes.rect(screen.screen, (255, 255, 255) if focused else (110, 112, 120), rect, 5 if focused else 2, border_radius=14)
        screen.blit_text(translate('pinwiz-finish'), rect.x, rect.y, rect.width, rect.height,
                         color=(240, 240, 240) if enabled else (120, 122, 130))
        if enabled:
            zones[('finish',)] = rect
        screen.update_screen()
        return zones

    def give(number):
        '''
        This pin for the wire of the moment : refused when taken ; True : all given
        '''
        pin = HEADER[number]
        if len(chosen) >= len(names):
            return False
        if owner(pin):
            state['warning'] = translate('pinwiz-taken').format(pin, owner(pin))
            return False
        chosen.append(str(pin))
        return len(chosen) >= len(names)

    zones = draw()
    while True:
        key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'resize'])
        state['warning'] = None
        if isinstance(key, tuple):
            hit = next((name for name, rect in zones.items() if rect.collidepoint(key)), None)
            if hit is None:
                continue
            focus[:] = list(hit)
            key = 'enter'
        validate = key in cscreen.ENTER_KEYS or key in ('enter', 'space')
        if key in cscreen.ESCAPE_KEYS or (validate and focus == ['back']):
            # Retour : the wire before (its pin given again), on the first : the step before
            if not chosen:
                return None
            chosen.pop()
            if not chosen and focus == ['finish']:
                focus[:] = ['back']
        elif validate:
            if focus == ['finish'] and chosen:
                return chosen
            if focus[0] == 'pin' and give(focus[1]):
                return chosen
        elif key in cscreen.UP_KEYS + cscreen.DOWN_KEYS + cscreen.LEFT_KEYS + cscreen.RIGHT_KEYS:
            # The closest GPIO or button drawn in the direction (the edges went nowhere, up from
            # the buttons always onto pin 11) ; right and left in reading order : the outer row,
            # the inner one, then Retour and Terminer
            focus[:] = list(screen.spatial_step(list(zones.items()), tuple(focus), key))
        elif key != 'resize':
            continue
        zones = draw()


# ---------------------------------------------------------------------------- the LED
# The only GPIO of a Raspberry for the LED (as the LED servers take them)
LED_PINS = ('10', '12', '18', '21')
NO_LED = '0'
# The target tried with this many LED (more than any target has : the others are not there)
TARGET_TEST_LEDS = 300
LED_DMA = {'target': 10, 'strip': 9}
# GPIO sharing the same generator (PWM0) : the other one put back as an input before a try,
# else the signal came out on it too (the strip on 12 lit when 18 was tried)
PWM_SIBLINGS = {'12': ('18',), '18': ('12',)}


class LedTester:
    '''
    addons/Leds_Test.py run with sudo on the pin tried : its orders sent on its stdin
    '''

    def __init__(self, logs):
        self.logs = logs
        self.process = None
        self.pin = None

    def start(self, pin, count, brightness, kind, dma, release=()):
        import subprocess    # pylint: disable=import-outside-toplevel
        self.stop()
        script = os.path.join(cpaths.ROOT_DIR, 'addons', 'Leds_Test.py')
        try:
            self.process = subprocess.Popen(['sudo', 'python3', script, str(pin), str(count), str(brightness), kind, str(dma),
                                             ','.join(release)],
                                            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True)
            self.pin = pin
            self.logs.info(f"Wizard : LED tried on GPIO {pin} ({count} LED, {brightness} %, {kind})")
        except OSError as error:
            self.logs.error(f"Wizard : LED not tried ({error})")
            self.process = None

    def send(self, order):
        if self.process is None or self.process.poll() is not None:
            return
        try:
            self.process.stdin.write(order + '\n')
            self.process.stdin.flush()
        except OSError:
            pass

    def stop(self):
        if self.process is not None:
            self.send('quit')
            try:
                self.process.wait(timeout=3)
            except Exception:    # pylint: disable=broad-except
                self.process.kill()
        self.process = None
        self.pin = None


def bar_track(rect):
    '''
    The part of the brightness bar where the knob goes (the same for the drawing and a touch)
    '''
    # The knob's centre goes from one end to the other, the knob staying in the bar
    height = rect.height - 8
    return pygame.Rect(rect.x + 4 + height // 2, rect.y + 4, rect.width - 8 - height, height)


def number(value, default):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def setup_leds(screen, kind, taken, current):
    '''
    The LED of the target (kind 'target') or of the strip ('strip') : the GPIO tried at a touch
    (a rainbow on it), the order of the colours (all red : red if it is the right one), the
    brightness (seen at once), the number of LED of the strip. taken : GPIO used elsewhere.
    current : {'pin', 'bri', 'typ', 'nbr'}. Returns the same, pin '0' for none ; None : Escape
    '''
    from include import cscreen    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    # The buttons on a GPIO of the Raspberry (Raspberry.busy_gpio leaves them aside) : taken too, never
    # offered for the LED nor put low as the other GPIO of the generator (PWM0 : 12 and 18) ; a button on
    # GPIO 18 was read pressed as soon as the strip was tried on GPIO 12, and banned
    buttons = [str(pin) for key, pin in (getattr(screen.rpi, 'pins', None) or {}).items() if str(key).startswith('PIN_')]
    taken = list(taken) + [pin for pin in buttons if pin not in taken]
    values = {'pin': str(current.get('pin') or NO_LED), 'bri': max(1, min(100, number(current.get('bri'), 50))),
              'typ': current.get('typ') if current.get('typ') in ('rgb', 'grb') else 'grb',
              'nbr': number(current.get('nbr'), 60)}
    if values['nbr'] <= 0:
        # No strip set yet (a new configuration : 0) : a usual length to start from
        values['nbr'] = 60
    if values['bri'] <= 1 and str(current.get('bri')).startswith('0.'):
        values['bri'] = int(float(current.get('bri')) * 100)
    if values['pin'] not in LED_PINS:
        values['pin'] = NO_LED
    tester = LedTester(screen.logs)
    red_said = False

    def count():
        return values['nbr'] if kind == 'strip' else TARGET_TEST_LEDS

    def try_pin():
        if values['pin'] == NO_LED:
            tester.stop()
        else:
            release = [pin for pin in PWM_SIBLINGS.get(values['pin'], ()) if pin not in taken]
            tester.start(values['pin'], count(), values['bri'], values['typ'], LED_DMA[kind], release)

    # The rows : (name, [items]) ; an item : (action, label)
    rows = [('pin', [(pin, f'GPIO {pin}') for pin in LED_PINS] + [(NO_LED, translate('ledwiz-none'))]),
            ('typ', [('rgb', 'RGB'), ('grb', 'GRB')]),
            ('bri', [('bri-', '-'), ('bri', ''), ('bri+', '+')])]
    if kind == 'strip':
        rows.append(('nbr', [('nbr-100', '-100'), ('nbr-10', '-10'), ('nbr-', '-'), ('nbr', ''), ('nbr+', '+'),
                             ('nbr+10', '+10'), ('nbr+100', '+100')]))
    rows.append(('end', [('valid', translate('ledwiz-valid'))]))

    def disabled(row, action):
        if row == 'pin':
            return action in taken
        return row in ('typ', 'bri', 'nbr') and values['pin'] == NO_LED

    # The focus first on the output chosen, else on the first one free
    pins = [action for action, _label in rows[0][1]]
    free = [index for index, action in enumerate(pins) if not disabled('pin', action)]
    # (row, column) of a box, or 'back'
    focus = (0, pins.index(values['pin']) if values['pin'] in pins and not disabled('pin', values['pin']) else free[0])

    def draw():
        screen.display_background()
        screen.menu_header(translate('ledwiz-target' if kind == 'target' else 'ledwiz-strip'),
                           translate('ledwiz-red') if red_said else translate('ledwiz-sub'))
        surface = screen.screen
        accent = color(screen, 'menu-selected', (112, 156, 118))
        white = screen.text_on_background()
        top = int(screen.res_y * 0.26)
        row_h = int(screen.res_y * 0.6 / len(rows))
        label_x, label_w = int(screen.res_x * 0.05), int(screen.res_x * 0.25)
        start_x, area_w = int(screen.res_x * 0.32), int(screen.res_x * 0.63)
        zones = {}
        for row_index, (row, items) in enumerate(rows):
            y = top + row_index * row_h
            height = int(row_h * 0.7)
            if row != 'end':
                screen.blit_text(translate(f'ledwiz-{row}'), label_x, y, label_w, height, color=white, align='Left')
            if row in ('bri', 'nbr'):
                widths = {'bri-': 0.12, 'bri': 0.6, 'bri+': 0.12, 'nbr-100': 0.12, 'nbr-10': 0.1, 'nbr-': 0.08, 'nbr': 0.2,
                          'nbr+': 0.08, 'nbr+10': 0.1, 'nbr+100': 0.12}
            elif row == 'end':
                widths = {'valid': 0.36}
            else:
                widths = {action: min(0.18, 0.9 / len(items)) for action, _label in items}
            x = start_x
            if row == 'end':
                # Valider : twice as wide, in the middle of the screen
                x = int((screen.res_x - area_w * 0.36) / 2)
            for col_index, (action, label) in enumerate(items):
                width = int(area_w * widths[action])
                rect = pygame.Rect(x, y, width, height)
                x += width + int(area_w * 0.02)
                zones[(row_index, col_index)] = rect
                off = disabled(row, action)
                chosen = (row == 'pin' and values['pin'] == action) or (row == 'typ' and values['typ'] == action)
                focused = focus == (row_index, col_index)
                fill = (60, 62, 68) if not off else (34, 35, 38)
                if chosen:
                    fill = accent
                text = screen.text_on((40, 42, 48) if action == 'nbr' else fill)
                if action == 'bri':
                    # The bar : filled from its left end up to the knob, which carries the value
                    # (a touch puts it there)
                    cshapes.rect(surface, (40, 42, 48), rect, border_radius=height // 2)
                    track = bar_track(rect)
                    knob_r = track.height // 2
                    knob_x = track.x + int(track.width * values['bri'] / 100)
                    filled = pygame.Rect(track.x - knob_r, track.y, knob_x - track.x + 2 * knob_r, track.height)
                    cshapes.rect(surface, accent if not off else (70, 70, 70), filled, border_radius=knob_r)
                    cshapes.circle(surface, (255, 255, 255) if not off else (110, 110, 115), (knob_x, track.centery), knob_r)
                    # The value in the knob (it hid it)
                    screen.blit_text(str(values['bri']), knob_x - knob_r, rect.centery - knob_r, knob_r * 2, knob_r * 2,
                                     color=(20, 20, 24))
                    label = ''
                elif action == 'nbr':
                    cshapes.rect(surface, (40, 42, 48), rect, border_radius=12)
                    label = str(values['nbr'])
                else:
                    cshapes.rect(surface, fill, rect, border_radius=12)
                cshapes.rect(surface, (255, 255, 255) if focused else (90, 92, 100), rect, 5 if focused else 2, border_radius=12)
                screen.blit_text(label, rect.x, rect.y, rect.width, rect.height, color=text if not off else (110, 110, 115))
        zones['back'] = back_button(screen, focused=focus == 'back')
        screen.update_screen()
        return zones

    def reachable():
        '''
        The boxes the arrows go to, as drawn : not the outputs greyed (taken), nor the settings
        without output, nor the bar and the number (Entrée does nothing on them : their - and +
        change them) ; Retour with them
        '''
        items = []
        for place, rect in zones.items():
            if place != 'back':
                row, items_of_row = rows[place[0]]
                action = items_of_row[place[1]][0]
                # (the box touched last kept : the arrows go on from it)
                if (disabled(row, action) or action in ('bri', 'nbr')) and place != focus:
                    continue
            items.append((place, rect))
        return items

    def act(row_index, col_index):
        '''
        An item chosen : what it does ; True : the form is done
        '''
        nonlocal red_said
        row, items = rows[row_index]
        action = items[col_index][0]
        if disabled(row, action):
            return False
        if row == 'pin':
            values['pin'] = action
            red_said = False
            try_pin()
        elif row == 'typ':
            values['typ'] = action
            tester.send(f'type {action}')
            tester.send('red')
            red_said = True
        elif action in ('bri-', 'bri+'):
            values['bri'] = max(1, min(100, values['bri'] + (1 if action == 'bri+' else -1)))
            tester.send(f"bri {values['bri']}")
        elif action.startswith('nbr') and action != 'nbr':
            step = {'nbr-100': -100, 'nbr-10': -10, 'nbr-': -1, 'nbr+': 1, 'nbr+10': 10, 'nbr+100': 100}[action]
            values['nbr'] = max(1, min(1000, values['nbr'] + step))
            tester.send(f"count {values['nbr']}")
        elif action == 'valid':
            return True
        return False

    zones = draw()
    try:
        # The GPIO already set lit at once (its rainbow seen without touching it again)
        if values['pin'] != NO_LED:
            try_pin()
        while True:
            key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'resize'])
            if isinstance(key, tuple):
                hit = next((place for place, rect in zones.items() if rect.collidepoint(key)), None)
                if hit is None:
                    continue
                if hit == 'back':
                    return None
                focus = hit
                row, items = rows[hit[0]]
                if items[hit[1]][0] == 'bri':
                    # A touch on the bar : the brightness of this place (the knob comes there)
                    track = bar_track(zones[hit])
                    values['bri'] = max(1, min(100, round((key[0] - track.x) * 100 / max(track.width, 1))))
                    tester.send(f"bri {values['bri']}")
                elif act(*hit):
                    break
            elif key in cscreen.ESCAPE_KEYS:
                return None
            elif key in cscreen.ENTER_KEYS or key == 'space':
                if focus == 'back':
                    return None
                if act(*focus):
                    break
            elif key in cscreen.UP_KEYS + cscreen.DOWN_KEYS + cscreen.LEFT_KEYS + cscreen.RIGHT_KEYS:
                # The arrows move the selection between the boxes drawn, Entrée does what the box
                # does (on Luminosité and Nombre, right and left changed the value and did not
                # move ; up and down kept the number of the column ; Retour never reached)
                focus = screen.spatial_step(reachable(), focus, key)
            elif key != 'resize':
                continue
            zones = draw()
    finally:
        tester.stop()
    if values['pin'] == NO_LED:
        return {'pin': NO_LED, 'bri': 0, 'typ': 'grb', 'nbr': 0}
    return values


# ---------------------------------------------------------------------------- the buttons
def function_label(screen, name):
    return screen.lang.translate(WIZARD_LABELS.get(name, name))


def segment_at(center, radius, position):
    '''
    The number of the target under a position (in the ring of the numbers' segments), or 'B'
    for the bull, None elsewhere
    '''
    dx, dy = position[0] - center[0], position[1] - center[1]
    distance = math.hypot(dx, dy)
    if distance <= radius * 0.26:
        return 'B'
    if distance > radius:
        return None
    angle = (math.degrees(math.atan2(dy, dx)) + 90 + 9) % 360
    return ORDER[int(angle // 18)]


def pill(screen, text, center_x, center_y, height, fill, text_color, align, max_width=None):
    '''
    A label on a dark rounded box (readable on any background) ; its rectangle. max_width : its
    text smaller to stay within (the edge of a screen in portrait)
    '''
    size = int(height * 0.8)
    font = screen.font(screen.defaultfontpath, size)
    if max_width is not None and font.size(text)[0] + height > max_width:
        size = max(int(size * (max_width - height) / max(font.size(text)[0], 1)), int(height * 0.35))
        font = screen.font(screen.defaultfontpath, size)
    width = font.size(text)[0] + height
    if align == 'Left':
        rect = pygame.Rect(int(center_x), int(center_y - height / 2), width, height)
    elif align == 'Right':
        rect = pygame.Rect(int(center_x - width), int(center_y - height / 2), width, height)
    else:
        rect = pygame.Rect(int(center_x - width / 2), int(center_y - height / 2), width, height)
    cshapes.rect(screen.screen, fill, rect, border_radius=height // 2)
    rendered = font.render(text, True, text_color)
    screen.screen.blit(rendered, rendered.get_rect(center=rect.center))
    return rect


def draw_buttons(screen, assigned, detected, selected, found, blink=True):
    '''
    The screen of the buttons : the target in the middle, as big as the screen allows, each
    function on its segment in a big label (with the pin of its button once set) ; the button
    detected in a band over the header. found : what is read (« 2 MCP boards », « 12 free GPIO »).
    A button on A7 / B7 : taken, with a warning (output_only_pin)
    '''
    translate = screen.lang.translate
    screen.display_background()
    # (a button detected : its band alone, the header under it showed at its edges in portrait)
    if detected is None:
        screen.menu_header(translate('btnwiz-press'), translate('btnwiz-press-sub'))
    surface = screen.screen
    accent = color(screen, 'menu-selected', (112, 156, 118))
    text = (245, 247, 250)
    top = int(screen.res_y * 0.19)
    area_h = int(screen.res_y * 0.985) - top
    center = (screen.res_x // 2, top + area_h // 2)
    # The outer labels (1.4 times the radius) just inside the area ; in portrait, the target as
    # wide as leaves room to the labels on its sides (from the height only, they went off the
    # screen). The sizes from the small side of the screen
    unit = min(screen.res_x, screen.res_y)
    radius = int(min(area_h * 0.355, screen.res_x * 0.225))
    margin = int(screen.res_x * 0.01)
    zones = {}
    # The target : the numbers' segments, those of the functions coloured, the bull (done)
    for index, number in enumerate(ORDER):
        start = math.radians(-90 - 9 + index * 18)
        end = start + math.radians(18)
        points = [center] + [(center[0] + radius * math.cos(start + (end - start) * step / 6),
                              center[1] + radius * math.sin(start + (end - start) * step / 6)) for step in range(7)]
        function = BUTTON_SEGMENTS.get(number)
        if function is None:
            fill = (46, 48, 54) if index % 2 else (30, 32, 36)
        elif function in assigned:
            fill = accent
        else:
            fill = (70, 110, 180)
        cshapes.polygon(surface, fill, points)
        cshapes.polygon(surface, (15, 15, 18), points, 2)
        if function is not None and selected < len(FUNCTIONS) and FUNCTIONS[selected] == function:
            cshapes.polygon(surface, (255, 255, 255), points, 6)
        middle = math.radians(-90 + index * 18)
        # Its number, big (near the outer edge, where the segment is wide)
        size = int(radius * 0.17)
        number_pos = (center[0] + radius * 0.8 * math.cos(middle), center[1] + radius * 0.8 * math.sin(middle))
        font = screen.font(screen.defaultfontpath, size)
        rendered = font.render(str(number), True, text)
        surface.blit(rendered, rendered.get_rect(center=(int(number_pos[0]), int(number_pos[1]))))
        if function is not None:
            # Its label outside the target, one in two further out (they do not overlap)
            label = function_label(screen, function)
            if function in assigned:
                label = f"{label}  {assigned[function]}"
            far = radius * (1.13 if index % 2 == 0 else 1.4)
            label_x = center[0] + far * math.cos(middle)
            label_y = center[1] + far * math.sin(middle)
            align = 'Left' if math.cos(middle) > 0.25 else ('Right' if math.cos(middle) < -0.25 else 'Center')
            # An arrow from the label to the outer edge of its segment
            line_color = accent if function in assigned else (230, 232, 240)
            tip = (center[0] + radius * 1.01 * math.cos(middle), center[1] + radius * 1.01 * math.sin(middle))
            cshapes.line(surface, line_color, (label_x, label_y), tip, 4)
            head = radius * 0.06
            back = (tip[0] + head * math.cos(middle), tip[1] + head * math.sin(middle))
            side = (-math.sin(middle) * head * 0.6, math.cos(middle) * head * 0.6)
            cshapes.polygon(surface, line_color, [tip, (back[0] + side[0], back[1] + side[1]), (back[0] - side[0], back[1] - side[1])])
            if align == 'Left':
                room = screen.res_x - margin - label_x
            elif align == 'Right':
                room = label_x - margin
            else:
                room = 2 * min(label_x - margin, screen.res_x - margin - label_x)
            rect = pill(screen, label, label_x, label_y, int(unit * 0.05),
                        accent if function in assigned else (20, 22, 28), text, align, int(room))
            zones[FUNCTIONS.index(function)] = rect
    # The bull : Terminer, written big
    bull = int(radius * 0.26)
    cshapes.circle(surface, (190, 40, 40) if selected != len(FUNCTIONS) else (230, 80, 80), center, bull)
    if selected == len(FUNCTIONS):
        cshapes.circle(surface, (255, 255, 255), center, bull, 5)
    screen.blit_text(translate('btnwiz-finish'), center[0] - int(bull * 0.9), center[1] - bull // 2, int(bull * 1.8), bull,
                     color=text)
    screen.blit_text(found, int(screen.res_x * 0.02), top, int(screen.res_x * 0.3), int(screen.res_y * 0.04),
                     color=(200, 202, 210), align='Left')
    # The button detected : a band over the header, blinking
    if detected is not None:
        band_h = int(unit * 0.12)
        band = pygame.Rect(int(screen.res_x * 0.04), int(screen.res_y * 0.035), int(screen.res_x * 0.92), band_h)
        cshapes.rect(surface, accent if blink else (200, 140, 30), band, border_radius=band_h // 2)
        screen.blit_text(translate('btnwiz-detected').replace('{pin}', detected), band.x, band.y, band.width, band.height,
                         color=(10, 10, 12))
        # What else can be done, small, under it
        hint = pygame.Rect(band.x, band.bottom, band.width, max(min(int(unit * 0.05), top - band.bottom - 4), 12))
        screen.blit_text(translate('btnwiz-detected-sub'), hint.x, hint.y, hint.width, hint.height, color=(200, 202, 210))
        # On A7 / B7 : taken, the advice to move it if it goes wrong, under the band
        # On A7 / B7 : taken, the advice to move it if it goes wrong, in the free corner at the
        # top right (under the band : over the labels of the target)
        if output_only_pin(detected):
            # (portrait : the whole width under the band, the target fills the width)
            unit = min(screen.res_x, screen.res_y)
            portrait = screen.res_y > screen.res_x
            width = band.width if portrait else int(screen.res_x * 0.29)
            pad = int(unit * 0.012)
            font, lines = wrap(screen, translate('btnwiz-output-pin-sub').replace('{pin}', detected),
                               int(unit * 0.03), width - 2 * pad)
            line_h = font.get_linesize()
            advice = pygame.Rect(band.x if portrait else screen.res_x - width - int(screen.res_x * 0.012),
                                 hint.bottom + pad if portrait else top, width, line_h * len(lines) + 2 * pad)
            cshapes.rect(surface, (22, 22, 26), advice, border_radius=pad)
            cshapes.rect(surface, (255, 186, 32), advice, 2, border_radius=pad)
            for index, line in enumerate(lines):
                rendered = font.render(line, True, (255, 186, 32))
                surface.blit(rendered, (advice.x + pad, advice.y + pad + index * line_h))
    # Retour : after Terminer in the order of the arrows
    zones['back'] = back_button(screen, focused=selected == len(FUNCTIONS) + 1)
    screen.update_screen()
    return center, radius, zones


def read_segment(rpi, seen=None):
    '''
    A dart of the target ('S20', 'DB'...), None : none. seen : a set, each contact read logged once
    with its segment (a segment touched which did nothing on the screen : the contact read or not,
    known to the wiring of the card chosen or not)
    '''
    try:
        code = rpi.read_target(raw=True)
    except Exception as error:    # pylint: disable=broad-except
        if seen is not None and 'error' not in seen:
            seen.add('error')
            rpi.logs.error(f"Buttons : target not read ({error})")
        return None
    if not code:
        return None
    segment = rpi.keys.get(code)
    if seen is not None and code not in seen:
        seen.add(code)
        rpi.logs.info(f"Buttons : contact {code} of the target = {segment or 'unknown to the card chosen'}")
    return segment if isinstance(segment, str) and segment else None


def gpio_reader(screen, pins):
    '''
    The free GPIO of the Raspberry as inputs with their pull-up : a function giving the names of
    those pressed (« GPIO9 »), and the pins kept. A pin read low at rest (a shock sensor, whose
    output is low and goes high at a knock, as the game reads PIN_MISSDART) : pressed when high
    '''
    from include import craspberry    # pylint: disable=import-outside-toplevel
    gpio = craspberry.gpio
    kept = []
    for pin in pins:
        try:
            gpio.setup(pin, gpio.IN, pull_up_down=gpio.PUD_UP)
        except Exception:    # pylint: disable=broad-except
            continue
        kept.append(pin)
    time.sleep(0.05)
    low = {pin for pin in kept if not gpio.input(pin)}
    screen.logs.info(f"Buttons : free GPIO read {kept} (low at rest : {sorted(low)})")

    def pressed():
        found = set()
        for pin in kept:
            try:
                if bool(gpio.input(pin)) == (pin in low):
                    found.add(f'GPIO{pin}')
            except Exception:    # pylint: disable=broad-except
                pass
        return found
    # (the pins low at rest, known to learn_buttons : the shock sensor only)
    pressed.low = {f'GPIO{pin}' for pin in low}
    return pressed, kept


def output_only_pin(name):
    '''
    A7, B7 (C7, D7... of the other MCP boards) : outputs only on the MCP23017 made since 2022
    (Microchip datasheet) ; as inputs, a change while the board is read can disturb its I2C bus,
    a button there read wrongly (pressed all the time...). Most boards read them well : a button
    there is taken, the screen says to move it if it goes wrong
    '''
    name = str(name or '').upper()
    return len(name) == 2 and name[0].isalpha() and name[1] == '7'


def mcp_reader(screen, outputs):
    '''
    The inputs of the MCP boards (their pull-up) : a function giving the names of those pressed
    (« B3 »). outputs : the pins read low at rest (lights, toys, a shock sensor) : pressed when
    they go high (the shock sensor at a knock, as the game reads PIN_MISSDART ; a light or a toy
    stays low)
    '''
    gpio = screen.rpi.gpio
    chips = list(gpio.chips)
    names = [gpio.pins_of(index) for index in range(len(chips))]

    def pressed():
        found = set()
        for index, chip in enumerate(chips):
            try:
                value = chip.gpio
            except OSError:
                continue
            for bit in range(16):
                name = names[index][bit]
                if bool(value & (1 << bit)) == (name in outputs):
                    found.add(name)
        return found
    return pressed, chips


def learn_buttons(screen, outputs=(), gpio_pins=None):
    '''
    The buttons learnt by pressing them : {PIN_UP: 'A0', ...} on the MCP boards, or, gpio_pins
    given (no MCP board), {PIN_UP: 'GPIO9', ...} on these free GPIO of the Raspberry. None : left,
    nothing changed. outputs : the MCP pins read low at rest (lights, toys), not buttons
    '''
    translate = screen.lang.translate
    if gpio_pins is None:
        read_pressed, chips = mcp_reader(screen, outputs)
        found = translate('btnwiz-mcp').replace('{count}', str(len(chips)))
    else:
        read_pressed, kept = gpio_reader(screen, gpio_pins)
        found = translate('btnwiz-gpio-free').replace('{count}', str(len(kept)))
    # The pins low at rest (a shock sensor : high at a knock) : a button there would be read as held
    # all the time in the game, which reads the buttons low when pressed ; they are only for the
    # dart missed (PIN_MISSDART, read the other way round)
    low_at_rest = set(outputs) if gpio_pins is None else set(getattr(read_pressed, 'low', ()))
    assigned = {}
    detected = None
    selected = 0
    pressed_before = read_pressed()
    last_blink = True
    # What the target is read with (a segment touched which did nothing : see read_segment)
    seen = set()
    screen.logs.info(f"Buttons : target read on inputs {list(screen.rpi.inputs)}, outputs {list(screen.rpi.outputs)}, "
                     f"{len(screen.rpi.keys)} contacts known, reader {'on' if screen.rpi.target_reader is not None else 'off'}")
    center, radius, zones = draw_buttons(screen, assigned, detected, selected, found)

    def assign(function):
        nonlocal detected
        if detected in low_at_rest and function != 'PIN_MISSDART':
            screen.logs.warning(f"Buttons : {detected} low at rest (a shock sensor), not {function}")
            screen.message([translate('btnwiz-low-pin').replace('{pin}', str(detected))], 3500,
                           screen.colorset.get('menu-ko'), 'middle', 'big')
            detected = None
            return
        for other in [name for name, pin in assigned.items() if pin == detected]:
            del assigned[other]
        assigned[function] = detected
        # (no sound : the function written by the button is seen ; the shot of Blaster was harsh)
        screen.logs.info(f"Buttons : {detected} = {function}")
        detected = None

    while True:
        changed = False
        # A button pressed : an input read low (its pull-up), a new one
        pressed = read_pressed()
        new = sorted(pressed - pressed_before)
        pressed_before = pressed
        # (a real button first : the knock a press gives the cabinet does not take its place on the
        # shock sensor, low at rest)
        new = sorted(new, key=lambda pin: pin in low_at_rest)
        if new and not (new[0] in low_at_rest and detected is not None and detected not in low_at_rest):
            detected = new[0]
            changed = True
        # A dart : the function of the button detected ; SB / DB : done
        segment = read_segment(screen.rpi, seen)
        if segment in ('SB', 'DB'):
            return assigned
        if segment and detected is not None:
            try:
                function = BUTTON_SEGMENTS.get(int(segment[1:]))
            except ValueError:
                function = None
            if function is not None:
                assign(function)
                changed = True
        # Keyboard, mouse, touch
        for key in keys_of_events(screen):
            if isinstance(key, tuple):
                hit = next((index for index, rect in zones.items() if rect.collidepoint(key)), None)
                if hit == 'back':
                    return None
                if hit is None:
                    number = segment_at(center, radius, key)
                    if number == 'B':
                        return assigned
                    if number in BUTTON_SEGMENTS:
                        hit = FUNCTIONS.index(BUTTON_SEGMENTS[number])
                if hit is not None:
                    selected = hit
                    key = 'enter'
                else:
                    continue
            if key == 'escape':
                if detected is None:
                    return None
                detected = None
            elif key in ('up', 'left'):
                # Round the target, then Terminer (the bull), then Retour (it was reached by
                # Escape only)
                selected = (selected - 1) % (len(FUNCTIONS) + 2)
            elif key in ('down', 'right'):
                selected = (selected + 1) % (len(FUNCTIONS) + 2)
            elif key == 'enter':
                if selected == len(FUNCTIONS) + 1:
                    return None
                if selected == len(FUNCTIONS):
                    return assigned
                if detected is not None:
                    assign(FUNCTIONS[selected])
            changed = True
        blink = int(time.monotonic() * 2) % 2 == 0
        if detected is not None and blink != last_blink:
            changed = True
        last_blink = blink
        if changed:
            center, radius, zones = draw_buttons(screen, assigned, detected, selected, found, blink)
        time.sleep(POLL)
