'''
Choix du jeu in the journey (layout journey of the menu games) : the game chosen in big (its logo, its
name, playable or not with these players, how many play it, its rule in two columns, one when standing),
over its image blurred ; the games in a row at the bottom, the one chosen bigger and glowing, the next
ones half there (the first see-through, the second paler and cut by the edge, with the number of games
left) ; Retour and Choisir ce jeu. A numbered favorite : its settings, the game starts at once.

What it costs is kept : the screen of each game (its decor, the column, its rule : 250 ms on a Pi 3)
drawn once, those of the neighbours made while waiting ; the tiles made once each. A key then copies the
screen of the game and lays the row over it.
'''
import re
import time

import pygame

from include import cparcours, cshapes
from include.cexplorer import slide
from include.cchoice import font, fitted
from include.cgamechoice import GameChoice, ENTER_KEYS, ESCAPE_KEYS, UP_KEYS, DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, INPUTS

KEY = (255, 0, 255)    # the corners of the tiles (not drawn)
# The tiles made (90 kB each in 1080p)
TILES = {}
# Keys closer than this (s) : coming fast (a key held, a knob turned) ; the game chosen shown whole this
# long after the last one (ms)
RAPID = 0.25
RAPID_WAIT = 150


class JourneyGameChoice(GameChoice):
    '''
    The screen. run() returns what game_menu returned : 'category.Game' (a favorite : its entry),
    'escape', or None
    '''

    def __init__(self, screen, category, games, favorites, players):
        super().__init__(screen, category, games, favorites, players)
        self.first = 0
        self.touch = {}
        self.tiles = []
        self.ghosts = []
        cparcours.journey(screen)['category'] = category

    # ----------------------------------------------------------------------------- places
    # The height of the block of the game (its logo, its name, playable or not) and of the row under its tiles
    # (the name of the game chosen), as drawn on a screen of 1080
    HEAD = 228
    ROW_NAME = 52

    def default_places(self):
        '''
        The places of its elements as the game draws them {name : rect} : the game (its logo, its name,
        playable or not), its rule, the row of the games, Retour, Choisir ce jeu
        '''
        places = self.places
        px = places.px
        size = px(150)
        big = int(size * 1.25)
        row_y = places.height - (px(380) if places.portrait else px(360))
        top = places.top + (px(30) if places.portrait else 0)
        head = pygame.Rect(places.left, top + px(30), places.right - places.left, px(self.HEAD))
        rule_y = head.bottom + px(32)
        rule = pygame.Rect(places.left, rule_y, places.right - places.left, row_y - big + size - px(40) - rule_y)
        row = pygame.Rect(places.left, row_y - (big - size), places.width - places.left, big + px(self.ROW_NAME))
        return {'head': head, 'rule': rule, 'row': row, 'back': places.back(), 'choose': places.primary()}

    def layout(self):
        screen = self.screen
        self.settings = cparcours.settings(screen)
        self.places = places = cparcours.Places(screen, self.settings['column'])
        self.colours = cparcours.palette(screen)
        self.part = cparcours.part(screen, 'games')
        self.elements = cparcours.placed(screen, self.part, self.default_places())
        px = places.px
        # The tiles as big as the row lets them
        row = self.elements['row']
        self.size = max(px(40), int((row.height - px(self.ROW_NAME)) / 1.25))
        self.big = int(self.size * 1.25)
        self.gap = max(2, int(px(20) * self.size / max(1, px(150))))
        self.row_y = row.y + self.big - self.size
        self.row_left = row.x
        self.limit = row.right - int(self.size * 1.35)
        self.rects = {'back': self.elements['back'], 'choose': self.elements['choose']}
        # (what the parent class reads)
        self.tile_h, self.columns = self.size, 1

    def show(self, index):
        ''' The row moved so that the game chosen is in it '''
        # (fits counts the games half there on the left)
        if index < self.first:
            self.first = index
        while self.first < index and not self.fits(index):
            self.first += 1

    def before(self):
        ''' How many games before the row are shown half there (on its left) '''
        return min(2, self.first)

    def fits(self, index):
        x = self.row_left + self.before() * (self.size + self.gap)
        for number in range(self.first, index + 1):
            width = self.big if number == index else self.size
            if x + width > self.limit:
                return False
            x += width + self.gap
        return True

    def max_offset(self):
        return 0

    # ----------------------------------------------------------------------------- the game
    def preset(self, index):
        ''' The settings of a numbered favorite (the game starts at once), None : the screen of the options '''
        if self.category != 'favoris':
            return None
        options = self.screen.favorite_entry_options(self.entries[index], self.favorites)
        return options or None

    def rule_lines(self, game):
        ''' The lines of its rule (its description before the options) '''
        description = self.screen.get_description(game)
        if isinstance(description, list):
            description = '\n'.join(str(part) for part in description)
        description = str(description).split('-----')[0]
        # The lines cut in the middle of a sentence (the width of the old screen) put together again : the
        # rule is cut again at the width of its place
        lines = []
        for line in (line.strip() for line in description.splitlines()):
            if not line:
                continue
            if lines and not lines[-1].endswith(('.', '!', '?', ':')) \
                    and not re.match(r'^([-•*–]|\d+[.)/])', line):
                lines[-1] += ' ' + line
            else:
                lines.append(line)
        return lines

    def steps_of(self, index):
        return cparcours.steps(self.screen, 2, self.players, favorite=bool(self.preset(index)), category=self.category)

    def screen_key(self, index):
        entry = self.entries[index]
        game, _ = self.screen.favorite_entry(entry)
        return ('journey', 'game', self.places.key, self.colours['key'], self.category, entry, self.players, self.room,
                self.screen.defaultfontpath,
                cparcours.source_of(self.screen, game, self.settings['decor'], on='games'), repr(self.preset(index)), repr(self.steps_of(index)),
                self.playable(game), self.screen.lang.translate('game-rule'), repr(self.part), tuple(self.elements['head']),
                tuple(self.elements['rule']))

    def game_screen(self, index):
        ''' The screen of a game without the row : kept (what was begun while waiting finished) '''
        key = self.screen_key(index)
        drawn = key in cparcours.DRAWN
        started = time.perf_counter()
        surface = cparcours.made(self.screen, key, lambda: self.draw_game(index))
        if not drawn:
            cparcours.took(self.screen, f'game {self.entries[index]}', started)
        return surface

    def draw_game(self, index):
        ''' The screen of a game drawn : a generator, in pieces (see cparcours.advance) '''
        screen = self.screen
        translate = screen.lang.translate
        places, colours = self.places, self.colours
        px = places.px
        target = screen.screen
        entry = self.entries[index]
        game, slot = screen.favorite_entry(entry)
        preset = self.preset(index)
        decor = yield from cparcours.decor_work(screen, cparcours.source_of(screen, game, self.settings['decor'], on='games'), colours, places)
        target.blit(decor, (0, 0))
        yield
        cparcours.draw_steps(screen, colours, places, self.steps_of(index))
        yield
        ok = self.playable(game)
        # The block of the game at its place, its sizes as its height (hp : its pixels)
        head = self.elements['head']
        share = head.height / max(1, px(self.HEAD))

        def hp(value):
            return max(1, int(round(px(value) * share)))
        x0, right = head.x, head.right
        # Its logo, its name (the number of its favorite)
        logo_path = cparcours.image_file(screen, f"logos_menu/{game.replace(' ', '_')}")
        logo = cparcours.fitted_image(logo_path, hp(170)) if logo_path else None
        if logo is not None:
            target.blit(logo, logo.get_rect(center=(x0 + hp(85), head.y + hp(10) + hp(85))))
        name_x = x0 + hp(190)
        name = fitted(screen, self.name_of(game), hp(130) if places.portrait else hp(150), max(8, right - name_x - hp(80)),
                      colours['title'])
        # (a font with long letters under the line, the g of High Score : raised, else under the chip)
        chip_y = head.y + hp(180)
        # (the same place for all the names)
        letters = font(screen, hp(130) if places.portrait else hp(150)).render('g', True, (255, 255, 255))
        low_part = letters.get_bounding_rect().bottom * name.get_height() / max(1, letters.get_height())
        raised = max(0, int(head.y + low_part + hp(8) - chip_y))
        target.blit(name, (name_x, head.y - raised))
        if slot and slot.startswith('fav'):
            centre = (name_x + name.get_width() + hp(44), head.y + name.get_height() // 2)
            cshapes.circle(target, colours['favorite'], centre, hp(30))
            number = font(screen, hp(40)).render(slot[3:], True, cparcours.INK)
            target.blit(number, number.get_rect(center=centre))
        # Playable with these players, how many play it
        text = self.playable_text(ok)
        label = font(screen, hp(30)).render(text, True, (255, 255, 255))
        chip = pygame.Rect(name_x + hp(6), chip_y, label.get_width() + hp(44), hp(48))
        cshapes.rect(target, colours['ok'] if ok else colours['ko'], chip, border_radius=chip.height // 2)
        target.blit(label, label.get_rect(center=chip.center))
        low, high, pairs = self.limits_of(game)
        if high:
            players = translate('game-players-range').replace('{low}', str(low)).replace('{high}', str(high))
            if pairs:
                players += f" {translate('game-players-pairs')}"
            line = fitted(screen, players, hp(30), max(8, right - chip.right - hp(20)), colours['muted'])
            target.blit(line, line.get_rect(midleft=(chip.right + hp(20), chip.centery)))
        # Its rule (a favorite : its settings) at its place
        if cparcours.is_hidden(self.part, 'rule'):
            return None
        rule = self.elements['rule']
        x0, right = rule.x, rule.right
        y = rule.y
        bottom = rule.bottom
        if preset is not None:
            head = font(screen, px(26)).render(translate('favorite-options-title').upper(), True, colours['favorite'])
            target.blit(head, (x0, y))
            y += head.get_height() + px(10)
            size = px(40) if places.portrait else px(38)
            for text in screen.favorite_options_lines(game, preset):
                if y + size > bottom - px(50):
                    break
                line = fitted(screen, text, size, right - x0, colours['text'])
                target.blit(line, (x0, y))
                y += int(size * 1.3)
            note = fitted(screen, translate('journey-favorite-direct'), px(30), right - x0, colours['muted'])
            target.blit(note, (x0, y + px(20)))
            return None
        head = font(screen, px(26)).render(translate('game-rule').upper(), True, colours['accent'])
        target.blit(head, (x0, y))
        y += head.get_height() + px(8)
        yield
        self.draw_rule(game, x0, y, right, bottom)
        return None

    def draw_rule(self, game, left, top, right, bottom):
        '''
        The rule whole, in columns (two lying, one standing) : its letters smaller as long as it does not
        hold (measured, drawn once)
        '''
        screen = self.screen
        places, colours = self.places, self.colours
        px = places.px
        columns = 1 if places.portrait else 2
        gap = px(40)
        width = (right - left - (columns - 1) * gap) // columns
        paragraphs = self.rule_lines(game)
        size = px(32)
        smallest = px(18)
        while True:
            face = font(screen, size)
            step = int(size * 1.18)
            rows = [row for line in paragraphs for row in self.cut(face, line, width)]
            per_column = max(1, (bottom - top) // step)
            if len(rows) <= per_column * columns or size <= smallest:
                break
            size = max(smallest, size - max(1, px(2)))
        rows = rows[:per_column * columns]
        for number, row in enumerate(rows):
            column, line = divmod(number, per_column)
            surface = face.render(row, True, colours['text'])
            screen.screen.blit(surface, (left + column * (width + gap), top + line * step))

    @staticmethod
    def cut(face, text, width):
        ''' A paragraph cut in lines within width (measured, not drawn) '''
        lines, current = [], ''
        for word in str(text).split():
            attempt = f'{current} {word}'.strip()
            if not current or face.size(attempt)[0] <= width:
                current = attempt
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    # ----------------------------------------------------------------------------- the row
    def tile(self, index, side, kind):
        ''' A tile made apart (kind : 'normal', 'chosen') : kept '''
        screen = self.screen
        entry = self.entries[index]
        game, slot = screen.favorite_entry(entry)
        playable = self.playable(game)
        colours = self.colours
        key = ('journey-tile', entry, side, kind, playable, colours['key'], self.category, game in self.favorites)

        def make():
            surface = pygame.Surface((side, side), 0, 32)
            clear = colours['tile-clear'] and kind != 'chosen'
            # (no tile : the soft edges of the logo blend with the colour of the decor, not a bright one)
            empty = tuple(part ^ 1 for part in colours['veil']) if clear else KEY
            surface.fill(empty)
            background = colours['tile-selected'] if kind == 'chosen' else colours['tile']
            if not clear:
                pygame.draw.rect(surface, background, surface.get_rect(), border_radius=int(side * (0.15 if kind == 'chosen' else 0.147)))
            path = cparcours.image_file(screen, f"logos_menu/{game.replace(' ', '_')}")
            logo_side = int(side * (0.96 if clear else 0.86 if colours['tile-clear'] else 0.76))
            logo = (cparcours.fitted_image(path, logo_side) if playable else cparcours.greyed(path, logo_side)) if path else None
            if logo is not None:
                surface.blit(logo, logo.get_rect(center=(side // 2, side // 2 if colours['tile-clear'] else int(side * 0.08) + logo_side // 2)))
            with cparcours.drawing_on(screen, surface):
                corner = (int(side * 0.17), int(side * 0.17))
                if slot and slot.startswith('fav'):
                    pygame.draw.circle(surface, colours['favorite'], corner, int(side * 0.12))
                    number = font(screen, int(side * 0.17)).render(slot[3:], True, cparcours.INK)
                    surface.blit(number, number.get_rect(center=corner))
                elif self.category == 'favoris' or game in self.favorites:
                    cparcours.star(screen, corner, int(side * 0.1), colours['favorite'])
            surface = surface.convert()
            surface.set_colorkey(empty, pygame.RLEACCEL)
            return surface
        return cparcours.remembered(TILES, key, make, 160)

    def draw_row(self, selected):
        '''
        The games at the bottom : the chosen one glowing, those around as tiles ; on each side the ones out
        of the row half there (the closest see-through, the next one paler)
        '''
        screen = self.screen
        places, colours = self.places, self.colours
        px = places.px
        y = self.row_y
        self.ghosts = []

        def ghost(number, x, alpha):
            tile = self.tile(number, self.size, 'normal')
            tile.set_alpha(alpha)
            screen.screen.blit(tile, (x, y))
            tile.set_alpha(None)
            self.ghosts.append((number, pygame.Rect(x, y, self.size, self.size)))

        x = self.row_left
        # Before the row (on the left)
        for number, alpha in ((self.first - 2, 50), (self.first - 1, 120))[2 - self.before():]:
            ghost(number, x, alpha)
            x += self.size + self.gap
        self.tiles = []
        index = self.first
        while index < len(self.entries):
            chosen = index == selected and self.focus == 'list'
            side = self.big if index == selected else self.size
            if x + side > self.limit:
                break
            rect = pygame.Rect(x, y - (side - self.size), side, side)
            if chosen:
                cparcours.glow(screen, rect, colours['accent'], colours['dark'], spread=px(26), strength=110, radius=px(26))
            screen.screen.blit(self.tile(index, side, 'chosen' if index == selected else 'normal'), rect.topleft)
            if index == selected:
                name = fitted(screen, self.label_of(self.entries[index]), px(30), side + 2 * self.gap + self.size, colours['text'])
                screen.screen.blit(name, name.get_rect(midtop=(rect.centerx, y + self.size + px(12))))
            self.tiles.append((index, rect))
            x += side + self.gap
            index += 1
        # After the row (on the right, the last cut by the edge)
        for number, alpha in ((index, 120), (index + 1, 50)):
            if number >= len(self.entries):
                break
            ghost(number, x, alpha)
            x += self.size + self.gap

    # ----------------------------------------------------------------------------- the screen
    def draw(self, selected, update=True):
        screen = self.screen
        places, colours = self.places, self.colours
        if not self.entries:
            screen.screen.blit(cparcours.decor(screen, ('none', None), colours, places), (0, 0))
        else:
            self.shown = self.game_screen(selected)
            screen.screen.blit(self.shown, (0, 0))
            self.touch = self.touch_of(selected)
            self.draw_row(selected)
        primary = 'launch-game' if self.entries and self.preset(selected) is not None else 'choose-game'
        self.draw_buttons(primary)
        if update:
            screen.update_screen()

    def draw_fast(self, selected):
        ''' The row over the game shown before (keys coming fast : its screen made when they stop) '''
        screen = self.screen
        screen.screen.blit(self.shown, (0, 0))
        self.draw_row(selected)
        primary = 'launch-game' if self.preset(selected) is not None else 'choose-game'
        self.draw_buttons(primary)
        screen.update_screen()

    def draw_buttons(self, primary):
        ''' Retour and Choisir ce jeu (Lancer la partie : a favorite with its settings), with their look '''
        screen = self.screen
        translate = screen.lang.translate
        places, colours = self.places, self.colours
        self.rects['back'] = cparcours.look_button(screen, colours, places, self.elements['back'], translate('back'), self.part,
                                                   'back', 'games', focus=self.focus == 'back')
        self.rects['choose'] = cparcours.look_button(screen, colours, places, self.elements['choose'], translate(primary),
                                                     self.part, 'choose', 'games', primary=True, focus=self.focus == 'choose')

    def touch_of(self, selected):
        ''' The steps which can be touched (the same for every game) '''
        if not self.touch and self.places.column is not None:
            saved = self.screen.screen.copy()
            self.touch = cparcours.draw_steps(self.screen, self.colours, self.places, self.steps_of(selected))
            self.screen.screen.blit(saved, (0, 0))
        return self.touch

    def prepare(self, selected):
        '''
        The screens of the games around the chosen one drawn while waiting (not shown), piece by piece :
        seen at once at the next key. Stopped as soon as something comes (taken up again after)
        '''
        if not self.entries:
            return
        for index in (selected, selected + 1, selected - 1):
            if 0 <= index < len(self.entries):
                if not cparcours.advance(self.screen, self.screen_key(index), lambda index=index: self.draw_game(index)):
                    return
        # The tiles of the row of the neighbours (the animated background goes on meanwhile)
        for index in range(max(0, self.first - 2), min(len(self.entries), self.first + 14)):
            if cparcours.pressed(self.screen):
                return
            for side, state in ((self.size, 'normal'), (self.big, 'chosen')):
                self.tile(index, side, state)
                cparcours.animate(self.screen)
        # Then the screen of the options of the game chosen (not a favorite with its settings : no options)
        game = self.screen.favorite_entry(self.entries[selected])[0]
        if self.playable(game) and self.preset(selected) is None and not cparcours.pressed(self.screen):
            from include import cparcoursoptions    # pylint: disable=import-outside-toplevel
            cparcoursoptions.warm(self.screen, game.replace(' ', '_'), self.players)

    def warm(self, selected):
        ''' Made while Type de jeu waits : the screen of the game chosen first, its tiles, its neighbours '''
        if not self.entries:
            return
        self.layout()
        self.show(selected)
        self.prepare(selected)

    # ----------------------------------------------------------------------------- the keys
    def cycle(self, selected, direction):
        '''
        One further in the order of the screen, round : Retour, the games, Choisir ce jeu (a knob, a wheel,
        ← → alone go through it all)
        '''
        order = ['back'] + list(range(len(self.entries))) + ['choose']
        here = selected if self.focus == 'list' else self.focus
        there = order[(order.index(here) + direction) % len(order)]
        if getattr(self, 'rapid', False) and (there in ('back', 'choose') or self.focus != 'list'):
            # (a key held : it stops at the first and the last game, on a button)
            return selected
        if there in ('back', 'choose'):
            self.focus = there
            return selected
        self.focus = 'list'
        return there

    def move(self, selected, key):
        if key in LEFT_KEYS + RIGHT_KEYS:
            return self.cycle(selected, 1 if key in RIGHT_KEYS else -1)
        if self.focus != 'list':
            if key in UP_KEYS:
                self.focus = 'list'
        elif key in DOWN_KEYS:
            self.focus = 'choose'
        return selected

    def slide_row(self, start, selected):
        '''
        The row pressed at start : it follows the finger (the mouse) until it is lifted. The game chosen then
        (the same while it is still in the row), None : a touch, nothing moved
        '''
        first, chosen = self.first, [selected]
        self.first = 0
        self.show(len(self.entries) - 1)
        last, self.first = self.first, first

        def scroll(delta):
            before = self.first
            self.first = max(0, min(last, self.first + delta))
            if self.first == before:
                return
            chosen[0] = max(chosen[0], self.first)
            while chosen[0] > self.first and not self.fits(chosen[0]):
                chosen[0] -= 1
            self.focus = 'list'
            self.draw_fast(chosen[0])
        return chosen[0] if slide(self.screen, start, self.size + self.gap, scroll, across=True) else None

    def result(self, selected):
        chosen = super().result(selected)
        if chosen is not None:
            cparcours.reached(self.screen, 2, self.screen.favorite_entry(self.entries[selected])[0], 'game')
        return chosen

    def run(self, selected_game=None):
        with cparcours.repeating():
            return self.loop(selected_game)

    def loop(self, selected_game=None):
        screen = self.screen
        screen.dmd.send_text(screen.lang.translate('dmd-game-choice'), tempo=1)
        selected = 0
        if selected_game is not None:
            selected = next((index for index, entry in enumerate(self.entries) if entry == selected_game
                             or screen.favorite_entry(entry)[0] == selected_game), 0)
        self.layout()
        if self.entries:
            self.show(selected)
            self.send_name(selected)
        self.rapid = False
        moved_at = 0
        unnamed = False
        while True:
            # (a key held : the name sent to the DMD when it stops, not at each game : no flashing DMD)
            waiting = RAPID_WAIT if unnamed else 0
            # Keys coming faster than they are drawn (a key held) : only the last one drawn ; keys coming fast
            # (held : 14 a second) : the row moves over the game shown, the game chosen shown when they stop
            if not cparcours.pressed(self.screen):
                if self.rapid and self.entries and self.screen_key(selected) not in cparcours.DRAWN \
                        and getattr(self, 'shown', None) is not None:
                    self.draw_fast(selected)
                    waiting = RAPID_WAIT
                else:
                    self.draw(selected)
                    self.prepare(selected)
            key = screen.rpi.listen_inputs(INPUTS[0], INPUTS[1], events=[(screen.wait_event_time, 'EVENT', 'wait')],
                                           timeout=waiting)
            if key is False:
                # (no key since : the game chosen shown whole, its name on the DMD)
                self.rapid = False
                if unnamed:
                    unnamed = False
                    if self.focus == 'list':
                        self.send_name(selected)
                continue
            now = time.perf_counter()
            self.rapid, moved_at = now - moved_at < RAPID, now
            if key == 'resize':
                self.layout()
                self.touch = {}
                if self.entries:
                    self.show(selected)
                continue
            if key in ('wheel-up', 'wheel-down') and self.entries:
                key = RIGHT_KEYS[0] if key == 'wheel-down' else LEFT_KEYS[0]
            if isinstance(key, tuple):
                step = next((step for step, rect in self.touch.items() if rect.collidepoint(key)), None)
                if step is not None:
                    screen.journey_jump = step
                    return 'escape'
                hit = next((index for index, rect in self.tiles + self.ghosts if rect.collidepoint(key)), None)
                if self.tiles and key[0] >= self.row_left and self.row_y - (self.big - self.size) <= key[1] < self.row_y + self.size + self.places.px(50):
                    # The row pressed : slid (the games follow the finger), or touched
                    slid = self.slide_row(key, selected)
                    if slid is not None:
                        if slid != selected:
                            selected = slid
                            self.send_name(selected)
                        continue
                if hit is not None:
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
                    if self.focus == 'list' and self.rapid:
                        unnamed = True
                    elif self.focus == 'list':
                        unnamed = False
                        self.send_name(selected)
                    else:
                        unnamed = False
                        screen.dmd.send_text(screen.lang.translate('back' if self.focus == 'back' else 'choose-game'))
                continue
            if key in ENTER_KEYS + ['space']:
                if self.focus == 'back':
                    return 'escape'
                if self.entries:
                    chosen = self.result(selected)
                    if chosen is not None:
                        return chosen


def warm(screen, category):
    '''
    Choix du jeu of category made while Type de jeu waits (its screen seen at once when chosen) : with what
    the main loop gave (journey_context), as game_menu will show it
    '''
    given = cparcours.context(screen)
    if 'favorites' not in given or cparcours.pressed(screen):
        return
    favorites = given['favorites']
    games_list = screen.favorite_entries(favorites) if category == 'favoris' else screen.get_games_list(category)
    # (as the main loop : the game chosen before, else the preferred one of the category)
    chosen = given.get('selected')
    if chosen is None:
        chosen = (given.get('preferred') or {}).get(category)
        chosen = chosen.replace('_', ' ') if chosen else None
    games, selected = screen.ordered_games(category, games_list, favorites, chosen)
    if not games:
        return
    JourneyGameChoice(screen, category, games, favorites, given.get('players') or 0).warm(selected - 1)
