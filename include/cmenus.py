"""
Menus described by files (docs/menu/menus.md) : the defaults of the game, then the menus of
the theme chosen (themes/<theme>/menu/menus.yaml). What a menu shows, in which order, with which look,
which shortcuts, and the action of each button
"""

import copy
import os
import shutil
import time

from include import cpaths

try:
    import yaml
    LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
except ImportError:    # the menus of the game (defaults.yaml) cannot be read either
    yaml = None
    LOADER = None

DEFAULTS_FILE = os.path.join(cpaths.ROOT_DIR, 'menus', 'defaults.yaml')
FILE_NAME = 'menus.yaml'
# The menus of a theme : in its folder menu (themes/<theme>/menu/menus.yaml), its images in
# its folder images ; several themes, several menus
THEME_FILE = os.path.join('menu', FILE_NAME)

# Actions known by the game, and what the menu returns to the main loop for each of them.
# A file cannot invent an action : an unknown one is ignored
# Buttons of the files which replace older ones : a file which still has one of the older ones
# keeps it (it opens the same screen), the new one is not added to it
REPLACES = {'network': ('netjoin', 'netcreate')}
# Buttons whose screen is now a part of another one : in a file (a theme made before), the button becomes
# the new one, at its place and with its look {action : (new id, new action, its text before, its new text)}
REPLACED = {'favorite_servers': ('online-settings', 'online_settings', 'favorites-servers', 'online-settings')}

ACTIONS = {
    'local_game': 'local',
    'network': 'network',
    # Panel of the players online (a button placed by the editor) : validated, Partie en réseau
    'online_players': 'network',
    # Before the online games screen (a file may still have them) : they open it as well
    'network_join': 'netjoin',
    'network_create': 'netcreate',
    'trophies': 'trophees',
    'gallery': 'gallery',
    # Lecteur MP3 (include/cmusic.py)
    'mp3': 'mp3',
    'infos': 'infos',
    'restart': 'restart',
    'desktop': 'quit',
    'shutdown': 'shutdown',
    'favorite_players': 'firstnames',
    'favorite_games': 'games',
    'customization': 'customization',
    'animations': 'animations',
    # Banque de prénoms (a theme of before) : Mes joueurs
    'players_bank': 'firstnames',
    'backups': 'backups',
    'exhibition': 'exhibition',
    'raspy2dmd': 'raspy2dmd',
    # Autodarts : its cameras read the darts (include/cautodartsmenu.py)
    'autodarts': 'autodarts',
    # Cible Bluetooth : an electronic board (GranBoard, ED900...) (include/cgranboardmenu.py, raspydarts_granboard.py)
    'granboard': 'granboard',
    # ChtiMISS : a piezo sensor counts the darts out of the target (include/cchtimissmenu.py)
    'chtimiss': 'chtimiss',
    # Commande vocale : the game listens to a microphone (include/cvoicemenu.py)
    'voice': 'voice',
    # What concerns the online games (include/conlinemenu.py)
    'online_settings': 'online-settings',
    'edit_screens': 'edit-screens',
    'usb_pads': 'usb-pads',
    'button_leds': 'button-leds',
    'coins': 'coins',
    'update': 'update',
    # A network game waiting in the background : its screen again (include/cnetwait.py)
    'netresume': 'netresume',
    'back': 'escape',
    'setup_buttons': 'setup-buttons',
    'setup_pins_leds': 'setup-pinleds',
    'setup_leds': 'setup-leds',
    'setup_segment_colors': 'setup-couleurs-segments',
    'setup_camera': 'setup-cam',
    # The card and the reading of the darts, the LED of the target : the screens of the wizard
    # (include/ccheck.py edit, Screen.wizard_part)
    'setup_card': 'setup-card',
    'setup_target_leds': 'setup-target-leds',
    'test_buttons': 'test-buttons',
    'test_target': 'test-target',
    'test_toys': 'test-toys',
    'reset': 'reset',
}
# Paramètres and Paramétrage : their buttons are important. A button of the game which a theme
# does not name (a new button, a theme placed by hand before it) is always shown ; a new theme shows
# them all again (reveal_important) ; the maker of a theme can hide them afterwards
IMPORTANT_MENUS = ('miscellaneous', 'settings')
# Menus opened by the main loop : what it is given for each of them
MENU_RESULTS = {'settings': 'setup'}
ACTION_PREFIXES = ('menu:', 'category:', 'game:', 'favorite:')
# Categories of games : what the main loop is given (category:<name>)
CATEGORY_RESULTS = {'favorites': 'favoris'}

# Keys of the file (btn:..., dart:...) : names given by the inputs of the game
BUTTON_KEYS = {'btn:up': 'BTN_UP', 'btn:down': 'BTN_DOWN', 'btn:left': 'BTN_LEFT', 'btn:right': 'BTN_RIGHT',
               'btn:validate': 'BTN_VALIDATE', 'btn:back': 'BTN_BACK', 'btn:cancel': 'BTN_CANCEL',
               'btn:plus': 'BTN_PLUS', 'btn:minus': 'BTN_MINUS', 'btn:nextplayer': 'BTN_NEXTPLAYER',
               'btn:game': 'BTN_GAMEBUTTON'}


# Paramétrage of the theme « sombre » as delivered (3 columns, each button placed by hand,
# 03/11/2026) : moved to 4 columns arranged by themselves, with LED des boutons (4.6.4) ; a
# page changed in the editor of the screens is left as it is
SHIPPED_SETTINGS_PLACES = {
    'setup-buttons': (0.1427, 0.1546), 'setup-pinleds': (0.3828, 0.1546), 'setup-leds': (0.6229, 0.1546),
    'setup-couleurs-segments': (0.1427, 0.338), 'setup-cam': (0.3828, 0.338), 'usb-pads': (0.6229, 0.338),
    'test-buttons': (0.6229, 0.5213), 'test-target': (0.1427, 0.5213), 'test-toys': (0.3828, 0.5213),
    'reset': (0.8531, 0.8787), 'coins': (0.3828, 0.7046)}
SETTINGS_ORDER = ('setup-buttons', 'setup-pinleds', 'setup-leds', 'setup-couleurs-segments', 'setup-cam', 'usb-pads',
                  'coins', 'button-leds', 'test-buttons', 'test-target', 'test-toys', 'setup-card', 'setup-target-leds', 'reset')


# Paramétrage matériel : its tabs and their buttons, in the order shown. A button named in none (added
# by a theme) goes to the first tab ; those of SETTINGS_ALWAYS and of the bottom are on every tab
SETTINGS_TABS = (
    ('tab-devices', ('setup-buttons', 'usb-pads', 'coins')),
    ('tab-target', ('setup-card',)),
    ('tab-leds', ('setup-target-leds', 'setup-pinleds', 'setup-leds', 'button-leds', 'setup-couleurs-segments')),
    ('tab-camera', ('setup-cam',)),
    ('tab-tests', ('test-buttons', 'test-target', 'test-toys')),
)
SETTINGS_ALWAYS = ('reset',)
# The heads of the tabs as those of Paramétrage du jeu (Screen.customization_menu) : the same margin, gap and
# height (parts of the screen), drawn by the same function (Screen.run_styled_menu) with a line under the one
# shown ; under the title of the page (its band is lower than the one of the page of the game : 10 pixels between)
TAB_MARGIN, TAB_GAP, TAB_TOP, TAB_HEIGHT = 1 / 32, 0.01, 0.128, 1 / 16
TAB_SHOWN = {'background': {'color': 'menu-selected'}, 'border': {'width': 3, 'color': 'menu-border'}}


def settings_tab(buttons, tab, resolution=None):
    '''
    The page Paramétrage matériel on the tab number tab : the buttons of the tabs, then those of the
    tab, centred in lines (the size and the look of each one kept, and its place when the theme gives
    one ; one moved on its tab in Modifier les écrans is at its tab_place), then those of every tab,
    at their place. resolution : the one of the file of the menus (pixels of a reference screen) ;
    the places made here are percentages, the same whatever the unit of the file
    '''
    reference = resolution if isinstance(resolution, (list, tuple)) and len(resolution) == 2 else None

    def part(value, axis, default):
        '''A length of the file (a fraction, pixels of the reference, '25%') as a part of the screen'''
        try:
            if isinstance(value, str) and value.strip().endswith('%'):
                return float(value.strip()[:-1]) / 100
            value = float(value)
        except (TypeError, ValueError):
            return default
        return value / float(reference[axis]) if reference else value

    def place(x, y, width, height):
        return {key: f'{value * 100:.3f}%' for key, value in (('x', x), ('y', y), ('width', width), ('height', height))}

    def tidy_lines(rects, tolerance=0.02):
        '''Whether the rectangles (x, y, width, height, ...) make tidy lines, see below'''
        if any(x < -0.001 or x + wide > 1.001 or y + high > 1.001 for x, y, wide, high, _ in rects):
            return False
        for number, (x, y, wide, high, _) in enumerate(rects):
            for x2, y2, wide2, high2, _ in rects[number + 1:]:
                if x < x2 + wide2 and x2 < x + wide and y < y2 + high2 and y2 < y + high:
                    return False
        lines = []
        for rect in sorted(rects, key=lambda rect: rect[1]):
            if lines and abs(lines[-1][0][1] - rect[1]) <= tolerance:
                lines[-1].append(rect)
            else:
                lines.append([rect])
        # A tile alone in its line must be centred (else the lines are a staircase)
        return all(len(line) > 1 or abs(line[0][0] + line[0][2] / 2 - 0.5) <= 0.03 for line in lines)

    named = [name for _, names in SETTINGS_TABS for name in names]
    always = [button for button in buttons if button.get('footer') or button.get('id') in SETTINGS_ALWAYS]
    tiles = [button for button in buttons if button not in always
             and (button.get('id') in SETTINGS_TABS[tab][1] or (tab == 0 and button.get('id') not in named))]
    tiles.sort(key=lambda button: SETTINGS_TABS[tab][1].index(button['id'])
               if button.get('id') in SETTINGS_TABS[tab][1] else len(named))
    shown = []
    # The tiles a theme places itself were made for a page without tabs (its first line at y 0.1546) :
    # those of this tab are moved up together to the first line under the heads of the tabs (each tab
    # on its own : its first line at y 0.245), their lines drawn closer if the last would go below the
    # bottom of the page
    def own_place(button):
        return not isinstance(button.get('tab_place'), dict) and isinstance(button.get('place'), dict) \
            and 'x' in button['place'] and 'y' in button['place']

    own_places = [button['place'] for button in tiles if own_place(button)]
    page_top = min((part(own['y'], 1, 1.0) for own in own_places), default=1.0)
    below_tabs, bottom_free = 0.245, 0.87
    # A theme that already starts under the heads of the tabs (every tab together) is left as it is
    theme_top = min((part(button['place']['y'], 1, 1.0) for button in buttons if button not in always and own_place(button)),
                    default=1.0)
    squeeze = min([1.0] + [(bottom_free - below_tabs - part(own.get('height'), 1, 0.156)) / (part(own['y'], 1, 0.0) - page_top)
                           for own in own_places if part(own['y'], 1, 0.0) > page_top])
    squeeze = max(0.3, squeeze)
    gap = 0.01
    # The heads, side by side across the page, always there and at the same place (not changed in Modifier les écrans)
    head_width = (1 - 2 * TAB_MARGIN - TAB_GAP * (len(SETTINGS_TABS) - 1)) / len(SETTINGS_TABS)
    for number, (label, _) in enumerate(SETTINGS_TABS):
        head = {'id': label, 'action': 'tab', 'text': {'text': label, 'align': 'center'}, 'tab': number, 'shape': 'pill',
                'place': place(TAB_MARGIN + number * (head_width + TAB_GAP), TAB_TOP, head_width, TAB_HEIGHT)}
        if number == tab:
            head.update({key: dict(value) for key, value in TAB_SHOWN.items()})
        else:
            # Chosen as soon as the selection is on it, as the tabs of Paramétrage du jeu
            head['follow'] = True
        shown.append(head)
    # First the tiles with a place (moved in Modifier les écrans, or put by the theme) : the lowest bottom
    # of them tells where the others (no place : added after the theme) go, under them
    fixed = {}
    lowest = 0.0
    theme = {}
    for button in tiles:
        own = button.get('place')
        size = own if isinstance(own, dict) else {}
        wide, high = part(size.get('width'), 0, 0.299), part(size.get('height'), 1, 0.156)
        if isinstance(button.get('tab_place'), dict):
            moved = button['tab_place']
            fixed[id(button)] = moved
            lowest = max(lowest, part(moved.get('y'), 1, 0.0) + part(moved.get('height'), 1, high))
        elif own_place(button):
            y = part(own['y'], 1, 0.0)
            if theme_top < below_tabs:
                y = below_tabs + (y - page_top) * squeeze
            theme[id(button)] = (part(own['x'], 0, 0.0), y, wide, high, own)
    # The places of the theme were made for a page of all the tiles : on a tab, a few of them may be left
    # in a staircase or with holes. They are kept only if they make tidy lines (tiles of a line at the same
    # height, a tile alone in its line centred, none over another, all inside the page) ; if not, the
    # tiles of the tab are arranged here, centred in lines, as for a theme without places
    if tidy_lines(list(theme.values())):
        for button in tiles:
            if id(button) in theme:
                x, y, wide, high, own = theme[id(button)]
                fixed[id(button)] = dict(own, **place(x, y, wide, high))
                lowest = max(lowest, y + high)
    free = [button for button in tiles if id(button) not in fixed]
    per_line = 2 if len(free) in (2, 4) else 3
    # The first line of a tab arranged here at the height of the first line of the others (a theme that
    # places tiles : under the heads of the tabs, or where it starts if it is already lower)
    first_line = (below_tabs if theme_top < below_tabs else theme_top) if theme_top < 1.0 else 0.29
    top = max(first_line, lowest + 2 * gap) if fixed else first_line
    places = dict(fixed)
    for first in range(0, len(free), per_line):
        line = free[first:first + per_line]
        sizes = [button.get('place') if isinstance(button.get('place'), dict) else {} for button in line]
        sizes = [(part(size.get('width'), 0, 0.299), part(size.get('height'), 1, 0.156)) for size in sizes]
        x = 0.5 - (sum(size[0] for size in sizes) + gap * (len(line) - 1)) / 2
        for button, (wide, high) in zip(line, sizes):
            places[id(button)] = place(x, top, wide, high)
            x += wide + gap
        top += max(size[1] for size in sizes) + 2 * gap
    shown += [dict(button, place=places[id(button)]) for button in tiles]
    # Those of every tab without a place (theme without its own) : at the bottom, on the right
    return shown + [button if button.get('footer') or button.get('place') else
                    dict(button, place=place(0.759, 0.892, 0.2, 0.071)) for button in always]


def migrate_settings_page(logs, themes_dir):
    '''
    The page Paramétrage of the themes (themes/<theme>/menu/menus.yaml) still as delivered :
    4 columns arranged by themselves, the button LED des boutons before the tests (Réinitialiser
    keeps its place). The file before kept as menus.yaml.avant-4-colonnes. Done once : the page
    changed is no longer the delivered one
    '''
    if yaml is None or not os.path.isdir(themes_dir):
        return
    for theme in sorted(os.listdir(themes_dir)):
        path = os.path.join(themes_dir, theme, THEME_FILE)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding='utf-8') as file:
                text = file.read()
            # Already done (its button LED des boutons) : not read. Read with the loader in C, as
            # the menus : the one in Python took 1.75 s at each start for 4 themes on a Pi 3
            if 'button-leds' in text:
                continue
            content = yaml.load(text, Loader=LOADER) or {}
            menu = (content.get('menus') or {}).get('settings')
            if not isinstance(menu, dict) or not isinstance(menu.get('buttons'), list):
                continue
            buttons = [button for button in menu['buttons'] if isinstance(button, dict)]
            placed = {str(button.get('id')): button.get('place') for button in buttons if not button.get('footer')}
            delivered = set(placed) == set(SHIPPED_SETTINGS_PLACES) and all(
                isinstance(place, dict) and (place.get('x'), place.get('y')) == SHIPPED_SETTINGS_PLACES[ident]
                for ident, place in placed.items())
            if not delivered:
                continue
            by_id = {str(button.get('id')): dict(button) for button in buttons}
            used = {button.get('shortcut') for button in buttons if button.get('shortcut')}
            leds = {'id': 'button-leds', 'action': 'button_leds', 'text': 'button-leds'}
            free = next((key for key in ('F10', 'F11', 'F12') if key not in used), None)
            if free:
                leds['shortcut'] = free
            by_id['button-leds'] = leds
            ordered = []
            for ident in SETTINGS_ORDER:
                button = by_id.pop(ident)
                if ident != 'reset':
                    button.pop('place', None)
                ordered.append(button)
            # The buttons at the bottom (Retour) after the others
            ordered += [button for button in by_id.values()]
            menu['buttons'] = ordered
            menu['columns'] = 4
            menu['layout'] = 'tiles'
            shutil.copyfile(path, f'{path}.avant-4-colonnes')
            temporary = f'{path}.tmp'
            with open(temporary, 'w', encoding='utf-8') as file:
                yaml.safe_dump(content, file, allow_unicode=True, sort_keys=False, default_flow_style=False)
            os.replace(temporary, path)
            logs.info(f"Menus : Paramétrage of the theme {theme} moved to 4 columns with LED des boutons ({path})")
        except Exception as error:    # pylint: disable=broad-except
            logs.warning(f"Menus : Paramétrage of the theme {theme} not moved to 4 columns ({error})")


def reveal_important(logs, theme_dir):
    '''
    A new theme (Créer un thème, include/cthemefiles.py) : the buttons of Paramètres and Paramétrage
    hidden or removed in the theme it was made from are shown again (menus.yaml of the new theme :
    no longer named, the game adds them back, see Menus.add_file). True : changed
    '''
    path = os.path.join(theme_dir, THEME_FILE)
    if yaml is None or not os.path.isfile(path):
        return False
    try:
        with open(path, encoding='utf-8') as file:
            content = yaml.load(file, Loader=LOADER) or {}
        menus = content.get('menus') if isinstance(content, dict) else None
        if not isinstance(menus, dict):
            return False
        shown = []
        for name in IMPORTANT_MENUS:
            menu = menus.get(name)
            if not isinstance(menu, dict):
                continue
            for ident in as_list(menu.pop('removed', None)):
                shown.append(str(ident))
            if isinstance(menu.get('buttons'), list):
                hidden = [button for button in menu['buttons'] if isinstance(button, dict) and button.get('visible', True) is False]
                shown += [str(button.get('id') or button.get('action')) for button in hidden]
                menu['buttons'] = [button for button in menu['buttons'] if not (isinstance(button, dict) and button in hidden)]
        if not shown:
            return False
        temporary = f'{path}.tmp'
        with open(temporary, 'w', encoding='utf-8') as file:
            yaml.safe_dump(content, file, allow_unicode=True, sort_keys=False, default_flow_style=False)
        os.replace(temporary, path)
        logs.info(f"Menus : new theme {theme_dir}, buttons of Paramètres and Paramétrage shown again : {', '.join(shown)}")
        return True
    except Exception as error:    # pylint: disable=broad-except
        logs.warning(f"Menus : buttons of the new theme {theme_dir} not shown again ({error})")
        return False


def migrate_miscellaneous_page(logs, themes_dir):
    '''
    Banque de prénoms is in Mes joueurs (12/2026) : its button taken off the page Paramètres of the
    themes (themes/<theme>/menu/menus.yaml), the buttons after it each in the place of the one before
    in reading order (rows from the top, each from the left : the grid of the theme kept, its last
    place left empty) ; Joueurs favoris named Mes joueurs. The file before kept as
    menus.yaml.avant-mes-joueurs. Done once : no button players_bank left
    '''
    if yaml is None or not os.path.isdir(themes_dir):
        return
    for theme in sorted(os.listdir(themes_dir)):
        for path in (os.path.join(themes_dir, theme, THEME_FILE), os.path.join(themes_dir, theme, FILE_NAME)):
            if not os.path.isfile(path):
                continue
            try:
                with open(path, encoding='utf-8') as file:
                    text = file.read()
                # Already done (or never there) : not read
                if 'players_bank' not in text:
                    continue
                content = yaml.load(text, Loader=LOADER) or {}
                menu = (content.get('menus') or {}).get('miscellaneous') if isinstance(content, dict) else None
                if not isinstance(menu, dict) or not isinstance(menu.get('buttons'), list):
                    continue
                buttons = menu['buttons']
                bank = next((button for button in buttons if isinstance(button, dict) and button.get('action') == 'players_bank'), None)
                if bank is None:
                    continue
                placed = [button for button in buttons if isinstance(button, dict) and not button.get('footer')]

                def reading(button):
                    place = button.get('place')
                    return (round(float(place.get('y', 0)), 2), float(place.get('x', 0)))

                if all(isinstance(button.get('place'), dict) for button in placed):
                    # In reading order : each one after the bank in the place of the one before
                    try:
                        placed.sort(key=reading)
                        slots = [dict(button['place']) for button in placed]
                        start = placed.index(bank)
                        rest = [button for button in placed if button is not bank]
                        for number in range(start, len(rest)):
                            rest[number]['place'] = slots[number]
                    except (TypeError, ValueError) as error:
                        logs.warning(f"Menus : places of Paramètres of the theme {theme} kept ({error})")
                buttons.remove(bank)
                for button in buttons:
                    if isinstance(button, dict) and button.get('action') == 'favorite_players' and \
                            button.get('text') in (None, 'favorites-players'):
                        button['text'] = 'my-players'
                shutil.copyfile(path, f'{path}.avant-mes-joueurs')
                temporary = f'{path}.tmp'
                with open(temporary, 'w', encoding='utf-8') as file:
                    yaml.safe_dump(content, file, allow_unicode=True, sort_keys=False, default_flow_style=False)
                os.replace(temporary, path)
                logs.info(f"Menus : Banque de prénoms taken off Paramètres of the theme {theme} (Mes joueurs, {path})")
            except Exception as error:    # pylint: disable=broad-except
                logs.warning(f"Menus : Paramètres of the theme {theme} not changed for Mes joueurs ({error})")


# What a button gives to another one drawn as it (see Menus.take_look)
LOOK_KEYS = ('background', 'border', 'shape', 'selected', 'pressed', 'disabled')


def free_place(shown, gap, beside=None):
    '''
    A free place for a new button among buttons placed by hand (parts of the screen) : of the
    size of the one before it (else of the last one), beside it (right, below, left, above),
    else beside another one ; inside the screen, between the title and the buttons at the
    bottom, over none. None : no room
    '''
    def box(button):
        place = button.get('place') if isinstance(button, dict) else None
        try:
            return tuple(float(place[key]) for key in ('x', 'y', 'width', 'height'))
        except (TypeError, KeyError, ValueError):
            return None
    boxes = [box(button) for button in shown]
    if not boxes or any(item is None for item in boxes):
        return None
    model = box(beside) if beside is not None else boxes[-1]
    width, height = model[2], model[3]
    gap = gap if isinstance(gap, dict) else {}
    try:
        gap_x, gap_y = float(gap.get('x', 0.005)), float(gap.get('y', 0.005))
    except (TypeError, ValueError):
        gap_x, gap_y = 0.005, 0.005
    top, bottom, side = 0.12, 0.88, 0.01

    def free(x, y):
        if x < side or y < top or x + width > 1 - side or y + height > bottom:
            return False
        return all(x + width <= other[0] + 1e-4 or other[0] + other[2] <= x + 1e-4 or
                   y + height <= other[1] + 1e-4 or other[1] + other[3] <= y + 1e-4 for other in boxes)
    anchors = ([model] if beside is not None else []) + sorted(boxes, key=lambda item: (item[1], item[0]))
    for anchor in anchors:
        for x, y in ((anchor[0] + anchor[2] + gap_x, anchor[1]), (anchor[0], anchor[1] + anchor[3] + gap_y),
                     (anchor[0] - width - gap_x, anchor[1]), (anchor[0], anchor[1] - height - gap_y)):
            if free(x, y):
                return {'x': round(x, 4), 'y': round(y, 4), 'width': round(width, 4), 'height': round(height, 4)}
    # A grid whose last row is not full (a button alone, centred) : its buttons on the columns
    # of the rows above, the new one in the column left (the places of the others shown
    # changed, not their file)
    same = [button for button, item in zip(shown, boxes) if abs(item[2] - width) < 1e-3 and abs(item[3] - height) < 1e-3]
    if same:
        last_y = max(box(button)[1] for button in same)
        row = sorted((button for button in same if abs(box(button)[1] - last_y) < 1e-3), key=lambda button: box(button)[0])
        # The columns : those of the rows above
        columns = sorted({round(box(button)[0], 4) for button in same if button not in row})
        if 2 <= len(columns) and len(row) < len(columns):
            others = [box(button) for button in shown if button not in row]
            places = [(x, last_y) for x in columns]
            if all(all(x + width <= other[0] + 1e-4 or other[0] + other[2] <= x + 1e-4 or
                       y + height <= other[1] + 1e-4 or other[1] + other[3] <= y + 1e-4 for other in others)
                   for x, y in places):
                for button, (x, y) in zip(row, places):
                    button['place'] = dict(button['place'], x=x, y=y)
                x, y = places[len(row)]
                return {'x': x, 'y': round(y, 4), 'width': round(width, 4), 'height': round(height, 4)}
    return None


def tighten(shown, new):
    '''
    The grid of a page placed by hand, full : its rows brought closer to hold those of the new
    buttons, put after the others (their places changed, not their file). Its columns, the top
    and the bottom it had, are kept ; a last row not full is in the middle. False : not a grid of
    buttons of the same size, or too many rows
    '''
    boxes = []
    for button in shown:
        try:
            boxes.append(tuple(float(button['place'][key]) for key in ('x', 'y', 'width', 'height')))
        except (TypeError, KeyError, ValueError):
            return False
    width, height = boxes[0][2], boxes[0][3]
    if any(abs(box[2] - width) > 1e-3 or abs(box[3] - height) > 1e-3 for box in boxes):
        return False
    rows = {}
    for button, box in zip(shown, boxes):
        rows.setdefault(round(box[1], 3), []).append((box[0], button))
    tops = sorted(rows)
    columns = sorted(box for box, _ in max(rows.values(), key=len))
    if len(tops) < 2 or len(columns) < 2:
        return False
    buttons = [button for top in tops for _, button in sorted(rows[top], key=lambda item: item[0])] + list(new)
    count = -(-len(buttons) // len(columns))
    # The same part of a row for the button and for the gap under it
    part = height / (tops[1] - tops[0])
    pitch = (tops[-1] + height - tops[0]) / (count - 1 + part)
    if part > 1 or pitch * part < 0.06:
        return False
    for index, button in enumerate(buttons):
        row, column = divmod(index, len(columns))
        missing = (row + 1) * len(columns) - len(buttons)
        x = columns[column] + (max(0, missing) * (columns[1] - columns[0]) / 2)
        button['place'] = dict(button.get('place') or {}, x=round(x, 5), y=round(tops[0] + row * pitch, 5),
                               width=width, height=round(pitch * part, 5))
        # Its image, made for the height it had : as wide as before
        for look in [button] + [button.get(state) for state in ('selected', 'pressed', 'disabled')]:
            block = look.get('background') if isinstance(look, dict) else None
            if isinstance(block, dict) and block.get('fit') == 'contain':
                block['fit'] = 'stretch'
    return True


def merge(base, top):
    '''
    The values of top over the ones of base : dictionaries key by key, lists replaced,
    None removes the value
    '''
    if not isinstance(base, dict) or not isinstance(top, dict):
        return top
    result = dict(base)
    for key, value in top.items():
        if value is None:
            result.pop(key, None)
        elif isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = value
    return result


def key_name(key):
    '''
    A key of the file (F1, enter, btn:up, dart:S20...) as the inputs of the game give it
    '''
    key = str(key)
    if key.startswith('btn:'):
        return BUTTON_KEYS.get(key.lower())
    if key.startswith('dart:'):
        return key[5:]
    return key


def game_category(name):
    '''
    Category of a game (folder of games/ holding <name>.py), None if unknown
    '''
    file_name = f"{str(name).replace(' ', '_')}.py"
    games_dir = os.path.join(cpaths.ROOT_DIR, 'games')
    for category in sorted(os.listdir(games_dir)) if os.path.isdir(games_dir) else []:
        if os.path.isfile(os.path.join(games_dir, category, file_name)):
            return category
    return None


def as_list(value):
    '''
    One value or a list of values : a list
    '''
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


class Menus:
    '''
    The menus of the game : read once, drawn by Screen
    '''

    def __init__(self, logs, theme_dir, user_dir):
        self.logs = logs
        self.errors = []
        self.data = {}
        paths = [DEFAULTS_FILE]
        if theme_dir:
            paths += [os.path.join(theme_dir, FILE_NAME), os.path.join(theme_dir, THEME_FILE)]
        for path in paths:
            self.data = self.add_file(self.data, path)
        self.navigation = {name: [key_name(key) for key in as_list(keys)]
                           for name, keys in (self.data.get('navigation') or {}).items()}

    def add_file(self, data, path):
        '''
        The values of a file over the ones read before. A file which cannot be read is left
        aside : the menus stay those of the files before
        '''
        if not os.path.isfile(path):
            return data
        started = time.perf_counter()
        try:
            if yaml is None:
                raise RuntimeError("PyYAML is missing (python3-yaml)")
            with open(path, encoding='utf-8') as file:
                content = yaml.load(file, Loader=LOADER) or {}
            if not isinstance(content, dict):
                raise ValueError("not a description of menus")
        except Exception as error:    # pylint: disable=broad-except
            self.logs.error(f"Menus : {path} ignored ({error})")
            self.errors.append(path)
            return data
        for menu in (content.get('menus') or {}).values():
            self.replace_buttons(menu)
        # Changes of a few buttons, without the whole list
        for name, menu in (content.get('menus') or {}).items():
            changes = (menu or {}).pop('button_changes', None) if isinstance(menu, dict) else None
            if changes and 'buttons' not in menu:
                buttons = [dict(button) for button in (data.get('menus', {}).get(name, {}).get('buttons') or [])]
                for button in buttons:
                    change = changes.get(self.button_id(button))
                    if isinstance(change, dict):
                        button.update(change)
                menu['buttons'] = buttons
        # A list of buttons of the file : the buttons of the files before which it does not
        # name (a button of a newer version of the game) are added after the one before them in
        # those files (else after its own, before those at the bottom of the screen), unless it
        # removed them (removed: [ids])
        for name, menu in (content.get('menus') or {}).items():
            if not isinstance(menu, dict):
                continue
            removed = {str(item) for item in as_list(menu.pop('removed', None))}
            if not isinstance(menu.get('buttons'), list):
                continue
            named = {self.button_id(button) for button in menu['buttons'] if isinstance(button, dict)}
            before = (data.get('menus', {}).get(name) or {}).get('buttons') or []
            self.inherit_shortcuts(menu['buttons'], before)
            extra = [dict(button) for button in before if isinstance(button, dict) and
                     self.button_id(button) not in named and self.button_id(button) not in removed
                     and not named & set(REPLACES.get(self.button_id(button), ()))]
            # Every button placed by hand (place : the editor of the screens) : a new one which asks
            # it (place_free in the files of the game) takes a free place of its size beside the
            # others (beside the one before it first) ; the others, or none free : left to
            # « Ajouter un bouton » of the editor (in the first cell of the grid, it was drawn over
            # another one)
            shown = [button for button in menu['buttons'] if isinstance(button, dict)
                     and not button.get('footer') and button.get('visible', True) is not False]
            if extra and shown and all(isinstance(button.get('place'), dict) for button in shown):
                order = [self.button_id(other) if isinstance(other, dict) else None for other in before]
                kept = []
                # Paramètres and Paramétrage : every button shown (important), in a free place, else
                # the page arranged by itself (the places of the theme left aside for this time)
                important = name in IMPORTANT_MENUS
                crowded = False
                for position, button in enumerate(extra):
                    if any(button is other for other in shown):
                        # (put in the grid with the one before it)
                        kept.append(button)
                        continue
                    if important and (button.get('footer') or button.get('visible', True) is False):
                        # (at the bottom of the screen, or hidden on purpose : no place needed)
                        kept.append(button)
                        continue
                    if not button.pop('place_free', False) and not important:
                        self.logs.info(f"Menus : {name} placed by hand, new button left to the editor : {self.button_id(button)}")
                        continue
                    previous = order[:order.index(self.button_id(button))]
                    place = None if crowded else free_place(shown, menu.get('gap'), next(
                        (other for other_id in reversed(previous) for other in shown if self.button_id(other) == other_id), None))
                    if place is None and important and not crowded:
                        rest = [other for other in extra[position:] if not other.get('footer')
                                and other.get('visible', True) is not False]
                        if tighten(shown, rest):
                            shown += rest
                            kept.append(button)
                            self.logs.info(f"Menus : {name} placed by hand, its rows closer for "
                                           f"{', '.join(self.button_id(other) for other in rest)}")
                            continue
                    if place is None and important:
                        crowded = True
                        kept.append(button)
                        continue
                    if place is None:
                        self.logs.info(f"Menus : {name} placed by hand, no free place : {self.button_id(button)} left to the editor")
                        continue
                    button['place'] = place
                    shown.append(button)
                    kept.append(button)
                    self.logs.info(f"Menus : {name} placed by hand, {self.button_id(button)} put in a free place {place}")
                if crowded:
                    for button in menu['buttons'] + kept:
                        if isinstance(button, dict) and not button.get('footer'):
                            button.pop('place', None)
                    self.logs.info(f"Menus : {name} placed by hand, no free place for "
                                   f"{', '.join(self.button_id(button) for button in kept)} : the page arranged by itself")
                extra = kept
            for button in extra:
                self.take_look(button, menu['buttons'])
                ids = [self.button_id(other) if isinstance(other, dict) else None for other in menu['buttons']]
                # Its shortcut already taken by a button of the file (the files moved them) : none
                # (one without shortcut : nothing to compare, other buttons may have none either)
                if button.get('shortcut') and \
                        button.get('shortcut') in {other.get('shortcut') for other in menu['buttons'] if isinstance(other, dict)}:
                    button.pop('shortcut')
                # The button before it in the files, already in this list : just after it
                order = [self.button_id(other) if isinstance(other, dict) else None for other in before]
                previous = order[:order.index(self.button_id(button))]
                at = next((ids.index(other) + 1 for other in reversed(previous) if other in ids), None)
                if at is None:
                    at = next((index for index, other in enumerate(menu['buttons'])
                               if isinstance(other, dict) and other.get('footer')), len(menu['buttons']))
                menu['buttons'].insert(at, button)
        self.logs.debug(f"Menus : {path} read in {(time.perf_counter() - started) * 1000:.0f} ms")
        return merge(data, content)

    def replace_buttons(self, menu):
        '''
        The buttons of a file whose screen is now a part of another one (REPLACED)
        '''
        buttons = menu.get('buttons') if isinstance(menu, dict) else None
        if not isinstance(buttons, list):
            return
        for button in [item for item in buttons if isinstance(item, dict) and item.get('action') in REPLACED]:
            ident, action, old_text, text = REPLACED[button['action']]
            if any(isinstance(other, dict) and other.get('action') == action for other in buttons):
                buttons.remove(button)
                continue
            button.update(id=ident, action=action)
            # (a text written by the maker of the theme is kept)
            if button.get('text') in (None, old_text):
                button['text'] = text
            elif isinstance(button['text'], dict) and button['text'].get('text') in (None, old_text):
                button['text']['text'] = text

    def take_look(self, button, buttons):
        '''
        A new button drawn as another one of the list (look_of in the files of the game : its id) :
        its image, its colours, its text. Not when the name is drawn in the image (text not shown)
        '''
        model_id = button.pop('look_of', None)
        model = next((other for other in buttons if isinstance(other, dict) and self.button_id(other) == model_id), None)
        if model is None:
            return
        text = model.get('text')
        if isinstance(text, dict) and text.get('show') is False:
            return
        for key in LOOK_KEYS:
            if key in model and key not in button:
                button[key] = copy.deepcopy(model[key])
        if isinstance(text, dict) and not isinstance(button.get('text'), dict):
            button['text'] = dict(copy.deepcopy(text), text=button.get('text'))

    def inherit_shortcuts(self, buttons, before):
        '''
        A button of a file without shortcut (no key shortcut at all) : the one of the same button
        in the files before (same id, else the only one with its action), unless another button of
        the list has that key. A list written without any (a theme made by hand) kept Échap
        (Retour, Quitter) and F4 (Divers : the way out of the exhibition mode) of the game ; a
        shortcut removed in the editor is written empty (shortcut: []) and stays removed
        '''
        olds = [button for button in before if isinstance(button, dict) and button.get('shortcut')]
        used = {key for button in buttons if isinstance(button, dict) for key in as_list(button.get('shortcut'))}
        for button in buttons:
            if not isinstance(button, dict) or 'shortcut' in button:
                continue
            old = next((other for other in olds if self.button_id(other) == self.button_id(button)), None)
            if old is None and button.get('action'):
                same = [other for other in olds if other.get('action') == button.get('action')]
                old = same[0] if len(same) == 1 else None
            if old is None:
                continue
            keys = [key for key in as_list(old.get('shortcut')) if key not in used]
            if keys:
                button['shortcut'] = keys[0] if len(keys) == 1 else keys
                used.update(keys)

    @staticmethod
    def button_id(button):
        '''
        Name of a button in its menu : its id, else its action
        '''
        return str(button.get('id') or button.get('action'))

    def menu(self, name):
        '''
        Description of a menu, the defaults included
        '''
        return merge(self.data.get('defaults') or {}, (self.data.get('menus') or {}).get(name) or {})

    def buttons(self, name):
        '''
        Buttons of a menu whose action is known (the others are said in the log once)
        '''
        result = []
        for button in self.menu(name).get('buttons') or []:
            if not isinstance(button, dict):
                continue
            action = str(button.get('action') or '')
            if action.startswith('game:') and game_category(action[5:]) is None:
                if action not in self.errors:
                    self.errors.append(action)
                    self.logs.warning(f"Menus : unknown game '{action[5:]}' in the menu {name}")
            elif action in ACTIONS or action.startswith(ACTION_PREFIXES):
                result.append(button)
            elif action not in self.errors:
                self.errors.append(action)
                self.logs.warning(f"Menus : unknown action '{action}' in the menu {name}")
        return result

    @staticmethod
    def result(button):
        '''
        What the menu returns to the main loop for a button
        '''
        action = str(button.get('action'))
        if action.startswith('menu:'):
            menu = action[5:].split('/')[-1]
            return MENU_RESULTS.get(menu, menu)
        if action.startswith('category:'):
            category = action[9:]
            return CATEGORY_RESULTS.get(category, category)
        return ACTIONS[action]

    @staticmethod
    def target(action):
        '''
        Destination of a button skipping screens : ('game', 'classic.Cricket'),
        ('category', 'favoris'), ('favorite', 'fav1') or None
        '''
        action = str(action or '')
        if action.startswith('favorite:'):
            return ('favorite', action[9:])
        if action.startswith('game:'):
            name = action[5:]
            category = game_category(name)
            return ('game', f"{category}.{name.replace('_', ' ')}") if category else None
        if action.startswith('category:'):
            category = action[9:]
            return ('category', CATEGORY_RESULTS.get(category, category))
        return None

    def start(self):
        '''
        First screen : 'main' (the main menu), or an action whose screen replaces it
        (local_game : the players ; game:<Name>, category:<name> : the players, then the game
        or the games of the category)
        '''
        start = str(self.data.get('start') or 'main')
        # Not a favorite : its game would start again at each return to the first screen
        if start in ('main', 'local_game') or (self.target(start) is not None and not start.startswith('favorite:')):
            return start
        self.logs.warning(f"Menus : start '{start}' unknown, the main menu is shown")
        return 'main'

    def keys(self, name):
        '''
        Keys of the navigation (up, down, validate, back...)
        '''
        return self.navigation.get(name, [])
