'''
The display « Moderne » of the games (first the 01) : the player who plays in a big card (his avatar,
or the webcam with his avatar small on its right edge), his score, the finish advised and his darts ;
on the left his progression (a gauge to the goal, his volleys) and, in turn, his statistics and the
segments he hit ; at the top the options of the game ; under the card the race of all the players to
the goal (a dot of their colour, their rank in it ; the same score : the dots turn around their place) ;
at the bottom the other players (their rank on their card) or the teams.

The game gives what is shown (Game.modern_data, see the 01) ; this module draws it, in 1920 x 1080
scaled to the screen. The animations (the next player taking the big card, the score going down, the
dots gliding, the statistics and the segments in turn, why a player is frozen) are done at each turn of
the reading of the inputs (Screen.idle_hook) : nothing waits for them. The screen covered by something
else (a message, the band to leave the game) : nothing is drawn until the game draws its screen again.
'''
import math
import os
import random
import threading
import time

import pygame

W, H = 1920, 1080
WHITE = (255, 255, 255)
GREY = (150, 150, 150)
PANEL = (32, 32, 38)
GOLD = (255, 200, 0)
FREEZE = (120, 200, 255)
GOOD, BAD = (40, 200, 80), (230, 60, 50)
BOARD = (20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5)
# Durations of the animations (seconds) and of a view of the corner
CHANGE_TIME = 0.6
SCORE_TIME = 0.5
GLIDE_TIME = 0.6
CORNER_TIME = 8.0
FADE_TIME = 0.4
FREEZE_TIME = 6.0
TIE_SPEED = 40.0    # degrees a second
# The score of the player who plays : it breathes ; a dart : it rolls, swells and bursts
BREATH_TIME = 2.4
BREATH = 0.03
POP = 0.16
BURST_TIME = 0.9
# The card of a player sent back to the start by a zap : it shakes
SHAKE_TIME = 1.8
SHAKE_AMPLITUDE = 24
# (two speeds, one across and one up and down : the card goes every way)
SHAKE_WAVES = (9, 13)
# The billboard of the zaps (in the corner) : each player who can be zapped on a face, the faces
# turned like the strips of a turning billboard
ZAP_TIME = 3.5
FLIP_TIME = 0.8
FLIP_STRIPS = 8
FLIP_DELAY = 0.05
# The animation of « Appuyez... » : a finger pressing the button (images/modern_press.png, its frames side by side)
PRESS_SHEET = 'modern_press.png'
PRESS_FRAMES = 9
PRESS_FRAME_TIME = 0.16
# The cards of the others at the bottom : under the race (its dots which turn stay over them)
BOTTOM_TOP = 822
BOTTOM_HEIGHT = 198


def ease(value):
    value = max(0.0, min(1.0, value))
    return 1 - (1 - value) ** 3


class ModernBoard:
    '''
    The screen of a game in the display « Moderne »
    '''
    def __init__(self, display):
        self.display = display
        self.data = None
        self.screen = None
        self.base = None
        self.samples = None
        self.suspended = True
        self.avatars = {}
        self.text_cache = {}
        self.race = {}
        self.score_shown = None
        self.score_anim = None
        self.change = None
        self.corner_view = 0
        self.board_view = None
        self.board_previous = None
        self.board_since = time.monotonic()
        self.board_turning = False
        self.boards = {}
        self.corner_since = time.monotonic()
        self.angle = 0.0
        self.last_tick = time.monotonic()
        self.webcam_picture = None
        self.webcam_mtime = None
        self.webcam_time = 0.0
        self.freeze_since = time.monotonic()
        self.previous = None
        self.memory = None
        self.press = None
        self.corner_fading = False
        self.race_moving = False
        self.press_cache = None
        self.burst = None
        self.shake = None
        self.corners = {}
        self.score_drawn = 0.0
        self.warm = []
        self.preloaded = {}

    # ------------------------------------------------------------------ scale
    def setup_scale(self):
        width, height = self.display.screen.get_size()
        self.sx, self.sy = width / W, height / H
        self.s = min(self.sx, self.sy)

    def rect(self, x, y, w, h):
        return pygame.Rect(int(x * self.sx), int(y * self.sy), max(1, int(w * self.sx)), max(1, int(h * self.sy)))

    def point(self, x, y):
        return int(x * self.sx), int(y * self.sy)

    def size(self, value):
        return max(1, int(value * self.s))

    # ------------------------------------------------------------------ drawing helpers
    def text(self, surface, value, size, color, **where):
        key = (str(value), self.size(size), tuple(color))
        picture = self.text_cache.get(key)
        if picture is None:
            picture = self.display.get_font(self.size(size)).render(str(value), True, color)
            if len(self.text_cache) > 1500:
                self.text_cache.clear()
            self.text_cache[key] = picture
        rect = picture.get_rect(**where)
        surface.blit(picture, rect)
        return rect

    def fit_text(self, surface, value, size, color, width, **where):
        ''' A text made smaller if it is wider than width (pixels of the screen) '''
        while size > 12 and self.display.get_font(self.size(size)).size(str(value))[0] > width:
            size -= 2
        return self.text(surface, value, size, color, **where)

    PANELS = {}
    CORNERS = {}
    # Laid fast on a Pi 3 (measured, 1920 x 1080) : a surface with a transparency for the whole of it
    # (the card : 14 ms) or a colour not drawn (an avatar : 1 ms) ; a transparency by pixel takes
    # 190 ms for the card, 36 for an avatar. No RLE : the surfaces kept turned purple, drawing
    # after drawing
    KEY = (255, 0, 255)

    @classmethod
    def flat(cls, size):
        ''' A surface of the screen filled with the colour not drawn '''
        surface = pygame.Surface(size)
        try:
            surface = surface.convert()
        except pygame.error:
            pass
        surface.fill(cls.KEY)
        return surface

    @classmethod
    def panel(cls, surface, rect, color=PANEL, alpha=215, radius=24, border=None, width=3):
        '''
        A rounded panel, see-through, with its border : a rectangle with a transparency for the whole
        of it, its four corners done again (what was under them, then a quarter of the rounded panel)
        '''
        rect = pygame.Rect(rect)
        radius = max(0, min(radius, rect.width // 2, rect.height // 2))
        key = (rect.size, tuple(color[:3]), alpha)
        layer = cls.PANELS.get(key)
        if layer is None:
            layer = pygame.Surface(rect.size)
            try:
                layer = layer.convert()
            except pygame.error:
                pass
            layer.fill(tuple(color[:3]))
            if alpha < 255:
                layer.set_alpha(alpha)
            if len(cls.PANELS) > 300:
                cls.PANELS.clear()
            cls.PANELS[key] = layer
        spots = []
        if radius > 0:
            bounds = surface.get_rect()
            for index, (x, y) in enumerate(((rect.x, rect.y), (rect.right - radius, rect.y),
                                            (rect.x, rect.bottom - radius), (rect.right - radius, rect.bottom - radius))):
                spot = pygame.Rect(x, y, radius, radius)
                if bounds.contains(spot):
                    spots.append((index, spot, surface.subsurface(spot).copy()))
        surface.blit(layer, rect.topleft)
        for index, spot, under in spots:
            surface.blit(under, spot.topleft)
            surface.blit(cls.corner(radius, color, alpha, index), spot.topleft)
        if border is not None:
            pygame.draw.rect(surface, border, rect, width, border_radius=radius)

    @classmethod
    def corner(cls, radius, color, alpha, index):
        ''' A quarter of a rounded panel (index : top left, top right, bottom left, bottom right) '''
        key = (radius, tuple(color[:3]), alpha, index)
        piece = cls.CORNERS.get(key)
        if piece is None:
            piece = pygame.Surface((radius, radius), pygame.SRCALPHA)
            shift = (0 if index in (0, 2) else -radius, 0 if index in (0, 1) else -radius)
            pygame.draw.rect(piece, tuple(color[:3]) + (alpha,), pygame.Rect(shift[0], shift[1], radius * 2, radius * 2), border_radius=radius)
            if len(cls.CORNERS) > 400:
                cls.CORNERS.clear()
            cls.CORNERS[key] = piece
        return piece

    @staticmethod
    def see_through(surface, alpha):
        '''
        A transparency for the whole surface ; none at 255 (an alpha of 255 makes pygame lay it the
        slow way : 144 ms for the card on a Pi 3, 11 ms at 128)
        '''
        surface.set_alpha(alpha if alpha < 255 else None)

    @staticmethod
    def opaque(surface):
        ''' A surface in the format of the screen, without transparency by pixel (laid fast) '''
        try:
            return surface.convert()
        except pygame.error:
            return surface

    @staticmethod
    def mix(under, color, amount):
        return tuple(int(u + (c - u) * amount) for u, c in zip(under[:3], color[:3]))

    def blit_halo(self, surface, radius, color, center, steps=(12, 5), strength=170):
        '''
        The glow around a circle : opaque rings, their colour mixed with what is under them (taken
        just outside) : no transparency to lay
        '''
        try:
            under = surface.get_at((center[0], max(0, center[1] - radius - self.size(max(steps) * 2) - self.size(6))))
        except IndexError:
            under = (20, 20, 24)
        total = 0.0
        for step in sorted(steps, reverse=True):
            total = 1 - (1 - total) * (1 - min(1.0, strength / step / 255))
            pygame.draw.circle(surface, self.mix(under, color, total), center, radius + self.size(step * 2))

    def avatar_picture(self, path, diameter):
        '''
        The avatar on its dark disc, flat (its round edge cut by the colorkey, the ring drawn over it
        hides it) : laid fast
        '''
        key = (path, diameter)
        picture = self.avatars.get(key)
        if picture is None:
            picture = self.flat((diameter, diameter))
            pygame.draw.circle(picture, (15, 15, 18), (diameter // 2, diameter // 2), diameter // 2)
            try:
                ready = self.preloaded.pop(key, None)
                if ready is None:
                    ready = pygame.transform.smoothscale(pygame.image.load(path).convert_alpha(), (diameter, diameter))
                picture.blit(ready, (0, 0))
            except (pygame.error, OSError, TypeError, ValueError):
                pass
            picture.set_colorkey(self.KEY)
            if len(self.avatars) > 160:
                self.avatars.clear()
            self.avatars[key] = picture
        return picture

    def avatar(self, surface, path, center, radius, ring, ring_width=8, glow=False, moving=False):
        '''
        An avatar in its ring. moving : a size of an animation (each image its own) : made from the
        big avatar ready, quickly, and not kept (the avatars ready would be pushed out)
        '''
        radius = max(4, radius)
        if glow:
            self.blit_halo(surface, radius, ring, center)
        if moving:
            picture = self.opaque(pygame.transform.scale(self.avatar_picture(path, self.size(200) * 2), (radius * 2, radius * 2)))
            picture.set_colorkey(self.KEY)
        else:
            picture = self.avatar_picture(path, radius * 2)
        surface.blit(picture, picture.get_rect(center=center))
        pygame.draw.circle(surface, ring, center, radius + ring_width // 2, max(1, ring_width))

    def preload(self, players, teams=False):
        '''
        At the start of the game : the avatars of the players read and made to their sizes in another
        thread (while the game starts and its video begins) ; the first screen only lays them
        '''
        self.setup_scale()
        data = {'players': players, 'teams': teams}
        wanted = [(player['avatar'], diameter) for player in players for diameter in self.avatar_sizes(data)]

        def work():
            for path, diameter in wanted:
                try:
                    self.preloaded[(path, diameter)] = pygame.transform.smoothscale(pygame.image.load(path), (diameter, diameter))
                except (pygame.error, OSError, TypeError, ValueError):
                    continue
        threading.Thread(target=work, daemon=True, name='modern-preload').start()

    def avatar_sizes(self, data):
        ''' The diameters an avatar takes : the big card, the cards of the others, on the webcam or a memory '''
        others = len(data['players']) - 1
        sizes = [self.size(200) * 2, max(self.size(48), self.size(420) // 7) * 2]
        if data.get('teams'):
            sizes += [self.size(44) * 2, self.size(22) * 2]
        elif others > 3:
            sizes.append(self.size(40) * 2)
        elif others > 0:
            sizes.append(self.size(70) * 2)
        return sizes

    def rank_label(self, rank):
        lang = self.display.lang
        if rank in (1, 2, 3):
            label = lang.translate(f'modern-rank-{rank}')
            if label != f'modern-rank-{rank}':
                return label
        return lang.translate('modern-rank-n').replace('{n}', str(rank))

    def rank_chip(self, surface, center, rank, color, size=34):
        rect = pygame.Rect(0, 0, self.size(size * 2.3), self.size(size * 1.5))
        rect.center = center
        self.panel(surface, rect, GOLD if rank == 1 else color, 235, rect.height // 2)
        self.text(surface, self.rank_label(rank), size, (20, 20, 20) if rank == 1 else WHITE, center=rect.center)

    # ------------------------------------------------------------------ the screen
    def draw(self, data):
        '''
        The whole screen of the game, from its data ; the animations started from what changed
        '''
        display = self.display
        self.setup_scale()
        now = time.monotonic()
        if self.data is None:
            display.logs.debug(f"Moderne : first screen, {len(self.preloaded)} avatars prepared in the background")
        previous, self.data = self.data, data
        current = data['players'][data['current']]
        # What changed : the next player, his score, the places of the race
        if previous is not None and previous['players'][previous['current']]['name'] != current['name'] \
                and self.screen is not None and not data.get('end'):
            self.display.logs.debug(f"Moderne : change of player, {len(self.warm)} things still to make ready")
            old = previous['players'][previous['current']]
            self.change = {'start': now, 'from': self.slot_of(data, current['name'], previous),
                           # (the player who played goes to his new place : the end of the list)
                           'to': self.slot_of(data, old['name'], data),
                           'old_player': {'avatar': old['avatar'], 'color': old['color']}}
        else:
            self.change = None
        if previous is not None and previous['players'][previous['current']]['name'] == current['name'] \
                and self.score_shown is not None and str(self.score_shown) != str(current['big']):
            self.score_anim = {'start': now, 'from': self.score_shown, 'to': current['big']}
            # The burst of the dart : bigger and gold for a volley of 100 or more
            try:
                volley = float(self.score_shown) - float(current['big'])
            except (TypeError, ValueError):
                volley = 0
            big = volley >= 100 or (current.get('volley') or 0) >= 100
            count = 110 if big else 60
            # (the particles of his colour, and white sparks : smaller, quicker)
            self.burst = {'start': now, 'color': GOLD if big else current['color'], 'big': big,
                          'parts': [(random.uniform(0, 2 * math.pi), random.uniform(0.3, 1.0), random.uniform(4, 12), False) for _ in range(count)]
                          + [(random.uniform(0, 2 * math.pi), random.uniform(0.7, 1.25), random.uniform(2, 5), True) for _ in range(count // 3)]}
        else:
            self.score_anim = None
        self.score_shown = current['big']
        self.press = None
        # The players just zapped : their cards shake
        zapped = [player['name'] for player in data['players'] if player.get('zapped')]
        before = [player['name'] for player in (previous or {}).get('players', []) if player.get('zapped')]
        fresh = [name for name in zapped if name not in before]
        if fresh and self.change is None and not data.get('end'):
            self.shake = {'start': now, 'names': fresh}
        elif self.change is not None or data.get('end'):
            self.shake = None
        for player in data['players']:
            target = self.race_target(player['race'])
            shown = self.race.get(player['name'])
            if shown is None:
                self.race[player['name']] = {'from': target, 'to': target, 'start': now}
            elif shown['to'] != target:
                self.race[player['name']] = {'from': self.race_now(shown, now), 'to': target, 'start': now}
        for name in list(self.race):
            if name not in [player['name'] for player in data['players']]:
                del self.race[name]

        # The background itself (not the screen kept by save_background : the last image would show through)
        self.corners = {}
        self.boards = {}
        if self.change is not None or previous is None:
            self.board_view, self.board_previous = None, None
        times = [time.perf_counter()]
        display.reset_background()
        display.display_background(image=data.get('background'), veil=display.colorset.get('game-bg'))
        times.append(time.perf_counter())
        self.screen = display.screen
        if self.change is not None:
            # The background alone : under the cards while they move
            self.change['backdrop'] = self.screen.copy()
        self.base = self.screen.copy()
        self.draw_static(self.base)
        if self.shake is not None:
            self.prepare_shake()
        times.append(time.perf_counter())
        self.screen.blit(self.base, (0, 0))
        self.draw_dynamic(now)
        times.append(time.perf_counter())
        display.update_screen()
        display.save_background()
        self.take_samples()
        times.append(time.perf_counter())
        # The change of player starts once the screen is ready (its first image : the card still small)
        if self.change is not None:
            self.change['start'] = time.monotonic()
        # (the shake too : started at the beginning of the drawing, half of it was gone)
        if self.shake is not None:
            self.shake['start'] = time.monotonic()
        steps = [int((later - earlier) * 1000) for earlier, later in zip(times, times[1:])]
        display.logs.debug(f"Moderne : drawn in {sum(steps)} ms (background {steps[0]}, still {steps[1]}, moving {steps[2]}, screen {steps[3]})")
        self.suspended = False
        display.idle_hook = None if data.get('end') else self.tick
        # The avatars of all the players at the sizes they will take, made while the darts are waited
        # for (one at each turn of the reading) : the next player's card shown without waiting
        self.warm = [('avatar', player['avatar'], diameter) for player in data['players'] for diameter in self.avatar_sizes(data)
                     if (player['avatar'], diameter) not in self.avatars]
        # (and the big score and the big name of each : a text of 300 takes about 100 ms to make)
        small = (96, 44) if len(data['players']) <= 4 else (56, 28)
        self.warm += [('text', str(value), size) for player in data['players']
                      for value, size in ((player['big'], 300), (player['name'], 72), (player['score'], small[0]), (player['name'], small[1]))
                      if (str(value), self.size(size), WHITE) not in self.text_cache]
        # « Appuyez... » and the photos of the memories : shown here while the game is on
        display.modern_press = None if data.get('end') else self.show_press
        try:
            from include import ccamera    # pylint: disable=import-outside-toplevel
            ccamera.MEMORY_SINK = None if data.get('end') or data.get('online') else self.take_memory
        except ImportError:
            pass

    def draw_static(self, surface):
        data = self.data
        current = data['players'][data['current']]
        self.options_bar(surface)
        self.progression(surface, current)
        card = self.card_rect()
        self.panel(surface, card, border=current['color'], width=self.size(5), radius=self.size(36))
        if data.get('teams'):
            self.team_chip(surface, card, current)
        else:
            self.rank_chip(surface, (card.right - self.size(60), card.y + self.size(56)), current['rank'], current['color'], 40)
        self.card_content(surface, card, current, with_score=False)
        if data.get('teams'):
            self.teams(surface)
        else:
            self.others(surface)

    def draw_dynamic(self, now):
        ''' The parts which move : the big score, the race, the corner, the webcam, why frozen '''
        if self.change is not None:
            self.draw_change(now)
            return
        if self.shake is not None:
            self.draw_shake(now)
        self.draw_score(now)
        self.draw_race(now)
        self.draw_corner(now)
        self.draw_webcam(load=False)
        self.draw_freeze(now)
        if self.memory is not None and self.memory.get('start') is not None:
            self.draw_memory(now)
        if self.press is None:
            self.draw_billboard(now)

    # ------------------------------------------------------------------ parts
    def options_bar(self, surface):
        left = self.size(40)
        limit = int(W * self.sx * 0.78)
        for index, value in enumerate(self.data.get('options') or []):
            font = self.display.get_font(self.size(36))
            width = font.size(str(value))[0] + self.size(36)
            if left + width > limit:
                break
            rect = pygame.Rect(left, self.size(26), width, self.size(56))
            self.panel(surface, rect, (180, 30, 30) if index == 0 else (60, 60, 70), 220, rect.height // 2)
            self.text(surface, value, 36, WHITE if index == 0 else (220, 220, 220), center=rect.center)
            left = rect.right + self.size(14)
        self.text(surface, self.data.get('round', ''), 46, GREY, midright=self.point(W - 40, 54))

    def progression(self, surface, current):
        box = self.rect(40, 110, 360, 590)
        self.panel(surface, box)
        lang = self.display.lang
        self.text(surface, lang.translate('modern-progress'), 40, WHITE, topleft=(box.x + self.size(24), box.y + self.size(18)))
        gauge = pygame.Rect(box.x + self.size(28), box.y + self.size(80), self.size(34), box.height - self.size(110))
        pygame.draw.rect(surface, (55, 55, 62), gauge, border_radius=gauge.width // 2)
        done = max(0.0, min(1.0, self.data.get('gauge', 0.0)))
        filled = pygame.Rect(gauge.x, gauge.bottom - int(gauge.height * done), gauge.width, int(gauge.height * done))
        if filled.height > 0:
            pygame.draw.rect(surface, current['color'], filled, border_radius=gauge.width // 2)
        self.text(surface, self.data.get('gauge_start', ''), 26, GREY, midleft=(gauge.right + self.size(8), gauge.bottom - self.size(12)))
        self.text(surface, self.data.get('gauge_end', ''), 26, GREY, midleft=(gauge.right + self.size(8), gauge.y + self.size(12)))
        # The white dot at the end of what is done (inside the bar, its rounded ends included)
        dot_y = max(gauge.y + gauge.width // 2, min(gauge.bottom - gauge.width // 2, filled.y + gauge.width // 2))
        pygame.draw.circle(surface, WHITE, (gauge.centerx, dot_y), self.size(12))
        volleys = self.data.get('volleys') or []
        for row, (label, darts, total, highlighted) in enumerate(volleys[-6:]):
            y = box.y + self.size(84 + row * 80)
            line = pygame.Rect(gauge.right + self.size(50), y - self.size(6), box.right - gauge.right - self.size(70), self.size(70))
            if highlighted:
                self.panel(surface, line, current['color'], 70, self.size(14))
            self.text(surface, label, 30, GREY, topleft=(line.x + self.size(10), y + self.size(2)))
            self.fit_text(surface, darts, 28, WHITE if highlighted else (200, 200, 200), line.width - self.size(80),
                          topleft=(line.x + self.size(10), y + self.size(32)))
            self.text(surface, total, 44, GOLD if isinstance(total, int) and total >= 100 else WHITE,
                      midright=(line.right - self.size(10), y + self.size(30)))

    def card_layout(self, card, current):
        ''' Where the avatar (or the webcam), the name and the score go in the card '''
        if current.get('webcam'):
            cam = pygame.Rect(0, 0, self.size(560), self.size(420))
            cam.center = (card.x + self.size(320), card.centery - self.size(30))
            return {'webcam': cam, 'name': (cam.centerx, card.bottom - self.size(70)), 'score_left': cam.right + self.size(60)}
        return {'avatar': (card.x + self.size(280), card.centery - self.size(30)), 'name': (card.x + self.size(280), card.bottom - self.size(62)),
                'score_left': card.x + self.size(560)}

    def card_content(self, surface, card, current, with_score=True):
        layout = self.card_layout(card, current)
        if 'avatar' in layout:
            self.avatar(surface, current['avatar'], layout['avatar'], self.size(200), current['color'], self.size(12), glow=True)
        else:
            self.webcam_frame(surface, layout['webcam'], current)
        self.fit_text(surface, current['name'], 72, WHITE, self.size(520), center=layout['name'])
        left = layout['score_left']
        middle = (left + card.right) // 2
        if current.get('checkout') and not (self.data.get('zaps') and not self.data.get('end')):
            self.fit_text(surface, current['checkout'], 54, GOLD, card.right - left - self.size(40), center=(middle, card.y + self.size(400)))
        dart = min(self.size(170), (card.right - left - self.size(140)) // 3)
        start = middle - (dart * 3 + self.size(60)) // 2
        for index, value in enumerate((current.get('darts') or [None, None, None])[:3]):
            rect = pygame.Rect(start + index * (dart + self.size(30)), card.bottom - self.size(125), dart, int(dart * 0.62))
            filled = value is not None
            self.panel(surface, rect, current['color'] if filled else PANEL, 235 if filled else 180, self.size(16), None if filled else GREY, 2)
            self.text(surface, value if filled else '·', rect.height * 0.62 / self.s, WHITE if filled else GREY, center=rect.center)
        if with_score:
            self.text(surface, current['big'], 300, WHITE, center=(middle, self.score_y()))

    def score_rect(self):
        card = self.card_rect()
        current = self.data['players'][self.data['current']]
        left = self.card_layout(card, current)['score_left']
        if self.billboard_faces():
            # (the billboard under it : from the top of the card to the billboard)
            top = card.y + self.size(8)
            return pygame.Rect(left, top, card.right - left - self.size(20), self.billboard_rect().y - top), (left + card.right) // 2
        return pygame.Rect(left, card.y + self.size(60), card.right - left - self.size(20), self.size(330)), (left + card.right) // 2

    def score_y(self):
        '''
        The middle of the big score : under the top of the card ; with the billboard, halfway between
        the top of the card and the billboard (the figures are drawn a little over the middle of their
        text : about 10 points)
        '''
        card = self.card_rect()
        if self.billboard_faces():
            return (card.y + self.billboard_rect().y) // 2 + self.size(10)
        return card.y + self.size(225)

    def draw_score(self, now):
        rect, middle = self.score_rect()
        self.screen.blit(self.base, rect, rect)
        value = self.data['players'][self.data['current']]['big']
        anim = self.score_anim
        if anim is not None:
            try:
                start, end = float(anim['from']), float(anim['to'])
                progress = ease((now - anim['start']) / SCORE_TIME)
                value = int(round(start + (end - start) * progress))
                if progress >= 1:
                    self.score_anim = None
                    value = anim['to']
            except (TypeError, ValueError):
                self.score_anim = None
        # The size : it swells when the score changes, else it breathes (not under a band)
        scale = 1.0
        if anim is not None and self.score_anim is not None:
            scale = 1 + POP * math.sin(math.pi * min(1.0, (now - anim['start']) / SCORE_TIME))
        elif self.press is None and self.memory is None and not self.data.get('end'):
            scale = 1 + BREATH * math.sin(2 * math.pi * (now % BREATH_TIME) / BREATH_TIME)
        center = (middle, self.score_y())
        self.screen.set_clip(rect)
        try:
            self.draw_burst(now, center)
            key = (str(value), self.size(300), WHITE)
            picture = self.text_cache.get(key) or self.display.get_font(self.size(300)).render(str(value), True, WHITE)
            self.text_cache[key] = picture
            if abs(scale - 1.0) > 0.002:
                picture = pygame.transform.smoothscale(picture, (max(1, int(picture.get_width() * scale)), max(1, int(picture.get_height() * scale))))
            self.screen.blit(picture, picture.get_rect(center=center))
        finally:
            self.screen.set_clip(None)
        return rect

    def draw_burst(self, now, center):
        ''' The burst of a dart : particles of the colour of the player (gold for 100 and more) flying out '''
        burst = self.burst
        if burst is None:
            return
        progress = (now - burst['start']) / BURST_TIME
        if progress >= 1:
            self.burst = None
            return
        reach = self.size(460 if burst['big'] else 340)
        fall = self.size(120) * progress * progress
        alpha = int(255 * (1 - progress))
        # (opaque, mixed with the card under them : a particle laid with its transparency costs too
        # much for about a hundred and fifty of them at each image)
        if 'under' not in burst:
            try:
                burst['under'] = tuple(self.base.get_at((int(center[0]), int(center[1]))))[:3]
            except (IndexError, pygame.error):
                burst['under'] = PANEL[:3]
        under = burst['under']
        color = self.mix(under, tuple(burst['color'][:3]), alpha / 255)
        white = self.mix(under, WHITE, alpha / 255)
        for angle, speed, size, spark in burst['parts']:
            distance = reach * speed * ease(progress)
            point = (int(center[0] + distance * math.cos(angle)), int(center[1] + distance * math.sin(angle) * 0.6 + fall))
            radius = max(1, int(self.size(size) * (1 - progress * 0.7)))
            pygame.draw.circle(self.screen, white if spark else color, point, radius)

    def webcam_frame(self, surface, rect, current):
        pygame.draw.rect(surface, (20, 20, 24), rect, border_radius=self.size(26))
        pygame.draw.rect(surface, current['color'], rect, self.size(6), border_radius=self.size(26))
        radius = max(self.size(48), rect.height // 7)
        self.avatar(surface, current['avatar'], (rect.right, rect.bottom - radius - self.size(24)), radius, current['color'], self.size(6))

    def draw_webcam(self, load=True):
        ''' The last picture of the webcam in its frame (a new one : True) '''
        current = self.data['players'][self.data['current']]
        if not current.get('webcam') or self.change is not None:
            return None
        card = self.card_rect()
        rect = self.card_layout(card, current)['webcam']
        inner = rect.inflate(-self.size(12), -self.size(12))
        picture, new = self.webcam_raw(inner.size)
        if picture is None or (load and not new):
            return None
        mask = pygame.Surface(inner.size, pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=self.size(20))
        rounded = pygame.Surface(inner.size, pygame.SRCALPHA)
        rounded.blit(picture, (0, 0))
        rounded.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        self.screen.blit(rounded, inner.topleft)
        # The avatar over its right edge, as drawn in the base
        radius = max(self.size(48), rect.height // 7)
        center = (rect.right, rect.bottom - radius - self.size(24))
        self.avatar(self.screen, current['avatar'], center, radius, current['color'], self.size(6))
        tag = pygame.Rect(inner.x + self.size(14), inner.y + self.size(12), self.size(120), self.size(40))
        self.panel(self.screen, tag, (0, 0, 0), 170, tag.height // 2)
        pygame.draw.circle(self.screen, (230, 30, 30), (tag.x + self.size(22), tag.centery), self.size(8))
        self.text(self.screen, 'LIVE', 30, WHITE, midleft=(tag.x + self.size(38), tag.centery))
        return rect

    def webcam_raw(self, size):
        '''
        The last picture of the webcam as it is (not the photo with its frame), flipped as set ; a
        new one 10 times a second at most. Returns (picture, new)
        '''
        try:
            from include import ccamera    # pylint: disable=import-outside-toplevel
            path = ccamera.RECORDER.last_picture()
            if path is None:
                return self.webcam_picture, False
            mtime = os.path.getmtime(path)
            now = time.monotonic()
            if self.webcam_picture is not None and self.webcam_picture.get_size() == tuple(size)                     and (mtime == self.webcam_mtime or now - self.webcam_time < 0.1):
                return self.webcam_picture, False
            picture = pygame.transform.scale(pygame.image.load(path), tuple(size))
            camera = getattr(self.display, 'camera', None)
            if camera is not None:
                picture = pygame.transform.flip(picture, bool(getattr(camera, 'flip_horizontal', False)),
                                                bool(getattr(camera, 'flip_vertical', False)))
            self.webcam_picture, self.webcam_mtime, self.webcam_time = picture, mtime, now
            return picture, True
        except Exception:    # pylint: disable=broad-except
            return self.webcam_picture, False

    # ------------------------------------------------------------------ the race
    def solo(self, data=None):
        ''' A game of one player : no cards of the others, the card of the player bigger '''
        data = data or self.data
        return data is not None and len(data['players']) == 1 and not data.get('teams')

    def card_rect(self):
        ''' The big card of the player who plays (taller when he plays alone) '''
        return self.rect(440, 110, W - 480, 720 if self.solo() else 590)

    def race_band(self):
        # From under the card to the cards of the others : everything the dots cover (the circle of
        # those at the same score, the glow of the one who plays), drawn again at each image
        if self.solo():
            return self.rect(440, 842, W - 480, 178)
        return self.rect(440, 701, W - 480, BOTTOM_TOP - 2 - 701)

    def race_ends(self):
        band = self.race_band()
        return band.x + self.size(70), band.right - self.size(80), self.rect(0, 920 if self.solo() else 754, 0, 0).y

    def race_target(self, fraction):
        left, right, _ = self.race_ends()
        return left + (right - left) * max(0.0, min(1.0, fraction))

    @staticmethod
    def race_now(state, now):
        progress = ease((now - state['start']) / GLIDE_TIME)
        return state['from'] + (state['to'] - state['from']) * progress

    def draw_race(self, now):
        band = self.race_band()
        surface = self.screen
        surface.blit(self.base, band, band)
        left, right, y = self.race_ends()
        data = self.data
        self.text(surface, data.get('race_start', ''), 30, GREY, midright=(left - self.size(56), y))
        pygame.draw.line(surface, (70, 70, 80), (left, y), (right, y), self.size(10))
        # Where the dots are : a mark under a dot has its value written over the dot
        places = {}
        for player in data['players']:
            place = round(self.race_now(self.race[player['name']], now))
            places[place] = places.get(place, 0) + 1
        current_x = round(self.race_now(self.race[data['players'][data['current']]['name']], now))
        for mark, fraction in data.get('race_marks') or []:
            if fraction < 0.05 or fraction > 0.95:
                continue
            x = int(left + (right - left) * fraction)
            pygame.draw.line(surface, (110, 110, 120), (x, y - self.size(12)), (x, y + self.size(12)), max(1, self.size(3)))
            label_y = y - self.size(30)
            near = [place for place in places if abs(place - x) < self.size(36)]
            if near:
                if any(places[place] > 1 for place in near):
                    continue    # (a circle of dots at the same score : no room over it)
                radius = self.size(30 if current_x in near else 22)
                label_y = y - radius - self.size(12)
            self.text(surface, mark, 22, (160, 160, 170) if near else (120, 120, 130), center=(x, label_y))
        # The finish : a chequered flag
        cell = self.size(12)
        top = y - 2 * cell
        for col in range(5):
            for row in range(4):
                pygame.draw.rect(surface, (240, 240, 240) if (col + row) % 2 == 0 else (15, 15, 15),
                                 pygame.Rect(right + self.size(22) + col * cell, top + row * cell, cell, cell))
        # The dots : those at the same place in a small circle which turns
        groups = {}
        for player in data['players']:
            groups.setdefault(round(self.race_now(self.race[player['name']], now)), []).append(player)
        current_name = data['players'][data['current']]['name']
        self.race_moving = any(now - state['start'] < GLIDE_TIME for state in self.race.values())
        for x0, group in sorted(groups.items()):
            if len(group) == 1:
                spots = [(x0, y)]
                small = None
            else:
                # Each dot beside the next on the circle (never one behind another), the whole
                # between the card and the cards of the others : orbit + dot <= 48
                gap = 4
                sine = math.sin(math.pi / len(group))
                small = max(9.0, (48 - gap / sine) / (1 + 1 / sine))
                orbit = self.size((small + gap) / sine)
                small = self.size(small)
                spots = [(x0 + orbit * math.cos(math.radians(self.angle + 360 * i / len(group))),
                          y + orbit * math.sin(math.radians(self.angle + 360 * i / len(group)))) for i in range(len(group))]
                pygame.draw.circle(surface, (90, 90, 100), (int(x0), y), orbit, 2)
            for player, (x, yy) in zip(group, spots):
                current = player['name'] == current_name
                radius = self.size(30 if current else 22) if small is None else small
                center = (int(x), int(yy))
                pygame.draw.circle(surface, player['color'], center, radius)
                pygame.draw.circle(surface, WHITE, center, radius, self.size(4 if current else 3))
                if player.get('team_color') is not None:
                    pygame.draw.circle(surface, player['team_color'], center, radius + self.size(8 if small is None else 3), self.size(5 if small is None else 3))
                self.text(surface, player['rank'], radius * 1.3 / self.s, WHITE, center=(center[0], center[1] + 1))
        return band

    def has_ties(self):
        places = [round(self.race[player['name']]['to']) for player in self.data['players']]
        return len(places) != len(set(places))

    # ------------------------------------------------------------------ the corner : statistics / segments
    def corner_box(self):
        return self.rect(40, 720, 360, 300)

    def corner_picture(self, view):
        ''' A view of the corner : made once for what the game shows (self.corners, emptied by draw) '''
        cached = self.corners.get(view)
        if cached is None:
            cached = self.make_corner_picture(view)
            self.corners[view] = cached
        return cached.copy()

    def make_corner_picture(self, view):
        # Opaque : the base under it, then the panel (its fade : a transparency for the whole picture)
        box = self.corner_box()
        picture = self.base.subsurface(box).copy()
        local = picture.get_rect()
        self.panel(picture, local)
        lang = self.display.lang
        data = self.data
        for index in range(2):
            pygame.draw.circle(picture, WHITE if index == view else (90, 90, 100),
                               (local.right - self.size(52) + index * self.size(24), self.size(40)), self.size(6))
        if view == 0:
            self.text(picture, lang.translate('modern-stats'), 40, WHITE, topleft=(self.size(24), self.size(18)))
            for row, (label, value, gold) in enumerate(data.get('stats') or []):
                y = self.size(74 + row * 42)
                self.fit_text(picture, label, 32, GREY, local.width - self.size(140), topleft=(self.size(24), y))
                self.text(picture, value, 40, GOLD if gold else WHITE, midright=(local.right - self.size(24), y + self.size(18)))
            usual = data.get('usual')
            if usual is not None:
                label, value, better = usual
                y = self.size(74 + 4 * 42 + 4)
                pygame.draw.line(picture, (70, 70, 80), (self.size(24), y - self.size(6)), (local.right - self.size(24), y - self.size(6)), 2)
                self.fit_text(picture, label, 32, GREY, local.width - self.size(170), topleft=(self.size(24), y))
                self.text(picture, value, 40, GREY, midright=(local.right - self.size(70), y + self.size(18)))
                tip_x, tip_y = local.right - self.size(40), y + self.size(6)
                if better is not None:
                    if better:
                        points = [(tip_x, tip_y), (tip_x - self.size(14), tip_y + self.size(22)), (tip_x + self.size(14), tip_y + self.size(22))]
                    else:
                        points = [(tip_x, tip_y + self.size(22)), (tip_x - self.size(14), tip_y), (tip_x + self.size(14), tip_y)]
                    pygame.draw.polygon(picture, GOOD if better else BAD, points)
            return picture
        self.text(picture, lang.translate('modern-hits'), 40, WHITE, topleft=(self.size(24), self.size(18)))
        hits = data.get('hits') or {}
        current = data['players'][data['current']]
        cx, cy, rad = self.size(240), self.size(160), self.size(82)
        most = max([count for count in hits.values()] + [1])
        rings = (('S', 0.12, 0.58), ('T', 0.58, 0.66), ('S', 0.66, 0.92), ('D', 0.92, 1.0))
        for index, number in enumerate(BOARD):
            a0, a1 = math.radians(index * 18 - 99), math.radians(index * 18 - 81)
            for ring, r0, r1 in rings:
                count = hits.get(f'{ring}{number}', 0)
                base = (40, 40, 46) if ring == 'S' else (70, 70, 78)
                shade = tuple(int(b + (c - b) * (0.25 + 0.75 * count / most)) for b, c in zip(base, current['color'][:3])) if count else base
                points = [(cx + rad * r0 * math.cos(a0), cy + rad * r0 * math.sin(a0))]
                points += [(cx + rad * r1 * math.cos(a0 + (a1 - a0) * k / 4), cy + rad * r1 * math.sin(a0 + (a1 - a0) * k / 4)) for k in range(5)]
                points.append((cx + rad * r0 * math.cos(a1), cy + rad * r0 * math.sin(a1)))
                pygame.draw.polygon(picture, shade, points)
                pygame.draw.polygon(picture, (20, 20, 24), points, 1)
        bull = hits.get('SB', 0) + hits.get('DB', 0)
        color = tuple(int(70 + (c - 70) * (0.25 + 0.75 * bull / most)) for c in current['color'][:3]) if bull else (70, 70, 78)
        pygame.draw.circle(picture, color, (cx, cy), int(rad * 0.12))
        for index, number in enumerate(BOARD):
            angle = math.radians(index * 18 - 90)
            self.text(picture, number, 18, GREY, center=(cx + rad * 1.14 * math.cos(angle), cy + rad * 1.14 * math.sin(angle)))
        best = data.get('best_number')
        if best is not None:
            self.text(picture, best[0], 26, GREY, topleft=(self.size(18), self.size(206)))
            self.text(picture, best[1], 36, GOLD, topleft=(self.size(18), self.size(236)))
        return picture

    def draw_corner(self, now):
        box = self.corner_box()
        self.screen.blit(self.base, box, box)
        elapsed = now - self.corner_since
        if elapsed >= CORNER_TIME:
            self.corner_view = 1 - self.corner_view
            self.corner_since = now
            elapsed = 0
        shown = self.corner_picture(self.corner_view)
        self.corner_fading = elapsed < FADE_TIME
        if elapsed < FADE_TIME:
            old = self.corner_picture(1 - self.corner_view)
            self.see_through(old, int(255 * (1 - elapsed / FADE_TIME)))
            self.see_through(shown, int(255 * elapsed / FADE_TIME))
            self.screen.blit(old, box.topleft)
        self.screen.blit(shown, box.topleft)
        return box

    # ------------------------------------------------------------------ the billboard of the zaps
    def billboard_faces(self):
        '''
        Between his score and his darts, if he can zap someone : a face for each player he can zap,
        and his finish (written there else) ; nothing if he can zap nobody
        '''
        zaps = self.data.get('zaps') or []
        if not zaps or self.data.get('end'):
            return []
        faces = [('zap', index) for index in range(len(zaps))]
        if self.data['players'][self.data['current']].get('checkout'):
            faces.insert(0, ('finish', 0))
        return faces

    def billboard_rect(self):
        card = self.card_rect()
        current = self.data['players'][self.data['current']]
        left = self.card_layout(card, current)['score_left']
        return pygame.Rect(left, card.y + self.size(352), card.right - left - self.size(30), self.size(104))

    def billboard_picture(self, view):
        ''' A face of the billboard, opaque (the card under it) : made once for what the game shows '''
        cached = self.boards.get(view)
        if cached is None:
            box = self.billboard_rect()
            cached = self.base.subsurface(box).copy()
            if view != 'blank':
                self.billboard_face(cached, view)
            self.boards[view] = cached
        return cached

    def billboard_face(self, picture, view):
        local = picture.get_rect()
        lang = self.display.lang
        current = self.data['players'][self.data['current']]
        zaps = self.data.get('zaps') or []
        if view[0] == 'zap':
            victim = zaps[view[1]]
            color = tuple(victim['color'][:3])
            title = lang.translate('modern-zap-who')
            hits = victim['hits'][:3]
        else:
            victim = None
            color = GOLD
            title = lang.translate('modern-finish')
            hits = [hit.strip() for hit in str(current.get('checkout', '')).split('/')[0].split()][:3] \
                or [str(current.get('checkout', ''))]
        self.panel(picture, local, PANEL, 235, self.size(20), color, self.size(4))
        # The segments, on the right ; the question (a flash before it), on the left ; the player between
        pill_w, pill_h, gap = self.size(118), self.size(66), self.size(12)
        right = local.right - self.size(18)
        for number, hit in enumerate(reversed(hits)):
            pill = pygame.Rect(right - (number + 1) * pill_w - number * gap, local.centery - pill_h // 2, pill_w, pill_h)
            self.panel(picture, pill, color, 235, self.size(16))
            self.fit_text(picture, hit, 44, (20, 20, 20) if victim is None else WHITE, pill_w - self.size(12), center=pill.center)
        pills_left = right - len(hits) * pill_w - (len(hits) - 1) * gap
        x, y = self.size(20), local.centery - self.size(21)
        bolt = [(x + self.size(16), y), (x + self.size(2), y + self.size(24)), (x + self.size(12), y + self.size(24)),
                (x + self.size(6), y + self.size(42)), (x + self.size(24), y + self.size(16)), (x + self.size(14), y + self.size(16)),
                (x + self.size(22), y)]
        pygame.draw.polygon(picture, GOLD if victim is not None else color, bolt)
        room = pills_left - x - self.size(36) - self.size(20)
        if victim is None:
            self.fit_text(picture, title, 40, GOLD, room, midleft=(x + self.size(36), local.centery))
        else:
            title_rect = self.fit_text(picture, title, 36, GOLD, int(room * 0.48), midleft=(x + self.size(36), local.centery))
            radius = self.size(34)
            center = (title_rect.right + self.size(24) + radius, local.centery)
            self.avatar(picture, victim['avatar'], center, radius, color, self.size(4))
            name_left = center[0] + radius + self.size(16)
            width = max(self.size(40), pills_left - name_left - self.size(16))
            self.fit_text(picture, victim['name'], 36, WHITE, width, bottomleft=(name_left, local.centery + self.size(4)))
            self.text(picture, victim['score'], 30, GREY, topleft=(name_left, local.centery + self.size(2)))
        faces = self.billboard_faces()
        if len(faces) > 1:
            for number, face in enumerate(faces):
                spot = (local.centerx + int((number - (len(faces) - 1) / 2) * self.size(18)), local.bottom - self.size(11))
                pygame.draw.circle(picture, WHITE if face == view else (90, 90, 100), spot, self.size(4))

    def billboard_due(self, now):
        faces = self.billboard_faces()
        if self.board_view not in faces and (faces or self.board_view not in (None, 'blank')):
            return True
        return len(faces) > 1 and now - self.board_since >= ZAP_TIME

    def draw_billboard(self, now):
        ''' The billboard : its face, or two faces while it turns (strip by strip) ; its rect, None if nothing to draw '''
        faces = self.billboard_faces()
        if self.board_view is None and not faces:
            return None
        box = self.billboard_rect()
        if self.board_view not in faces:
            # (it comes : turned from the card without it ; it goes : turned back to it)
            previous = self.board_view if self.board_view in faces or self.board_view in (None, 'blank') else 'blank'
            self.board_previous = 'blank' if previous is None else previous
            self.board_view = faces[0] if faces else 'blank'
            self.board_since = now
            if self.change is not None:
                # (the card of a new player : shown whole at the end of the change, not turned)
                self.board_previous = None
        elif self.billboard_due(now):
            self.board_previous = self.board_view
            self.board_view = faces[(faces.index(self.board_view) + 1) % len(faces)]
            self.board_since = now
        elapsed = now - self.board_since
        self.board_turning = self.board_previous is not None and elapsed < FLIP_TIME
        if self.board_turning:
            self.flip(self.billboard_picture(self.board_previous), self.billboard_picture(self.board_view), box, elapsed)
        else:
            self.board_previous = None
            self.screen.blit(self.billboard_picture(self.board_view), box.topleft)
            if self.board_view == 'blank':
                self.board_view = None
        return box

    def flip(self, old, new, box, elapsed):
        '''
        The faces of the billboard turned strip by strip (one after the other, from the left) : in
        each strip the old face goes away to the left, narrower and darker, the new one comes from
        the right
        '''
        width, height = box.size
        turn = FLIP_TIME - FLIP_DELAY * (FLIP_STRIPS - 1)
        for strip in range(FLIP_STRIPS):
            x0 = width * strip // FLIP_STRIPS
            x1 = width * (strip + 1) // FLIP_STRIPS
            part = x1 - x0
            progress = ease(max(0.0, min(1.0, (elapsed - FLIP_DELAY * strip) / turn)))
            going = int(round(part * (1 + math.cos(math.pi * progress)) / 2))
            coming = part - going
            for picture, x, shown, light in ((old, x0, going, 1 - 0.65 * progress), (new, x0 + going, coming, 0.35 + 0.65 * progress)):
                if shown <= 0:
                    continue
                piece = picture.subsurface(pygame.Rect(x0, 0, part, height))
                if shown != part:
                    piece = pygame.transform.scale(piece, (shown, height))
                else:
                    piece = piece.copy()
                if light < 0.99:
                    level = int(255 * light)
                    piece.fill((level, level, level), special_flags=pygame.BLEND_MULT)
                self.screen.blit(piece, (box.x + x, box.y))
            if 0 < going < part:
                pygame.draw.line(self.screen, (10, 10, 12), (box.x + x0 + going, box.y), (box.x + x0 + going, box.y + height - 1), max(1, self.size(2)))

    # ------------------------------------------------------------------ the others, the teams
    def others_slots(self, data=None):
        ''' The cards of the others (their names in the order shown, their rects) '''
        data = data or self.data
        players = data['players']
        order = players[data['current'] + 1:] + players[:data['current']]
        if not order:
            return []
        if len(order) <= 3:
            width, gap = self.size(450), self.size(30)
            total = len(order) * width + (len(order) - 1) * gap
            left = self.rect(440, 0, 0, 0).x + (self.rect(440, 0, W - 480, 0).width - total) // 2
        else:
            gap = self.size(14)
            width = (self.rect(440, 0, W - 480, 0).width - gap * (len(order) - 1)) // len(order)
            left = self.rect(440, 0, 0, 0).x
        top = self.rect(0, BOTTOM_TOP, 0, 0).y
        return [(player['name'], pygame.Rect(left + index * (width + gap), top, width, self.size(BOTTOM_HEIGHT))) for index, player in enumerate(order)]

    def slot_of(self, data, name, previous):
        ''' Where the player who now plays was shown before (his small card), else the bottom middle '''
        if previous.get('teams'):
            return self.rect(440 + 700, BOTTOM_TOP, 1, BOTTOM_HEIGHT)
        for slot_name, rect in self.others_slots(previous):
            if slot_name == name:
                return rect
        return self.rect(W // 2, BOTTOM_TOP, 1, BOTTOM_HEIGHT)

    def others(self, surface):
        by_name = {player['name']: player for player in self.data['players']}
        slots = self.others_slots()
        wide = len(slots) <= 3
        for name, rect in slots:
            player = by_name[name]
            self.panel(surface, rect, border=player['color'], width=self.size(3), radius=self.size(24 if wide else 20))
            if wide:
                self.avatar(surface, player['avatar'], (rect.x + self.size(105), rect.centery), self.size(70), player['color'], self.size(6))
                self.fit_text(surface, player['name'], 44, WHITE, rect.width - self.size(290), topleft=(rect.x + self.size(205), rect.y + self.size(26)))
                self.text(surface, player['score'], 96, WHITE, topleft=(rect.x + self.size(205), rect.y + self.size(76)))
                self.rank_chip(surface, (rect.right - self.size(50), rect.y + self.size(44)), player['rank'], player['color'])
            else:
                self.avatar(surface, player['avatar'], (rect.centerx, rect.y + self.size(54)), self.size(40), player['color'], self.size(5))
                self.fit_text(surface, player['name'], 28, WHITE, rect.width - self.size(16), center=(rect.centerx, rect.y + self.size(114)))
                self.text(surface, player['score'], 56, WHITE, center=(rect.centerx, rect.y + self.size(162)))
                self.rank_chip(surface, (rect.right - self.size(30), rect.y + self.size(24)), player['rank'], player['color'], 22)

    def team_chip(self, surface, card, current):
        team = self.data['teams'][current['team']]
        chip = pygame.Rect(card.right - self.size(300), card.y + self.size(30), self.size(260), self.size(56))
        self.panel(surface, chip, team['color'], 230, chip.height // 2)
        self.fit_text(surface, team['label'], 36, WHITE, chip.width - self.size(80), midleft=(chip.x + self.size(22), chip.centery))
        mates = [self.data['players'][index] for index in team['members'] if self.data['players'][index]['name'] != current['name']]
        for offset, mate in enumerate(mates[:2]):
            self.avatar(surface, mate['avatar'], (chip.right - self.size(30 + 46 * offset), chip.centery), self.size(22), mate['color'], self.size(3))

    def team_rects(self):
        return [self.rect(440, BOTTOM_TOP, 700, BOTTOM_HEIGHT), self.rect(1180, BOTTOM_TOP, 700, BOTTOM_HEIGHT)]

    def teams(self, surface):
        data = self.data
        lang = self.display.lang
        for team, rect in zip(data['teams'], self.team_rects()):
            self.panel(surface, rect, border=team['color'], width=self.size(4), radius=self.size(24))
            head = pygame.Rect(rect.x, rect.y, rect.width, self.size(46))
            layer = pygame.Surface(head.size, pygame.SRCALPHA)
            pygame.draw.rect(layer, tuple(team['color'][:3]) + (200,), layer.get_rect(),
                             border_top_left_radius=self.size(24), border_top_right_radius=self.size(24))
            surface.blit(layer, head.topleft)
            self.text(surface, team['label'], 34, WHITE, midleft=(rect.x + self.size(22), head.centery))
            self.text(surface, lang.translate('modern-total').replace('{n}', str(team['total'])), 34, WHITE,
                      midright=(rect.right - self.size(22), head.centery))
            members = team['members']
            width = (rect.width - self.size(12) * (len(members) + 1)) // max(1, len(members))
            for index, member in enumerate(members):
                player = data['players'][member]
                cell = pygame.Rect(rect.x + self.size(12) + index * (width + self.size(12)), rect.y + self.size(56), width, rect.height - self.size(68))
                frozen = player.get('frozen')
                if member == data['current']:
                    self.panel(surface, cell, player['color'], 60, self.size(16), player['color'], 3)
                self.avatar(surface, player['avatar'], (cell.x + self.size(60), cell.centery), self.size(44), FREEZE if frozen else player['color'], self.size(5))
                self.fit_text(surface, player['name'], 32, WHITE, cell.width - self.size(220), topleft=(cell.x + self.size(116), cell.y + self.size(10)))
                self.text(surface, player['score'], 64, FREEZE if frozen else WHITE, topleft=(cell.x + self.size(116), cell.y + self.size(44)))
                if frozen:
                    chip = pygame.Rect(cell.right - self.size(92), cell.y + self.size(10), self.size(82), self.size(34))
                    self.panel(surface, chip, FREEZE, 230, chip.height // 2)
                    self.text(surface, lang.translate('modern-frozen'), 26, (10, 30, 60), center=chip.center)

    def freeze_spots(self):
        ''' The frozen players : the cell of each in its team and why (text) '''
        data = self.data
        spots = []
        if not data.get('teams'):
            return spots
        for team, rect in zip(data['teams'], self.team_rects()):
            members = team['members']
            width = (rect.width - self.size(12) * (len(members) + 1)) // max(1, len(members))
            for index, member in enumerate(members):
                player = data['players'][member]
                if player.get('frozen') and player.get('frozen_why'):
                    cell = pygame.Rect(rect.x + self.size(12) + index * (width + self.size(12)), rect.y + self.size(56), width, rect.height - self.size(68))
                    spots.append((cell, player['frozen_why']))
        return spots

    def draw_freeze(self, now):
        ''' Why a player is frozen : written under his name, it comes and goes (every 6 s) '''
        rects = []
        phase = ((now - self.freeze_since) % FREEZE_TIME) / FREEZE_TIME
        alpha = int(255 * max(0.0, math.sin(phase * math.pi * 2)) ) if phase < 0.5 else 0
        for cell, why in self.freeze_spots():
            zone = pygame.Rect(cell.x + self.size(116), cell.bottom - self.size(34), cell.width - self.size(124), self.size(30))
            self.screen.blit(self.base, zone, zone)
            if alpha > 0:
                picture = self.display.get_font(self.size(24)).render(why, True, FREEZE)
                if picture.get_width() > zone.width:
                    picture = pygame.transform.smoothscale(picture, (zone.width, max(1, int(picture.get_height() * zone.width / picture.get_width()))))
                picture.set_alpha(alpha)
                self.screen.blit(picture, picture.get_rect(midleft=zone.midleft))
            rects.append(zone)
        return rects

    # ------------------------------------------------------------------ zapped
    def prepare_shake(self):
        '''
        The cards which will shake : each one as drawn, a little wider (what is around it), and the
        background alone under it (from the screen : only the background is on it yet)
        '''
        margin = self.size(SHAKE_AMPLITUDE) + self.size(6)
        # (up and down too : the strip over the cards is under the race, empty there)
        cards = []
        if self.data.get('teams'):
            # In teams : the panel of the team of the zapped player
            players = self.data['players']
            slots = [(name, rect) for team, rect in zip(self.data['teams'], self.team_rects())
                     for name in [players[member]['name'] for member in team['members']]]
            seen = set()
            slots = [(name, rect) for name, rect in slots
                     if name in self.shake['names'] and tuple(rect) not in seen and not seen.add(tuple(rect))]
        else:
            slots = self.others_slots()
        for name, rect in slots:
            if name in self.shake['names']:
                zone = rect.inflate(margin * 2, margin * 2).clip(self.screen.get_rect())
                cards.append((zone, self.base.subsurface(zone).copy(), self.screen.subsurface(zone).copy()))
        self.shake['cards'] = cards
        if not cards:
            self.shake = None

    def draw_shake(self, now):
        ''' The cards of the zapped players : shaken every way, less and less '''
        shake = self.shake
        if shake is None:
            return []
        progress = (now - shake['start']) / SHAKE_TIME
        offset = (0, 0)
        if progress < 1:
            reach = self.size(SHAKE_AMPLITUDE) * math.sqrt(1 - progress)
            offset = (int(reach * math.sin(progress * SHAKE_WAVES[0] * 2 * math.pi)),
                      int(reach * 0.8 * math.sin(progress * SHAKE_WAVES[1] * 2 * math.pi + 0.7)))
        else:
            self.shake = None
        rects = []
        for zone, picture, under in shake.get('cards', []):
            self.screen.blit(under, zone)
            self.screen.set_clip(zone)
            try:
                self.screen.blit(picture, (zone.x + offset[0], zone.y + offset[1]))
            finally:
                self.screen.set_clip(None)
            rects.append(zone)
        return rects

    # ------------------------------------------------------------------ the next player
    def card_picture(self, data):
        ''' The big card of the player who played, as shown, for the change of player '''
        card = self.card_rect()
        if self.screen is None:
            return None
        try:
            return self.screen.subsurface(card).copy()
        except ValueError:
            return None

    def draw_change(self, now):
        '''
        The player who played : the frame of his card shrinks, his avatar goes down ; the next one :
        the frame of his card grows from his small card to the big one, his avatar going to its place ;
        then the whole card. Only the edges of the frames and the avatars change from an image to the
        next (little to draw and to send : smooth on a Pi 3)
        '''
        card = self.card_rect()
        change = self.change
        progress = ease((now - change['start']) / CHANGE_TIME)
        change['frames'] = change.get('frames', 0) + 1
        steps = [time.perf_counter()]
        current = self.data['players'][self.data['current']]
        if 'final' not in change:
            # The screen at its end (the big card whole, its score, the race, the corner) ; the same
            # without the big card (its background only) : under the frames which move
            final = self.base.copy()
            self.draw_score_on(final)
            screen, self.screen = self.screen, final
            try:
                self.draw_race(now)
                self.draw_corner(now)
                self.draw_billboard(now)
            finally:
                self.screen = screen
            change['final'] = final
            empty = final.copy()
            backdrop = change.get('backdrop')
            if backdrop is not None:
                empty.blit(backdrop, card, card)
                # (the new small card of the player who played : shown once his card has shrunk to it)
                end = change['to']
                if end.width > 1:
                    slot = end.inflate(self.size(8), self.size(8)).clip(pygame.Rect(0, end.y - self.size(2), *self.screen.get_size()))
                    empty.blit(backdrop, slot, slot)
            change['empty'] = empty
            self.screen.blit(empty, (0, 0))
            change['drawn'] = [pygame.Rect(0, 0, *self.screen.get_size())]
        final = change['final']
        if progress >= 1:
            spent = change.get('spent', [])
            self.display.logs.debug(f"Moderne : change of player shown in {change.get('frames', 0)} images "
                                    f"(an image : {int(sum(spent) / max(1, len(spent)) * 1000)} ms to draw, "
                                    f"{int(change.get('sent', 0) / max(1, len(spent)) * 1000)} ms to send)")
            region = pygame.Rect(0, card.y, self.screen.get_width(), self.screen.get_height() - card.y)
            self.change = None
            self.screen.blit(final, region, region)
            self.draw_race(now)
            self.draw_corner(now)
            self.draw_webcam(load=False)
            self.draw_freeze(now)
            return region
        # What the last image drew : put back as it is under the frames
        for rect in change['drawn']:
            self.screen.blit(change['empty'], rect, rect)
        drawn = []
        border = self.size(5)
        radius = self.size(36)
        # The old card : its frame shrinks to his new small card (the end of the list), his avatar
        # going to its place in it
        old = change['old_player']
        end = change['to']
        shrink = pygame.Rect(
            int(card.x + (end.x - card.x) * progress), int(card.y + (end.y - card.y) * progress),
            max(2, int(card.width + (end.width - card.width) * progress)),
            max(2, int(card.height + (end.height - card.height) * progress)))
        drawn += self.frame(shrink, old['color'], border, min(radius, shrink.height // 2))
        wide = end.width > self.size(300)
        end_center = (end.x + self.size(105), end.centery) if wide else (end.centerx, end.y + self.size(54))
        end_radius = self.size(70 if wide else 40)
        start_old = (card.x + self.size(280), card.centery - self.size(30))
        old_center = (int(start_old[0] + (end_center[0] - start_old[0]) * progress),
                      int(start_old[1] + (end_center[1] - start_old[1]) * progress))
        old_radius = max(4, int(self.size(200) + (end_radius - self.size(200)) * progress))
        drawn.append(self.moving_avatar(old['avatar'], old_center, old_radius, old['color']))
        # The new card : its frame grows from where the player was, his avatar goes to its place
        source = change['from']
        grow = pygame.Rect(
            int(source.x + (card.x - source.x) * progress), int(source.y + (card.y - source.y) * progress),
            max(2, int(source.width + (card.width - source.width) * progress)),
            max(2, int(source.height + (card.height - source.height) * progress)))
        drawn += self.frame(grow, current['color'], border, min(radius, grow.height // 2))
        layout = self.card_layout(card, current)
        target = layout.get('avatar') or layout['webcam'].center
        start_center = (source.x + self.size(105), source.centery)
        center = (int(start_center[0] + (target[0] - start_center[0]) * progress), int(start_center[1] + (target[1] - start_center[1]) * progress))
        new_radius = max(4, int(self.size(70) + (self.size(200) - self.size(70)) * progress))
        drawn.append(self.moving_avatar(current['avatar'], center, new_radius, current['color']))
        steps.append(time.perf_counter())
        if change['frames'] == 1:
            self.display.logs.debug(f"Moderne : first image of the change {int((steps[1] - steps[0]) * 1000)} ms")
        else:
            change.setdefault('spent', []).append(steps[1] - steps[0])
        sent = self.merged(change['drawn'] + drawn)
        change['drawn'] = drawn
        return sent

    @staticmethod
    def merged(rects, slack=1.3):
        '''
        Rects joined when their union is hardly bigger than them (each one sent to the screen costs)
        '''
        rects = [pygame.Rect(rect) for rect in rects if rect.width > 0 and rect.height > 0]
        joined = True
        while joined:
            joined = False
            for i in range(len(rects)):
                for j in range(i + 1, len(rects)):
                    union = rects[i].union(rects[j])
                    if union.width * union.height <= (rects[i].width * rects[i].height + rects[j].width * rects[j].height) * slack:
                        rects[i] = union
                        del rects[j]
                        joined = True
                        break
                if joined:
                    break
        return rects

    def frame(self, rect, color, border, radius):
        '''
        The rounded frame of a card in motion ; the strips of its edges (what to send to the screen)
        '''
        pygame.draw.rect(self.screen, color, rect, border, border_radius=radius)
        # The four edges (the width of the line), the four rounded corners
        line = border + 2
        corner = radius + 2
        strips = [pygame.Rect(rect.x, rect.y - 1, rect.width, line), pygame.Rect(rect.x, rect.bottom - line + 1, rect.width, line),
                  pygame.Rect(rect.x - 1, rect.y, line, rect.height), pygame.Rect(rect.right - line + 1, rect.y, line, rect.height)]
        for x, y in ((rect.x - 1, rect.y - 1), (rect.right - corner + 1, rect.y - 1),
                     (rect.x - 1, rect.bottom - corner + 1), (rect.right - corner + 1, rect.bottom - corner + 1)):
            strips.append(pygame.Rect(x, y, corner, corner))
        return strips

    def moving_avatar(self, path, center, radius, color):
        '''
        An avatar of a moving card (made from the big one, quickly) ; its rect
        '''
        ring = max(2, self.size(6))
        self.avatar(self.screen, path, center, radius, color, ring, moving=True)
        rect = pygame.Rect(0, 0, (radius + ring + 2) * 2, (radius + ring + 2) * 2)
        rect.center = center
        return rect

    def opaque_scale(self, picture, size):
        '''
        A picture made to this size in the format of the screen (no transparency by pixel : laid fast)
        '''
        target = pygame.Surface(size)
        try:
            target = target.convert()
            return pygame.transform.scale(picture, size, target)
        except (pygame.error, ValueError):
            return self.opaque(pygame.transform.scale(picture, size))

    def draw_score_on(self, surface):
        rect, middle = self.score_rect()
        self.text(surface, self.data['players'][self.data['current']]['big'], 300, WHITE, center=(middle, self.score_y()))

    # ------------------------------------------------------------------ the memories, « Appuyez... »
    def active(self):
        return not self.suspended and self.data is not None and self.display.idle_hook == self.tick

    def take_memory(self, picture, duration_ms):
        '''
        A photo of the memories (from the thread of the webcam) : shown in the card, the avatar small
        on its edge, then the avatar again. False : not shown here (a window shows it)
        '''
        if not self.active() or self.data['players'][self.data['current']].get('webcam'):
            return False
        try:
            duration = max(1.5, float(duration_ms) / 1000)
        except (TypeError, ValueError):
            duration = 3.0
        self.memory = {'picture': picture, 'duration': duration, 'start': None}
        return True

    def memory_geometry(self):
        '''
        Where the photo of a memory goes : centred on the avatar (which shrinks to its right edge) ;
        the zone drawn again holds the photo, the big avatar and its glow, the small avatar
        '''
        card = self.card_rect()
        start = (card.x + self.size(280), card.centery - self.size(30))
        target = pygame.Rect(0, 0, self.size(560), self.size(420))
        target.center = (card.x + self.size(320), start[1])
        small = max(self.size(48), target.height // 7)
        end = (target.right, target.bottom - small - self.size(24))
        big = pygame.Rect(0, 0, self.size(460), self.size(460))
        big.center = start
        tiny = pygame.Rect(0, 0, (small + self.size(10)) * 2, (small + self.size(10)) * 2)
        tiny.center = end
        zone = target.union(big).union(tiny).inflate(self.size(8), self.size(8)).clip(card.inflate(-self.size(10), -self.size(10)))
        return zone, target, start, small, end

    def memory_zone(self):
        return self.memory_geometry()[0]

    def draw_memory(self, now):
        '''
        The photo grows where the avatar was, the avatar shrinks to its right edge ; held ; back
        '''
        memory = self.memory
        zone = self.memory_zone()
        self.screen.blit(self.base, zone, zone)
        if memory is None:
            return zone
        elapsed = now - memory['start']
        grow = 0.4
        if elapsed < grow:
            progress = ease(elapsed / grow)
        elif elapsed < grow + memory['duration']:
            progress = 1.0
        elif elapsed < 2 * grow + memory['duration']:
            progress = 1 - ease((elapsed - grow - memory['duration']) / grow)
        else:
            self.memory = None
            return zone
        current = self.data['players'][self.data['current']]
        card = self.card_rect()
        # The avatar of the base hidden under the colour of the card
        fill = self.base.get_at((card.x + self.size(20), card.bottom - self.size(20)))
        pygame.draw.rect(self.screen, fill, zone, border_radius=self.size(20))
        zone, target, start_center, small, end_center = self.memory_geometry()
        width = max(2, int(target.width * progress))
        height = max(2, int(target.height * progress))
        photo = pygame.Rect(0, 0, width, height)
        photo.center = (int(start_center[0] + (target.centerx - start_center[0]) * progress),
                        int(start_center[1] + (target.centery - start_center[1]) * progress))
        # The photo cut to the rounded corners of its frame
        corner = max(1, min(self.size(20), photo.width // 2, photo.height // 2))
        picture = pygame.Surface(photo.size, pygame.SRCALPHA)
        picture.blit(pygame.transform.scale(memory['picture'], photo.size), (0, 0))
        mask = pygame.Surface(photo.size, pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, int(255 * min(1.0, progress * 1.5))), mask.get_rect(), border_radius=corner)
        picture.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        self.screen.blit(picture, photo.topleft)
        pygame.draw.rect(self.screen, current['color'], photo, max(1, int(self.size(6) * progress)), border_radius=corner)
        radius = int(self.size(200) + (small - self.size(200)) * progress)
        center = (int(start_center[0] + (end_center[0] - start_center[0]) * progress),
                  int(start_center[1] + (end_center[1] - start_center[1]) * progress))
        self.avatar(self.screen, current['avatar'], center, radius, current['color'], max(self.size(6), int(self.size(12) * (1 - progress))),
                    moving=True)
        return zone

    def show_press(self, text, seconds=None):
        '''
        « Appuyez... » (Screen.press_player) : across the card, a finger pressing a button ; « Retirez
        les fléchettes » with a time (seconds) : the time left going round instead. False : not shown
        here
        '''
        if not self.active():
            return False
        self.press = {'text': text, 'start': time.monotonic(), 'seconds': seconds}
        rect = self.draw_press(time.monotonic())
        self.display.update_screen(rect_array=[rect])
        self.take_samples()
        return True

    def press_zone(self):
        ''' Across the whole card of the player, in the middle of its height '''
        card = self.card_rect()
        zone = pygame.Rect(0, 0, card.width - self.size(40), self.size(250))
        zone.center = card.center
        return zone

    def hand(self, x, tip):
        '''
        A hand pointing down, the tip of its index at (x, tip) : the index, the palm with the other
        fingers folded (their knuckles), the thumb
        '''
        skin, line = (245, 222, 195), (110, 80, 60)
        width = max(1, self.size(2))
        finger = pygame.Rect(x - self.size(12), tip - self.size(62), self.size(24), self.size(62))
        palm = pygame.Rect(x - self.size(14), tip - self.size(104), self.size(66), self.size(52))
        thumb = pygame.Rect(x - self.size(32), tip - self.size(96), self.size(26), self.size(40))
        for shape, radius in ((thumb, 12), (palm, 16)):
            pygame.draw.rect(self.screen, skin, shape, border_radius=self.size(radius))
            pygame.draw.rect(self.screen, line, shape, width, border_radius=self.size(radius))
        # The folded fingers : three knuckles at the bottom of the palm
        for index in range(3):
            knuckle = (palm.x + self.size(30 + index * 13), palm.bottom - self.size(6))
            pygame.draw.circle(self.screen, skin, knuckle, self.size(9))
            pygame.draw.circle(self.screen, line, knuckle, self.size(9), width)
        pygame.draw.rect(self.screen, skin, finger, border_radius=self.size(12))
        pygame.draw.rect(self.screen, line, finger, width, border_radius=self.size(12))
        nail = pygame.Rect(finger.x + self.size(5), finger.bottom - self.size(18), finger.width - self.size(10), self.size(12))
        pygame.draw.rect(self.screen, (255, 238, 228), nail, border_radius=self.size(5))

    def wrap(self, text, size, width):
        font = self.display.get_font(self.size(size))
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
        return lines

    def draw_press(self, now):
        zone = self.press_zone()
        self.screen.blit(self.base, zone, zone)
        if self.press is None:
            return zone
        current = self.data['players'][self.data['current']]
        # Opaque : the darts under it not seen through
        card = self.card_rect()
        pygame.draw.rect(self.screen, self.base.get_at((card.x + self.size(20), card.bottom - self.size(20))), zone, border_radius=self.size(26))
        self.panel(self.screen, zone, (0, 0, 0), 150, self.size(26), current['color'], self.size(4))
        seconds = self.press.get('seconds')
        if seconds:
            self.countdown(zone, current, now, seconds)
        else:
            self.press_button(zone, current, now)
        # The text, which breathes : on one line over the whole width left (a little smaller if it
        # must), on two lines only if it would be too small
        width = zone.width - self.size(100) - (self.size(260) if seconds else self.press_width(zone))
        size = 64
        while size > 48 and self.display.get_font(self.size(size)).size(str(self.press['text']))[0] > width:
            size -= 2
        if self.display.get_font(self.size(size)).size(str(self.press['text']))[0] <= width:
            lines = [str(self.press['text'])]
        else:
            size = 60
            lines = self.wrap(self.press['text'], size, width)[:2]
        breath = round(0.75 + 0.25 * math.sin((now - self.press['start']) * 3), 1)
        color = tuple(int(255 * breath + c * (1 - breath)) for c in (180, 180, 180))
        step = self.size(size * 1.12)
        top = zone.centery - (len(lines) - 1) * step // 2
        for row, line in enumerate(lines):
            self.text(self.screen, line, size, color, midleft=(zone.x + self.size(40), top + row * step))
        return zone

    def countdown(self, zone, current, now, seconds):
        ''' The time left to take the darts out : a ring which empties, the seconds in it '''
        left = max(0.0, seconds - (now - self.press['start']))
        center = (zone.right - self.size(140), zone.centery)
        radius = self.size(84)
        pygame.draw.circle(self.screen, (55, 55, 62), center, radius, self.size(14))
        if left > 0:
            box = pygame.Rect(0, 0, radius * 2, radius * 2)
            box.center = center
            start = math.pi / 2
            pygame.draw.arc(self.screen, current['color'], box, start, start + 2 * math.pi * left / seconds, self.size(14))
        self.text(self.screen, int(math.ceil(left)), 80, WHITE, center=center)

    def press_frames(self, height):
        ''' The frames of the finger pressing the button, at this height (None : no image) '''
        if self.press_cache is not None and self.press_cache[0] == height:
            return self.press_cache[1]
        frames = None
        try:
            from include import cpaths    # pylint: disable=import-outside-toplevel
            sheet = pygame.image.load(os.path.join(cpaths.ROOT_DIR, 'images', PRESS_SHEET)).convert_alpha()
            width = sheet.get_width() // PRESS_FRAMES
            size = (max(1, int(width * height / sheet.get_height())), height)
            frames = [pygame.transform.smoothscale(sheet.subsurface(pygame.Rect(index * width, 0, width, sheet.get_height())), size)
                      for index in range(PRESS_FRAMES)]
        except (pygame.error, OSError, ValueError, ImportError):
            frames = None
        self.press_cache = (height, frames)
        return frames

    def press_height(self, zone):
        return min(zone.height - self.size(30), self.size(160))

    def press_width(self, zone):
        frames = self.press_frames(self.press_height(zone))
        return frames[0].get_width() if frames else self.size(260)

    def press_button(self, zone, current, now):
        frames = self.press_frames(self.press_height(zone))
        if frames:
            index = int((now - self.press['start']) / PRESS_FRAME_TIME) % len(frames)
            frame = frames[index]
            self.screen.blit(frame, frame.get_rect(midright=(zone.right - self.size(30), zone.centery)))
            return
        # (no image : a button and a finger drawn, which presses it once a second)
        cycle = (now - self.press['start']) % 1.0
        pressed = max(0.0, math.sin(cycle * math.pi * 2)) ** 2
        radius = self.size(52)
        button = (zone.right - self.size(140), zone.centery + self.size(46))
        ring = (now - self.press['start']) % 1.0
        halo = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(halo, tuple(current['color'][:3]) + (int(160 * (1 - ring)),), (radius * 2, radius * 2),
                           int(radius + radius * ring), max(2, self.size(6)))
        self.screen.blit(halo, halo.get_rect(center=button))
        pygame.draw.circle(self.screen, (60, 60, 66), (button[0], button[1] + self.size(8)), radius)
        face = (200, 35, 35) if pressed < 0.5 else (150, 25, 25)
        pygame.draw.circle(self.screen, face, (button[0], button[1] + int(self.size(8) * pressed)), int(radius * (1 - 0.06 * pressed)))
        tip = button[1] - radius + self.size(8) + int(self.size(14) * pressed)
        self.hand(button[0], tip)

    # ------------------------------------------------------------------ the turns of the reading
    def sample_points(self):
        width, height = self.screen.get_size()
        return [(int(width * (i + 0.5) / 16), int(height * (j + 0.5) / 9)) for i in range(16) for j in range(9)]

    def take_samples(self):
        try:
            self.samples = [self.screen.get_at(point) for point in self.sample_points()]
        except (IndexError, pygame.error):
            self.samples = None

    def covered(self):
        ''' Something else drew on the screen since our last image (a message, a band) '''
        if self.samples is None:
            return True
        try:
            return any(self.screen.get_at(point) != sample for point, sample in zip(self.sample_points(), self.samples))
        except (IndexError, pygame.error):
            return True

    def covered_at(self):
        ''' Where the screen changed (for the log) '''
        try:
            return [point for point, sample in zip(self.sample_points(), self.samples or []) if self.screen.get_at(point) != sample][:6]
        except (IndexError, pygame.error):
            return 'unknown'

    def tick(self):
        '''
        A turn of the reading of the inputs : the animations go on (nothing drawn if the screen was
        covered since our last image)
        '''
        if self.suspended or self.data is None or self.screen is None:
            return
        if self.screen is not self.display.screen or self.covered():
            self.suspended = True
            self.display.logs.debug(f"Moderne : screen covered, animations stopped until it is drawn again "
                                    f"({'another surface' if self.screen is not self.display.screen else self.covered_at()})")
            return
        now = time.monotonic()
        spent, self.last_tick = now - self.last_tick, now
        rects = []
        if self.change is not None:
            drawn = self.draw_change(now)
            rects.extend(drawn if isinstance(drawn, list) else [drawn])
        else:
            # The score : it rolls and swells, bursts, or breathes (still under the band of « Appuyez »)
            # (it breathes at 12 images a second : the processor stays free to read the darts)
            score_now = False
            memory_now = False
            if self.score_anim is not None or self.burst is not None                     or (self.press is None and self.memory is None and now - self.score_drawn >= 0.08):
                self.score_drawn = now
                score_now = True
                rects.append(self.draw_score(now))
            if self.has_ties():
                self.angle = (self.angle + TIE_SPEED * min(spent, 0.2)) % 360
            # (drawn once more after a move : its last image is the end of it)
            if self.race_moving or self.has_ties():
                rects.append(self.draw_race(now))
            if now - self.corner_since >= CORNER_TIME or self.corner_fading:
                rects.append(self.draw_corner(now))
            webcam = self.draw_webcam(load=True)
            if webcam is not None:
                rects.append(webcam)
            if self.freeze_spots():
                rects.extend(self.draw_freeze(now))
            if self.shake is not None:
                rects.extend(self.draw_shake(now))
            if self.memory is not None:
                if self.memory.get('start') is None:
                    self.memory['start'] = now
                # Held still : drawn again only if the score was drawn over its edge
                elapsed = now - self.memory['start']
                held = 0.4 <= elapsed < 0.4 + self.memory['duration']
                if not held or not self.memory.get('held') or score_now:
                    self.memory['held'] = held
                    rects.append(self.draw_memory(now))
                    memory_now = True
            if self.press is not None:
                rects.append(self.draw_press(now))
            elif self.board_turning or self.billboard_due(now) or (self.board_view is not None and (score_now or memory_now)):
                # (over the bottom of the score and of the memory, drawn just before : drawn again after them)
                drawn = self.draw_billboard(now)
                if drawn is not None:
                    rects.append(drawn)
        # (not while something moves : between images, a photo held still is fine)
        moving = self.memory is not None and not self.memory.get('held')
        if self.warm and self.change is None and self.score_anim is None and self.burst is None and self.shake is None and not moving:
            kind, value, size = self.warm.pop(0)
            if kind == 'avatar':
                self.avatar_picture(value, size)
            else:
                key = (value, self.size(size), WHITE)
                if key not in self.text_cache:
                    self.text_cache[key] = self.display.get_font(self.size(size)).render(value, True, WHITE)
        if rects:
            sent = time.perf_counter()
            self.display.update_screen(rect_array=rects)
            if self.change is not None:
                self.change['sent'] = self.change.get('sent', 0) + time.perf_counter() - sent
            self.take_samples()
