'''
The room of an online game, step of the journey between the players and the kind of game : public or
private (its code of 4 digits, drawn at random, changed if wanted), how many players it waits for. The
connection to the server goes on meanwhile (include/cnetconnect.py) : Suivant can be used once it is made.
'''
import contextlib
import random

import pygame

from include import cparcours
from include.cchoice import fitted, mix, tick
from include.cscreen import ARROW_KEYS, ENTER_KEYS, ESCAPE_KEYS, BACK_KEYS, CONTINUE_KEYS

MOST = 12       # players in a room


def new_code():
    return f'{random.SystemRandom().randrange(10000):04d}'


class RoomChoice:
    '''
    The screen. run() : {'private', 'pin', 'capacity'}, None : back
    '''
    def __init__(self, screen, link, players, before=None):
        self.screen = screen
        self.link = link
        self.least = min(MOST, max(2, players + 1))
        before = before or {}
        self.private = bool(before.get('private'))
        self.code = before.get('pin') or new_code()
        self.capacity = max(self.least, min(MOST, before.get('capacity') or self.least))
        self.focus = 'private' if self.private else 'public'
        self.zones = {}
        self.touch = {}

    # ------------------------------------------------------------------ drawing
    def layout(self):
        screen = self.screen
        self.settings = cparcours.settings(screen)
        places = self.places = cparcours.Places(screen, self.settings['column'])
        self.colours = cparcours.palette(screen)
        px = places.px
        gap = px(30)
        width = places.right - places.left
        rects = {}
        if places.portrait:
            top, high = places.top + px(170), px(330)
            rects['public'] = pygame.Rect(places.left, top, width, high)
            rects['private'] = pygame.Rect(places.left, top + high + gap, width, high)
            top += 2 * (high + gap) + px(30)
        else:
            half, high = (width - gap) // 2, px(380)
            rects['public'] = pygame.Rect(places.left, px(190), half, high)
            rects['private'] = pygame.Rect(places.left + half + gap, px(190), half, high)
            top = px(190) + high + px(45)
        self.count_rect = pygame.Rect(places.left, top, width, px(60))
        numbers = list(range(self.least, MOST + 1))
        columns = min(len(numbers), 6 if places.portrait else 11)
        space = px(14)
        # (as wide as for the whole row : one number left is not a bar across the screen)
        wide = (width - space * (max(columns, 6) - 1)) // max(columns, 6)
        tall = px(110)
        for place, number in enumerate(numbers):
            rects[f'n{number}'] = pygame.Rect(places.left + place % columns * (wide + space),
                                              top + px(76) + place // columns * (tall + space), wide, tall)
        rects['back'] = places.back()
        rects['next'] = places.primary()
        self.rects = rects

    def card(self, name):
        ''' Public, Privé : its icon, its name, what it means ; the code of a private room '''
        screen, places, colours = self.screen, self.places, self.colours
        px, target = places.px, screen.screen
        translate = screen.lang.translate
        rect = self.rects[name]
        chosen = self.private == (name == 'private')
        focus = self.focus == name
        radius = px(26)
        if focus:
            cparcours.glow(screen, rect, colours['accent'], colours['dark'], spread=px(24), strength=100, radius=radius)
        pygame.draw.rect(target, colours['tile'], rect, border_radius=radius)
        if chosen or focus:
            pygame.draw.rect(target, colours['accent'] if chosen else colours['muted'], rect, max(2, px(7 if chosen else 4)), border_radius=radius)
        pad = px(34)
        centre = (rect.x + pad + px(50), rect.y + pad + px(50))
        ink = colours['accent'] if chosen else colours['muted']
        self.lock(centre, px(84), ink, closed=name == 'private')
        left = centre[0] + px(74)
        title = fitted(screen, translate(f'online-room-{name}'), px(64), rect.right - pad - px(50) - left, colours['text'])
        target.blit(title, title.get_rect(midleft=(left, centre[1])))
        if chosen:
            tick(screen, (rect.right - px(52), rect.y + px(52)), px(40), colours['ok'])
        self.paragraph(translate(f'online-room-{name}-help'), px(32), pygame.Rect(rect.x + pad, rect.y + px(142), rect.width - 2 * pad, px(90)),
                       colours['muted'])
        if name == 'private':
            text = translate('online-room-code').replace('{code}', ' '.join(self.code))
            code = fitted(screen, text, px(58), rect.width - 2 * pad, colours['text'] if chosen else colours['muted'])
            target.blit(code, code.get_rect(midleft=(rect.x + pad, rect.bottom - px(112))))
            if chosen:
                hint = fitted(screen, translate('online-room-code-change'), px(26), rect.width - 2 * pad, colours['muted'])
                target.blit(hint, hint.get_rect(midleft=(rect.x + pad, rect.bottom - px(48))))

    def lock(self, centre, size, colour, closed):
        ''' A padlock drawn, open or closed '''
        target = self.screen.screen
        body = pygame.Rect(0, 0, int(size * 0.72), int(size * 0.5))
        body.midbottom = (centre[0], centre[1] + size // 2)
        line = max(3, size // 10)
        arc = pygame.Rect(0, 0, int(size * 0.46), int(size * 0.56))
        arc.midbottom = (centre[0] if closed else centre[0] + int(size * 0.36), body.y + int(size * 0.2))
        legs = body.y + line
        pygame.draw.arc(target, colour, arc, 0, 3.1416, line)
        pygame.draw.line(target, colour, (arc.x + line // 2, arc.centery), (arc.x + line // 2, legs), line)
        if closed:
            pygame.draw.line(target, colour, (arc.right - line // 2 - 1, arc.centery), (arc.right - line // 2 - 1, legs), line)
        pygame.draw.rect(target, colour, body, border_radius=max(2, size // 12))

    def paragraph(self, text, size, rect, colour):
        ''' A text on two lines at most '''
        screen = self.screen
        from include.cchoice import font    # pylint: disable=import-outside-toplevel
        face = font(screen, size)
        lines = ['']
        for word in text.split():
            attempt = f'{lines[-1]} {word}'.strip()
            if face.size(attempt)[0] <= rect.width or not lines[-1]:
                lines[-1] = attempt
            else:
                lines.append(word)
        if len(lines) > 2:
            lines = [lines[0], ' '.join(lines[1:])]
        for index, line in enumerate(lines):
            screen.screen.blit(fitted(screen, line, size, rect.width, colour), (rect.x, rect.y + index * int(size * 1.25)))

    def draw(self):
        screen, places, colours = self.screen, self.places, self.colours
        px, target = places.px, screen.screen
        translate = screen.lang.translate
        entries = cparcours.steps(screen, 'room')
        source = cparcours.source_of(screen, None, {'none': 'none', 'image': 'image'}.get(self.settings['decor'], 'theme'), on='categories')
        key = ('journey', 'room', places.key, colours['key'], repr(entries), translate('journey-room'), screen.defaultfontpath, source)
        ground = cparcours.recall(key)
        if ground is None:
            target.blit(cparcours.decor(screen, source, colours, places), (0, 0))
            self.touch = cparcours.draw_steps(screen, colours, places, entries)
            cparcours.title(screen, colours, places, translate('journey-room'),
                            cparcours.title_place(places, places.top / places.unit + (25 if places.portrait else 40)))
            ground = cparcours.keep(key, target.copy())
        else:
            target.blit(ground, (0, 0))
            if not self.touch:
                with cparcours.drawing_on(screen, cparcours.hidden(screen)):
                    self.touch = cparcours.draw_steps(screen, colours, places, entries)
        self.card('public')
        self.card('private')
        label = fitted(screen, translate('online-room-players'), px(44), self.count_rect.width, colours['text'])
        target.blit(label, label.get_rect(midleft=self.count_rect.midleft))
        for name, rect in self.rects.items():
            if not name.startswith('n') or name == 'next':
                continue
            number = int(name[1:])
            chosen, focus = number == self.capacity, self.focus == name
            if focus:
                cparcours.glow(screen, rect, colours['accent'], colours['dark'], spread=px(20), strength=100, radius=px(20))
            pygame.draw.rect(target, colours['accent'] if chosen else colours['tile'], rect, border_radius=px(20))
            if focus:
                pygame.draw.rect(target, colours['text'], rect, max(2, px(4)), border_radius=px(20))
            text = fitted(screen, str(number), px(56), rect.width - px(12), colours['accent-text'] if chosen else colours['text'])
            target.blit(text, text.get_rect(center=rect.center))
        cparcours.button(screen, colours, places, self.rects['back'], translate('back'), focus=self.focus == 'back')
        ready = self.link.state == 'connected'
        look = colours if ready else {**colours, 'button-text': mix(colours['button'], colours['button-text'], 0.35),
                                      'accent': mix(colours['button'], colours['accent'], 0.35)}
        cparcours.button(screen, look, places, self.rects['next'], translate('continue'), primary=ready, focus=self.focus == 'next')
        screen.update_screen()

    # ------------------------------------------------------------------ the keys
    def change_code(self):
        value = self.screen.room_pin(before=self.code)
        if value is not None:
            self.code = value

    def run(self):
        # (as Type de jeu : the video of the background going on under it ; an effect drawn would be hidden)
        animated = self.screen.bganim
        moving = animated.work_for('categories').get('type') == 'video'
        with animated.scope('categories') if moving else contextlib.nullcontext():
            return self.loop()

    def loop(self):
        screen = self.screen
        self.layout()
        shown = None
        while True:
            state = (self.focus, self.private, self.code, self.capacity, self.link.state)
            if state != shown:
                self.draw()
                shown = state
            key = screen.rpi.listen_inputs(['arrows', 'fx'], ['escape', 'PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON', 'single-click',
                                           'resize', 'VOLUME-UP', 'VOLUME-DOWN', 'enter', 'space'], timeout=300)
            if key is False or key is None:
                continue
            if key == 'resize':
                self.layout()
                self.touch, shown = {}, None
                continue
            if isinstance(key, tuple):
                step = next((step for step, rect in self.touch.items() if rect.collidepoint(key[:2])), None)
                if step is not None:
                    screen.journey_jump = step
                    return None
                name = next((name for name, rect in self.rects.items() if rect.collidepoint(key[:2])), None)
                if name is None:
                    continue
                same = name == 'private' and self.private
                self.focus = name
            elif key in ESCAPE_KEYS or key in BACK_KEYS:
                return None
            elif key in ARROW_KEYS:
                self.focus = screen.spatial_step(list(self.rects.items()), self.focus, key)
                continue
            elif key in ENTER_KEYS or key in CONTINUE_KEYS:
                name, same = self.focus, self.focus == 'private' and self.private
            else:
                screen.volume_key(key)
                continue
            if name == 'back':
                return None
            if name in ('public', 'private'):
                self.private = name == 'private'
                if same:
                    self.change_code()
                    shown = None
                elif not isinstance(key, tuple):
                    # (validated again : the next step)
                    self.focus = 'next'
            elif name == 'next':
                if self.link.state == 'connected':
                    return self.result()
            else:
                self.capacity = int(name[1:])
                if not isinstance(key, tuple):
                    self.focus = 'next'

    def result(self):
        return {'private': self.private, 'pin': self.code if self.private else None, 'capacity': self.capacity}
