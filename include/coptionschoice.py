'''
Options du jeu (layout cards of the menu options, see menus/defaults.yaml) : the game at the top, its
options in columns (a switch, or ◀ value ▶) that scroll, the explanation of the option chosen with the
rule of the game and its QR code, and the buttons Retour, Garder ces réglages, Ajouter aux favoris and
Lancer la partie (a favorite changed : Retour and Enregistrer). Returns what options_menu returned : the
options, or 'escape'
'''
import os
import re
import unicodedata

import pygame
from include import cshapes

from include import cchoice, cimposed
from include.cchoice import font, fitted, wrapped, rounded, mix, colours
from include.cgamechoice import (ENTER_KEYS, ESCAPE_KEYS, UP_KEYS, DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, INPUTS, orientation,
                                 menu_look, setting, places, look_button, more_below, scrollbar, clamp, game_texts, keep, recall)

MINUS_KEYS = ['-', 'BTN_MINUS', 'minus', 'S13']
PLUS_KEYS = ['+', 'BTN_PLUS', 'add', 'plus', 'S10']
SAVE_KEYS = ['save', 'S2']

# Places of the elements (parts of the screen), landscape and portrait (those moved in Modifier les
# écrans over them). 'title' : the game at the top, 'list' : the options, 'details' : the explanation
OPTION_PLACES = {
    'landscape': {'title': (0.036, 0.191, 0.61, 0.087), 'list': (0.036, 0.294, 0.61, 0.577),
                  'details': (0.661, 0.191, 0.303, 0.69),
                  'back': (0.036, 0.903, 0.12, 0.065), 'keep': (0.177, 0.903, 0.24, 0.065),
                  'favorite': (0.438, 0.903, 0.24, 0.065), 'launch': (0.724, 0.903, 0.24, 0.065)},
    'portrait': {'title': (0.037, 0.107, 0.926, 0.05), 'list': (0.037, 0.165, 0.926, 0.368),
                 'details': (0.037, 0.542, 0.926, 0.338),
                 'keep': (0.037, 0.896, 0.454, 0.036), 'favorite': (0.509, 0.896, 0.454, 0.036),
                 'back': (0.037, 0.948, 0.315, 0.036), 'launch': (0.389, 0.948, 0.574, 0.036)},
}
# Without the explanation : the list and the title over its place too
WIDE = {'landscape': {'title': (0.036, 0.191, 0.927, 0.087), 'list': (0.036, 0.294, 0.927, 0.577)},
        'portrait': {'title': (0.037, 0.107, 0.926, 0.05), 'list': (0.037, 0.165, 0.926, 0.715)}}
COLUMNS = {'landscape': 2, 'portrait': 1}
# The limits of the options given as numbers (as always : include/cscreen.py options_menu)
NUMBER_LIMITS = {'max_round': (1, 99), 'Time': (500, 10000), 'startingat': (181, 10000), 'nb_segment': (1, 5),
                 'rouge': (6, 14)}
NUMBER_STEP = {'Time': 100}
GRIDS = [['4x4', '4x4'], ['6x6', '6x6'], ['8x8', '8x8']]


def plain(text):
    ''' A text to compare : lower case, letters and digits only, without accents '''
    text = unicodedata.normalize('NFKD', str(text)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', text.lower())


def described_options(description):
    '''
    The options the description of a game explains (its lines « - Name : what it does », maybe on
    several lines) : [(name, text)]
    '''
    if isinstance(description, list):
        description = '\n'.join(str(part) for part in description)
    found = []
    for line in str(description).splitlines():
        stripped = line.strip()
        if stripped.startswith('- ') and ':' in stripped:
            name, text = stripped[2:].split(':', 1)
            found.append([name.strip(), text.strip()])
        elif stripped and found and found[-1] is not None:
            # (its next lines, until an empty one)
            found[-1][1] = f'{found[-1][1]} {stripped}'.strip()
        elif not stripped and found:
            found.append(None)
    return [item for item in found if item]


class OptionsChoice:
    '''
    The screen Options du jeu
    '''
    # The wheel of a mouse : the list scrolled (the journey : the choice moved, see cparcoursoptions)
    WHEEL_MOVES = False
    # The text of the button which adds the game to the favorites
    ADD_FAVORITE = 'add-favorite'

    def __init__(self, screen, game_options, game, players, favorite=False):
        self.screen = screen
        self.options = game_options
        self.game = game
        self.players = players
        self.favorite = favorite
        self.menu = menu_look(screen, 'options')
        self.offset = 0
        self.focus = 'list'
        self.selected = 0
        self.rects = {}
        self.pristine = None
        self.qr_image = None
        self.helps = None
        # The editor (include/cchoiceeditor.py) : the places it is moving, over those of the files
        self.forced = None
        # Its example (the button of the favorites : the one which adds) ; the favorites saved, once read
        self.example = False
        self.saved_favorites = None
        try:
            themes = [os.path.basename(entry.path) for entry in os.scandir(screen.config.themes_dir) if entry.is_dir()]
        except Exception:    # pylint: disable=broad-except
            themes = []
        self.themes = themes + ['default']
        self.teaming = players % 2 == 0

    # ----------------------------------------------------------------------------- the options
    def shown(self):
        ''' The names of the options shown (as always : the teams with an even number of players...) '''
        names = []
        for name in self.options:
            if name.endswith(('Teaming', 'optionteamscore', 'optionhandicap')) and not self.teaming:
                continue
            if self.screen.option_hidden(self.game, name, self.options):
                continue
            names.append(name)
        return names

    def label(self, name):
        if name == 'theme':
            return self.screen.lang.translate('colorset')
        return self.screen.translate_option(self.game, name)

    def locked(self, name):
        ''' Imposed by the match of a tournament chosen : not changed '''
        return cimposed.is_locked(self.screen, name)

    def kind(self, name):
        ''' 'switch', 'list' (its values), 'number' or 'text' '''
        value = self.options[name]
        if isinstance(value, bool):
            return 'switch'
        if name in ('theme', 'xgrille') or self.screen.option_choices(self.game, name):
            return 'list'
        try:
            int(str(value))
            return 'number'
        except ValueError:
            return 'text'

    def values(self, name):
        ''' [(value, text)] of an option with a list '''
        if name == 'theme':
            return [(theme, theme) for theme in self.themes]
        if name == 'xgrille':
            return [tuple(grid) for grid in GRIDS]
        return [tuple(choice) for choice in self.screen.option_choices(self.game, name) or []]

    def value_text(self, name):
        translate = self.screen.lang.translate
        value = self.options[name]
        kind = self.kind(name)
        if kind == 'switch':
            return translate('yes' if value else 'no')
        if kind == 'list':
            return translate(dict(self.values(name)).get(value, value)) if name != 'theme' else str(value)
        return str(value)

    def limits(self, name):
        return NUMBER_LIMITS.get(name, (0, 500))

    def step(self, name, direction):
        ''' ◀ or ▶ : the value before or after (a switch : the other one) '''
        if self.locked(name):
            cimposed.refuse(self.screen)
            self.pristine = None
            return
        kind = self.kind(name)
        if kind == 'switch':
            self.options[name] = not self.options[name]
        elif kind == 'list':
            values = [value for value, _ in self.values(name)]
            if not values:
                return
            try:
                index = values.index(self.options[name])
            except ValueError:
                index = -direction if direction > 0 else 0
            self.options[name] = values[(index + direction) % len(values)]
        elif kind == 'number':
            low, high = self.limits(name)
            value = int(str(self.options[name])) + direction * NUMBER_STEP.get(name, 1)
            self.options[name] = clamp(value, low, high)

    def change(self, name):
        ''' Validated : a switch changes, a list opens, a number is typed (as always) '''
        screen = self.screen
        if self.locked(name):
            cimposed.refuse(screen)
            self.pristine = None
            return
        kind = self.kind(name)
        if kind == 'switch':
            self.options[name] = not self.options[name]
            return
        if kind == 'list':
            chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, [list(value) for value in self.values(name)],
                                     navigate=self.options[name])
        else:
            low, high = self.limits(name)
            chosen = screen.input_value_item('number', '', low, high, text=self.label(name), knob_start=self.options.get(name))
        if chosen != 'escape':
            self.options[name] = chosen
        self.pristine = None

    # ----------------------------------------------------------------------------- the texts
    def help_of(self, name):
        '''
        What an option does : Help-<game>-<option> (or Help-<option>) of the language files, else the line
        of the description of the game which names it
        '''
        translate = self.screen.lang.translate
        game = self.game.replace(' ', '_')
        for key in (f'Help-{game}-{name}', f'Help-{name}'):
            text = translate(key)
            if text != key:
                return text
        if self.helps is None:
            self.helps = described_options(self.screen.get_description(self.game))
        wanted = plain(self.label(name))
        if not wanted:
            return None
        for described, text in self.helps:
            own = plain(re.sub(r'\(.*?\)', '', described))
            if own and (own in wanted or wanted in own):
                return text
        return None

    def advice_of(self, name):
        translate = self.screen.lang.translate
        game = self.game.replace(' ', '_')
        for key in (f'Advice-{game}-{name}', f'Advice-{name}'):
            text = translate(key)
            if text != key:
                return text
        return None

    def values_text(self, name):
        translate = self.screen.lang.translate
        kind = self.kind(name)
        if kind == 'switch':
            return translate('option-values-yesno')
        if kind == 'list':
            texts = [str(text) if name == 'theme' else translate(text) for _, text in self.values(name)]
            if len(texts) > 6:
                texts = texts[:5] + ['…']
            if len(texts) > 1:
                return ', '.join(texts[:-1]) + translate('option-values-or') + texts[-1]
            return ''.join(texts)
        if kind == 'number':
            low, high = self.limits(name)
            return translate('option-values-range').replace('{low}', str(low)).replace('{high}', str(high))
        return None

    # ----------------------------------------------------------------------------- the layout
    def buttons(self):
        ''' The buttons of the bottom, from the left : (name, text) '''
        if self.favorite:
            return [('back', 'back'), ('launch', 'favorite-save')]
        if getattr(self.screen, 'locked_options', None):
            # The options of a tournament : neither those of the borne nor a favorite
            return [('back', 'back'), ('launch', 'launch-game')]
        return [('back', 'back'), ('keep', 'keep-settings'),
                ('favorite', 'remove-favorite' if self.is_favorite() else self.ADD_FAVORITE), ('launch', 'launch-game')]

    def layout(self):
        screen = self.screen
        kind = orientation(screen)
        hidden = set(self.menu.get('hidden') or [])
        self.details = bool(setting(self.menu, 'details', kind, True)) and 'details' not in hidden
        defaults = {kind: dict(OPTION_PLACES[kind])}
        if not self.details:
            defaults[kind].update(WIDE[kind])
        self.rects = places(screen, self.menu, defaults)
        if self.forced:
            self.rects.update(self.forced)
        if not self.details:
            self.rects.pop('details', None)
        if 'title' in hidden:
            self.rects.pop('title', None)
        if self.favorite:
            # Retour and Enregistrer : at the places of Retour and Lancer la partie
            self.rects.pop('keep', None)
            self.rects.pop('favorite', None)
        self.columns = max(1, min(4, int(setting(self.menu, 'columns', kind, COLUMNS[kind]))))
        self.names = self.shown()
        area = self.rects['list']
        self.gap = max(4, int(min(screen.res_x, screen.res_y) * 0.0093))
        self.row_h = max(34, int(min(screen.res_x, screen.res_y) * 0.074))
        self.rows = max(1, (len(self.names) + self.columns - 1) // self.columns)
        width = (area.width - (self.columns - 1) * self.gap - int(screen.res_x * 0.01)) // self.columns
        self.row_rects = []
        for index in range(len(self.names)):
            column, row = divmod(index, self.rows)
            self.row_rects.append(pygame.Rect(area.x + column * (width + self.gap), area.y + row * (self.row_h + self.gap),
                                              width, self.row_h))
        self.total = self.rows * (self.row_h + self.gap)
        self.selected = clamp(self.selected, 0, max(0, len(self.names) - 1))
        self.qr_image = None

    def max_offset(self):
        return max(0, self.total - self.rects['list'].height)

    def show(self, index):
        if not self.row_rects:
            return
        rect = self.row_rects[index]
        area = self.rects['list']
        top, bottom = rect.y - area.y, rect.bottom - area.y + self.gap
        if top < self.offset:
            self.offset = top
        elif bottom > self.offset + area.height:
            self.offset = bottom - area.height
        self.offset = clamp(self.offset, 0, self.max_offset())

    # ----------------------------------------------------------------------------- drawing
    def background(self):
        '''
        The background, the steps, the help and the panels (the title, the explanation) : drawn once.
        Their see-through boxes cost much on a Pi 3 when drawn at each key
        '''
        screen = self.screen
        # (the colours, the font and the language in the key : a theme changed, another language)
        key = ('options', tuple(screen.screen.get_size()), screen.background, repr(colours(screen)), screen.defaultfontpath,
               screen.lang.translate('game-options-help'), screen.menu_text_look('options', 'subtitle')[0], self.favorite,
               tuple(sorted((name, tuple(rect)) for name, rect in self.rects.items())))
        if self.pristine is None or self.pristine[0] != key:
            surface = recall(key)
            if surface is not None:
                screen.screen.blit(surface, (0, 0))
                self.pristine = (key, surface)
                return
            screen.display_background()
            subtitle = screen.menu_text_look('options', 'subtitle')[0] or 'game-options-help'
            cchoice.header(screen, 'options', None, screen.lang.translate(subtitle), steps=not self.favorite)
            look = colours(screen)
            if 'title' in self.rects:
                box = self.rects['title']
                rounded(screen, box, look['card'], box.height // 3, alpha=245)
            if 'details' in self.rects:
                box = self.rects['details']
                rounded(screen, box, look['card'], screen.get_radius(box.width * 0.05), alpha=245)
            self.pristine = (key, keep(key, screen.screen.copy()))
        else:
            screen.screen.blit(self.pristine[1], (0, 0))
            recall(key)    # (in use : not forgotten for the cards drawn)

    def limits_of_game(self):
        try:
            low, high, pairs = self.screen.config.get_value('NbOfPlayersPerGame', self.game.replace(' ', '_'), False)[:3]
            return int(low), int(high), bool(pairs)
        except Exception:    # pylint: disable=broad-except
            return 0, 0, False

    def draw_title(self):
        if 'title' not in self.rects:
            return
        screen = self.screen
        translate = screen.lang.translate
        look = colours(screen)
        box = self.rects['title']
        side = int(box.height * 0.82)
        path = screen.file_class.get_full_filename(f"logos_menu/{self.game.replace(' ', '_')}", 'images')
        screen.display_image(path, box.x + box.height // 5, box.centery - side // 2, side, side, True, False, False)
        name_key = f"{self.game.replace(' ', '_')}-name"
        name = translate(name_key)
        name = self.game.replace('_', ' ') if name == name_key else name
        x = box.x + box.height // 5 + side + box.height // 4
        title = fitted(screen, name, box.height * 0.7, box.width * 0.45, look['text'])
        screen.screen.blit(title, (x, box.centery - title.get_height() // 2))
        x += title.get_width() + box.height // 2
        low, high, pairs = self.limits_of_game()
        playable = low <= self.players <= high and not (pairs and self.players % 2)
        chips = [(translate('options-count').replace('{count}', str(len(self.names))), None)]
        if not self.favorite:
            # (a favorite : its players are chosen when it is launched)
            chips.insert(0, (translate('players-chip').replace('{count}', str(self.players)), None if playable else 'menu-ko'))
        chip_h = int(box.height * 0.46)
        for text, warning in chips:
            colour = (255, 255, 255) if warning else look['text']
            label = font(screen, chip_h * 0.62).render(text, True, colour)
            chip = pygame.Rect(x, box.centery - chip_h // 2, label.get_width() + chip_h, chip_h)
            if chip.right > box.right - box.height // 4:
                break
            background = tuple(screen.colorset.get(warning) or (190, 60, 60))[:3] if warning else \
                mix(look['card'], (0, 0, 0) if cchoice.light(look['card']) else (255, 255, 255), 0.12)
            rounded(screen, chip, background, chip_h // 2)
            screen.screen.blit(label, label.get_rect(center=chip.center))
            x = chip.right + chip_h // 3

    def draw_row(self, index, selected):
        screen = self.screen
        look = colours(screen)
        name = self.names[index]
        rect = self.row_rects[index].move(0, -self.offset)
        background = look['selected'] if selected else look['card']
        radius = rect.height // 4
        rounded(screen, rect, background, radius)
        if selected:
            rounded(screen, rect, look['accent'], radius, width=max(3, rect.height // 18))
        text = look['text-selected'] if selected else look['text']
        muted = look['muted-selected'] if selected else look['muted']
        pad = int(rect.height * 0.28)
        kind = self.kind(name)
        control_w = int(min(rect.width * 0.42, rect.height * 2.9))
        control = pygame.Rect(rect.right - pad // 2 - control_w, rect.y + rect.height // 7, control_w, rect.height - 2 * (rect.height // 7))
        self.controls[index] = (kind, control)
        if kind == 'switch':
            switch = pygame.Rect(0, 0, int(control.height * 1.85), control.height)
            switch.midright = (control.right, control.centery)
            on = bool(self.options[name])
            track = tuple(screen.colorset.get('menu-ok') or (40, 170, 90))[:3] if on else \
                mix(background, (0, 0, 0) if cchoice.light(background) else (255, 255, 255), 0.2)
            rounded(screen, switch, track, switch.height // 2)
            knob = switch.height // 2 - max(2, switch.height // 10)
            cshapes.circle(screen.screen, (250, 250, 250), (switch.right - switch.height // 2 if on else switch.x + switch.height // 2,
                                                                switch.centery), knob)
            value = font(screen, rect.height * 0.42).render(self.value_text(name), True, (text if on else muted)[:3])
            screen.screen.blit(value, (switch.x - pad - value.get_width(), rect.centery - value.get_height() // 2))
            label_room = switch.x - pad * 2 - value.get_width() - (rect.x + pad)
            if self.locked(name):
                # (imposed by the tournament : a padlock before its value)
                lock_x = switch.x - pad - value.get_width() - pad
                cimposed.draw_lock(screen.screen, (lock_x, rect.centery), control.height * 0.5, muted[:3])
                label_room -= pad * 2
        else:
            rounded(screen, control, mix(background, (0, 0, 0) if cchoice.light(background) else (255, 255, 255), 0.1),
                    control.height // 2)
            arrows = kind in ('list', 'number') and not self.locked(name)
            if self.locked(name):
                # (imposed by the tournament : a padlock, no arrows)
                cimposed.draw_lock(screen.screen, (control.x + control.height * 0.5, control.centery), control.height * 0.5, muted[:3])
            size = control.height * 0.22
            if arrows:
                for direction in (-1, 1):
                    x = control.x + control.height * 0.5 if direction < 0 else control.right - control.height * 0.5
                    y = control.centery
                    points = [(x - size * direction, y - size), (x + size * direction, y), (x - size * direction, y + size)]
                    cshapes.polygon(screen.screen, text[:3], points)
            room = control.width - (2 * control.height if arrows else control.height // 2)
            value = fitted(screen, self.value_text(name), rect.height * 0.46, room, text)
            screen.screen.blit(value, value.get_rect(center=control.center))
            label_room = control.x - pad - (rect.x + pad)
        label = fitted(screen, self.label(name), rect.height * 0.46, max(40, label_room), text)
        screen.screen.blit(label, (rect.x + pad, rect.centery - label.get_height() // 2))

    def draw_list(self):
        screen = self.screen
        area = self.rects['list']
        self.controls = {}
        screen.screen.set_clip(area)
        for index, rect in enumerate(self.row_rects):
            shown = rect.move(0, -self.offset)
            if shown.bottom < area.y or shown.y > area.bottom:
                continue
            self.draw_row(index, index == self.selected and self.focus == 'list')
        screen.screen.set_clip(None)
        scrollbar(screen, area, self.offset, self.total)
        count = sum(1 for rect in self.row_rects if rect.bottom - self.offset > area.bottom)
        if count:
            more_below(screen, area, screen.lang.translate('more-options-below-one' if count == 1 else 'more-options-below').replace('{count}', str(count)))

    def qr(self, size):
        ''' The QR code of the rule (made once) '''
        screen = self.screen
        if self.qr_image is None and getattr(screen, 'qrcode', None) is not None:
            try:
                screen.qrcode.set_qrsize(size)
                screen.qrcode.set_color('black', 'white')
                screen.qrlogo = ''
                self.qr_image = screen.draw_qrcode(self.game) or False
            except Exception as error:    # pylint: disable=broad-except
                screen.logs.warning(f"QR code of {self.game} : {error}")
                self.qr_image = False
        return self.qr_image or None

    def draw_details(self):
        if 'details' not in self.rects:
            return
        # (drawn once for each option : its texts laid out took tens of ms on a Pi 3 at each key)
        box = self.rects['details']
        name = self.names[self.selected] if self.names else None
        key = ('option-card', self.pristine[0] if self.pristine else None, self.game, name)
        surface = recall(key)
        if surface is not None:
            self.screen.screen.blit(surface, box.topleft)
            return
        self.draw_explanation()
        keep(key, self.screen.screen.subsurface(box.clip(self.screen.screen.get_rect())).copy())

    def draw_explanation(self):
        screen = self.screen
        translate = screen.lang.translate
        look = colours(screen)
        box = self.rects['details']
        pad = int(min(box.width, box.height) * 0.07)
        width = box.width - 2 * pad
        size = max(14, int(min(min(screen.res_x, screen.res_y) * 0.029, box.width * 0.075)))
        y = box.y + pad // 2
        # The rule and its QR code at the bottom ; the option above
        qr_side = int(min(width * 0.32, box.height * 0.2))
        image = self.qr(qr_side)
        rule_top = box.bottom - pad // 2 - max(qr_side, int(size * 4.5))
        if self.names:
            name = self.names[self.selected]
            head = font(screen, size * 0.85).render(translate('option-heading').upper(), True, look['accent'])
            screen.screen.blit(head, (box.x + pad, y))
            y += head.get_height()
            title = fitted(screen, self.label(name), size * 2.1, width, look['text'])
            screen.screen.blit(title, (box.x + pad, y))
            y += title.get_height() + size // 3
            help_text = self.help_of(name) or translate('option-no-help')
            lines = wrapped(screen, help_text, size * 1.15, width, look['text'], lines=max(1, int((rule_top - y - size * 6) // (size * 1.25))))
            for line in lines:
                screen.screen.blit(line, (box.x + pad, y))
                y += int(line.get_height() * 0.98)
            y += size // 2
            rows = []
            values = self.values_text(name)
            if values:
                rows.append((translate('option-values').replace('{values}', values), look['text']))
            advice = self.advice_of(name)
            if advice:
                rows.append((translate('option-advice').replace('{advice}', advice), tuple(screen.colorset.get('menu-ok') or (40, 170, 90))[:3]))
            if rows and y + len(rows) * size * 1.3 + pad < rule_top:
                surfaces = [line for text, colour in rows for line in wrapped(screen, text, size, width - pad, colour, lines=2)]
                frame = pygame.Rect(box.x + pad, y, width, sum(s.get_height() for s in surfaces) + pad // 2)
                rounded(screen, frame, mix(look['card'], (0, 0, 0) if cchoice.light(look['card']) else (255, 255, 255), 0.08),
                        frame.height // 4)
                yy = frame.y + pad // 4
                for surface in surfaces:
                    screen.screen.blit(surface, (frame.x + pad // 2, yy))
                    yy += surface.get_height()
        # The rule
        rule_top = max(rule_top, y + size)
        top = rule_top - int(size * 1.6)
        pygame.draw.line(screen.screen, look['muted'], (box.x + pad, top), (box.right - pad, top), max(1, size // 12))
        head = font(screen, size * 0.85).render(translate('game-rule-full').upper(), True, look['accent'])
        screen.screen.blit(head, (box.x + pad, top + size // 3))
        y = top + size // 3 + head.get_height()
        text_w = width - (qr_side + pad // 2 if image else 0)
        rule = ' '.join(text for _, text in game_texts(screen, self.game))
        phone = font(screen, size * 0.8).render(translate('rule-on-phone'), True, look['text']) if image else None
        bottom = box.bottom - pad // 2 - (phone.get_height() + size // 3 if phone else 0)
        for line in wrapped(screen, rule, size * 0.9, text_w, look['muted'], lines=max(1, int((bottom - y) // (size * 0.95)))):
            screen.screen.blit(line, (box.x + pad, y))
            y += line.get_height()
        if image:
            side = image.get_width()
            screen.screen.blit(image, (box.right - pad - side, box.bottom - pad // 2 - image.get_height()))
            screen.screen.blit(phone, (box.x + pad, box.bottom - pad // 2 - phone.get_height()))

    def draw(self, update=True):
        screen = self.screen
        translate = screen.lang.translate
        self.background()
        self.draw_title()
        self.draw_list()
        self.draw_details()
        for name, text in self.buttons():
            if name in self.rects:
                look_button(screen, self.rects[name], translate(text), self.button_looks(self.menu, 'looks'), name,
                            self.focus == name, icon='star' if name == 'favorite' else None)
        if update:
            screen.update_screen()

    # ----------------------------------------------------------------------------- moving
    def move(self, key):
        names = [name for name, _ in self.buttons() if name in self.rects]
        if self.focus != 'list':
            index = names.index(self.focus)
            if key in LEFT_KEYS:
                self.focus = names[max(0, index - 1)]
            elif key in RIGHT_KEYS:
                self.focus = names[min(len(names) - 1, index + 1)]
            elif key in UP_KEYS and self.names:
                self.focus = 'list'
            return
        if not self.names:
            self.focus = names[-1]
            return
        column, row = divmod(self.selected, self.rows)
        if key in UP_KEYS:
            if row > 0:
                self.selected -= 1
        elif key in DOWN_KEYS:
            if row < self.rows - 1 and self.selected + 1 < len(self.names):
                self.selected += 1
            else:
                self.focus = names[-1]
        elif key in LEFT_KEYS:
            if column > 0:
                self.selected -= self.rows
        elif key in RIGHT_KEYS:
            if self.selected + self.rows < len(self.names):
                self.selected += self.rows
            elif column < (len(self.names) - 1) // self.rows:
                self.selected = len(self.names) - 1

    def step_touched(self, key):    # pylint: disable=unused-argument
        ''' The step of the journey touched (see include/cparcoursoptions.py) : none here '''
        return None

    def keep(self):
        screen = self.screen
        screen.config.set_game_config(self.game, self.options)
        screen.config.write_file()
        screen.message(['options-saved'], 1500, screen.colorset['menu-text-black'], 'middle', 'big')
        self.pristine = None

    def same_favorite(self, entry):
        '''
        A favorite which is this game with these settings ; one without settings (chosen at its launch) : too
        '''
        if entry.get('game') != self.game.replace(' ', '_'):
            return False
        return all(str(self.options.get(key)) == str(value) for key, value in (entry.get('options') or {}).items())

    def favorites_saved(self):
        ''' The favorites without number (the file read once, then after each change) '''
        if self.saved_favorites is None:
            try:
                # (none saved yet : the favorite games of raspydarts.cfg)
                games = self.screen.config.get_value('Favorites', 'games', False) or ''
                self.saved_favorites = list(self.screen.favorites().unnumbered(games) or [])
            except Exception as error:    # pylint: disable=broad-except
                self.screen.logs.warning(f"Options : favorites not read ({error})")
                self.saved_favorites = []
        return self.saved_favorites

    def is_favorite(self):
        ''' The game with the settings shown is in the favorites : the button takes it off (else adds it) '''
        return not self.example and any(self.same_favorite(entry) for entry in self.favorites_saved())

    def button_looks(self, given, key):
        '''
        The settings given (the menu, the part of the journey) with the looks of the buttons (key) : a name chosen for
        the button of the favorites is the one which adds, not the one which takes off
        '''
        look = (given.get(key) or {}).get('favorite') if isinstance(given.get(key), dict) else None
        if not isinstance(look, dict) or 'text' not in look or not self.is_favorite():
            return given
        looks = dict(given[key], favorite={name: value for name, value in look.items() if name != 'text'})
        return dict(given, **{key: looks})

    def toggle_favorite(self):
        ''' The game with these settings added to the favorites, or taken off them if it is there '''
        screen = self.screen
        self.saved_favorites = None
        before = self.favorites_saved()
        if self.is_favorite():
            wanted, text = [entry for entry in before if not self.same_favorite(entry)], 'options-favorite-removed'
        else:
            wanted, text = before + [{'game': self.game.replace(' ', '_'), 'options': dict(self.options)}], 'favorite-added'
        # (not written : the ones before given back, the message said)
        self.saved_favorites = screen.save_unnumbered(wanted)
        if self.saved_favorites is wanted:
            screen.message([screen.lang.translate(text)], 1500, screen.colorset['menu-text-black'], 'middle', 'big')
        self.pristine = None

    def finish(self, result):
        self.screen.qrlogo = ''
        if result != 'escape':
            self.screen.game_options = self.options
        return result

    def press(self, name):
        ''' A button of the bottom : the result, or None (the screen stays) '''
        if name == 'back':
            return 'escape'
        if name == 'keep':
            self.keep()
        elif name == 'favorite':
            self.toggle_favorite()
        elif name == 'launch':
            return self.options
        return None

    def run(self):
        screen = self.screen
        screen.logs.debug("Waiting for game options")
        screen.dmd.send_text(screen.lang.translate('game-options'), tempo=1)
        screen.dmd.send_text(self.game.upper().replace('_', ' '))
        self.layout()
        # Lancer la partie selected first (as Continuer always was)
        self.focus = 'launch'
        while True:
            names = self.shown()
            if names != self.names:
                # An option changed shows or hides others
                current = self.names[self.selected] if self.names else None
                self.layout()
                if current in self.names:
                    self.selected = self.names.index(current)
            self.draw()
            key = screen.rpi.listen_inputs(INPUTS[0], INPUTS[1] + ['return', 'EXTRABUTTON', 'BTN_NEXTPLAYER'],
                                           events=[(screen.wait_event_time, 'EVENT', 'wait')])
            if key == 'resize':
                self.pristine = None
                self.layout()
                continue
            if isinstance(key, str) and key.startswith('drag:'):
                self.offset = clamp(self.offset - int(key[5:]), 0, self.max_offset())
                continue
            if key in ('wheel-up', 'wheel-down') and self.WHEEL_MOVES:
                # (the journey : a wheel goes through the screen as ← →)
                key = RIGHT_KEYS[0] if key == 'wheel-down' else LEFT_KEYS[0]
            if key in ('wheel-up', 'wheel-down'):
                step = self.row_h + self.gap
                self.offset = clamp(self.offset + (step if key == 'wheel-down' else -step), 0, self.max_offset())
                continue
            if isinstance(key, tuple):
                step = self.step_touched(key)
                if step is not None:
                    # A step of the journey touched (include/cparcoursoptions.py) : back to it
                    screen.journey_jump = step
                    return self.finish('escape')
                if self.rects['list'].collidepoint(key):
                    hit = next((index for index, rect in enumerate(self.row_rects) if rect.move(0, -self.offset).collidepoint(key)), None)
                    if hit is None:
                        continue
                    self.selected, self.focus = hit, 'list'
                    self.show(hit)
                    name = self.names[hit]
                    kind, control = self.controls.get(hit, (None, None))
                    if kind in ('list', 'number') and control is not None and control.collidepoint(key):
                        # ◀ or ▶ : the value before or after ; the middle : the list or the keypad
                        if key[0] < control.x + control.height:
                            self.step(name, -1)
                        elif key[0] > control.right - control.height:
                            self.step(name, 1)
                        else:
                            self.change(name)
                    elif kind == 'switch':
                        self.step(name, 1)
                    else:
                        self.change(name)
                    continue
                hit = next((name for name, _ in self.buttons() if name in self.rects and self.rects[name].collidepoint(key)), None)
                if hit:
                    self.focus = hit
                    result = self.press(hit)
                    if result is not None:
                        return self.finish(result)
                continue
            if key in ESCAPE_KEYS:
                return self.finish('escape')
            if key in SAVE_KEYS:
                if self.favorite:
                    return self.finish(self.options)
                if getattr(screen, 'locked_options', None):
                    continue
                self.keep()
                continue
            if key == 'continue':
                return self.finish(self.options)
            if isinstance(key, str) and key.startswith('F') and key[1:].isdigit():
                index = int(key[1:]) - 1
                if 0 <= index < len(self.names):
                    self.selected, self.focus = index, 'list'
                    self.show(index)
                    self.change(self.names[index])
                continue
            if key in MINUS_KEYS + PLUS_KEYS and self.focus == 'list' and self.names:
                self.step(self.names[self.selected], -1 if key in MINUS_KEYS else 1)
                continue
            if key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
                before = (self.selected, self.focus)
                self.move(key)
                if self.focus == 'list':
                    self.show(self.selected)
                if (self.selected, self.focus) != before:
                    if self.focus == 'list':
                        screen.dmd.send_text(self.label(self.names[self.selected]))
                    else:
                        screen.dmd.send_text(screen.lang.translate(dict(self.buttons())[self.focus]))
                continue
            if key in ENTER_KEYS + ['space', 'return']:
                if self.focus == 'list' and self.names:
                    self.change(self.names[self.selected])
                    continue
                result = self.press(self.focus)
                if result is not None:
                    return self.finish(result)
