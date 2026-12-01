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

import pygame

from include import cavatars, cpaths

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

MAX_PLAYERS = 16
# The boxes of the screen (numbers : the arrows sort them) : the players 1 to 16, their buttons to take
# them out REMOVE + n, the others
REMOVE = 400
ADD, ROBOT, SETS, MODE, BACK, SHAKE, FINAL = 101, 102, 201, 202, 301, 302, 303
# A tile : its height for its width (the avatar, the name, the level of a robot)
TILE_RATIO = 1.28
# The editor of a tile : its fields, its buttons, the avatars (AVATAR + their index)
NAME, COLOUR, KIND, CANCEL, TAKE_OUT, OK, AVATAR = 1, 2, 3, 10, 11, 12, 1000
# The avatars in the editor : columns of the list
PICK_COLUMNS = 8
REMOVE_ICON = os.path.join(cpaths.ROOT_DIR, 'images', 'icons', 'player_remove.png')
# A player of the bank without an avatar chosen (his own is drawn among them)
RANDOM_ICON = os.path.join(cpaths.ROOT_DIR, 'images', 'icons', 'player_random.png')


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


class PlayersScreen:
    '''
    The screen of the players (see the module)
    '''
    def __init__(self, screen):
        self.screen = screen
        self.translate = screen.lang.translate
        self.avatars = cavatars.Avatars(screen.logs)
        self.surfaces = {}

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

    def theme_colour(self):
        return tuple(self.screen.colorset['menu-border'])[:3]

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
        value = self.screen.colorset.get(f'player{position}')
        return tuple(value)[:3] if isinstance(value, (tuple, list)) and len(value) >= 3 else self.theme_colour()

    def draw_tile(self, rect, selected, label, file=None, chosen_colour=None, position=1, detail=None, adding=None):
        '''
        A tile : the avatar on a disc of the colour of the player, the name, the level of a robot,
        a border of the colour chosen (Auto : the colour of the theme), thicker when chosen. adding
        ('player', 'robot') : a tile to add one
        '''
        screen = self.screen
        colorset = screen.colorset
        radius = screen.get_radius(rect.height * 0.12)
        screen.new_blit_rect2(rect, colorset['menu-selected'] if selected else colorset['menu-buttons'],
                              corners='All', border_radius=radius)
        width = max(3, int(rect.width * 0.035)) + (3 if selected else 0)
        border = tuple(chosen_colour)[:3] if chosen_colour is not None and adding is None else self.theme_colour()
        pygame.draw.rect(screen.screen, border, rect, width, border_radius=radius)
        text_color = colorset['menu-text-white'] if selected else colorset['menu-text-black']
        size = int(min(rect.width * 0.74, rect.height * 0.6))
        place = pygame.Rect(rect.centerx - size // 2, rect.y + int(rect.height * 0.07), size, size)
        if adding is None:
            # The disc of the colour of the player behind the avatar (a ring around it)
            pygame.draw.circle(screen.screen, self.game_colour(chosen_colour, position), place.center, int(size * 0.53))
        avatar = self.image(file, size) if file is not None else None
        if avatar is not None:
            if adding is not None:
                avatar = avatar.copy()
                avatar.set_alpha(110)
            screen.blit(avatar, place.topleft)
        if adding is not None:
            # A big + over (or in place of) the avatar
            pygame.draw.circle(screen.screen, border, place.center, max(4, size // 2), max(3, size // 24))
            plus, thickness = max(6, size // 4), max(4, size // 14)
            pygame.draw.rect(screen.screen, border, (place.centerx - plus, place.centery - thickness // 2, 2 * plus, thickness))
            pygame.draw.rect(screen.screen, border, (place.centerx - thickness // 2, place.centery - plus, thickness, 2 * plus))
        name_top = place.bottom + int(rect.height * 0.04)
        name_height = int(rect.height * (0.15 if detail else 0.2))
        screen.blit_text2(label, pygame.Rect(rect.x + width, name_top, rect.width - 2 * width, name_height), color=text_color)
        if detail:
            screen.blit_text2(detail, pygame.Rect(rect.x + width, name_top + name_height, rect.width - 2 * width,
                                                  int(rect.height * 0.1)), color=text_color)

    def remove_button(self, tile_rect, selected):
        '''
        The button to take a player out of the game, on the top right corner of his tile : its rect
        '''
        side = max(24, int(tile_rect.width * 0.2))
        height = int(side * 116 / 145)
        rect = pygame.Rect(tile_rect.right - side - int(side * 0.2), tile_rect.y + int(side * 0.2), side, height)
        icon = self.image(REMOVE_ICON, side, height) if os.path.isfile(REMOVE_ICON) else None
        if selected:
            # Chosen : a thin frame close around the icon
            pygame.draw.rect(self.screen.screen, self.screen.colorset['menu-border'], rect.inflate(10, 10), 3,
                             border_radius=side // 4)
        if icon is not None:
            self.screen.blit(icon, rect.topleft)
        else:
            pygame.draw.rect(self.screen.screen, (200, 30, 30), rect, border_radius=side // 4)
            self.screen.blit_text2('-', rect, color=(255, 255, 255))
        return rect

    def player_tile(self, rect, selected, players, index, players_color):
        name = players[index - 1]
        level = cavatars.robot_level(name)
        self.draw_tile(rect, selected, cavatars.shown_name(name), self.avatars.of(name), (players_color or {}).get(name),
                       index, self.translate(cavatars.ROBOT_LEVELS[level][1]) if level is not None else None)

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

    def side_boxes(self, sets, competition_mode, context, selected):
        '''
        Sets and Mode on the left (as before) : their rects {id : rect}
        '''
        screen = self.screen
        colorset = screen.colorset
        zones = {}
        boxes = [(SETS, 'sets', str(sets))]
        if context == 'game':
            boxes.append((MODE, 'mode', 'competition' if competition_mode else 'leisure'))
        for index, (ident, title, value) in enumerate(boxes):
            top = (3 + 4 * index) * screen.res_y_16
            rect = pygame.Rect(screen.res_x_16 // 2, top, 2 * screen.res_x_16, screen.res_x_16)
            screen.new_blit_rect2(rect, colorset['menu-alternate'], corners='Top')
            screen.blit_text2(title, rect, color=colorset['menu-text'])
            rect2 = pygame.Rect(rect.x, top + screen.res_x_16, rect.width, screen.res_x_16)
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
        screen = self.screen
        translate = self.translate
        if context == 'pref':
            screen.dmd.send_text(translate('dmd-player-favorites'), tempo=1)
        elif context == 'bank':
            screen.dmd.send_text(translate('dmd-player-bank'), tempo=1)
        else:
            screen.dmd.send_text(translate('dmd-player-choice'), tempo=1)
        players = [player for player in favorites if len(player) > 0]
        if context in ('game', 'netcreate', 'netjoin'):
            random.shuffle(players)
        if not players:
            players.append(f"{translate('Player')} 1")
        self.colors = [(value, tuple(pygame.Color(value))[:3]) for value in colors_available or []
                       if value in pygame.color.THECOLORS]
        online = context in ('netcreate', 'netjoin')
        selected = FINAL
        shown_count = None
        # The orders given by Mélanger (see shake)
        shaken = []

        while True:
            count = len(players)
            if shown_count != count:
                screen.dmd.send_text(f"{count} joueur" + ('s' if count > 1 else ''))
                shown_count = count
            can_add = not online and (context == 'pref' or count < MAX_PLAYERS)
            items = list(range(1, count + 1)) + ([ADD, ROBOT] if can_add else [])
            screen.display_background()
            screen.menu_header(translate('players-names'), translate('players-tiles-subtitle'))
            area = pygame.Rect(3 * screen.res_x_16, int(2.9 * screen.res_y_16), 12 * screen.res_x_16, int(10.6 * screen.res_y_16))
            rects = dict(zip(items, self.layout(len(items), area)))
            zones = {}
            for ident, rect in rects.items():
                if ident <= MAX_PLAYERS:
                    self.player_tile(rect, selected == ident, players, ident, players_color)
                    if count > 1:
                        zones[REMOVE + ident] = self.remove_button(rect, selected == REMOVE + ident)
                else:
                    adding = 'player' if ident == ADD else 'robot'
                    file = self.avatars.of(f"{cavatars.ROBOT_LEVELS[2][0]}Robot") if adding == 'robot' else None
                    self.draw_tile(rect, selected == ident, translate('players-add-robot' if adding == 'robot' else 'players-add-player'),
                                   file, adding=adding)
                zones[ident] = rect
            if sets is not None:
                zones.update(self.side_boxes(sets, competition_mode, context, selected))
            fast = bool(screen.config.get_value('SectionGlobals', 'fast_games_mode', False)) and context in ('game', 'netcreate', 'netjoin')
            zones[BACK] = pygame.Rect(screen.display_button(selected == BACK, 'main-menu' if fast else 'back', special='escape'))
            if count > 1 and not online:
                zones[SHAKE] = pygame.Rect(screen.display_button(selected == SHAKE, 'shake', special='refresh'))
            final = 'continue' if context not in ('pref', 'bank') else 'save'
            zones[FINAL] = pygame.Rect(screen.display_button(selected == FINAL, final, special='return'))
            if selected not in zones:
                selected = FINAL
            screen.update_screen()

            key = screen.rpi.listen_inputs(['alpha', 'num', 'fx', 'math', 'arrows'],
                                           ['PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON', 'EXTRABUTTON', 'escape', 'enter',
                                            'backspace', 'tab', 'TOGGLEFULLSCREEN', 'space', 'single-click'],
                                           events=[(screen.wait_event_time, 'EVENT', 'wait')])
            # The button of a tile is in it : the click on the button first
            clicked = screen.is_clicked({ident: rect for ident, rect in zones.items() if ident > REMOVE}, key) \
                or screen.is_clicked(zones, key)
            if clicked:
                selected = clicked
                key = 'enter'
            order = [box for ident in items for box in ((ident, REMOVE + ident) if ident <= MAX_PLAYERS and count > 1 else (ident,))]
            # Right and left : everything in reading order (Manches, Mode, the tiles each followed by
            # its button to take the player out, the buttons), round : a knob goes through it all
            order = [ident for ident in [SETS, MODE] + order + [BACK, SHAKE, FINAL] if ident in zones]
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
            player = selected if selected <= MAX_PLAYERS else None

            # The screen left
            if key in ESCAPE_KEYS or (key in ENTER_KEYS and selected == BACK):
                if context in ('pref', 'bank'):
                    return sets, 'escape', players_color
                return sets, 'escape', competition_mode, players_color
            if key in SAVE_KEYS or (key in CONTINUE_KEYS and (key != 'BTN_NEXTPLAYER' or player is None)) \
                    or (key in ENTER_KEYS and selected == FINAL):
                chosen = [name for name in players if len(name) > 0]
                screen.define_constants(len(chosen))
                if context in ('pref', 'bank'):
                    return sets, sorted(chosen), players_color
                if online:
                    return sets, chosen, True, players_color
                return sets, chosen, competition_mode, players_color

            if key in TAB_KEYS or (key in ENTER_KEYS and selected == SHAKE):
                if count > 1:
                    screen.play_sound('shakeitbaby')
                    shake(players, shaken)
            elif key in PLUS_KEYS or (key in ENTER_KEYS and selected == ADD):
                if can_add and self.add_player(players, bank):
                    selected = len(players)
            elif key in ENTER_KEYS and selected == ROBOT:
                if can_add and self.add_robot(players):
                    selected = len(players)
            elif (key in MINUS_KEYS and player is not None or key in ENTER_KEYS and selected > REMOVE) and count > 1:
                index = player if player is not None else selected - REMOVE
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
            elif key in ENTER_KEYS and selected == SETS:
                value = screen.dropdown(zones[SETS].x, zones[SETS].y, [(x, x) for x in (1, 2, 3, 5, 10)], width=2 * screen.res_x_16)
                if value != 'escape':
                    sets = int(value)
            elif key in ENTER_KEYS and selected == MODE:
                competition_mode = not competition_mode
            elif key in ENTER_KEYS and player is not None:
                if self.edit(players, player, players_color, count > 1) == 'removed':
                    selected = max(1, min(player, len(players)))

    # ------------------------------------------------------------------ actions
    def add_player(self, players, bank):
        '''
        A player added : one of the bank of names (a list), else « Joueur n ». True : added
        '''
        number = len(players) + 1
        while f"{self.translate('Player')} {number}" in players:
            number += 1
        new_player = f"{self.translate('Player')} {number}"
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

    def add_robot(self, players):
        '''
        A robot added (« Robot n ») at the level chosen in a list. True : added
        '''
        level = self.pick_level(None)
        if level is None:
            return False
        number = 1
        names = [cavatars.shown_name(player).casefold() for player in players]
        while f"{self.translate('robot-name')} {number}".casefold() in names:
            number += 1
        players.append(cavatars.robot_name(f"{self.translate('robot-name')} {number}", level))
        return True

    def pick_level(self, level):
        '''
        The level of a robot chosen in a list (each with its avatar), None : given up
        '''
        return self.pick_list(self.translate('player-field-level'),
                              [(number, self.translate(text), cavatars.path(f"{cavatars.ROBOTS}/{image}"))
                               for number, (_mark, text, image) in enumerate(cavatars.ROBOT_LEVELS)],
                              2 if level is None else level)

    def pick_list(self, title, items, current=None):
        '''
        A list in the middle of the screen, each line an image and its text ([(value, text, image)]) :
        the value chosen, None : given up. Gone through with the arrows (right and left too : a knob),
        the buttons, a click
        '''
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
        while True:
            first = min(max(first, selected - shown + 1), selected)
            screen.screen.blit(under, (0, 0))
            radius = screen.get_radius(line // 3)
            # The colours of the boxes Manches and Mode (a title on them)
            screen.new_blit_rect2(panel, colorset['menu-alternate'], alpha=255, corners='All', border_radius=radius)
            pygame.draw.rect(screen.screen, colorset['menu-border'], panel, 3, border_radius=radius)
            screen.blit_text2(title, pygame.Rect(panel.x + 8, panel.y + 8, panel.width - 16, line), color=colorset['menu-text'])
            zones = {}
            for row, number in enumerate(range(first, min(len(items), first + shown))):
                _value, text, image = items[number]
                rect = pygame.Rect(panel.x + 8, panel.y + 8 + line * (row + 1), panel.width - 16, line - 4)
                active = number == selected
                screen.new_blit_rect2(rect, colorset['menu-selected'] if active else colorset['menu-buttons'], corners='All')
                if active:
                    pygame.draw.rect(screen.screen, colorset['menu-border'], rect, 3, border_radius=8)
                side = rect.height - 8
                picture = self.image(image, side) if image else None
                if picture is not None:
                    screen.blit(picture, (rect.x + 8, rect.y + 4))
                screen.blit_text2(text, pygame.Rect(rect.x + side + 20, rect.y, rect.width - side - 28, rect.height),
                                  color=colorset['menu-text-white' if active else 'menu-text-black'], align='Left')
                zones[number + 1] = rect
            screen.update_screen()
            key = screen.rpi.listen_inputs(['arrows'], ['PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON', 'EXTRABUTTON', 'escape',
                                                        'enter', 'space', 'single-click'], context='editing')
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
    def edit(self, players, index, players_color, removable):
        '''
        Everything of a player changed at once : name, colour, level of a robot (a player stays a
        player, a robot a robot), avatar (the list by folder) ; the tile shown as it will be.
        Valider : kept, Annuler : nothing.
        'removed' : taken out of the game
        '''
        screen = self.screen
        translate = self.translate
        old = players[index - 1]
        name = cavatars.shown_name(old)
        level = cavatars.robot_level(old)
        colour = (players_color or {}).get(old)
        avatar = self.avatars.chosen_of(old)
        selected = NAME
        scroll = 0

        while True:
            robot = level is not None
            groups = cavatars.categories(robot)
            # The list of the avatars : (header or row of relatives), their flat order
            rows, flat = [], []
            for category, files in groups:
                rows.append(('header', category))
                for start in range(0, len(files), PICK_COLUMNS):
                    row = [f"{category}/{file}" for file in files[start:start + PICK_COLUMNS]]
                    rows.append(('row', row))
                    flat.extend(row)
            screen.display_background()
            screen.menu_header(translate('player-edit-title'), name)
            zones = {}
            # The tile as it will be
            preview = pygame.Rect(int(0.7 * screen.res_x_16), int(3 * screen.res_y_16), int(3.6 * screen.res_x_16),
                                  int(3.6 * screen.res_x_16 * TILE_RATIO))
            shown = cavatars.robot_name(name, level)
            file = cavatars.path(avatar) if avatar else self.avatars.default_of(shown)
            self.draw_tile(preview, False, name, file, colour, index,
                           translate(cavatars.ROBOT_LEVELS[level][1]) if robot else None)
            # The fields : name, colour, level of a robot
            left = int(5 * screen.res_x_16)
            width = int(10.5 * screen.res_x_16)
            label_width = int(2.2 * screen.res_x_16)
            height = int(0.8 * screen.res_y_16)
            fields = [(NAME, 'player-field-name', name), (COLOUR, 'player-field-colour', None)]
            if robot:
                fields.append((KIND, 'player-field-level', translate(cavatars.ROBOT_LEVELS[level][1])))
            last_field = fields[-1][0]
            for row, (ident, label, value) in enumerate(fields):
                top = int((2.9 + row * 0.95) * screen.res_y_16)
                screen.blit_text2(translate(label), pygame.Rect(left, top, label_width, height),
                                  color=screen.colorset['menu-text-white'], align='Left')
                box = pygame.Rect(left + label_width, top, width - label_width, height)
                active = selected == ident
                screen.new_blit_rect2(box, screen.colorset['menu-selected'] if active else screen.colorset['menu-buttons'], corners='All')
                if active:
                    pygame.draw.rect(screen.screen, screen.colorset['menu-border'], box, 4, border_radius=8)
                text_color = screen.colorset['menu-text-white' if active else 'menu-text-black']
                if ident == COLOUR:
                    swatch = pygame.Rect(box.x + 12, box.y + 6, box.height - 12, box.height - 12)
                    pygame.draw.rect(screen.screen, self.game_colour(colour, index), swatch, border_radius=6)
                    pygame.draw.rect(screen.screen, (255, 255, 255), swatch, 2, border_radius=6)
                    value = self.colour_name(colour)
                    text_box = pygame.Rect(swatch.right + 12, box.y, box.width - swatch.width - 24, box.height)
                else:
                    text_box = pygame.Rect(box.x + 12, box.y, box.width - 24, box.height)
                if ident in (COLOUR, KIND):
                    # A list opened with Enter (or a click) : its arrow
                    size = box.height // 4
                    tip = (box.right - 2 * size, box.centery + size // 2)
                    pygame.draw.polygon(screen.screen, text_color, [(tip[0] - size, tip[1] - size), (tip[0] + size, tip[1] - size), tip])
                screen.blit_text2(value, text_box, color=text_color)
                zones[ident] = box
            # A band : what Auto gives (the colour of the place in the order of the game ; in teams,
            # the one of the team : not known here, the game and its options chosen after)
            band_top = 2.9 + len(fields) * 0.95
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
            if focus is not None:
                if focus < scroll:
                    scroll = max(0, focus - (1 if focus > 0 and rows[focus - 1][0] == 'header' else 0))
                while sum(heights[scroll:focus + 1]) > area.height + gap and scroll < focus:
                    scroll += 1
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
                    screen.blit_text2(translate(f"avatars-{row}"), pygame.Rect(area.x, y, area.width, header),
                                      color=screen.colorset['menu-text-white'], align='Left')
                    pygame.draw.line(screen.screen, screen.colorset['menu-border'], (area.x, y + header - 3),
                                     (area.right, y + header - 3), 2)
                    y += header
                    continue
                for column, relative in enumerate(row):
                    rect = pygame.Rect(area.x + column * (cell + gap), y, cell, cell)
                    ident = AVATAR + flat.index(relative)
                    if relative == avatar:
                        pygame.draw.circle(screen.screen, screen.colorset['menu-selected'], rect.center, cell // 2)
                    picture = self.image(cavatars.path(relative), int(cell * 0.9))
                    if picture is not None:
                        screen.blit(picture, (rect.x + int(cell * 0.05), rect.y + int(cell * 0.05)))
                    if selected == ident:
                        pygame.draw.circle(screen.screen, screen.colorset['menu-border'], rect.center, cell // 2, 5)
                    zones[ident] = rect
                y += cell + gap
            screen.screen.set_clip(clip)
            # The buttons
            zones[CANCEL] = pygame.Rect(screen.display_button(selected == CANCEL, 'cancel', special='escape'))
            if removable:
                zones[TAKE_OUT] = self.take_out_button(selected == TAKE_OUT)
            zones[OK] = pygame.Rect(screen.display_button(selected == OK, 'player-validate', special='return'))
            screen.update_screen()

            key = screen.rpi.listen_inputs(['alpha', 'num', 'fx', 'math', 'arrows'],
                                           ['escape', 'enter', 'backspace', 'tab', 'TOGGLEFULLSCREEN', 'single-click'])
            clicked = screen.is_clicked(zones, key)
            if clicked:
                selected = clicked
                key = 'enter'
            elif key in LEFT_KEYS + RIGHT_KEYS:
                # Right and left : everything in reading order (fields, avatars, buttons), round : a
                # knob goes through it all (the colour and the player chosen with Enter)
                order = [ident for ident, _label, _value in fields] + [AVATAR + number for number in range(len(flat))] \
                    + [ident for ident in (CANCEL, TAKE_OUT, OK) if ident in zones]
                if selected in order:
                    selected = order[(order.index(selected) + (1 if key in RIGHT_KEYS else -1)) % len(order)]
                continue
            elif selected >= AVATAR and key in UP_KEYS + DOWN_KEYS:
                # In the list : up and down by a row ; out of it at its ends
                position = selected - AVATAR + (PICK_COLUMNS if key in DOWN_KEYS else -PICK_COLUMNS)
                if position < 0:
                    selected = last_field
                elif position >= len(flat):
                    selected = OK
                else:
                    selected = AVATAR + position
                continue
            elif key in DOWN_KEYS and selected == last_field:
                selected = AVATAR + (flat.index(avatar) if avatar in flat else 0)
                continue
            elif key in UP_KEYS and selected in (CANCEL, TAKE_OUT, OK):
                selected = AVATAR + (flat.index(avatar) if avatar in flat else max(0, len(flat) - 1))
                continue
            elif key in UP_KEYS + DOWN_KEYS:
                # The fields and the buttons (Enter on an avatar is not a move : it chose it)
                selected = screen.spatial_step([(ident, rect) for ident, rect in zones.items() if ident < AVATAR], selected, key)
                continue

            if key in ESCAPE_KEYS or (key in ENTER_KEYS and selected == CANCEL):
                return None
            if key in ENTER_KEYS and selected == TAKE_OUT and removable:
                self.remove(players, index, players_color)
                return 'removed'
            if key in ENTER_KEYS and selected == OK:
                self.apply(players, index, players_color, old, name, level, colour, avatar)
                return None
            if key in ENTER_KEYS and selected == NAME:
                typed = self.typed_name(players, index, name)
                if typed:
                    name = typed
            elif key in ENTER_KEYS and selected == COLOUR and players_color is not None:
                chosen = self.colour_list(None, index, {})
                if chosen is not False:
                    colour = chosen
            elif key in ENTER_KEYS and selected == KIND and robot:
                chosen = self.pick_level(level)
                if chosen is not None:
                    level = chosen
            elif key in ENTER_KEYS and selected >= AVATAR and selected - AVATAR < len(flat):
                avatar = flat[selected - AVATAR]

    def colour_name(self, colour):
        if colour is None:
            return 'Auto'
        return next((key for key, value in self.colors if tuple(value) == tuple(colour)), 'Auto')

    def take_out_button(self, selected):
        '''
        Retirer de la partie, in the middle at the bottom
        '''
        return pygame.Rect(self.screen.display_button(selected, 'player-action-remove', special='refresh'))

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
