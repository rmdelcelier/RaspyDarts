'''
Nom des joueurs : the players of the next game (and Divers > Joueurs favoris) as tiles. Each tile : the
avatar of the player (include/cavatars.py) on a disc of his colour (Auto : the colour of his place,
player1, player2... of the theme : the order of the tiles is the order of the game), his name, the level of
a robot, a border of his colour (Auto : the colour of the theme) and its button to take him out of the game. A tile « Ajouter un joueur » (the
bank of names, each with his avatar), a tile « Ajouter un robot » (its level chosen).

A player's tile chosen opens its editor : everything changed at once (name, colour, level of a robot,
avatar in a list by folder), the tile shown as it will be, then Valider or Annuler.

Everything is gone through with the arrows, the buttons, a knob, the target, the mouse and the touch
screen. The keys of before still work (+, -, / : level of a robot, * : colour, tab : shuffle, F1... : a player).
Run by Screen.players_menu (its look : the menu players of the files) ; returns as it did.
'''
import itertools
import math
import os
import random
import time

import pygame

from include import cavatars, cghost, cimposed, cpaths, cshapes

# Keys (the same lists as include/cscreen.py)
ENTER_KEYS = ['enter', 'BTN_GAMEBUTTON', 'BTN_VALIDATE', 'SB', 'DB', 'BTN_NEXTPLAYER']
ESCAPE_KEYS = ['escape', 'BTN_BACK', 'BTN_CANCEL']
MINUS_KEYS = ['-', 'BTN_MINUS', 'minus', 'S13']
PLUS_KEYS = ['+', 'BTN_PLUS', 'add', 'plus', 'S10']
UP_KEYS = ['up', 'BTN_UP', 'S20']
DOWN_KEYS = ['down', 'BTN_DOWN', 'S3']
LEFT_KEYS = ['left', 'BTN_LEFT', 'S11']
RIGHT_KEYS = ['right', 'BTN_RIGHT', 'S6']
SAVE_KEYS = ['save', 'S2']
EXTRA_KEYS = ['BTN_CPTPLAYER', '/', 'S15']
CONTINUE_KEYS = ['continue', 'BTN_NEXTPLAYER', 'S2']
TAB_KEYS = ['tab', 'shake']
TARGET_VOLUME_KEYS = ('S14', 'S8', 'S7')

# The most players in a game (the games and the colours of the theme : 12) ; Joueurs favoris : no limit
MAX_PLAYERS = 12
# The boxes of the screen (numbers : the arrows sort them) : the players 1 to 100, their buttons to take
# them out REMOVE + n, the others
REMOVE = 400
ADD, ROBOT, SETS, MODE, BACK, SHAKE, FINAL = 101, 102, 201, 202, 301, 302, 303
# Statistiques : the game counted in the statistics or not (Screen.stats_counted, raspydarts.py)
STATS = 203
# The boxes beside the tiles : their names in the places of the theme
BOXES = {SETS: 'sets', MODE: 'mode', STATS: 'stats'}
# A match of a tournament of RaspyHub to play (include/craspyhub.py : tournament_matches)
TOURNAMENT = 103
# A tile : its height for its width (the avatar, the name, the level of a robot)
TILE_RATIO = 1.28
# The editor of a tile : its fields, its buttons, the avatars (AVATAR + their index)
NAME, COLOUR, KIND, CANCEL, TAKE_OUT, OK, AVATAR = 1, 2, 3, 10, 11, 12, 1000
# The line Photo of the editor : the webcam of the borne, a phone (QR code of the page Joueurs)
PHOTO_CAM, PHOTO_PHONE, PHOTO_FILE = 4, 5, 6
# The line RaspyHub of the editor (the borne linked) : the account of the player (include/craspyhub.py)
ACCOUNT = 7
# The button to delete one of his photos or drawings (bottom right of it) : TRASH + its index
TRASH = 3000
# The selfie : the webcam read this often (ms), the seconds counted before the photo
SELFIE_FRAME = 100
SELFIE_COUNT = 3
# The framing of a photo : its buttons Zoom - / Zoom +, the zoom at most (the side of the avatar : the short
# side of the photo / ZOOM_MAX), a step of the zoom and of the arrows (part of the side of the avatar)
ZOOM_OUT, ZOOM_IN = 13, 14
ZOOM_MAX = 6.0
ZOOM_STEP = 1.2
CROP_MOVE = 0.08
# The photo shown while it is framed : its largest side (a photo of a phone, 4000 pixels : too slow on a Pi 3)
CROP_WORK = 1600
# The avatars in the editor : columns of the list
PICK_COLUMNS = 8
REMOVE_ICON = os.path.join(cpaths.ROOT_DIR, 'images', 'icons', 'player_remove.png')
# A player of the bank without an avatar chosen (his own is drawn among them)
RANDOM_ICON = os.path.join(cpaths.ROOT_DIR, 'images', 'icons', 'player_random.png')
TOURNAMENT_ICON = os.path.join(cpaths.ROOT_DIR, 'images', 'end_screen', 'trophy_or.png')
TRASH_ICON = os.path.join(cpaths.ROOT_DIR, 'images', 'icons', 'player_delete_image.png')
# Boutons et raccourcis > Choix des joueurs (include/cplayerseditor.py) : the elements which can be
# moved and resized (their places in the menus of the theme : menus > players > places, parts of the
# screen), and the images which can be changed (menus > players > images)
PLACES = ('sets', 'mode', 'stats', 'tiles', 'back', 'shake', 'final')
IMAGES = ('remove', 'add_player', 'add_robot')
# Those which can be taken off the screen (menus > players > hidden ; their keys still work)
REMOVABLE = ('sets', 'mode', 'stats', 'shake')


def shake(players, recent):
    '''
    Mélanger : the players in a new order, never the one they are in, nor one of the last ones
    (recent : the orders already given, kept here) : two players change places at each press,
    three go through their 6 orders before one comes again, more : the last 8 not given again
    '''
    current = tuple(players)
    if len(players) < 2:
        return
    if not recent or recent[-1] != current:
        recent.append(current)
    count = math.factorial(len(players)) if len(players) <= 8 else None
    keep = min(count - 1, 8) if count else 8
    del recent[:-keep]
    if count is not None and count <= 720:
        # Few orders : one of those not given lately
        choices = [order for order in itertools.permutations(players) if order not in recent]
        new = list(random.choice(choices))
    else:
        new = list(players)
        while tuple(new) in recent:
            random.shuffle(new)
    players[:] = new
    recent.append(tuple(new))


# The look of the tiles (Personnaliser le thème > Tuiles, include/cthemeeditor.py) : tags of the
# Colorset. Colours : None = Auto (the one of the menus ; the border : the colour of the player)
TILE_COLOURS = {'tile-bg': 'menu-buttons', 'tile-selected': 'menu-selected', 'tile-text': 'menu-text-black',
                'tile-text-selected': 'menu-text-white', 'tile-border': None,
                # The ring around the avatar : Auto = the colour of the player
                'tile-ring': None}
# Shapes : rounding (% of the height of the tile ; None : the rounding of the theme, border-radius),
# border (pixels of a tile 340 pixels wide), avatar (% of the width of the tile), place of the name ;
# their values when the theme gives none
TILE_SHAPES = {'tile-radius': None, 'tile-border-size': 12, 'tile-avatar': 74, 'tile-name': 'Bottom',
               # The name : its height (% of the tile), its width (% of the tile : beyond 100, a long name
               # goes over the edges), moved finely (% of the width, of the height : out of the tile too)
               'tile-name-size': 20, 'tile-name-width': 100, 'tile-name-x': 0, 'tile-name-y': 0,
               # The button to take a player out : its corner, then moved freely (% of the width, of the height),
               # its size (% of the width of the tile)
               'tile-remove': 'TopRight', 'tile-remove-x': 0, 'tile-remove-y': 0, 'tile-remove-size': 20,
               # A round tile (tile-radius 'round') : the circle moved from the middle (% of the width, height)
               'tile-round-x': 0, 'tile-round-y': 0,
               # The ring of the colour of the player around the avatar : its thickness (% of the avatar ; 0 : none)
               'tile-ring-size': 6}
TILE_NAMES = ('Bottom', 'Top', 'Hidden')
TILE_CORNERS = ('TopRight', 'TopLeft', 'BottomRight', 'BottomLeft')
# The width of the tile the border is given for
TILE_REFERENCE = 340


def colour_of(value):
    '''
    A colour of the Colorset : (r, g, b) or (r, g, b, 0) (Transparente) ; None : none
    '''
    if isinstance(value, (tuple, list)) and len(value) >= 3:
        return tuple(int(part) for part in value[:4])
    return None


def tile_look(values):
    '''
    The look of the tiles from the tags of the Colorset (values : a dict of tags) : the colours
    (Auto : the colour of the menus) and the shapes
    '''
    look = {}
    for tag, fallback in TILE_COLOURS.items():
        look[tag] = colour_of(values.get(tag)) or (colour_of(values.get(fallback)) if fallback else None)
    for tag, default in TILE_SHAPES.items():
        value = values.get(tag)
        if tag == 'tile-name':
            look[tag] = value if value in TILE_NAMES else default
        elif tag == 'tile-remove':
            look[tag] = value if value in TILE_CORNERS else default
        elif tag == 'tile-radius' and value == 'round':
            look[tag] = 'round'
        elif value is None:
            look[tag] = default
        else:
            try:
                look[tag] = int(value)
            except (TypeError, ValueError):
                look[tag] = default
    return look


def tile_layout(rect, look, selected, detail=False):
    '''
    The places in a tile : rounding, border width, avatar (a square), name and detail (the level of a
    robot) ; the name above or under the avatar, or none, moved finely ; the button to take the player
    out (in its corner)
    '''
    # The shape drawn (frame) : the tile, or a perfect circle (round), moved as chosen
    if look['tile-radius'] == 'round':
        side = min(rect.width, rect.height)
        frame = pygame.Rect(0, 0, side, side)
        frame.center = (rect.centerx + int(rect.width * look['tile-round-x'] / 100),
                        rect.centery + int(rect.height * look['tile-round-y'] / 100))
        radius = side // 2
    else:
        frame = pygame.Rect(rect)
        # (None : the rounding of the theme, given by the screen which draws)
        radius = None if look['tile-radius'] is None else int(rect.height * max(0, min(50, look['tile-radius'])) / 100)
    border = max(0, int(look['tile-border-size'] * rect.width / TILE_REFERENCE))
    if selected and border:
        border += max(2, border // 4)
    name_place = look['tile-name']
    share = max(30, min(95, look['tile-avatar'])) / 100
    size = int(min(rect.width * share, rect.height * (0.6 if name_place != 'Hidden' else 0.8) * share / 0.74))
    name_height = int(rect.height * max(5, min(60, look['tile-name-size'])) / 100 * (0.75 if detail else 1))
    detail_height = int(rect.height * 0.1) if detail else 0
    # The place of the name : as wide as the tile (inside its border), or wider (it goes over)
    name_width = max(1, int(rect.width * max(30, min(300, look['tile-name-width'])) / 100) - 2 * border)
    inner = pygame.Rect(rect.centerx - name_width // 2, rect.y, name_width, rect.height)
    # The avatar never out of the tile : as large as the place left by the name allows
    margin = int(rect.height * 0.05) + border
    if name_place == 'Top':
        name = pygame.Rect(inner.x, rect.y + int(rect.height * 0.06), inner.width, name_height)
        detail_rect = pygame.Rect(inner.x, name.bottom, inner.width, detail_height)
        avatar_top = (detail_rect.bottom if detail else name.bottom) + int(rect.height * 0.03)
        size = max(1, min(size, rect.bottom - margin - avatar_top))
        avatar = pygame.Rect(rect.centerx - size // 2, avatar_top, size, size)
    elif name_place == 'Hidden':
        size = max(1, min(size, rect.height - 2 * margin))
        avatar = pygame.Rect(rect.centerx - size // 2, rect.centery - size // 2, size, size)
        name = detail_rect = None
    else:
        top = rect.y + int(rect.height * 0.07)
        size = max(1, min(size, rect.bottom - margin - name_height - detail_height - int(rect.height * 0.04) - top))
        avatar = pygame.Rect(rect.centerx - size // 2, top, size, size)
        name = pygame.Rect(inner.x, avatar.bottom + int(rect.height * 0.04), inner.width, name_height)
        detail_rect = pygame.Rect(inner.x, name.bottom, inner.width, detail_height)
    if name is not None:
        # Moved finely (the detail with it)
        shift = (int(rect.width * look['tile-name-x'] / 100), int(rect.height * look['tile-name-y'] / 100))
        name = name.move(shift)
        detail_rect = detail_rect.move(shift)
    # The button to take the player out, in its corner
    side = max(12, int(rect.width * max(5, min(60, look['tile-remove-size'])) / 100))
    high = int(side * 116 / 145)
    corner = look['tile-remove']
    remove_x = rect.right - side - int(side * 0.2) if corner.endswith('Right') else rect.x + int(side * 0.2)
    remove_y = rect.y + int(side * 0.2) if corner.startswith('Top') else rect.bottom - high - int(side * 0.2)
    remove_x += int(rect.width * look['tile-remove-x'] / 100)
    remove_y += int(rect.height * look['tile-remove-y'] / 100)
    return {'radius': radius, 'frame': frame, 'border': border, 'avatar': avatar, 'name': name,
            'detail': detail_rect if detail else None,
            'remove': pygame.Rect(remove_x, remove_y, side, high)}


class PlayersScreen:
    '''
    The screen of the players (see the module)
    '''
    def __init__(self, screen):
        self.screen = screen
        self.translate = screen.lang.translate
        self.avatars = cavatars.Avatars(screen.logs)
        self.surfaces = {}
        # The players linked to RaspyHub as last seen (wait_key)
        self.hub_changes = None
        # The journey of a game (include/cparcours.py) : its column of the steps, its decor, « Qui joue ? »
        self.journey = False

    # ------------------------------------------------------------------ drawing
    def image(self, file, width, height=None):
        '''
        An image at this size, smooth (kept : the same at each drawing)
        '''
        height = height or width
        key = (file, width, height)
        if key not in self.surfaces:
            try:
                picture = pygame.image.load(file).convert_alpha()
                self.surfaces[key] = pygame.transform.smoothscale(picture, (max(1, width), max(1, height)))
            except (pygame.error, OSError, ValueError) as error:
                self.screen.logs.warning(f"Image {file} not shown ({error})")
                self.surfaces[key] = None
        return self.surfaces[key]

    def cup(self, size):
        '''
        The cup of the end of the games (images/end_screen/trophy_or.png : 9 pictures side by side, the
        first one) fitting a square of size (kept)
        '''
        key = (TOURNAMENT_ICON, 'cup', size)
        if key not in self.surfaces:
            try:
                sheet = pygame.image.load(TOURNAMENT_ICON).convert_alpha()
                frame = sheet.subsurface((0, 0, sheet.get_width() // 9, sheet.get_height()))
                ratio = min(size / frame.get_width(), size / frame.get_height())
                self.surfaces[key] = pygame.transform.smoothscale(
                    frame, (max(1, int(frame.get_width() * ratio)), max(1, int(frame.get_height() * ratio))))
            except (pygame.error, OSError, ValueError) as error:
                self.screen.logs.warning(f"Image {TOURNAMENT_ICON} not shown ({error})")
                self.surfaces[key] = None
        return self.surfaces[key]

    def theme_colour(self):
        return tuple(self.screen.colorset['menu-border'])[:3]

    def place_in_game(self, index):
        '''
        The place in the game of the player shown at index (his colour Auto) ; None : none
        '''
        return index

    def game_colour(self, chosen, position):
        '''
        The colour of the player in the game : the one chosen, else (Auto) the one of his place
        (player1, player2... of the theme, as raspydarts.py gives it : the order of the tiles is the
        order of the game ; Rejouer keeps the colours). In teams, the second half of the players
        takes the colours of the first one : the game and its option are chosen after this screen,
        said in the editor
        '''
        if chosen is not None:
            return tuple(chosen)[:3]
        if position is None:
            return self.theme_colour()
        value = self.screen.colorset.get(f'player{position}')
        return tuple(value)[:3] if isinstance(value, (tuple, list)) and len(value) >= 3 else self.theme_colour()

    def draw_tile(self, rect, selected, label, file=None, chosen_colour=None, position=1, detail=None, adding=None):
        '''
        A tile : the avatar on a disc of the colour of the player, the name, the level of a robot,
        a border of the colour chosen (Auto : the colour of the theme), thicker when chosen. adding
        ('player', 'robot') : a tile to add one
        '''
        screen = self.screen
        look = tile_look(screen.colorset)
        layout = tile_layout(rect, look, selected, bool(detail))
        # The rounding chosen (Tuiles), else the one of the theme
        radius = layout['radius'] if layout['radius'] is not None else screen.get_radius(rect.height * 0.12)
        # (the tile itself, or its circle)
        frame = layout['frame']
        background = look['tile-selected' if selected else 'tile-bg']
        if background is not None and not (len(background) > 3 and background[3] == 0):
            screen.new_blit_rect2(frame, background[:3], corners='All', border_radius=radius)
        width = layout['border']
        # The border : the one of the theme (Tuiles), else the colour of the player (Auto : the one of
        # the theme)
        if look['tile-border'] is not None:
            border = look['tile-border']
        else:
            border = tuple(chosen_colour)[:3] if chosen_colour is not None and adding is None else self.theme_colour()
        if width and not (len(border) > 3 and border[3] == 0):
            cshapes.rect(screen.screen, border[:3], frame, width, border_radius=radius)
        text_color = (look['tile-text-selected'] if selected else look['tile-text']) or screen.colorset['menu-text-black']
        # (Transparente : no text)
        hidden_text = len(text_color) > 3 and text_color[3] == 0
        place = layout['avatar']
        size = place.width
        ring = None
        if adding is None:
            # The disc of the colour of the player behind the avatar (a ring around it) : its colour (Auto :
            # the one of the player) and its thickness (Tuiles)
            ring = look['tile-ring'] or self.game_colour(chosen_colour, position)
            thickness = max(0, min(30, look['tile-ring-size']))
            if thickness and not (len(ring) > 3 and ring[3] == 0):
                cshapes.circle(screen.screen, ring[:3], place.center, int(size * (0.5 + thickness / 100)))
        # A tile to add one : the image chosen in Boutons et raccourcis, shown as it is
        own = getattr(self, 'images_shown', {}).get('add_player' if adding == 'player' else 'add_robot') \
            if adding in ('player', 'robot') else None
        if own:
            picture = self.image(own, size)
            if picture is not None:
                screen.blit(picture, place.topleft)
        if adding == 'tournament':
            # The cup of the end of the games (the first of its 9 pictures), whole in the place of the avatar
            avatar, file = self.cup(size), None
            if avatar is not None:
                screen.blit(avatar, avatar.get_rect(center=place.center))
        avatar = self.image(file, size) if file is not None and not own else None
        if avatar is not None:
            if adding is not None:
                avatar = avatar.copy()
                avatar.set_alpha(110)
            screen.blit(avatar, place.topleft)
        if adding is not None and adding != 'tournament' and not own:
            # A big + over (or in place of) the avatar (of the colour of the border ; a transparent one :
            # the colour of the theme)
            border = border[:3] if not (len(border) > 3 and border[3] == 0) else self.theme_colour()
            cshapes.circle(screen.screen, border, place.center, max(4, size // 2), max(3, size // 24))
            plus, thickness = max(6, size // 4), max(4, size // 14)
            pygame.draw.rect(screen.screen, border, (place.centerx - plus, place.centery - thickness // 2, 2 * plus, thickness))
            pygame.draw.rect(screen.screen, border, (place.centerx - thickness // 2, place.centery - plus, thickness, 2 * plus))
        if layout['name'] is not None and not hidden_text:
            # A name of the colour of the ring it is written over (white on the white ring of a
            # player in Auto in Mes joueurs) : outlined
            outline = None
            if adding is None and ring is not None and sum(abs(a - b) for a, b in zip(text_color[:3], ring[:3])) < 150:
                outline = (0, 0, 0) if sum(text_color[:3]) > 384 else (255, 255, 255)
            screen.blit_text2(label, layout['name'], color=text_color[:3], outline=outline)
        if detail and layout['detail'] is not None and not hidden_text:
            screen.blit_text2(detail, layout['detail'], color=text_color[:3])

    def remove_button(self, tile_rect, selected):
        '''
        The button to take a player out of the game, in a corner of his tile (Tuiles : the top right
        one by default) : its rect
        '''
        rect = tile_layout(tile_rect, tile_look(self.screen.colorset), False)['remove']
        side, height = rect.width, rect.height
        icon_file = getattr(self, 'images_shown', {}).get('remove') or REMOVE_ICON
        icon = self.image(icon_file, side, height) if os.path.isfile(icon_file) else None
        if selected:
            # Chosen : a thin frame close around the icon
            cshapes.rect(self.screen.screen, self.screen.colorset['menu-border'], rect.inflate(10, 10), 3,
                             border_radius=side // 4)
        if icon is not None:
            self.screen.blit(icon, rect.topleft)
        else:
            cshapes.rect(self.screen.screen, (200, 30, 30), rect, border_radius=side // 4)
            self.screen.blit_text2('-', rect, color=(255, 255, 255))
        return rect

    def player_tile(self, rect, selected, players, index, players_color):
        name = players[index - 1]
        level = cavatars.robot_level(name)
        label, detail = cavatars.shown_name(name), None
        if cghost.is_ghost(name):
            # « Robot de Rémi » : as the game names it (not two tiles named Rémi)
            label = self.translate('ghost-of').replace('{name}', cghost.source_of(name))
        elif level is not None:
            detail = self.translate(cavatars.ROBOT_LEVELS[level][1])
        elif getattr(self, 'online', False):
            # The account online : as the other bornes show it
            from include import conlinenames    # pylint: disable=import-outside-toplevel
            label = conlinenames.of_accounts([name]).get(name, name)
        self.draw_tile(rect, selected, label, self.avatars.of(name), (players_color or {}).get(name), index, detail)

    def layout(self, count, area):
        '''
        The tiles of count items in the area : as large as possible (rects, the last row centred)
        '''
        gap = max(6, int(area.width * 0.012))
        best = None
        for columns in range(2, 9):
            rows = math.ceil(count / columns)
            width = min((area.width - (columns - 1) * gap) / columns,
                        ((area.height - (rows - 1) * gap) / rows) / TILE_RATIO)
            if best is None or width > best[0]:
                best = (width, columns, rows)
        width, columns, rows = int(best[0]), best[1], best[2]
        height = int(width * TILE_RATIO)
        left = area.x + (area.width - (columns * width + (columns - 1) * gap)) // 2
        top = area.y + (area.height - (rows * height + (rows - 1) * gap)) // 2
        rects = []
        for index in range(count):
            row, column = divmod(index, columns)
            shift = (columns - min(columns, count - row * columns)) * (width + gap) // 2
            rects.append(pygame.Rect(left + shift + column * (width + gap), top + row * (height + gap), width, height))
        return rects

    # ------------------------------------------------------------------ places and images (Boutons et raccourcis)
    def default_places(self):
        '''
        The places of the elements of the screen as the game draws them {name : rect}
        '''
        screen = self.screen
        if self.journey:
            return self.journey_places()
        side = screen.res_x_16
        # The buttons at the bottom where Screen.display_button puts them
        footer = {name: pygame.Rect(screen.footer_rect(special)) for name, special in
                  (('back', 'escape'), ('shake', 'refresh'), ('final', 'return'))}
        places = {'sets': pygame.Rect(side // 2, 3 * screen.res_y_16, 2 * side, 2 * side),
                  'mode': pygame.Rect(side // 2, 7 * screen.res_y_16, 2 * side, 2 * side),
                  'stats': pygame.Rect(side // 2, int(10.8 * screen.res_y_16), 2 * side, 2 * side),
                  'tiles': pygame.Rect(3 * side, int(2.9 * screen.res_y_16), 12 * side, int(10.6 * screen.res_y_16))}
        places.update(footer)
        return places

    def journey_places(self):
        '''
        The places in the journey : the tiles under « Qui joue ? », Manches and Mode at the bottom on the
        left, the buttons at the bottom on the right (under the column of the steps standing)
        '''
        from include import cparcours    # pylint: disable=import-outside-toplevel
        places = cparcours.Places(self.screen, cparcours.settings(self.screen)['column'])
        px = places.px
        final = places.primary()
        title = cparcours.title_place(places, places.top / places.unit + 40, 110)
        if places.portrait:
            top = places.top + px(170)
            back = places.back()
            return {'tiles': pygame.Rect(places.left, top, places.right - places.left, final.y - px(150) - top),
                    'sets': pygame.Rect(places.left, final.y - px(130), px(200), px(110)),
                    'mode': pygame.Rect(places.left + px(220), final.y - px(130), px(200), px(110)),
                    'stats': pygame.Rect(places.left + px(440), final.y - px(130), px(200), px(110)),
                    'shake': pygame.Rect(places.right - px(300), final.y - px(115), px(300), px(84)),
                    'back': back, 'final': final, 'title': title}
        top = px(200)
        back = pygame.Rect(final.x - px(20) - px(240), final.y, px(240), final.height)
        return {'tiles': pygame.Rect(places.left, top, places.right - places.left, final.y - px(40) - top),
                'sets': pygame.Rect(places.left, final.y - px(20), px(170), px(100)),
                'mode': pygame.Rect(places.left + px(190), final.y - px(20), px(170), px(100)),
                'stats': pygame.Rect(places.left + px(380), final.y - px(20), px(170), px(100)),
                'shake': pygame.Rect(back.x - px(20) - px(240), final.y, px(240), final.height),
                'back': back, 'final': final, 'title': title}

    def journey_part(self):
        ''' What the theme says of Qui joue ? in the journey (menu players, journey : places, hidden, buttons) '''
        from include import cparcours    # pylint: disable=import-outside-toplevel
        return cparcours.part(self.screen, 'players')

    def journey_background(self, title=None, background=False):
        '''
        The decor, the column of the steps and « Qui joue ? » (at title : its place being edited) : drawn once
        '''
        from include import cparcours    # pylint: disable=import-outside-toplevel
        screen = self.screen
        settings = cparcours.settings(screen)
        places = cparcours.Places(screen, settings['column'])
        colours = cparcours.palette(screen)
        question = self.translate('journey-who')
        given = self.journey_part()
        if title is None:
            title = cparcours.placed(screen, given, self.journey_places())['title']
        source = cparcours.source_of(screen, None, {'none': 'none', 'image': 'image'}.get(settings['decor'], 'theme'))
        if source[0] != 'none' and settings['decor'] != 'image':
            # The background of this screen as it was chosen (Boutons et raccourcis, the main one, the animated
            # one, the theme), seen as it is : not blurred under the decor
            animated = getattr(screen, 'bganim', None)
            own = self.menu_part().get('background') if background is False else background
            source = ('own', repr(own), repr(screen.menus().menu('main').get('background')),
                      str(screen.background), repr(screen.colorset.get('bg-global')),
                      getattr(animated, 'mode', None) if animated is not None else None)
        entries = cparcours.steps(screen, 0)
        key = ('journey', 'players', places.key, colours['key'], question, source, screen.defaultfontpath, repr(entries),
               repr(given), tuple(title))
        surface = cparcours.recall(key)
        if surface is None:
            started = time.perf_counter()
            if source[0] == 'own':
                self.draw_background(background)
                if places.column:
                    # (the column of the steps over it, see-through as on the decor)
                    column = pygame.Surface(places.column.size, pygame.SRCALPHA, 32)
                    column.fill(colours['column'] + (colours['column-alpha'],))
                    screen.screen.blit(column, places.column.topleft)
            else:
                screen.screen.blit(cparcours.decor(screen, source, colours, places), (0, 0))
            cparcours.draw_steps(screen, colours, places, entries)
            if not cparcours.is_hidden(given, 'title'):
                cparcours.title(screen, colours, places, question, title, 110)
            surface = cparcours.keep(key, screen.screen.copy())
            cparcours.took(screen, 'players background', started)
        else:
            screen.screen.blit(surface, (0, 0))

    def menu_part(self):
        '''
        What the menus of the theme say of this screen (menus > players)
        '''
        try:
            return self.screen.menus().menu('players') or {}
        except Exception:    # pylint: disable=broad-except
            return {}

    def places(self, chosen=None):
        '''
        The places of the elements : those chosen in Boutons et raccourcis (chosen : those being edited),
        else those of the game
        '''
        width, height = self.screen.res['x'], self.screen.res['y']
        places = self.default_places()
        if self.journey and chosen is None:
            # The journey : its own places (those chosen for the screen of always were made for the whole screen)
            from include import cparcours    # pylint: disable=import-outside-toplevel
            part = self.journey_part()
            given = part.get('places_portrait' if height > width else 'places') if isinstance(part, dict) else None
            return self.stats_beside(cparcours.placed(self.screen, part, places), given, self.hidden())
        given = chosen if chosen is not None else (self.menu_part().get('places') or {})
        for name, place in given.items():
            if name in places and isinstance(place, dict):
                try:
                    places[name] = pygame.Rect(int(float(place['x']) * width), int(float(place['y']) * height),
                                               max(8, int(float(place['width']) * width)), max(8, int(float(place['height']) * height)))
                except (KeyError, TypeError, ValueError):
                    continue
        return self.stats_beside(places, given, self.hidden() if chosen is None else ())

    def stats_beside(self, places, given, hidden):
        '''
        Statistiques in a theme whose boxes were placed before it came (4.6.13) : at the place of Mode when Mode
        is taken off, else beside Mode, else beside Manches, the same size (its place of always could be under
        the tiles moved there)
        '''
        given = given if isinstance(given, dict) else {}
        if 'stats' in given:
            return places
        if 'mode' in hidden and ('mode' in given or 'sets' not in given or 'sets' in hidden):
            places['stats'] = pygame.Rect(places['mode'])
            return places
        anchor = next((name for name in ('mode', 'sets') if name in given and name not in hidden), None)
        if anchor is None:
            return places
        rect = pygame.Rect(places[anchor])
        gap = max(8, self.screen.res['x'] // 100)
        rect.x = rect.right + gap if rect.right + gap + rect.width <= self.screen.res['x'] else rect.x - gap - rect.width
        places['stats'] = rect
        return places

    def image_file(self, name, images=None):
        '''
        The file of an image chosen in Boutons et raccourcis (images : those being edited), None : the
        one of the game
        '''
        given = images if images is not None else (self.menu_part().get('images') or {})
        path = given.get(name) if isinstance(given, dict) else None
        if not path:
            return None
        try:
            return self.screen.menu_painter().image_path(path)
        except Exception:    # pylint: disable=broad-except
            return None

    def side_boxes(self, sets, competition_mode, context, selected, places=None, hidden=()):
        '''
        Sets, Mode and Statistiques (a title on top, the value under it) at their places : their rects
        {id : rect}
        '''
        screen = self.screen
        colorset = screen.colorset
        places = places or self.places()
        zones = {}
        boxes = [(SETS, 'sets', str(sets))]
        if context == 'game':
            boxes.append((MODE, 'mode', 'competition' if competition_mode else 'leisure'))
            boxes.append((STATS, 'players-stats', 'yes' if getattr(screen, 'stats_counted', True) else 'no'))
        for ident, title, value in boxes:
            if BOXES[ident] in hidden or BOXES[ident] not in places:
                continue
            place = places[BOXES[ident]]
            rect = pygame.Rect(place.x, place.y, place.width, place.height // 2)
            screen.new_blit_rect2(rect, colorset['menu-alternate'], corners='Top')
            screen.blit_text2(title, rect, color=colorset['menu-text'])
            rect2 = pygame.Rect(rect.x, rect.bottom, rect.width, place.height - rect.height)
            if selected == ident:
                screen.new_blit_rect2(rect2, colorset['menu-selected'], padding=colorset['padding'],
                                      border_size=colorset['border-size'], border_color=colorset['menu-border'], corners='Bottom')
            else:
                screen.new_blit_rect2(rect2, colorset['menu-header'], alpha=166, corners='Bottom')
            screen.blit_text2(value, rect2, color=colorset['menu-text'])
            zones[ident] = rect2
        return zones

    # ------------------------------------------------------------------ the screen of the tiles
    def run(self, favorites, context='game', bank=None, sets=None, competition_mode=False, colors_available=None,
            players_color=None):
        from include import cparcours    # pylint: disable=import-outside-toplevel
        screen = self.screen
        translate = self.translate
        if context == 'pref':
            screen.dmd.send_text(translate('dmd-player-favorites'))
        elif context == 'bank':
            screen.dmd.send_text(translate('dmd-player-bank'))
        else:
            screen.dmd.send_text(translate('dmd-player-choice'))
        players = [player for player in favorites if len(player) > 0]
        if context in ('game', 'netcreate', 'netjoin'):
            random.shuffle(players)
        if not players:
            players.append(f"{translate('Player')} 1")
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        if context == 'game' and craspyhub.linked():
            # The matches of tournaments to play read again in the background (those read before shown)
            craspyhub.tournament_matches_later(craspyhub.game_version(), screen.logs)
            # The players added on compte.raspyhub.fr too (the state from before the reading : see wait_key)
            self.hub_changes = craspyhub.players_changes()
            craspyhub.refresh_later(craspyhub.game_version(), screen.logs)
        self.colors = [(value, tuple(pygame.Color(value))[:3]) for value in colors_available or []
                       if value in pygame.color.THECOLORS]
        online = self.online = context in ('netcreate', 'netjoin')
        creating = context == 'netcreate' and getattr(screen, 'room_creation', False)
        self.journey = (context == 'game' or creating) and cparcours.used(screen, 'games')
        if context == 'game' or creating:
            # A new journey : the screens shown from now on
            cparcours.journey(screen)['shown'] = set()
            # (the logos chosen at random in their folder : others this time)
            cparcours.new_visit()
        selected = FINAL
        shown_count = None
        # The orders given by Mélanger (see shake)
        shaken = []

        while True:
            count = len(players)
            if shown_count != count:
                screen.dmd.send_text(screen.lang.translate('1 joueur' if count == 1 else '{n} joueurs').format(n=count))
                shown_count = count
            can_add = context in ('pref', 'bank') or count < MAX_PLAYERS
            # (online : the account of the borne first, then those who play with it on this borne ; no
            # robot, its darts are thrown on one borne only)
            items = list(range(1, count + 1)) + ([ADD] + ([] if online else [ROBOT]) if can_add else [])
            if context == 'game' and craspyhub.matches_here():
                items.append(TOURNAMENT)
            zones = self.draw_screen(players, players_color, items, selected, sets, competition_mode, context, online)
            if selected not in zones:
                selected = FINAL
            screen.update_screen()
            if self.journey:
                # Type de jeu made while waiting (seen at once after Continuer)
                try:
                    from include import cparcourstype    # pylint: disable=import-outside-toplevel
                    # (the players shown : those of the steps of the screens to come)
                    cparcours.journey(screen)['players'] = [name for name in players if len(name) > 0]
                    cparcourstype.warm(screen)
                except Exception as error:    # pylint: disable=broad-except
                    screen.logs.warning(f"Journey : Type de jeu not prepared ({error})")

            key = self.wait_key(['alpha', 'num', 'fx', 'math', 'arrows'],
                                ['PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON', 'EXTRABUTTON', 'escape', 'enter',
                                 'backspace', 'tab', 'TOGGLEFULLSCREEN', 'space', 'single-click', 'wheel'],
                                events=[(screen.wait_event_time, 'EVENT', 'wait')])
            if key is False:
                # A phone sent an image : the tiles drawn again
                continue
            # The button of a tile is in it : the click on the button first
            clicked = screen.is_clicked({ident: rect for ident, rect in zones.items() if ident > REMOVE}, key) \
                or screen.is_clicked(zones, key)
            if clicked:
                selected = clicked
                key = 'enter'
            order = [box for ident in items for box in ((ident, REMOVE + ident) if ident < ADD and REMOVE + ident in zones else (ident,))]
            # Right and left : everything as it is drawn (the tiles each followed by its button to take
            # the player out, what is under them), round : a knob goes through it all
            order = self.reading_order(order, zones)
            # (a knob or a wheel : the same way)
            if key in ('wheel-up', 'wheel-down'):
                key = LEFT_KEYS[0] if key == 'wheel-up' else RIGHT_KEYS[0]
            if key in LEFT_KEYS + RIGHT_KEYS and selected in order:
                selected = order[(order.index(selected) + (1 if key in RIGHT_KEYS else -1)) % len(order)]
                continue
            # Up and down (and right and left out of the tiles) : the closest box, the buttons of the
            # tiles left out (they are in the tiles : they made the arrows jump over them)
            moved = screen.spatial_step([(ident, rect) for ident, rect in zones.items() if ident < REMOVE],
                                        selected - REMOVE if selected > REMOVE else selected, key)
            if moved != (selected - REMOVE if selected > REMOVE else selected) and key not in ENTER_KEYS:
                selected = moved
                continue
            if key in TARGET_VOLUME_KEYS:
                screen.volume_key(key)
                continue
            if isinstance(key, str) and key.startswith('F') and key[1:].isdigit() and 1 <= int(key[1:]) <= count:
                selected = int(key[1:])
                key = 'enter'
            player = selected if selected < ADD else None

            # The screen left
            if key in ESCAPE_KEYS or (key in ENTER_KEYS and selected == BACK):
                if context in ('pref', 'bank'):
                    return sets, 'escape', players_color
                if not online:
                    # (a match of a tournament chosen : forgotten with the players)
                    self.keep_match(())
                return sets, 'escape', competition_mode, players_color
            if key in SAVE_KEYS or (key in CONTINUE_KEYS and (key != 'BTN_NEXTPLAYER' or player is None)) \
                    or (key in ENTER_KEYS and selected == FINAL):
                chosen = [name for name in players if len(name) > 0]
                screen.define_constants(len(chosen))
                if context in ('pref', 'bank'):
                    return sets, sorted(chosen), players_color
                if online:
                    return sets, chosen, True, players_color
                self.keep_match(chosen)
                cparcours.reached(screen, 0, list(chosen), 'players')
                return sets, chosen, competition_mode, players_color

            if key in TAB_KEYS or (key in ENTER_KEYS and selected == SHAKE):
                if count > 1 and not online:
                    screen.play_sound('shakeitbaby')
                    shake(players, shaken)
            elif key in PLUS_KEYS or (key in ENTER_KEYS and selected == ADD):
                # (online, « Joueur 2 » would be refused when another borne has one : the name of the account)
                if can_add and self.add_player(players, bank, players[0] if online else None):
                    selected = self.added(players, context)
            elif key in ENTER_KEYS and selected == ROBOT:
                if can_add and not online and self.add_robot(players):
                    selected = self.added(players, context)
            elif key in ENTER_KEYS and selected == TOURNAMENT:
                if self.choose_match(players):
                    selected = FINAL
                    if cimposed.imposed_sets(screen) in (1, 2, 3, 5, 10):
                        # The sets imposed by the tournament
                        sets = cimposed.imposed_sets(screen)
            # (the button « - » on the button of a tile to take its player out : that player too)
            elif (key in MINUS_KEYS and (player is not None or selected > REMOVE) or key in ENTER_KEYS and selected > REMOVE) and count > 1:
                index = player if player is not None else selected - REMOVE
                if online and index == 1:
                    continue
                self.remove(players, index, players_color)
                selected = max(1, min(index, len(players)))
            elif key in EXTRA_KEYS and player is not None and cavatars.robot_level(players[player - 1]) is not None:
                # A robot : its next level (a robot stays a robot, a player a player)
                old = players[player - 1]
                level = (cavatars.robot_level(old) + 1) % len(cavatars.ROBOT_LEVELS)
                players[player - 1] = cavatars.robot_name(old, level)
                self.follow(old, players[player - 1], players_color)
            elif key == '*' and player is not None and players_color is not None:
                # As before : the list of the colours
                self.colour_list(players, player, players_color)
            elif key in ENTER_KEYS and selected == SETS and cimposed.imposed_sets(screen) is not None and not online:
                cimposed.refuse(screen)
            elif key in ENTER_KEYS and selected == SETS:
                value = screen.dropdown(zones[SETS].x, zones[SETS].y, [(x, x) for x in (1, 2, 3, 5, 10)], width=2 * screen.res_x_16)
                if value != 'escape':
                    sets = int(value)
            elif key in ENTER_KEYS and selected == MODE:
                competition_mode = not competition_mode
            elif key in ENTER_KEYS and selected == STATS:
                screen.stats_counted = not getattr(screen, 'stats_counted', True)
            elif key in ENTER_KEYS and player is not None and cghost.is_ghost(players[player - 1]):
                # A ghost : its colour only (its name and its avatar are those of its player)
                if players_color is not None:
                    self.colour_list(players, player, players_color)
            elif key in ENTER_KEYS and player is not None:
                account = online and player == 1
                if self.edit(players, player, players_color, count > 1 and not account, fixed_name=account) == 'removed':
                    selected = max(1, min(player, len(players)))

    @staticmethod
    def reading_order(tiles, zones):
        '''
        The order of right and left : Manches and Mode when they are beside the tiles, the tiles (with their
        buttons), then what is under them, line by line from the left : the places are those of the theme
        '''
        tiles = [ident for ident in tiles if ident in zones]
        bottom = max((zones[ident].bottom for ident in tiles), default=0)
        sides = [ident for ident in (SETS, MODE, STATS) if ident in zones and zones[ident].centery <= bottom]
        under = sorted((ident for ident in (SETS, MODE, STATS, BACK, SHAKE, FINAL) if ident in zones and ident not in sides),
                       key=lambda ident: zones[ident].centery)
        lines = []
        for ident in under:
            first = zones[lines[-1][0]] if lines else None
            if first is not None and zones[ident].top < first.bottom and first.top < zones[ident].bottom:
                lines[-1].append(ident)
            else:
                lines.append([ident])
        return sides + tiles + [ident for line in lines for ident in sorted(line, key=lambda ident: zones[ident].x)]

    def hidden(self, hidden=None):
        '''
        The elements taken off the screen (hidden : those being edited)
        '''
        if hidden is not None:
            given = hidden
        elif self.journey:
            given = self.journey_part().get('hidden') or []
        else:
            given = self.menu_part().get('hidden') or []
        return {name for name in given if name in REMOVABLE} if isinstance(given, (list, tuple, set)) else set()

    def draw_background(self, background=False):
        '''
        The background of the screen : the one chosen in Boutons et raccourcis (background : the one
        being edited ; None : the theme), else the one of the theme
        '''
        screen = self.screen
        block = self.menu_part().get('background') if background is False else background
        if isinstance(block, dict) and isinstance(block.get('animated'), dict):
            animated = getattr(screen, 'bganim', None)
            if background is False and animated is not None and animated.mode:
                # Shown by the animated background (its layer)
                screen.display_background()
                return
            from include import cbgchooser    # pylint: disable=import-outside-toplevel
            still = cbgchooser.still_of(screen, block['animated'], screen.screen.get_size())
            if still is not None:
                screen.screen.blit(still, (0, 0))
                return
            block = None
        if block:
            from include import cmenustyle    # pylint: disable=import-outside-toplevel
            if isinstance(block, dict):
                block = cmenustyle.merge({'fit': 'cover'}, block)
            try:
                screen.screen.fill((0, 0, 0))
                screen.screen.blit(screen.menu_painter().background(block, screen.screen.get_size()), (0, 0))
                return
            except Exception as error:    # pylint: disable=broad-except
                screen.logs.warning(f"Players : background {block} not shown ({error})")
        screen.display_background()

    def footer_button(self, place, text, selected, rect, buttons=None, own_text=True):
        '''
        Retour, Mélanger or Continuer at its place : with its name and look chosen in Boutons et
        raccourcis (buttons : those being edited) drawn as the buttons of the menus, else as always.
        own_text False : the text of the game kept (Enregistrer of the favorites). Its rect
        '''
        from include import cparcours    # pylint: disable=import-outside-toplevel
        screen = self.screen
        if buttons is not None:
            given = buttons
        elif self.journey:
            # (the journey : the looks chosen for it, else those of the screen of always)
            given = self.journey_part().get('buttons') or self.menu_part().get('buttons') or {}
        else:
            given = self.menu_part().get('buttons') or {}
        look = given.get(place) if isinstance(given, dict) else None
        style = [key for key in look if key not in ('id', 'text')] if isinstance(look, dict) else []
        if self.journey and not style:
            # The buttons of the journey : pills, Continuer in the colour of what is chosen (its name chosen)
            if own_text:
                text = screen.look_text(look, text)
            places = cparcours.Places(screen, cparcours.settings(screen)['column'])
            return cparcours.button(screen, cparcours.palette(screen), places, rect, self.translate(text),
                                    primary=place == 'final', focus=selected)
        if not style and not (own_text and isinstance(look, dict) and 'text' in look):
            return pygame.Rect(screen.display_button(selected, text, special='escape', rect=rect))
        button = {key: value for key, value in look.items() if key != 'id'}
        button['id'] = place
        # (its text may give only a look, without a name : the one of the game in it)
        given = button.get('text')
        if not own_text or given is None:
            button['text'] = text
        elif isinstance(given, dict) and not set(given) <= screen.LANGUAGES and given.get('text') is None:
            button['text'] = dict(given, text=text)
        return pygame.Rect(screen.draw_menu_footer(self.menu_part(), button, selected, rect=rect))

    def draw_screen(self, players, players_color, items, selected, sets, competition_mode, context, online,
                    places=None, images=None, hidden=None, background=False, buttons=None):
        '''
        The whole screen : header, tiles, Manches and Mode, the buttons at the bottom, at their places
        (places, images, buttons : those being edited in Boutons et raccourcis). Its zones {id : rect}
        '''
        screen = self.screen
        translate = self.translate
        places = places or self.places()
        hidden = self.hidden(hidden)
        self.images_shown = {name: self.image_file(name, images) for name in IMAGES}
        count = len(players)
        if self.journey:
            self.journey_background(places.get('title'), background)
        else:
            self.draw_background(background)
            screen.menu_header(translate('players-names'), translate('players-tiles-subtitle'))
        rects = dict(zip(items, self.layout(len(items), places['tiles'])))
        zones = {}
        for ident, rect in rects.items():
            if ident < ADD:
                self.player_tile(rect, selected == ident, players, ident, players_color)
                if count > 1 and not (online and ident == 1):
                    zones[REMOVE + ident] = self.remove_button(rect, selected == REMOVE + ident)
            elif ident == TOURNAMENT:
                self.draw_tile(rect, selected == ident, translate('players-tournament'), TOURNAMENT_ICON, adding='tournament')
            else:
                adding = 'player' if ident == ADD else 'robot'
                file = self.avatars.of(f"{cavatars.ROBOT_LEVELS[2][0]}Robot") if adding == 'robot' else None
                self.draw_tile(rect, selected == ident, translate('players-add-robot' if adding == 'robot' else 'players-add-player'),
                               file, adding=adding)
            zones[ident] = rect
        if sets is not None:
            zones.update(self.side_boxes(sets, competition_mode, context, selected, places, hidden))
        fast = bool(screen.config.get_value('SectionGlobals', 'fast_games_mode', False)) and context in ('game', 'netcreate', 'netjoin')
        zones[BACK] = self.footer_button('back', 'main-menu' if fast else 'back', selected == BACK, places['back'], buttons)
        if count > 1 and not online and 'shake' not in hidden:
            zones[SHAKE] = self.footer_button('shake', 'shake', selected == SHAKE, places['shake'], buttons)
        final = 'continue' if context not in ('pref', 'bank') else 'save'
        zones[FINAL] = self.footer_button('final', final, selected == FINAL, places['final'], buttons,
                                          own_text=context not in ('pref', 'bank'))
        return zones

    # ------------------------------------------------------------------ actions
    def add_player(self, players, bank, base=None):
        '''
        A player added : one of the bank of names (a list), else « Joueur n » (base : « base n »). True : added
        '''
        base = base or self.translate('Player')
        number = len(players) + 1
        while f"{base} {number}" in players:
            number += 1
        new_player = f"{base} {number}"
        if bank is not None:
            # Those added on compte.raspyhub.fr since the start, or while this screen is shown
            from include import cplayersdata    # pylint: disable=import-outside-toplevel
            cplayersdata.take_linked(self.screen.config, self.screen.logs)
            bank = cplayersdata.unique([name for name in list(bank) + cplayersdata.read(self.screen.config)[0] if name])
        if bank and len(bank[0]) > 0:
            taken = [cavatars.shown_name(player).casefold() for player in players]
            missing = [(name, name) for name in bank if name.casefold() not in taken] + [(new_player, new_player)]
            if len(missing) > 1:
                # Each with his avatar (the one chosen ; none : the icon of a random one)
                new_player = self.pick_list(self.translate('players-add-player'),
                                            [(name, label, cavatars.path(self.avatars.chosen_of(name)) or RANDOM_ICON)
                                             for name, label in missing])
        if new_player is None:
            return False
        players.append(new_player)
        return True

    def choose_match(self, players):
        '''
        A match of a tournament of RaspyHub chosen (its two players linked to this borne) : they are the
        players, the game of the tournament comes next (else one of its family), the game sent to
        RaspyHub says which match it was (include/cjournal.py). True : chosen
        '''
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        screen = self.screen
        matches = craspyhub.matches_here()
        if not matches:
            return False
        def label(item):
            # (the round : the two matches of the same players told apart, home and away)
            text = f"{item['player_name']} – {item['opponent_name']} · {item['tournament'].get('name') or ''}"
            if isinstance(item.get('round'), int):
                text += ' · ' + self.translate('tournament-round').replace('{n}', str(item['round']))
            return text
        items = [(number, label(item), self.avatars.of(item['opponent_name'])) for number, item in enumerate(matches)]
        chosen = self.pick_list(self.translate('tournament-pick'), items)
        if chosen is None:
            return False
        item = matches[chosen]
        tournament = item['tournament']
        players[:] = [item['player_name'], item['opponent_name']]
        match = {'match': item['match'], 'players': list(players), 'game': tournament.get('game'),
                 'family': tournament.get('family') or 'any', 'target': None, 'options': None, 'sets': None}
        if tournament.get('options_free') is False and isinstance(tournament.get('options'), dict) and tournament.get('game'):
            # Options imposées : its options of rules and its sets locked (include/cimposed.py)
            match['options'] = dict(tournament['options'])
            match['sets'] = tournament.get('sets')
        found = self.game_file(tournament.get('game'))
        if found is not None:
            # The game of the tournament : straight to its options after Continuer
            match['target'] = ('game', f"{found[0]}.{found[1].replace('_', ' ')}")
            screen.menu_target = match['target']
        screen.tournament_match = match
        screen.logs.info(f"RaspyHub : tournament match {item['match']} chosen ({tournament.get('name')})")
        rules = tournament.get('rules') or ''
        lines = [str(tournament.get('name') or '')] + ([rules] if rules else [])
        if match['options'] is not None:
            lines.append(self.translate('tournament-options-imposed'))
        screen.message(lines, 3500, None, 'middle', 'big')
        return True

    @staticmethod
    def game_file(game):
        ''' The category and the file of a game of the borne (Ho_One : ('classic', 'Ho_One')), None '''
        if not game:
            return None
        for category in sorted(os.listdir(os.path.join(cpaths.ROOT_DIR, 'games'))):
            if os.path.isfile(os.path.join(cpaths.ROOT_DIR, 'games', category, f"{game}.py")):
                return category, game
        return None

    def keep_match(self, chosen):
        '''
        Continuer : the match of a tournament chosen kept only if its two players are still the players
        (Retour : no players, forgotten)
        '''
        screen = self.screen
        match = getattr(screen, 'tournament_match', None)
        if match is not None and sorted(chosen) != sorted(match['players']):
            if match.get('target') is not None and screen.menu_target == match['target']:
                screen.menu_target = None
            screen.tournament_match = None

    def added(self, players, context):
        '''
        A player or a robot just added (the last one) : the players shuffled if the setting asks for it
        (Paramétrage du jeu > Partie ; not online, where Mélanger is not either), always in another
        order than the one they are in. Its place, to select it
        '''
        new_player = players[-1]
        if context == 'game' and self.screen.is_true(self.screen.config.get_value('SectionGlobals', 'shuffle_on_add')):
            before = list(players)
            while players == before:
                random.shuffle(players)
        return players.index(new_player) + 1

    def add_robot(self, players):
        '''
        A robot added (« Robot n ») at the level chosen in a list. True : added
        '''
        level = self.pick_level(None, ghost=True)
        if level is None:
            return False
        if level == 'ghost':
            return self.add_ghost(players)
        number = 1
        names = [cavatars.shown_name(player).casefold() for player in players]
        while f"{self.translate('robot-name')} {number}".casefold() in names:
            number += 1
        players.append(cavatars.robot_name(f"{self.translate('robot-name')} {number}", level))
        return True

    def wait_key(self, *args, **kwargs):
        '''
        An input, as listen_inputs ; False : the avatars changed meanwhile (a phone sent one, the
        page Joueurs), or the players linked to RaspyHub, the screen to draw again. Looked at every second
        '''
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        if self.hub_changes is None:
            self.hub_changes = craspyhub.players_changes()
        while True:
            key = self.screen.rpi.listen_inputs(*args, timeout=1000, **kwargs)
            if key is not False:
                return key
            changes = craspyhub.players_changes()
            if self.avatars.refresh() or changes != self.hub_changes:
                self.hub_changes = changes
                return False

    def selfie(self, name):
        '''
        A photo of the player by the webcam of the borne : the picture shown live in a circle,
        Prendre la photo (a count of SELFIE_COUNT seconds), then Garder or Refaire. The file of the
        image kept (round, with his images), None : none
        '''
        screen = self.screen
        translate = self.translate
        camera = getattr(screen, 'camera', None)
        if camera is None or not camera.is_connected():
            screen.message([translate('player-photo-no-camera')], 2500, 'menu-ko', 'middle', 'big')
            return None
        from include import ccamera    # pylint: disable=import-outside-toplevel
        side = int(screen.res['y'] * 0.62)
        circle = pygame.Rect((screen.res['x'] - side) // 2, int(2.9 * screen.res_y_16), side, side)
        # The picture shown round, as the avatar it gives
        mask = pygame.Surface((side, side), pygame.SRCALPHA)
        mask.fill((0, 0, 0, 0))
        cshapes.circle(mask, (255, 255, 255, 255), (side // 2, side // 2), side // 2)
        frame = taken = None
        stamp = None
        count_end = None
        selected = OK
        camera.camera_start()
        try:
            while True:
                if taken is None:
                    path = ccamera.RECORDER.last_picture()
                    try:
                        mtime = os.path.getmtime(path) if path else None
                    except OSError:
                        mtime = None
                    if mtime is not None and mtime != stamp:
                        stamp = mtime
                        try:
                            frame = self.square_picture(pygame.image.load(path), camera)
                        except (pygame.error, OSError):
                            pass
                    if count_end is not None and time.monotonic() >= count_end:
                        # The photo : the last picture of the webcam
                        taken, count_end, selected = frame, None, OK
                screen.display_background()
                screen.menu_header(translate('player-photo-title'), translate('player-photo-hint' if taken is None else 'player-photo-check'))
                shown = taken if taken is not None else frame
                if shown is not None:
                    round_picture = pygame.transform.smoothscale(shown, (side, side)).convert_alpha()
                    round_picture.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                    screen.screen.blit(round_picture, circle.topleft)
                else:
                    cshapes.circle(screen.screen, screen.colorset['menu-buttons'], circle.center, side // 2)
                    screen.blit_text2(translate('player-photo-starting'), circle.inflate(-side // 5, -side // 2),
                                      color=screen.colorset['menu-text-black'])
                cshapes.circle(screen.screen, screen.colorset['menu-border'], circle.center, side // 2, 4)
                if count_end is not None:
                    number = str(max(1, int(count_end - time.monotonic()) + 1))
                    screen.blit_text2(number, circle.inflate(-side // 3, -side // 3), color=(255, 255, 255))
                zones = {CANCEL: pygame.Rect(screen.display_button(selected == CANCEL, 'cancel', special='escape'))}
                if taken is None:
                    zones[OK] = pygame.Rect(screen.display_button(selected == OK, 'player-photo-take', special='return'))
                else:
                    zones[TAKE_OUT] = pygame.Rect(screen.display_button(selected == TAKE_OUT, 'player-photo-again', special='refresh'))
                    zones[OK] = pygame.Rect(screen.display_button(selected == OK, 'player-photo-keep', special='return'))
                screen.update_screen()
                key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'PLAYERBUTTON',
                                                            'BACKUPBUTTON', 'GAMEBUTTON'], context='editing',
                                               timeout=SELFIE_FRAME)
                clicked = screen.is_clicked(zones, key)
                if clicked:
                    selected, key = clicked, 'enter'
                if key is False:
                    continue
                if key in LEFT_KEYS + RIGHT_KEYS + UP_KEYS + DOWN_KEYS:
                    order = [ident for ident in (CANCEL, TAKE_OUT, OK) if ident in zones]
                    selected = order[(order.index(selected) + (1 if key in RIGHT_KEYS + DOWN_KEYS else -1)) % len(order)] \
                        if selected in order else OK
                elif key in ESCAPE_KEYS or (key in ENTER_KEYS and selected == CANCEL):
                    return None
                elif key in ENTER_KEYS and selected == TAKE_OUT:
                    taken, selected = None, OK
                elif key in ENTER_KEYS and selected == OK:
                    if taken is None:
                        if frame is not None and count_end is None:
                            count_end = time.monotonic() + SELFIE_COUNT
                        continue
                    # Framed as wanted (Annuler : the photo checked again)
                    square = self.crop_picture(taken)
                    if square is None:
                        continue
                    return self.keep_picture(name, taken.subsurface(square).copy())
        finally:
            camera.camera_stop()

    def crop_picture(self, picture):
        '''
        A photo (pygame) framed as the avatar it gives : the round in the middle of the screen, the photo
        moved under it (slid with the mouse or a finger, the arrows) and enlarged (Zoom + / Zoom -, + / -).
        The square of the photo chosen (pygame.Rect, in its pixels), None : Annuler
        '''
        screen = self.screen
        translate = self.translate
        width, height = picture.get_size()
        short = min(width, height)
        diameter = int(screen.res['y'] * 0.58)
        circle = pygame.Rect((screen.res['x'] - diameter) // 2, int(2.9 * screen.res_y_16), diameter, diameter)
        # The photo around the round too (darkened), in this box
        # (as high as the round : wider, it went over the line of help under the title)
        view = circle.inflate(int(diameter * 0.9), 0).clip(screen.screen.get_rect())
        veil = pygame.Surface(view.size, pygame.SRCALPHA)
        veil.fill((0, 0, 0, 160))
        cshapes.circle(veil, (0, 0, 0, 0), (circle.centerx - view.x, circle.centery - view.y), diameter // 2)
        state = {'zoom': 1.0, 'x': width / 2, 'y': height / 2}
        selected = OK

        def side():
            return short / state['zoom']

        def keep_inside():
            half = side() / 2
            state['x'] = min(max(state['x'], half), width - half)
            state['y'] = min(max(state['y'], half), height - half)

        def zoom(factor):
            state['zoom'] = min(ZOOM_MAX, max(1.0, state['zoom'] * factor))
            keep_inside()

        def square():
            size = max(1, int(side()))
            left = int(min(max(0, state['x'] - size / 2), width - size))
            top = int(min(max(0, state['y'] - size / 2), height - size))
            return pygame.Rect(left, top, size, size)

        def draw(fast=False):
            screen.display_background()
            screen.menu_header(translate('player-crop-title'), translate('player-crop-hint'))
            scale = diameter / side()
            # The part of the photo under the box, scaled to it
            left = state['x'] - (circle.centerx - view.x) / scale
            top = state['y'] - (circle.centery - view.y) / scale
            part = pygame.Rect(int(left), int(top), int(view.width / scale) + 2, int(view.height / scale) + 2)
            shown = part.clip(pygame.Rect(0, 0, width, height))
            pygame.draw.rect(screen.screen, (0, 0, 0), view)
            if shown.width > 0 and shown.height > 0:
                size = (max(1, int(shown.width * scale)), max(1, int(shown.height * scale)))
                zoomed = (pygame.transform.scale if fast else pygame.transform.smoothscale)(picture.subsurface(shown), size)
                screen.screen.blit(zoomed, (view.x + int((shown.x - left) * scale), view.y + int((shown.y - top) * scale)))
            screen.screen.blit(veil, view.topleft)
            cshapes.circle(screen.screen, screen.colorset['menu-border'], circle.center, diameter // 2, 4)
            zones = {CANCEL: pygame.Rect(screen.display_button(selected == CANCEL, 'cancel', special='escape'))}
            middle = pygame.Rect(screen.footer_rect('refresh'))
            gap = screen.res_x_16 // 4
            for ident, text, offset in ((ZOOM_OUT, 'player-crop-zoom-out', -1), (ZOOM_IN, 'player-crop-zoom-in', 1)):
                rect = middle.copy()
                rect.centerx = middle.centerx + offset * (middle.width // 2 + gap)
                zones[ident] = pygame.Rect(screen.display_button(selected == ident, text, special='refresh', rect=rect))
            zones[OK] = pygame.Rect(screen.display_button(selected == OK, 'validate', special='return'))
            screen.update_screen()
            return zones

        def follow(start):
            # Pressed on the photo : it follows the mouse or the finger until lifted
            screen_w, screen_h = screen.screen.get_size()
            last = start
            end = time.monotonic() + 60
            while time.monotonic() < end:
                moved = False
                for event in pygame.event.get((pygame.FINGERMOTION, pygame.FINGERUP, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP)):
                    if getattr(event, 'touch', False):
                        continue    # (the mouse of the system that follows a finger)
                    if event.type == pygame.MOUSEMOTION and not event.buttons[0]:
                        continue
                    if event.type in (pygame.FINGERMOTION, pygame.FINGERUP):
                        position = (event.x * screen_w, event.y * screen_h)
                    else:
                        position = event.pos
                    scale = diameter / side()
                    state['x'] -= (position[0] - last[0]) / scale
                    state['y'] -= (position[1] - last[1]) / scale
                    last = position
                    keep_inside()
                    moved = True
                    if event.type in (pygame.FINGERUP, pygame.MOUSEBUTTONUP):
                        draw()
                        return
                if moved:
                    draw(fast=True)
                time.sleep(0.01)
            draw()

        while True:
            zones = draw()
            key = screen.rpi.listen_inputs(['arrows', 'math'], ['escape', 'enter', 'space', 'single-click', 'PLAYERBUTTON',
                                                                'BACKUPBUTTON', 'GAMEBUTTON'], context='editing')
            clicked = screen.is_clicked(zones, key)
            if clicked:
                selected, key = clicked, 'enter'
            elif isinstance(key, tuple) and view.collidepoint(key[0], key[1]):
                follow(key)
                continue
            if key in PLUS_KEYS:
                zoom(ZOOM_STEP)
            elif key in MINUS_KEYS:
                zoom(1 / ZOOM_STEP)
            elif key in LEFT_KEYS + RIGHT_KEYS + UP_KEYS + DOWN_KEYS:
                # The arrows move the photo ; Échap : Annuler
                step = side() * CROP_MOVE
                state['x'] += step if key in RIGHT_KEYS else -step if key in LEFT_KEYS else 0
                state['y'] += step if key in DOWN_KEYS else -step if key in UP_KEYS else 0
                keep_inside()
            elif key in ENTER_KEYS and selected in (ZOOM_IN, ZOOM_OUT):
                # (a button of the zoom pressed : Entrée validates again after it)
                zoom(ZOOM_STEP if selected == ZOOM_IN else 1 / ZOOM_STEP)
                selected = OK
            elif key in ESCAPE_KEYS or (key in ENTER_KEYS and selected == CANCEL):
                return None
            elif key in ENTER_KEYS:
                return square()

    @staticmethod
    def square_picture(picture, camera):
        '''
        The middle square of a picture of the webcam, turned as the webcam is set
        '''
        width, height = picture.get_size()
        side = min(width, height)
        square = picture.subsurface(pygame.Rect((width - side) // 2, (height - side) // 2, side, side)).copy()
        return pygame.transform.flip(square, bool(getattr(camera, 'flip_horizontal', False)),
                                     bool(getattr(camera, 'flip_vertical', False)))

    def keep_picture(self, name, surface):
        '''
        A picture (pygame) kept as an image of the player : its file, None if it could not be
        '''
        try:
            from PIL import Image    # pylint: disable=import-outside-toplevel
            picture = Image.frombytes('RGB', surface.get_size(), pygame.image.tostring(surface, 'RGB'))
            return cavatars.save_own(name, picture)
        except Exception as error:    # pylint: disable=broad-except
            self.screen.logs.error(f"Players : photo not kept ({error})")
            self.screen.message([self.translate('player-photo-error')], 2500, 'menu-ko', 'middle', 'big')
            return None

    def theme_dir(self):
        return getattr(self.screen.file_class, 'theme_dir', None)

    def from_file(self, name):
        '''
        An image or a folder of images chosen in the explorer (USB keys, any folder of the card) :
        an image for this player (his photos and drawings) or for all the players (the avatars of
        the theme, the folder named after the one it comes from) ; a folder : all its images for all
        the players. The avatar now (an image for him ; the first image added for all), None : none
        '''
        screen = self.screen
        translate = self.translate
        from include import cexplorer    # pylint: disable=import-outside-toplevel
        chosen = cexplorer.explore(screen, translate('player-file-title'), None, kinds=cexplorer.IMAGES, pick_folder=True,
                                   subtitle=translate('player-file-hint'))
        if not chosen or not isinstance(chosen, str) or not os.path.exists(chosen):
            return None
        theme_dir = self.theme_dir()
        theme = os.path.basename(theme_dir.rstrip(os.sep)) if theme_dir else ''
        if os.path.isdir(chosen):
            files = [os.path.join(chosen, file) for file in sorted(os.listdir(chosen))
                     if file.lower().endswith(cexplorer.IMAGES) and os.path.isfile(os.path.join(chosen, file))]
            if not files or not theme_dir:
                screen.message([translate('player-file-none')], 2000, 'menu-ko', 'middle', 'big')
                return None
            question = translate('player-file-folder').replace('{n}', str(len(files))).replace('{theme}', theme)
            if self.pick_list(question, [('no', translate('player-image-keep-out'), None),
                                         ('yes', translate('player-file-add-all'), files[0])], 'yes') != 'yes':
                return None
            screen.message([translate('player-file-copying')], 300, None, 'middle', 'big')
            written = cavatars.import_to_theme(files, theme_dir, os.path.basename(chosen.rstrip(os.sep)))
            screen.message([translate('player-file-added').replace('{n}', str(len(written)))], 1500, 'menu-ok', 'middle', 'big')
            return written[0] if written else None
        # One image : for him or for all
        choices = [('player', translate('player-file-for-player').replace('{name}', name), chosen)]
        if theme_dir:
            choices.append(('theme', translate('player-file-for-all').replace('{theme}', theme), chosen))
        where = self.pick_list(translate('player-file-where'), choices, 'player')
        if where == 'player':
            try:
                from PIL import Image, ImageOps    # pylint: disable=import-outside-toplevel
                with Image.open(chosen) as picture:
                    picture.load()
                    # Turned as the phone took it, then framed as wanted (Annuler : nothing kept)
                    picture = ImageOps.exif_transpose(picture).convert('RGB')
                    work = picture.copy()
                    work.thumbnail((CROP_WORK, CROP_WORK))
                    surface = pygame.image.fromstring(work.tobytes(), work.size, 'RGB')
                    square = self.crop_picture(surface)
                    if square is None:
                        return None
                    ratio = picture.width / work.width
                    left, top, side = int(square.x * ratio), int(square.y * ratio), int(square.width * ratio)
                    side = max(1, min(side, picture.width - left, picture.height - top))
                    return cavatars.save_own(name, picture.crop((left, top, left + side, top + side)))
            except Exception as error:    # pylint: disable=broad-except
                screen.logs.error(f"Players : image {chosen} not kept ({error})")
                screen.message([translate('player-photo-error')], 2500, 'menu-ko', 'middle', 'big')
                return None
        if where == 'theme':
            written = cavatars.import_to_theme([chosen], theme_dir, os.path.basename(os.path.dirname(chosen)))
            return written[0] if written else None
        return None

    def phone(self, name):
        '''
        The QR code of the page Joueurs of this player (the server of the gallery, include/cplayersweb.py) :
        a phone on the same network sends a photo, a drawing or chooses an avatar. Closed by the
        player, or as soon as the image came. Its file, None : nothing came
        '''
        screen = self.screen
        translate = self.translate
        import urllib.parse    # pylint: disable=import-outside-toplevel
        import qrcode    # pylint: disable=import-outside-toplevel
        from include import cgallery    # pylint: disable=import-outside-toplevel
        if not cgallery.ensure_current(screen.logs):
            screen.message([translate('player-phone-no-server')], 2500, 'menu-ko', 'middle', 'big')
            return None
        stored = str(screen.config.config.get('Gallery', {}).get('password', '')).strip()
        url = f"http://{cgallery.local_ip()}:{cgallery.PORT}/joueurs/{urllib.parse.quote(name, safe='')}"
        if stored:
            url += f"?k={cgallery.token(stored)}"
        picture = qrcode.make(url)
        picture = (picture.get_image() if hasattr(picture, 'get_image') else picture).convert('RGB')
        side = int(screen.res['y'] * 0.5)
        code = pygame.transform.scale(pygame.image.fromstring(picture.tobytes(), picture.size, 'RGB'), (side, side))
        before = self.avatars.chosen_of(name)
        while True:
            screen.display_background()
            white = screen.text_on_background()
            screen.menu_header(translate('player-phone-title'), name)
            top = int(2.8 * screen.res_y_16)
            screen.blit(code, ((screen.res['x'] - side) // 2, top))
            line = int(0.7 * screen.res_y_16)
            text = pygame.Rect(screen.res_x_16, top + side + screen.res_y_16 // 3, 14 * screen.res_x_16, line)
            screen.blit_text2(translate('player-phone-scan'), text, color=white)
            screen.blit_text2(url.split('?')[0], text.move(0, line), color=white)
            # (the page not reached : nothing wrong on the borne, the phone did not find it on its network)
            screen.blit_text2(translate('player-phone-help'), text.move(0, 2 * line), color=white)
            zones = {OK: pygame.Rect(screen.display_button(True, 'player-phone-done', special='return'))}
            screen.update_screen()
            key = self.wait_key(['arrows'], ['escape', 'enter', 'space', 'single-click', 'PLAYERBUTTON', 'BACKUPBUTTON',
                                             'GAMEBUTTON'], context='editing')
            if key is False:
                now = self.avatars.chosen_of(name)
                if now != before:
                    # Came from the phone : shown at once in the editor
                    screen.message([translate('player-phone-received')], 1200, 'menu-ok', 'middle', 'big')
                    return now
                continue
            if screen.is_clicked(zones, key) or key in ENTER_KEYS + ESCAPE_KEYS:
                now = self.avatars.chosen_of(name)
                return now if now != before else None

    def pick_level(self, level, ghost=False):
        '''
        The level of a robot chosen in a list (each with its avatar) ; ghost : the ghost of a player
        too ('ghost'). None : given up
        '''
        items = [(number, self.translate(text), cavatars.path(f"{cavatars.ROBOTS}/{image}"))
                 for number, (_mark, text, image) in enumerate(cavatars.ROBOT_LEVELS)]
        if ghost:
            items.append(('ghost', self.translate('robot-ghost'), cavatars.path(f"{cavatars.ROBOTS}/astronaute.png")))
        return self.pick_list(self.translate('player-field-level'), items, 2 if level is None else level)

    def add_ghost(self, players):
        '''
        The ghost of a player (include/cghost.py) added : one of those whose darts are known (enough of
        them : cghost.NEEDED), each with his avatar and his darts. True : added
        '''
        screen = self.screen
        known = []
        candidates = [name for name in players if cavatars.robot_level(name) is None and not cghost.is_ghost(name)]
        for option, section in (('localplayers', 'SectionAdvanced'), ('firstnames', 'Favorites')):
            candidates += [name.strip() for name in str(screen.config.get_value(section, option) or '').split(',')]
        for name in candidates:
            if name and name.casefold() not in [item.casefold() for item in known]:
                known.append(name)
        items = []
        # The robots added from RaspyHub (players met online, include/craspyhubrobots.py) : read again, first
        from include import craspyhub, craspyhubrobots    # pylint: disable=import-outside-toplevel
        if craspyhub.linked():
            # (the screen as it was put back under the list : not the message)
            before = screen.screen.copy()
            screen.message([self.translate('raspyhub-robots-reading')], 1, None, 'middle', 'big', animate=False)
            try:
                craspyhubrobots.sync(craspyhub.game_version(), screen.logs)
            except Exception as error:    # pylint: disable=broad-except
                screen.logs.error(f"RaspyHub : robots not read ({error})")
            screen.screen.blit(before, (0, 0))
        for robot in craspyhubrobots.robots():
            name = robot['name']
            if robot.get('darts', 0) >= cghost.NEEDED and cghost.ghost_name(name) not in players:
                detail = craspyhubrobots.level_text(robot.get('level'), self.translate) or \
                    self.translate('ghost-darts').replace('{n}', str(robot['darts']))
                items.append((name, f"{name} · RaspyHub · {detail}", self.avatars.of(cghost.ghost_name(name))))
        for name in known:
            darts = cghost.count(name)
            if darts >= cghost.NEEDED and cghost.ghost_name(name) not in players:
                items.append((name, f"{name} ({self.translate('ghost-darts').replace('{n}', str(darts))})", self.avatars.of(name)))
        # The robots of RaspyHub : one taken off the borne (the list after it)
        hub_robots = craspyhubrobots.robots() if craspyhub.linked() else []
        if not items and not hub_robots:
            screen.message([self.translate('ghost-none').replace('{n}', str(cghost.NEEDED))], 8000, 'menu-ko', 'middle', 'big')
            return False
        if hub_robots:
            items.append((self.REMOVE_HUB_ROBOT, self.translate('raspyhub-robot-remove'), TRASH_ICON if os.path.isfile(TRASH_ICON) else None))
        chosen = self.pick_list(self.translate('ghost-pick'), items)
        if chosen is None:
            return False
        if chosen == self.REMOVE_HUB_ROBOT:
            # (back to the players : their screen drawn again, without the robot taken off)
            self.remove_hub_robot(players, hub_robots)
            return False
        players.append(cghost.ghost_name(chosen))
        return True

    # The line of the list of the robots : Retirer un robot RaspyHub de la borne
    REMOVE_HUB_ROBOT = ('remove-hub-robot',)

    def remove_hub_robot(self, players, hub_robots):
        '''
        A robot of RaspyHub taken off the borne (DELETE /borne/robots/:uid) : chosen, asked again (No at
        first), its darts and image deleted ; in the game being prepared, taken out of it too
        '''
        from include import caccount, craspyhub, craspyhubrobots    # pylint: disable=import-outside-toplevel
        import queue    # pylint: disable=import-outside-toplevel
        import threading    # pylint: disable=import-outside-toplevel
        screen = self.screen
        translate = self.translate
        uid = self.pick_list(translate('raspyhub-robot-remove-pick'),
                             [(robot['uid'], f"{robot['name']} · RaspyHub", self.avatars.of(cghost.ghost_name(robot['name'])))
                              for robot in hub_robots])
        robot = next((item for item in hub_robots if item['uid'] == uid), None)
        if robot is None:
            return
        if not screen.ask_yes_no(translate('raspyhub-robot-remove-ask').replace('{name}', robot['name']),
                                 translate('raspyhub-robot-remove-explain'), default_no=True):
            return
        results = queue.Queue(maxsize=1)
        version = craspyhub.game_version()
        threading.Thread(target=lambda: results.put((craspyhubrobots.remove(uid, version, screen.logs), None)), daemon=True).start()
        done, _error = caccount.wait_screen(screen, ('raspyhub-robot-removing',), results)
        if done is None:
            return
        if done and cghost.ghost_name(robot['name']) in players:
            players.remove(cghost.ghost_name(robot['name']))
        screen.message([translate('raspyhub-robot-removed' if done else 'raspyhub-player-not-done')], 2500,
                       screen.colorset['menu-ok' if done else 'menu-ko'])

    def pick_list(self, title, items, current=None):
        '''
        A list in the middle of the screen, each line an image and its text ([(value, text, image)]) :
        the value chosen, None : given up. Gone through with the arrows (right and left too : a knob),
        the buttons, a click, slid with a finger
        '''
        from include import cexplorer    # pylint: disable=import-outside-toplevel
        screen = self.screen
        colorset = screen.colorset
        selected = next((number for number, item in enumerate(items) if item[0] == current), 0)
        shown = min(len(items), 8)
        line = int(1.1 * screen.res_y_16)
        width = int(5.5 * screen.res_x_16)
        panel = pygame.Rect((screen.res['x'] - width) // 2, 0, width, line * (shown + 1) + 16)
        panel.centery = screen.res['y'] // 2
        under = screen.screen.copy()
        first = 0

        def draw():
            screen.screen.blit(under, (0, 0))
            radius = screen.get_radius(line // 3)
            # The colours of the boxes Manches and Mode (a title on them)
            screen.new_blit_rect2(panel, colorset['menu-alternate'], alpha=255, corners='All', border_radius=radius)
            cshapes.rect(screen.screen, colorset['menu-border'], panel, 3, border_radius=radius)
            screen.blit_text2(title, pygame.Rect(panel.x + 8, panel.y + 8, panel.width - 16, line), color=colorset['menu-text'])
            zones = {}
            for row, number in enumerate(range(first, min(len(items), first + shown))):
                _value, text, image = items[number]
                rect = pygame.Rect(panel.x + 8, panel.y + 8 + line * (row + 1), panel.width - 16, line - 4)
                active = number == selected
                screen.new_blit_rect2(rect, colorset['menu-selected'] if active else colorset['menu-buttons'], corners='All')
                if active:
                    cshapes.rect(screen.screen, colorset['menu-border'], rect, 3, border_radius=8)
                side = rect.height - 8
                picture = self.image(image, side) if image else None
                if picture is not None:
                    screen.blit(picture, (rect.x + 8, rect.y + 4))
                screen.blit_text2(text, pygame.Rect(rect.x + side + 20, rect.y, rect.width - side - 28, rect.height),
                                  color=colorset['menu-text-white' if active else 'menu-text-black'], align='Left')
                zones[number + 1] = rect
            screen.update_screen()
            return zones

        def scroll(delta):
            nonlocal first
            top = max(0, min(len(items) - shown, first + delta))
            if top != first:
                first = top
                draw()

        slid = False
        try:
            while True:
                if not slid:
                    first = min(max(first, selected - shown + 1), selected)
                zones = draw()
                key = screen.rpi.listen_inputs(['arrows'], ['PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON', 'EXTRABUTTON', 'escape',
                                                            'enter', 'space', 'single-click', 'wheel'], context='editing')
                if key in ('wheel-up', 'wheel-down'):
                    scroll(1 if key == 'wheel-down' else -1)
                    slid = True
                    continue
                if len(items) > shown and isinstance(key, tuple) and panel.collidepoint(key[0], key[1]) \
                        and cexplorer.slide(screen, key, line, scroll):
                    # (longer than what is shown : it follows the finger ; a touch only : the line)
                    slid = True
                    continue
                slid = False
                clicked = screen.is_clicked(zones, key)
                if clicked:
                    return items[clicked - 1][0]
                if key in ENTER_KEYS:
                    return items[selected][0]
                if key in ESCAPE_KEYS:
                    return None
                if key in UP_KEYS + LEFT_KEYS:
                    selected = (selected - 1) % len(items)
                elif key in DOWN_KEYS + RIGHT_KEYS:
                    selected = (selected + 1) % len(items)
        finally:
            # The screen under it put back (a list opened right after does not show this one)
            screen.screen.blit(under, (0, 0))

    @staticmethod
    def remove(players, index, players_color):
        if players_color is not None:
            players_color.pop(players[index - 1], None)
        players.pop(index - 1)

    def follow(self, old, new, players_color):
        '''
        The colour and the avatar follow a player renamed or made a robot
        '''
        if old == new:
            return
        if players_color is not None and old in players_color:
            players_color[new] = players_color.pop(old)
        self.avatars.rename(old, new)

    def colour_list(self, players, index, players_color):
        '''
        The list of the colours (the key * of before, Entrée on the colour of the editor) : the one
        chosen, None : Auto, False : given up
        '''
        screen = self.screen
        name = players[index - 1] if players is not None else None
        values = [('AUTO COLORSET', 'Auto')] + self.colors
        current = players_color.get(name) if players is not None else None
        current = next((key for key, value in self.colors if current is not None and tuple(value) == tuple(current)), 'AUTO COLORSET')
        chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, values, special='colors', navigate=current)
        if chosen == 'escape':
            return False
        colour = None if chosen == 'AUTO COLORSET' else next(value for key, value in self.colors if key == str(chosen))
        if players is not None:
            if colour is None:
                players_color.pop(name, None)
            else:
                players_color[str(name)] = colour
        return colour

    # ------------------------------------------------------------------ the editor of a tile
    def edit(self, players, index, players_color, removable, fixed_name=False):
        '''
        Everything of a player changed at once : name, colour, level of a robot (a player stays a
        player, a robot a robot), avatar (the list by folder) ; the tile shown as it will be.
        Valider : kept, Annuler : nothing.
        'removed' : taken out of the game. fixed_name : the name not changed (the account online)
        '''
        from include import cexplorer    # pylint: disable=import-outside-toplevel
        screen = self.screen
        translate = self.translate
        old = players[index - 1]
        name = cavatars.shown_name(old)
        level = cavatars.robot_level(old)
        colour = (players_color or {}).get(old)
        avatar = self.avatars.chosen_of(old)
        selected = NAME
        # The first row of the avatars shown ; slid (a finger, the wheel) : left there, the one chosen may be out of sight
        scroll, slid = 0, False

        while True:
            robot = level is not None
            groups = [(category, [f"{category}/{file}" for file in files]) for category, files in cavatars.categories(robot)]
            if not robot:
                # His photos and drawings first (the webcam, a phone)
                own = list(dict.fromkeys(cavatars.player_images(old) + cavatars.player_images(name)))
                # The avatars of the theme first among the avatars (for all its players)
                for category, files in reversed(cavatars.theme_categories(self.theme_dir())):
                    groups.insert(0, (f"theme:{category}", files))
                if own:
                    groups.insert(0, ('own', own))
            # The list of the avatars : (header or row of relatives), their flat order
            rows, flat = [], []
            for category, files in groups:
                rows.append(('header', category))
                for start in range(0, len(files), PICK_COLUMNS):
                    row = files[start:start + PICK_COLUMNS]
                    rows.append(('row', row))
                    flat.extend(row)
            screen.display_background()
            white = screen.text_on_background()
            screen.menu_header(translate('player-edit-title'), name)
            zones = {}
            # The tile as it will be
            preview = pygame.Rect(int(0.7 * screen.res_x_16), int(3 * screen.res_y_16), int(3.6 * screen.res_x_16),
                                  int(3.6 * screen.res_x_16 * TILE_RATIO))
            shown = cavatars.robot_name(name, level)
            # The image under the cursor shown on the tile while it is on the list (chosen with
            # Enter or a click : the tile shows the one chosen again once the cursor left the list)
            hovered = selected - TRASH if selected >= TRASH else selected - AVATAR
            if selected >= AVATAR and 0 <= hovered < len(flat):
                file = cavatars.path(flat[hovered])
            else:
                file = cavatars.path(avatar) if avatar else self.avatars.default_of(shown)
            self.draw_tile(preview, False, name, file, colour, self.place_in_game(index),
                           translate(cavatars.ROBOT_LEVELS[level][1]) if robot else None)
            # The fields : name, colour, level of a robot
            left = int(5 * screen.res_x_16)
            width = int(10.5 * screen.res_x_16)
            label_width = int(2.2 * screen.res_x_16)
            height = int(0.8 * screen.res_y_16)
            fields = [(NAME, 'player-field-name', name), (COLOUR, 'player-field-colour', None)]
            if robot:
                fields.append((KIND, 'player-field-level', translate(cavatars.ROBOT_LEVELS[level][1])))
            else:
                from include import craspyhub    # pylint: disable=import-outside-toplevel
                if craspyhub.linked() and fixed_name:
                    # The account online : the player of the borne (linked to RaspyHub) it is
                    alias = self.online_alias(name)
                    fields.append((ACCOUNT, 'player-field-raspyhub',
                                   translate('raspyhub-online-is').replace('{name}', alias) if alias
                                   else translate('raspyhub-player-none')))
                elif craspyhub.linked():
                    # His account of RaspyHub (the borne linked to RaspyHub)
                    account = craspyhub.account_of(cavatars.shown_name(old))
                    fields.append((ACCOUNT, 'player-field-raspyhub',
                                   f"{craspyhub.shown_name(account)} ({account.get('pseudo')})" if account
                                   else translate('raspyhub-player-none')))
                # A photo : the webcam of the borne (when there is one), a phone
                fields.append((PHOTO_CAM, 'player-field-photo', translate('player-photo-webcam')))
                fields.append((PHOTO_PHONE, None, translate('player-photo-phone')))
                fields.append((PHOTO_FILE, None, translate('player-photo-file')))
            last_field = fields[-1][0]
            row = -1
            for ident, label, value in fields:
                if ident not in (PHOTO_PHONE, PHOTO_FILE):
                    row += 1
                top = int((2.9 + row * 0.95) * screen.res_y_16)
                if label:
                    screen.blit_text2(translate(label), pygame.Rect(left, top, label_width, height),
                                      color=white, align='Left')
                box = pygame.Rect(left + label_width, top, width - label_width, height)
                if ident in (PHOTO_CAM, PHOTO_PHONE, PHOTO_FILE):
                    # The three side by side
                    third = (box.width - 24) // 3
                    place = (PHOTO_CAM, PHOTO_PHONE, PHOTO_FILE).index(ident)
                    box = pygame.Rect(box.x + place * (third + 12), top, third, height)
                active = selected == ident
                screen.new_blit_rect2(box, screen.colorset['menu-selected'] if active else screen.colorset['menu-buttons'], corners='All')
                if active:
                    cshapes.rect(screen.screen, screen.colorset['menu-border'], box, 4, border_radius=8)
                text_color = screen.colorset['menu-text-white' if active else 'menu-text-black']
                if ident == COLOUR:
                    swatch = pygame.Rect(box.x + 12, box.y + 6, box.height - 12, box.height - 12)
                    cshapes.rect(screen.screen, self.game_colour(colour, self.place_in_game(index)), swatch, border_radius=6)
                    cshapes.rect(screen.screen, (255, 255, 255), swatch, 2, border_radius=6)
                    value = self.colour_name(colour)
                    text_box = pygame.Rect(swatch.right + 12, box.y, box.width - swatch.width - 24, box.height)
                else:
                    text_box = pygame.Rect(box.x + 12, box.y, box.width - 24, box.height)
                if ident in (COLOUR, KIND):
                    # A list opened with Enter (or a click) : its arrow
                    size = box.height // 4
                    tip = (box.right - 2 * size, box.centery + size // 2)
                    cshapes.polygon(screen.screen, text_color, [(tip[0] - size, tip[1] - size), (tip[0] + size, tip[1] - size), tip])
                screen.blit_text2(value, text_box, color=text_color)
                zones[ident] = box
            # A band : what Auto gives (the colour of the place in the order of the game ; in teams,
            # the one of the team : not known here, the game and its options chosen after)
            band_top = 2.9 + (row + 1) * 0.95
            band = pygame.Rect(left, int(band_top * screen.res_y_16), width, int(0.7 * screen.res_y_16))
            screen.new_blit_rect2(band, screen.colorset['menu-alternate'], corners='All')
            screen.blit_text2(translate('player-colour-auto-hint'), band.inflate(-24, -6), color=screen.colorset['menu-text'],
                              margin=False, divider=1.1)
            # The avatars : a list by folder, the folder's name at the start of each one
            list_top = band_top + 0.85
            area = pygame.Rect(left, int(list_top * screen.res_y_16), width, int((13.65 - list_top) * screen.res_y_16))
            gap = int(area.width * 0.01)
            cell = int((area.width - (PICK_COLUMNS - 1) * gap) / PICK_COLUMNS)
            header = int(cell * 0.38)
            heights = [header if kind == 'header' else cell + gap for kind, _row in rows]
            # The row of the avatar chosen in the list kept in sight
            focus = None
            if selected >= AVATAR and selected - AVATAR < len(flat):
                target = flat[selected - AVATAR]
                focus = next(number for number, (kind, row) in enumerate(rows) if kind == 'row' and target in row)
            if focus is not None and not slid:
                if focus < scroll:
                    scroll = max(0, focus - (1 if focus > 0 and rows[focus - 1][0] == 'header' else 0))
                while sum(heights[scroll:focus + 1]) > area.height + gap and scroll < focus:
                    scroll += 1
            # The last row the list can start with, its end in sight
            last = len(rows)
            while last > 0 and sum(heights[last - 1:]) <= area.height + gap:
                last -= 1
            scroll = min(scroll, last)
            under = screen.screen.subsurface(area).copy() if last else None
            bar = pygame.Rect(area.right + gap, area.y, max(6, gap // 2), area.height)

            def draw_list():
                # The rows from scroll on ; where the avatars and their buttons are
                places = {}
                y = area.y
                clip = screen.screen.get_clip()
                screen.screen.set_clip(area)
                for number in range(scroll, len(rows)):
                    kind, row = rows[number]
                    # Whole rows only (a header without its first row neither)
                    if y + heights[number] > area.bottom + gap or \
                            (kind == 'header' and number + 1 < len(rows) and y + header + cell > area.bottom):
                        break
                    if kind == 'header':
                        title = row[len('theme:'):] if row.startswith('theme:') else translate(f"avatars-{row}")
                        screen.blit_text2(title, pygame.Rect(area.x, y, area.width, header),
                                          color=white, align='Left')
                        pygame.draw.line(screen.screen, screen.colorset['menu-border'], (area.x, y + header - 3),
                                         (area.right, y + header - 3), 2)
                        y += header
                        continue
                    for column, relative in enumerate(row):
                        rect = pygame.Rect(area.x + column * (cell + gap), y, cell, cell)
                        ident = AVATAR + flat.index(relative)
                        if relative == avatar:
                            cshapes.circle(screen.screen, screen.colorset['menu-selected'], rect.center, cell // 2)
                        picture = self.image(cavatars.path(relative), int(cell * 0.9))
                        if picture is not None:
                            screen.blit(picture, (rect.x + int(cell * 0.05), rect.y + int(cell * 0.05)))
                        if selected == ident:
                            cshapes.circle(screen.screen, screen.colorset['menu-border'], rect.center, cell // 2, 5)
                        places[ident] = rect
                        if cavatars.is_own(relative):
                            # His photos and drawings : the button to delete them, bottom right
                            trash = self.trash_button(rect, selected == TRASH + flat.index(relative))
                            places[TRASH + flat.index(relative)] = trash
                    y += cell + gap
                screen.screen.set_clip(clip)
                if last:
                    # Where it is in the list
                    cshapes.rect(screen.screen, screen.colorset['menu-buttons'], bar, border_radius=bar.width // 2)
                    size = max(3 * bar.width, bar.height * area.height // sum(heights))
                    cshapes.rect(screen.screen, screen.colorset['menu-selected'],
                                 (bar.x, bar.y + (bar.height - size) * scroll // last, bar.width, size), border_radius=bar.width // 2)
                return places

            zones.update(draw_list())
            # The buttons
            zones[CANCEL] = pygame.Rect(screen.display_button(selected == CANCEL, 'cancel', special='escape'))
            if removable:
                zones[TAKE_OUT] = self.take_out_button(selected == TAKE_OUT)
            zones[OK] = pygame.Rect(screen.display_button(selected == OK, 'player-validate', special='return'))
            screen.update_screen()

            key = self.wait_key(['alpha', 'num', 'fx', 'math', 'arrows'],
                                ['escape', 'enter', 'backspace', 'tab', 'TOGGLEFULLSCREEN', 'single-click', 'wheel'])
            if key in ('wheel-up', 'wheel-down'):
                # (from a folder to its first row at once)
                step = 1 if key == 'wheel-down' else -1
                scroll = max(0, min(last, scroll + step))
                if 0 < scroll < last and rows[scroll - (step > 0)][0] == 'header':
                    scroll += step
                slid = True
                continue
            if last and isinstance(key, tuple) and area.collidepoint(key[0], key[1]):
                # The list pressed : slid, it follows the finger ; a touch only : an avatar
                part = max(1, cell // 4)
                offset = [sum(heights[:scroll])]

                def follow(delta, offset=offset, heights=heights, last=last, part=part, area=area, under=under, draw_list=draw_list):
                    nonlocal scroll
                    offset[0] = max(0, min(sum(heights[:last]), offset[0] + delta * part))
                    first = min(range(last + 1), key=lambda number: abs(sum(heights[:number]) - offset[0]))
                    if first != scroll:
                        scroll = first
                        screen.screen.blit(under, area)
                        draw_list()
                        screen.update_screen()

                if cexplorer.slide(screen, key, part, follow):
                    slid = True
                    continue
            if key is not False:
                slid = False
            # The button to delete an image is on it : the click on the button first
            clicked = screen.is_clicked({ident: rect for ident, rect in zones.items() if ident >= TRASH}, key) \
                or screen.is_clicked(zones, key)
            if key is False:
                # A phone sent an image (the page Joueurs) : his avatar now
                avatar = self.avatars.chosen_of(old) if robot else (self.avatars.chosen_of(name) or self.avatars.chosen_of(old))
                continue
            if clicked:
                selected = clicked
                key = 'enter'
            elif key in LEFT_KEYS + RIGHT_KEYS:
                # Right and left : everything in reading order (fields, avatars, buttons), round : a
                # knob goes through it all (the colour and the player chosen with Enter)
                # (each photo or drawing followed by its button to delete it)
                order = [ident for ident, _label, _value in fields] \
                    + [box for number in range(len(flat)) for box in (AVATAR + number, TRASH + number) if box in zones or box < TRASH] \
                    + [ident for ident in (CANCEL, TAKE_OUT, OK) if ident in zones]
                if selected in order:
                    selected = order[(order.index(selected) + (1 if key in RIGHT_KEYS else -1)) % len(order)]
                continue
            elif selected >= AVATAR and key in UP_KEYS + DOWN_KEYS:
                # In the list : up and down by a row as drawn (each folder starts its own rows ; from
                # the button of an image : as from it), the column kept as far as the row goes ; out
                # of it at its ends
                lines = [[flat.index(item) for item in row] for kind, row in rows if kind == 'row']
                item = selected - TRASH if selected >= TRASH else selected - AVATAR
                line = next(number for number, items in enumerate(lines) if item in items)
                column = lines[line].index(item)
                line += 1 if key in DOWN_KEYS else -1
                if line < 0:
                    # (the line Photo : the button above the column)
                    selected = (PHOTO_CAM, PHOTO_PHONE, PHOTO_FILE)[min(2, column * 3 // PICK_COLUMNS)] \
                        if last_field == PHOTO_FILE else last_field
                elif line >= len(lines):
                    selected = OK
                else:
                    selected = AVATAR + lines[line][min(column, len(lines[line]) - 1)]
                continue
            elif key in DOWN_KEYS and selected in (last_field, PHOTO_CAM, PHOTO_PHONE) and flat:
                # Into the list : its first row (his photos and drawings first), under the button
                place = (PHOTO_CAM, PHOTO_PHONE, PHOTO_FILE).index(selected) if selected in (PHOTO_CAM, PHOTO_PHONE, PHOTO_FILE) else 0
                selected = AVATAR + min(place * PICK_COLUMNS // 3, len(rows[1][1]) - 1)
                continue
            elif key in UP_KEYS and selected in (CANCEL, TAKE_OUT, OK) and flat:
                # Into the list : its last row
                selected = AVATAR + [flat.index(item) for kind, row in rows if kind == 'row' for item in row][-len(rows[-1][1])]
                continue
            elif key in UP_KEYS + DOWN_KEYS:
                # The fields and the buttons (Enter on an avatar is not a move : it chose it)
                selected = screen.spatial_step([(ident, rect) for ident, rect in zones.items() if ident < AVATAR], selected, key)
                continue

            if key in ESCAPE_KEYS or (key in ENTER_KEYS and selected == CANCEL):
                return None
            if key in ENTER_KEYS and selected == TAKE_OUT and removable:
                if self.take_out(players, index, players_color):
                    return 'removed'
                continue
            if key in ENTER_KEYS and selected == OK:
                self.apply(players, index, players_color, old, name, level, colour, avatar)
                return None
            if key in ENTER_KEYS and selected == NAME and fixed_name:
                continue
            if key in ENTER_KEYS and selected == NAME:
                typed = self.typed_name(players, index, name)
                if typed:
                    # No avatar chosen : the one he has (drawn from his name) kept with the new name
                    if not avatar and not robot and typed != name:
                        avatar = self.avatars.default_relative(name)
                    name = typed
            elif key in ENTER_KEYS and selected == COLOUR and players_color is not None:
                chosen = self.colour_list(None, index, {})
                if chosen is not False:
                    colour = chosen
            elif key in ENTER_KEYS and selected == ACCOUNT and not robot and fixed_name:
                self.online_account(name)
            elif key in ENTER_KEYS and selected == ACCOUNT and not robot:
                typed = self.account(cavatars.shown_name(old), name)
                if typed and typed != name:
                    # Named as his account (validated with Valider, as a name typed)
                    if not avatar:
                        avatar = self.avatars.default_relative(name)
                    name = typed
            elif key in ENTER_KEYS and selected == PHOTO_CAM and not robot:
                taken = self.selfie(name)
                if taken:
                    avatar = taken
            elif key in ENTER_KEYS and selected == PHOTO_FILE and not robot:
                added = self.from_file(name)
                if added:
                    avatar = added
                    selected = AVATAR
            elif key in ENTER_KEYS and selected == PHOTO_PHONE and not robot:
                sent = self.phone(name)
                if sent:
                    avatar = sent
            elif key in ENTER_KEYS and selected == KIND and robot:
                chosen = self.pick_level(level)
                if chosen is not None:
                    level = chosen
            elif key in ENTER_KEYS and selected >= TRASH and selected - TRASH < len(flat):
                # One of his photos or drawings deleted, once confirmed
                number = selected - TRASH
                file = flat[number]
                answer = self.pick_list(translate('player-image-delete'),
                                        [('no', translate('player-image-keep'), None),
                                         ('yes', translate('player-image-delete-yes'), file)], 'no')
                if answer == 'yes':
                    was_chosen = file in (self.avatars.chosen_of(old), self.avatars.chosen_of(name))
                    cavatars.delete_own(file)
                    # The cursor and the tile on the closest image : among his photos and drawings
                    # (first in the list) the next one (now at this place), the previous one if it
                    # was the last ; none left : the first avatar of the list (not the one drawn
                    # from his name, far in it)
                    remaining = [other for other in flat if other != file]
                    others = [other for other in remaining if cavatars.is_own(other)]
                    following = others[min(number, len(others) - 1)] if others else (remaining[0] if remaining else None)
                    selected = AVATAR + remaining.index(following) if following else PHOTO_PHONE
                    if following:
                        avatar = following
                        if was_chosen:
                            self.avatars.choose(old, following)
            elif key in ENTER_KEYS and selected >= AVATAR and selected - AVATAR < len(flat):
                avatar = flat[selected - AVATAR]

    @staticmethod
    def online_alias(name):
        '''
        The player of the borne the account online name is (its games counted for him), None : nobody
        '''
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        uid = craspyhub.online_accounts().get(name)
        return next((local for local, linked_uid in craspyhub.linked_players() if linked_uid == uid), None) if uid else None

    def online_account(self, name):
        '''
        The line RaspyHub of the account online : which player of the borne linked to RaspyHub it is
        (his games online counted for him on RaspyHub), or nobody. Nothing changed on RaspyHub
        '''
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        translate = self.translate
        players = craspyhub.linked_players()
        if not players:
            self.screen.message([translate('raspyhub-online-no-player')], 3000, self.screen.colorset['menu-ko'])
            return
        current = craspyhub.online_accounts().get(name)
        items = [(uid, local, None) for local, uid in players]
        items.append(('none', translate('raspyhub-online-nobody'), None))
        answer = self.pick_list(translate('raspyhub-online-title').replace('{name}', name), items, current or 'none')
        if answer in (None, False) or answer == current or (answer == 'none' and not current):
            return
        craspyhub.set_online_account(name, None if answer == 'none' else answer)
        self.screen.logs.info(f"RaspyHub : online account {name} -> {answer}")

    def account(self, saved, name):
        '''
        The line RaspyHub : the player linked to an account (a QR code for his phone), named as his
        account (the name returned) or his account named as him, or not linked any more (his account
        stays). saved : his name kept on the borne (a new name not validated yet : validated first)
        '''
        from include import caccount, craspyhub    # pylint: disable=import-outside-toplevel
        import queue    # pylint: disable=import-outside-toplevel
        import threading    # pylint: disable=import-outside-toplevel
        screen = self.screen
        translate = self.translate
        if name != saved or not saved:
            screen.message([translate('raspyhub-player-validate-first')], 4500, screen.colorset['menu-ko'])
            return None
        found = craspyhub.account_of(saved)
        if found is None:
            # (the borne not linked : its screen says it, a managed account needs its owner)
            how = 'phone'
            if craspyhub.linked():
                how = self.pick_list(translate('raspyhub-player-title').replace('{name}', saved),
                                     [('phone', translate('raspyhub-player-by-phone'), None),
                                      ('managed', translate('raspyhub-player-managed'), None),
                                      ('back', translate('raspyhub-player-keep-local'), None)], 'phone')
            if how == 'phone':
                craspyhub.link_screen(screen, local_name=saved)
            elif how == 'managed':
                results = queue.Queue(maxsize=1)
                version = screen.config.pyDartsVersion
                threading.Thread(target=lambda: results.put((craspyhub.create_managed(saved, version), None)),
                                 daemon=True).start()
                done, _error = caccount.wait_screen(screen, ('raspyhub-player-managing',), results)
                if done is not None:
                    made, error = done
                    if made:
                        screen.logs.info(f"RaspyHub : managed account made for {saved}")
                        craspyhub.send_games_later(version, screen.logs)
                        texts = [translate('raspyhub-player-managed-done'), translate('raspyhub-player-managed-then')]
                    else:
                        screen.logs.warning(f"RaspyHub : managed account not made for {saved} ({error})")
                        texts = [translate('raspyhub-player-managed-no-owner' if error == 'no_owner'
                                           else 'raspyhub-player-not-done')]
                    screen.message(texts, 3500 if made else 3000, screen.colorset['menu-ok' if made else 'menu-ko'])
            return None
        shown = craspyhub.shown_name(found)
        items = [('keep', translate('raspyhub-player-keep'), None)]
        if shown and shown != saved:
            items.append(('local', translate('raspyhub-player-name-local').replace('{name}', shown), None))
        if (found.get('display_name') or '') != saved and len(saved) <= 24:
            items.append(('account', translate('raspyhub-player-name-account').replace('{name}', saved), None))
        items.append(('unlink', translate('raspyhub-player-unlink'), None))
        answer = self.pick_list(translate('raspyhub-player-linked-to').replace('{name}', shown)
                                .replace('{pseudo}', found.get('pseudo') or ''), items, 'keep')
        if answer == 'local':
            return shown
        if answer not in ('account', 'unlink'):
            return None
        results = queue.Queue(maxsize=1)
        version = screen.config.pyDartsVersion
        if answer == 'account':
            work, waiting, done_text = (lambda: craspyhub.set_display_name(found['uid'], saved, version)), 'raspyhub-player-naming', \
                'raspyhub-player-named'
        else:
            work, waiting, done_text = (lambda: craspyhub.unlink_player(found['uid'], version)), 'raspyhub-unlinking', \
                'raspyhub-player-unlinked'
        threading.Thread(target=lambda: results.put((work(), None)), daemon=True).start()
        done, _error = caccount.wait_screen(screen, (waiting,), results)
        if done is not None:
            screen.message([translate(done_text if done else 'raspyhub-player-not-done')], 2500,
                           screen.colorset['menu-ok' if done else 'menu-ko'])
        return None

    def colour_name(self, colour):
        if colour is None:
            return 'Auto'
        return next((key for key, value in self.colors if tuple(value) == tuple(colour)), 'Auto')

    def trash_button(self, rect, selected):
        '''
        The button to delete a photo or a drawing, on the bottom right of it : its rect
        '''
        side = max(20, int(rect.width * 0.3))
        button = pygame.Rect(rect.right - side, rect.bottom - side, side, side)
        if selected:
            cshapes.rect(self.screen.screen, self.screen.colorset['menu-border'], button.inflate(10, 10), 3,
                             border_radius=side // 4)
        icon = self.image(TRASH_ICON, side) if os.path.isfile(TRASH_ICON) else None
        if icon is not None:
            self.screen.blit(icon, button.topleft)
        else:
            cshapes.rect(self.screen.screen, (200, 30, 30), button, border_radius=side // 4)
        return button

    # The button in the middle at the bottom of the editor : Retirer de la partie (Mes joueurs :
    # Fusionner avec..., include/cmyplayers.py)
    TAKE_OUT_TEXT = 'player-action-remove'

    def take_out_button(self, selected):
        '''
        Retirer de la partie, in the middle at the bottom
        '''
        return pygame.Rect(self.screen.display_button(selected, self.TAKE_OUT_TEXT, special='refresh'))

    def take_out(self, players, index, players_color):
        '''
        The button in the middle of the editor : the player taken out of the game. True : the editor
        is left ('removed')
        '''
        self.remove(players, index, players_color)
        return True

    def typed_name(self, players, index, name):
        '''
        The name typed (the keyboard on the screen), None : unchanged
        '''
        screen = self.screen
        typed = screen.input_value_item('string', '' if name.startswith(self.translate('Player')) else name, 1, 12,
                                        text='player-name')
        if typed in ('', 'escape', None):
            return None
        typed = typed.strip()
        typed = typed[:1].upper() + typed[1:]
        if not typed:
            return None
        others = [cavatars.shown_name(other).casefold() for number, other in enumerate(players) if number != index - 1]
        if typed.casefold() in others:
            screen.message([self.translate('player-exists')], 2000, 'menu-ko', 'middle', 'big')
            return None
        return typed

    def apply(self, players, index, players_color, old, name, level, colour, avatar):
        '''
        The changes of the editor kept
        '''
        new = cavatars.robot_name(name, level)
        if players_color is not None:
            players_color.pop(old, None)
            if colour is not None:
                players_color[new] = tuple(colour)
        players[index - 1] = new
        self.avatars.rename(old, new)
        if avatar != self.avatars.chosen_of(new):
            self.avatars.choose(new, avatar)
        # The borne linked to RaspyHub : his image sent to his account if he has one
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        craspyhub.send_games_later(self.screen.config.pyDartsVersion, self.screen.logs)
