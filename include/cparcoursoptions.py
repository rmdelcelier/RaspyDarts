'''
Options du jeu in the journey (layout journey of the menu options) : « Derniers réglages », the options on
a see-through panel over the image of the game (two columns lying, one standing ; the last row half shown
and fading when there are more, their number on the edge of the panel), the explanation of the option
chosen (its name, what it does, its values), the buttons Retour, Enregistrer ces réglages, Favori and
Lancer la partie. The options of a favorite (Jeux favoris) : Retour and Enregistrer, without the steps.

What it costs is kept : the decor with its panels (once for each game), the rows not chosen (once for
each scroll and values), the explanation of each option. A key only draws the row chosen over them.
'''
import time

import pygame

from include import cimposed, cparcours, cshapes
from include.cchoice import font, fitted, wrapped
from include.cgamechoice import setting, orientation
from include.coptionschoice import OptionsChoice
from include.cparcours import keep, recall
from include.cgamechoice import LEFT_KEYS, RIGHT_KEYS


class JourneyOptionsChoice(OptionsChoice):
    '''
    The screen : what the options are and do comes from OptionsChoice, the drawing from here
    '''

    WHEEL_MOVES = True
    ADD_FAVORITE = 'journey-favorite'

    # The elements which can be taken off the screen (Modifier les écrans)
    REMOVABLE = ('title', 'card', 'keep', 'favorite')

    def default_places(self):
        '''
        The places of its elements as the game draws them {name : rect} : the question, the panel of the
        options, the explanation of the option, the buttons
        '''
        places = self.places
        px = places.px
        x0 = places.left
        if places.portrait:
            panel = pygame.Rect(px(40), places.top + px(140), places.width - px(80),
                                places.height - places.top - px(140) - px(530))
            card = pygame.Rect(px(40), panel.bottom + px(50), panel.width, px(230))
            low, high, half = places.height - px(220), places.height - px(110), (places.width - px(80) - px(20))
            left_w = px(300)
            rects = {'back': pygame.Rect(px(40), low, left_w, px(84)),
                     'keep': pygame.Rect(px(60) + left_w, low, half - left_w, px(84)),
                     'favorite': pygame.Rect(px(40), high, left_w, px(84)),
                     'launch': pygame.Rect(px(60) + left_w, high, half - left_w, px(84))}
        else:
            total = places.right - px(10) - x0
            card_w = int(total * 0.268)
            panel = pygame.Rect(x0, px(170), total - card_w - px(20), places.buttons_y - px(30) - px(170))
            card = pygame.Rect(panel.right + px(20), px(170), card_w, panel.height)
            y, h = places.buttons_y, places.button_h
            rects = {'back': pygame.Rect(x0, y, px(200), h), 'keep': pygame.Rect(x0 + px(220), y, px(410), h),
                     'favorite': pygame.Rect(x0 + px(650), y, px(360), h),
                     'launch': places.primary()}
            if rects['favorite'].right > rects['launch'].x - px(20):
                # (a narrow screen : the two middle ones share what is left)
                room = rects['launch'].x - px(20) - (x0 + px(220))
                rects['keep'] = pygame.Rect(x0 + px(220), y, room * 3 // 5 - px(10), h)
                rects['favorite'] = pygame.Rect(rects['keep'].right + px(20), y, room - room * 3 // 5 - px(10), h)
        rects['title'] = cparcours.title_place(places, places.top / places.unit + (20 if places.portrait else 40),
                                               90 if places.portrait else 96)
        rects.update({'panel': panel, 'card': card})
        return rects

    def layout(self):
        screen = self.screen
        self.settings = cparcours.settings(screen)
        self.places = places = cparcours.Places(screen, self.settings['column'] and not self.favorite)
        self.colours = cparcours.palette(screen)
        self.part = cparcours.part(screen, 'options')
        self.elements = cparcours.placed(screen, self.part, self.default_places())
        px = places.px
        self.panel, self.card = self.elements['panel'], self.elements['card']
        self.rects = {name: pygame.Rect(self.elements[name]) for name in ('back', 'keep', 'favorite', 'launch')
                      if not (name in self.REMOVABLE and cparcours.is_hidden(self.part, name))}
        if places.portrait:
            self.row_h, self.gap, self.text_size = px(84), px(12), px(38)
        else:
            self.row_h, self.gap, self.text_size = px(90), px(14), px(34)
        if self.favorite:
            # Retour and Enregistrer : at the places of Retour and Lancer la partie
            self.rects = {'back': pygame.Rect(self.elements['back']), 'launch': pygame.Rect(self.elements['launch'])}
        kind = orientation(screen)
        self.columns = max(1, min(3, int(setting(self.menu, 'columns', kind, 1 if places.portrait else 2))))
        self.names = self.shown()
        inner = self.panel.inflate(-2 * px(20), -2 * px(20))
        self.inner = inner
        column_gap = px(20)
        width = (inner.width - (self.columns - 1) * column_gap) // self.columns
        self.rows = max(1, (len(self.names) + self.columns - 1) // self.columns)
        self.row_rects = []
        for index in range(len(self.names)):
            column, row = divmod(index, self.rows)
            self.row_rects.append(pygame.Rect(inner.x + column * (width + column_gap), inner.y + row * (self.row_h + self.gap),
                                              width, self.row_h))
        self.total = self.rows * (self.row_h + self.gap) - self.gap
        step = self.row_h + self.gap
        fit = max(1, (inner.height + self.gap) // step)
        # More rows than room : the last one half shown (there are more), the place of the list a bit shorter
        view = inner.height if self.rows <= fit else (fit - 1) * step + self.row_h // 2
        self.rects['list'] = pygame.Rect(inner.x, inner.y, inner.width, view)
        self.selected = max(0, min(self.selected, len(self.names) - 1))
        self.offset = max(0, min(self.offset, self.max_offset()))
        self.controls = {}

    def max_offset(self):
        return max(0, self.total - self.rects['list'].height)

    def buttons(self):
        if self.favorite:
            return [('back', 'back'), ('launch', 'favorite-save')]
        return super().buttons()

    # ----------------------------------------------------------------------------- drawing
    def background_key(self):
        screen = self.screen
        return ('journey', 'options', self.places.key, self.colours['key'], self.game, self.favorite, screen.defaultfontpath,
                cparcours.source_of(screen, self.game, self.settings['decor'], on='options'), tuple(self.panel), tuple(self.card), repr(self.steps_of()),
                screen.lang.translate('journey-options'), self.players, repr(self.part))

    def steps_of(self):
        return cparcours.steps(self.screen, 3, self.players, game=self.game)

    def background_work(self):
        ''' The decor with its panels, the steps, the question : a generator (see cparcours.made) '''
        screen = self.screen
        places, colours = self.places, self.colours
        source = cparcours.source_of(screen, self.game, self.settings['decor'], on='options')
        panels = (self.panel,) if self.card_hidden() else (self.panel, self.card)
        decor = yield from cparcours.decor_work(screen, source, colours, places, panels=panels)
        screen.screen.blit(decor, (0, 0))
        yield
        cparcours.draw_steps(screen, colours, places, self.steps_of())
        if not cparcours.is_hidden(self.part, 'title'):
            cparcours.title(screen, colours, places, screen.lang.translate('journey-options'), self.elements['title'],
                            90 if places.portrait else 96)
        return None

    def card_hidden(self):
        ''' The explanation of the option taken off the screen (Modifier les écrans) '''
        return cparcours.is_hidden(self.part, 'card')

    def background(self):
        ''' The background drawn once for each game, then copied '''
        screen = self.screen
        key = self.background_key()
        drawn = key in cparcours.DRAWN
        started = time.perf_counter()
        surface = cparcours.made(screen, key, self.background_work)
        if not drawn:
            cparcours.took(screen, 'options background', started)
        screen.screen.blit(surface, (0, 0))
        if not self.touch:
            with cparcours.drawing_on(screen, cparcours.hidden(screen)):
                self.touch = cparcours.draw_steps(screen, self.colours, self.places, self.steps_of())
        self.pristine = (key, surface)

    def draw_row(self, index, selected):
        screen = self.screen
        places, colours = self.places, self.colours
        px = places.px
        name = self.names[index]
        rect = self.row_rects[index].move(0, -self.offset)
        if selected:
            cparcours.glow(screen, rect, colours['accent'], colours['dark'], spread=px(18), strength=80, radius=px(20))
            cshapes.rect(screen.screen, colours['tile-selected'], rect, border_radius=px(20))
        colour = colours['tile-text-selected'] if selected else colours['text']
        kind = self.kind(name)
        arrows = kind in ('switch', 'list', 'number') and not self.locked(name)
        value_w = px(104)    # (12 px from each chevron)
        control = pygame.Rect(rect.right - px(180), rect.y + px(8), px(175), rect.height - px(16))
        self.controls[index] = ('switch' if kind == 'switch' else kind, control)
        middle = rect.centery
        if self.locked(name):
            # (imposed by the tournament : a padlock in place of the arrows)
            cimposed.draw_lock(screen.screen, (rect.right - px(162), middle), px(30), colour)
        if arrows:
            cparcours.chevron(screen, (rect.right - px(162), middle), px(22), colour, -1, px(3))
            cparcours.chevron(screen, (rect.right - px(22), middle), px(22), colour, 1, px(3))
        value = fitted(screen, self.value_text(name), self.text_size, value_w, colour)
        screen.screen.blit(value, value.get_rect(center=(rect.right - px(92), middle)))
        label = fitted(screen, self.label(name), self.text_size, rect.width - px(26) - px(200), colour)
        screen.screen.blit(label, label.get_rect(midleft=(rect.x + px(26), middle)))

    def rows_key(self):
        return ('journey-rows', self.pristine[0] if self.pristine else None, self.offset, tuple(self.names),
                tuple(repr(self.options.get(name)) for name in self.names), tuple(self.row_rects[0]) if self.row_rects else None)

    def draw_list(self):
        screen = self.screen
        places, colours = self.places, self.colours
        px = places.px
        clip = self.inner.clip(screen.screen.get_rect())
        surface = recall(self.rows_key())
        if surface is None:
            screen.screen.set_clip(clip)
            for index, rect in enumerate(self.row_rects):
                shown = rect.move(0, -self.offset)
                if shown.bottom < clip.y or shown.y > clip.bottom:
                    continue
                self.draw_row(index, False)
            if self.max_offset():
                # The bottom fades : there are more
                height = px(60)
                base = (24, 26, 34) if colours['dark'] else (250, 250, 252)
                fade = pygame.Surface((clip.width, height), pygame.SRCALPHA, 32)
                for y in range(height):
                    pygame.draw.line(fade, base + (int(230 * y / height),), (0, y), (clip.width, y))
                screen.screen.blit(fade, (clip.x, clip.bottom - height))
            screen.screen.set_clip(None)
            keep(self.rows_key(), screen.screen.subsurface(clip).copy())
        else:
            screen.screen.blit(surface, clip.topleft)
            # (the places of the arrows of each row : the same as when drawn)
            for index, rect in enumerate(self.row_rects):
                if index not in self.controls:
                    shown = rect.move(0, -self.offset)
                    self.controls[index] = (self.kind(self.names[index]),
                                            pygame.Rect(shown.right - px(180), shown.y + px(8), px(175), shown.height - px(16)))
        if self.focus == 'list' and self.names:
            shown = self.row_rects[self.selected].move(0, -self.offset)
            if shown.colliderect(self.rects['list']):
                screen.screen.set_clip(self.panel)
                self.draw_row(self.selected, True)
                screen.screen.set_clip(None)
        # The options not wholly shown : how many, on the edge of the panel
        area = self.rects['list']
        count = sum(1 for rect in self.row_rects if rect.bottom - self.offset > area.bottom or rect.y - self.offset < area.y)
        if count:
            text = screen.lang.translate('journey-more-options-one' if count == 1 else 'journey-more-options').replace('{count}', str(count))
            label = font(screen, px(28)).render(text, True, colours['tile-text-selected'])
            box = pygame.Rect(0, 0, label.get_width() + px(80), px(50))
            box.center = (self.panel.centerx, self.panel.bottom)
            cshapes.rect(screen.screen, colours['tile-selected'], box, border_radius=box.height // 2)
            screen.screen.blit(label, label.get_rect(midleft=(box.x + px(26), box.centery)))
            x, y = box.right - px(36), box.centery
            thick, corners = max(2, px(3)), [(x - px(12), y - px(6)), (x, y + px(6)), (x + px(12), y - px(6))]
            for start, end in zip(corners, corners[1:]):
                cshapes.line(screen.screen, colours['tile-text-selected'], start, end, thick)
            # (the elbow : the two segments leave a notch, filled by a disc as thick as they are)
            cshapes.circle(screen.screen, colours['tile-text-selected'], corners[1], max(2, thick // 2))

    def draw_details(self):
        ''' The explanation of the option chosen : kept for each option '''
        if self.card_hidden():
            return
        box = self.card
        name = self.names[self.selected] if self.names else None
        key = ('journey-option-card', self.pristine[0] if self.pristine else None, self.game, name)
        surface = recall(key)
        if surface is not None:
            self.screen.screen.blit(surface, box.topleft)
            return
        self.draw_explanation()
        keep(key, self.screen.screen.subsurface(box.clip(self.screen.screen.get_rect())).copy())

    def draw_explanation(self):
        if not self.names:
            return
        screen = self.screen
        translate = screen.lang.translate
        places, colours = self.places, self.colours
        px = places.px
        box = self.card
        name = self.names[self.selected]
        pad = px(35)
        width = box.width - 2 * pad
        y = box.y + pad
        head = fitted(screen, self.label(name).upper(), px(26), width, colours['accent'])
        screen.screen.blit(head, (box.x + pad, y))
        y += head.get_height() + px(10)
        values = self.values_text(name)
        advice = self.advice_of(name)
        reserve = (px(90) if values and not places.portrait else px(40) if values else 0) + (px(70) if advice else 0)
        size = px(34)
        lines = max(1, (box.bottom - pad - reserve - y) // int(size * 1.15))
        for line in wrapped(screen, self.help_of(name) or translate('option-no-help'), size, width, colours['text'], lines=lines):
            screen.screen.blit(line, (box.x + pad, y))
            y += int(size * 1.15)
        y += px(20)
        if values:
            if places.portrait:
                line = fitted(screen, translate('option-values').replace('{values}', values), px(30), width, colours['muted'])
                screen.screen.blit(line, (box.x + pad, min(y, box.bottom - pad - line.get_height())))
                y += line.get_height() + px(8)
            else:
                head = font(screen, px(22)).render(translate('journey-values').upper(), True, colours['muted'])
                screen.screen.blit(head, (box.x + pad, y))
                y += head.get_height() + px(4)
                for line in wrapped(screen, values, px(32), width, colours['text'], lines=2):
                    screen.screen.blit(line, (box.x + pad, y))
                    y += line.get_height()
                y += px(14)
        if advice and y < box.bottom - pad - px(30):
            for line in wrapped(screen, translate('option-advice').replace('{advice}', advice), px(28), width, colours['ok'],
                                lines=max(1, (box.bottom - pad - y) // px(32))):
                screen.screen.blit(line, (box.x + pad, y))
                y += line.get_height()

    def draw(self, update=True):
        screen = self.screen
        translate = screen.lang.translate
        places, colours = self.places, self.colours
        self.background()
        self.draw_list()
        self.draw_details()
        icons = {'keep': 'save', 'favorite': 'star'}
        part = self.button_looks(self.part or {}, 'buttons')
        for name, text in self.buttons():
            if name in self.rects:
                self.rects[name] = cparcours.look_button(screen, colours, places, self.rects[name], translate(text), part,
                                                         name, 'options', primary=(name == 'launch'), focus=self.focus == name,
                                                         icon=icons.get(name))
        if update:
            screen.update_screen()

    def run(self):
        self.touch = {}
        with cparcours.repeating():
            return super().run()

    def warm(self):
        ''' Made while Choix du jeu waits (piece by piece) : the decor with its panels, the steps, the question '''
        self.layout()
        cparcours.advance(self.screen, self.background_key(), self.background_work)

    def move(self, key):
        '''
        ← → (a knob, a wheel) : one further in the order of the screen, round (the options, then the buttons) ;
        ↑ ↓ : as on the panel
        '''
        if key not in LEFT_KEYS + RIGHT_KEYS:
            return super().move(key)
        buttons = [name for name, _ in self.buttons() if name in self.rects]
        order = list(range(len(self.names))) + buttons
        here = self.selected if self.focus == 'list' else self.focus
        there = order[(order.index(here) + (1 if key in RIGHT_KEYS else -1)) % len(order)]
        if isinstance(there, int):
            self.focus, self.selected = 'list', there
        else:
            self.focus = there
        return None

    def step_touched(self, key):
        ''' The step of the column touched (back to it), None : none '''
        return next((step for step, rect in self.touch.items() if rect.collidepoint(key)), None)


def warm(screen, game, players):
    ''' The screen of the options of game made while Choix du jeu waits (its background) '''
    try:
        JourneyOptionsChoice(screen, {}, game, players).warm()
    except Exception as error:    # pylint: disable=broad-except
        screen.logs.warning(f"Journey : options of {game} not prepared ({error})")
