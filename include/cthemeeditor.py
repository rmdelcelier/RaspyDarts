"""
Modifier les écrans > Personnaliser le thème : the colours of the theme (Colorset) changed on
plates showing each screen (main menu, lists of settings, description of a game, messages,
screen of a game, players, colours of games, Bob's 27, Fighters, shortcuts and texts). Each plate
is a mock-up drawn with the colours of the moment, the tags of the Colorset on each side with an
arrow to what they colour (as the document « Personnalisation du Colorset ») : a tag chosen, its
colour is chosen in a palette, then set finely (red, green, blue), or back to the colour of the
theme, or none (for the tags which can be None).

The colours chosen are kept in other/Colorset_perso.cfg of the theme, over its own Colorset.cfg
(left as it is) : the colour of the theme again = the tag removed from this file. Read by
Screen.init_colorset after the theme, for every theme (also those the game knows by name)
"""

import ast
import configparser
import os
import shutil

import pygame

from include import cmenustyle, cshapes

PERSO_NAME = 'Colorset_perso.cfg'
# Frame of the tag chosen
CHOSEN = (255, 200, 0)
ARROW = (255, 200, 0)
# Background of a mock-up without its own colour
MOCKUP_BACKGROUND = (40, 40, 44)
# Transparente : (r, g, b, 0), offered for every colour (the choice of the user, what it gives
# included : a colour of texts too). For these backgrounds (boxes, strips, cells) the box is not drawn
# (its colour kept where it is drawn otherwise)
TRANSPARENT_ALLOWED = ('menu-buttons', 'menu-item-black', 'menu-item-white', 'menu-selected', 'menu-inactive',
                       'menu-alternate', 'message-bg', 'description-bg', 'bob27-bg', 'bg-darts-nb',
                       'bg-darts-nb-header', 'bg-round-nb', 'bg-round-nb-header', 'game-table', 'game-alt-headers',
                       'game-inactive', 'tile-bg', 'tile-selected', 'tile-text', 'tile-text-selected', 'tile-border')
# Palette : rows of 6
PALETTE = [(255, 255, 255), (214, 214, 214), (160, 160, 160), (100, 100, 100), (48, 48, 48), (0, 0, 0),
           (255, 0, 0), (194, 1, 1), (128, 0, 0), (255, 128, 0), (255, 215, 0), (255, 255, 0),
           (128, 255, 0), (0, 255, 0), (0, 128, 0), (0, 128, 128), (0, 255, 255), (107, 134, 176),
           (0, 128, 255), (0, 0, 255), (0, 0, 128), (128, 0, 255), (255, 0, 255), (255, 105, 180),
           (139, 69, 19), (205, 127, 50), (213, 206, 186), (112, 156, 118), (205, 144, 110), (189, 108, 109)]
# The screens of the journey (Qui joue ?, Type de jeu, Choix du jeu, Options : include/cparcours.py) : their
# colours can be Auto (None : made from the colours of the theme, as cparcours.palette does) ; the
# transparencies of the column and of the panel in %
JOURNEY_COLOUR_TAGS = ('journey-accent', 'journey-title', 'journey-text', 'journey-muted', 'journey-veil', 'journey-column',
                       'journey-done', 'journey-todo', 'journey-tile', 'journey-tile-selected', 'journey-tile-text-selected',
                       'journey-glass', 'journey-button', 'journey-button-text', 'journey-favorite', 'journey-ok', 'journey-ko')
JOURNEY_ALPHA_TAGS = ('journey-column-alpha', 'journey-glass-alpha')
# Tags which can be None (the code draws nothing then ; Auto for the tiles and the journey)
NONE_ALLOWED = ('info-version', 'info-model', 'info-ips', 'menu-header', 'game-bg', 'game-option', 'game-type', 'game-darts', 'fighters-dead-player',
                'suggestion-color-allplayer') + JOURNEY_COLOUR_TAGS
# The tiles of the screen of the players (include/cplayersscreen.py) : their colours can be Auto (None :
# the colour of the menus ; the border : the colour of the player), their shapes are numbers (%)
# (with the informations of the screen Paramètres : Auto (None) too, the colour of the texts of the buttons ;
# written whole : docs/generer_menus.py reads these values as they are)
TILE_COLOUR_TAGS = ('tile-bg', 'tile-selected', 'tile-text', 'tile-text-selected', 'tile-border', 'tile-ring',
                    'info-version', 'info-model', 'info-ips')
TILE_AUTO = {'tile-bg': 'menu-buttons', 'tile-selected': 'menu-selected', 'tile-text': 'menu-text-black',
             'tile-text-selected': 'menu-text-white', 'info-version': 'menu-text-black', 'info-model': 'menu-text-black',
             'info-ips': 'menu-text-black'}
TILE_NAME_TAG = 'tile-name'
TILE_NAME_CHOICES = (('Bottom', 'theme-tile-name-bottom'), ('Top', 'theme-tile-name-top'),
                     ('Hidden', 'theme-tile-name-hidden'), ('Free', 'theme-tile-remove-free'))
# tile-radius : a value, a perfect circle, its place
TILE_RADIUS_CHOICES = (('value', 'theme-value'), ('round', 'theme-tile-round'))
# The corner of the button to take a player out
TILE_REMOVE_TAG = 'tile-remove'
TILE_REMOVE_CHOICES = (('TopRight', 'theme-tile-remove-top-right'), ('TopLeft', 'theme-tile-remove-top-left'),
                       ('BottomRight', 'theme-tile-remove-bottom-right'), ('BottomLeft', 'theme-tile-remove-bottom-left'),
                       ('Free', 'theme-tile-remove-free'))
# Shortcuts and alignment of the texts (not colours)
SHORTCUT_TAGS = ('main-sub-menu-shortcuts', 'parametrage-menu-shortcuts', 'players-menu-shortcuts',
                 'game-options-menu-shortcuts')
ALIGN_TAGS = ('main-sub-menu-text-align', 'parametrage-menu-text-align', 'players-menu-text-align',
              'game-options-menu-text-align')
SHORTCUT_CHOICES = (('', 'theme-shortcut-keys'), (None, 'theme-shortcut-none'), ('>', '>'), ('-', '-'),
                    ('*', '*'), ('+', '+'))
ALIGN_CHOICES = (('Left', 'theme-align-left'), ('Center', 'theme-align-center'), ('Right', 'theme-align-right'))
# The place in height of the text, and its margins in its box (left, right, top, bottom : %)
VALIGN_TAGS = ('main-sub-menu-text-valign', 'parametrage-menu-text-valign', 'players-menu-text-valign')
VALIGN_CHOICES = (('Top', 'theme-valign-top'), ('Center', 'theme-align-center'), ('Bottom', 'theme-valign-bottom'))
POSITION_TAGS = ('main-sub-menu-text-position', 'parametrage-menu-text-position', 'players-menu-text-position')
# The examples of the plate (and of the window of the position)
EXAMPLES = (('main-sub-menu', 'Partie simple'), ('parametrage-menu', 'Paramétrage'),
            ('players-menu', 'Joueur 1'), ('game-options-menu', 'Nombre de tours'))
# Shapes (not colours) : thickness of the border and margin of the item chosen, rounding of the
# buttons and frames of the menus and of the buttons at the bottom ('max' : round)
SHAPE_TAGS = ('border-size', 'padding', 'border-radius', 'button-radius', 'tile-radius', 'tile-border-size', 'tile-avatar',
              'tile-name-size', 'tile-name-width', 'tile-remove-size', 'tile-ring-size') + JOURNEY_ALPHA_TAGS
# The free place of the name (Position libre of tile-name), and of a round tile (Position du rond of tile-radius)
TILE_NAME_OFFSETS = ('tile-name-x', 'tile-name-y')
TILE_ROUND_OFFSETS = ('tile-round-x', 'tile-round-y')
TILE_RADIUS_TAG = 'tile-radius'
# The place of the circle of a round tile : its own tag (its two sliders)
TILE_ROUND_TAG = 'tile-round-position'
# The free place of the button to take a player out (Position libre of tile-remove) : moved from its corner
TILE_REMOVE_OFFSETS = ('tile-remove-x', 'tile-remove-y')
RADIUS_TAGS = ('border-radius', 'button-radius')
SHAPE_LIMITS = {'border-size': 15, 'padding': 15, 'border-radius': 40, 'button-radius': 40,
                'tile-radius': 50, 'tile-border-size': 30, 'tile-avatar': 95, 'tile-name-size': 60, 'tile-name-width': 300,
                'tile-name-x': 100, 'tile-name-y': 100, 'tile-remove-x': 100, 'tile-remove-y': 100, 'tile-remove-size': 60,
                'tile-round-x': 50, 'tile-round-y': 50, 'tile-ring-size': 30, 'journey-column-alpha': 100,
                'journey-glass-alpha': 100}
# Their smallest values, and those given in % (the others : in pixels)
SHAPE_MINIMA = {'tile-avatar': 30, 'tile-name-size': 5, 'tile-name-width': 30, 'tile-name-x': -100, 'tile-name-y': -100,
                'tile-remove-x': -100, 'tile-remove-y': -100, 'tile-remove-size': 5, 'tile-round-x': -50, 'tile-round-y': -50,
                'tile-ring-size': 0, 'journey-column-alpha': 0, 'journey-glass-alpha': 0}
PERCENT_TAGS = ('tile-radius', 'tile-avatar', 'tile-name-size', 'tile-name-width', 'tile-name-x', 'tile-name-y', 'tile-remove-x',
                'tile-remove-y', 'tile-remove-size', 'tile-round-x', 'tile-round-y', 'tile-ring-size') + JOURNEY_ALPHA_TAGS

# Plates : (name, drawer, tags on the left [(tag, x, y)], tags on the right) ; x, y : the point
# of the mock-up the arrow goes to (parts of the mock-up)
PLATES = (
    ('theme-plate-menus', 'draw_menus',
     [('menu-header', 0.15, 0.06), ('menu-text', 0.5, 0.06), ('menu-shortcut', 0.24, 0.23),
      ('menu-border', 0.2, 0.28), ('menu-favorite', 0.55, 0.71), ('menu-inactive', 0.85, 0.87)],
     [('menu-selected', 0.8, 0.23), ('menu-text-white', 0.55, 0.23), ('menu-buttons', 0.85, 0.39),
      ('menu-text-black', 0.6, 0.39)]),
    ('theme-plate-settings', 'draw_settings',
     [('menu-alternate', 0.2, 0.22), ('menu-item-black', 0.12, 0.62), ('menu-item-white', 0.5, 0.6),
      ('info-model', 0.2, 0.81), ('info-ips', 0.2, 0.87), ('info-version', 0.2, 0.93)],
     [('menu-ok', 0.8, 0.82), ('menu-warning', 0.8, 0.88), ('menu-ko', 0.8, 0.94)]),
    ('theme-plate-description', 'draw_description',
     [('description-bg', 0.62, 0.7)],
     [('description-game', 0.75, 0.2), ('description-text', 0.75, 0.42)]),
    ('theme-plate-messages', 'draw_messages',
     [('message-bg', 0.2, 0.5)],
     [('message-text', 0.6, 0.5)]),
    ('theme-plate-game', 'draw_game',
     [('game-bg', 0.05, 0.5), ('bg-round-nb-header', 0.12, 0.08), ('bg-round-nb', 0.12, 0.2),
      ('game-round', 0.12, 0.2), ('bg-darts-nb-header', 0.12, 0.36), ('bg-darts-nb', 0.12, 0.47),
      ('game-darts', 0.12, 0.47), ('game-type', 0.12, 0.66), ('game-option', 0.12, 0.74)],
     [('game-headers', 0.6, 0.06), ('game-alt-headers', 0.85, 0.06), ('game-player', 0.85, 0.2),
      ('game-player-name', 0.5, 0.2), ('game-score', 0.95, 0.2), ('game-inactive', 0.85, 0.34),
      ('game-dead', 0.85, 0.48), ('game-table', 0.6, 0.66), ('game-text', 0.75, 0.8),
      ('game-title1', 0.6, 0.93), ('game-title2', 0.6, 0.93)]),
    ('theme-plate-players', 'draw_players',
     [(f'player{index}', 0.08 + 0.17 * ((index - 1) % 6), 0.3 if index <= 6 else 0.7) for index in range(1, 7)],
     [(f'player{index}', 0.08 + 0.17 * ((index - 1) % 6), 0.7) for index in range(7, 13)]),
    ('theme-plate-games', 'draw_swatches',
     [('game-red', 0.1, 0.3), ('game-green', 0.3, 0.3), ('game-blue', 0.5, 0.3), ('game-purple', 0.7, 0.3),
      ('game-grey', 0.9, 0.3)],
     [('game-grey2', 0.1, 0.7), ('game-gold', 0.3, 0.7), ('game-silver', 0.5, 0.7), ('game-bronze', 0.7, 0.7),
      ('suggestion-color-allplayer', 0.9, 0.7)]),
    ('theme-plate-bob27', 'draw_bob27',
     [('bob27-bg', 0.05, 0.5), ('bob27-blue', 0.3, 0.25), ('bob27-green', 0.3, 0.5), ('bob27-red', 0.3, 0.75)],
     [('bob27-hit', 0.7, 0.25), ('bob27-miss', 0.7, 0.5), ('bob27-text', 0.62, 0.75)]),
    ('theme-plate-fighters', 'draw_fighters',
     [('fighters-actual-player', 0.3, 0.15), ('fighters-alive-player', 0.3, 0.35),
      ('fighters-dead-player', 0.3, 0.55), ('fighters-medic', 0.3, 0.75)],
     [('fighters-targets', 0.75, 0.15), ('fighters-scores', 0.75, 0.35), ('fighters-darts', 0.75, 0.55),
      ('fighters-round', 0.75, 0.75)]),
    ('theme-plate-borders', 'draw_borders',
     [('border-size', 0.25, 0.26), ('padding', 0.3, 0.32)],
     [('border-radius', 0.88, 0.5), ('button-radius', 0.8, 0.84)]),
    ('theme-plate-tiles', 'draw_tiles',
     [('tile-selected', 0.1, 0.68), ('tile-text-selected', 0.19, 0.62), ('tile-border', 0.065, 0.45),
      ('tile-bg', 0.42, 0.69), ('tile-text', 0.5, 0.62), ('tile-remove', 0.29, 0.32), ('tile-remove-size', 0.28, 0.33),
      ('tile-ring', 0.08, 0.5)],
     [('tile-radius', 0.925, 0.29), ('tile-round-position', 0.9, 0.3), ('tile-border-size', 0.935, 0.5), ('tile-avatar', 0.56, 0.4),
      ('tile-ring-size', 0.6, 0.45), ('tile-name', 0.81, 0.62), ('tile-name-size', 0.86, 0.6), ('tile-name-width', 0.72, 0.62)]),
    ('theme-plate-journey', 'draw_journey',
     [('journey-muted', 0.1, 0.05), ('journey-done', 0.05, 0.165), ('journey-accent', 0.05, 0.325),
      ('journey-todo', 0.05, 0.47), ('journey-column', 0.1, 0.7), ('journey-column-alpha', 0.1, 0.8),
      ('journey-title', 0.35, 0.09), ('journey-text', 0.4, 0.245), ('journey-ok', 0.37, 0.415),
      ('journey-tile', 0.31, 0.69), ('journey-button', 0.28, 0.905), ('journey-button-text', 0.35, 0.905)],
     [('journey-veil', 0.85, 0.45), ('journey-glass', 0.7, 0.22), ('journey-glass-alpha', 0.72, 0.5),
      ('journey-ko', 0.61, 0.415), ('journey-tile-selected', 0.445, 0.62), ('journey-tile-text-selected', 0.445, 0.72),
      ('journey-favorite', 0.66, 0.63)]),
    ('theme-plate-shortcuts', 'draw_shortcuts',
     [('main-sub-menu-shortcuts', 0.08, 0.15), ('main-sub-menu-text-position', 0.3, 0.15),
      ('parametrage-menu-shortcuts', 0.08, 0.4), ('parametrage-menu-text-position', 0.3, 0.4),
      ('players-menu-shortcuts', 0.08, 0.65), ('players-menu-text-position', 0.3, 0.65),
      ('game-options-menu-shortcuts', 0.08, 0.88)],
     [('main-sub-menu-text-align', 0.7, 0.15), ('main-sub-menu-text-valign', 0.7, 0.2),
      ('parametrage-menu-text-align', 0.7, 0.4), ('parametrage-menu-text-valign', 0.7, 0.45),
      ('players-menu-text-align', 0.7, 0.65), ('players-menu-text-valign', 0.7, 0.7),
      ('game-options-menu-text-align', 0.7, 0.88)]),
)


# The plates by use : those of the menus, those of the games (a panel each on the first page)
GROUPS = (('theme-group-menus', ('theme-plate-menus', 'theme-plate-settings', 'theme-plate-description',
                                 'theme-plate-messages', 'theme-plate-shortcuts', 'theme-plate-borders', 'theme-plate-tiles',
                                 'theme-plate-journey')),
          ('theme-group-games', ('theme-plate-game', 'theme-plate-players', 'theme-plate-games',
                                 'theme-plate-bob27', 'theme-plate-fighters')))
# The third panel : what makes the look of the theme besides its colours (their screens in
# include/cmenueditor.py, screens_choice), each with its value of the moment
GENERAL = ('theme-group-general', ('intro-video', 'font'))
PANELS = GROUPS + (GENERAL,)


def perso_path(screen):
    theme_dir = getattr(screen.file_class, 'theme_dir', None)
    return os.path.join(theme_dir, 'other', PERSO_NAME) if theme_dir else None


def read_perso(path):
    """
    The colours chosen for a theme : {tag: value}, {} if none
    """
    if not path or not os.path.isfile(path):
        return {}
    parser = configparser.ConfigParser(inline_comment_prefixes='#', interpolation=None)
    parser.optionxform = str
    try:
        parser.read(path, encoding='utf-8')
        values = {}
        for key, value in (parser['Colorset'].items() if parser.has_section('Colorset') else []):
            try:
                values[key] = ast.literal_eval(value)
            except (ValueError, SyntaxError):
                continue
        return values
    except configparser.Error:
        return {}


def write_perso(path, values):
    """
    The colours chosen written (the file before kept as .bak) ; none : the file removed
    """
    if os.path.isfile(path):
        shutil.copyfile(path, f'{path}.bak')
    if not values:
        if os.path.isfile(path):
            os.remove(path)
        return
    lines = ['[Colorset]', '# Couleurs choisies dans Modifier les écrans > Personnaliser le thème,',
             '# par-dessus Colorset.cfg (retirer une ligne : la couleur du thème revient)']
    lines += [f'{key}: {value!r}' for key, value in sorted(values.items())]
    temporary = f'{path}.tmp'
    with open(temporary, 'w', encoding='utf-8') as file:
        file.write('\n'.join(lines) + '\n')
    os.replace(temporary, path)


def pick_color(screen, keys, title, current, buttons, label, panel=None, hover=None, redraw=None):
    '''
    The palette (Personnaliser le thème, Fond animé) : the colours in rows of 6, then the buttons
    ('fine' : Réglage fin ; the others returned as they are) and Retour. Gone through with the
    arrows or the wheel of a knob (in the order of reading). panel : where (the middle else) ;
    hover(value) : the colour or the button gone to (a preview follows it) ; redraw() : the screen
    under it. Returns a colour, the name of a button, or 'back'
    '''
    from include.cscreen import DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS    # pylint: disable=import-outside-toplevel
    width, height = screen.screen.get_size()
    buttons = list(buttons) + ['back']
    current = tuple(current[:3]) if isinstance(current, (tuple, list)) else current
    if current in PALETTE:
        selected = PALETTE.index(current)
    elif current in buttons:
        selected = len(PALETTE) + buttons.index(current)
    else:
        selected = 0
    columns = 6
    panel = pygame.Rect(panel) if panel is not None else \
        pygame.Rect(int(width * 4 / 16), int(height * 2.2 / 16), int(width * 8 / 16), int(height * 11 / 16))
    shown = None
    while True:
        value = PALETTE[selected] if selected < len(PALETTE) else buttons[selected - len(PALETTE)]
        if hover is not None and value != shown:
            shown = value
            hover(value)
        # The screen under it, drawn again (the window of Réglage fin closed left its drawing)
        if redraw is not None:
            redraw()
        cshapes.rect(screen.screen, (20, 20, 20), panel, border_radius=16)
        cshapes.rect(screen.screen, (200, 200, 200), panel, 2, border_radius=16)
        title_rect = pygame.Rect(panel.x, panel.y + 8, panel.width, int(height * 0.8 / 16))
        screen.blit_text(f"{title}", title_rect.x, title_rect.y, title_rect.width, title_rect.height, (255, 255, 255))
        gap = int(panel.width / 40)
        size = int((panel.width - gap * (columns + 1)) / columns)
        row_h = int(size * 0.55)
        zones = {}
        for index, color in enumerate(PALETTE):
            cell = pygame.Rect(panel.x + gap + (index % columns) * (size + gap),
                               title_rect.bottom + 10 + (index // columns) * (row_h + gap), size, row_h)
            cshapes.rect(screen.screen, color, cell, border_radius=6)
            cshapes.rect(screen.screen, CHOSEN if index == selected else (90, 90, 90), cell,
                             4 if index == selected else 1, border_radius=6)
            zones[index] = cell
        row_y = title_rect.bottom + 10 + (len(PALETTE) // columns) * (row_h + gap) + gap
        # Two rows of buttons when they do not hold in one
        per_row = len(buttons) if len(buttons) <= 4 else (len(buttons) + 1) // 2
        button_w = int((panel.width - gap * (per_row + 1)) / per_row)
        button_h = int(height * 0.8 / 16)
        for number, name in enumerate(buttons):
            index = len(PALETTE) + number
            rect = pygame.Rect(panel.x + gap + (number % per_row) * (button_w + gap),
                               row_y + (number // per_row) * (button_h + gap), button_w, button_h)
            cshapes.rect(screen.screen, (90, 80, 30) if index == selected else (70, 70, 70), rect, border_radius=10)
            if index == selected:
                cshapes.rect(screen.screen, CHOSEN, rect, 3, border_radius=10)
            screen.blit_text(label(name), rect.x, rect.y, rect.width, rect.height, (255, 255, 255))
            zones[index] = rect
        screen.update_screen(rect_array=[panel]) if redraw is None else screen.update_screen()
        key = screen.rpi.listen_inputs(['arrows', 'fx'], ['escape', 'enter', 'space', 'single-click',
                                                           'PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON'])
        if isinstance(key, tuple):
            hit = next((index for index, rect in zones.items() if rect.collidepoint(key)), None)
            if hit is None:
                continue
            selected, key = hit, 'enter'
        if key in keys['escape']:
            return 'back'
        if key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
            # The closest colour or button in the direction, as drawn (from the buttons to the
            # palette, the column was lost) ; right and left : in the order of reading
            selected = screen.spatial_step(list(zones.items()), selected, key)
        elif key in keys['enter'] + ['space']:
            if selected < len(PALETTE):
                return PALETTE[selected]
            name = buttons[selected - len(PALETTE)]
            if name != 'fine':
                return name
            before = current if isinstance(current, tuple) else (128, 128, 128)
            fine = fine_color(screen, f"{title} · {label('fine')}", before, panel, hover)
            if fine is not None:
                return fine
            shown = None


def slider_button(key, active, sliders):
    '''
    A button of a window of sliders (Réglage fin, Définir la position) read without the keyboard
    (buttons, the wheel of a knob) : the wheel changes the value of the slider chosen, Valider
    goes to the next slider then to OK ; on OK and Annuler the wheel goes from one to the other,
    Valider does it ; Retour (or the knob held) cancels. Returns (done : 'ok', 'cancel' or None,
    the slider or button chosen, the change of the value : -1, 0, 1)
    '''
    from include.cscreen import DOWN_KEYS, ENTER_KEYS, ESCAPE_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS    # pylint: disable=import-outside-toplevel
    wheel = {**{name: -1 for name in LEFT_KEYS}, **{name: 1 for name in RIGHT_KEYS}}
    count = sliders + 2
    if key in ESCAPE_KEYS:
        return 'cancel', active, 0
    if key in UP_KEYS:
        return None, (active - 1) % count, 0
    if key in DOWN_KEYS:
        return None, (active + 1) % count, 0
    if key in wheel:
        if active < sliders:
            return None, active, wheel[key]
        return None, sliders + (active - sliders + 1) % 2, 0
    if key in ENTER_KEYS:
        if active < sliders:
            return None, active + 1, 0
        return ('ok' if active == sliders else 'cancel'), active, 0
    return None, active, 0


def menu_button(screen):
    '''
    A button of the menus pressed now (poll_menu_buttons), else a dart of the target (S20, S3,
    S11, S6 : the arrows of the menus, SB / DB : Valider), None if none ; without waiting. For
    the windows which read the mouse themselves (the target did nothing there)
    '''
    rpi = screen.rpi
    button = rpi.poll_menu_buttons()
    if button or not getattr(rpi, 'target_enabled', False):
        return button
    try:
        segment = rpi.read_target()
    except Exception:    # pylint: disable=broad-except
        return None
    return segment if isinstance(segment, str) and segment else None


def slider_key(event, active, sliders):
    '''
    The arrows of the keyboard in a window of sliders : up / down from a slider to the next,
    then OK and Annuler (they were not reached) ; right / left on OK and Annuler : from one to
    the other. Returns the slider or button chosen, None : an arrow for the value of a slider
    '''
    count = sliders + 2
    if event.key == pygame.K_UP:
        return (active - 1) % count
    if event.key == pygame.K_DOWN:
        return (active + 1) % count
    if event.key in (pygame.K_LEFT, pygame.K_RIGHT) and active >= sliders:
        return sliders + (active - sliders + 1) % 2
    return None


def fine_color(screen, title, before, panel=None, hover=None):
    '''
    Réglage fin : a window with the sliders red, green, blue (dragged or clicked with the
    mouse ; up / down : a slider, left / right : its value by 5), the colour they give next
    to the one before, OK and Annuler (Entrée, Échap). hover(colour) : each colour given (a
    preview follows it). Returns the colour, None : cancelled
    '''
    width, height = screen.screen.get_size()
    translate = screen.lang.translate
    before = tuple(before[:3])
    color = list(before)
    names = ('theme-red', 'theme-green', 'theme-blue')
    tints = ((220, 40, 40), (40, 200, 60), (50, 90, 230))
    active = 0
    dragging = None
    clock = pygame.time.Clock()
    panel = pygame.Rect(panel) if panel is not None else \
        pygame.Rect(int(width * 3.5 / 16), int(height * 3.2 / 16), int(width * 9 / 16), int(height * 9 / 16))
    bars = [pygame.Rect(panel.x + int(panel.width * 0.2), panel.y + int(panel.height * (0.22 + 0.17 * index)),
                        int(panel.width * 0.5), int(panel.height * 0.06)) for index in range(3)]
    preview = pygame.Rect(panel.x + int(panel.width * 0.76), panel.y + int(panel.height * 0.2),
                          int(panel.width * 0.2), int(panel.height * 0.5))
    ok = pygame.Rect(panel.right - int(panel.width * 0.42), panel.bottom - int(panel.height * 0.16),
                     int(panel.width * 0.18), int(panel.height * 0.11))
    cancel = pygame.Rect(panel.right - int(panel.width * 0.22), ok.y, ok.width, ok.height)
    font = screen.font(screen.defaultfontpath, max(12, int(min(panel.height, panel.width * 0.6) * 0.06)))
    shown = [None]

    def value_at(index, pos_x):
        bar = bars[index]
        return max(0, min(255, round((pos_x - bar.x) / bar.width * 255)))

    def draw():
        if hover is not None and tuple(color) != shown[0]:
            shown[0] = tuple(color)
            hover(shown[0])
        cshapes.rect(screen.screen, (20, 20, 20), panel, border_radius=16)
        cshapes.rect(screen.screen, (200, 200, 200), panel, 2, border_radius=16)
        screen.screen.blit(font.render(title, True, (255, 255, 255)), (panel.x + 20, panel.y + 14))
        for index, bar in enumerate(bars):
            label = font.render(translate(names[index]), True, tints[index])
            screen.screen.blit(label, (panel.x + 20, bar.centery - label.get_height() // 2))
            # The bar shaded from 0 to 255 for this component, the others as they are
            for step in range(0, bar.width, 4):
                shade = list(color)
                shade[index] = int(step / bar.width * 255)
                pygame.draw.rect(screen.screen, shade, (bar.x + step, bar.y, 4, bar.height))
            pygame.draw.rect(screen.screen, CHOSEN if index == active else (120, 120, 120), bar, 3 if index == active else 1)
            knob_x = bar.x + int(color[index] / 255 * bar.width)
            cshapes.circle(screen.screen, (255, 255, 255), (knob_x, bar.centery), bar.height)
            cshapes.circle(screen.screen, (0, 0, 0), (knob_x, bar.centery), bar.height, 2)
            number = font.render(str(color[index]), True, (255, 255, 255))
            screen.screen.blit(number, (bar.right + bar.height + 14, bar.centery - number.get_height() // 2))
        # The colour before (top) and the one given (bottom)
        half = preview.height // 2
        pygame.draw.rect(screen.screen, before, (preview.x, preview.y, preview.width, half))
        pygame.draw.rect(screen.screen, tuple(color), (preview.x, preview.y + half, preview.width, preview.height - half))
        pygame.draw.rect(screen.screen, (255, 255, 255), preview, 2)
        code = font.render(f"({color[0]}, {color[1]}, {color[2]})", True, (255, 255, 255))
        screen.screen.blit(code, (preview.centerx - code.get_width() // 2, preview.bottom + 8))
        for number, (rect, text) in enumerate(((ok, 'OK'), (cancel, translate('theme-cancel'))), 3):
            cshapes.rect(screen.screen, (90, 80, 30) if active == number else (70, 70, 70), rect, border_radius=10)
            if active == number:
                cshapes.rect(screen.screen, CHOSEN, rect, 3, border_radius=10)
            rendered = font.render(text, True, (255, 255, 255))
            screen.screen.blit(rendered, rendered.get_rect(center=rect.center))
        screen.update_screen(rect_array=[panel])

    pygame.event.clear()
    while True:
        draw()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if ok.collidepoint(event.pos):
                    return tuple(color)
                if cancel.collidepoint(event.pos):
                    return None
                for index, bar in enumerate(bars):
                    if bar.inflate(0, bar.height * 2).collidepoint(event.pos):
                        active, dragging = index, index
                        color[index] = value_at(index, event.pos[0])
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = None
            elif event.type == pygame.MOUSEMOTION and dragging is not None:
                color[dragging] = value_at(dragging, event.pos[0])
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    return None if active == 4 else tuple(color)
                moved = slider_key(event, active, 3)
                if moved is not None:
                    active = moved
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT) and active < 3:
                    step = 1 if event.mod & pygame.KMOD_SHIFT else 5
                    color[active] = max(0, min(255, color[active] + (step if event.key == pygame.K_RIGHT else -step)))
        # The buttons, the wheel of a knob and the target (not the keyboard : read above)
        button = menu_button(screen)
        if button:
            done, active, change = slider_button(button, active, 3)
            if done == 'ok':
                return tuple(color)
            if done == 'cancel':
                return None
            if change:
                color[active] = max(0, min(255, color[active] + 5 * change))
        # What is shown under it going on (the preview of Fond animé)
        if screen.idle_hook is not None:
            screen.idle_turn()
        clock.tick(30)


class ThemeEditor:
    '''
    The editor of the colours of the theme, drawn and driven by the Screen of the game
    '''

    def __init__(self, screen, keys):
        self.screen = screen
        self.keys = keys
        self.path = perso_path(screen)
        self.perso = read_perso(self.path)
        # The colours of the theme itself (without the colours chosen : kept by init_colorset),
        # and those of the moment
        self.base = dict(getattr(screen, 'theme_colorset', None) or screen.colorset)
        self.work = dict(self.base)
        self.work.update(self.perso)
        self.changed = False
        self.size = screen.screen.get_size()

    def translate(self, key):
        return self.screen.lang.translate(key)

    def color(self, tag):
        value = self.work.get(tag)
        if self.transparent(tag):
            return None
        if isinstance(value, (tuple, list)) and len(value) >= 3:
            return tuple(int(part) for part in value[:3])
        if tag in JOURNEY_COLOUR_TAGS:
            # Auto : the colour the journey makes from those of the theme
            return self.journey_auto(tag)
        return None

    def journey_auto(self, tag):
        '''
        What the journey takes for a tag of its own with the colours of the moment (include/cparcours.py
        palette) : a colour (r, g, b), a transparency in %
        '''
        from include import cparcours    # pylint: disable=import-outside-toplevel
        screen = self.screen
        saved = screen.colorset
        try:
            screen.colorset = self.work
            colours = cparcours.palette(screen)
        except Exception:    # pylint: disable=broad-except
            return None
        finally:
            screen.colorset = saved
        value = colours.get(tag[len('journey-'):])
        if tag in JOURNEY_ALPHA_TAGS:
            return int(round(value / 2.55)) if isinstance(value, (int, float)) else None
        return tuple(value[:3]) if isinstance(value, (tuple, list)) else None

    def transparent(self, tag):
        '''
        The colour of this tag chosen Transparente : (r, g, b, 0)
        '''
        value = self.work.get(tag)
        return isinstance(value, (tuple, list)) and len(value) >= 4 and value[3] == 0

    # ------------------------------------------------------------------ main loop
    def run(self):
        '''
        The first page : the plates in two panels (menus, games), the animated background, the
        video of introduction and the font in a third one (general), Quitter sans enregistrer and
        Enregistrer et quitter at the bottom ; a plate chosen, then this page again
        '''
        from include.cscreen import DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS    # pylint: disable=import-outside-toplevel
        entries = [name for _group, names in PANELS for name in names] + ['quit', 'save']
        selected = 0
        while True:
            zones = self.draw_first_page(entries, selected)
            key = self.listen()
            if isinstance(key, tuple):
                hit = next((index for index, rect in zones.items() if pygame.Rect(rect).collidepoint(key)), None)
                if hit is None:
                    continue
                selected, key = hit, 'enter'
            if key in self.keys['escape']:
                if self.changed and self.screen.ask_yes_no(self.translate('theme-save-question')):
                    self.save()
                return
            if key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
                # The closest entry in the direction, as drawn (the panels, the buttons at the
                # bottom) ; right and left (the wheel of a knob) : in the order of reading
                selected = self.screen.spatial_step(list(zones.items()), selected, key)
            elif key in self.keys['enter'] + ['space']:
                entry = entries[selected]
                if entry == 'quit':
                    return
                if entry == 'save':
                    self.save()
                    return
                if entry in GENERAL[1]:
                    # Fond animé, Vidéo d'introduction, Police : their own screens
                    from include import cmenueditor    # pylint: disable=import-outside-toplevel
                    cmenueditor.screens_choice(self.screen, self.keys, entry)
                    continue
                self.plate(next(plate for plate in PLATES if plate[0] == entry))

    def listen(self):
        return self.screen.rpi.listen_inputs(['arrows', 'fx'], ['escape', 'enter', 'space', 'single-click',
                                                                 'PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON'])

    def banner(self):
        '''
        How this screen is used (the wheel of a knob, the arrows, Valider) : said in a band under the title
        '''
        width, height = self.size
        band = pygame.Rect(0, int(height * 2.0 / 16), width, int(height * 0.85 / 16))
        pygame.draw.rect(self.screen.screen, (255, 200, 0), band)
        self.screen.blit_text(self.translate('theme-keyboard-mouse'), band.x, band.y, band.width, band.height, (0, 0, 0))

    def draw_first_page(self, entries, selected):
        '''
        Three panels (menus, games, general) of buttons, the buttons at the bottom. Returns the zones
        '''
        screen = self.screen
        width, height = self.size
        screen.display_background()
        screen.menu_header(self.translate('theme-customize'))
        self.banner()
        zones = {}
        index = 0
        # Three panels side by side ; the lines of the third with their value (as Modifier les écrans)
        from include import cmenueditor    # pylint: disable=import-outside-toplevel
        values, texts = cmenueditor.look_values(screen)
        count = len(PANELS)
        panel_w = 14.4 / count - 0.3
        for number, (group, names) in enumerate(PANELS):
            panel = pygame.Rect(int(width * (0.8 + number * (panel_w + 0.3)) / 16), int(height * 3.3 / 16),
                                int(width * panel_w / 16), int(height * 9.8 / 16))
            cshapes.rect(screen.screen, (30, 30, 30), panel, border_radius=18)
            cshapes.rect(screen.screen, (140, 140, 140), panel, 2, border_radius=18)
            title = pygame.Rect(panel.x, panel.y + int(height * 0.2 / 16), panel.width, int(height * 0.9 / 16))
            screen.blit_text(self.translate(group), title.x, title.y, title.width, title.height, (255, 200, 0))
            # A short panel (Général) : its lines not taller than those of the others
            step = min((panel.bottom - title.bottom - int(height * 0.3 / 16)) / len(names), height * 1.6 / 16)
            for row, name in enumerate(names):
                rect = pygame.Rect(panel.x + int(width * 0.4 / 16), int(title.bottom + row * step + step * 0.12),
                                   panel.width - int(width * 0.8 / 16), int(step * 0.76))
                chosen = index == selected
                if name in values:
                    cmenueditor.value_item(screen, rect, texts[name], values[name], chosen)
                    zones[index] = rect
                    index += 1
                    continue
                cshapes.rect(screen.screen, (90, 80, 30) if chosen else (70, 70, 70), rect, border_radius=12)
                if chosen:
                    cshapes.rect(screen.screen, CHOSEN, rect, 3, border_radius=12)
                screen.blit_text(self.translate(name), rect.x, rect.y, rect.width, rect.height, (255, 255, 255))
                zones[index] = rect
                index += 1
        zones[index] = screen.display_button(index == selected, 'editor-quit', special='escape')
        zones[index + 1] = screen.display_button(index + 1 == selected, 'editor-save-quit', special='return')
        screen.update_screen()
        return zones

    def plate(self, plate):
        '''
        A plate : its mock-up and its tags ; arrows (or the knob) go from a tag to the next, Valider
        changes its colour, Retour goes back to the plates
        '''
        from include.cscreen import DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS    # pylint: disable=import-outside-toplevel
        name, drawer, left, right = plate
        tags = self.place_tags(left + right)
        selected = 0
        while True:
            self.redraw = lambda: self.draw_plate(name, drawer, tags, selected, update=False)
            zones = self.draw_plate(name, drawer, tags, selected)
            key = self.listen()
            if isinstance(key, tuple):
                hit = next((index for index, rect in zones.items() if pygame.Rect(rect).collidepoint(key)), None)
                if hit is None:
                    continue
                selected, key = hit, 'enter'
            if key in self.keys['escape']:
                return
            if key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
                # The closest tag in the direction, as drawn on both sides of the mock-up (up and
                # down followed the list) ; right and left (a knob) : in the order of reading
                selected = self.screen.spatial_step(list(zones.items()), selected, key)
            elif key in self.keys['enter'] + ['space']:
                if selected == 'back':
                    return
                self.choose(tags[selected][0])

    def place_tags(self, points):
        '''
        The tags of a plate placed so that their arrows do not cross : each on the side of what
        it colours (the sides balanced when one has too many), in the order of the heights of
        their points. Returns [(tag, x, y, side)] in the order of the screen (left, then right)
        '''
        mockup = self.mockup_rect()
        width, height = self.size
        tag_h = max(20, int(height * 0.55 / 16))
        room = max(1, int((height * 10.2 / 16) / (tag_h + 4)))
        ordered = sorted(points, key=lambda point: point[1])
        left = [point for point in ordered if point[1] < 0.5]
        right = [point for point in ordered if point[1] >= 0.5]
        # Too many on a side : those nearest the middle go to the other one
        while len(left) > room and len(right) < room:
            right.append(left.pop(max(range(len(left)), key=lambda index: left[index][1])))
        while len(right) > room and len(left) < room:
            left.append(right.pop(min(range(len(right)), key=lambda index: right[index][1])))
        placed = []
        for side, items in (('left', left), ('right', right)):
            items = sorted(items, key=lambda point: (point[2], point[1] if side == 'left' else -point[1]))
            placed += [(tag, x, y, side) for tag, x, y in items]
        return placed

    def tag_heights(self, items, mockup, tag_h):
        '''
        The tops of the tags of a side : each at the height of its point, moved apart just
        enough not to overlap, kept between the title and the help
        '''
        width, height = self.size
        low, high = int(height * 3.0 / 16), int(height * 13.5 / 16) - tag_h
        gap = 4
        tops = [min(high, max(low, int(mockup.y + mockup.height * y - tag_h / 2))) for _tag, _x, y, _side in items]
        for index in range(1, len(tops)):
            tops[index] = max(tops[index], tops[index - 1] + tag_h + gap)
        if tops and tops[-1] > high:
            tops[-1] = high
            for index in range(len(tops) - 2, -1, -1):
                tops[index] = min(tops[index], tops[index + 1] - tag_h - gap)
        return tops

    # ------------------------------------------------------------------ drawing of a plate
    def mockup_rect(self):
        width, height = self.size
        return pygame.Rect(int(width * 4.2 / 16), int(height * 3.4 / 16), int(width * 7.6 / 16), int(height * 9.9 / 16))

    def draw_plate(self, name, drawer, tags, selected, update=True):
        '''
        The plate drawn : title, mock-up, tags with their colour and their arrow, help. Returns
        the zones of the tags {index: rect}
        '''
        screen = self.screen
        width, height = self.size
        screen.screen.fill((24, 24, 24))
        screen.menu_header(f"{self.translate('theme-customize')} : {self.translate(name)}")
        self.banner()
        mockup = self.mockup_rect()
        getattr(self, drawer)(mockup)
        pygame.draw.rect(screen.screen, (90, 90, 90), mockup, 2)
        zones = {}
        sides = {'left': [tag for tag in tags if tag[3] == 'left'], 'right': [tag for tag in tags if tag[3] == 'right']}
        tag_w, tag_h = int(width * 3.6 / 16), max(20, int(height * 0.55 / 16))
        font = screen.font(screen.defaultfontpath, int(tag_h * 0.62))
        for side, items in sides.items():
            if not items:
                continue
            tops = self.tag_heights(items, mockup, tag_h)
            for number, (tag, point_x, point_y, _side) in enumerate(items):
                index = tags.index((tag, point_x, point_y, side))
                tag_x = int(width * 0.2 / 16) if side == 'left' else int(width * 12.2 / 16)
                tag_y = tops[number]
                rect = pygame.Rect(tag_x, tag_y, tag_w, tag_h)
                zones[index] = rect
                chosen = index == selected
                cshapes.rect(screen.screen, (60, 60, 60) if not chosen else (90, 80, 30), rect, border_radius=tag_h // 3)
                if chosen:
                    cshapes.rect(screen.screen, CHOSEN, rect, 3, border_radius=tag_h // 3)
                # Its value : a swatch (a colour), or its text (shortcuts, alignment)
                swatch = pygame.Rect(rect.x + 4, rect.y + 4, tag_h - 8, tag_h - 8) if side == 'left' else \
                    pygame.Rect(rect.right - tag_h + 4, rect.y + 4, tag_h - 8, tag_h - 8)
                self.draw_value(tag, swatch, font)
                text = font.render(tag + (' *' if tag in self.perso or (tag in self.work and self.work.get(tag) != self.base.get(tag)) else ''),
                                   True, (255, 255, 255))
                room = rect.width - tag_h - 12
                if text.get_width() > room:
                    text = pygame.transform.smoothscale(text, (room, text.get_height()))
                text_x = swatch.right + 6 if side == 'left' else swatch.x - 6 - text.get_width()
                screen.screen.blit(text, (text_x, rect.y + (rect.height - text.get_height()) // 2))
                # The arrow to what it colours
                target = self.live_point(drawer, tag, mockup) or \
                    (int(mockup.x + mockup.width * point_x), int(mockup.y + mockup.height * point_y))
                start = (rect.right, rect.centery) if side == 'left' else (rect.x, rect.centery)
                self.arrow(start, target, CHOSEN if chosen else (150, 150, 150), 3 if chosen else 1)
        # Help, at the bottom
        help_rect = pygame.Rect(0, int(height * 13.6 / 16), width, int(height * 0.6 / 16))
        pygame.draw.rect(screen.screen, (0, 0, 0), help_rect)
        screen.blit_text(self.translate('theme-help'), help_rect.x, help_rect.y, help_rect.width, help_rect.height,
                         (255, 255, 255))
        # Retour : back to the plates (Échap only before)
        zones['back'] = pygame.Rect(screen.display_button(selected == 'back', 'back', special='escape'))
        if update:
            screen.update_screen()
        return zones

    def draw_value(self, tag, rect, font):
        value = self.work.get(tag)
        if tag in POSITION_TAGS:
            # Margins chosen : %, none : 0
            pygame.draw.rect(self.screen.screen, (30, 30, 30), rect)
            text = font.render('%' if any(self.screen.text_position(value)) else '0', True, (255, 255, 255))
            self.screen.screen.blit(text, text.get_rect(center=rect.center))
            return
        if tag in SHAPE_TAGS:
            pygame.draw.rect(self.screen.screen, (30, 30, 30), rect)
            # (None : the value of the theme, Auto)
            text = font.render('M' if value == 'max' else ('A' if value is None else ('R' if value == 'round' else str(value))),
                               True, (255, 255, 255))
            self.screen.screen.blit(text, text.get_rect(center=rect.center))
            return
        if tag == TILE_ROUND_TAG:
            pygame.draw.rect(self.screen.screen, (30, 30, 30), rect)
            moved = any(self.work.get(offset) for offset in TILE_ROUND_OFFSETS)
            text = font.render('L' if moved else '0', True, (255, 255, 255))
            self.screen.screen.blit(text, text.get_rect(center=rect.center))
            return
        if tag in JOURNEY_COLOUR_TAGS and self.work.get(tag) is None:
            # Auto : the colour the journey makes from the theme, an A
            fallback = self.journey_auto(tag)
            pygame.draw.rect(self.screen.screen, fallback or (30, 30, 30), rect)
            pygame.draw.rect(self.screen.screen, (255, 255, 255), rect, 1)
            text = font.render('A', True, (0, 0, 0) if fallback and sum(fallback) > 380 else (255, 255, 255))
            self.screen.screen.blit(text, text.get_rect(center=rect.center))
            return
        if tag in TILE_COLOUR_TAGS and self.work.get(tag) is None:
            # Auto : the colour of the menus it follows (the border : the colour of the player), an A
            fallback = self.color(TILE_AUTO[tag]) if tag in TILE_AUTO else None
            pygame.draw.rect(self.screen.screen, fallback or (30, 30, 30), rect)
            pygame.draw.rect(self.screen.screen, (255, 255, 255), rect, 1)
            text = font.render('A', True, (0, 0, 0) if fallback and sum(fallback) > 380 else (255, 255, 255))
            self.screen.screen.blit(text, text.get_rect(center=rect.center))
            return
        if tag in SHORTCUT_TAGS + ALIGN_TAGS + VALIGN_TAGS + (TILE_NAME_TAG, TILE_REMOVE_TAG):
            pygame.draw.rect(self.screen.screen, (30, 30, 30), rect)
            if tag == TILE_REMOVE_TAG and any(self.work.get(offset) for offset in TILE_REMOVE_OFFSETS):
                value = 'Free'
            if tag == TILE_NAME_TAG and value != 'Hidden' and any(self.work.get(offset) for offset in TILE_NAME_OFFSETS):
                value = 'Free'
            label = {'Left': 'G', 'Free': 'L', 'Center': 'C', 'Right': 'D', 'Top': 'H', 'Bottom': 'B', None: '-', '': 'F', 'Hidden': '-', 'TopRight': 'HD',
                     'TopLeft': 'HG', 'BottomRight': 'BD', 'BottomLeft': 'BG'}.get(value, str(value)[:2])
            text = font.render(label, True, (255, 255, 255))
            self.screen.screen.blit(text, text.get_rect(center=rect.center))
            return
        color = self.color(tag)
        if self.transparent(tag):
            # Transparente : a checkerboard
            side = max(3, rect.height // 4)
            for row in range(0, rect.height, side):
                for col in range(0, rect.width, side):
                    shade = (200, 200, 200) if (row // side + col // side) % 2 == 0 else (110, 110, 110)
                    pygame.draw.rect(self.screen.screen, shade, (rect.x + col, rect.y + row, min(side, rect.width - col), min(side, rect.height - row)))
            pygame.draw.rect(self.screen.screen, (255, 255, 255), rect, 1)
        elif color is None:
            pygame.draw.rect(self.screen.screen, (30, 30, 30), rect)
            cshapes.line(self.screen.screen, (200, 0, 0), rect.topleft, rect.bottomright, 2)
        else:
            pygame.draw.rect(self.screen.screen, color, rect)
            pygame.draw.rect(self.screen.screen, (255, 255, 255), rect, 1)

    def arrow(self, start, end, color, width):
        cshapes.line(self.screen.screen, color, start, end, width)
        cshapes.circle(self.screen.screen, color, end, max(3, width + 2))

    # ------------------------------------------------------------------ mock-ups
    def text(self, text, rect, tag, size=0.6, align='center', valign='center', height=None):
        '''
        height : the one which gives the size of the text (the one of rect by default)
        '''
        color = self.color(tag)
        if color is None:
            return
        font = self.screen.font(self.screen.defaultfontpath, max(8, int((height or rect.height) * size)))
        rendered = font.render(self.screen.lang.translate(text), True, color)
        if rendered.get_width() > rect.width - 4:
            rendered = pygame.transform.smoothscale(rendered, (max(1, rect.width - 4), rendered.get_height()))
        place = rendered.get_rect(center=rect.center)
        if align == 'left':
            place.x = rect.x + 6
        elif align == 'right':
            place.right = rect.right - 6
        if valign == 'top':
            place.y = rect.y
        elif valign == 'bottom':
            place.bottom = rect.bottom
        self.screen.screen.blit(rendered, place)

    def box(self, rect, tag, radius=6, border=None):
        color = self.color(tag)
        if color is not None:
            cshapes.rect(self.screen.screen, color, rect, border_radius=radius)
        if border is not None and self.color(border) is not None:
            cshapes.rect(self.screen.screen, self.color(border), rect, 3, border_radius=radius)

    def part(self, mockup, x, y, w, h):
        return pygame.Rect(int(mockup.x + mockup.width * x), int(mockup.y + mockup.height * y),
                           int(mockup.width * w), int(mockup.height * h))

    def fill(self, mockup, tag=None):
        '''
        The background of a mock-up : the colour of its tag, a dark grey without one (or for none)
        '''
        color = self.color(tag) if tag else None
        pygame.draw.rect(self.screen.screen, color if color is not None else MOCKUP_BACKGROUND, mockup)

    def draw_background(self, mockup):
        self.fill(mockup)

    def glass(self, rect, tag, alpha_tag, radius=6):
        '''
        A see-through box (the column and the panel of the journey) : the colour of tag, its transparency in
        alpha_tag (%, Auto : the one of the journey)
        '''
        color = self.color(tag)
        if color is None:
            return
        alpha = self.work.get(alpha_tag)
        alpha = self.journey_auto(alpha_tag) if alpha is None else alpha
        alpha = 100 if alpha is None else max(0, min(100, int(alpha)))
        surface = pygame.Surface(rect.size, pygame.SRCALPHA, 32)
        if cshapes.active() and radius >= 3:
            # A new transparent surface drawn all over : the translucent box with smooth corners
            surface.blit(cmenustyle.smooth_box(rect.size, color + (int(alpha * 2.55),), radius), (0, 0), special_flags=pygame.BLEND_RGBA_MAX)
        else:
            pygame.draw.rect(surface, color + (int(alpha * 2.55),), surface.get_rect(), border_radius=radius)
        self.screen.screen.blit(surface, rect.topleft)

    def draw_journey(self, mockup):
        '''
        Choix du jeu of the journey (include/cparcoursjeu.py) : the column of the steps (done, the one of now,
        to come), the title, the game on its see-through panel (playable or not), the row of the games (the
        one chosen, a favorite), Retour and Choisir ce jeu, over the veil of the decor
        '''
        self.fill(mockup, 'journey-veil')
        self.glass(self.part(mockup, 0, 0, 0.2, 1), 'journey-column', 'journey-column-alpha', 0)
        self.text('RASPYDARTS', self.part(mockup, 0.02, 0.02, 0.16, 0.06), 'journey-muted', align='left')
        for (label, y, tag, text_tag) in (('Joueurs', 0.1, 'journey-done', 'journey-text'),
                                          ('Jeu', 0.26, 'journey-accent', 'journey-text'),
                                          ('Options', 0.42, 'journey-todo', 'journey-muted')):
            step = self.part(mockup, 0.015, y, 0.17, 0.13)
            self.box(step, tag, 8)
            self.text(label, step, text_tag, size=0.4, align='left')
            if tag == 'journey-done':
                self.box(self.part(mockup, 0.15, y + 0.02, 0.025, 0.035), 'journey-ok', 4)
        self.text('Choix du jeu', self.part(mockup, 0.25, 0.03, 0.7, 0.12), 'journey-title', size=0.8, align='left')
        self.glass(self.part(mockup, 0.25, 0.18, 0.5, 0.36), 'journey-glass', 'journey-glass-alpha', 10)
        self.text('Le Cricket classique', self.part(mockup, 0.27, 0.21, 0.46, 0.07), 'journey-text', align='left')
        self.text('Pour : 1 à 8 joueurs', self.part(mockup, 0.27, 0.29, 0.46, 0.06), 'journey-muted', align='left')
        for (label, x, width, tag) in (('Jouable', 0.27, 0.2, 'journey-ok'), ('Pas jouable', 0.5, 0.22, 'journey-ko')):
            pill = self.part(mockup, x, 0.38, width, 0.07)
            self.box(pill, tag, 14)
            self.text(label, pill, 'journey-text', size=0.6)
        for index, label in enumerate(('501', 'Cricket', 'Killer', 'Bob 27')):
            tile = self.part(mockup, 0.25 + index * 0.135, 0.6, 0.12, 0.17)
            chosen = index == 1
            self.box(tile, 'journey-tile-selected' if chosen else 'journey-tile', 10)
            self.text(label, tile, 'journey-tile-text-selected' if chosen else 'journey-text', size=0.3)
            if index == 3:
                self.box(self.part(mockup, 0.25 + index * 0.135 + 0.01, 0.61, 0.025, 0.035), 'journey-favorite', 4)
        back = self.part(mockup, 0.25, 0.86, 0.2, 0.09)
        self.box(back, 'journey-button', 20)
        self.text('Retour', back, 'journey-button-text')
        choose = self.part(mockup, 0.68, 0.86, 0.28, 0.09)
        self.box(choose, 'journey-accent', 20)
        self.text('Choisir ce jeu', choose, 'journey-button-text')

    def draw_menus(self, mockup):
        self.draw_background(mockup)
        header = self.part(mockup, 0, 0.02, 1, 0.08)
        self.box(header, 'menu-header', 0)
        self.text('Raspydarts', header, 'menu-text')
        labels = ('Partie simple', 'Partie en réseau', 'Divers', 'Cricket (favori)', 'Revenir sur le bureau')
        for index, label in enumerate(labels):
            row = self.part(mockup, 0.2, 0.17 + index * 0.16, 0.7, 0.12)
            short = pygame.Rect(row.x, row.y, int(row.height * 1.1), row.height)
            if index == 4:
                self.box(row, 'menu-inactive')
                self.text(label, row, 'menu-text-black')
                continue
            selected = index == 0
            self.box(row, 'menu-selected' if selected else 'menu-buttons', border='menu-border' if selected else None)
            self.box(short, 'menu-shortcut')
            self.text(f'F{index + 1}', short, 'menu-text-white')
            text_rect = pygame.Rect(short.right, row.y, row.right - short.right, row.height)
            self.text(label, text_rect, 'menu-favorite' if index == 3 else ('menu-text-white' if selected else 'menu-text-black'))

    def draw_settings(self, mockup):
        self.draw_background(mockup)
        for index, (value, label) in enumerate((('Oui', 'Afficher le segment touché'), ('20', 'Nombre de tours'),
                                                ('Non', 'Mode compétition'))):
            row = self.part(mockup, 0.05, 0.12 + index * 0.14, 0.9, 0.1)
            self.box(row, 'menu-buttons')
            value_rect = pygame.Rect(row.x, row.y, int(row.width * 0.25), row.height)
            self.box(value_rect, 'menu-alternate')
            self.text(value, value_rect, 'menu-text-white')
            self.text(label, pygame.Rect(value_rect.right, row.y, row.right - value_rect.right, row.height), 'menu-text-black')
        panel = self.part(mockup, 0.05, 0.52, 0.55, 0.22)
        self.box(panel, 'menu-item-black')
        self.text('Nouveautés…', panel, 'menu-item-white', 0.3)
        # The informations of the screen Paramètres (model, addresses, version), Auto : menu-text-black
        for index, (tag, text) in enumerate((('info-model', 'Pi 3 Model B Plus'), ('info-ips', '192.168.1.20'),
                                             ('info-version', 'V4.6.9'))):
            self.text(text, self.part(mockup, 0.05, 0.79 + index * 0.065, 0.4, 0.055),
                      tag if self.color(tag) is not None else 'menu-text-black', 0.8, 'left')
        for index, tag in enumerate(('menu-ok', 'menu-warning', 'menu-ko')):
            band = self.part(mockup, 0.62, 0.79 + index * 0.065, 0.36, 0.055)
            self.box(band, tag, 3)
            self.text(('Enregistré', 'Attention', 'Erreur')[index], band, 'menu-text-white', 0.7)

    def draw_description(self, mockup):
        self.draw_background(mockup)
        for index in range(12):
            logo = self.part(mockup, 0.04 + (index % 3) * 0.13, 0.12 + (index // 3) * 0.2, 0.11, 0.17)
            cshapes.circle(self.screen.screen, (180, 30, 30), logo.center, logo.width // 2)
            cshapes.circle(self.screen.screen, (240, 240, 240), logo.center, logo.width // 4)
        title = self.part(mockup, 0.45, 0.12, 0.52, 0.12)
        self.box(title, 'description-bg', 12)
        self.text('Cricket', title, 'description-game')
        body = self.part(mockup, 0.45, 0.28, 0.52, 0.62)
        self.box(body, 'description-bg', 18)
        for line in range(5):
            self.text('Fermez les chiffres de 15 à 20…', self.part(mockup, 0.47, 0.32 + line * 0.07, 0.48, 0.06),
                      'description-text', 0.7, 'left')

    def draw_messages(self, mockup):
        self.draw_background(mockup)
        band = self.part(mockup, 0, 0.42, 1, 0.16)
        self.box(band, 'message-bg', 0)
        self.text('Retirez les fléchettes et appuyez sur « Joueur suivant »', band, 'message-text', 0.45)

    def draw_game(self, mockup):
        screen = self.screen
        self.fill(mockup, 'game-bg')
        round_header = self.part(mockup, 0.02, 0.03, 0.2, 0.08)
        self.box(round_header, 'bg-round-nb-header', 4)
        self.text('Round', round_header, 'game-headers')
        round_box = self.part(mockup, 0.02, 0.12, 0.2, 0.16)
        self.box(round_box, 'bg-round-nb', 4)
        self.text('1 / 20', round_box, 'game-round')
        darts_header = self.part(mockup, 0.02, 0.32, 0.2, 0.08)
        self.box(darts_header, 'bg-darts-nb-header', 4)
        self.text('Darts', darts_header, 'game-headers')
        darts_box = self.part(mockup, 0.02, 0.41, 0.2, 0.12)
        self.box(darts_box, 'bg-darts-nb', 4)
        self.text('3', darts_box, 'game-darts')
        self.text('Cricket', self.part(mockup, 0.02, 0.62, 0.2, 0.08), 'game-type')
        self.text('Paye ton coup : 200', self.part(mockup, 0.02, 0.71, 0.2, 0.06), 'game-option')
        header = self.part(mockup, 0.3, 0.02, 0.68, 0.08)
        self.box(header, 'game-alt-headers', 0)
        self.text('Joueur          Score', header, 'game-headers')
        for index, (tag, name, score) in enumerate((('game-player', 'Joueur 1', '120'), ('game-inactive', 'Joueur 2', '80'),
                                                    ('game-dead', 'Joueur 3', '0'))):
            line = self.part(mockup, 0.3, 0.13 + index * 0.14, 0.68, 0.12)
            self.box(line, tag, 0)
            self.text(name, pygame.Rect(line.x, line.y, int(line.width * 0.6), line.height),
                      'game-player-name' if index == 0 else 'game-text')
            self.text(score, pygame.Rect(line.x + int(line.width * 0.6), line.y, int(line.width * 0.4), line.height), 'game-score')
        table = self.part(mockup, 0.3, 0.58, 0.68, 0.18)
        color = self.color('game-table')
        if color is not None:
            for row in range(4):
                cshapes.line(screen.screen, color, (table.x, table.y + row * table.height // 3),
                                 (table.right, table.y + row * table.height // 3), 2)
        self.text('20   19   18   17', self.part(mockup, 0.3, 0.77, 0.68, 0.06), 'game-text')
        title = self.part(mockup, 0.3, 0.88, 0.68, 0.1)
        self.box(title, 'game-title1', 0)
        self.text('Le gagnant est…', title, 'game-title2')

    def draw_players(self, mockup):
        self.draw_background(mockup)
        for index in range(1, 13):
            swatch = self.part(mockup, 0.02 + 0.17 * ((index - 1) % 6), 0.2 if index <= 6 else 0.6, 0.12, 0.2)
            self.box(swatch, f'player{index}', 8)
            self.text(str(index), swatch, 'menu-text-white' if index > 99 else 'color-black', 0.5)

    def draw_swatches(self, mockup):
        self.draw_background(mockup)
        tags = ('game-red', 'game-green', 'game-blue', 'game-purple', 'game-grey',
                'game-grey2', 'game-gold', 'game-silver', 'game-bronze', 'suggestion-color-allplayer')
        for index, tag in enumerate(tags):
            self.swatch(self.part(mockup, 0.03 + 0.2 * (index % 5), 0.2 if index < 5 else 0.6, 0.14, 0.2), tag)

    def swatch(self, rect, tag):
        '''
        A colour of a game : its box, a grey outline for none
        '''
        if self.color(tag) is None:
            cshapes.rect(self.screen.screen, (90, 90, 90), rect, 2, border_radius=8)
        self.box(rect, tag, 8)

    def draw_bob27(self, mockup):
        self.fill(mockup, 'bob27-bg')
        for index, tag in enumerate(('bob27-blue', 'bob27-green', 'bob27-red')):
            bar = self.part(mockup, 0.15, 0.18 + index * 0.25, 0.4, 0.15)
            self.box(bar, tag, 6)
            self.text(('D1   D2   D3', '27 points', 'Touché / Raté')[index], bar, 'bob27-text', 0.5)
        self.text('D1 : OK', self.part(mockup, 0.6, 0.18, 0.25, 0.15), 'bob27-hit')
        self.text('D2 : X', self.part(mockup, 0.6, 0.43, 0.25, 0.15), 'bob27-miss')

    def draw_fighters(self, mockup):
        self.draw_background(mockup)
        for index, (tag, name) in enumerate((('fighters-actual-player', '> Joueur 1'), ('fighters-alive-player', 'Joueur 2'),
                                             ('fighters-dead-player', 'Joueur 3 (KO)'), ('fighters-medic', '+ Soin'))):
            self.text(name, self.part(mockup, 0.05, 0.08 + index * 0.2, 0.45, 0.15), tag, 0.55, 'left')
        for index, (tag, text) in enumerate((('fighters-targets', '20  19  18'), ('fighters-scores', '120'),
                                             ('fighters-darts', 'o  o  o'), ('fighters-round', 'Round 3'))):
            self.text(text, self.part(mockup, 0.55, 0.08 + index * 0.2, 0.4, 0.15), tag, 0.55)

    def radius(self, tag, rect, scale):
        value = self.work.get(tag)
        if value == 'max':
            return rect.height // 2
        try:
            return min(rect.height // 2, int(int(value) * scale))
        except (TypeError, ValueError):
            return 0

    def draw_borders(self, mockup):
        '''
        Buttons of a menu (the first one chosen : its border, its margin), and a button at the
        bottom, drawn with the shapes of the moment (scaled as the mock-up)
        '''
        self.draw_background(mockup)
        scale = mockup.height / self.size[1]
        for index, label in enumerate(('Partie simple', 'Partie en réseau', 'Divers')):
            self.shaped_row(self.part(mockup, 0.15, 0.2 + index * 0.18, 0.7, 0.13), label, index == 0, scale)
        self.shaped_button(self.part(mockup, 0.62, 0.8, 0.3, 0.09), 'Sauvegarder', scale)

    def shaped_row(self, row, label, chosen, scale):
        '''
        An item of a menu with the shapes of the moment : chosen, its border and its margin
        '''
        radius = self.radius('border-radius', row, scale)
        if chosen:
            border = max(0, int(int(self.work.get('border-size') or 0) * scale * 2))
            padding = max(0, int(int(self.work.get('padding') or 0) * scale * 2))
            if self.color('menu-border') is not None and border:
                cshapes.rect(self.screen.screen, self.color('menu-border'), row, border, border_radius=radius)
            inner = row.inflate(-2 * (border + padding), -2 * (border + padding))
            if self.color('menu-selected') is not None:
                cshapes.rect(self.screen.screen, self.color('menu-selected'), inner,
                                 border_radius=max(0, radius - border - padding))
            self.text(label, inner, 'menu-text-white')
        else:
            if self.color('menu-buttons') is not None:
                cshapes.rect(self.screen.screen, self.color('menu-buttons'), row, border_radius=radius)
            self.text(label, row, 'menu-text-black')

    def shaped_button(self, button, label, scale):
        '''
        A button at the bottom with its rounding of the moment
        '''
        if self.color('menu-buttons') is not None:
            cshapes.rect(self.screen.screen, self.color('menu-buttons'), button,
                             border_radius=self.radius('button-radius', button, scale * 2))
        self.text(label, button, 'menu-text-black')

    def tile_area(self, mockup, index):
        '''
        The place of a tile of the mock-up Tuiles (0 : the player chosen, 1 : another, 2 : Ajouter)
        '''
        # As high for their width as those of the screen of the players (TILE_RATIO 1.28)
        return self.part(mockup, 0.06 + index * 0.31, 0.27, 0.26, 0.46)

    def live_point(self, drawer, tag, mockup):
        '''
        The point an arrow of the plate Tuiles goes to, where it is drawn now (the button, the name, the
        shape follow their values) ; None : its fixed point
        '''
        if drawer != 'draw_tiles' or not tag.startswith('tile-'):
            return None
        from include import cplayersscreen    # pylint: disable=import-outside-toplevel
        look = cplayersscreen.tile_look(self.work)
        index = {'tile-remove': 0, 'tile-remove-size': 0, 'tile-name': 1, 'tile-name-size': 1, 'tile-name-width': 2,
                 'tile-avatar': 1, 'tile-radius': 2, 'tile-border-size': 2, 'tile-round-position': 2, 'tile-ring': 0,
                 'tile-ring-size': 1}.get(tag)
        if index is None:
            return None
        area = self.tile_area(mockup, index)
        layout = cplayersscreen.tile_layout(area, look, index == 0)
        frame = layout['frame']
        if tag.startswith('tile-remove'):
            return layout['remove'].center
        if tag.startswith('tile-name'):
            return layout['name'].center if layout['name'] is not None else layout['avatar'].midtop
        if tag == 'tile-round-position':
            return frame.center
        if tag.startswith('tile-ring'):
            ring = int(layout['avatar'].width * (0.5 + max(0, look['tile-ring-size']) / 200))
            centre = layout['avatar'].center
            return (centre[0] - ring, centre[1]) if tag == 'tile-ring' else (centre[0] + ring, centre[1])
        if tag == 'tile-avatar':
            return (layout['avatar'].centerx, layout['avatar'].y + layout['avatar'].height // 5)
        if tag == 'tile-border-size':
            return (frame.right - max(1, layout['border']) // 2, frame.centery)
        radius = layout['radius'] if layout['radius'] is not None else int(frame.height * 0.12)
        corner = int(radius * 0.29)
        return (frame.right - corner, frame.y + corner)

    def draw_tiles(self, mockup):
        '''
        Three tiles of the screen of the players : a player chosen, another one, a tile to add one
        '''
        self.draw_background(mockup)
        for index, (label, kind) in enumerate((('Rémi', 'chosen'), ('Maïté', 'player'), ('Ajouter un joueur', 'add'))):
            self.shaped_tile(self.tile_area(mockup, index), label, kind)

    def shaped_tile(self, area, label, kind):
        '''
        A tile with the look of the moment (include/cplayersscreen.py tile_look, tile_layout) : its
        background, its border (Auto : the colour of the player), the disc of the colour of the player
        and a round avatar (a + for a tile to add one), its name
        '''
        from include import cplayersscreen    # pylint: disable=import-outside-toplevel
        look = cplayersscreen.tile_look(self.work)
        chosen = kind == 'chosen'
        layout = cplayersscreen.tile_layout(area, look, chosen)
        if layout['radius'] is None:
            # The rounding of the theme (border-radius, scaled as the mock-up)
            layout['radius'] = min(int(area.height * 0.12), self.radius('border-radius', area, self.mockup_scale(area)))
        # (the tile, or its circle)
        frame = layout['frame']
        surface = self.screen.screen
        background = look['tile-selected' if chosen else 'tile-bg']
        if background is not None and not (len(background) > 3 and background[3] == 0):
            cshapes.rect(surface, background[:3], frame, border_radius=layout['radius'])
        player = self.color('player1' if chosen else 'player2') or (200, 200, 200)
        chosen_border = look['tile-border']
        transparent_border = chosen_border is not None and len(chosen_border) > 3 and chosen_border[3] == 0
        border = chosen_border[:3] if chosen_border is not None and not transparent_border else (
            player if kind != 'add' else (self.color('menu-border') or (200, 200, 200)))
        if layout['border'] and not transparent_border:
            cshapes.rect(surface, border, frame, layout['border'], border_radius=layout['radius'])
        avatar = layout['avatar']
        if kind == 'add':
            cshapes.circle(surface, border, avatar.center, avatar.width // 2, max(2, avatar.width // 24))
            plus, thickness = avatar.width // 4, max(3, avatar.width // 14)
            pygame.draw.rect(surface, border, (avatar.centerx - plus, avatar.centery - thickness // 2, 2 * plus, thickness))
            pygame.draw.rect(surface, border, (avatar.centerx - thickness // 2, avatar.centery - plus, thickness, 2 * plus))
        else:
            ring = look['tile-ring'] or player
            thickness = max(0, min(30, look['tile-ring-size']))
            if thickness and not (len(ring) > 3 and ring[3] == 0):
                cshapes.circle(surface, ring[:3], avatar.center, int(avatar.width * (0.5 + thickness / 100)))
            cshapes.circle(surface, (40, 52, 90), avatar.center, avatar.width // 2)
            cshapes.circle(surface, (236, 196, 160), (avatar.centerx, avatar.centery - avatar.width // 10), avatar.width // 5)
        if kind != 'add':
            # The button to take the player out, in its corner
            remove = layout['remove']
            cshapes.rect(surface, (210, 30, 30), remove, border_radius=max(2, remove.width // 5))
            pygame.draw.rect(surface, (255, 255, 255), (remove.x + remove.width // 4, remove.centery - max(1, remove.height // 12),
                                                        remove.width // 2, max(2, remove.height // 6)))
        if layout['name'] is not None:
            color = look['tile-text-selected' if chosen else 'tile-text']
            if color is not None and not (len(color) > 3 and color[3] == 0):
                font = self.screen.font(self.screen.defaultfontpath, max(8, int(layout['name'].height * 0.6)))
                rendered = font.render(label, True, color[:3])
                if rendered.get_width() > layout['name'].width - 4:
                    rendered = pygame.transform.smoothscale(rendered, (max(1, layout['name'].width - 4), rendered.get_height()))
                surface.blit(rendered, rendered.get_rect(center=layout['name'].center))

    def mockup_scale(self, area):
        '''
        The pixels of the game in the mock-up (its tiles : a tile of the screen of the players is about
        440 pixels high on a screen 1080 pixels high)
        '''
        return area.height / (self.size[1] * 0.41)

    def draw_shortcuts(self, mockup):
        self.draw_background(mockup)
        for index, (prefix, label) in enumerate(EXAMPLES):
            row = self.part(mockup, 0.05, 0.08 + index * 0.24, 0.9, 0.15)
            self.example_row(prefix, label, row)

    def example_row(self, prefix, label, row, values=None):
        '''
        An item of a menu of always as the theme draws it : its shortcut, its text in its place.
        values : the margins of the text (those of the theme by default)
        '''
        self.box(row, 'menu-buttons')
        shortcut = self.work.get(f'{prefix}-shortcuts')
        align = str(self.work.get(f'{prefix}-text-align') or 'Center').lower()
        valign = str(self.work.get(f'{prefix}-text-valign') or 'Center').lower()
        shown = 'F1' if shortcut == '' else ('' if shortcut is None else str(shortcut))
        short = pygame.Rect(row.x, row.y, int(row.height * 1.1), row.height)
        if shown:
            self.box(short, 'menu-shortcut')
            self.text(shown, short, 'menu-text-white')
        text_rect = pygame.Rect(short.right if shown else row.x, row.y, row.right - (short.right if shown else row.x), row.height)
        # Its margins (parts of its box) and its place in height ; its size : the one of its box
        full = text_rect.height
        text_rect = self.screen.padded_box(text_rect, values if values is not None else self.work.get(f'{prefix}-text-position'))
        self.text(label, text_rect, 'menu-text-black', 0.55, align if align in ('left', 'right') else 'center',
                  valign if valign in ('top', 'bottom') else 'center', height=full)
        return text_rect

    # ------------------------------------------------------------------ choosing
    def choose(self, tag):
        '''
        A tag chosen : its value changed (a colour : palette, then fine, origin, none ; a shortcut,
        an alignment : its list)
        '''
        screen = self.screen
        if tag in POSITION_TAGS:
            chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16,
                                     [['set', self.translate('theme-position-set')],
                                      ['origin', self.translate('theme-origin-value')],
                                      ['escape', self.translate('back')]], navigate='set')
            if chosen == 'origin':
                self.set(tag, 'origin')
            elif chosen == 'set':
                values = self.position_window(tag)
                if values is not None:
                    self.set(tag, values)
            return
        if tag in SHAPE_TAGS and tag != TILE_RADIUS_TAG:
            values = [['value', self.translate('theme-value')]]
            if tag in RADIUS_TAGS:
                values.append(['max', self.translate('theme-round-max')])
            values.append(['origin', self.translate('theme-origin-value')])
            values.append(['escape', self.translate('back')])
            chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, values,
                                     navigate='max' if self.work.get(tag) == 'max' else 'value')
            if chosen in ('origin', 'max'):
                self.set(tag, chosen)
            elif chosen == 'value':
                self.live_sliders([tag])
            return
        if tag == TILE_RADIUS_TAG:
            # A value (seen as it moves), a perfect circle, the place of the circle
            values = [[name, self.translate(text)] for name, text in TILE_RADIUS_CHOICES]
            values.append(['origin', self.translate('theme-origin-value')])
            values.append(['escape', self.translate('back')])
            chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, values,
                                     navigate='round' if self.work.get(tag) == 'round' else 'value')
            if chosen in (None, False, 'escape'):
                return
            if chosen == 'origin':
                self.set(tag, 'origin')
            elif chosen == 'round':
                self.set(tag, 'round')
            else:
                if self.work.get(tag) == 'round':
                    self.work[tag] = 12
                self.live_sliders([tag])
            return
        if tag == TILE_ROUND_TAG:
            # The place of the circle (a round tile ; the tile made round if it is not)
            values = [['place', self.translate('theme-tile-round-place')], ['origin', self.translate('theme-origin-value')],
                      ['escape', self.translate('back')]]
            chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, values, navigate='place')
            if chosen == 'origin':
                for offset in TILE_ROUND_OFFSETS:
                    self.set(offset, 'origin')
            elif chosen == 'place':
                if self.work.get(TILE_RADIUS_TAG) != 'round':
                    self.set(TILE_RADIUS_TAG, 'round')
                self.live_sliders(list(TILE_ROUND_OFFSETS))
            return
        if tag == TILE_NAME_TAG:
            # Under, above the avatar, hidden, or Position libre : moved with two sliders
            values = [[name, self.translate(text)] for name, text in TILE_NAME_CHOICES]
            values.append(['origin', self.translate('theme-origin-value')])
            values.append(['escape', self.translate('back')])
            moved = any(self.work.get(offset) for offset in TILE_NAME_OFFSETS)
            chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, values,
                                     navigate='Free' if moved else self.work.get(tag))
            if chosen in (None, False, 'escape'):
                return
            if chosen == 'Free':
                if self.work.get(tag) == 'Hidden':
                    self.set(tag, 'Bottom')
                self.live_sliders(list(TILE_NAME_OFFSETS))
            elif chosen == 'origin':
                for name in (tag,) + TILE_NAME_OFFSETS:
                    self.set(name, 'origin')
            else:
                self.set(tag, chosen)
                for offset in TILE_NAME_OFFSETS:
                    self.set(offset, 0)
            return
        if tag == TILE_REMOVE_TAG:
            # A corner, or Position libre : moved from its corner with two sliders (seen as it moves)
            values = [[name, self.translate(text)] for name, text in TILE_REMOVE_CHOICES]
            values.append(['origin', self.translate('theme-origin-value')])
            values.append(['escape', self.translate('back')])
            moved = any(self.work.get(offset) for offset in TILE_REMOVE_OFFSETS)
            chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, values,
                                     navigate='Free' if moved else self.work.get(tag))
            if chosen in (None, False, 'escape'):
                return
            if chosen == 'Free':
                self.live_sliders(list(TILE_REMOVE_OFFSETS))
            elif chosen == 'origin':
                for name in (tag,) + TILE_REMOVE_OFFSETS:
                    self.set(name, 'origin')
            else:
                # In this corner exactly
                self.set(tag, chosen)
                for offset in TILE_REMOVE_OFFSETS:
                    self.set(offset, 0)
            return
        if tag in SHORTCUT_TAGS + ALIGN_TAGS + VALIGN_TAGS + (TILE_NAME_TAG, TILE_REMOVE_TAG):
            choices = SHORTCUT_CHOICES if tag in SHORTCUT_TAGS else (
                VALIGN_CHOICES if tag in VALIGN_TAGS else (TILE_NAME_CHOICES if tag == TILE_NAME_TAG else (
                    TILE_REMOVE_CHOICES if tag == TILE_REMOVE_TAG else ALIGN_CHOICES)))
            values = [[str(index), self.translate(text)] for index, (_value, text) in enumerate(choices)]
            values.append(['origin', self.translate('theme-origin-value')])
            values.append(['escape', self.translate('back')])
            current = next((str(index) for index, (value, _text) in enumerate(choices) if value == self.work.get(tag)), None)
            chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, values, navigate=current)
            if chosen == 'escape':
                return
            self.set(tag, 'origin' if chosen == 'origin' else choices[int(chosen)][0])
            return
        chosen = self.palette(tag)
        if chosen != 'back':
            self.set(tag, chosen)

    def position_window(self, tag):
        '''
        Définir la position : the margins of the text in its place (left, right, top, bottom,
        parts of it, %) with 4 sliders (dragged or clicked with the mouse ; up / down : a slider,
        left / right : its value, by 5 with Maj), the item drawn as they say, OK and Annuler
        (Entrée, Échap). Returns the margins, None : cancelled
        '''
        screen = self.screen
        width, height = screen.screen.get_size()
        translate = self.translate
        prefix = tag[:-len('-text-position')]
        label = dict(EXAMPLES).get(prefix, 'Partie simple')
        values = list(screen.text_position(self.work.get(tag)))
        names = ('theme-position-left', 'theme-position-right', 'theme-position-top', 'theme-position-bottom')
        active = 0
        dragging = None
        clock = pygame.time.Clock()
        panel = pygame.Rect(int(width * 3 / 16), int(height * 2.5 / 16), int(width * 10 / 16), int(height * 11 / 16))
        sample = pygame.Rect(panel.x + int(panel.width * 0.1), panel.y + int(panel.height * 0.14),
                             int(panel.width * 0.8), int(panel.height * 0.2))
        bars = [pygame.Rect(panel.x + int(panel.width * 0.34), panel.y + int(panel.height * (0.44 + 0.1 * index)),
                            int(panel.width * 0.46), int(panel.height * 0.035)) for index in range(4)]
        ok = pygame.Rect(panel.right - int(panel.width * 0.42), panel.bottom - int(panel.height * 0.13),
                         int(panel.width * 0.18), int(panel.height * 0.09))
        cancel = pygame.Rect(panel.right - int(panel.width * 0.22), ok.y, ok.width, ok.height)
        font = screen.font(screen.defaultfontpath, max(12, int(min(panel.height, panel.width * 0.6) * 0.045)))

        def value_at(index, pos_x):
            bar = bars[index]
            return max(0, min(90, round((pos_x - bar.x) / bar.width * 90)))

        def put(index, value):
            values[index] = max(0, min(90, value))
            # The one facing it gives way (a tenth of the place left at least)
            other = index ^ 1
            values[other] = min(values[other], 90 - values[index])

        def draw():
            cshapes.rect(screen.screen, (20, 20, 20), panel, border_radius=16)
            cshapes.rect(screen.screen, (200, 200, 200), panel, 2, border_radius=16)
            screen.screen.blit(font.render(f"{translate('theme-position-title')} : {tag}", True, (255, 255, 255)),
                               (panel.x + 20, panel.y + 14))
            # The item as it will be, the place of its text dotted
            cshapes.rect(screen.screen, (60, 60, 60), sample.inflate(16, 16), border_radius=8)
            place = self.example_row(prefix, label, sample, values)
            if place is not None:
                for step in range(place.x, place.right, 8):
                    cshapes.line(screen.screen, CHOSEN, (step, place.y), (min(step + 4, place.right), place.y))
                    cshapes.line(screen.screen, CHOSEN, (step, place.bottom - 1), (min(step + 4, place.right), place.bottom - 1))
                for step in range(place.y, place.bottom, 8):
                    cshapes.line(screen.screen, CHOSEN, (place.x, step), (place.x, min(step + 4, place.bottom)))
                    cshapes.line(screen.screen, CHOSEN, (place.right - 1, step), (place.right - 1, min(step + 4, place.bottom)))
            for index, bar in enumerate(bars):
                text = font.render(translate(names[index]), True, (255, 255, 255))
                screen.screen.blit(text, (panel.x + 20, bar.centery - text.get_height() // 2))
                cshapes.rect(screen.screen, (90, 90, 90), bar, border_radius=bar.height // 2)
                filled = pygame.Rect(bar.x, bar.y, int(values[index] / 90 * bar.width), bar.height)
                cshapes.rect(screen.screen, CHOSEN if index == active else (150, 150, 150), filled, border_radius=bar.height // 2)
                if index == active:
                    cshapes.rect(screen.screen, CHOSEN, bar.inflate(6, 6), 2, border_radius=bar.height)
                knob_x = bar.x + int(values[index] / 90 * bar.width)
                cshapes.circle(screen.screen, (255, 255, 255), (knob_x, bar.centery), bar.height)
                cshapes.circle(screen.screen, (0, 0, 0), (knob_x, bar.centery), bar.height, 2)
                number = font.render(f"{values[index]} %", True, (255, 255, 255))
                screen.screen.blit(number, (bar.right + bar.height + 14, bar.centery - number.get_height() // 2))
            for number, (rect, text) in enumerate(((ok, 'OK'), (cancel, translate('theme-cancel'))), 4):
                cshapes.rect(screen.screen, (90, 80, 30) if active == number else (70, 70, 70), rect, border_radius=10)
                if active == number:
                    cshapes.rect(screen.screen, CHOSEN, rect, 3, border_radius=10)
                rendered = font.render(text, True, (255, 255, 255))
                screen.screen.blit(rendered, rendered.get_rect(center=rect.center))
            screen.update_screen(rect_array=[panel])

        pygame.event.clear()
        while True:
            draw()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if ok.collidepoint(event.pos):
                        return tuple(values)
                    if cancel.collidepoint(event.pos):
                        return None
                    for index, bar in enumerate(bars):
                        if bar.inflate(bar.height * 2, bar.height * 3).collidepoint(event.pos):
                            active, dragging = index, index
                            put(index, value_at(index, event.pos[0]))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5) and active < 4:
                    # The wheel (a knob) : the value of the slider chosen
                    put(active, values[active] + (1 if event.button == 4 else -1))
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    dragging = None
                elif event.type == pygame.MOUSEMOTION and dragging is not None:
                    put(dragging, value_at(dragging, event.pos[0]))
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        return None if active == 5 else tuple(values)
                    moved = slider_key(event, active, 4)
                    if moved is not None:
                        active = moved
                    elif event.key in (pygame.K_LEFT, pygame.K_RIGHT) and active < 4:
                        step = 5 if event.mod & pygame.KMOD_SHIFT else 1
                        put(active, values[active] + (step if event.key == pygame.K_RIGHT else -step))
            # The buttons, the wheel of a knob and the target (not the keyboard : read above)
            button = menu_button(screen)
            if button:
                done, active, change = slider_button(button, active, 4)
                if done == 'ok':
                    return tuple(values)
                if done == 'cancel':
                    return None
                if change:
                    put(active, values[active] + change)
            clock.tick(30)

    def live_sliders(self, tags):
        '''
        Sliders of values (shapes, places : numbers) in a band at the bottom of the plate, the mock-up
        drawn again at each change : what they give seen as they move. Up / down : a slider, then OK
        and Annuler ; left / right, the wheel of a knob : its value (by 5 with Maj) ; the mouse drags
        or clicks. OK : kept, Annuler / Échap : the values of before
        '''
        screen = self.screen
        translate = self.translate
        width, height = self.size
        before = {tag: self.work.get(tag) for tag in tags}
        changed_before = self.changed
        perso_before = {tag: self.perso[tag] for tag in tags if tag in self.perso}
        limits = [(SHAPE_MINIMA.get(tag, 0), SHAPE_LIMITS.get(tag, 100)) for tag in tags]
        values = []
        for tag, (lowest, highest) in zip(tags, limits):
            value = self.work.get(tag)
            if value is None and tag in JOURNEY_ALPHA_TAGS:
                # Auto : from the transparency the journey takes without it
                value = self.journey_auto(tag)
            values.append(max(lowest, min(highest, int(value))) if isinstance(value, (int, float)) and not isinstance(value, bool)
                          else max(lowest, min(highest, 0 if lowest < 0 else 10)))
        count = len(tags)
        row = int(height * 0.72 / 16)
        panel = pygame.Rect(int(width * 2.5 / 16), height - row * (count + 1) - int(height * 0.5 / 16), int(width * 11 / 16),
                            row * (count + 1) + int(height * 0.4 / 16))
        bars = [pygame.Rect(panel.x + int(panel.width * 0.3), panel.y + int(row * (index + 0.5)), int(panel.width * 0.5),
                            max(8, row // 4)) for index in range(count)]
        ok = pygame.Rect(panel.right - int(panel.width * 0.36), panel.y + row * count + int(row * 0.25), int(panel.width * 0.16),
                         int(row * 0.85))
        cancel = pygame.Rect(panel.right - int(panel.width * 0.18), ok.y, ok.width, ok.height)
        font = screen.font(screen.defaultfontpath, max(12, int(row * 0.5)))
        active = 0
        dragging = None
        clock = pygame.time.Clock()

        def value_at(index, pos_x):
            lowest, highest = limits[index]
            bar = bars[index]
            return max(lowest, min(highest, round(lowest + (pos_x - bar.x) / bar.width * (highest - lowest))))

        def put(index, value):
            lowest, highest = limits[index]
            values[index] = max(lowest, min(highest, int(value)))
            self.work[tags[index]] = values[index]

        def draw():
            # The plate with the values of the moment, then the band of the sliders over it
            if getattr(self, 'redraw', None) is not None:
                self.redraw()
            cshapes.rect(screen.screen, (20, 20, 20), panel, border_radius=14)
            cshapes.rect(screen.screen, (200, 200, 200), panel, 2, border_radius=14)
            for index, bar in enumerate(bars):
                lowest, highest = limits[index]
                unit = '%' if tags[index] in PERCENT_TAGS else 'px'
                text = font.render(f"{tags[index]} ({unit})", True, (255, 255, 255))
                screen.screen.blit(text, (panel.x + 16, bar.centery - text.get_height() // 2))
                cshapes.rect(screen.screen, (90, 90, 90), bar, border_radius=bar.height // 2)
                share = (values[index] - lowest) / max(1, highest - lowest)
                filled = pygame.Rect(bar.x, bar.y, int(share * bar.width), bar.height)
                cshapes.rect(screen.screen, CHOSEN if index == active else (150, 150, 150), filled, border_radius=bar.height // 2)
                if index == active:
                    cshapes.rect(screen.screen, CHOSEN, bar.inflate(6, 6), 2, border_radius=bar.height)
                knob_x = bar.x + int(share * bar.width)
                cshapes.circle(screen.screen, (255, 255, 255), (knob_x, bar.centery), bar.height)
                cshapes.circle(screen.screen, (0, 0, 0), (knob_x, bar.centery), bar.height, 2)
                number = font.render(f"{values[index]} {unit}", True, (255, 255, 255))
                screen.screen.blit(number, (bar.right + bar.height + 14, bar.centery - number.get_height() // 2))
            for number, (rect, text) in enumerate(((ok, 'OK'), (cancel, translate('theme-cancel'))), count):
                cshapes.rect(screen.screen, (90, 80, 30) if active == number else (70, 70, 70), rect, border_radius=10)
                if active == number:
                    cshapes.rect(screen.screen, CHOSEN, rect, 3, border_radius=10)
                rendered = font.render(text, True, (255, 255, 255))
                screen.screen.blit(rendered, rendered.get_rect(center=rect.center))
            screen.update_screen()

        def finish(keep):
            if keep:
                for index, tag in enumerate(tags):
                    self.set(tag, values[index])
                return
            for tag in tags:
                self.work[tag] = before[tag]
                if tag in perso_before:
                    self.perso[tag] = perso_before[tag]
                else:
                    self.perso.pop(tag, None)
            self.changed = changed_before

        pygame.event.clear()
        dirty = True
        while True:
            if dirty:
                draw()
                dirty = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return finish(False)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if ok.collidepoint(event.pos):
                        return finish(True)
                    if cancel.collidepoint(event.pos):
                        return finish(False)
                    for index, bar in enumerate(bars):
                        if bar.inflate(bar.height * 2, bar.height * 3).collidepoint(event.pos):
                            active, dragging = index, index
                            put(index, value_at(index, event.pos[0]))
                            dirty = True
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5) and active < count:
                    put(active, values[active] + (1 if event.button == 4 else -1))
                    dirty = True
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    dragging = None
                elif event.type == pygame.MOUSEMOTION and dragging is not None:
                    put(dragging, value_at(dragging, event.pos[0]))
                    dirty = True
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return finish(False)
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        return finish(active != count + 1)
                    moved = slider_key(event, active, count)
                    if moved is not None:
                        active = moved
                    elif event.key in (pygame.K_LEFT, pygame.K_RIGHT) and active < count:
                        step = 5 if event.mod & pygame.KMOD_SHIFT else 1
                        put(active, values[active] + (step if event.key == pygame.K_RIGHT else -step))
                    dirty = True
            # The buttons, the wheel of a knob and the target
            button = menu_button(screen)
            if button:
                done, active, change = slider_button(button, active, count)
                if done == 'ok':
                    return finish(True)
                if done == 'cancel':
                    return finish(False)
                if change:
                    put(active, values[active] + change)
                dirty = True
            clock.tick(30)

    def set(self, tag, value):
        if value == 'origin':
            self.perso.pop(tag, None)
            self.work[tag] = self.base.get(tag)
        else:
            self.perso[tag] = value
            self.work[tag] = value
        self.changed = True

    def palette(self, tag):
        '''
        The palette of a tag : a colour, Réglage fin (red, green, blue), Couleur d'origine du
        thème, Aucune (if it can be None). Returns the colour, None (Aucune), 'origin', or 'back'
        '''
        # (the journey : its transparencies apart, journey-column-alpha and journey-glass-alpha)
        buttons = ['fine', 'origin'] + (['none'] if tag in NONE_ALLOWED else []) + \
            ([] if tag in JOURNEY_COLOUR_TAGS and tag != 'journey-tile' else ['transparent'])
        current = 'transparent' if self.transparent(tag) else self.color(tag)
        auto = TILE_COLOUR_TAGS + JOURNEY_COLOUR_TAGS
        chosen = pick_color(self.screen, self.keys, tag, current, buttons,
                            lambda name: self.translate('theme-tile-auto' if name == 'none' and tag in auto else f'theme-{name}'),
                            redraw=lambda: self.redraw() if getattr(self, 'redraw', None) is not None else None)
        if chosen == 'transparent':
            # Its colour kept under it (where its box is drawn otherwise than as a box)
            value = self.work.get(tag)
            base = tuple(int(part) for part in value[:3]) if isinstance(value, (tuple, list)) and len(value) >= 3 else (0, 0, 0)
            return base + (0,)
        return None if chosen == 'none' else chosen

    # ------------------------------------------------------------------ saving
    def save(self):
        '''
        The colours chosen written in other/Colorset_perso.cfg of the theme, shown at once
        '''
        if self.path is None:
            return False
        values = dict(self.perso)
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            write_perso(self.path, values)
        except OSError as error:
            self.screen.logs.error(f"Theme : {self.path} not written ({error})")
            self.screen.message([self.translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
            return False
        self.screen.logs.info(f"Theme : colours chosen written in {self.path} ({len(values)})")
        self.screen.apply_look()
        self.screen.message([self.translate('editor-saved')], 1500, None, 'middle', 'big')
        return True
