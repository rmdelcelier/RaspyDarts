'''
Choix du jeu (layout cards of the menu games, see menus/defaults.yaml) : the games of the category in
rows that scroll (arrows, darts, wheel, finger), the card of the game chosen (its goal, how it is
played, the number of players) and the buttons Retour and Choisir ce jeu. Also what the screen of the
options (include/coptionschoice.py) shares with it : the places of the elements (moved in Modifier les
écrans, include/cchoiceeditor.py), the buttons, the scrolling.
'''
import threading

import pygame
from include import cshapes

from include import cchoice
from include.cexplorer import slide
from include.cchoice import font, fitted, wrapped, rounded, mix, colours

ENTER_KEYS = ['enter', 'BTN_GAMEBUTTON', 'BTN_VALIDATE', 'SB', 'DB', 'BTN_NEXTPLAYER']
ESCAPE_KEYS = ['escape', 'BTN_BACK', 'BTN_CANCEL']
UP_KEYS = ['up', 'BTN_UP', 'S20']
DOWN_KEYS = ['down', 'BTN_DOWN', 'S3']
LEFT_KEYS = ['left', 'BTN_LEFT', 'S11']
RIGHT_KEYS = ['right', 'BTN_RIGHT', 'S6']
INPUTS = (['arrows', 'fx', 'alpha', 'math', 'num'],
          ['escape', 'PLAYERBUTTON', 'BACKUPBUTTON', 'TOGGLEFULLSCREEN', 'GAMEBUTTON', 'single-click', 'resize',
           'VOLUME-UP', 'VOLUME-DOWN', 'enter', 'space', 'wheel', 'drag', 'backspace'])

# Places of the elements (parts of the screen : x, y, width, height), landscape and portrait ; those of
# the files of menus (places: of the menu, Modifier les écrans) over them. 'list' : the games (or the
# options), 'details' : the card of the game (or the explanation of the option)
GAME_PLACES = {
    'landscape': {'list': (0.036, 0.191, 0.563, 0.69), 'details': (0.615, 0.191, 0.349, 0.69),
                  'note': (0.036, 0.903, 0.563, 0.065), 'back': (0.615, 0.903, 0.104, 0.065),
                  'choose': (0.734, 0.903, 0.229, 0.065)},
    'portrait': {'list': (0.037, 0.107, 0.926, 0.481), 'details': (0.037, 0.599, 0.926, 0.302),
                 'note': (0.037, 0.911, 0.926, 0.036), 'back': (0.037, 0.958, 0.315, 0.031),
                 'choose': (0.389, 0.958, 0.574, 0.031)},
}
# Without the card of the game : the list over its place too
WIDE_LIST = {'landscape': (0.036, 0.191, 0.927, 0.69), 'portrait': (0.037, 0.107, 0.926, 0.794)}
# Games per row when the files give none
COLUMNS = {'landscape': 5, 'portrait': 3}
GAP = 0.0085    # space between the tiles (part of the width of the screen)


def orientation(screen):
    return 'portrait' if screen.res_y > screen.res_x else 'landscape'


def menu_look(screen, name):
    ''' The menu of the files (games, options) : its settings, those of always under them '''
    try:
        return screen.menus().menu(name) or {}
    except Exception:    # pylint: disable=broad-except
        return {}


def setting(menu, key, kind, default):
    '''
    A setting of the menu for this orientation : key_portrait in portrait (columns_portrait...), else key
    '''
    value = menu.get(f'{key}_portrait') if kind == 'portrait' else None
    if value is None:
        value = menu.get(key)
    return default if value is None else value


def places(screen, menu, defaults, wide=None, with_details=True):
    '''
    The rects of the elements : those of always (defaults), those moved in Modifier les écrans over them
    (places / places_portrait of the menu : {name: {x, y, width, height}} in parts of the screen)
    '''
    kind = orientation(screen)
    chosen = dict(defaults[kind])
    if not with_details and wide is not None:
        chosen['list'] = wide[kind]
    own = menu.get('places_portrait' if kind == 'portrait' else 'places') or {}
    for name, place in own.items():
        try:
            chosen[name] = (float(place['x']), float(place['y']), float(place['width']), float(place['height']))
        except (KeyError, TypeError, ValueError):
            pass
    width, height = screen.res_x, screen.res_y
    return {name: pygame.Rect(int(x * width), int(y * height), int(w * width), int(h * height))
            for name, (x, y, w, h) in chosen.items()}


def button(screen, rect, text, selected=False, icon=None):
    '''
    A button of the bottom : a pill, in the colour of what is chosen when it is (the main one, Choisir ce
    jeu, Lancer la partie, was coloured all the time : it looked chosen when it was not)
    '''
    look = colours(screen)
    rect = pygame.Rect(rect)
    background = look['selected'] if selected else look['card']
    rounded(screen, rect, background, rect.height // 2)
    if selected:
        # The frame around it (as the tiles chosen), seen over the button as over the background
        ring = max(3, rect.height // 14)
        frame = rect.inflate(2 * ring, 2 * ring)
        rounded(screen, frame, cchoice.readable(look['accent'], background), frame.height // 2, width=ring)
    colour = cchoice.readable(look['text-selected'] if selected else look['text'], background)
    # (the star : its room beside the text)
    room = rect.width - rect.height - (int(rect.height * 0.36) * 2 if icon == 'star' else 0)
    label = fitted(screen, text, rect.height * 0.6, room, colour)
    x = rect.centerx - label.get_width() // 2
    if icon == 'star':
        size = int(rect.height * 0.36)
        x += size
        star(screen, (x - int(size * 1.4), rect.centery), size, screen.colorset.get('menu-favorite') or (245, 170, 20))
    screen.screen.blit(label, (x, rect.centery - label.get_height() // 2))
    return rect


def look_button(screen, rect, text, menu, place, selected=False, icon=None):
    '''
    A button of the bottom : with the look chosen for it in Modifier les écrans (looks of the menu :
    {place : shape, shadow, icon, images, colours, text}), else the pill
    '''
    drawn, text = cchoice.own_look(screen, menu.get('looks'), place, menu, rect, text, selected)
    return drawn if drawn is not None else button(screen, rect, text, selected, icon=icon)


def star(screen, centre, radius, colour):
    ''' A star (★) drawn : the fonts of the themes rarely have it '''
    import math    # pylint: disable=import-outside-toplevel
    points = []
    for index in range(10):
        angle = math.pi / 2 + index * math.pi / 5
        length = radius if index % 2 == 0 else radius * 0.45
        points.append((centre[0] + length * math.cos(angle), centre[1] - length * math.sin(angle)))
    cshapes.polygon(screen.screen, tuple(colour)[:3], points)


def triangle_down(screen, centre, size, colour):
    x, y = centre
    cshapes.polygon(screen.screen, colour[:3], [(x - size, y - size * 0.6), (x + size, y - size * 0.6), (x, y + size * 0.6)])


def more_below(screen, area, text):
    ''' « ▼ encore … plus bas » at the bottom of a list which scrolls '''
    look = colours(screen)
    height = max(24, int(screen.res_y * 0.042))
    label = font(screen, height * 0.62).render(text, True, look['text'])
    box = pygame.Rect(0, 0, label.get_width() + int(height * 1.9), height)
    box.midbottom = (area.centerx, area.bottom - int(height * 0.25))
    rounded(screen, box, mix(look['card'], (0, 0, 0) if cchoice.light(look['card']) else (255, 255, 255), 0.12),
            height // 2)
    triangle_down(screen, (box.x + int(height * 0.6), box.centery), height * 0.26, look['accent'])
    screen.screen.blit(label, (box.x + int(height * 1.1), box.centery - label.get_height() // 2))
    return box


def scrollbar(screen, area, offset, total):
    ''' The bar on the right of a list taller than its place '''
    if total <= area.height:
        return
    look = colours(screen)
    width = max(4, int(screen.res_x * 0.004))
    track = pygame.Rect(area.right - 2 * width, area.y + width * 3, width, area.height - width * 6)
    rounded(screen, track, look['muted'], width // 2)
    share = area.height / total
    thumb = pygame.Rect(track.x - 1, track.y + int(track.height * offset / total), width + 2, max(width * 4, int(track.height * share)))
    rounded(screen, thumb, look['accent'], width)


def game_texts(screen, game):
    '''
    What tells of a game : its goal and how it is played when the language files have them (Goal-<game>,
    HowTo-<game>), else its description of always (the part before the options). [(heading, text)]
    '''
    translate = screen.lang.translate
    name = game.replace(' ', '_')
    goal, how = translate(f'Goal-{name}'), translate(f'HowTo-{name}')
    parts = []
    if goal != f'Goal-{name}':
        parts.append((translate('game-goal'), goal))
    if how != f'HowTo-{name}':
        parts.append((translate('game-howto'), how))
    if parts:
        return parts
    description = screen.get_description(game)
    if isinstance(description, list):
        description = '\n'.join(str(part) for part in description)
    description = str(description).split('-----\n')[0].strip()
    return [(translate('game-rule'), ' '.join(line.strip() for line in description.splitlines() if line.strip()))]


# The backgrounds of the screens and the cards drawn, kept from one opening to the next : shared with the
# journey (include/cparcours.py)
from include import cparcours    # pylint: disable=wrong-import-position
from include.cparcours import DRAWN, DRAWN_MAX, PRESSED, keep, recall    # pylint: disable=wrong-import-position,unused-import


def clamp(value, low, high):
    return max(low, min(high, value))


class GameChoice:
    '''
    The screen Choix du jeu. run() returns what game_menu returned : 'category.Game' (a favorite : its
    entry), 'escape', or None
    '''

    def __init__(self, screen, category, games, favorites, players):
        self.screen = screen
        self.category = category
        self.entries = games
        self.favorites = favorites
        self.players = players
        # A room of an online game : the others join after
        self.room = bool(getattr(screen, 'room_creation', False))
        self.menu = menu_look(screen, 'games')
        self.offset = 0
        self.focus = 'list'
        self.rects = {}
        self.tile_rects = []
        self.pristine = None
        self.limits = {}
        # The editor (include/cchoiceeditor.py) : the places it is moving, over those of the files
        self.forced = None

    # ----------------------------------------------------------------------------- the games
    def limits_of(self, game):
        ''' (lowest, highest, by pairs) players of a game ; (0, 0, False) : unknown '''
        if game not in self.limits:
            try:
                low, high, pairs = self.screen.config.get_value('NbOfPlayersPerGame', game.replace(' ', '_'), False)[:3]
                self.limits[game] = (int(low), int(high), bool(pairs))
            except Exception:    # pylint: disable=broad-except
                self.limits[game] = (0, 0, False)
        return self.limits[game]

    def playable(self, game):
        return cparcours.enough_players(self.screen, self.limits_of(game), self.players)

    def playable_text(self, ok):
        ''' Playable or not, with these players or in a room '''
        key = 'game-playable' if ok else 'game-not-playable'
        return self.screen.lang.translate(key + '-online' if self.room else key).replace('{count}', str(self.players))

    def name_of(self, game):
        ''' The name of a game as the language files give it '''
        key = f"{game.replace(' ', '_')}-name"
        name = self.screen.lang.translate(key)
        return game if name == key else name

    def label_of(self, entry):
        game, slot = self.screen.favorite_entry(entry)
        name = self.name_of(game)
        if slot and slot.startswith('fav'):
            name = f"{name} · {slot[3:]}"
        return name

    # ----------------------------------------------------------------------------- the layout
    def layout(self):
        screen = self.screen
        kind = orientation(screen)
        self.details = bool(setting(self.menu, 'details', kind, True))
        self.rects = places(screen, self.menu, GAME_PLACES, WIDE_LIST, self.details)
        if self.forced:
            self.rects.update(self.forced)
        hidden = set(self.menu.get('hidden') or [])
        for name in hidden & {'note', 'details'}:
            self.rects.pop(name, None)
        if 'details' in hidden:
            self.details = False
        self.columns = max(1, min(10, int(setting(self.menu, 'columns', kind, COLUMNS[kind]))))
        area = self.rects['list']
        gap = max(4, int(screen.res_x * GAP))
        inner = area.width - 2 * gap - int(screen.res_x * 0.012)
        self.tile_w = max(40, (inner - (self.columns - 1) * gap) // self.columns)
        self.tile_h = int(self.tile_w * 1.09)
        self.gap = gap
        rows = (len(self.entries) + self.columns - 1) // self.columns
        self.total = rows * (self.tile_h + gap) + gap
        self.tile_rects = []
        for index in range(len(self.entries)):
            row, column = divmod(index, self.columns)
            self.tile_rects.append(pygame.Rect(area.x + gap + column * (self.tile_w + gap), area.y + gap + row * (self.tile_h + gap),
                                               self.tile_w, self.tile_h))

    def max_offset(self):
        return max(0, self.total - self.rects['list'].height)

    def show(self, index):
        ''' The list scrolled so that the game index is seen whole '''
        rect = self.tile_rects[index]
        area = self.rects['list']
        top = rect.y - area.y - self.gap
        bottom = rect.bottom - area.y + self.gap
        if top < self.offset:
            self.offset = top
        elif bottom > self.offset + area.height:
            self.offset = bottom - area.height
        self.offset = clamp(self.offset, 0, self.max_offset())

    # ----------------------------------------------------------------------------- drawing
    def background(self):
        '''
        The background, the steps, the help and the panels (the zone of the games, the card, the note) :
        drawn once. Their see-through boxes cost 330 ms on a Pi 3 when drawn at each key
        '''
        screen = self.screen
        # (the colours, the font and the language in the key : a theme changed, another language)
        key = ('games', tuple(screen.screen.get_size()), screen.background, repr(colours(screen)), screen.defaultfontpath,
               screen.lang.translate('game-list-help'), screen.menu_text_look('games', 'subtitle')[0],
               tuple(sorted((name, tuple(rect)) for name, rect in self.rects.items())), self.details,
               bool(self.pale()))
        if self.pristine is None or self.pristine[0] != key:
            surface = recall(key)
            if surface is not None:
                screen.screen.blit(surface, (0, 0))
                self.pristine = (key, surface)
                return
            screen.display_background()
            subtitle = screen.menu_text_look('games', 'subtitle')[0] or 'game-list-help'
            cchoice.header(screen, 'games', None, screen.lang.translate(subtitle))
            look = colours(screen)
            area = self.rects['list']
            rounded(screen, area, look['card'], screen.get_radius(area.width * 0.03), alpha=235)
            if self.details and 'details' in self.rects:
                box = self.rects['details']
                rounded(screen, box, look['card'], screen.get_radius(box.width * 0.05), alpha=245)
            if 'note' in self.rects and self.pale():
                box = self.rects['note']
                rounded(screen, box, look['card'], box.height // 2, alpha=235)
            self.pristine = (key, keep(key, screen.screen.copy()))
        else:
            screen.screen.blit(self.pristine[1], (0, 0))
            recall(key)    # (in use : not forgotten for the cards drawn)

    def draw_tile(self, index, selected):
        screen = self.screen
        look = colours(screen)
        entry = self.entries[index]
        game, slot = screen.favorite_entry(entry)
        rect = self.tile_rects[index].move(0, -self.offset)
        available = self.playable(game)
        background = look['selected'] if selected else mix(look['card'], (0, 0, 0) if cchoice.light(look['card']) else (255, 255, 255), 0.07)
        radius = int(rect.width * 0.11)
        rounded(screen, rect, background, radius)
        if selected:
            rounded(screen, rect, look['accent'], radius, width=max(3, rect.width // 34))
        side = int(rect.width * 0.69)
        path = screen.file_class.get_full_filename(f"logos_menu/{game.replace(' ', '_')}", 'images')
        screen.display_image(path, rect.centerx - side // 2, rect.y + int(rect.height * 0.39) - side // 2, side, side,
                             True, False, False, enabledImage=available)
        colour = (look['text-selected'] if selected else look['text']) if available else look['muted']
        name = fitted(screen, self.label_of(entry), rect.height * 0.15, rect.width - rect.width // 10, colour)
        screen.screen.blit(name, name.get_rect(midtop=(rect.centerx, rect.y + int(rect.height * 0.75) - name.get_height() // 4)))
        if self.category != 'favoris' and game in self.favorites:
            star(screen, (rect.x + int(rect.width * 0.12), rect.y + int(rect.width * 0.12)), int(rect.width * 0.07),
                 screen.colorset.get('menu-favorite') or (245, 170, 20))
        elif slot and slot.startswith('fav'):
            screen.favorite_badge(rect, slot[3:])

    def draw_list(self, selected):
        screen = self.screen
        area = self.rects['list']
        clip = area.inflate(-4, -4)
        # (the tiles not chosen drawn once for each scroll : all of them at each key took 25 to 40 ms on a Pi 3,
        # then only the chosen one over them)
        key = ('tiles', self.pristine[0] if self.pristine else None, self.category, tuple(self.entries), self.offset,
               self.players, self.room, repr(self.favorites))
        surface = recall(key)
        if surface is None:
            screen.screen.set_clip(clip)
            for index, rect in enumerate(self.tile_rects):
                shown = rect.move(0, -self.offset)
                if shown.bottom < area.y or shown.y > area.bottom:
                    continue
                self.draw_tile(index, False)
            screen.screen.set_clip(None)
            keep(key, screen.screen.subsurface(clip.clip(screen.screen.get_rect())).copy())
        else:
            screen.screen.blit(surface, clip.topleft)
        if self.focus == 'list' and 0 <= selected < len(self.tile_rects):
            screen.screen.set_clip(clip)
            self.draw_tile(selected, True)
            screen.screen.set_clip(None)
        scrollbar(screen, area, self.offset, self.total)
        below = sum(1 for rect in self.tile_rects if rect.bottom - self.offset > area.bottom)
        if below:
            more_below(screen, area, screen.lang.translate('more-games-below-one' if below == 1 else 'more-games-below').replace('{count}', str(below)))

    def draw_details(self, index):
        ''' The card of the game chosen : its logo, name, playable or not, goal, how to play, players '''
        if not self.details or 'details' not in self.rects or not 0 <= index < len(self.entries):
            return
        # (drawn once for each game : its text laid out took 40 to 60 ms on a Pi 3 at each key)
        surface = recall(self.card_key(index))
        if surface is not None:
            self.screen.screen.blit(surface, self.rects['details'].topleft)
            return
        self.draw_card(index)
        self.keep_card(index)

    def card_key(self, index):
        return ('card', self.pristine[0] if self.pristine else None, self.category, self.entries[index], self.players, self.room)

    def keep_card(self, index):
        box = self.rects['details']
        keep(self.card_key(index), self.screen.screen.subsurface(box.clip(self.screen.screen.get_rect())).copy())

    def prepare(self, selected):
        '''
        The cards of the games around the chosen one drawn while waiting (not shown) : seen at once at
        the next key. Stopped as soon as something comes
        '''
        if not self.details or 'details' not in self.rects or self.pristine is None:
            return
        screen = self.screen
        box = self.rects['details'].clip(screen.screen.get_rect())
        around = [selected + 1, selected - 1, selected + self.columns, selected - self.columns]
        shown = None
        for index in around:
            if not 0 <= index < len(self.entries) or self.card_key(index) in DRAWN:
                continue
            # (a key pressed, a click, a touch, a button : not the key released of the last key)
            if pygame.event.peek(PRESSED):
                break
            if shown is None:
                shown = screen.screen.subsurface(box).copy()
            screen.screen.blit(self.pristine[1], box.topleft, box)
            self.draw_card(index)
            self.keep_card(index)
        if shown is not None:
            screen.screen.blit(shown, box.topleft)

    def draw_card(self, index):
        screen = self.screen
        translate = screen.lang.translate
        look = colours(screen)
        box = self.rects['details']
        entry = self.entries[index]
        game, _ = screen.favorite_entry(entry)
        pad = int(box.width * 0.06)
        side = int(min(box.width * 0.3, box.height * 0.24))
        path = screen.file_class.get_full_filename(f"logos_menu/{game.replace(' ', '_')}", 'images')
        screen.display_image(path, box.x + pad, box.y + pad // 2, side, side, True, False, False, enabledImage=self.playable(game))
        x = box.x + pad + side + pad // 2
        title = fitted(screen, self.label_of(entry), side * 0.5, box.right - pad - x, look['text'])
        screen.screen.blit(title, (x, box.y + pad // 2))
        low, high, pairs = self.limits_of(game)
        ok = self.playable(game)
        chip_text = self.playable_text(ok)
        chip_h = int(min(screen.res_x, screen.res_y) * 0.046)
        label = font(screen, chip_h * 0.62).render(chip_text, True, (255, 255, 255))
        chip = pygame.Rect(x, box.y + pad // 2 + title.get_height() + chip_h // 3, label.get_width() + chip_h, chip_h)
        rounded(screen, chip, tuple(screen.colorset.get('menu-ok' if ok else 'menu-ko') or ((40, 160, 70) if ok else (190, 60, 60)))[:3],
                chip_h // 2)
        screen.screen.blit(label, label.get_rect(center=chip.center))
        y = box.y + pad // 2 + side + pad // 2
        width = box.width - 2 * pad
        size = max(14, int(min(screen.res_x, screen.res_y) * 0.031))
        options = screen.favorite_entry_options(entry, self.favorites) if self.category == 'favoris' else None
        if options is not None:
            parts = [(translate('favorite-options-title'), '\n'.join(screen.favorite_options_lines(game, options)))]
        else:
            parts = self.game_texts(game)
        room = box.bottom - pad - size * 2
        for heading, text in parts:
            if y > room:
                break
            if heading:
                head = font(screen, size * 0.85).render(heading.upper(), True, look['accent'])
                screen.screen.blit(head, (box.x + pad, y))
                y += head.get_height()
            for paragraph in str(text).split('\n'):
                lines = wrapped(screen, paragraph, size, width, look['text'], lines=max(1, int((room - y) // (size * 1.1))))
                for line in lines:
                    screen.screen.blit(line, (box.x + pad, y))
                    y += int(line.get_height() * 0.98)
            y += size // 2
        players = translate('game-players-range').replace('{low}', str(low)).replace('{high}', str(high))
        if pairs:
            players += f" {translate('game-players-pairs')}"
        line = fitted(screen, players, size, width, look['text'])
        screen.screen.blit(line, (box.x + pad, box.bottom - pad - line.get_height()))

    def game_texts(self, game):
        return game_texts(self.screen, game)

    def pale(self):
        ''' The games which cannot be played with these players '''
        return [entry for entry in self.entries if not self.playable(self.screen.favorite_entry(entry)[0])]

    def draw_note(self):
        ''' Why some games are pale : the first of them as an example '''
        if 'note' not in self.rects:
            return
        pale = self.pale()
        if not pale:
            return
        screen = self.screen
        translate = screen.lang.translate
        look = colours(screen)
        box = self.rects['note']
        game = screen.favorite_entry(pale[0])[0]
        low, high, pairs = self.limits_of(game)
        example = translate('game-players-short').replace('{low}', str(low)).replace('{high}', str(high))
        if low == high:
            example = translate('game-players-only').replace('{count}', str(low))
        text = translate('pale-games-online' if self.room else 'pale-games').replace('{count}', str(self.players)).replace('{game}', self.name_of(game)) \
            .replace('{players}', example)
        side = int(box.height * 0.7)
        path = screen.file_class.get_full_filename(f"logos_menu/{game.replace(' ', '_')}", 'images')
        screen.display_image(path, box.x + box.height // 3, box.centery - side // 2, side, side, True, False, False, enabledImage=False)
        label = fitted(screen, text, box.height * 0.5, box.width - side - box.height, look['muted'])
        screen.screen.blit(label, (box.x + box.height // 3 + side + box.height // 4, box.centery - label.get_height() // 2))

    def draw(self, selected, update=True):
        screen = self.screen
        self.background()
        self.draw_list(selected)
        self.draw_details(selected)
        self.draw_note()
        translate = screen.lang.translate
        for place, text in (('back', 'back'), ('choose', 'choose-game')):
            look_button(screen, self.rects[place], translate(text), self.menu, place, self.focus == place)
        if update:
            screen.update_screen()

    # ----------------------------------------------------------------------------- moving
    def move(self, selected, key):
        ''' Arrows and darts : in the rows, then the buttons under them '''
        count = len(self.entries)
        if self.focus != 'list':
            if key in LEFT_KEYS + RIGHT_KEYS:
                self.focus = 'back' if self.focus == 'choose' else 'choose'
            elif key in UP_KEYS:
                self.focus = 'list'
            return selected
        if key in LEFT_KEYS:
            selected = max(0, selected - 1)
        elif key in RIGHT_KEYS:
            selected = min(count - 1, selected + 1)
        elif key in UP_KEYS:
            if selected - self.columns >= 0:
                selected -= self.columns
        elif key in DOWN_KEYS:
            if selected + self.columns < count:
                selected += self.columns
            elif selected // self.columns < (count - 1) // self.columns:
                selected = count - 1
            else:
                self.focus = 'choose'
        return selected

    def send_name(self, selected):
        if 0 <= selected < len(self.entries):
            self.screen.dmd.send_text(self.label_of(self.entries[selected]).replace('_', ' '))

    def result(self, selected):
        ''' What game_menu returned for the game chosen (None : it cannot be played) '''
        screen = self.screen
        entry = self.entries[selected]
        game = screen.favorite_entry(entry)[0]
        if not self.playable(game):
            return None
        screen.selectedgame = game
        category = self.category
        if category == 'favoris':
            from include import cmenus    # pylint: disable=import-outside-toplevel
            category = cmenus.game_category(game.replace(' ', '_'))
            if category is None:
                return None
        return f'{category}.{entry}'

    def run(self, selected_game=None):
        screen = self.screen
        screen.dmd.send_text(screen.lang.translate('dmd-game-choice'), tempo=1)
        selected = 0
        if selected_game is not None:
            selected = next((index for index, entry in enumerate(self.entries) if entry == selected_game
                             or screen.favorite_entry(entry)[0] == selected_game), 0)
        self.layout()
        if self.entries:
            self.show(selected)
        first = None
        if self.entries:
            first = threading.Timer(1.5, self.send_name, args=(selected,))
            first.daemon = True
            first.start()
        row = self.tile_h + self.gap
        while True:
            self.draw(selected)
            self.prepare(selected)
            key = screen.rpi.listen_inputs(INPUTS[0], INPUTS[1], events=[(screen.wait_event_time, 'EVENT', 'wait')])
            if first is not None:
                first.cancel()
                first = None
            if key == 'resize':
                self.pristine = None
                self.layout()
                continue
            if isinstance(key, str) and key.startswith('drag:'):
                self.offset = clamp(self.offset - int(key[5:]), 0, self.max_offset())
                continue
            if key in ('wheel-up', 'wheel-down'):
                self.offset = clamp(self.offset + (row if key == 'wheel-down' else -row), 0, self.max_offset())
                continue
            if isinstance(key, tuple):
                area = self.rects['list']
                if area.collidepoint(key):
                    hit = next((index for index, rect in enumerate(self.tile_rects)
                                if rect.move(0, -self.offset).collidepoint(key)), None)

                    def scroll(delta):
                        self.offset = clamp(self.offset + delta, 0, self.max_offset())
                        self.draw(selected)    # pylint: disable=cell-var-from-loop
                    # The list pressed : slid (it follows the finger), or touched
                    if slide(screen, key, 1, scroll):
                        continue
                    if hit is None:
                        continue
                    if hit == selected and self.focus == 'list':
                        key = 'enter'
                    else:
                        selected, self.focus = hit, 'list'
                        self.show(selected)
                        self.send_name(selected)
                        continue
                elif self.rects['back'].collidepoint(key):
                    return 'escape'
                elif self.rects['choose'].collidepoint(key):
                    self.focus = 'choose'
                    key = 'enter'
                else:
                    continue
            if key in ESCAPE_KEYS:
                return 'escape'
            if isinstance(key, str) and key.startswith('F') and key[1:].isdigit():
                # A shortcut : the game at this place, chosen at once (as always)
                index = int(key[1:]) - 1
                if 0 <= index < len(self.entries) and self.playable(screen.favorite_entry(self.entries[index])[0]):
                    selected, self.focus = index, 'list'
                    key = 'enter'
            if key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS and self.entries:
                before = (selected, self.focus)
                selected = self.move(selected, key)
                if self.focus == 'list':
                    self.show(selected)
                if (selected, self.focus) != before:
                    if self.focus == 'list':
                        self.send_name(selected)
                    else:
                        screen.dmd.send_text(screen.lang.translate('back' if self.focus == 'back' else 'choose-game'))
                continue
            if key in ENTER_KEYS + ['space']:
                if self.focus == 'back':
                    return 'escape'
                if self.entries:
                    chosen = self.result(selected)
                    if chosen is not None:
                        return chosen
