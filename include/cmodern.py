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
import re
import threading
import time

import pygame

from include import cemotes, cshapes


def video_playing():
    ''' A video of the game being played (include/cvideos.py) '''
    try:
        from include import cvideos    # pylint: disable=import-outside-toplevel
        return cvideos.playing()
    except Exception:    # pylint: disable=broad-except
        return False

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
# The effects of a dart (instead of the band of the segment of the classic display) : the box of the
# dart swells and shines in the colour of what it hit (the colours of the band), a value which
# changed flies away (+N / -N)
# The texts kept made, at most (bytes of their pictures) : a big score of 300 is about 0.5 MB, the
# figures counted by its animation were all kept (Treasure, three players, darts in a hurry : the game
# took 250 MB more in 90 s and froze a Pi Zero 2)
TEXT_CACHE_BYTES = 16 * 1024 * 1024
HIT_FX_COLORS ={'S': (96, 220, 255), 'D': (163, 230, 53), 'T': (255, 186, 32), 'B': (255, 72, 72), 'MISS': (230, 40, 40)}
POP_TIME = 0.65
FLOAT_TIME = 1.3
# (images at least : on a Pi 3 busy with the score which rolls and bursts, an effect slows down
# rather than jumps)
POP_FRAMES = 10
FLOAT_FRAMES = 14
# The ring of a player of another borne who is heard
TALKING_COLOR = (60, 220, 90)
# A memory taken in an online game, said on the webcam : its flash, the whole
FLASH_TIME = 0.45
SNAP_TIME = 2.2
SNAP_LATE = 5          # seconds after which it is not said any more
FLOAT_GOOD = (120, 255, 150)
FLOAT_BAD = (255, 110, 110)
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
# The pills of the options which do not hold at the top : a group after the other, each shown this
# long (seconds), a fade between them
OPTION_PAGE_TIME = 5.0
OPTION_FADE = 0.4
# The animation of « Appuyez... » : a finger pressing the button (images/modern_press.png, its frames side by side)
PRESS_SHEET = 'modern_press.png'
PRESS_FRAMES = 9
# (the buttons on the screen asked : the band itself is touched, a finger on a screen)
TOUCH_SHEET = 'modern_press_touch.png'
# The buttons on the screen (onscreenbuttons), in the bar at the top, free on every screen of game :
# Retour (a dart taken back) and Joueur suivant on the left, Quitter on the right
TOUCH_BACK = 'modern_back.png'
TOUCH_SIDE = 84
TOUCH_NEXT = (34, 140, 70)
TOUCH_QUIT = (180, 30, 30)
PRESS_FRAME_TIME = 0.16
# The cards of the others at the bottom : under the race (its dots which turn stay over them)
BOTTOM_TOP = 822
BOTTOM_HEIGHT = 198


def ease(value):
    value = max(0.0, min(1.0, value))
    return 1 - (1 - value) ** 3

# A player of an online game who has left : before the file of his avatar (drawn in grey), his colour
GONE = 'gone:'
GONE_COLOR = (95, 95, 102)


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
        self.text_bytes = 0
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
        self.remote_shown = None
        self.freeze_since = time.monotonic()
        self.previous = None
        self.memory = None
        # The photos of the memories come one after the other (two darts in a row : both seen)
        self.memory_queue = []
        # An online game : a photo or a clip being taken, said on the webcam ('kind', 'start')
        self.snap = None
        self.snap_asked = None
        self.press = None
        # The places to touch : {key read by the game : rect} (touch_buttons, show_press)
        self.touch_zones = {}
        self.corner_fading = False
        self.race_moving = False
        self.press_cache = None
        self.burst = None
        self.shake = None
        self.corners = {}
        self.score_drawn = 0.0
        self.warm = []
        self.preloaded = {}
        # The effects of the darts : where the darts of the volley and the values of the players are
        # drawn (filled while the screen is drawn), the effects playing
        self.dart_spots = {}
        self.fx_spots = {}
        self.pops = []
        self.floats = []
        # The avatars of the players of the other bornes, where their webcam is shown (note_face), and what
        # is shown now there
        self.faces = []
        self.live_asked = 0.0
        self.faces_shown = {}

    # ------------------------------------------------------------------ scale
    def setup_scale(self):
        width, height = self.display.screen.get_size()
        # A screen taller than wide : a page of its own (1080 x 1920), not the landscape page stretched
        self.portrait = height > width
        self.W, self.H = (H, W) if self.portrait else (W, H)
        self.sx, self.sy = width / self.W, height / self.H
        self.s = min(self.sx, self.sy)
        # Where the design starts on the screen (a piece of a landscape screen placed on the portrait
        # page : include/cmoderngames.py draw_pieces)
        self.ox = self.oy = 0

    def wide_others(self):
        ''' How many cards of the others are drawn wide at most (more : narrow cards) '''
        return 2 if getattr(self, 'portrait', False) else 3

    def avatar_spot(self, card):
        ''' The middle of the big avatar in the card : on the left, or at the top in portrait '''
        if getattr(self, 'portrait', False):
            return (card.centerx, card.y + self.size(245))
        return (card.x + self.size(280), card.centery - self.size(30))

    def rect(self, x, y, w, h):
        return pygame.Rect(int(self.ox + x * self.sx), int(self.oy + y * self.sy), max(1, int(w * self.sx)), max(1, int(h * self.sy)))

    def point(self, x, y):
        return int(self.ox + x * self.sx), int(self.oy + y * self.sy)

    def design_x(self, pixel):
        ''' A place across the screen (pixels) in the design '''
        return (pixel - self.ox) / self.sx

    def size(self, value):
        return max(1, int(value * self.s))

    # ------------------------------------------------------------------ drawing helpers
    def text(self, surface, value, size, color, **where):
        key = (str(value), self.size(size), tuple(color))
        picture = self.text_cache.get(key)
        if picture is None:
            picture = self.display.get_font(self.size(size)).render(str(value), True, color)
            self.keep_text(key, picture)
        rect = picture.get_rect(**where)
        surface.blit(picture, rect)
        return rect

    def keep_text(self, key, picture):
        ''' A text kept made : all forgotten when they take more than TEXT_CACHE_BYTES '''
        weight = picture.get_width() * picture.get_height() * picture.get_bytesize()
        if self.text_bytes + weight > TEXT_CACHE_BYTES or len(self.text_cache) > 1500:
            # (the heights measured stay : numbers, not pictures)
            heights = {name: kept for name, kept in self.text_cache.items() if not isinstance(kept, pygame.Surface)}
            self.text_cache.clear()
            self.text_cache.update(heights)
            self.text_bytes = 0
        self.text_cache[key] = picture
        self.text_bytes += weight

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
    def fast(cls, picture):
        '''
        A picture with a transparency by pixel made fast to lay, the same seen : opaque when it has no
        pixel see-through (most pictures of the games, the edges made 254 by the scale), with the
        colour not drawn when its pixels are either seen or not (pixel art). Laid 25 to 30 times faster
        on a Pi 3 (measured : a hero 274 x 500, 31 ms -> 1.1 ms). Kept as it is with soft edges
        '''
        if picture is None or not picture.get_flags() & pygame.SRCALPHA:
            return picture
        width, height = picture.get_size()
        mask = pygame.mask.from_surface(picture, 249)
        seen = mask.count()
        if seen == width * height:
            return picture.convert()
        if pygame.mask.from_surface(picture, 5).count() != seen:
            return picture
        # (no pixel of the colour not drawn in the picture : it would be a hole)
        if pygame.mask.from_threshold(picture, cls.KEY + (255,), (1, 1, 1, 255)).overlap_area(mask, (0, 0)):
            return picture
        flat = picture.convert()
        mask.invert()
        mask.to_surface(flat, setcolor=cls.KEY, unsetcolor=None)
        flat.set_colorkey(cls.KEY)
        return flat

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
            cshapes.rect(surface, border, rect, width, border_radius=radius)

    @classmethod
    def corner(cls, radius, color, alpha, index):
        ''' A quarter of a rounded panel (index : top left, top right, bottom left, bottom right) '''
        key = (radius, tuple(color[:3]), alpha, index)
        piece = cls.CORNERS.get(key)
        if piece is None:
            if cshapes.active() and radius >= 3:
                # (the quarter of a smooth rounded box, translucent : built once, kept here)
                from include import cmenustyle     # pylint: disable=import-outside-toplevel
                box = cmenustyle.smooth_box((radius * 2, radius * 2), tuple(color[:3]) + (alpha,), radius)
                piece = box.subsurface(pygame.Rect(0 if index in (0, 2) else radius, 0 if index in (0, 1) else radius, radius, radius)).copy()
            else:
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
            cshapes.circle(surface, self.mix(under, color, total), center, radius + self.size(step * 2))

    def avatar_picture(self, path, diameter):
        '''
        The avatar on its dark disc, flat (its round edge cut by the colorkey, the ring drawn over it
        hides it) : laid fast
        '''
        key = (path, diameter)
        picture = self.avatars.get(key)
        if picture is None:
            picture = self.flat((diameter, diameter))
            cshapes.circle(picture, (15, 15, 18), (diameter // 2, diameter // 2), diameter // 2)
            try:
                ready = self.preloaded.pop(key, None)
                if ready is None and path.startswith(GONE):
                    ready = pygame.transform.smoothscale(pygame.image.load(path[len(GONE):]).convert_alpha(), (diameter, diameter))
                    ready = pygame.transform.grayscale(ready)
                    ready.fill((120, 120, 125, 255), special_flags=pygame.BLEND_RGBA_MULT)
                elif ready is None:
                    ready = pygame.transform.smoothscale(pygame.image.load(path).convert_alpha(), (diameter, diameter))
                picture.blit(ready, (0, 0))
            except (pygame.error, OSError, TypeError, ValueError, AttributeError):
                pass
            picture.set_colorkey(self.KEY)
            if len(self.avatars) > 160:
                self.avatars.clear()
            self.avatars[key] = picture
        return picture

    def avatar(self, surface, path, center, radius, ring, ring_width=8, glow=False, moving=False, label=True):
        '''
        An avatar in its ring. moving : a size of an animation (each image its own) : made from the
        big avatar ready, quickly, and not kept (the avatars ready would be pushed out). label : « Parti »
        on the avatar of a player who has left (not on the cards, which say it across)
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
        # (a ring of an animation : its size changes at each image, a smooth image would be made each time)
        (pygame.draw if moving else cshapes).circle(surface, ring, center, radius + ring_width // 2, max(1, ring_width))
        if label and not moving and str(path).startswith(GONE):
            chip = pygame.Rect(0, 0, max(int(radius * 1.9), self.size(62)), max(int(radius * 0.62), self.size(26)))
            chip.center = (center[0], center[1] + radius * 2 // 3)
            self.panel(surface, chip, (85, 85, 92), 255, chip.height // 2)
            self.fit_text(surface, self.display.lang.translate('online-gone'), 24 if radius < self.size(60) else 34, WHITE, chip.width - self.size(10),
                          center=chip.center)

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
        elif others > self.wide_others():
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

    def grey_gone(self, players, cards=True):
        '''
        The players of an online game who have left : their colour and their avatar grey, « Parti » on it
        (see avatar) ; cards : their cards darkened too
        '''
        for player in players or []:
            if player.get('name') in self.display.left_players:
                player.update(gone=True, color=GONE_COLOR)
                if cards:
                    player.update(out=True, out_text=self.display.lang.translate('online-gone'))
                if player.get('avatar') and not str(player['avatar']).startswith(GONE):
                    player['avatar'] = GONE + str(player['avatar'])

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
        self.grey_gone(data['players'])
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
                and self.score_shown is not None and str(self.score_shown) != str(current['big']) and not data.get('end'):
            # (not at the end of the game : its menu is shown at once, no animation would end the roll, the
            # score stayed the one before the winning dart : 304 instead of 321 at 321 Zlip)
            self.score_anim = {'start': now, 'from': self.score_shown, 'to': current['big']}
            # The burst of the dart : bigger and gold for a volley of 100 or more
            try:
                volley = float(self.score_shown) - float(current['big'])
            except (TypeError, ValueError):
                volley = 0
            big = volley >= 100 or (current.get('volley') or 0) >= 100
            count = 110 if big else 60
            # (the particles of his colour, and white sparks : smaller, quicker)
            # (red when the score falls in a game where falling is a loss : Bulls, Kinito halved...)
            falling = (data.get('falling_red') and volley > 0) or (data.get('rising_red') and volley < 0)
            self.burst = {'start': now, 'color': (230, 40, 40) if falling else GOLD if big else current['color'], 'big': big and not falling,
                          'parts': [(random.uniform(0, 2 * math.pi), random.uniform(0.3, 1.0), random.uniform(4, 12), False) for _ in range(count)]
                          + [(random.uniform(0, 2 * math.pi), random.uniform(0.7, 1.25), random.uniform(2, 5), True) for _ in range(count // 3)]}
        else:
            self.score_anim = None
        self.score_shown = current['big']
        self.press = None
        # The players just zapped : their cards shake (zapped : True, or a count, a loss which grows :
        # zapped again, it shakes again)
        before = {player['name']: player.get('zapped') for player in (previous or {}).get('players', [])}
        fresh = [player['name'] for player in data['players']
                 if player.get('zapped') and player.get('zapped') != before.get(player['name'])]
        if fresh and self.change is None and not data.get('end'):
            self.shake = {'start': now, 'names': fresh}
        elif self.change is not None or data.get('end'):
            self.shake = None
        for player in data['players']:
            target = self.race_target(player['race'])
            shown = self.race.get(player['name'])
            if shown is None or data.get('end'):
                # (at the end of the game, at its place at once : no animation goes on under its menu)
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
        self.dart_spots, self.fx_spots = {}, {}
        self.faces, self.faces_shown = [], {}
        self.draw_static(self.base)
        self.start_effects(previous if self.change is None else None, data)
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
        self.effects_resume(now)
        steps = [int((later - earlier) * 1000) for earlier, later in zip(times, times[1:])]
        display.logs.debug(f"Moderne : drawn in {sum(steps)} ms (background {steps[0]}, still {steps[1]}, moving {steps[2]}, screen {steps[3]})")
        self.suspended = False
        display.modern_shown = self
        display.idle_hook = None if data.get('end') else self.tick
        # The avatars of all the players at the sizes they will take, made while the darts are waited
        # for (one at each turn of the reading) : the next player's card shown without waiting
        self.warm = [('avatar', player['avatar'], diameter) for player in data['players'] for diameter in self.avatar_sizes(data)
                     if (player['avatar'], diameter) not in self.avatars]
        # (and the big score and the big name of each : a text of 300 takes about 100 ms to make)
        small = (96, 44) if len(data['players']) <= 4 else (56, 28)
        self.warm += [('text', str(value), size) for player in data['players']
                      for value, size in ((player['big'], self.score_points()), (player['name'], 72), (player.get('small', player['score']), small[0]), (player['name'], small[1]))
                      if (str(value), self.size(size), WHITE) not in self.text_cache]
        # « Appuyez... » and the photos of the memories : shown here while the game is on
        display.modern_press = None if data.get('end') else self.show_press
        display.modern_memory_busy = None if data.get('end') else self.memory_busy
        try:
            from include import ccamera    # pylint: disable=import-outside-toplevel
            ccamera.MEMORY_SINK = None if data.get('end') else self.take_memory
            ccamera.MEMORY_NOTICE = self.take_notice if data.get('online') and not data.get('end') \
                and display.online_webcam() else None
        except ImportError:
            pass

    def draw_static(self, surface):
        data = self.data
        current = data['players'][data['current']]
        self.options_bar(surface)
        if 'progress' in self.layout():
            self.progression(surface, current)
        card = self.card_rect()
        self.panel(surface, card, border=current['color'], width=self.size(5), radius=self.size(36))
        if data.get('teams'):
            self.team_chip(surface, card, current)
        elif not self.hidden(data, 'rank'):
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
        self.draw_faces()
        self.draw_freeze(now)
        if self.memory is not None and self.memory.get('start') is not None:
            self.draw_memory(now)
        if self.press is None:
            self.draw_billboard(now)
        self.draw_pages(now, force=True)

    # ------------------------------------------------------------------ parts
    def options_bar(self, surface):
        '''
        The top : the pills of the options on the left, the round on the right, the name of the game
        in the middle ; moved between them (and narrower) when the pills need the room, and the
        pills shown a group after the other (OPTION_PAGE_TIME) when they do not hold all
        '''
        width = self.display.screen.get_width()
        gap, pad, height = self.size(14), self.size(36), self.size(56)
        left, right = self.touch_buttons(surface, self.size(40), width - self.size(40))
        right = self.chtimiss_room(right)
        round_text = '' if self.hidden(self.data, 'round') else str(self.data.get('round', '') or '')
        if round_text:
            self.text(surface, round_text, 46, GREY, midright=(right, self.size(54)))
            right -= self.display.get_font(self.size(46)).size(round_text)[0] + self.size(32)
        title = self.data.get('title')
        values = [] if self.hidden(self.data, 'options') else [str(value) for value in self.data.get('options') or []]
        font = self.display.get_font(self.size(36))
        title_width = min(self.display.get_font(self.size(50)).size(str(title))[0], int(width * 0.36)) if title else 0
        # (the room the name keeps at least when the pills push it)
        title_room = min(title_width, self.size(320)) + 2 * self.size(24) if title else 0
        room = max(self.size(200), right - left - title_room)
        widths = [min(font.size(value)[0] + pad, room) for value in values]
        total = sum(widths) + gap * max(0, len(widths) - 1)
        # The pills in groups which hold in the room (one group : all of them)
        pages, page, used = [], [], 0
        for index, (value, pill) in enumerate(zip(values, widths)):
            if page and used + gap + pill > room:
                pages.append(page)
                page, used = [], 0
            used += (gap if page else 0) + pill
            page.append((index, value, pill))
        if page:
            pages.append(page)
        end = left + max([sum(pill for _, _, pill in group) + gap * (len(group) - 1) for group in pages] or [0])
        if title:
            # In the middle of the screen if the pills leave it room, else between them and the round
            if not values or left + total + self.size(24) <= (width - title_width) // 2:
                self.fit_text(surface, title, 50, self.display.colorset['game-title2'][:3], int(width * 0.36), center=(width // 2, self.size(54)))
            else:
                free = pygame.Rect(end + self.size(24), 0, max(self.size(80), right - end - 2 * self.size(24)), 0)
                self.fit_text(surface, title, 50, self.display.colorset['game-title2'][:3], free.width, center=(free.centerx, self.size(54)))
        # The pictures of the groups : drawn in the base if one, else one after the other (draw_pages)
        zone = pygame.Rect(left, self.size(26), max(1, end - left), height)
        pictures = []
        for group in pages:
            picture = pygame.Surface(zone.size, pygame.SRCALPHA)
            x = 0
            for index, value, pill in group:
                rect = pygame.Rect(x, 0, pill, height)
                first = index == 0 and not title
                self.panel(picture, rect, (180, 30, 30) if first else (60, 60, 70), 220, rect.height // 2)
                self.fit_text(picture, value, 36, WHITE if first else (220, 220, 220), pill - self.size(24), center=rect.center)
                x = rect.right + gap
            pictures.append(picture)
        key = tuple(values)
        if getattr(self, 'option_key', None) != key:
            self.option_key, self.option_page, self.option_since = key, 0, time.monotonic()
        self.option_zone, self.option_pictures = zone, pictures
        self.option_page %= max(1, len(pictures))
        if len(pictures) == 1:
            surface.blit(pictures[0], zone.topleft)

    def chtimiss_room(self, right):
        '''
        The state of ChtiMISS (its sensor read during the game) : at the right end of the bar, at the
        right of the round, its widest place kept (the seconds left in it) ; what is left of the bar
        '''
        display = self.display
        detector = getattr(getattr(display, 'rpi', None), 'chtimiss', None)
        if detector is None or detector.process is None:
            display.chtimiss_spot = None
            return right
        badge = display.coins_badge()
        if badge is not None and badge.top < self.size(100) and badge.centerx > display.screen.get_width() * 2 // 3:
            # (the credits of the coin acceptor there : at their left)
            right = min(right, badge.left - self.size(20))
        width, height = display.chtimiss_size(0, self.size(40))
        display.chtimiss_spot = pygame.Rect(right - width, self.size(54) - height // 2, width, height)
        return right - width - self.size(20)

    def touch_buttons(self, surface, left, right):
        '''
        The buttons on the screen (data['touch']) in the bar at the top : Retour then Joueur suivant at
        its left end, Quitter at its right end ; gives what is left of the bar. The band « Retirez les
        fléchettes » is Joueur suivant too (show_press)
        '''
        # (a new one each time : what the game was given for the screen before is not changed)
        self.touch_zones = {}
        if not self.data.get('touch'):
            return left, right
        side, gap, middle = self.size(TOUCH_SIDE), self.size(16), self.size(54)
        # (the credits of the coin acceptor, shown over every screen : the buttons beside them)
        badge = self.display.coins_badge()
        if badge is not None and badge.top < self.size(100):
            if badge.centerx > surface.get_width() * 2 // 3:
                right = min(right, badge.left - self.size(20))
            elif badge.centerx < surface.get_width() // 3:
                left = max(left, badge.right + self.size(20))
        # (each place larger than its picture : the whole height of the bar)
        high = middle + side // 2 + self.size(6)
        back = pygame.Rect(left - self.size(10), middle - side // 2, side, side)
        picture = self.touch_picture(side)
        if picture is not None:
            surface.blit(picture, picture.get_rect(center=back.center))
        else:
            self.panel(surface, back, (60, 60, 70), 240, side // 2)
            self.arrow(surface, back, -1)
        following = back.move(side + gap, 0)
        disc = following.inflate(-self.size(12), -self.size(12))
        self.panel(surface, disc, TOUCH_NEXT, 240, disc.height // 2, WHITE, self.size(3))
        self.arrow(surface, disc, 1)
        # Quitter : its name, only a cross on a portrait page (narrower)
        label = self.display.lang.translate('exit')
        height = self.size(68)
        wide = height if getattr(self, 'portrait', False) else \
            min(self.size(260), self.display.get_font(self.size(36)).size(label)[0] + self.size(48))
        leave = pygame.Rect(right - wide + self.size(10), middle - height // 2, wide, height)
        self.panel(surface, leave, TOUCH_QUIT, 240, height // 2, WHITE, self.size(3))
        if getattr(self, 'portrait', False):
            half = self.size(14)
            for way in (-1, 1):
                cshapes.line(surface, WHITE, (leave.centerx - half, leave.centery - way * half),
                                 (leave.centerx + half, leave.centery + way * half), self.size(6))
        else:
            self.fit_text(surface, label, 36, WHITE, wide - self.size(30), center=leave.center)
        self.touch_zones['BACKUPBUTTON'] = pygame.Rect(back.x - gap, 0, side + gap + gap // 2, high)
        self.touch_zones['PLAYERBUTTON'] = pygame.Rect(back.right + gap // 2, 0, side + gap, high)
        self.touch_zones['GAMEBUTTON'] = pygame.Rect(leave.x - gap, 0, wide + 2 * gap, high)
        return following.right + self.size(20), leave.x - self.size(24)

    def arrow(self, surface, rect, way):
        ''' Two arrows : to the right (way 1), to the left (-1) '''
        half = rect.height // 5
        for shift in (-half // 2 - self.size(3), half // 2 + self.size(3)):
            middle = rect.centerx + shift
            cshapes.lines(surface, WHITE, False, [(middle - way * half // 2, rect.centery - half),
                                                      (middle + way * half // 2, rect.centery),
                                                      (middle - way * half // 2, rect.centery + half)], self.size(7))

    def touch_picture(self, side):
        ''' The picture of Retour at this size (None : no image), kept '''
        kept = getattr(self, 'touch_kept', None)
        if kept is None or kept[0] != side:
            try:
                from include import cpaths    # pylint: disable=import-outside-toplevel
                picture = pygame.image.load(os.path.join(cpaths.ROOT_DIR, 'images', TOUCH_BACK)).convert_alpha()
                kept = (side, pygame.transform.smoothscale(picture, (side, side)))
            except (pygame.error, OSError, ValueError, ImportError):
                kept = (side, None)
            self.touch_kept = kept
        return kept[1]

    def draw_pages(self, now, force=False):
        '''
        The groups of pills of the options, one after the other (a fade between them) ; their zone,
        None if nothing was drawn
        '''
        pictures = getattr(self, 'option_pictures', None) or []
        if len(pictures) < 2:
            return None
        elapsed = now - self.option_since
        if elapsed >= OPTION_PAGE_TIME + OPTION_FADE:
            self.option_page = (self.option_page + 1) % len(pictures)
            self.option_since, elapsed = now, 0.0
        fading = elapsed >= OPTION_PAGE_TIME
        if not force and not fading and getattr(self, 'option_drawn', None) == self.option_page:
            return None
        zone = self.option_zone
        self.screen.blit(self.base, zone, zone)
        if fading:
            progress = (elapsed - OPTION_PAGE_TIME) / OPTION_FADE
            old = pictures[self.option_page].copy()
            old.fill((255, 255, 255, int(255 * (1 - progress))), special_flags=pygame.BLEND_RGBA_MULT)
            new = pictures[(self.option_page + 1) % len(pictures)].copy()
            new.fill((255, 255, 255, int(255 * progress)), special_flags=pygame.BLEND_RGBA_MULT)
            self.screen.blit(old, zone.topleft)
            self.screen.blit(new, zone.topleft)
            self.option_drawn = None
        else:
            self.screen.blit(pictures[self.option_page], zone.topleft)
            self.option_drawn = self.option_page
        return zone

    def progression(self, surface, current):
        ''' The gauge and the volleys (either can be hidden : the volleys from the left, or the gauge in a narrower column) '''
        layout = self.layout()
        box = layout['progress']
        self.panel(surface, box)
        lang = self.display.lang
        self.fit_text(surface, lang.translate('modern-progress'), 40, WHITE, box.width - self.size(40), topleft=(box.x + self.size(24), box.y + self.size(18)))
        gauge = pygame.Rect(box.x + self.size(28), box.y + self.size(80), self.size(34), box.height - self.size(110))
        if layout['volleys']:
            self.volleys(surface, current, box, gauge if layout['gauge'] else pygame.Rect(box.x, gauge.y, 0, gauge.height))
        if not layout['gauge']:
            return
        cshapes.rect(surface, (55, 55, 62), gauge, border_radius=gauge.width // 2)
        done = max(0.0, min(1.0, self.data.get('gauge', 0.0)))
        filled = pygame.Rect(gauge.x, gauge.bottom - int(gauge.height * done), gauge.width, int(gauge.height * done))
        if filled.height > 0:
            cshapes.rect(surface, current['color'], filled, border_radius=gauge.width // 2)
        self.text(surface, self.data.get('gauge_start', ''), 26, GREY, midleft=(gauge.right + self.size(8), gauge.bottom - self.size(12)))
        self.text(surface, self.data.get('gauge_end', ''), 26, GREY, midleft=(gauge.right + self.size(8), gauge.y + self.size(12)))
        # The white dot at the end of what is done (inside the bar, its rounded ends included)
        dot_y = max(gauge.y + gauge.width // 2, min(gauge.bottom - gauge.width // 2, filled.y + gauge.width // 2))
        cshapes.circle(surface, WHITE, (gauge.centerx, dot_y), self.size(12))

    def volleys(self, surface, current, box, gauge):
        ''' His last volleys beside the gauge (as many as the panel holds) '''
        volleys = self.data.get('volleys') or []
        rows = max(1, (box.height - self.size(100)) // self.size(80))
        start = gauge.right + self.size(50) if gauge.width else box.x + self.size(20)
        for row, (label, darts, total, highlighted) in enumerate(volleys[-rows:]):
            y = box.y + self.size(84 + row * 80)
            line = pygame.Rect(start, y - self.size(6), box.right - start - self.size(20), self.size(70))
            if highlighted:
                self.panel(surface, line, current['color'], 70, self.size(14))
            self.text(surface, label, 30, GREY, topleft=(line.x + self.size(10), y + self.size(2)))
            spot = (line.right - self.size(10), y + self.size(30))
            if isinstance(total, bool):
                # (a volley won or lost : a check or a cross, drawn : not every font has them)
                self.mark(surface, total, (spot[0] - self.size(22), spot[1]), self.size(18))
                taken = spot[0] - self.size(44)
            elif isinstance(total, tuple):
                taken = self.text(surface, total[0], 44, total[1], midright=spot).left
            else:
                taken = self.text(surface, total, 44, GOLD if isinstance(total, int) and total >= 100 else WHITE, midright=spot).left
            # (the darts up to the total : three treble 20 ran into « 180 »)
            self.fit_text(surface, darts, 28, WHITE if highlighted else (200, 200, 200), taken - line.x - self.size(20),
                          topleft=(line.x + self.size(10), y + self.size(32)))

    def mark(self, surface, good, center, half):
        ''' A green check (good) or a red cross, drawn around center '''
        x, y = center
        width = max(3, half // 3)
        if good:
            cshapes.lines(surface, (40, 210, 90), False, [(x - half, y), (x - half // 3, y + half * 2 // 3), (x + half, y - half * 2 // 3)], width)
        else:
            cshapes.line(surface, (230, 50, 50), (x - half * 3 // 4, y - half * 3 // 4), (x + half * 3 // 4, y + half * 3 // 4), width)
            cshapes.line(surface, (230, 50, 50), (x - half * 3 // 4, y + half * 3 // 4), (x + half * 3 // 4, y - half * 3 // 4), width)

    def card_layout(self, card, current):
        ''' Where the avatar (or the webcam), the name and the score go in the card '''
        if getattr(self, 'portrait', False):
            # Portrait : the avatar (or the webcam) and the name at the top, the score under them, the width of the card
            if current.get('webcam'):
                cam = pygame.Rect(0, 0, self.size(560), self.size(420))
                cam.midtop = (card.centerx, card.y + self.size(36))
                name = cam.bottom + self.size(50)
                return {'webcam': cam, 'name': (card.centerx, name), 'score_left': card.x, 'score_top': name + self.size(50)}
            spot = self.avatar_spot(card)
            name = spot[1] + self.size(265)
            return {'avatar': spot, 'name': (card.centerx, name), 'score_left': card.x, 'score_top': name + self.size(50)}
        if current.get('webcam'):
            cam = pygame.Rect(0, 0, self.size(560), self.size(420))
            cam.center = (card.x + self.size(320), card.centery - self.size(30))
            return {'webcam': cam, 'name': (cam.centerx, card.bottom - self.size(70)), 'score_left': cam.right + self.size(60)}
        return {'avatar': self.avatar_spot(card), 'name': (card.x + self.size(280), card.bottom - self.size(62)),
                'score_left': card.x + self.size(560)}

    def card_content(self, surface, card, current, with_score=True):
        layout = self.card_layout(card, current)
        if 'avatar' in layout:
            self.avatar(surface, current['avatar'], layout['avatar'], self.size(200), current['color'], self.size(12), glow=True)
            self.note_face(surface, current, layout['avatar'], self.size(200))
        else:
            self.webcam_frame(surface, layout['webcam'], current)
        self.fit_text(surface, current['name'], 72, WHITE, card.width - self.size(80) if 'score_top' in layout else self.size(520), center=layout['name'])
        left = layout['score_left']
        middle = (left + card.right) // 2
        if current.get('checkout') and not self.billboard_faces():
            self.fit_text(surface, current['checkout'], 54, GOLD, card.right - left - self.size(40), center=(middle, self.darts_top() - self.size(65)))
        dart = min(self.size(170), (card.right - left - self.size(140)) // 3)
        start = middle - (dart * 3 + self.size(60)) // 2
        darts = [] if self.hidden(self.data, 'darts') else (current.get('darts') or [None, None, None])[:3]
        for index, value in enumerate(darts):
            rect = pygame.Rect(start + index * (dart + self.size(30)), card.bottom - self.size(125), dart, int(dart * 0.62))
            filled = value is not None
            self.panel(surface, rect, current['color'] if filled else PANEL, 235 if filled else 180, self.size(16), None if filled else GREY, 2)
            self.text(surface, value if filled else '·', rect.height * 0.62 / self.s, WHITE if filled else GREY, center=rect.center)
            if current is self.data['players'][self.data['current']]:
                self.note_dart(index, rect, value)
        self.card_info(surface, card, current)
        if with_score:
            self.text(surface, current['big'], self.score_points(), WHITE, center=(middle, self.score_y()))

    def info_rect(self):
        '''
        The informations of the game (current['info'] : its columns of the classic display), at the top
        of the score column, left of the rank (or of the team) ; None : none
        '''
        current = self.data['players'][self.data['current']]
        if not current.get('info'):
            return None
        card = self.card_rect()
        layout = self.card_layout(card, current)
        if 'score_top' in layout:
            # (portrait : under the name, the width of the card)
            return pygame.Rect(card.x + self.size(30), layout['score_top'], card.width - self.size(60), self.size(60))
        left = layout['score_left']
        right = card.right - self.size(330 if self.data.get('teams') else 130)
        return pygame.Rect(left, card.y + self.size(26), max(self.size(100), right - left), self.size(60))

    def card_info(self, surface, card, current):
        ''' His informations of the game : « label value » pills, as many as the row holds '''
        row = self.info_rect()
        if row is None:
            return
        x = row.x
        for item in current['info']:
            label, value, image = self.info_parts(item)
            label_pic = self.display.get_font(self.size(28)).render(str(label), True, GREY) if label else None
            value_pic = self.display.get_font(self.size(40)).render(str(value), True, WHITE) if str(value) != '' else None
            image_pic = self.item_picture(image, row.height - self.size(12)) if image else None
            parts = [pic for pic in (label_pic, image_pic, value_pic) if pic is not None]
            if not parts:
                continue
            width = sum(pic.get_width() for pic in parts) + self.size(12) * (len(parts) - 1) + self.size(36)
            if x + width > row.right:
                break
            pill = pygame.Rect(x, row.y, width, row.height)
            self.panel(surface, pill, PANEL, 235, row.height // 2, current['color'], 2)
            left = pill.x + self.size(18)
            for pic in parts:
                surface.blit(pic, pic.get_rect(midleft=(left, pill.centery)))
                left += pic.get_width() + self.size(12)
            x = pill.right + self.size(14)

    @staticmethod
    def info_parts(item):
        ''' An information of the game : (label, value) or (label, value, picture) ; the picture None if none '''
        item = tuple(item)
        return (item[0] if item else '', item[1] if len(item) > 1 else '', item[2] if len(item) > 2 and item[2] else None)

    def score_top(self):
        ''' The top of the room of the score : under his informations of the game, if any '''
        row = self.info_rect()
        if row is not None:
            return row.bottom + self.size(6)
        card = self.card_rect()
        return self.card_layout(card, self.data['players'][self.data['current']]).get('score_top', card.y)

    def score_rect(self):
        card = self.card_rect()
        current = self.data['players'][self.data['current']]
        left = self.card_layout(card, current)['score_left']
        if self.billboard_faces():
            # (the billboard under it : from the top of the card (or his informations) to the billboard)
            top = max(card.y + self.size(8), self.score_top())
            return pygame.Rect(left, top, card.right - left - self.size(20), self.billboard_rect().y - top), (left + card.right) // 2
        top = max(self.figures_y() - self.size(165), self.score_top())
        return pygame.Rect(left, top, card.right - left - self.size(20), self.figures_y() + self.size(165) - top), (left + card.right) // 2

    def darts_top(self):
        ''' The top of his darts in the card (without them : near its bottom) '''
        card = self.card_rect()
        return card.bottom - self.size(125 if not self.hidden(self.data, 'darts') else 20)

    def score_points(self):
        '''
        The size of the big score : 300, smaller when the billboard leaves less room for its figures
        (a tall billboard : Treasure), so that they are never cut
        '''
        if not self.billboard_faces():
            return 300
        room = self.billboard_rect().y - self.score_top()
        height = self.figures()[0]
        need = height * (1 + BREATH) + self.size(12)
        return 300 if room >= need else max(120, int(300 * room / need))

    def figures(self):
        '''
        The figures of the font at 300 points : (their height, how far their middle is under the
        middle of their text) ; from 59 over to 31 under, according to the font
        '''
        key = ('figures', self.size(300))
        kept = self.text_cache.get(key)
        if kept is None:
            picture = self.display.get_font(self.size(300)).render('0123456789', True, WHITE)
            drawn = picture.get_bounding_rect()
            kept = (drawn.height, drawn.centery - picture.get_height() // 2)
            self.text_cache[key] = kept
        return kept

    def figures_y(self):
        '''
        The middle of the figures of the big score : under the top of the card ; with the billboard,
        halfway between the top of the card and the billboard
        '''
        top = self.score_top()
        if self.billboard_faces():
            return (top + self.billboard_rect().y) // 2
        # (the same share of the card over the darts as in a game of 01 : 225 of 465)
        return top + (self.darts_top() - top) * 225 // 465 - self.size(10)

    def score_y(self):
        ''' The middle of the text of the big score, so that its figures are at figures_y '''
        return self.figures_y() - self.figures()[1] * self.score_points() // 300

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
            points = self.size(self.score_points())
            key = (str(value), points, WHITE)
            picture = self.text_cache.get(key)
            if picture is None:
                picture = self.display.get_font(points).render(str(value), True, WHITE)
                # (not the figures counted by the animation : each is seen once)
                if self.score_anim is None:
                    self.keep_text(key, picture)
            if abs(scale - 1.0) > 0.002:
                picture = pygame.transform.smoothscale(picture, (max(1, int(picture.get_width() * scale)), max(1, int(picture.get_height() * scale))))
            place = picture.get_rect(center=center)
            # What the big value is, when it is not a score (« à viser ») : small, on its right ; the
            # figures moved left when it would go out of the card (« x12  x5 » of Shoot-out)
            note = self.data['players'][self.data['current']].get('big_note')
            lines = []
            if note:
                font, limit = self.display.get_font(self.size(40)), rect.right - self.size(10)
                lines = [str(note)]
                start = place.copy()
                for layout in ([str(note)], str(note).split('  ')):
                    # (still too wide : the multipliers one under the other, « x12 » over « x5 »)
                    lines = [line for line in layout if line]
                    width = max(font.size(line)[0] for line in lines)
                    place = start.copy()
                    over = place.right + self.size(16) + width - limit
                    if over > 0:
                        place.x -= max(0, min(over, place.x - rect.x))
                    if place.right + self.size(16) + width <= limit:
                        break
                room = limit - self.size(16) - width - place.x
                if place.right + self.size(16) + width > limit and room > self.size(80):
                    # (and still : the figures smaller, 25555 x15 went out of the screen)
                    picture = pygame.transform.smoothscale(picture, (room, max(1, picture.get_height() * room // picture.get_width())))
                    place = picture.get_rect(midleft=(place.x, center[1]))
            self.screen.blit(picture, place)
            if lines:
                # (beside the figures, a little under their middle : the billboard is under them)
                step = self.size(42)
                for row, line in enumerate(lines):
                    y = center[1] + self.size(50) - (len(lines) - 1 - row) * step
                    self.text(self.screen, line, 40, GREY, midleft=(place.right + self.size(16), y))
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
        cshapes.rect(surface, (20, 20, 24), rect, border_radius=self.size(26))
        cshapes.rect(surface, current['color'], rect, self.size(6), border_radius=self.size(26))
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
        if current['name'] in (self.display.remote_players or ()):
            return self.draw_remote(current, rect, inner, load)
        picture, new = self.webcam_raw(inner.size)
        snap = self.snap_step(time.monotonic())
        if picture is None or (load and not new and not snap):
            return None
        if snap:
            # (its frame thicker, the avatar on its edge : drawn again from the base at the end)
            self.screen.blit(self.base, rect, rect)
        self.lay_webcam(current, rect, inner, picture)
        if self.snap is not None:
            self.draw_flash(inner, self.size(20))
            cshapes.rect(self.screen, GOLD, rect, self.size(12), border_radius=self.size(26))
            self.snap_label((inner.centerx, inner.bottom - self.size(44)), inner.width - self.size(40))
            radius = max(self.size(48), rect.height // 7)
            self.avatar(self.screen, current['avatar'], (rect.right, rect.bottom - radius - self.size(24)), radius, current['color'], self.size(6))
        return rect

    def lay_webcam(self, current, rect, inner, picture):
        ''' An image of a webcam in its frame, the avatar over its right edge, « LIVE » '''
        mask = pygame.Surface(inner.size, pygame.SRCALPHA)
        cshapes.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=self.size(20))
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
        cshapes.circle(self.screen, (230, 30, 30), (tag.x + self.size(22), tag.centery), self.size(8))
        self.text(self.screen, 'LIVE', 30, WHITE, midleft=(tag.x + self.size(38), tag.centery))

    # ------------------------------------------------------------------ the webcams of the other bornes
    def draw_remote(self, current, rect, inner, load):
        '''
        The webcam of a player of another borne in the frame (include/cmedias.py), its border green while he
        is heard ; his avatar once he gives it no more
        '''
        medias = self.display.medias
        picture, number = medias.picture(current['name'], inner.size)
        state = (number, medias.talking(current['name']))
        if load and state == self.remote_shown:
            return None
        self.remote_shown = state
        self.screen.blit(self.base, rect, rect)
        if picture is None:
            self.avatar(self.screen, current['avatar'], inner.center, int(inner.height * 0.4), current['color'], self.size(8))
            return rect
        if state[1]:
            cshapes.rect(self.screen, TALKING_COLOR, rect, self.size(8), border_radius=self.size(26))
        self.lay_webcam(current, rect, inner, picture)
        return rect

    def note_face(self, surface, player, center, radius):
        ''' Where the avatar of a player of another borne is drawn : his webcam will be shown on it '''
        if surface is not self.base or player.get('gone') or radius < 12 or player.get('name') not in (self.display.remote_players or ()):
            return
        disc = pygame.Rect(center[0] - radius, center[1] - radius, radius * 2, radius * 2)
        if surface.get_clip().contains(disc):
            self.faces.append((player['name'], disc))

    def draw_faces(self):
        '''
        The webcams of the players of the other bornes on their avatars, where a new image came ; a green ring
        around the one who is heard. What changed
        '''
        medias, drawn = self.display.medias, []
        playing = self.playing_name()
        for index, (name, disc) in enumerate(self.faces):
            if not medias.shown_on(name, playing):
                continue
            picture, number = medias.picture(name, disc.size, disc=True)
            state = (number, medias.talking(name))
            if state == self.faces_shown.get(index, (0, False)):
                continue
            self.faces_shown[index] = state
            wide = max(3, disc.width // 18)
            zone = disc.inflate(wide * 4, wide * 4).clip(self.screen.get_rect())
            self.screen.blit(self.base, zone, zone)
            if picture is not None:
                self.screen.blit(picture, disc)
            if state[1]:
                cshapes.circle(self.screen, TALKING_COLOR, disc.center, disc.width // 2 + wide, wide)
            drawn.append(zone)
        return drawn

    # ------------------------------------------------------------------ a memory taken in an online game
    def take_notice(self, kind):
        '''
        A photo or a clip of the memories taken in an online game (from the thread of the webcam) : not
        shown, the webcam flashes and says it, from its next image (the screen of the dart is being
        drawn) ; nothing if the player is not filmed here any more then
        '''
        self.snap_asked = (kind, time.monotonic())
        return True

    def snap_step(self, now):
        ''' What is said of the memory taken has to be drawn again : its flash, its first image, its end '''
        # (asked from another thread : taken here, between two images)
        asked, self.snap_asked = self.snap_asked, None
        if asked is not None and now - asked[1] < SNAP_LATE:
            self.snap = {'kind': asked[0], 'start': now, 'step': None}
        snap = self.snap
        if snap is None:
            return False
        elapsed = now - snap['start']
        if elapsed >= SNAP_TIME:
            self.snap = None
            return True
        step = 'flash' if elapsed < FLASH_TIME else 'held'
        again = step == 'flash' or step != snap['step']
        snap['step'] = step
        return again

    def draw_flash(self, rect, radius):
        ''' The flash of the photo, fading '''
        strength = 1 - (time.monotonic() - self.snap['start']) / FLASH_TIME
        if strength <= 0:
            return
        flash = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(flash, (255, 255, 255, int(240 * min(1.0, strength))), flash.get_rect(), border_radius=radius)
        self.screen.blit(flash, rect.topleft)

    def snap_label(self, center, room):
        ''' « Photo » or « Vidéo », with a small camera '''
        text = self.display.lang.translate(f"modern-snap-{self.snap['kind']}")
        size = 34
        width = self.display.get_font(self.size(size)).size(text)[0] + self.size(96)
        pill = pygame.Rect(0, 0, min(width, room), self.size(56))
        pill.center = center
        cshapes.rect(self.screen, GOLD, pill, border_radius=pill.height // 2)
        dark = (24, 24, 28)
        body = pygame.Rect(pill.x + self.size(22), pill.centery - self.size(11), self.size(36), self.size(24))
        pygame.draw.rect(self.screen, dark, (body.x + self.size(10), body.y - self.size(5), self.size(16), self.size(8)))
        cshapes.rect(self.screen, dark, body, border_radius=self.size(5))
        cshapes.circle(self.screen, GOLD, body.center, self.size(8))
        cshapes.circle(self.screen, dark, body.center, self.size(4))
        self.text(self.screen, text, size, dark, midleft=(body.right + self.size(12), pill.centery))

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

    @staticmethod
    def hidden(data, part):
        '''
        A part the game does not show (data['hide'] : 'progress', 'gauge', 'volleys', 'corner',
        'stats', 'hits', 'race', 'darts', 'rank', 'options', 'round')
        '''
        return part in (data.get('hide') or ())

    def corner_views(self, data=None):
        ''' The views of the corner shown : 0 statistics, 1 segments hit '''
        data = data or self.data
        if self.hidden(data, 'corner'):
            return []
        return [view for view, part in ((0, 'stats'), (1, 'hits')) if not self.hidden(data, part)]

    def layout(self, data=None):
        '''
        Where the parts go (rects of the screen), from the parts shown : a part hidden gives its room
        to the others. On the left, the progression (gauge and volleys) over the corner, each the
        whole height without the other, the column narrower with the gauge alone, none without both ;
        on the right, the big card over the race and the cards of the others, the card taller
        without them. (A game of 01 with all its parts : the places it always had)
        '''
        data = data or self.data
        key = (self.display.screen.get_size(), tuple(sorted(data.get('hide') or ())), self.solo(data),
               bool(data.get('teams')))
        cached = getattr(self, 'layouts', {}).get(key)
        if cached is not None:
            return cached
        gauge = not self.hidden(data, 'progress') and not self.hidden(data, 'gauge')
        volleys = not self.hidden(data, 'progress') and not self.hidden(data, 'volleys')
        corner = bool(self.corner_views(data))
        if getattr(self, 'portrait', False):
            parts = self.portrait_layout(data, gauge, volleys, corner)
            if not hasattr(self, 'layouts') or len(self.layouts) > 20:
                self.layouts = {}
            self.layouts[key] = parts
            return parts
        column = 0 if not (gauge or volleys or corner) else (360 if volleys or corner else 150)
        parts = {'gauge': gauge, 'volleys': volleys}
        if gauge or volleys:
            parts['progress'] = self.rect(40, 110, column, 590 if corner else 910)
        if corner:
            top = 720 if gauge or volleys else 110
            parts['corner'] = self.rect(40, top, column, 1020 - top)
        left = 40 + column + 40 if column else 40
        width = W - 40 - left
        others = not self.solo(data)
        race = not self.hidden(data, 'race')
        if race and others:
            parts['race'], parts['race_y'], bottom = self.rect(left, 701, width, BOTTOM_TOP - 2 - 701), self.point(0, 754)[1], 700
        elif race:
            parts['race'], parts['race_y'], bottom = self.rect(left, 842, width, 178), self.point(0, 920)[1], 830
        else:
            # (a space between the big card and the cards of the others, as between the panels on the left)
            bottom = BOTTOM_TOP - 30 if others else 1020
        parts['card'] = self.rect(left, 110, width, bottom - 110)
        parts['middle'] = self.rect(left, BOTTOM_TOP, width, BOTTOM_HEIGHT)
        if not hasattr(self, 'layouts') or len(self.layouts) > 20:
            self.layouts = {}
        self.layouts[key] = parts
        return parts

    def portrait_layout(self, data, gauge, volleys, corner):
        '''
        The page in portrait (1080 x 1920) : from the top, the big card, the race, the cards of the
        others ; at the bottom, the progression and the corner side by side (the whole width for
        either alone) ; a part hidden gives its room to the big card
        '''
        width = self.W - 80
        parts = {'gauge': gauge, 'volleys': volleys}
        progress = gauge or volleys
        limit = 1860
        if progress or corner:
            top = 1500
            if self.display.game_type == 'online':
                # (the emotes and the buttons of an online game, at the bottom right : include/cemotes.py)
                width -= int(1080 * cemotes.PAD) - 10
            if progress and corner:
                half = (width - 20) // 2
                parts['progress'] = self.rect(40, top, half, limit - top)
                parts['corner'] = self.rect(40 + half + 20, top, width - half - 20, limit - top)
            else:
                parts['progress' if progress else 'corner'] = self.rect(40, top, width, limit - top)
            limit, width = top - 20, self.W - 80
        others = not self.solo(data)
        race = not self.hidden(data, 'race')
        parts['middle'] = self.rect(40, limit - BOTTOM_HEIGHT, width, BOTTOM_HEIGHT)
        bottom = limit - BOTTOM_HEIGHT - 10 if others else limit
        if race:
            height = 120 if others else 178
            parts['race'] = self.rect(40, bottom - height, width, height)
            parts['race_y'] = self.point(0, bottom - height + (53 if others else 78))[1]
            bottom -= height + 1
        elif others:
            bottom -= 20
        parts['card'] = self.rect(40, 110, width, bottom - 110)
        return parts

    def card_rect(self):
        ''' The big card of the player who plays (taller without the race, or alone) '''
        return self.layout()['card']

    def race_band(self):
        '''
        From under the card to the cards of the others : everything the dots cover (the circle of
        those at the same score, the glow of the one who plays), drawn again at each image ; None :
        no race in this game
        '''
        return self.layout().get('race')

    def race_ends(self):
        band = self.race_band()
        return band.x + self.size(70), band.right - self.size(80), self.layout()['race_y']

    def race_target(self, fraction):
        if self.race_band() is None:
            return 0.0
        left, right, _ = self.race_ends()
        return left + (right - left) * max(0.0, min(1.0, fraction))

    @staticmethod
    def race_now(state, now):
        progress = ease((now - state['start']) / GLIDE_TIME)
        return state['from'] + (state['to'] - state['from']) * progress

    def draw_race(self, now):
        band = self.race_band()
        if band is None:
            return None
        surface = self.screen
        surface.blit(self.base, band, band)
        left, right, y = self.race_ends()
        data = self.data
        self.text(surface, data.get('race_start', ''), 30, GREY, midright=(left - self.size(56), y))
        cshapes.line(surface, (70, 70, 80), (left, y), (right, y), self.size(10))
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
            cshapes.line(surface, (110, 110, 120), (x, y - self.size(12)), (x, y + self.size(12)), max(1, self.size(3)))
            label_y = y - self.size(30)
            near = [place for place in places if abs(place - x) < self.size(36)]
            if near:
                if any(places[place] > 1 for place in near):
                    continue    # (a circle of dots at the same score : no room over it)
                radius = self.size(30 if current_x in near else 22)
                label_y = y - radius - self.size(12)
            self.text(surface, mark, 22, (160, 160, 170) if near else (120, 120, 130), center=(x, label_y))
        # The finish : a chequered flag ; in a game without a goal (a ranking), the best score instead
        if data.get('race_end') is not None:
            self.text(surface, data['race_end'], 30, GOLD, midleft=(right + self.size(22), y))
        else:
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
                # More than 8 at the same place : the circle would go out of the band (only the band is
                # drawn again : what went over the card stayed on it) : flattened into an ellipse, as
                # wide, no higher than the band
                orbit = self.size((small + gap) / sine)
                orbit_y = min(orbit, self.size(48 - small))
                small = self.size(small)
                spots = [(x0 + orbit * math.cos(math.radians(self.angle + 360 * i / len(group))),
                          y + orbit_y * math.sin(math.radians(self.angle + 360 * i / len(group)))) for i in range(len(group))]
                pygame.draw.ellipse(surface, (90, 90, 100), pygame.Rect(int(x0) - orbit, y - orbit_y, orbit * 2, orbit_y * 2), 2)
            for player, (x, yy) in zip(group, spots):
                current = player['name'] == current_name
                radius = self.size(30 if current else 22) if small is None else small
                center = (int(x), int(yy))
                cshapes.circle(surface, player['color'], center, radius)
                cshapes.circle(surface, WHITE, center, radius, self.size(4 if current else 3))
                if player.get('team_color') is not None:
                    cshapes.circle(surface, player['team_color'], center, radius + self.size(8 if small is None else 3), self.size(5 if small is None else 3))
                if not self.hidden(data, 'rank'):
                    self.text(surface, player['rank'], radius * 1.3 / self.s, WHITE, center=(center[0], center[1] + 1))
        return band

    def has_ties(self):
        if self.race_band() is None:
            return False
        places = [round(self.race[player['name']]['to']) for player in self.data['players']]
        return len(places) != len(set(places))

    # ------------------------------------------------------------------ the corner : statistics / segments
    def corner_box(self):
        return self.layout().get('corner')

    def corner_boxes(self):
        '''
        The views of the corner and where : one at a time (they take turns), or the two one over the
        other when the corner is tall enough (the whole height : no progression)
        '''
        box = self.corner_box()
        views = self.corner_views()
        if box is None or not views:
            return []
        if len(views) == 2 and box.height >= self.size(620):
            gap = self.size(20)
            half = (box.height - gap) // 2
            return [(0, pygame.Rect(box.x, box.y, box.width, half)), (1, pygame.Rect(box.x, box.y + half + gap, box.width, box.height - half - gap))]
        return [(None, box)]

    def corner_picture(self, view, box=None):
        ''' A view of the corner : made once for what the game shows (self.corners, emptied by draw) '''
        box = box or self.corner_box()
        key = (view, tuple(box))
        cached = self.corners.get(key)
        if cached is None:
            cached = self.make_corner_picture(view, box)
            self.corners[key] = cached
        return cached.copy()

    def make_corner_picture(self, view, box):
        # Opaque : the base under it, then the panel (its fade : a transparency for the whole picture)
        picture = self.base.subsurface(box).copy()
        local = picture.get_rect()
        self.panel(picture, local)
        lang = self.display.lang
        data = self.data
        # (a taller corner : its lines further apart, the target in its middle)
        tall = max(1.0, local.height / self.size(300))
        views = self.corner_views()
        if len(views) > 1 and len(self.corner_boxes()) == 1:
            for index, shown in enumerate(views):
                cshapes.circle(picture, WHITE if shown == view else (90, 90, 100),
                                   (local.right - self.size(52) + index * self.size(24), self.size(40)), self.size(6))
        if view == 0:
            self.text(picture, lang.translate('modern-stats'), 40, WHITE, topleft=(self.size(24), self.size(18)))
            step = 42 * min(tall, 1.5)
            for row, (label, value, gold) in enumerate(data.get('stats') or []):
                y = self.size(74 + row * step)
                self.fit_text(picture, label, 32, GREY, local.width - self.size(140), topleft=(self.size(24), y))
                self.text(picture, value, 40, GOLD if gold else WHITE, midright=(local.right - self.size(24), y + self.size(18)))
            usual = data.get('usual')
            if usual is not None:
                label, value, better = usual
                y = self.size(74 + 4 * step + 4)
                cshapes.line(picture, (70, 70, 80), (self.size(24), y - self.size(6)), (local.right - self.size(24), y - self.size(6)), 2)
                self.fit_text(picture, label, 32, GREY, local.width - self.size(170), topleft=(self.size(24), y))
                self.text(picture, value, 40, GREY, midright=(local.right - self.size(70), y + self.size(18)))
                tip_x, tip_y = local.right - self.size(40), y + self.size(6)
                if better is not None:
                    if better:
                        points = [(tip_x, tip_y), (tip_x - self.size(14), tip_y + self.size(22)), (tip_x + self.size(14), tip_y + self.size(22))]
                    else:
                        points = [(tip_x, tip_y + self.size(22)), (tip_x - self.size(14), tip_y), (tip_x + self.size(14), tip_y)]
                    cshapes.polygon(picture, GOOD if better else BAD, points)
            return picture
        self.text(picture, lang.translate('modern-hits'), 40, WHITE, topleft=(self.size(24), self.size(18)))
        hits = data.get('hits') or {}
        current = data['players'][data['current']]
        cx, cy, rad = self.size(240), int(self.size(160) * tall), self.size(82)
        # (the bull is one zone : simple and double bull together, also in the maximum, a shade over 255
        # was an invalid colour, the game went on in the classic display)
        bull = hits.get('SB', 0) + hits.get('DB', 0)
        most = max([count for count in hits.values()] + [bull, 1])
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
                cshapes.polygon(picture, shade, points)
                cshapes.polygon(picture, (20, 20, 24), points, 1)
        color = tuple(int(70 + (c - 70) * (0.25 + 0.75 * bull / most)) for c in current['color'][:3]) if bull else (70, 70, 78)
        cshapes.circle(picture, color, (cx, cy), int(rad * 0.12))
        for index, number in enumerate(BOARD):
            angle = math.radians(index * 18 - 90)
            self.text(picture, number, 18, GREY, center=(cx + rad * 1.14 * math.cos(angle), cy + rad * 1.14 * math.sin(angle)))
        best = data.get('best_number')
        if best is not None:
            self.text(picture, best[0], 26, GREY, topleft=(self.size(18), local.height - self.size(94)))
            self.text(picture, best[1], 36, GOLD, topleft=(self.size(18), local.height - self.size(64)))
        return picture

    def corner_due(self, now):
        ''' The corner turns to its other view (one view at a time, two to show) '''
        return len(self.corner_views()) > 1 and len(self.corner_boxes()) == 1 and now - self.corner_since >= CORNER_TIME

    def draw_corner(self, now):
        ''' The corner : its views one over the other, or one at a time (faded from one to the next) ; None : no corner '''
        boxes = self.corner_boxes()
        if not boxes:
            self.corner_fading = False
            return None
        box = self.corner_box()
        self.screen.blit(self.base, box, box)
        if boxes[0][0] is not None:
            for view, rect in boxes:
                self.screen.blit(self.corner_picture(view, rect), rect.topleft)
            self.corner_fading = False
            return box
        views = self.corner_views()
        if self.corner_view not in views:
            self.corner_view = views[0]
        elapsed = now - self.corner_since
        previous = None
        if self.corner_due(now):
            self.corner_view = views[(views.index(self.corner_view) + 1) % len(views)]
            self.corner_since = now
            elapsed = 0
        if len(views) > 1:
            previous = views[(views.index(self.corner_view) - 1) % len(views)]
        shown = self.corner_picture(self.corner_view)
        self.corner_fading = previous is not None and elapsed < FADE_TIME
        if self.corner_fading:
            old = self.corner_picture(previous)
            self.see_through(old, int(255 * (1 - elapsed / FADE_TIME)))
            self.see_through(shown, int(255 * elapsed / FADE_TIME))
            self.screen.blit(old, box.topleft)
        self.screen.blit(shown, box.topleft)
        return box

    # ------------------------------------------------------------------ the billboard of the zaps
    def billboard_faces(self):
        '''
        Between his score and his darts : his finish (« Pour finir ») if he can finish, and a face for
        each player he can zap ; nothing else
        '''
        if self.data.get('end'):
            return []
        faces = [('zap', index) for index in range(len(self.data.get('zaps') or []))]
        boards = [('board', index) for index in range(len(self.data.get('boards') or []))]
        if self.finish_hits():
            faces = [('finish', 0)] + boards + faces
        elif boards:
            # (the faces the game gives : the score to beat, the total to make...)
            faces = boards + faces
        elif self.data.get('aim'):
            # (the segments the game lit on the target, by default)
            faces.insert(0, ('aim', 0))
        return faces

    def finish_hits(self):
        ''' The segments of his finish, one by one (« T11 / T20 » from a game which gives only the text) '''
        current = self.data['players'][self.data['current']]
        hits = current.get('checkout_hits')
        if hits:
            return [str(hit) for hit in hits][:3]
        return [part for part in re.split(r'[\s/]+', str(current.get('checkout') or '')) if part][:3]

    def aim_hits(self, items=None, limit=3):
        '''
        The segments to aim at (data['aim'] : [(text, colour)]) : three at most (a face of the game
        may hold more : 'max'), « +N » for the others
        '''
        aim = [str(item[0]) for item in (self.data.get('aim') or [] if items is None else items)]
        return aim if len(aim) <= limit else aim[:limit - 1] + [f'+{len(aim) - limit + 1}']

    def view_items(self, view):
        '''
        The segments of a face which come with their colour and blinking : the aim, or a face of the
        game (data['boards'] : {'title', 'items' : [(text, colour, blinking)], 'color'})
        '''
        if view[0] == 'aim':
            return self.data.get('aim') or []
        boards = self.data.get('boards') or []
        if view[0] == 'board' and 0 <= view[1] < len(boards):
            return boards[view[1]].get('items') or []
        return None

    def billboard_rect(self):
        card = self.card_rect()
        current = self.data['players'][self.data['current']]
        left = self.card_layout(card, current)['score_left']
        # (taller for a game which shows pictures in it, data['board_tall'] : the treasures of Treasure)
        height = self.size(160 if self.data.get('board_tall') else 104)
        if getattr(self, 'portrait', False):
            # (portrait : the width of the card, a margin on both sides)
            return pygame.Rect(card.x + self.size(30), self.darts_top() - self.size(9) - height, card.width - self.size(60), height)
        return pygame.Rect(left, self.darts_top() - self.size(9) - height, card.right - left - self.size(30), height)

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
            if not 0 <= view[1] < len(zaps):
                return    # (a face of a player no longer to zap : left empty, never an error)
            victim = zaps[view[1]]
            current_style = False
            color = tuple(victim['color'][:3])
            title = lang.translate('modern-zap-who')
            hits = victim['hits'][:3]
            title = victim.get('title') or title
        elif view[0] == 'board':
            boards = self.data.get('boards') or []
            if not 0 <= view[1] < len(boards):
                return
            # (a board whose marked item is the one now, the operator of the next dart of Chaos : framed
            # in white, the others dimmed ; else a marked item blinks on the target)
            current_style = boards[view[1]].get('mark') == 'current'
            victim = None
            color = tuple((boards[view[1]].get('color') or GOLD)[:3])
            title = boards[view[1]].get('title', '')
            hits = self.aim_hits(boards[view[1]].get('items') or [], boards[view[1]].get('max', 3))
        else:
            victim = None
            color = GOLD
            current_style = False
            title = lang.translate('modern-aim' if view[0] == 'aim' else 'modern-finish')
            hits = self.aim_hits() if view[0] == 'aim' else self.finish_hits()
        # (each segment to aim at in the colour it is lit in)
        items = self.view_items(view)
        colors = [tuple(item[1][:3]) for item in items][:len(hits)] if items is not None else []
        self.panel(picture, local, PANEL, 235, self.size(20), color, self.size(4))
        # The segments, on the right ; the question (a flash before it), on the left ; the player between
        # (as high as the billboard lets them ; square enough for a picture when it is tall)
        pill_h = local.height - self.size(38)
        pill_w, gap = max(self.size(118), pill_h + self.size(24)), self.size(12)
        right = local.right - self.size(18)
        for number, hit in enumerate(reversed(hits)):
            pill = pygame.Rect(right - (number + 1) * pill_w - number * gap, local.centery - pill_h // 2, pill_w, pill_h)
            fill = colors[len(hits) - 1 - number] if len(colors) == len(hits) else color
            # (« +N », the others : grey, not the colour of the first of them)
            if hit[:1] == '+':
                fill = (90, 90, 100)
            index = len(hits) - 1 - number
            aim = items or []
            marked = index < len(aim) and len(aim[index]) > 2 and aim[index][2] and hits[index][:1] != '+'
            if current_style and any(len(item) > 2 and item[2] for item in aim):
                # (the one now : a thick white frame ; the others behind, darker)
                self.panel(picture, pill, fill if marked else self.mix(PANEL, fill, 0.45),
                           235, self.size(16), WHITE if marked else None, self.size(6) if marked else 3)
                marked = False
            else:
                self.panel(picture, pill, fill, 235, self.size(16))
            # (a segment which blinks on the target : a white dotted border)
            if marked:
                for dot in range(0, pill.width, self.size(14)):
                    cshapes.circle(picture, WHITE, (pill.x + dot + self.size(4), pill.y + self.size(3)), self.size(3))
                    cshapes.circle(picture, WHITE, (pill.x + dot + self.size(4), pill.bottom - self.size(4)), self.size(3))
            dark = victim is None and sum(fill[:3]) > 360
            # (an item shown as its picture : the treasures of Treasure)
            image = aim[index][3] if index < len(aim) and len(aim[index]) > 3 and hits[index][:1] != '+' else None
            # (and under it what it did, when the game tells it : « +750 », « Bouclier »)
            caption = aim[index][4] if image and len(aim[index]) > 4 else ''
            caption_h = self.size(30) if caption else 0
            shown = self.item_picture(image, pill.height - self.size(8) - caption_h) if image else None
            if shown is not None:
                picture.blit(shown, shown.get_rect(midtop=(pill.centerx, pill.y + self.size(4))) if caption
                             else shown.get_rect(center=pill.center))
                if caption:
                    self.fit_text(picture, caption, 28, WHITE, pill_w - self.size(10),
                                  midbottom=(pill.centerx, pill.bottom - self.size(3)))
            else:
                self.fit_text(picture, hit, 44, (20, 20, 20) if dark else WHITE, pill_w - self.size(12), center=pill.center)
        pills_left = right - len(hits) * pill_w - (len(hits) - 1) * gap
        x, y = self.size(20), local.centery - self.size(21)
        bolt = [(x + self.size(16), y), (x + self.size(2), y + self.size(24)), (x + self.size(12), y + self.size(24)),
                (x + self.size(6), y + self.size(42)), (x + self.size(24), y + self.size(16)), (x + self.size(14), y + self.size(16)),
                (x + self.size(22), y)]
        cshapes.polygon(picture, GOLD if victim is not None else color, bolt)
        room = pills_left - x - self.size(36) - self.size(20)
        if victim is None:
            self.fit_text(picture, title, 40, GOLD, room, midleft=(x + self.size(36), local.centery))
        else:
            radius = self.size(34)
            # (a long name beside three segments : no room for the question, the player before it)
            short = self.display.get_font(self.size(20)).size(str(victim['name']))[0] > room - int(room * 0.48) - 2 * radius - self.size(20)
            title_right = x + self.size(16) if short else \
                self.fit_text(picture, title, 36, GOLD, int(room * 0.48), midleft=(x + self.size(36), local.centery)).right
            center = (title_right + self.size(24) + radius, local.centery)
            self.avatar(picture, victim['avatar'], center, radius, color, self.size(4))
            name_left = center[0] + radius + self.size(16)
            width = max(self.size(40), pills_left - name_left - self.size(16))
            self.fit_text(picture, victim['name'], 36, WHITE, width, bottomleft=(name_left, local.centery + self.size(4)))
            self.text(picture, victim['score'], 30, GREY, topleft=(name_left, local.centery + self.size(2)))
        faces = self.billboard_faces()
        if len(faces) > 1:
            for number, face in enumerate(faces):
                spot = (local.centerx + int((number - (len(faces) - 1) / 2) * self.size(18)), local.bottom - self.size(11))
                cshapes.circle(picture, WHITE if face == view else (90, 90, 100), spot, self.size(4))

    def item_picture(self, name, height):
        '''
        The picture of an item of the game, at that height ; None if missing : its version for this
        display first (images/<folder>/modern/<name>.png : Treasure), else the usual one (images/<name>.png)
        '''
        cache = self.__dict__.setdefault('item_pictures', {})
        key = (name, height)
        if key not in cache:
            try:
                files = self.display.file_class
                folder, _, base = str(name).rpartition('/')
                path = files.get_full_filename(f'{folder}/modern/{base}' if folder else f'modern/{base}', 'images')                     or files.get_full_filename(name, 'images')
                image = pygame.image.load(path).convert_alpha()
                width = max(1, int(image.get_width() * height / max(1, image.get_height())))
                cache[key] = self.fast(pygame.transform.smoothscale(image, (width, height)))
            except Exception:    # pylint: disable=broad-except
                cache[key] = None
        return cache[key]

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
        if not faces:
            # Nothing left to show : the card without it, the score (back in the middle of the card)
            # over it. (It turned to nothing again and again, and hid the bottom of the score)
            self.board_view = self.board_previous = None
            self.board_turning = False
            self.screen.blit(self.billboard_picture('blank'), box.topleft)
            return box if self.change is not None else box.union(self.draw_score(now))
        # The face it turns from, gone with the dart which came in the middle of the turn (a player
        # zapped : one face fewer ; it was read out of the list and stopped the game) : the card without it
        if self.board_previous is not None and self.board_previous != 'blank' and self.board_previous not in faces:
            self.board_previous = 'blank'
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
                cshapes.line(self.screen, (10, 10, 12), (box.x + x0 + going, box.y), (box.x + x0 + going, box.y + height - 1), max(1, self.size(2)))

    # ------------------------------------------------------------------ the others, the teams
    def others_slots(self, data=None):
        ''' The cards of the others (their names in the order shown, their rects) '''
        data = data or self.data
        players = data['players']
        order = players[data['current'] + 1:] + players[:data['current']]
        if not order:
            return []
        row = self.layout(data)['middle']
        if len(order) <= self.wide_others():
            width, gap = self.size(450), self.size(30)
            total = len(order) * width + (len(order) - 1) * gap
            left = row.x + (row.width - total) // 2
        else:
            gap = self.size(14)
            width = (row.width - gap * (len(order) - 1)) // len(order)
            left = row.x
        return [(player['name'], pygame.Rect(left + index * (width + gap), row.y, width, row.height)) for index, player in enumerate(order)]

    def playing_name(self):
        ''' The player who plays, None : no board shown '''
        if self.data is None or self.suspended:
            return None
        return self.data['players'][self.data['current']]['name']

    def emote_zone(self):
        '''
        Where the emotes float (include/cemotes.py) : on the card of the player who plays, over his score,
        from his darts up to the top of the card (portrait : to the bottom of his picture)
        '''
        card = self.card_rect()
        layout = self.card_layout(card, self.data['players'][self.data['current']])
        top = layout['score_top'] - self.size(200) if 'score_top' in layout else card.y
        return pygame.Rect(layout['score_left'], top, card.right - layout['score_left'], self.darts_top() - self.size(15) - top)

    def others_end(self):
        ''' The last card of the others (what is right of it is free), None : teams, or no card '''
        if self.data is None or self.data.get('teams'):
            return None
        slots = self.others_slots()
        return slots[-1][1] if slots else None

    def slot_of(self, data, name, previous):
        ''' Where the player who now plays was shown before (his small card), else the bottom middle '''
        row = self.layout(previous)['middle']
        if previous.get('teams'):
            return pygame.Rect(row.centerx, row.y, 1, row.height)
        for slot_name, rect in self.others_slots(previous):
            if slot_name == name:
                return rect
        return pygame.Rect(row.centerx, row.y, 1, row.height)

    def others(self, surface):
        by_name = {player['name']: player for player in self.data['players']}
        slots = self.others_slots()
        wide = len(slots) <= self.wide_others()
        below = None
        for name, rect in slots:
            player = by_name[name]
            self.panel(surface, rect, border=player['color'], width=self.size(3), radius=self.size(24 if wide else 20))
            if wide:
                self.avatar(surface, player['avatar'], (rect.x + self.size(105), rect.centery), self.size(70), player['color'], self.size(6), label=False)
                self.note_face(surface, player, (rect.x + self.size(105), rect.centery), self.size(70))
                self.fit_text(surface, player['name'], 44, WHITE, rect.width - self.size(290), topleft=(rect.x + self.size(205), rect.y + self.size(26)))
                # (his informations of the game : the first two, small, at the bottom right ; his score
                # made smaller rather than under them, the multipliers of Shoot-out on 3835)
                infos = (player.get('info') or [])[:2]
                font = self.display.get_font(self.size(28))
                taken = max([min(self.size(170), font.size(f'{label} {value}'.strip())[0]) + (self.size(38) if image else 0)
                             for label, value, image in map(self.info_parts, infos)] + [0])
                score_width = rect.right - self.size(18) - taken - self.size(12) - (rect.x + self.size(205))
                middle = rect.y + self.size(76) + self.display.get_font(self.size(96)).get_height() // 2
                self.fit_text(surface, player.get('small', player['score']), 96, WHITE, max(self.size(60), score_width),
                              midleft=(rect.x + self.size(205), middle))
                if not self.hidden(self.data, 'rank'):
                    self.rank_chip(surface, (rect.right - self.size(50), rect.y + self.size(44)), player['rank'], player['color'])
                for line, item in enumerate(infos):
                    label, value, image = self.info_parts(item)
                    right = rect.right - self.size(18)
                    bottom = rect.bottom - self.size(14) - (1 - line) * self.size(34)
                    # (a picture : on the right, its text left of it ; a single information with a
                    # picture : the picture under its text, the zlip of 321 Zlip ran over « Zlips 1 »)
                    picture = self.item_picture(image, self.size(30)) if image else None
                    if picture is not None and len(infos) == 1:
                        surface.blit(picture, picture.get_rect(bottomright=(right, rect.bottom - self.size(10))))
                        text = f'{label} {value}'.strip()
                        if text:
                            self.fit_text(surface, text, 28, (200, 200, 200), self.size(170),
                                          bottomright=(right, rect.bottom - self.size(14) - self.size(34)))
                        continue
                    if picture is not None:
                        surface.blit(picture, picture.get_rect(bottomright=(right, bottom)))
                        right -= picture.get_width() + self.size(8)
                    text = f'{label} {value}'.strip()
                    if text:
                        self.fit_text(surface, text, 28, (200, 200, 200), self.size(170 if picture is None else 130),
                                      bottomright=(right, bottom))
                # (pictures of his last volley : the treasures of Treasure, on the right under his rank)
                self.card_pictures(surface, player, rect.right - self.size(18), rect.y + self.size(78), self.size(40), right=True)
            else:
                # (little room for his informations : the first picture among them in the top left
                # corner, else the first of them, small : the shield of Treasure, « −50 » of Sabotage ;
                # a text longer than the room left of his avatar (8 players : « Minimum 16 » ran under
                # it) : on its own line under a smaller avatar)
                parts = [self.info_parts(item) for item in player.get('info') or []]
                picture = next((self.item_picture(image, self.size(36)) for _, _, image in parts if image), None)
                info = self.small_info(player)
                beside = rect.centerx - self.size(48) - (rect.x + self.size(10))
                # (the whole row the same way : avatars of two sizes side by side looked uneven)
                if below is None:
                    below = any(self.display.get_font(self.size(24)).size(self.small_info(by_name[other]))[0] > beside
                                for other, _ in slots)
                if below:
                    self.avatar(surface, player['avatar'], (rect.centerx, rect.y + self.size(42)), self.size(31), player['color'], self.size(4), label=False)
                    self.note_face(surface, player, (rect.centerx, rect.y + self.size(42)), self.size(31))
                    self.fit_text(surface, info, 24, (220, 220, 220), rect.width - self.size(16), center=(rect.centerx, rect.y + self.size(91)))
                    info = ''
                else:
                    self.avatar(surface, player['avatar'], (rect.centerx, rect.y + self.size(54)), self.size(40), player['color'], self.size(5), label=False)
                    self.note_face(surface, player, (rect.centerx, rect.y + self.size(54)), self.size(40))
                self.fit_text(surface, player['name'], 28, WHITE, rect.width - self.size(16),
                              center=(rect.centerx, rect.y + self.size(119 if below else 114)))
                self.text(surface, player.get('small', player['score']), 56, WHITE, center=(rect.centerx, rect.y + self.size(164 if below else 162)))
                if not self.hidden(self.data, 'rank'):
                    self.rank_chip(surface, (rect.right - self.size(30), rect.y + self.size(24)), player['rank'], player['color'], 22)
                # (pictures of his last volley : right of his avatar, under his rank, as many as fit)
                room = rect.right - self.size(10) - (rect.centerx + self.size(50))
                self.card_pictures(surface, player, rect.right - self.size(10), rect.y + self.size(56),
                                   min(self.size(30), max(self.size(14), room)), right=True, room=room)
                if picture is not None:
                    surface.blit(picture, picture.get_rect(topleft=(rect.x + self.size(10), rect.y + self.size(8))))
                elif info:
                    self.fit_text(surface, info, 24, (220, 220, 220), max(self.size(40), beside),
                                  topleft=(rect.x + self.size(10), rect.y + self.size(10)))
            if player.get('out'):
                self.out_veil(surface, rect, wide, player.get('out_text'), bool(player.get('gone')))

    def small_info(self, player):
        ''' The information written on a narrow card of the others : the first one, '' if a picture is shown instead '''
        parts = [self.info_parts(item) for item in player.get('info') or []]
        if not parts or next((self.item_picture(image, self.size(36)) for _, _, image in parts if image), None) is not None:
            return ''
        return f'{parts[0][0]} {parts[0][1]}'.strip()

    def card_pictures(self, surface, player, x, top, height, right=False, room=None):
        ''' The pictures of a card of the others (player['pictures'] : names), in a row from x (its right
        end, or its middle) ; room : the width they have (the last ones left out) '''
        pictures = [self.item_picture(name, height) for name in (player.get('pictures') or [])[:3]]
        pictures = [picture for picture in pictures if picture is not None]
        gap = self.size(6)
        while room is not None and pictures and sum(p.get_width() for p in pictures) + gap * (len(pictures) - 1) > room:
            pictures.pop()
        if not pictures:
            return
        width = sum(picture.get_width() for picture in pictures) + gap * (len(pictures) - 1)
        left = x - width if right else x - width // 2
        for picture in pictures:
            surface.blit(picture, (left, top))
            left += picture.get_width() + gap

    def out_veil(self, surface, rect, wide, label=None, gone=False):
        ''' A player out of the game (eliminated) : his card darkened, « Éliminé » over it in red (gone : has left, grey) '''
        veil = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(veil, (10, 10, 12, 170), veil.get_rect(), border_radius=self.size(24 if wide else 20))
        surface.blit(veil, rect.topleft)
        label = label or self.display.lang.translate('modern-out')
        size = 40 if wide else 26
        font = self.display.get_font(self.size(size))
        width = min(rect.width - self.size(20), font.size(label)[0] + self.size(30))
        chip = pygame.Rect(0, 0, width, self.size(size + 18))
        chip.center = rect.center
        self.panel(surface, chip, (85, 85, 92) if gone else (180, 30, 30), 235, chip.height // 2)
        self.fit_text(surface, label, size, WHITE, chip.width - self.size(16), center=chip.center)

    def team_chip(self, surface, card, current):
        team = self.data['teams'][current['team']]
        chip = pygame.Rect(card.right - self.size(300), card.y + self.size(30), self.size(260), self.size(56))
        self.panel(surface, chip, team['color'], 230, chip.height // 2)
        self.fit_text(surface, team['label'], 36, WHITE, chip.width - self.size(80), midleft=(chip.x + self.size(22), chip.centery))
        mates = [self.data['players'][index] for index in team['members'] if self.data['players'][index]['name'] != current['name']]
        for offset, mate in enumerate(mates[:2]):
            self.avatar(surface, mate['avatar'], (chip.right - self.size(30 + 46 * offset), chip.centery), self.size(22), mate['color'], self.size(3))

    def team_rects(self):
        row = self.layout()['middle']
        gap = self.size(40)
        half = (row.width - gap) // 2
        return [pygame.Rect(row.x, row.y, half, row.height), pygame.Rect(row.right - half, row.y, half, row.height)]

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
            self.faces_shown = {}
            self.draw_faces()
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
        wide = end.width > self.size(400)
        end_center = (end.x + self.size(105), end.centery) if wide else (end.centerx, end.y + self.size(54))
        end_radius = self.size(70 if wide else 40)
        start_old = self.avatar_spot(card)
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
        self.text(surface, self.data['players'][self.data['current']]['big'], self.score_points(), WHITE, center=(middle, self.score_y()))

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
        memory = {'picture': picture, 'duration': duration, 'start': None}
        if self.memory is not None:
            self.memory_queue.append(memory)
        else:
            self.memory = memory
        return True

    def memory_busy(self):
        '''
        A photo of the memories shown or waiting (Screen.modern_memory_busy : the end of the turn
        waits for it, the band of « Appuyez... » would cover it)
        '''
        return self.active() and (self.memory is not None or bool(self.memory_queue))

    def memory_geometry(self):
        '''
        Where the photo of a memory goes : centred on the avatar (which shrinks to its right edge) ;
        the zone drawn again holds the photo, the big avatar and its glow, the small avatar
        '''
        card = self.card_rect()
        start = self.avatar_spot(card)
        target = pygame.Rect(0, 0, self.size(560), self.size(420))
        target.center = (card.centerx if getattr(self, 'portrait', False) else card.x + self.size(320), start[1])
        small = max(self.size(48), target.height // 7)
        end = (target.right, target.bottom - small - self.size(24))
        big = pygame.Rect(0, 0, self.size(460), self.size(460))
        big.center = start
        tiny = pygame.Rect(0, 0, (small + self.size(10)) * 2, (small + self.size(10)) * 2)
        tiny.center = end
        zone = target.union(big).union(tiny).inflate(self.size(8), self.size(8)).clip(card.inflate(-self.size(10), -self.size(10)))
        return zone, target, start, small, end

    def memory_radius(self):
        ''' The radius of the avatar the photo of a memory starts from '''
        return self.size(200)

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
            self.billboard_under(zone)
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
            # The next photo, if there is one
            self.memory = self.memory_queue.pop(0) if self.memory_queue else None
            self.billboard_under(zone)
            return zone
        current = self.data['players'][self.data['current']]
        card = self.card_rect()
        zone, target, start_center, small, end_center = self.memory_geometry()
        # The avatar of the base (and its glow) hidden under the colour of the card : only it, his
        # informations of the game around stay
        fill = self.base.get_at((card.x + self.size(20), card.bottom - self.size(20)))
        side = self.memory_radius() * 2 + self.size(60)
        big = pygame.Rect(0, 0, side, side)
        big.center = start_center
        pygame.draw.rect(self.screen, fill, big.clip(zone))
        # (the billboard, which the zone takes a part of, under the photo)
        self.billboard_under(zone)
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
        radius = int(self.memory_radius() + (small - self.memory_radius()) * progress)
        center = (int(start_center[0] + (end_center[0] - start_center[0]) * progress),
                  int(start_center[1] + (end_center[1] - start_center[1]) * progress))
        self.avatar(self.screen, current['avatar'], center, radius, current['color'], max(self.size(6), int(self.size(12) * (1 - progress))),
                    moving=True)
        return zone

    def billboard_under(self, zone):
        ''' The face of the billboard shown, drawn again in zone only (the photo of a memory goes over it) '''
        if self.board_view in (None, 'blank') or self.press is not None:
            return
        box = self.billboard_rect()
        if not box.colliderect(zone):
            return
        clip = self.screen.get_clip()
        self.screen.set_clip(zone.clip(clip) if clip else zone)
        try:
            self.screen.blit(self.billboard_picture(self.board_view), box.topleft)
        finally:
            self.screen.set_clip(clip)

    def show_press(self, text, seconds=None):
        '''
        « Appuyez... » (Screen.press_player) : across the card, a finger pressing a button ; « Retirez
        les fléchettes » with a time (seconds) : the time left going round instead. The end of the
        turn of a player of another borne : only its text, nothing to press here. False : not shown here
        '''
        if not self.active():
            return False
        waiting = text == self.display.lang.translate('press-player-remote')
        if self.data.get('touch') and not seconds and not waiting:
            text = self.display.lang.translate('release-darts-and-touch')
        self.press = {'text': text, 'start': time.monotonic(), 'seconds': seconds, 'waiting': waiting}
        rect = self.draw_press(time.monotonic())
        if self.data.get('touch') and not waiting:
            # The band itself is Joueur suivant (the zones the game was given : this same dictionary)
            self.touch_zones['BTN_NEXTPLAYER'] = pygame.Rect(rect)
        self.display.update_screen(rect_array=[rect])
        self.take_samples()
        return True

    def press_zone(self):
        ''' Across the whole card of the player, in the middle of its height '''
        card = self.card_rect()
        zone = pygame.Rect(0, 0, card.width - self.size(40), self.size(250))
        zone.center = card.center
        return self.clear_of_darts(zone)

    def clear_of_darts(self, zone):
        '''
        The band of « Retirez les fléchettes » moved off the darts of the volley when it covered them (Bowling,
        Baseball : the last dart was hidden under it) : just under them, else just over them
        '''
        darts = [rect for rect, _value in getattr(self, 'dart_spots', {}).values()]
        if not darts or not any(zone.colliderect(rect) for rect in darts):
            return zone
        around = darts[0].unionall(darts[1:])
        gap = self.size(16)
        screen = self.screen.get_rect()
        under = zone.copy()
        under.top = around.bottom + gap
        if under.bottom <= screen.bottom - gap:
            return under
        over = zone.copy()
        over.bottom = around.top - gap
        if over.top >= self.size(100):
            return over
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
            cshapes.rect(self.screen, skin, shape, border_radius=self.size(radius))
            cshapes.rect(self.screen, line, shape, width, border_radius=self.size(radius))
        # The folded fingers : three knuckles at the bottom of the palm
        for index in range(3):
            knuckle = (palm.x + self.size(30 + index * 13), palm.bottom - self.size(6))
            cshapes.circle(self.screen, skin, knuckle, self.size(9))
            cshapes.circle(self.screen, line, knuckle, self.size(9), width)
        cshapes.rect(self.screen, skin, finger, border_radius=self.size(12))
        cshapes.rect(self.screen, line, finger, width, border_radius=self.size(12))
        nail = pygame.Rect(finger.x + self.size(5), finger.bottom - self.size(18), finger.width - self.size(10), self.size(12))
        cshapes.rect(self.screen, (255, 238, 228), nail, border_radius=self.size(5))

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
        cshapes.rect(self.screen, self.base.get_at((card.x + self.size(20), card.bottom - self.size(20))), zone, border_radius=self.size(26))
        self.panel(self.screen, zone, (0, 0, 0), 150, self.size(26), current['color'], self.size(4))
        seconds = self.press.get('seconds')
        if seconds:
            self.countdown(zone, current, now, seconds)
        elif not self.press.get('waiting'):
            self.press_button(zone, current, now)
        # The text, which breathes : on one line over the whole width left (a little smaller if it
        # must), on two lines only if it would be too small
        # Centred between the left border and the countdown (or the finger) : it was stuck to the left
        area = pygame.Rect(zone.x + self.size(30), zone.y, self.press_left(zone, seconds) - zone.x - self.size(60), zone.height)
        width = area.width
        size = 64
        while size > 48 and self.display.get_font(self.size(size)).size(str(self.press['text']))[0] > width:
            size -= 2
        if self.display.get_font(self.size(size)).size(str(self.press['text']))[0] <= width:
            lines = [str(self.press['text'])]
        else:
            size = 60
            lines = self.wrap(self.press['text'], size, width)
            # Smaller until it fits : the last word was lost (portrait, with a wide font)
            while size > 24 and (len(lines) > 2 or max(self.display.get_font(self.size(size)).size(line)[0] for line in lines) > width):
                size -= 2
                lines = self.wrap(self.press['text'], size, width)
        breath = round(0.75 + 0.25 * math.sin((now - self.press['start']) * 3), 1)
        color = tuple(int(255 * breath + c * (1 - breath)) for c in (180, 180, 180))
        step = self.size(size * 1.12)
        top = zone.centery - (len(lines) - 1) * step // 2
        for row, line in enumerate(lines):
            self.text(self.screen, line, size, color, center=(area.centerx, top + row * step))
        return zone

    def press_left(self, zone, seconds):
        ''' The left side of what is drawn at the right of the band : the ring of the countdown, the finger '''
        if self.press.get('waiting'):
            return zone.right
        if seconds:
            return zone.right - self.size(140) - self.size(84) - self.size(7)
        frames = self.press_frames(self.press_height(zone))
        if frames:
            return zone.right - self.size(30) - frames[0].get_width()
        return zone.right - self.size(260)

    def countdown(self, zone, current, now, seconds):
        ''' The time left to take the darts out : a ring which empties, the seconds in it '''
        left = max(0.0, seconds - (now - self.press['start']))
        center = (zone.right - self.size(140), zone.centery)
        radius = self.size(84)
        cshapes.circle(self.screen, (55, 55, 62), center, radius, self.size(14))
        if left > 0:
            box = pygame.Rect(0, 0, radius * 2, radius * 2)
            box.center = center
            start = math.pi / 2
            pygame.draw.arc(self.screen, current['color'], box, start, start + 2 * math.pi * left / seconds, self.size(14))
        self.text(self.screen, int(math.ceil(left)), 80, WHITE, center=center)

    def press_frames(self, height):
        ''' The frames of the finger pressing the button, at this height (None : no image) '''
        name = TOUCH_SHEET if self.data.get('touch') else PRESS_SHEET
        if self.press_cache is not None and self.press_cache[0] == (height, name):
            return self.press_cache[1]
        frames = None
        try:
            from include import cpaths    # pylint: disable=import-outside-toplevel
            sheet = pygame.image.load(os.path.join(cpaths.ROOT_DIR, 'images', name)).convert_alpha()
            width = sheet.get_width() // PRESS_FRAMES
            size = (max(1, int(width * height / sheet.get_height())), height)
            frames = [pygame.transform.smoothscale(sheet.subsurface(pygame.Rect(index * width, 0, width, sheet.get_height())), size)
                      for index in range(PRESS_FRAMES)]
        except (pygame.error, OSError, ValueError, ImportError):
            frames = None
        self.press_cache = ((height, name), frames)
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

    # ------------------------------------------------------------------ the effects of the darts
    # (no value flies by itself on the common screen : its big score rolls and bursts)
    float_score = False

    def note_dart(self, index, rect, value):
        ''' Where a dart of the volley of the player who plays is drawn (pixels of the screen) '''
        self.dart_spots[index] = (pygame.Rect(rect), value)

    def note_spot(self, name, key, center, good='up'):
        '''
        Where a value of a player (entry['fx'][key], 'score' by default) is drawn (pixels of the
        design) : its change flies from there, green if it went the good way (up / down)
        '''
        self.fx_spots[(name, key)] = (self.point(*center), good)

    @staticmethod
    def fx_values(entry):
        values = dict(entry.get('fx') or {})
        score = entry.get('score')
        if 'score' not in values and isinstance(score, (int, float)) and not isinstance(score, bool):
            values['score'] = score
        return values

    def start_effects(self, previous, data):
        '''
        What the dart just thrown changed (from the screen before) : the box of the new dart pops,
        the values which changed fly away ; nothing if the effects are not wanted (the option « show
        the segment hit » off), at the end of the game or when the player changes
        '''
        current = data['players'][data['current']]
        if previous is None or data.get('end') or not data.get('hit_fx', True)                 or previous['players'][previous['current']]['name'] != current['name']:
            self.pops, self.floats = [], []
            return
        # (the screen drawn again without a new dart, the game showing it twice : the effects playing go on)
        now = time.monotonic()
        before = previous['players'][previous['current']]
        new = list(current.get('darts') or [])
        old = list(before.get('darts') or [])
        thrown = [index for index, dart in enumerate(new) if dart]
        # (a dart more ; fewer : a new volley of the same player, his first dart)
        if thrown and len(thrown) != len([dart for dart in old if dart]):
            spot = self.dart_spots.get(thrown[-1])
            if spot is not None:
                self.pops = [pop for pop in self.pops if pop['rect'] != spot[0]]
                self.pops.append({'start': now, 'rect': spot[0], 'value': str(new[thrown[-1]]), 'color': tuple(current['color'][:3])})
        values = {entry['name']: self.fx_values(entry) for entry in previous['players']}
        for entry in data['players']:
            for key, value in self.fx_values(entry).items():
                was = values.get(entry['name'], {}).get(key)
                if not isinstance(was, (int, float)) or not isinstance(value, (int, float)) or value == was:
                    continue
                spot = self.fx_spots.get((entry['name'], key))
                if spot is None and self.float_score and key == 'score' and entry is current and self.dart_spots:
                    # (no place given by the screen : above his darts)
                    first, last = self.dart_spots[min(self.dart_spots)][0], self.dart_spots[max(self.dart_spots)][0]
                    spot = (((first.left + last.right) // 2, first.top - self.size(30)), 'down' if data.get('low') else 'up')
                if spot is None:
                    continue
                delta = value - was
                amount = abs(delta)
                amount = int(amount) if float(amount).is_integer() else round(amount, 1)
                self.floats.append({'start': now, 'center': spot[0], 'text': f"{'+' if delta > 0 else '-'}{amount}",
                                    'color': FLOAT_GOOD if (delta > 0) == (spot[1] == 'up') else FLOAT_BAD})
        del self.floats[6:]

    def effects_resume(self, began):
        '''
        After a drawing of the screen (began : time.monotonic() at its beginning) : the new effects
        start now (their first image), the ones playing go on where they were (the time of the drawing
        not lost : a screen drawn twice at the end of a volley took 0.7 s of an effect of 0.65 s)
        '''
        now = time.monotonic()
        for effect in self.pops + self.floats:
            if effect.get('frames'):
                effect['start'] += now - began
            else:
                effect['start'] = now

    def effect_zone(self, effect):
        ''' What an effect covers (pixels of the screen) : what is drawn again under it at each image '''
        if 'rect' in effect:
            rect = effect['rect']
            # (hardly higher than the box : what is above it moves by itself, the score, the billboard)
            return rect.inflate(int(rect.width * 0.7), int(rect.height * 0.16))
        x, y = effect['center']
        width, height = self.size(300), self.size(190)
        return pygame.Rect(x - width // 2, y - height + self.size(45), width, height)

    def effect_hidden(self, zone):
        ''' Under « Appuyez » or the photo of a memory : not played (they would be drawn over) '''
        if self.press is not None and zone.colliderect(self.press_zone()):
            return True
        return self.memory is not None and zone.colliderect(self.memory_zone())

    def draw_effects(self, now):
        ''' An image of the effects of the dart ; the parts of the screen drawn '''
        if not (self.pops or self.floats) or self.base is None:
            return []
        bounds = self.screen.get_rect()
        playing = []
        for effect in self.pops + self.floats:
            zone = self.effect_zone(effect).clip(bounds)
            if not self.effect_hidden(zone):
                playing.append((effect, zone))
        # (what is under all of them first : an effect over another one stays seen)
        for effect, zone in playing:
            self.screen.blit(self.base, zone, zone)
        pops, floats = [], []
        for effect, zone in playing:
            pop = 'rect' in effect
            progress = min((now - effect['start']) / (POP_TIME if pop else FLOAT_TIME),
                           effect.get('frames', 0) / (POP_FRAMES if pop else FLOAT_FRAMES))
            if progress < 1:
                if pop:
                    self.draw_pop(effect, progress)
                    pops.append(effect)
                else:
                    self.draw_float(effect, progress)
                    floats.append(effect)
                effect['frames'] = effect.get('frames', 0) + 1
            else:
                self.display.logs.debug(f"Moderne : effect {effect.get('value') or effect.get('text')}, {effect.get('frames', 0)} images")
        self.pops, self.floats = pops, floats
        return [zone for _, zone in playing]

    def draw_pop(self, pop, progress):
        '''
        The box of the dart just thrown : it swells and shines in the colour of the segment hit, a
        ring going away from it ; a missed dart : the box shakes, red
        '''
        rect, value = pop['rect'], pop['value']
        upper = value.upper()
        kind = 'MISS' if upper.startswith('MISS') else 'B' if upper in ('SB', 'DB') else upper[:1]
        hit = HIT_FX_COLORS.get(kind, WHITE)
        glow = 1 - progress
        radius = self.size(16)
        if kind == 'MISS':
            box = rect.move(int(math.sin(progress * 36) * self.size(16) * glow), 0)
        else:
            grow = 1 + 0.12 * math.sin(math.pi * min(1.0, progress * 1.5))
            box = pygame.Rect(0, 0, int(rect.width * grow), int(rect.height * grow))
            box.center = rect.center
            try:
                under = self.base.get_at((max(0, rect.x - self.size(6)), rect.centery))
            except IndexError:
                under = PANEL
            ring = rect.inflate(int(rect.width * 0.6 * progress), int(rect.height * 0.14 * progress))
            pygame.draw.rect(self.screen, self.mix(under, hit, glow), ring, max(2, self.size(5)), border_radius=radius)
        fill = self.mix(pop['color'], hit, 0.85 * glow)
        pygame.draw.rect(self.screen, fill, box, border_radius=radius)
        pygame.draw.rect(self.screen, self.mix(fill, WHITE, glow), box, max(2, self.size(4)), border_radius=radius)
        # (the size of its text by steps : the texts are kept)
        size = round(box.height * 0.62 / self.s / 4) * 4
        self.text(self.screen, value, size, WHITE, center=box.center)

    def draw_float(self, effect, progress):
        ''' A value which changed : « +N » / « -N » rising and fading '''
        x, y = effect['center']
        rise = self.size(110) * ease(progress)
        fade = 1.0 if progress < 0.6 else max(0.0, 1 - (progress - 0.6) / 0.4)
        font = self.display.get_font(self.size(70))
        for color, shift in (((10, 10, 14), self.size(3)), (effect['color'], 0)):
            picture = font.render(effect['text'], True, color)
            picture.set_alpha(int(255 * fade))
            self.screen.blit(picture, picture.get_rect(center=(x + shift, int(y - rise) + shift)))

    def webcam_changed(self, now):
        '''
        The webcam of the player who plays has come, or is cut, since the screen was drawn : drawn again
        with its frame, or his avatar (not during an animation)
        '''
        live = self.data.get('live')
        if live is None or now - self.live_asked < 0.4 or self.data.get('end') or self.press is not None or self.memory is not None \
                or self.snap is not None or self.score_anim is not None or self.burst is not None or self.shake is not None:
            return False
        self.live_asked = now
        current = self.data['players'][self.data['current']]
        if live() == bool(current.get('webcam')):
            return False
        current['webcam'] = not current.get('webcam')
        self.draw(self.data)
        return True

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
        if self.change is None and self.webcam_changed(now):
            return
        if self.change is not None:
            drawn = self.draw_change(now)
            rects.extend(drawn if isinstance(drawn, list) else [drawn])
        else:
            # The score : it rolls and swells, bursts, or breathes (still under the band of « Appuyez »)
            # (it breathes at 12 images a second : the processor stays free to read the darts)
            score_now = False
            if self.score_anim is not None or self.burst is not None                     or (self.press is None and self.memory is None and now - self.score_drawn >= 0.08):
                self.score_drawn = now
                score_now = True
                rects.append(self.draw_score(now))
            if self.has_ties():
                self.angle = (self.angle + TIE_SPEED * min(spent, 0.2)) % 360
            # (drawn once more after a move : its last image is the end of it)
            if self.race_moving or self.has_ties():
                rects.append(self.draw_race(now))
            if self.corner_due(now) or self.corner_fading:
                rects.append(self.draw_corner(now))
            # (a part not shown : nothing drawn)
            rects = [rect for rect in rects if rect is not None]
            webcam = self.draw_webcam(load=True)
            if webcam is not None:
                rects.append(webcam)
            rects.extend(self.draw_faces())
            if self.freeze_spots():
                rects.extend(self.draw_freeze(now))
            if self.shake is not None:
                rects.extend(self.draw_shake(now))
            # The billboard (over the bottom of the score, drawn just before : drawn again after it) ; it
            # does not turn while a memory is shown, the photo over it
            board_now = False
            if self.press is None and (self.board_turning or (self.memory is None and self.billboard_due(now))
                                       or (self.board_view is not None and score_now)):
                drawn = self.draw_billboard(now)
                if drawn is not None:
                    rects.append(drawn)
                    board_now = True
            # (a memory waits for the end of a video of the game : it would be under it)
            if self.memory is not None and self.memory.get('start') is None and video_playing():
                pass
            elif self.memory is not None:
                if self.memory.get('start') is None:
                    self.memory['start'] = now
                # Held still : drawn again only if the score or the billboard was drawn over its edge
                elapsed = now - self.memory['start']
                held = 0.4 <= elapsed < 0.4 + self.memory['duration']
                if not held or not self.memory.get('held') or score_now or board_now:
                    self.memory['held'] = held
                    rects.append(self.draw_memory(now))
            # The effects of the dart (not under « Appuyez » nor the photo of a memory)
            rects.extend(self.draw_effects(now))
            if self.press is not None:
                rects.append(self.draw_press(now))
        # The pills of the options, a group after the other
        drawn = self.draw_pages(now)
        if drawn is not None:
            rects.append(drawn)
        # (not while something moves : between images, a photo held still is fine)
        moving = self.memory is not None and not self.memory.get('held')
        if self.warm and self.change is None and self.score_anim is None and self.burst is None and self.shake is None and not moving \
                and not self.pops and not self.floats:
            kind, value, size = self.warm.pop(0)
            if kind == 'avatar':
                self.avatar_picture(value, size)
            else:
                key = (value, self.size(size), WHITE)
                if key not in self.text_cache:
                    self.keep_text(key, self.display.get_font(self.size(size)).render(value, True, WHITE))
        if rects:
            sent = time.perf_counter()
            self.display.update_screen(rect_array=rects)
            if self.change is not None:
                self.change['sent'] = self.change.get('sent', 0) + time.perf_counter() - sent
            self.take_samples()
