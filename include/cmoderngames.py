'''
The display « Moderne » of the games which have their own screen (Cricket, Mickey, Scram Cricket, Golf,
Bowling, Baseball, Snooker, Tennis) : the same panels, texts and colours as the common screen
(include/cmodern.py), laid out for each game. The game gives data['layout'] (the name of its screen) and
what it shows (Game.modern_extra) ; this module draws it in 1920 x 1080 scaled to the screen.

What grows when there are fewer players : the rows (their height capped) ; the room left receives the
records of the borne for this game (Game.modern_hall) ; a player alone : his score card in big.

These screens are still : drawn again at each dart (no score which rolls, no change of player which
moves) ; « Appuyez... » and the photos of the memories are shown as on the common screen.
'''
import math
import time

import pygame

from include import cmodern
from include.cmodern import WHITE, GREY, PANEL, GOLD, W

DIM = (60, 60, 70)
CELL = (40, 40, 48)
SUMMARY = (55, 55, 64)
LINE = (52, 52, 60)
DEAD = (100, 100, 110)
GREEN = (0, 160, 70)
RED = (215, 40, 40)
BLUE = (30, 110, 230)
BLACK_TEXT = (20, 20, 20)
CYAN = (0, 200, 255)
PINK = (255, 105, 180)

# Where the game is drawn on the right of the column of the player who plays
RX, RY, RW, RH = 590, 100, 1290, 960

ANCHORS = {'mm': 'center', 'lm': 'midleft', 'rm': 'midright', 'lt': 'topleft', 'mt': 'midtop', 'rt': 'topright',
           'mb': 'midbottom'}


class GameBoard(cmodern.ModernBoard):
    '''
    The screen « Moderne » of a game which has its own layout (data['layout'])
    '''
    # (a score which changed flies away above the darts, unless the layout gives its place)
    float_score = True

    def __init__(self, display):
        super().__init__(display)
        # The panel of the player who plays, his avatar : the photos of the memories go there
        self.spot = None
        # A portrait screen : the pieces being drawn, the place of the player in pixels (see draw_pieces)
        self.in_pieces = False
        self.spot_screen = None

    # ------------------------------------------------------------------ drawing in 1920 x 1080
    def box_rect(self, box):
        x, y, w, h = box
        return self.rect(x, y, w, h)

    def box(self, surface, box, fill=PANEL, border=None, width=3, radius=24, alpha=215):
        ''' A rounded panel (x, y, w, h of the design), see-through for the whole of it '''
        self.panel(surface, self.box_rect(box), fill, alpha, self.size(radius), border, max(1, self.size(width)) if border else 3)

    def say(self, surface, value, size, color=WHITE, anchor='mm', at=(0, 0), maxw=None):
        ''' A text (size of the design) placed by one of its points (anchor : mm, lm, rm, lt...) '''
        where = {ANCHORS.get(anchor, 'center'): self.point(*at)}
        if maxw:
            return self.fit_text(surface, value, size, color, self.size(maxw), **where)
        return self.text(surface, value, size, color, **where)

    def disc(self, surface, center, radius, fill=None, outline=None, width=2):
        point, radius = self.point(*center), max(1, self.size(radius))
        if fill is not None:
            pygame.draw.circle(surface, fill, point, radius)
        if outline is not None:
            pygame.draw.circle(surface, outline, point, radius, max(1, self.size(width)))

    def pill(self, surface, box, label, fill, color=WHITE, size=36, radius=None):
        x, y, w, h = box
        self.box(surface, box, fill, radius=radius if radius is not None else h // 2, alpha=240)
        self.say(surface, label, size, color, 'mm', (x + w / 2, y + h / 2), maxw=w - 10)

    def hline(self, surface, x1, x2, y, color=LINE, width=1):
        pygame.draw.line(surface, color, self.point(x1, y), self.point(x2, y), max(1, self.size(width)))

    def bolt(self, surface, x, y, color):
        points = [(16, 0), (2, 24), (12, 24), (6, 42), (24, 16), (14, 16), (22, 0)]
        pygame.draw.polygon(surface, color, [self.point(x + a, y + b) for a, b in points])

    @staticmethod
    def dark(color):
        ''' A light colour : a dark text on it '''
        return sum(color[:3]) > 400

    def face(self, surface, entry, center, radius):
        ''' The avatar of a player in his ring '''
        radius = max(6, radius)
        self.avatar(surface, entry['avatar'], self.point(*center), self.size(radius), entry['color'], max(2, self.size(radius / 14)))

    def darts_row(self, surface, x, y, values, color, w=150, h=92, gap=20):
        ''' His darts of the volley : the ones thrown in his colour, the others empty '''
        values = list(values or [])[:4]
        values += [None] * max(0, 3 - len(values))
        if len(values) > 3:
            # (a fourth dart : the bonus ball of the Bowling, in the same width)
            w = (3 * w + 2 * gap - 3 * gap) / 4
        for index, value in enumerate(values):
            box = (x + index * (w + gap), y, w, h)
            self.note_dart(index, self.box_rect(box), value)
            if value is None:
                self.box(surface, box, PANEL, GREY, 2, 14, 180)
                self.say(surface, '·', h * 0.6, GREY, 'mm', (box[0] + w / 2, y + h / 2))
            else:
                self.box(surface, box, color, radius=14, alpha=235)
                self.say(surface, value, h * 0.6, WHITE, 'mm', (box[0] + w / 2, y + h / 2), maxw=w - 12)

    def sign(self, surface, box, title, items, color=GOLD, pill_w=118):
        '''
        A gold sign : the bolt, its title, its pills (label, colour) from the right (narrower if many,
        on two rows if they do not fit beside the title : the 7 numbers of Cricket, the 12 of Mickey)
        '''
        x, y, w, h = box
        items = list(items)[:14]
        # (the game over : no more to aim at, what was left to play not shown)
        if self.data.get('end'):
            title, items = self.display.lang.translate('end-of-game'), []
        self.box(surface, box, PANEL, color, 4, 20, 235)
        self.bolt(surface, x + 20, y + h / 2 - 21, color)
        gap, right = 12, x + w - 18
        rows = 1 if 60 * len(items) + gap * max(0, len(items) - 1) <= w - 80 - 160 else 2
        per = -(-len(items) // rows) if items else 0
        # (the title keeps its room, the pills share what is left)
        least = (70 if rows == 1 else 60) * per + gap * max(0, per - 1)
        written = self.say(surface, title, 40, GOLD, 'lm', (x + 56, y + h / 2), maxw=max(140, w - 80 - least))
        room = right - self.design_x(written.right) - 24
        if items:
            pill_w = max(52, min(pill_w, (room - gap * (per - 1)) / per))
        pill_h = h - 38 if rows == 1 else (h - 30) / 2
        for index, (label, fill) in enumerate(items):
            row, slot = divmod(index, per)
            # (from the right : the last pill of a row on its right edge)
            count = min(per, len(items) - row * per)
            left = right - (count - slot) * pill_w - (count - slot - 1) * gap
            top = y + 19 if rows == 1 else y + 12 + row * (pill_h + 6)
            self.pill(surface, (left, top, pill_w, pill_h), label, fill, BLACK_TEXT if self.dark(fill) else WHITE,
                      44 if rows == 1 else 38 if pill_h >= 60 else 28, radius=16 if rows == 1 else 12)

    def gold_box(self, surface, y, title, items, h=150):
        '''
        The gold box of the column of the player who plays : its title, its pills under it (7 on a
        row : the numbers of Cricket and the bull ; more : two rows, the box higher)
        '''
        if self.data.get('end'):
            title, items = self.display.lang.translate('end-of-game'), []
        items = list(items)[:14]
        rows = 1 if len(items) <= 7 else 2
        per = -(-len(items) // rows) if items else 0
        pill_h = 66 if rows == 1 else 58
        if rows == 2:
            h += pill_h + 10
        self.box(surface, (70, y, 460, h), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, y + 16, GOLD)
        self.say(surface, title, 36, GOLD, 'lm', (124, y + 36), maxw=390)
        # (4 at most in their width ; more : narrower)
        width = 94 if per <= 4 else (420 - 10 * (per - 1)) / per
        for index, (label, fill) in enumerate(items):
            row, slot = divmod(index, per)
            self.pill(surface, (90 + slot * (width + 10), y + 66 + row * (pill_h + 10), width, pill_h), label, fill,
                      BLACK_TEXT if self.dark(fill) else WHITE, 38 if width >= 90 else 32 if width >= 56 else 28, radius=14)

    def marks(self, surface, cx, cy, count, color=WHITE, half=26):
        ''' The marks of the Cricket : /, then X, then X in a circle '''
        width = max(2, self.size(max(3, half * 0.27)))
        if count >= 1:
            pygame.draw.line(surface, color, self.point(cx - half, cy + half), self.point(cx + half, cy - half), width)
        if count >= 2:
            pygame.draw.line(surface, color, self.point(cx - half, cy - half), self.point(cx + half, cy + half), width)
        if count >= 3:
            self.disc(surface, (cx, cy), half * 1.45, outline=color, width=max(2, half * 0.23))

    def hall(self, surface, box, title=None):
        ''' The records of the borne for this game, in the room left (nothing if too small) '''
        lines = self.data.get('hall') or []
        x, y, w, h = box
        if w < 300 or h < 160 or not lines:
            return
        h = min(h, 130 + 60 * len(lines))
        self.box(surface, (x, y, w, h), PANEL, GOLD, 3, 24)
        self.say(surface, title or self.data.get('hall_title') or '', 40, GOLD, 'lm', (x + 30, y + 44), maxw=w - 60)
        for index, (label, value) in enumerate(lines):
            row = y + 110 + index * 60
            if row > y + h - 30:
                break
            self.say(surface, label, 32, GREY, 'lm', (x + 30, row), maxw=w * 0.55)
            self.say(surface, value, 40, WHITE, 'rm', (x + w - 30, row), maxw=w * 0.4)

    def current(self):
        return self.data['players'][self.data['current']]

    def left_panel(self, surface, radius=110, top=100, height=960):
        ''' The column of the player who plays : his avatar and his name ; gives his colour '''
        current = self.current()
        if not self.in_pieces:
            # (cut in pieces on a portrait screen : each piece has its frame, see draw_pieces)
            self.box(surface, (40, top, 520, height), PANEL, current['color'], 5, 32)
        center = (300, top + 30 + radius)
        self.face(surface, current, center, radius)
        self.say(surface, current['name'], 60, WHITE, 'mm', (300, top + 2 * radius + 80), maxw=480)
        self.spot = {'panel': self.box_rect((40, top, 520, height)), 'center': center, 'radius': radius}
        return current['color']

    # ------------------------------------------------------------------ the screen
    def draw(self, data):
        '''
        The whole screen of the game, from its data : still (drawn again at each dart)
        '''
        display = self.display
        self.setup_scale()
        began = time.monotonic()
        previous, self.data = self.data, data
        self.change = self.score_anim = self.burst = self.shake = self.press = None
        self.warm = []
        started = time.perf_counter()
        display.reset_background()
        display.display_background(image=data.get('background'), veil=display.colorset.get('game-bg'))
        self.screen = display.screen
        self.base = self.screen.copy()
        self.dart_spots, self.fx_spots = {}, {}
        self.draw_static(self.base)
        # (the effects of the dart : played while the next one is waited for)
        self.start_effects(previous, data)
        self.screen.blit(self.base, (0, 0))
        self.draw_pages(time.monotonic(), force=True)
        if self.memory is not None and self.memory.get('start') is not None:
            self.draw_memory(time.monotonic())
        display.update_screen()
        display.save_background()
        self.take_samples()
        display.logs.debug(f"Moderne ({data.get('layout')}) : drawn in {int((time.perf_counter() - started) * 1000)} ms")
        self.effects_resume(began)
        self.suspended = False
        display.idle_hook = None if data.get('end') else self.tick
        display.modern_press = None if data.get('end') else self.show_press
        try:
            from include import ccamera    # pylint: disable=import-outside-toplevel
            ccamera.MEMORY_SINK = None if data.get('end') or data.get('online') else self.take_memory
        except ImportError:
            pass

    def draw_static(self, surface):
        self.spot = self.spot_screen = None
        self.options_bar(surface)
        layout = getattr(self, f"layout_{self.data['layout']}")
        if getattr(self, 'portrait', False):
            self.draw_pieces(surface, layout)
        else:
            layout(surface)

    # ------------------------------------------------------------------ a portrait screen
    # The screen of a game is designed in landscape (1920 x 1080) : on a portrait screen, cut in
    # pieces placed on the page (1080 x 1920 under the options), each drawn again at its place and
    # size (sharp texts) : portrait_plan gives them
    PAGE_TOP = 110

    def portrait_plan(self):
        '''
        The pieces : (where in the landscape design, where on the portrait page, framed as the panel
        of the player who plays) ; by default the whole screen across the page
        '''
        plan = getattr(self, f"plan_{self.data['layout']}", None)
        if plan is not None:
            pieces = plan()
            if pieces:
                return pieces
        return [((0, 90, 1920, 980), (0, self.PAGE_TOP, 1080, 1920 - self.PAGE_TOP - 20), False)]

    def plan_column(self, split, last=1060):
        '''
        The column of the player who plays cut at split (design height) in two pieces side by side at
        the top, the rest of the screen (on the right of the column) under them across the page
        '''
        top = self.PAGE_TOP
        scale = 505 / 520
        high, low = (split - 100) * scale, (last - split) * scale
        band = max(high, low)
        return [((40, 100, 520, split - 100), (25, top, 505, high), True),
                ((40, split, 520, last - split), (550, top, 505, low), True),
                ((RX - 10, 90, 1920 - RX - 20, 980), (20, top + band + 20, 1040, 1920 - top - band - 40), False)]

    def plan_golf(self):
        return self.plan_column(480)

    def plan_bowling(self):
        return self.plan_column(590)

    def plan_cricket(self):
        return self.plan_column(680)

    def plan_bob27(self):
        return self.plan_column(620)

    def plan_routine(self):
        return self.plan_column(540)

    def stack(self, pieces, gap=12):
        '''
        Rows of pieces (where in the landscape design, scale wanted, framed [, taller : a drawing
        stretched in height, its texts kept]) one under the other on
        the page, centred : all made smaller together when they do not fit its height. A row may
        put several pieces of the same height side by side (a list of their sources) : the names of
        a table beside the part of its columns which did not fit
        '''
        rows = [([piece[0]] if isinstance(piece[0][0], (int, float)) else list(piece[0]), piece[1], piece[2],
                 piece[3] if len(piece) > 3 else 1) for piece in pieces]
        room = 1920 - self.PAGE_TOP - 20 - gap * (len(rows) - 1)
        widths = [sum(source[2] for source in sources) + gap * (len(sources) - 1) for sources, _, _, _ in rows]
        scales = [min(scale, 1040 / width) for (_, scale, _, _), width in zip(rows, widths)]
        height = sum(sources[0][3] * scale * taller for (sources, _, _, taller), scale in zip(rows, scales))
        shrink = min(1, room / height)
        y, plan = self.PAGE_TOP, []
        for (sources, _, framed, taller), scale, width in zip(rows, scales, widths):
            scale *= shrink
            x, h = (1080 - width * scale) / 2, sources[0][3] * scale * taller
            for source in sources:
                plan.append((source, (x, y, source[2] * scale, h), framed))
                x += source[2] * scale + gap * scale
            y += h + gap
        return plan

    def plan_duel(self):
        # (the two fighters one under the other, the band of the defence on its text only)
        return self.stack([((30, 90, 900, 440), 1, False), ((990, 90, 900, 440), 1, False),
                           ((360, 535, 1200, 100), 1, False), ((30, 640, 1140, 430), 0.9, False),
                           ((1170, 640, 720, 430), 1.1, False)])

    def plan_baseball(self):
        # (the player who plays, the field, then the innings in two : names and innings 1-5, names
        # and the rest with the points)
        four = len(self.data['players']) >= 4
        field_h, top = (440, 560) if four else (520, 640)
        high = 1070 - top
        return self.stack([((960, 90, 930, field_h + 20), 1.1, False), ((30, 90, 920, field_h + 20), 0.8, False),
                           ((30, top - 10, 1120, high), 1, False),
                           (((30, top - 10, 430, high), (1150, top - 10, 740, high)), 1, False)])

    def plan_snooker(self):
        # (the band of the player who plays in two, each framed : its pieces inside its border)
        return self.stack([((30, 90, 1320, 720), 1, False), ((1360, 90, 530, 720), 1, False),
                           ((50, 840, 900, 210), 1, True), ((960, 840, 910, 210), 1, True)], gap=20)

    def plan_tennis(self):
        # (the board of the score : the names beside the sets and the points, the middle left out)
        return self.stack([(((150, 100, 560, 350), (950, 100, 820, 350)), 1, False), ((30, 460, 780, 610), 1, False),
                           ((820, 460, 1070, 610), 1, False)])

    def plan_horse(self):
        return self.stack([((30, 90, 1860, 660), 1, False, 1.8), ((30, 750, 1140, 320), 1, False),
                           ((1170, 750, 720, 320), 1.4, False)])

    def plan_scram(self):
        if self.data['scram']['sens'] == 'horizontal':
            return None
        # (each side with its rows and the numbers, then the band of the player who plays in two)
        return self.stack([((30, 90, 1040, 800), 1, False), ((850, 90, 1040, 800), 1, False),
                           ((50, 908, 890, 144), 1, True), ((950, 908, 920, 144), 1, True)], gap=20)

    def draw_pieces(self, surface, layout):
        '''
        The pieces of the plan drawn in turn, each in its place only (clip) ; what the effects and the
        memories need (the darts of the volley, the values which change, the avatar of the player who
        plays) kept from the piece where it is seen
        '''
        page = (self.sx, self.sy)
        whole = (self.ox, self.oy, self.sx, self.sy, self.s)
        darts, spots, found, frames = {}, {}, None, []
        color = self.current()['color']
        for source, place, framed in self.portrait_plan():
            target = pygame.Rect(int(place[0] * page[0]), int(place[1] * page[1]), int(place[2] * page[0]), int(place[3] * page[1]))
            self.sx, self.sy = target.width / source[2], target.height / source[3]
            self.s = min(self.sx, self.sy)
            self.ox, self.oy = target.x - source[0] * self.sx, target.y - source[1] * self.sy
            if framed:
                # (the frame of the panel of the player who plays, around each of its pieces)
                frame = target.inflate(self.size(10), self.size(10))
                frames.append(frame)
                self.panel(surface, frame, PANEL, 215, self.size(32), color, max(1, self.size(5)))
            self.dart_spots, self.fx_spots, self.spot = {}, {}, None
            surface.set_clip(target)
            self.in_pieces = True
            try:
                layout(surface)
            finally:
                self.in_pieces = False
                surface.set_clip(None)
            darts.update({index: kept for index, kept in self.dart_spots.items() if target.contains(kept[0])})
            spots.update({key: kept for key, kept in self.fx_spots.items() if target.collidepoint(kept[0])})
            if self.spot is not None and found is None and target.collidepoint(self.point(*self.spot['center'])):
                found = dict(self.spot)
                found['screen_center'] = self.point(*self.spot['center'])
                found['screen_radius'] = self.size(self.spot['radius'])
                found['screen_panel'] = self.spot['panel'].clip(target) if not framed else target
                if self.spot.get('press') and target.collidepoint(self.box_rect(self.spot['press']).center):
                    found['screen_press'] = self.box_rect(self.spot['press']).clip(target)
                found['memory_width'] = self.size(self.spot.get('memory_width', 560))
        self.ox, self.oy, self.sx, self.sy, self.s = whole
        self.dart_spots, self.fx_spots = darts, spots
        if found is not None and frames:
            # (the panel of the player : all its pieces)
            panel = frames[0].unionall(frames[1:])
            found['screen_panel'] = panel
        self.spot = found
        self.spot_screen = found

    def draw_dynamic(self, now):
        if self.memory is not None and self.memory.get('start') is not None:
            self.draw_memory(now)

    # (nothing moves on these screens but « Appuyez » and the memories)
    def draw_score(self, now):
        return None

    def has_ties(self):
        return False

    def corner_due(self, now):
        return False

    def billboard_due(self, now):
        return False

    def draw_webcam(self, load=True):
        return None

    def freeze_spots(self):
        return []

    def avatar_sizes(self, data):
        return []

    def preload(self, players, teams=False):
        return

    # ------------------------------------------------------------------ « Appuyez » and the memories
    def card_rect(self):
        ''' The panel of the player who plays (its colour is under the band of « Appuyez ») '''
        if self.spot_screen is not None:
            return self.spot_screen['screen_panel']
        if self.spot is not None:
            return self.spot['panel']
        return self.rect(40, 100, 520, 960)

    def press_zone(self):
        '''
        On the panel of the player who plays when it is across the screen (the screens Horizontal,
        Scram Cricket), else across the screen in the middle of its height
        '''
        screen = self.spot_screen
        if screen is not None:
            # A portrait screen : on the panel of the player (pixels kept by draw_pieces)
            if screen.get('screen_press') is not None:
                return self.clear_of_darts(screen['screen_press'])
            panel = screen['screen_panel']
            band = pygame.Rect(panel.x, 0, panel.width, min(panel.height, self.size(250)))
            band.centery = panel.centery
            return self.clear_of_darts(band)
        if self.spot is not None and self.spot.get('press'):
            return self.clear_of_darts(self.box_rect(self.spot['press']))
        return self.clear_of_darts(self.rect(160, 415, 1600, 250))

    def memory_radius(self):
        if self.spot_screen is not None:
            return self.spot_screen['screen_radius']
        return self.size(self.spot['radius']) if self.spot is not None else self.size(110)

    def memory_geometry(self):
        '''
        The photo of a memory over the panel of the player who plays, centred on his avatar (kept in
        the panel), his avatar small on its edge
        '''
        panel = self.card_rect()
        spot = self.spot or {'center': (300, 210)}
        start = self.point(*spot['center'])
        memory_width = self.size(spot.get('memory_width', 560))
        if self.spot_screen is not None:
            start, memory_width = self.spot_screen['screen_center'], self.spot_screen['memory_width']
        room = panel.inflate(-self.size(30), -self.size(30))
        # (the band across the top : narrower, his volley at its right stays seen)
        width = min(room.width, memory_width, room.height * 4 // 3)
        target = pygame.Rect(0, 0, width, width * 3 // 4)
        target.center = start
        target.clamp_ip(room)
        small = max(self.size(36), target.height // 7)
        end = (target.right - small - self.size(10), target.bottom - small - self.size(10))
        big = pygame.Rect(0, 0, self.memory_radius() * 2 + self.size(30), self.memory_radius() * 2 + self.size(30))
        big.center = start
        tiny = pygame.Rect(0, 0, (small + self.size(10)) * 2, (small + self.size(10)) * 2)
        tiny.center = end
        zone = target.union(big).union(tiny).inflate(self.size(8), self.size(8)).clip(panel.inflate(-self.size(6), -self.size(6)))
        return zone, target, start, small, end

    # ------------------------------------------------------------------ Golf
    STROKES = {-1: GOLD, 0: GOLD, 1: GREEN, 2: RED, 3: (120, 120, 130), 4: BLUE, 5: (90, 90, 100)}

    def stroke(self, surface, center, radius, value, size=None):
        ''' The strokes of a hole in a disc of the colour of what it was (eagle, birdie...) '''
        self.disc(surface, center, radius, fill=self.STROKES.get(value, (90, 90, 100)))
        self.say(surface, value, size or radius * 1.2, BLACK_TEXT if value in (-1, 0) else WHITE, 'mm', center)

    def par_text(self, surface, value, size, at, anchor='mm'):
        ''' A score to the par : -4 green, +2 red, E white '''
        color = GREEN if value < 0 else RED if value > 0 else WHITE
        self.say(surface, f'{value:+d}' if value else 'E', size, color, anchor, at)

    def layout_golf(self, surface):
        golf = self.data['golf']
        lang = self.display.lang
        color = self.left_panel(surface, radius=80)
        self.say(surface, golf['hole_text'], 80, WHITE, 'lm', (80, 425), maxw=300)
        self.say(surface, golf['par_text'], 40, GREY, 'rm', (520, 435))
        for index, (segment, label, look) in enumerate(golf['values']):
            y = 510 + index * 46
            fill = self.STROKES.get(look, (90, 90, 100))
            self.pill(surface, (80, y - 22, 120, 44), segment, fill, BLACK_TEXT if self.dark(fill) else WHITE, 28, radius=10)
            self.say(surface, label, 32, WHITE, 'lm', (220, y), maxw=310)
        self.darts_row(surface, 70, 760, self.current().get('darts'), color, w=140, h=86)
        self.box(surface, (70, 866, 460, 164), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 886, GOLD)
        self.say(surface, lang.translate('modern-golf-shot'), 34, GOLD, 'lm', (124, 906), maxw=390)
        # (a little higher and smaller over the line of what to do)
        shot_size, shot_y = (52, 954) if golf.get('keep') else (60, 966)
        self.say(surface, golf.get('shot') or '-', shot_size, WHITE if golf.get('shot') else GREY, 'lm', (94, shot_y), maxw=410)
        if golf.get('keep'):
            # (« Garder : Joueur suivant / Améliorer : lancer », across the box)
            self.say(surface, golf['keep'], 26, GOLD, 'lm', (94, 1004), maxw=420)
        else:
            self.say(surface, lang.translate('modern-golf-last-counts'), 26, GREY, 'rm', (510, 1004), maxw=300)
        if self.solo():
            self.golf_solo(surface, golf)
        else:
            self.golf_table(surface, golf)

    def golf_table(self, surface, golf):
        lang = self.display.lang
        players = self.data['players']
        count = len(players)
        hole, holes = golf['hole'], golf['holes']
        back = holes > 9 and hole > 9
        # (the players in the order they throw, their rank still shown, when asked : Personnalisation du
        # jeu ; else by their ranking, the one who plays then not always first)
        if self.display.config.get_value('SectionGlobals', 'players_turn_order', False):
            order = list(range(count))
        else:
            order = sorted(range(count), key=lambda index: (players[index].get('rank', 1), players[index]['total'], index))
        head = 60
        row_h = min(110, (RH - head - 10) / count)
        table_h = head + row_h * count + 10
        self.box(surface, (RX, RY, RW, table_h))
        namew, allw = (300, 110) if back else (330, 0)
        x0 = RX + namew + allw
        cw = (RW - namew - allw - 230) / 9
        first = 10 if back else 1
        self.say(surface, lang.translate('modern-ranking' if order != list(range(count)) or count == 1 else 'modern-players'), 32, WHITE, 'lm',
                 (RX + 24, RY + 30), maxw=namew - 40)
        if back:
            self.say(surface, lang.translate('modern-golf-out'), 26, GREY, 'mm', (RX + namew + allw / 2, RY + 30))
        for index in range(9):
            number = first + index
            if number > holes:
                break
            self.say(surface, number, 26, GOLD if number == hole else GREY, 'mm', (x0 + cw * (index + 0.5), RY + 30))
        self.say(surface, lang.translate('modern-sheet-total'), 26, GREY, 'mm', (RX + RW - 160, RY + 30))
        self.say(surface, lang.translate('modern-golf-to-par'), 26, GREY, 'mm', (RX + RW - 60, RY + 30))
        radius = min(row_h / 2 - 6, 36)
        for rank, index in enumerate(order):
            entry = players[index]
            y = RY + head + row_h * rank
            middle = y + row_h / 2
            if index == self.data['current']:
                self.box(surface, (RX + 10, y, RW - 20, row_h - 4), entry['color'], radius=12, alpha=55)
            self.say(surface, entry['rank'], min(40, row_h * 0.5), GOLD if entry['rank'] == 1 else GREY, 'mm', (RX + 36, middle))
            self.face(surface, entry, (RX + 100, middle), row_h / 2 - 8)
            self.say(surface, entry['name'], min(46, row_h * 0.55), WHITE, 'lm', (RX + 100 + row_h / 2 + 6, middle),
                     maxw=namew - 110 - row_h / 2)
            card = entry['card']
            if back:
                self.box(surface, (RX + namew + 6, y + 4, allw - 12, row_h - 12), SUMMARY, radius=10)
                self.say(surface, sum(card.get(number, 0) for number in range(1, 10)), min(40, row_h * 0.5), WHITE, 'mm',
                         (RX + namew + allw / 2, middle))
            for column in range(9):
                number = first + column
                if number in card:
                    self.stroke(surface, (x0 + cw * (column + 0.5), middle), radius, card[number])
            self.say(surface, entry['total'], min(48, row_h * 0.6), WHITE, 'mm', (RX + RW - 160, middle))
            self.par_text(surface, entry['to_par'], min(44, row_h * 0.55), (RX + RW - 60, middle))
        self.hall(surface, (RX, RY + table_h + 20, RW, RH - table_h - 20))

    def golf_solo(self, surface, golf):
        lang = self.display.lang
        entry = self.current()
        card, hole, holes = entry['card'], golf['hole'], golf['holes']
        self.box(surface, (RX, RY, RW, 640))
        self.say(surface, lang.translate('modern-golf-card'), 40, WHITE, 'lm', (RX + 30, RY + 46), maxw=500)
        if holes <= 9:
            self.say(surface, lang.translate('modern-sheet-total'), 32, GREY, 'mm', (RX + RW - 130, RY + 46))
            cw = (RW - 200 - 260) / 9
            x0 = RX + 200
            for label, y in ((lang.translate('modern-golf-hole-row'), 140), (lang.translate('modern-golf-par-row'), 210),
                             (lang.translate('modern-golf-strokes'), 330), (lang.translate('modern-golf-to-par'), 520)):
                self.say(surface, label, 32, GREY, 'lm', (RX + 30, RY + y), maxw=160)
            run = 0
            for index in range(holes):
                number = index + 1
                cx = x0 + cw * (index + 0.5)
                if number == hole:
                    self.box(surface, (cx - cw / 2 + 4, RY + 100, cw - 8, 500), GOLD, radius=14, alpha=40)
                self.say(surface, number, 54, GOLD if number == hole else WHITE, 'mm', (cx, RY + 140))
                self.say(surface, golf['par'], 36, GREY, 'mm', (cx, RY + 210))
                if number in card:
                    value = card[number]
                    run += value - golf['par']
                    self.stroke(surface, (cx, RY + 330), 46, value, 60)
                    self.say(surface, golf['names'].get(value, ''), 24, GREY, 'mm', (cx, RY + 420), maxw=cw - 6)
                    self.par_text(surface, run, 44, (cx, RY + 520))
            self.say(surface, entry['total'], 130, WHITE, 'mm', (RX + RW - 130, RY + 300))
            self.par_text(surface, entry['to_par'], 70, (RX + RW - 130, RY + 480))
        else:
            cw = (RW - 200 - 300) / 9
            x0 = RX + 190
            self.say(surface, lang.translate('modern-sheet-total'), 30, GREY, 'mm', (RX + RW - 210, RY + 46))
            self.say(surface, lang.translate('modern-golf-to-par'), 30, GREY, 'mm', (RX + RW - 80, RY + 46))
            for block, (label, first) in enumerate(((lang.translate('modern-golf-out'), 1), (lang.translate('modern-golf-in'), 10))):
                y = RY + 120 + block * 260
                self.say(surface, label, 34, GREY, 'lm', (RX + 30, y + 110), maxw=150)
                played = []
                for index in range(9):
                    number = first + index
                    if number > holes:
                        break
                    cx = x0 + cw * (index + 0.5)
                    if number == hole:
                        self.box(surface, (cx - cw / 2 + 4, y, cw - 8, 220), GOLD, radius=14, alpha=40)
                    self.say(surface, number, 44, GOLD if number == hole else WHITE, 'mm', (cx, y + 30))
                    self.say(surface, golf['par_text_short'], 22, GREY, 'mm', (cx, y + 66))
                    if number in card:
                        played.append(card[number])
                        self.stroke(surface, (cx, y + 140), 40, card[number], 52)
                if played:
                    self.say(surface, sum(played), 70, WHITE, 'mm', (RX + RW - 210, y + 120))
                    self.par_text(surface, sum(played) - golf['par'] * len(played), 50, (RX + RW - 80, y + 120))
            self.hline(surface, RX + RW - 290, RX + RW - 20, RY + 610, (90, 90, 98), 2)
            to_par = entry['to_par']
            self.say(surface, f"{lang.translate('modern-golf-card-total')} : {entry['total']}  ({to_par:+d})" if to_par
                     else f"{lang.translate('modern-golf-card-total')} : {entry['total']}  (E)", 40, WHITE, 'rm', (RX + RW - 30, RY + 580))
        self.hall(surface, (RX, RY + 660, RW, 300))

    # ------------------------------------------------------------------ Bowling
    def pins(self, surface, center, down, size=34):
        ''' The 10 pins in a triangle, the ones knocked down grey '''
        cx, cy = center
        for row, numbers in enumerate(((7, 8, 9, 10), (4, 5, 6), (2, 3), (1,))):
            for index, number in enumerate(numbers):
                px = cx + (index - (len(numbers) - 1) / 2) * size * 2.1
                py = cy - 1.5 * size * 1.9 + row * size * 1.9
                fallen = number <= down
                body = self.rect(px - size * 0.55, py - size * 0.8, size * 1.1, size * 1.6)
                pygame.draw.ellipse(surface, (70, 70, 78) if fallen else WHITE, body)
                if not fallen:
                    pygame.draw.rect(surface, (220, 30, 30), self.rect(px - size * 0.45, py - size * 0.3, size * 0.9, size * 0.18))

    @staticmethod
    def frames_window(total, current, size=10):
        ''' The frames shown : the one played and the next ones stay, the first ones go in « 1 à k » '''
        if total <= size:
            return 1, total
        start = max(1, min(current - 6, total - size + 1))
        return start, start + size - 1

    @staticmethod
    def total_before(frames, number):
        ''' The score after the last frame played before this one (0 : none) '''
        played = [frame for frame_number, frame in frames.items() if frame_number < number]
        return max((frame['total'] for frame in played), default=0) if played else 0

    def layout_bowling(self, surface):
        bowling = self.data['bowling']
        color = self.left_panel(surface, radius=80)
        self.pins(surface, (190, 470), bowling['down'], 22)
        self.say(surface, bowling['pins_text'], 34, GOLD, 'mm', (190, 562), maxw=280)
        lang = self.display.lang
        self.say(surface, lang.translate('modern-bowling-lane'), 30, GREY, 'mm', (420, 400))
        self.say(surface, bowling['lane'] if bowling['lane'] is not None else '-', 120, WHITE, 'mm', (420, 480))
        self.darts_row(surface, 70, 600, self.current().get('darts'), color, w=140, h=86)
        self.gold_box(surface, 702, bowling['sign'], bowling['items'])
        self.say(surface, lang.translate('modern-bowling-free'), 28, GREY, 'lm', (80, 884))
        for number in range(1, 21):
            px, py = 80 + ((number - 1) % 10) * 44, 908 + ((number - 1) // 10) * 50
            free = number in bowling['free']
            self.pill(surface, (px, py, 40, 42), number, (0, 120, 60) if free else (50, 50, 58), WHITE if free else (110, 110, 120), 22, radius=8)
        if self.solo():
            self.bowling_solo(surface, bowling)
        else:
            self.bowling_table(surface, bowling)

    def bowling_solo(self, surface, bowling):
        lang = self.display.lang
        frames, current = self.current()['frames'], bowling['frame']
        start, end = self.frames_window(bowling['frames'], current)
        fw, fh = 104, 230
        hidden = start > 1
        sumw = 130 if hidden else 0
        tw = sumw + fw * (end - start + 1) + 40
        tx = RX + (RW - tw) / 2
        self.box(surface, (RX, RY, RW, 420))
        self.say(surface, lang.translate('modern-bowling-sheet'), 40, WHITE, 'lm', (RX + 30, RY + 46), maxw=600)
        self.say(surface, lang.translate('modern-sheet-total'), 32, GREY, 'rm', (RX + RW - 180, RY + 46))
        self.say(surface, self.current()['score'], 70, WHITE, 'rm', (RX + RW - 30, RY + 50))
        y0 = RY + 150
        if hidden:
            self.box(surface, (tx + 20, y0, sumw - 14, fh), SUMMARY, radius=14)
            self.say(surface, lang.translate('modern-bowling-first-frames').replace('{n}', str(start - 1)), 28, GREY, 'mm',
                     (tx + 20 + (sumw - 14) / 2, y0 - 26))
            self.say(surface, self.total_before(frames, start), 56, WHITE, 'mm', (tx + 20 + (sumw - 14) / 2, y0 + fh / 2))
        for index, number in enumerate(range(start, end + 1)):
            bx = tx + 20 + sumw + fw * index
            playing = number == current
            self.say(surface, number, 30, GOLD if playing else GREY, 'mm', (bx + fw / 2, y0 - 26))
            self.box(surface, (bx + 4, y0, fw - 8, fh), CELL, GOLD if playing else None, 3, 12)
            frame = frames.get(number)
            if frame is None:
                continue
            marks = frame['marks']
            if marks:
                self.say(surface, marks[0], 46, GOLD if marks[0] == 'X' else WHITE, 'mm', (bx + fw * 0.3, y0 + 48))
            if len(marks) > 1 or number < current:
                self.box(surface, (bx + fw * 0.52, y0 + 14, fw * 0.38, 66), (60, 60, 70), radius=8)
                if len(marks) > 1:
                    self.say(surface, marks[1], 46, GOLD if marks[1] in ('/', 'X') else WHITE, 'mm', (bx + fw * 0.71, y0 + 46))
            if len(marks) > 2:
                self.say(surface, marks[2], 34, GOLD if marks[2] == 'X' else WHITE, 'mm', (bx + fw / 2, y0 + 96))
            if number < current or not playing:
                self.say(surface, frame['total'], 50, WHITE, 'mm', (bx + fw / 2, y0 + 140))
            if frame['label']:
                self.say(surface, frame['label'], 22, GOLD, 'mm', (bx + fw / 2, y0 + 200), maxw=fw - 10)
        self.hall(surface, (RX, RY + 440, RW, 520))

    def bowling_table(self, surface, bowling):
        lang = self.display.lang
        players = self.data['players']
        count, current = len(players), bowling['frame']
        start, end = self.frames_window(bowling['frames'], current)
        hidden = start > 1
        head = 44
        row_h = min(130, (RH - head - 10) / count)
        table_h = head + row_h * count + 10
        self.box(surface, (RX, RY, RW, table_h))
        namew, sumw, totw = (220, 110, 100) if hidden else (240, 0, 110)
        fx0 = RX + namew + sumw
        fw = (RW - namew - sumw - totw - 10) / (end - start + 1)
        if hidden:
            self.say(surface, lang.translate('modern-bowling-first-frames').replace('{n}', str(start - 1)), 24, GREY, 'mm',
                     (RX + namew + sumw / 2, RY + 24))
        for index, number in enumerate(range(start, end + 1)):
            self.say(surface, number, 24, GOLD if number == current else GREY, 'mm', (fx0 + fw * (index + 0.5), RY + 24))
        self.say(surface, lang.translate('modern-sheet-total'), 24, GREY, 'mm', (RX + RW - totw / 2, RY + 24))
        two = row_h >= 70
        size = min(34, int(row_h * (0.3 if two else 0.38)))
        for row, entry in enumerate(players):
            y = RY + head + row_h * row
            frames = entry['frames']
            playing_row = row == self.data['current']
            if playing_row:
                self.box(surface, (RX + 8, y, RW - 16, row_h - 4), entry['color'], radius=12, alpha=55)
            radius = min(row_h / 2 - 8, 44 if not hidden else 40)
            self.face(surface, entry, (RX + 16 + radius, y + row_h / 2), radius)
            self.say(surface, entry['name'], min(40, int(row_h * 0.4)), WHITE, 'lm', (RX + 26 + 2 * radius, y + row_h / 2),
                     maxw=namew - 36 - 2 * radius)
            if hidden:
                self.box(surface, (RX + namew + 4, y + 3, sumw - 10, row_h - 10), SUMMARY, radius=8)
                self.say(surface, self.total_before(frames, start), int(size * 1.15), WHITE, 'mm', (RX + namew + sumw / 2 - 1, y + row_h / 2 - 2))
            for index, number in enumerate(range(start, end + 1)):
                bx = fx0 + fw * index
                playing = playing_row and number == current
                self.box(surface, (bx + 3, y + 3, fw - 6, row_h - 10), CELL, GOLD if playing else None, 2, 8)
                frame = frames.get(number)
                if frame is None:
                    continue
                marks = frame['marks']
                top = y + (row_h * 0.3 if two else row_h / 2 - 3)
                for slot, mark in enumerate(marks[:3]):
                    self.say(surface, mark, size, GOLD if mark in ('X', '/') else WHITE, 'mm', (bx + fw * (0.25 + slot * 0.3), top))
                if not playing:
                    if two:
                        self.say(surface, frame['total'], int(size * 1.15), WHITE, 'mm', (bx + fw / 2, y + row_h * 0.68))
                    else:
                        self.say(surface, frame['total'], size, WHITE, 'rm', (bx + fw - 8, top))
            self.say(surface, entry['score'], min(48, int(row_h * 0.5)), WHITE, 'mm', (RX + RW - totw / 2, y + row_h / 2))
        self.hall(surface, (RX, RY + table_h + 20, RW, RH - table_h - 20))

    # ------------------------------------------------------------------ Baseball
    def layout_baseball(self, surface):
        import math    # pylint: disable=import-outside-toplevel
        baseball = self.data['baseball']
        lang = self.display.lang
        players = self.data['players']
        current = self.current()
        color = current['color']
        four = len(players) >= 4
        field_h, side, cy, inset, square, runner = (440, 135, 305, 46, 30, 22) if four else (520, 170, 350, 56, 36, 26)
        # The field : the grass, the outfield, the diamond and its bases (the runners : the avatar of the batter)
        self.box(surface, (40, 100, 900, field_h), (20, 90, 45), radius=30, alpha=235)
        cx = 490
        # (inside the clip of a piece of a portrait screen)
        kept_clip = surface.get_clip()
        surface.set_clip(self.box_rect((40, 100, 900, field_h)).inflate(-self.size(6), -self.size(6)).clip(kept_clip))
        reach = side * 2.5
        home = (cx, cy + side)
        arc = [self.point(*home)] + [self.point(home[0] + reach * math.cos(math.radians(angle)), home[1] + reach * math.sin(math.radians(angle)))
                                     for angle in range(225, 316, 5)]
        pygame.draw.polygon(surface, (30, 120, 60), arc)
        surface.set_clip(kept_clip)
        corners = [(cx, cy - side), (cx + side, cy), (cx, cy + side), (cx - side, cy)]
        pygame.draw.polygon(surface, (170, 120, 70), [self.point(*corner) for corner in corners])
        pygame.draw.polygon(surface, WHITE, [self.point(*corner) for corner in corners], max(2, self.size(4)))
        inner = [(cx, cy - side + inset), (cx + side - inset, cy), (cx, cy + side - inset), (cx - side + inset, cy)]
        pygame.draw.polygon(surface, (30, 120, 60), [self.point(*corner) for corner in inner])
        for number, (bx, by) in zip((1, 2, 3), (corners[1], corners[0], corners[3])):
            pygame.draw.rect(surface, WHITE, self.rect(bx - square / 2, by - square / 2, square, square))
            if number <= current['bases']:
                self.face(surface, current, (bx, by - square / 2 - runner - 4), runner)
        self.face(surface, current, (cx, cy + side + 6), runner + 8)
        self.say(surface, baseball['batting'], 26 if four else 28, WHITE, 'lm', (cx + runner + 22, cy + side + 6), maxw=400)
        self.say(surface, baseball['runners'], 32 if four else 34, GOLD, 'lm', (70, 136 if four else 140), maxw=400)
        # The batter : his home, the rules, his darts, what to aim at
        bx0 = 970
        self.box(surface, (bx0, 100, 910, field_h), PANEL, color, 5, 30)
        # (« Retirez les fléchettes » on the innings : under the darts it covered what to aim at)
        self.spot = {'panel': self.box_rect((bx0, 100, 910, field_h)), 'center': (bx0 + 120, 250 if not four else 235),
                     'radius': 70 if not four else 60,
                     'press': (160, 620 if four else 700, 1600, 250)}
        self.say(surface, lang.translate('modern-baseball-home'), 32 if four else 34, GREY, 'lm', (bx0 + 40, 136 if four else 140))
        self.say(surface, current['home'], 140 if four else 160, WHITE, 'mm', (bx0 + 115 if four else bx0 + 120, 235 if four else 250))
        rules = baseball['rules']
        if four:
            rows = [150, 182, 214, 246] if len(rules) > 3 else [160, 200, 240]
            size, left, darts_y, dart_w, dart_h, sign_y = (25 if len(rules) > 3 else 28), bx0 + 250, 290, 160, 76, 410
        else:
            rows = [175, 212, 249, 286] if len(rules) > 3 else [190, 235, 280]
            size, left, darts_y, dart_w, dart_h, sign_y = (27 if len(rules) > 3 else 30), bx0 + 260, 340, 170, 90, 490
        for rule, y in zip(rules, rows):
            self.say(surface, rule, size, GOLD if rule is rules[-1] and len(rules) > 3 else WHITE, 'lm', (left, y), maxw=bx0 + 890 - left)
        self.darts_row(surface, left, darts_y, current.get('darts'), color, w=dart_w, h=dart_h)
        self.sign(surface, (bx0 + 30, sign_y, 850, 100), lang.translate('modern-baseball-aim'), baseball['aim'], pill_w=104)
        # The innings
        top = 560 if four else 640
        height = 1060 - top
        self.box(surface, (40, top, 1840, height))
        start, end = self.frames_window(baseball['innings'], baseball['inning'], 9)
        hx = 460
        cw = (1840 - (hx - 40) - 180) / 9
        for column, inning in enumerate(range(start, end + 1)):
            self.say(surface, inning, 30, GOLD if inning == baseball['inning'] else GREY, 'mm', (hx + cw * (column + 0.5), top + 30))
        self.say(surface, lang.translate('modern-points'), 30, GREY, 'mm', (40 + 1840 - 90, top + 30))
        # (the records of the borne : no room for their box, the best of the first, in the free head)
        hall = self.data.get('hall') or []
        if hall:
            label, value = hall[0]
            self.say(surface, f'{label} : {value}' if value else label, 28, GOLD, 'lm', (70, top + 30), maxw=hx - 90)
        row_h = min(150, (height - 66) / len(players))
        for row, entry in enumerate(players):
            y = top + 58 + row_h * row
            middle = y + row_h / 2
            if row == self.data['current']:
                self.box(surface, (50, y, 1820, row_h - 6), entry['color'], radius=12, alpha=55)
            radius = min(row_h / 2 - 8, 46 if four else 50)
            self.face(surface, entry, (70 + radius, middle), radius)
            left = 90 + 2 * radius
            self.say(surface, entry['name'], min(50, row_h * 0.5), WHITE, 'lm', (left, middle - 14), maxw=hx - left - 20)
            home_text = self.say(surface, f"{lang.translate('modern-baseball-home-short')} {entry['home']}", 28, GREY, 'lm', (left, middle + 26))
            # (his runners : three small bases, filled in his colour)
            x = self.design_x(home_text.right) + 16
            for base in range(3):
                pygame.draw.rect(surface, entry['color'] if base < entry['bases'] else (70, 70, 78),
                                 self.rect(x + base * 24, middle + 18, 16, 16), 0 if base < entry['bases'] else max(1, self.size(2)))
            for column, inning in enumerate(range(start, end + 1)):
                if inning in entry['innings']:
                    self.say(surface, entry['innings'][inning], min(64, row_h * 0.6), WHITE, 'mm', (hx + cw * (column + 0.5), middle))
            self.say(surface, entry['score'], min(72, row_h * 0.65), WHITE, 'mm', (40 + 1840 - 90, middle))

    # ------------------------------------------------------------------ Snooker
    BALLS = {'red': (200, 20, 20), 2: (250, 210, 0), 3: (0, 160, 70), 4: (140, 80, 30), 5: (30, 110, 230), 6: (240, 110, 170),
             7: (20, 20, 20), 'bull': (255, 200, 0)}

    def ball(self, surface, center, radius, kind, label, ring=WHITE):
        fill = self.BALLS.get(kind, (200, 20, 20))
        self.disc(surface, center, radius, fill=fill, outline=ring, width=2)
        self.say(surface, label, radius * 0.95, BLACK_TEXT if kind in (2, 'bull') else WHITE, 'mm', center)

    def layout_snooker(self, surface):
        snooker = self.data['snooker']
        lang = self.display.lang
        players = self.data['players']
        current = self.current()
        color = current['color']
        # The table : its wood, its cloth and its pockets
        self.box(surface, (40, 100, 1300, 700), (110, 70, 40), radius=40, alpha=245)
        fx, fy, fw, fh = 74, 134, 1232, 632
        self.box(surface, (fx, fy, fw, fh), (20, 120, 60), radius=18, alpha=255)
        for px, py in ((fx, fy), (fx + fw / 2, fy), (fx + fw, fy), (fx, fy + fh), (fx + fw / 2, fy + fh), (fx + fw, fy + fh)):
            self.disc(surface, (px, py), 24, fill=(10, 10, 10))
        # The reds : those still on the table (a gold ring : to play), the places of those potted
        reds = snooker['reds_all'] or snooker['reds']
        columns = 3 if len(reds) <= 9 else 4
        rows = (len(reds) + columns - 1) // columns
        step = 84 if rows <= 4 else 74
        left = fx + 1000 - (columns - 1) * step / 2
        top = fy + 300 - (rows - 1) * step / 2
        for index, number in enumerate(reds):
            center = (left + (index % columns) * step, top + (index // columns) * step)
            if number in snooker['reds']:
                self.ball(surface, center, step * 0.45, 'red', number, GOLD if 'red' in snooker['playable'] else WHITE)
            else:
                self.disc(surface, center, step * 0.45, outline=(60, 150, 90), width=2)
        for index, number in enumerate(range(2, 8)):
            center = (fx + 120 + (index % 3) * 110, fy + 220 + (index // 3) * 110)
            if number in snooker['colors']:
                self.ball(surface, center, 42, number, number, GOLD if number in snooker['playable'] else WHITE)
                if number in snooker['playable']:
                    self.disc(surface, center, 50, outline=GOLD, width=5)
            else:
                self.disc(surface, center, 42, outline=(60, 150, 90), width=2)
        if snooker['bull']:
            self.ball(surface, (fx + 640, fy + 300), 40, 'bull', 'B')
            self.say(surface, lang.translate('modern-snooker-bull'), 28, WHITE, 'mm', (fx + 640, fy + 368), maxw=240)
        self.say(surface, snooker['play'], 50, GOLD, 'lm', (fx + 40, fy + fh - 60), maxw=fw * 0.6)
        self.say(surface, snooker['left'], 32, WHITE, 'rm', (fx + fw - 40, fy + fh - 60), maxw=fw * 0.35)
        # The players (alone : his score in big)
        lx = 1370
        if self.solo():
            self.box(surface, (lx, 100, 510, 700), PANEL, color, 4, 24)
            self.say(surface, lang.translate('modern-score'), 36, GREY, 'mm', (lx + 255, 150))
            self.say(surface, current['score'], 220, WHITE, 'mm', (lx + 255, 300))
            hall = self.data.get('hall') or []
            stats = snooker['stats'] + ([(lang.translate('modern-hall-record'), hall[0][1])] if hall and hall[0][1] else [])
            for index, (label, value) in enumerate(stats[:4]):
                y = 480 + index * 72
                self.say(surface, label, 32, GREY, 'lm', (lx + 30, y), maxw=260)
                self.say(surface, value, 44, GOLD if index == 3 else WHITE, 'rm', (lx + 480, y), maxw=190)
        else:
            row_h = min(140, 700 / len(players))
            for index, entry in enumerate(players):
                y = 100 + row_h * index
                playing = index == self.data['current']
                self.box(surface, (lx, y + 4, 510, row_h - 10), PANEL, entry['color'] if playing else None, 4, 18)
                radius = min(row_h / 2 - 14, 50)
                self.face(surface, entry, (lx + 20 + radius, y + row_h / 2), radius)
                self.say(surface, entry['name'], min(44, row_h * 0.36), WHITE, 'lm', (lx + 40 + 2 * radius, y + row_h / 2 - (14 if playing else 0)),
                         maxw=300 - 2 * radius)
                if playing:
                    self.say(surface, lang.translate('modern-snooker-playing'), 24, GOLD, 'lm', (lx + 40 + 2 * radius, y + row_h / 2 + 24))
                self.say(surface, entry['score'], min(90, row_h * 0.6), WHITE, 'rm', (lx + 490, y + row_h / 2))
            self.hall(surface, (lx, 100 + row_h * len(players) + 16, 510, 700 - row_h * len(players) - 16))
        # His break : the balls of his turn
        self.box(surface, (40, 830, 1840, 230), PANEL, color, 4, 28)
        self.spot = {'panel': self.box_rect((40, 830, 1840, 230)), 'center': (130, 945), 'radius': 70}
        self.face(surface, current, (130, 945), 70)
        self.say(surface, current['name'], 52, WHITE, 'lm', (220, 915), maxw=180)
        self.say(surface, lang.translate('modern-snooker-break'), 30, GREY, 'lm', (220, 975))
        # (from the left, right of his name : a break of 100 or more went over it)
        written = self.say(surface, snooker['break'], 110, WHITE, 'lm', (410, 945), maxw=170)
        # (the balls after it : a break of 100 or more pushes them)
        x = max(560, int(self.design_x(written.right)) + 64)
        for kind, value in snooker['potted']:
            self.ball(surface, (x, 945), 44, value if kind == 'color' else kind, 'B' if kind == 'bull' else value)
            x += 110
        if x <= 560 + 110 * 6:
            self.disc(surface, (x, 945), 44, outline=GREY, width=2)
            self.say(surface, '?', 40, GREY, 'mm', (x, 945))
        self.say(surface, snooker['note'], 30, GREY, 'lm', (1360, 900), maxw=500)
        self.say(surface, snooker['foul'], 30, (230, 80, 80) if snooker['fouled'] else GREY, 'lm', (1360, 990), maxw=500)

    # ------------------------------------------------------------------ Tennis
    def dartboard(self, surface, center, radius, colors, lit=(), number_size=22):
        ''' A target : the colour of each number (colors {number: rgb}), the numbers around it (number_size : their size) '''
        import math    # pylint: disable=import-outside-toplevel
        cx, cy = center
        for index, number in enumerate(cmodern.BOARD):
            start = -99 + index * 18
            points = [self.point(cx, cy)] + [self.point(cx + radius * math.cos(math.radians(angle)), cy + radius * math.sin(math.radians(angle)))
                                             for angle in range(start, start + 19, 3)]
            pygame.draw.polygon(surface, colors.get(number, (45, 45, 52)), points)
            pygame.draw.polygon(surface, (15, 15, 18), points, max(1, self.size(2)))
            angle = math.radians(start + 9)
            self.say(surface, number, number_size + 4 if number in lit else number_size, GOLD if number in lit else WHITE, 'mm',
                     (cx + (radius + number_size * 0.9) * math.cos(angle), cy + (radius + number_size * 0.9) * math.sin(angle)))
        self.disc(surface, center, radius * 0.16, fill=colors.get('B', (45, 45, 52)), outline=(15, 15, 18), width=2)

    SIDES = ((0, 150, 60), (30, 90, 200))

    def layout_tennis(self, surface):
        tennis = self.data['tennis']
        lang = self.display.lang
        players = self.data['players']
        current = self.current()
        # The board of the score : the sides, the server, the games of each set, the points
        tx, ty, tw = 160, 110, 1600
        self.box(surface, (tx, ty, tw, 330), (20, 30, 60), radius=24, alpha=235)
        sets = tennis['sets']
        sx = tx + 800
        cw = min(170, 520 / max(1, len(sets)))
        for number in range(len(sets)):
            self.say(surface, lang.translate('modern-tennis-set').replace('{n}', str(number + 1)), 28,
                     GOLD if number == tennis['set_now'] else GREY, 'mm', (sx + cw * (number + 0.5), ty + 34))
        self.say(surface, lang.translate('modern-tennis-game'), 28, GREY, 'mm', (tx + tw - 150, ty + 34))
        for side, members in enumerate(tennis['sides']):
            y = ty + 70 + side * 128
            self.box(surface, (tx + 16, y, tw - 32, 116), (35, 45, 80), radius=16, alpha=235)
            for slot, index in enumerate(members):
                entry = players[index]
                self.face(surface, entry, (tx + 80 + slot * 290, y + 58), 42)
                written = self.say(surface, entry['name'], 44, WHITE, 'lm', (tx + 134 + slot * 290, y + 58), maxw=170 if len(members) > 1 else 560)
                if index == self.data['current']:
                    self.disc(surface, (self.design_x(written.right) + 24, y + 58), 14, fill=(210, 240, 40))
            for number, values in enumerate(sets):
                self.say(surface, values[side], 70, WHITE, 'mm', (sx + cw * (number + 0.5), y + 58))
            self.box(surface, (tx + tw - 240, y + 12, 180, 92), GOLD, radius=14, alpha=245)
            self.say(surface, tennis['points'][side], 72, BLACK_TEXT, 'mm', (tx + tw - 150, y + 58), maxw=170)
        # The court on the target : the camp of the server in his colour, the other camp, the net, the out
        self.box(surface, (40, 470, 760, 590))
        server, other = self.SIDES[tennis['server_side']], self.SIDES[1 - tennis['server_side']]
        colors = {number: server for number in tennis['mine']}
        colors.update({number: other for number in tennis['other']})
        colors.update({number: (150, 150, 160) for number in tennis['net']})
        colors.update({number: (200, 30, 30) for number in tennis['out']})
        colors['B'] = WHITE
        lit = ()
        if tennis['target'] is not None:
            colors[tennis['target']] = GOLD
            lit = (tennis['target'],)
        self.dartboard(surface, (330, 765), 230, colors, lit)
        for index, (label, fill) in enumerate(((tennis['names'][0], self.SIDES[0]), (tennis['names'][1], self.SIDES[1]),
                                               (lang.translate('modern-tennis-net'), (150, 150, 160)), (lang.translate('modern-tennis-out'), (200, 30, 30)))):
            y = 560 + index * 44
            self.disc(surface, (640, y), 12, fill=fill)
            # (a side of two players : a name on each line, the two shrank to nothing on one)
            names = str(label).split(' / ')
            if len(names) == 2:
                self.say(surface, names[0], 22, WHITE, 'lm', (662, y - 11), maxw=130)
                self.say(surface, names[1], 22, WHITE, 'lm', (662, y + 11), maxw=130)
            else:
                self.say(surface, label, 28, WHITE, 'lm', (662, y), maxw=130)
        # The player who serves
        color = current['color']
        self.box(surface, (830, 470, 1050, 590), PANEL, color, 5, 30)
        self.spot = {'panel': self.box_rect((830, 470, 1050, 590)), 'center': (980, 640), 'radius': 110}
        self.face(surface, current, (980, 640), 110)
        self.say(surface, current['name'], 56, WHITE, 'mm', (980, 800), maxw=280)
        self.say(surface, lang.translate('modern-tennis-serving'), 30, GOLD, 'mm', (980, 845))
        for index, line in enumerate(tennis['status'][:2]):
            self.say(surface, line, 32, GOLD if index == 0 else GREY, 'lm', (1150, 560 + index * 50), maxw=700)
        self.darts_row(surface, 1150, 700, current.get('darts'), color, w=210, h=110)
        if tennis['target'] is not None:
            self.sign(surface, (870, 900, 970, 110), lang.translate('modern-tennis-send-back'), [(str(tennis['target']), GOLD)], pill_w=150)
        else:
            self.sign(surface, (870, 900, 970, 110), lang.translate('modern-tennis-serve'), [])

    # ------------------------------------------------------------------ Cricket, Mickey
    def team_badge(self, surface, center, index):
        ''' The number of his team, in a gold disc on the edge of his avatar '''
        self.disc(surface, center, 15, fill=GOLD)
        self.say(surface, index + 1, 22, BLACK_TEXT, 'mm', center)

    def mark_color(self, entry, value, dead):
        return DEAD if dead else (WHITE if value < 3 else entry['color'])

    def top_band(self, surface, turn, sign, items, extra=None):
        ''' The player who plays across the top (the screens Horizontal) : his volley, his darts, the sign '''
        current = self.current()
        color = current['color']
        self.box(surface, (40, 100, 1840, 300), PANEL, color, 5, 30)
        self.spot = {'panel': self.box_rect((40, 100, 1840, 300)), 'center': (170, 225), 'radius': 95, 'press': (60, 125, 1800, 250),
                     'memory_width': 290}
        self.face(surface, current, (170, 225), 95)
        self.say(surface, current['name'], 52, WHITE, 'mm', (170, 362), maxw=250)
        self.say(surface, turn[0], 32, GREY, 'mm', (480, 160), maxw=210)
        self.say(surface, turn[1], 150, WHITE, 'mm', (480, 280), maxw=210)
        self.darts_row(surface, 610, 150, current.get('darts'), color, w=170, h=110)
        if extra:
            self.say(surface, extra, 30, GOLD, 'lm', (610, 330), maxw=1240)
        # (higher with many numbers : their pills on two rows)
        box = (1220, 180, 640, 110) if len(items) <= 5 else (1220, 130, 640, 190)
        self.sign(surface, box, sign, [(label, color) for label in items])

    def layout_cricket(self, surface):
        cricket = self.data['cricket']
        # (a portrait screen : the numbers in rows, the players in columns, whatever the choice : the
        # players in lines across a narrow screen are too small)
        if cricket['sens'] == 'horizontal' and not getattr(self, 'portrait', False):
            self.top_band(surface, cricket['turn'], cricket['sign'], cricket['sign_items'])
            if self.solo():
                self.cricket_h_solo(surface, cricket)
            else:
                self.cricket_h(surface, cricket)
            return
        color = self.left_panel(surface)
        self.say(surface, cricket['turn'][0], 34, GREY, 'mm', (300, 450), maxw=460)
        self.say(surface, cricket['turn'][1], 180, WHITE, 'mm', (300, 575), maxw=460)
        self.darts_row(surface, 70, 690, self.current().get('darts'), color, w=140)
        self.gold_box(surface, 820, cricket['sign'], [(label, color) for label in cricket['sign_items']])
        if self.solo():
            self.cricket_v_solo(surface, cricket)
        else:
            self.cricket_v(surface, cricket)

    def cricket_v(self, surface, cricket):
        lang = self.display.lang
        players = self.data['players']
        columns, count = cricket['columns'], len(players)
        numw, head, foot = 110, 130, 110
        row_h = (RH - head - foot) / len(columns)
        cw = min(300, (RW - 130) / count)
        tw = numw + cw * count + 20
        self.box(surface, (RX, RY, tw, RH))
        for index, entry in enumerate(players):
            cx = RX + numw + cw * (index + 0.5)
            if index == self.data['current']:
                self.box(surface, (cx - cw / 2 + 4, RY + 8, cw - 8, RH - 16), entry['color'], radius=16, alpha=50)
            self.face(surface, entry, (cx, RY + 50), 34)
            if cricket['teams']:
                self.team_badge(surface, (cx + 30, RY + 24), cricket['teams'][index])
            self.say(surface, entry['name'], 28, WHITE, 'mm', (cx, RY + 108), maxw=cw - 10)
            self.say(surface, entry['score'], 52, WHITE, 'mm', (cx, RY + RH - foot + 40), maxw=cw - 10)
            self.say(surface, f"{lang.translate('modern-mpr')} {entry['mpr']}", 22, GREY, 'mm', (cx, RY + RH - foot + 84), maxw=cw - 10)
        for row, label in enumerate(columns):
            y = RY + head + row_h * (row + 0.5)
            dead = row in cricket['dead']
            self.hline(surface, RX + 16, RX + tw - 16, RY + head + row_h * row)
            self.say(surface, label, min(52, row_h * 0.7), GREY if dead else GOLD, 'mm', (RX + numw / 2 + 6, y))
            for index, entry in enumerate(players):
                value = entry['marks'][row]
                self.marks(surface, RX + numw + cw * (index + 0.5), y, value, self.mark_color(entry, value, dead), min(20, row_h * 0.26))
        self.hall(surface, (RX + tw + 20, RY, 1880 - RX - tw - 20, RH))

    def cricket_v_solo(self, surface, cricket):
        lang = self.display.lang
        entry = self.current()
        columns = cricket['columns']
        tw, head, foot = 600, 90, 200
        row_h = (RH - head - foot) / len(columns)
        self.box(surface, (RX, RY, tw, RH))
        self.say(surface, lang.translate('modern-cricket-card'), 40, WHITE, 'lm', (RX + 30, RY + 46), maxw=200)
        self.say(surface, lang.translate('modern-cricket-marks'), 26, GREY, 'mm', (RX + 290, RY + 50))
        for row, label in enumerate(columns):
            y = RY + head + row_h * (row + 0.5)
            self.hline(surface, RX + 16, RX + tw - 16, RY + head + row_h * row)
            self.say(surface, label, min(52, row_h * 0.7), GOLD, 'mm', (RX + 70, y))
            value = entry['marks'][row]
            self.marks(surface, RX + 290, y, value, WHITE if value < 3 else entry['color'], min(24, row_h * 0.28))
            self.say(surface, cricket['left'][row], min(40, row_h * 0.45), GREY, 'mm', (RX + 480, y), maxw=200)
        bottom = RY + RH - foot
        self.hline(surface, RX + 16, RX + tw - 16, bottom, (90, 90, 98), 2)
        self.say(surface, lang.translate('modern-score'), 32, GREY, 'mm', (RX + 170, bottom + 50))
        self.say(surface, entry['score'], 100, WHITE, 'mm', (RX + 170, bottom + 130), maxw=260)
        self.say(surface, lang.translate('modern-mpr'), 32, GREY, 'mm', (RX + 440, bottom + 50))
        self.say(surface, entry['mpr'], 100, WHITE, 'mm', (RX + 440, bottom + 130), maxw=260)
        self.hall(surface, (RX + tw + 20, RY, RW - tw - 20, RH))

    def cricket_h(self, surface, cricket):
        lang = self.display.lang
        players = self.data['players']
        columns, count = cricket['columns'], len(players)
        tx, ty, tw = 40, 420, 1840
        namew, endw = 330, 290
        cw = (tw - namew - endw) / len(columns)
        head = 80
        row_h = min(130, (640 - head - 10) / count)
        table_h = head + row_h * count + 10
        self.box(surface, (tx, ty, tw, table_h))
        for index, label in enumerate(columns):
            self.say(surface, label, 46, GREY if index in cricket['dead'] else GOLD, 'mm', (tx + namew + cw * (index + 0.5), ty + 42))
        self.say(surface, lang.translate('modern-points'), 30, GREY, 'mm', (tx + tw - 200, ty + 42))
        self.say(surface, lang.translate('modern-mpr'), 30, GREY, 'mm', (tx + tw - 70, ty + 42))
        for row, entry in enumerate(players):
            y = ty + head + row_h * row
            middle = y + row_h / 2
            if row == self.data['current']:
                self.box(surface, (tx + 10, y, tw - 20, row_h - 6), entry['color'], radius=14, alpha=50)
            radius = min(row_h / 2 - 10, 44)
            self.face(surface, entry, (tx + 20 + radius, middle), radius)
            if cricket['teams']:
                self.team_badge(surface, (tx + 20 + radius * 1.8, middle - radius * 0.8), cricket['teams'][row])
            self.say(surface, entry['name'], min(40, row_h * 0.45), WHITE, 'lm', (tx + 40 + 2 * radius, middle), maxw=namew - 60 - 2 * radius)
            for index in range(len(columns)):
                value = entry['marks'][index]
                self.marks(surface, tx + namew + cw * (index + 0.5), middle, value, self.mark_color(entry, value, index in cricket['dead']),
                           min(22, row_h * 0.27, cw * 0.27))
            self.say(surface, entry['score'], min(52, row_h * 0.55), WHITE, 'mm', (tx + tw - 200, middle), maxw=170)
            self.say(surface, entry['mpr'], min(44, row_h * 0.4), GREY, 'mm', (tx + tw - 70, middle), maxw=110)
        self.hall(surface, (tx, ty + table_h + 20, tw, 640 - table_h - 20))

    def cricket_h_solo(self, surface, cricket):
        lang = self.display.lang
        entry = self.current()
        columns = cricket['columns']
        cw = 108 if len(columns) > 9 else 140
        namew, endw = 230, 300
        tw = namew + cw * len(columns) + endw
        tx, ty = 40 + (1840 - tw) / 2, 420
        head, row_h = 70, 190
        self.box(surface, (tx, ty, tw, head + row_h + 10))
        for index, label in enumerate(columns):
            self.say(surface, label, 44, GOLD, 'mm', (tx + namew + cw * (index + 0.5), ty + 38))
        self.say(surface, lang.translate('modern-score'), 30, GREY, 'mm', (tx + tw - 210, ty + 38))
        self.say(surface, lang.translate('modern-mpr'), 30, GREY, 'mm', (tx + tw - 70, ty + 38))
        y = ty + head
        self.say(surface, lang.translate('modern-cricket-card'), 40, WHITE, 'lm', (tx + 26, y + row_h * 0.36), maxw=namew - 40)
        self.say(surface, lang.translate('modern-cricket-marks'), 26, GREY, 'lm', (tx + 26, y + row_h * 0.36 + 34), maxw=namew - 40)
        for index in range(len(columns)):
            cx = tx + namew + cw * (index + 0.5)
            value = entry['marks'][index]
            self.marks(surface, cx, y + row_h * 0.38, value, WHITE if value < 3 else entry['color'], min(26, cw * 0.24))
            self.say(surface, cricket['left'][index], 24, GREY, 'mm', (cx, y + row_h * 0.8), maxw=cw - 8)
        self.say(surface, entry['score'], 80, WHITE, 'mm', (tx + tw - 210, y + row_h / 2), maxw=170)
        self.say(surface, entry['mpr'], 50, GREY, 'mm', (tx + tw - 70, y + row_h / 2), maxw=120)
        self.hall(surface, (40, ty + head + row_h + 30, 1840, 640 - head - row_h - 30))

    # ------------------------------------------------------------------ Scram Cricket
    def layout_scram(self, surface):
        scram = self.data['scram']
        if scram['sens'] == 'horizontal':
            role = scram['role']
            self.top_band(surface, scram['turn'], scram['sign'], scram['sign_items'],
                          extra=f"{scram['roles'][role]} : {scram['whats'][role]}")
            self.scram_h(surface, scram)
        else:
            self.scram_v(surface, scram)

    def scram_v(self, surface, scram):
        ''' The numbers in rows : the side which scores on the left, the one which blocks on the right '''
        lang = self.display.lang
        players = self.data['players']
        columns = scram['columns']
        team = len(scram['sides'][0]) > 1
        # (the side of the player who throws framed in his colour : the side which scores always framed
        # in gold said nothing of whose turn it is)
        playing = self.data['current']
        for side, members in enumerate(scram['sides']):
            x0, x1 = (40, 840) if side == 0 else (1080, 1880)
            left = side == 0
            self.box(surface, (x0, 100, x1 - x0, 230), PANEL, players[playing]['color'] if playing in members else None, 6, 28)
            edge, anchor = (x0 + 30, 'lm') if left else (x1 - 30, 'rm')
            self.say(surface, scram['roles'][side], 48, GOLD if left else GREY, anchor, (edge, 140), maxw=480)
            self.say(surface, scram['whats'][side], 26, GREY, anchor, (edge, 182), maxw=720)
            radius = 46 if team else 56
            for rank, index in enumerate(members):
                cx = x0 + 80 + rank * 200 if left else x1 - 80 - rank * 200
                self.face(surface, players[index], (cx, 262), radius)
                self.say(surface, players[index]['name'], 30 if team else 42, WHITE, 'lm' if left else 'rm',
                         (cx + radius + 12 if left else cx - radius - 12, 262), maxw=(200 - 2 * radius - 24) if team else 300)
            if left:
                self.say(surface, scram['scores'][0], 130, WHITE, 'rm', (x1 - 30, 250), maxw=300)
            else:
                self.say(surface, scram['count'], 90, WHITE, 'lm', (x0 + 30, 245), maxw=300)
                if scram['switched']:
                    self.say(surface, f"{lang.translate('modern-score')} {scram['scores'][1]}", 28, GREY, 'lm', (x0 + 34, 308), maxw=300)
        top, row_h = 372, min(72, 504 / len(columns))
        height = row_h * len(columns) + 30
        self.box(surface, (40, top - 20, 800, height))
        self.box(surface, (1080, top - 20, 800, height))
        self.box(surface, (860, top - 20, 200, height), (45, 45, 52))
        blockers = scram['sides'][1]
        if len(blockers) > 1:
            # (a team : whose marks are in each column)
            for rank, index in enumerate(blockers):
                self.face(surface, players[index], (1200 + rank * 130, top - 20), 17)
        for row, label in enumerate(columns):
            y = top + row_h * (row + 0.5)
            closed = row in scram['closed']
            self.say(surface, label, min(54, row_h * 0.72), GREY if closed else GOLD, 'mm', (960, y))
            self.say(surface, scram['points'][row], min(46, row_h * 0.62), GREY if closed else WHITE, 'rm', (800, y), maxw=160)
            self.say(surface, scram['closed_by'] if closed else scram['open'], min(28, row_h * 0.4), GREY if closed else GOLD, 'lm',
                     (70, y), maxw=560)
            for rank, marks in enumerate(scram['block']):
                value = marks[row]
                color = DEAD if closed else (players[blockers[rank]]['color'] if value >= 3 else WHITE)
                self.marks(surface, 1200 + rank * 130, y, value, color, min(22, row_h * 0.3))
            if not closed:
                self.say(surface, scram['left'][row], min(26, row_h * 0.36), GREY, 'rm', (1850, y), maxw=260)
        # The player who plays : his role, his darts, what to aim at
        current = self.current()
        color = current['color']
        self.box(surface, (40, 900, 1840, 160), PANEL, color, 4, 28)
        # (« Appuyez... » : over his band and the last row, its height kept for the button)
        self.spot = {'panel': self.box_rect((40, 900, 1840, 160)), 'center': (120, 980), 'radius': 56, 'press': (40, 815, 1840, 250),
                     'memory_width': 150}
        self.face(surface, current, (120, 980), 56)
        role = scram['role']
        self.say(surface, current['name'], 56, WHITE, 'lm', (196, 962), maxw=210)
        self.say(surface, scram['roles'][role], 30, GOLD if role == 0 else GREY, 'lm', (196, 1022), maxw=210)
        self.darts_row(surface, 420, 934, current.get('darts'), color, w=140)
        self.sign(surface, (960, 928, 900, 104), scram['sign'], [(label, color) for label in scram['sign_items']])

    def scram_h(self, surface, scram):
        ''' The numbers in columns : the row of the side which scores, the row of the one which blocks '''
        players = self.data['players']
        lang = self.display.lang
        columns = scram['columns']
        tx, ty, tw = 40, 420, 1840
        namew, endw = 520, 230
        cw = (tw - namew - endw) / len(columns)
        head, row_h = 80, 270
        team = len(scram['sides'][0]) > 1
        self.box(surface, (tx, ty, tw, head + 2 * row_h + 10))
        for index, label in enumerate(columns):
            self.say(surface, label, 50, GREY if index in scram['closed'] else GOLD, 'mm', (tx + namew + cw * (index + 0.5), ty + 42))
        playing = self.data['current']
        for side, members in enumerate(scram['sides']):
            y = ty + head + row_h * side
            if playing in members:
                # (the side of the player who throws, in his colour)
                self.box(surface, (tx + 10, y, tw - 20, row_h - 8), players[playing]['color'], radius=16, alpha=45)
            self.say(surface, scram['roles'][side], 46, GOLD if side == 0 else GREY, 'lm', (tx + 30, y + 50), maxw=namew - 60)
            radius = 36 if team else 56
            for rank, index in enumerate(members):
                fy = y + 130 + rank * 90 if team else y + 160
                self.face(surface, players[index], (tx + 30 + radius, fy), radius)
                self.say(surface, players[index]['name'], 36 if team else 46, WHITE, 'lm', (tx + 50 + 2 * radius, fy),
                         maxw=namew - 80 - 2 * radius)
            for index in range(len(columns)):
                cx = tx + namew + cw * (index + 0.5)
                closed = index in scram['closed']
                if side == 0:
                    self.say(surface, scram['points'][index], 50, GREY if closed else WHITE, 'mm', (cx, y + row_h * 0.42), maxw=cw - 10)
                    self.say(surface, scram['closed_short'] if closed else scram['open_short'], 26, GREY if closed else GOLD, 'mm',
                             (cx, y + row_h * 0.72), maxw=cw - 10)
                else:
                    # (a team : the marks of each player on his line)
                    blocks = scram['block']
                    for rank, marks in enumerate(blocks):
                        value = marks[index]
                        color = DEAD if closed else (players[members[rank]]['color'] if value >= 3 else WHITE)
                        my = y + 130 + rank * 90 if team else y + row_h * 0.42
                        self.marks(surface, cx, my, value, color, min(24 if team else 30, cw * 0.27))
                    if not closed:
                        self.say(surface, scram['left'][index], 26, GREY, 'mm', (cx, y + 52 if team else y + row_h * 0.8), maxw=cw - 10)
            if side == 0:
                self.say(surface, scram['scores'][0], 100, WHITE, 'mm', (tx + tw - endw / 2, y + row_h / 2), maxw=endw - 20)
            else:
                self.say(surface, scram['count'], 70, WHITE, 'mm', (tx + tw - endw / 2, y + row_h / 2 - (20 if scram['switched'] else 0)),
                         maxw=endw - 20)
                if scram['switched']:
                    self.say(surface, f"{lang.translate('modern-score')} {scram['scores'][1]}", 28, GREY, 'mm',
                             (tx + tw - endw / 2, y + row_h / 2 + 50), maxw=endw - 20)

    # ------------------------------------------------------------------ common to Bob 27, Duel, Routine, Horse
    @staticmethod
    def hp_color(ratio):
        ''' A gauge of life : green, orange under half, red under a fifth '''
        return (40, 200, 80) if ratio > 0.5 else (230, 150, 30) if ratio > 0.2 else RED

    def bar(self, surface, box, ratio, fill, back=(50, 50, 58)):
        ''' A rounded gauge, filled from its left '''
        x, y, w, h = box
        self.box(surface, box, back, radius=h // 2, alpha=255)
        if ratio > 0:
            self.box(surface, (x, y, max(h, w * min(1, ratio)), h), fill, radius=h // 2, alpha=255)

    def small_cards(self, surface, box, entries, extra=None):
        '''
        The cards of the others in the box (avatar, name, score, a note of the game ; narrow : the
        avatar on top), the eliminated darkened ; gives the height used
        '''
        x, y, w, h = box
        n = len(entries)
        if not n:
            return 0
        cols = min(n, 4 if n <= 8 else 6)
        rows = (n + cols - 1) // cols
        gap = 16
        cw, ch = min(420, (w - gap * (cols - 1)) / cols), min(200, (h - gap * (rows - 1)) / rows)
        x += (w - cols * cw - gap * (cols - 1)) / 2
        for index, entry in enumerate(entries):
            cx, cy = x + (index % cols) * (cw + gap), y + (index // cols) * (ch + gap)
            self.box(surface, (cx, cy, cw, ch), PANEL, entry['color'], 3, 20)
            if cw < 300:
                radius = min(ch * 0.2, 38)
                self.face(surface, entry, (cx + cw / 2, cy + 14 + radius), radius)
                self.say(surface, entry['name'], 28, WHITE, 'mm', (cx + cw / 2, cy + 2 * radius + 40), maxw=cw - 16)
                self.say(surface, entry.get('small', entry['score']), 52, WHITE, 'mm', (cx + cw / 2, cy + 2 * radius + 86))
            else:
                radius = min(ch * 0.32, 46)
                self.face(surface, entry, (cx + 20 + radius, cy + ch / 2), radius)
                left = cx + 40 + 2 * radius
                self.say(surface, entry['name'], min(40, ch * 0.26), WHITE, 'lm', (left, cy + ch * 0.3), maxw=cw - (left - cx) - 16)
                self.say(surface, entry.get('small', entry['score']), min(64, ch * 0.4), WHITE, 'lm', (left, cy + ch * 0.66))
                if entry.get('note'):
                    self.say(surface, entry['note'], 26, GREY, 'rm', (cx + cw - 16, cy + ch * 0.66), maxw=cw * 0.4)
            if entry.get('out'):
                self.box(surface, (cx, cy, cw, ch), (0, 0, 0), radius=20, alpha=205)
                self.say(surface, entry.get('out_text') or self.display.lang.translate('modern-out'), min(48, ch * 0.3), RED, 'mm',
                         (cx + cw / 2, cy + ch / 2), maxw=cw - 16)
        return rows * ch + gap * (rows - 1)

    # ------------------------------------------------------------------ Bob 27
    def layout_bob27(self, surface):
        bob = self.data['bob27']
        lang = self.display.lang
        current = self.current()
        color = self.left_panel(surface, radius=105)
        self.say(surface, lang.translate('modern-score'), 30, GREY, 'mm', (300, 445))
        self.say(surface, current['score'], 170, WHITE, 'mm', (300, 545))
        self.note_spot(current['name'], 'score', (455, 500))
        # (« Appuyez » over the target to aim at : the score and the darts stay seen)
        self.spot['press'] = (620, 310, 1240, 250)
        self.box(surface, (70, 640, 460, 70), (20, 70, 40), GREEN, 3, 18)
        self.say(surface, lang.translate('modern-bob27-each').replace('{n}', str(bob['gain'])), 36, (120, 255, 150), 'mm', (300, 675), maxw=440)
        self.box(surface, (70, 725, 460, 70), (70, 20, 24), RED, 3, 18)
        self.say(surface, lang.translate('modern-bob27-none').replace('{n}', str(bob['loss'])), 36, (255, 130, 130), 'mm', (300, 760), maxw=440)
        self.darts_row(surface, 70, 840, current.get('darts'), color, w=140, h=86)
        self.say(surface, lang.translate('modern-bob27-survive'), 26, GREY, 'mm', (300, 1000), maxw=480)
        # The course of the targets : done (a double at least / none), the one of the round, to come
        self.box(surface, (600, 100, 1280, 150))
        self.say(surface, lang.translate('modern-bob27-course'), 30, GOLD, 'lm', (630, 130))
        targets = bob['targets']
        width = (1280 - 60 - 6 * (len(targets) - 1)) / max(1, len(targets))
        for index, (label, state) in enumerate(targets):
            fill = {'hit': GREEN, 'miss': RED, 'now': GOLD}.get(state, DIM)
            now = state == 'now'
            self.pill(surface, (630 + index * (width + 6), 152 if now else 160, width, 86 if now else 70), label, fill,
                      BLACK_TEXT if now else WHITE, 30, radius=12)
        # The target of the round, big, and where it is on the board
        self.box(surface, (600, 270, 1280, 330), PANEL, GOLD, 4, 24)
        self.bolt(surface, 640, 300, GOLD)
        self.say(surface, lang.translate('modern-aim'), 40, GOLD, 'lm', (680, 322))
        if self.data.get('end'):
            self.say(surface, lang.translate('end-of-game'), 110, WHITE, 'mm', (1060, 460), maxw=780)
        else:
            self.say(surface, bob['big'], 150, WHITE, 'mm', (1060, 460), maxw=780)
            self.say(surface, bob['small'], 34, GREY, 'mm', (1060, 560), maxw=780)
        lit = bob['number']
        self.dartboard(surface, (1650, 435), 130, {lit: GOLD}, lit=(lit,))
        # The others, then the records of the borne in the room left
        others = [entry for index, entry in enumerate(self.data['players']) if index != self.data['current']]
        used = self.small_cards(surface, (600, 620, 1280, 440), others) if others else -20
        self.hall(surface, (600, 640 + used, 1280, 420 - used))

    # ------------------------------------------------------------------ Duel
    def fighter(self, surface, box, entry, attacker):
        ''' A fighter : his avatar, his name, his life, the damages he will have to parry '''
        x, y, w, h = box
        duel = self.data['duel']
        lang = self.display.lang
        self.box(surface, box, PANEL, entry['color'], 5 if attacker else 3, 28)
        radius = 105
        center = (x + 40 + radius, y + 40 + radius) if attacker else (x + w - 40 - radius, y + 40 + radius)
        self.face(surface, entry, center, radius)
        if attacker:
            self.spot = {'panel': self.box_rect(box), 'center': center, 'radius': radius, 'memory_width': 420}
        tx = x + 2 * radius + 80 if attacker else x + 40
        tw = w - 2 * radius - 120
        self.say(surface, lang.translate('modern-duel-you' if attacker else 'modern-duel-foe'), 28, GOLD if attacker else GREY, 'lm', (tx, y + 60))
        self.say(surface, entry['name'], 64, WHITE, 'lm', (tx, y + 115), maxw=tw)
        ratio = entry['hp'] / max(1, duel['start'])
        self.bar(surface, (tx, y + 165, tw, 34), ratio, self.hp_color(ratio))
        self.say(surface, lang.translate('modern-duel-hp').replace('{n}', str(entry['hp'])).replace('{max}', str(duel['start'])),
                 32, WHITE, 'lm', (tx, y + 230))
        self.note_spot(entry['name'], 'hp', (tx + tw - 90, y + 215))
        # (above the band of « Appuyez », in the middle of the screen : seen at the end of the volley)
        self.note_spot(entry['name'], 'pending', (x + w * 0.72, y + 255), good='down')
        if entry['pending']:
            self.pill(surface, (x + 40, y + h - 100, w - 80, 70), lang.translate('modern-duel-pending').replace('{n}', str(entry['pending'])),
                      (120, 20, 28), WHITE, 38, radius=18)
        else:
            self.pill(surface, (x + 40, y + h - 100, w - 80, 70), lang.translate('modern-duel-nopending'), (45, 45, 52), GREY, 34, radius=18)
        if entry.get('out'):
            self.box(surface, box, (0, 0, 0), radius=28, alpha=190)
            self.say(surface, lang.translate('modern-duel-ko'), 90, RED, 'mm', (x + w / 2, y + h / 2))

    def layout_duel(self, surface):
        duel = self.data['duel']
        lang = self.display.lang
        players = self.data['players']
        cur = self.data['current']
        attacker, target = players[cur], players[duel['target']]
        self.fighter(surface, (1000, 100, 880, 420), target, False)
        self.fighter(surface, (40, 100, 880, 420), attacker, True)
        if not self.in_pieces:
            # (a portrait screen : the fighters one under the other, nothing between them)
            self.disc(surface, (960, 310), 62, fill=(150, 20, 30), outline=GOLD, width=4)
            self.say(surface, 'VS', 60, WHITE, 'mm', (960, 310))
        defence = duel['defence']
        self.box(surface, (40, 540, 1840, 90), (200, 50, 50) if defence else (30, 170, 80), radius=22, alpha=235)
        if self.data.get('end'):
            mode = lang.translate('end-of-game')
        elif defence:
            mode = lang.translate('modern-duel-defence').replace('{n}', str(duel['start_pending'])).replace('{name}', target['name'])
        else:
            mode = lang.translate('modern-duel-attack').replace('{name}', target['name'])
        self.say(surface, mode, 46, WHITE, 'mm', (960, 585), maxw=1780)
        # The volley : the darts and their points, the combos, the power and what it will do
        self.box(surface, (40, 650, 1120, 410))
        self.say(surface, lang.translate('modern-duel-volley'), 34, GOLD, 'lm', (70, 690))
        self.darts_row(surface, 70, 720, attacker.get('darts'), attacker['color'], w=170, h=96)
        for index, points in enumerate(duel['points'][:3]):
            self.say(surface, lang.translate('modern-duel-pts').replace('{n}', str(points)), 30, GREY, 'mm', (70 + index * 190 + 85, 840))
        self.say(surface, lang.translate('modern-duel-combos'), 30, PINK, 'lm', (70, 890))
        x = 190
        for label in duel['combos']:
            width = min(400 * self.sx, self.display.get_font(self.size(28)).size(label)[0]) / self.sx + 32
            if x + width > 1140:
                break
            self.box(surface, (x, 868, width, 44), (110, 30, 80), PINK, 2, 14)
            self.fit_text(surface, label, 28, WHITE, self.size(400), midleft=self.point(x + 16, 890))
            x += width + 12
        self.hline(surface, 70, 1130, 920, (70, 70, 80), 2)
        self.say(surface, lang.translate('modern-duel-formula').replace('{pts}', str(duel['sum'])).replace('{bonus}', str(duel['bonus'])),
                 34, GREY, 'lm', (70, 985), maxw=760)
        self.say(surface, duel['effect'], 30, (120, 255, 150) if defence else WHITE, 'lm', (70, 1030), maxw=760)
        self.say(surface, lang.translate('modern-duel-power'), 36, CYAN, 'rm', (960, 1000))
        self.say(surface, duel['power'], 96, CYAN, 'rm', (1130, 1000))
        # The others (one or two columns), then the last actions : the newest on top, the older greyer
        others = [entry for index, entry in enumerate(players) if index not in (cur, duel['target'])]
        top = 650
        if others:
            two = len(others) > 3
            cols = 2 if two else 1
            rows = (len(others) + cols - 1) // cols
            h = min(130, (410 - 170) / rows - 10)
            w = (700 - 10 * (cols - 1)) / cols
            for index, entry in enumerate(others):
                x, y = 1180 + (index % cols) * (w + 10), 650 + (index // cols) * (h + 10)
                self.box(surface, (x, y, w, h), PANEL, entry['color'], 3, 18)
                radius = h * 0.36
                self.face(surface, entry, (x + 14 + radius, y + h / 2), radius)
                left = x + 26 + 2 * radius
                bar_w = w - (left - x) - (90 if two else 130)
                self.say(surface, entry['name'], 28 if two else 32, WHITE, 'lm', (left, y + h * 0.3), maxw=bar_w)
                ratio = entry['hp'] / max(1, duel['start'])
                self.bar(surface, (left, y + h * 0.62, bar_w, 14 if two else 18), ratio, self.hp_color(ratio))
                self.say(surface, lang.translate('modern-duel-hp-short').replace('{n}', str(entry['hp'])), 24 if two else 28, WHITE, 'rm',
                         (x + w - 12, y + h * 0.66))
                if entry['pending']:
                    self.say(surface, f"-{entry['pending']}", 26 if two else 32, (255, 110, 110), 'rm', (x + w - 12, y + h * 0.3))
                if entry.get('out'):
                    self.box(surface, (x, y, w, h), (0, 0, 0), radius=18, alpha=205)
                    self.say(surface, lang.translate('modern-duel-ko'), 40, RED, 'mm', (x + w / 2, y + h / 2))
            top = 650 + rows * (h + 10)
        self.box(surface, (1180, top, 700, 1060 - top), PANEL, PINK, 3, 18)
        self.say(surface, lang.translate('modern-duel-last'), 30, PINK, 'lm', (1210, top + 34))
        room = int((1060 - top - 70) // 36)
        for index, line in enumerate(duel['last'][:max(0, room)]):
            shade = max(110, 255 - index * 45)
            self.say(surface, line, 28, (shade, shade, shade), 'lm', (1210, top + 76 + index * 36), maxw=640)

    # ------------------------------------------------------------------ Routine
    def layout_routine(self, surface):
        routine = self.data['routine']
        lang = self.display.lang
        current = self.current()
        color = self.left_panel(surface, radius=95)
        # (« Appuyez » over the drill : his successes and failures stay seen)
        self.spot['press'] = (620, 300, 1240, 250)
        for x, value, label, fill, border in ((70, current['ok'], 'modern-routine-ok', (20, 70, 40), GREEN),
                                              (310, current['ko'], 'modern-routine-ko', (70, 20, 24), RED)):
            self.box(surface, (x, 400, 220, 120), fill, border, 3, 18)
            self.say(surface, value, 64, WHITE, 'mm', (x + 110, 445))
            self.say(surface, lang.translate(label), 26, GREY, 'mm', (x + 110, 495), maxw=200)
            self.note_spot(current['name'], label[-2:], (x + 110, 440), good='up' if label.endswith('ok') else 'down')
        self.say(surface, lang.translate('modern-routine-tries'), 30, GREY, 'mm', (300, 570), maxw=460)
        tries = routine['tries']
        for index in range(tries):
            used = index < routine['used']
            self.disc(surface, (300 + (index - (tries - 1) / 2) * min(70, 420 / max(1, tries)), 630), 26 if tries <= 6 else 18,
                      fill=RED if used else (45, 45, 52), outline=WHITE, width=2)
        others = [entry for index, entry in enumerate(self.data['players']) if index != self.data['current']]
        if not others:
            self.hall(surface, (70, 690, 460, 340))
        else:
            self.say(surface, lang.translate('modern-routine-others'), 30, GOLD, 'lm', (80, 700))
            h = min(80, (1030 - 730) / len(others) - 8)
            for index, entry in enumerate(others):
                y = 730 + index * (h + 8)
                self.box(surface, (70, y, 460, h), PANEL, entry['color'], 2, 14)
                self.face(surface, entry, (70 + 12 + h * 0.38, y + h / 2), h * 0.38)
                left = 70 + 24 + h * 0.76
                self.say(surface, entry['name'], 28, WHITE, 'lm', (left, y + h / 2), maxw=320 - left)
                self.say(surface, lang.translate('modern-routine-step-short').replace('{n}', str(entry['step'])), 26, GREY, 'mm', (350, y + h / 2))
                self.say(surface, entry['ok'], 30, (120, 255, 150), 'rm', (440, y + h / 2))
                self.say(surface, entry['ko'], 30, (255, 130, 130), 'rm', (510, y + h / 2))
        # The drills : his results, the one in play
        self.box(surface, (600, 100, 1280, 130))
        self.say(surface, lang.translate('modern-routine-step').replace('{n}', str(routine['step'])).replace('{max}', str(len(routine['steps']))),
                 40, GOLD, 'lm', (630, 140))
        count = len(routine['steps'])
        width = (1280 - 60 - 4 * (count - 1)) / max(1, count)
        for index, state in enumerate(routine['steps']):
            fill = {'ok': GREEN, 'ko': RED, 'now': GOLD, 'skip': (30, 30, 36)}.get(state, DIM)
            now = state == 'now'
            self.box(surface, (630 + index * (width + 4), 168 if now else 175, width, 48 if now else 34), fill, radius=6, alpha=245)
        # The drill
        self.box(surface, (600, 250, 1280, 400), PANEL, GOLD, 4, 24)
        self.bolt(surface, 640, 280, GOLD)
        self.say(surface, lang.translate('modern-routine-challenge'), 40, GOLD, 'lm', (680, 302))
        if routine.get('repetition'):
            self.say(surface, routine['repetition'], 32, GREY, 'rm', (1850, 302))
        self.say(surface, routine['name'], 56, WHITE, 'lm', (640, 380), maxw=1200)
        boxes = routine['numbers']
        bw = (1200 - 20 * (len(boxes) - 1)) / max(1, len(boxes))
        for index, (label, value) in enumerate(boxes):
            cx = 640 + index * (bw + 20)
            self.box(surface, (cx, 430, bw, 190), (45, 45, 54), radius=18, alpha=240)
            self.say(surface, label, 30, GREY, 'mm', (cx + bw / 2, 465), maxw=bw - 20)
            self.say(surface, value, 100, GOLD if index == 0 else WHITE, 'mm', (cx + bw / 2, 555), maxw=bw - 20)
        # The darts of the drill : as many as it gives
        self.box(surface, (600, 670, 1280, 200))
        darts, most = routine['darts'], routine['max']
        self.say(surface, lang.translate('modern-routine-darts').replace('{n}', str(len(darts))).replace('{max}', str(most)), 32, GOLD, 'lm', (630, 705))
        per = min(most, 8)
        rows = (most + per - 1) // per
        bw = min(140, (1220 - 12 * (per - 1)) / per)
        bh = 100 if rows == 1 else 56
        for index in range(most):
            bx, by = 630 + (index % per) * (bw + 12), 735 + (index // per) * (bh + 10)
            self.note_dart(index, self.box_rect((bx, by, bw, bh)), darts[index] if index < len(darts) else None)
            if index < len(darts):
                self.box(surface, (bx, by, bw, bh), color, radius=12, alpha=240)
                self.say(surface, darts[index], bh * 0.55, WHITE, 'mm', (bx + bw / 2, by + bh / 2), maxw=bw - 10)
            else:
                self.box(surface, (bx, by, bw, bh), PANEL, GREY, 2, 12, 180)
        self.sign(surface, (600, 890, 1280, 110), routine['finish_title'], routine['finish'], pill_w=130)
        self.say(surface, routine['status'], 30, routine['status_color'], 'mm', (1240, 1035), maxw=1260)

    # ------------------------------------------------------------------ Horse
    def layout_horse(self, surface):
        horse = self.data['horse']
        lang = self.display.lang
        players = self.data['players']
        cur = self.data['current']
        current = players[cur]
        # The track : the 10 boxes, the bull, the finish (a chequered flag) ; the segment of each box on top
        self.box(surface, (40, 100, 1840, 640), (25, 85, 40), (110, 70, 40), 6, 30, 245)
        cols = len(horse['grid']) + 1
        x0, cw = 70, 1780 / cols
        lanes = max(1, len(players))
        lane_h = (560 - 10 * (lanes - 1)) / lanes
        for column in range(cols):
            cx = x0 + column * cw
            if column == cols - 1:
                self.flag(surface, (cx + cw / 2, 139), 30)
                continue
            label = horse['grid'][column]
            fill = GOLD if label[:1] == 'T' else (230, 120, 30) if label[:1] == 'D' else (200, 30, 30) if label == 'Bull' else (240, 240, 240)
            self.pill(surface, (cx + 8, 116, cw - 16, 46), label, fill, BLACK_TEXT if self.dark(fill) else WHITE, 30, radius=12)
        for lane, entry in enumerate(players):
            ly = 170 + lane * (lane_h + 10)
            self.box(surface, (60, ly, 1800, lane_h), (40, 120, 55) if lane % 2 == 0 else (34, 105, 48), entry['color'] if lane == cur else None, 5, 16, 255)
            for column in range(1, cols):
                pygame.draw.line(surface, (190, 220, 190), self.point(x0 + column * cw, ly + 6), self.point(x0 + column * cw, ly + lane_h - 6), max(1, self.size(2)))
            # (the finish line : a chequered band)
            fx = x0 + (cols - 1) * cw
            for k in range(int(lane_h // 16) + 1):
                for j in range(2):
                    if (k + j) % 2 == 0:
                        pygame.draw.rect(surface, WHITE, self.rect(fx + j * 12, ly + k * 16, 12, min(16, lane_h - k * 16)))
            pos = min(entry['pos'], cols - 1)
            radius = min(lane_h * 0.38, 54)
            if pos > 0:
                self.box(surface, (x0 + cw / 2, ly + lane_h / 2 - 6, pos * cw, 12), entry['color'], radius=6, alpha=200)
            if lane == cur and not self.data.get('end'):
                self.box(surface, (x0 + pos * cw + 4, ly + 4, cw - 8, lane_h - 8), GOLD, GOLD, 3, 12, 60)
            self.face(surface, entry, (x0 + pos * cw + cw / 2, ly + lane_h / 2), radius)
            self.note_spot(entry['name'], 'pos', (x0 + pos * cw + cw / 2, ly + lane_h / 2))
        # The player who plays : what to hit, his darts ; the photo of a memory over the left of his panel
        self.box(surface, (40, 760, 1120, 300), PANEL, current['color'], 5, 28)
        self.face(surface, current, (140, 852), 70)
        # (« Appuyez » over the ranking : the track and the darts stay seen)
        self.spot = {'panel': self.box_rect((40, 760, 1120, 300)), 'center': (140, 852), 'radius': 70, 'memory_width': 560,
                     'press': (1180, 785, 700, 250)}
        self.say(surface, current['name'], 56, WHITE, 'lm', (240, 825), maxw=380)
        self.say(surface, horse['where'], 34, GREY, 'lm', (240, 880), maxw=380)
        self.darts_row(surface, 640, 790, current.get('darts'), current['color'], w=150, h=90)
        self.sign(surface, (70, 950, 1060, 96), lang.translate('modern-horse-tohit'), [(horse['aim'], GOLD)] if horse['aim'] else [], pill_w=160)
        # The others : who is ahead
        self.box(surface, (1180, 760, 700, 300))
        self.say(surface, lang.translate('modern-ranking'), 32, GOLD, 'lm', (1210, 795))
        for index, entry in enumerate(sorted(players, key=lambda e: -e['pos'])):
            y = 850 + index * 52
            self.say(surface, index + 1, 32, GOLD, 'mm', (1225, y))
            self.face(surface, entry, (1275, y), 22)
            self.say(surface, entry['name'], 32, WHITE, 'lm', (1310, y), maxw=330)
            self.say(surface, entry['where_short'], 30, GREY, 'rm', (1850, y), maxw=180)

    def plan_robin(self):
        '''
        The column of the player who plays cut in two at the top ; under it the target at the same scale
        across and down (round : a piece of the rest of the screen was stretched in height) and the
        players beside it
        '''
        column = self.plan_column(700)[:2]
        top = column[0][1][1] + max(column[0][1][3], column[1][1][3]) + 20
        room = 1900 - top
        side = 760
        return column + [((600, 125, 920, 920), (20, top + (room - side) / 2, side, side), False),
                         ((1535, 100, 355, 960), (800, top, 260, room), False)]

    # The rings of the target of Robin (a fraction of its radius) : double bull, simple bull, triple, double
    # (the bull, the triple and the double wider than on a target : seen from afar)
    ROBIN_RINGS = (0.075, 0.17, 0.55, 0.64, 0.9, 1.0)
    ROBIN_EMPTY = ((45, 45, 52), (66, 66, 76))
    ROBIN_LINE = (15, 15, 18)

    def robin_points(self, center, r0, r1, a0, a1):
        ''' The outline of a piece of ring (radiuses r0 to r1 of the design, angles a0 to a1 in degrees, 0 : up) '''
        cx, cy = center
        count = max(2, int(abs(a1 - a0) / 3) + 1)
        angles = [a0 + (a1 - a0) * k / count for k in range(count + 1)]
        points = [self.point(cx + r1 * math.sin(math.radians(a)), cy - r1 * math.cos(math.radians(a))) for a in angles]
        if r0 > 0:
            points += [self.point(cx + r0 * math.sin(math.radians(a)), cy - r0 * math.cos(math.radians(a))) for a in reversed(angles)]
        else:
            points.append(self.point(cx, cy))
        return points

    def robin_sector(self, surface, center, r0, r1, a0, a1, color, part=None):
        ''' A piece of ring, filled ; part : the part of the target it is (S20, DB...), kept to blink it '''
        points = self.robin_points(center, r0, r1, a0, a1)
        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, self.ROBIN_LINE, points, max(1, self.size(2)))
        if part is not None:
            self.__dict__.setdefault('robin_drawn', {}).setdefault(part, []).append(points)

    def robin_flash(self, hit):
        '''
        The part of the target hit (S20, T5, SB...) lit on the screen : black with a thick white edge (seen
        on every colour, white is a zone), the rectangle to show ; None : not drawn (not on the target) ; a
        portrait screen : the parts drawn in its piece of the target (see robin_board)
        '''
        rect = None
        for points in getattr(self, 'robin_drawn', {}).get(hit, []):
            drawn = pygame.draw.polygon(self.screen, (8, 8, 10), points)
            pygame.draw.polygon(self.screen, WHITE, points, max(2, self.size(5)))
            rect = drawn if rect is None else rect.union(drawn)
        return rect.inflate(6, 6) if rect is not None else None

    def robin_unflash(self, rect):
        ''' The part lit back as it was '''
        self.screen.blit(self.base, rect, rect)

    def robin_board(self, surface, center, radius, colors, bull, number_size=38):
        '''
        The target of Robin in the style of the display « Moderne », with its doubles and triples : the
        colour of each number (colors {20: rgb}, or one part of it alone {'D20': rgb}), the double and the
        triple a shade darker (they count 2 and 3) ; the bull in the colours of bull (one piece each)
        '''
        cx, cy = center
        # (a portrait screen cut in pieces : the parts recorded in the piece where the target is seen)
        record = not self.in_pieces or surface.get_clip().collidepoint(self.point(cx, cy))
        if record:
            self.robin_drawn = {}
        db, sb, t0, t1, d0, d1 = (radius * ring for ring in self.ROBIN_RINGS)
        for index, number in enumerate(cmodern.BOARD):
            a0, a1 = index * 18 - 9, index * 18 + 9
            whole = colors.get(number)
            empty = self.ROBIN_EMPTY[index % 2]
            for part, r0, r1 in (('S', sb, t0), ('T', t0, t1), ('S', t1, d0), ('D', d0, d1)):
                color = colors.get(f'{part}{number}', whole)
                if color is None:
                    color = empty if part == 'S' else self.ROBIN_EMPTY[1 - index % 2]
                elif part != 'S':
                    color = cmodern.ModernBoard.mix(color, (0, 0, 0), 0.3)
                self.robin_sector(surface, center, r0, r1, a0, a1, tuple(color[:3]), f'{part}{number}' if record else None)
            angle = math.radians(index * 18)
            self.say(surface, number, number_size, WHITE, 'mm',
                     (cx + (radius + number_size * 0.9) * math.sin(angle), cy - (radius + number_size * 0.9) * math.cos(angle)))
        # The bull : a piece for each colour (the simple bull, the double bull a shade darker)
        pieces = list(bull) or [self.ROBIN_EMPTY[1]]
        if len(pieces) == 1:
            line = max(1, self.size(2))
            for color, ring in ((tuple(pieces[0][:3]), sb), (cmodern.ModernBoard.mix(pieces[0], (0, 0, 0), 0.3), db)):
                self.disc(surface, center, ring, fill=color)
                pygame.draw.circle(surface, self.ROBIN_LINE, self.point(cx, cy), max(1, self.size(ring)), line)
            if record:
                self.robin_drawn['SB'] = [self.robin_points(center, db, sb, 0, 360)]
                self.robin_drawn['DB'] = [self.robin_points(center, 0, db, 0, 360)]
            return
        step = 360 / len(pieces)
        for index, color in enumerate(pieces):
            a0 = index * step - (step / 2 if len(pieces) > 1 else 0)
            self.robin_sector(surface, center, db, sb, a0, a0 + step, tuple(color[:3]), 'SB' if record else None)
            self.robin_sector(surface, center, 0, db, a0, a0 + step, cmodern.ModernBoard.mix(color, (0, 0, 0), 0.3), 'DB' if record else None)

    @staticmethod
    def robin_readable(color):
        ''' The colour of a zone, lightened when it is too dark to be read on a panel (blue, brown) '''
        if 0.3 * color[0] + 0.59 * color[1] + 0.11 * color[2] >= 110:
            return tuple(color[:3])
        return cmodern.ModernBoard.mix(color, WHITE, 0.45)

    def layout_robin(self, surface):
        robin = self.data['robin']
        lang = self.display.lang
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        # The one who plays : his avatar, his name, what he drank, his two darts, what to do
        current = players[cur]
        self.left_panel(surface, radius=90, top=100)
        self.say(surface, robin['count_label'], 34, GREY, 'mm', (300, 440), maxw=460)
        self.say(surface, current['score'], 120, WHITE, 'mm', (300, 520))
        self.note_spot(current['name'], 'score', (300, 520), good='down')
        for index, value in enumerate((list(current.get('darts') or []) + [None, None])[:2]):
            box = (110 + index * 200, 600, 180, 96)
            self.note_dart(index, self.box_rect(box), value)
            if value is None:
                self.box(surface, box, PANEL, GREY, 2, 14, 180)
                self.say(surface, '·', 58, GREY, 'mm', (box[0] + 90, 648))
            else:
                self.box(surface, box, current['zone'], radius=14, alpha=235)
                self.say(surface, value, 58, BLACK_TEXT if self.dark(current['zone']) else WHITE, 'mm', (box[0] + 90, 648), maxw=160)
        self.box(surface, (70, 720, 460, 320), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 738, GOLD)
        title = lang.translate('end-of-game') if end else robin['title']
        self.say(surface, title, 34, GOLD, 'lm', (124, 760), maxw=390)
        if not end:
            if robin['phase'] == 1:
                for index, (color, text) in enumerate(robin['legend']):
                    y = 820 + index * 46
                    if isinstance(color, list):
                        # (the bull : the colours of the opponents, as on the target)
                        step = 360 / max(1, len(color))
                        for piece, shade in enumerate(color):
                            self.robin_sector(surface, (106, y), 0, 15, piece * step - step / 2, piece * step + step / 2, tuple(shade[:3]))
                        self.disc(surface, (106, y), 15, outline=(30, 30, 30), width=2)
                    else:
                        self.disc(surface, (106, y), 15, fill=color, outline=(30, 30, 30), width=2)
                    self.say(surface, text, 30, WHITE, 'lm', (136, y), maxw=380)
            else:
                self.say(surface, lang.translate('modern-robin-zones'), 30, WHITE, 'lm', (96, 830), maxw=420)
                if robin.get('multi'):
                    self.pill(surface, (96, 880, 260, 66), robin['multi'], GOLD, BLACK_TEXT, 38, radius=16)
                self.say(surface, lang.translate('modern-robin-nobody'), 30, GREY, 'lm', (96, 990), maxw=420)
        # The target and its zones ; the bull : all the opponents, in their colours
        colors = {} if end else {key if isinstance(key, str) else int(key): color for key, color in robin['zones']}
        self.robin_board(surface, (1060, 585), 400, colors, [] if end else robin.get('bull') or [GOLD], number_size=38)
        # The players beside it, in the colour of their zone ; the one who plays lit
        count = max(1, len(players))
        gap = 12
        tile_h = min(150, (940 - gap * (count - 1)) / count)
        top = 115 + (940 - (tile_h * count + gap * (count - 1))) / 2
        x, w = 1545, 335
        tiles = {}
        for index, entry in enumerate(players):
            y = top + index * (tile_h + gap)
            box = (x, y, w, tile_h)
            zone = entry.get('zone', GREY)
            fill = cmodern.ModernBoard.mix(PANEL, zone, 0.28) if index == cur and not end else PANEL
            self.box(surface, box, fill, zone, 6 if index == cur else 4, 18, 230)
            # (the drawing of a random opponent lights them ; a portrait screen cut in pieces : those of
            # the piece where they are seen)
            if not self.in_pieces or surface.get_clip().collidepoint(self.box_rect(box).center):
                tiles[entry['name']] = self.box_rect(box)
            radius = min(tile_h * 0.36, 46)
            self.face(surface, entry, (x + 16 + radius, y + tile_h / 2), radius)
            left = x + 30 + 2 * radius
            if tile_h >= 84:
                keys = [str(key) for key in sorted(entry.get('numbers') or [], key=lambda key: (int(str(key).lstrip('SDT') or 0), str(key)))]
                # (the option « Mélange » : up to 9 parts, on two lines)
                lines = [keys] if len(keys) <= 4 else [keys[:(len(keys) + 1) // 2], keys[(len(keys) + 1) // 2:]]
                self.say(surface, entry['name'], 32, WHITE, 'lm', (left, y + tile_h * (0.33 if len(lines) == 1 else 0.27)), maxw=w - (left - x) - 80)
                for row, line in enumerate(lines):
                    self.say(surface, ' '.join(line), 28 if len(lines) == 1 else 24, self.robin_readable(zone), 'lm',
                             (left, y + tile_h * (0.7 if len(lines) == 1 else 0.58 + row * 0.24)), maxw=w - (left - x) - 80)
            else:
                self.say(surface, entry['name'], min(32, tile_h * 0.42), WHITE, 'lm', (left, y + tile_h / 2), maxw=w - (left - x) - 90)
            self.say(surface, entry['score'], min(60, tile_h * 0.6), WHITE, 'rm', (x + w - 22, y + tile_h / 2))
            self.note_spot(entry['name'], 'score', (x + w - 50, y + tile_h / 2), good='down')
        if tiles or not self.in_pieces:
            self.robin_tiles = tiles

    # ------------------------------------------------------------------ Challenge
    def plan_challenge(self):
        # (cut above the darts : his avatar and his points beside his darts and the box of the challenge,
        # two pieces of the same height)
        return self.plan_column(585)

    def challenge_dart(self, surface, box, value, color):
        ''' A dart of the challenge : its points or its time, a tick, a cross, a bomb, the animal found ; empty '''
        x, y, w, h = box
        cx, cy = x + w / 2, y + h / 2
        if value is None:
            self.box(surface, box, PANEL, GREY, 2, 14, 180)
            self.say(surface, '·', h * 0.6, GREY, 'mm', (cx, cy))
            return
        kind, text = value
        if kind == 'text':
            self.box(surface, box, color, radius=14, alpha=235)
            self.say(surface, text, h * 0.55, BLACK_TEXT if self.dark(color) else WHITE, 'mm', (cx, cy), maxw=w - 12)
        elif kind == 'ok':
            self.box(surface, box, (40, 170, 70), radius=14, alpha=235)
            pygame.draw.lines(surface, WHITE, False, [self.point(cx - 22, cy + 2), self.point(cx - 6, cy + 18), self.point(cx + 24, cy - 16)], max(3, self.size(9)))
        elif kind == 'animal':
            self.box(surface, box, GOLD, radius=14, alpha=235)
            self.bingo_star(surface, cx, cy, h * 0.34, WHITE)
        else:
            self.box(surface, box, RED, radius=14, alpha=235)
            if kind == 'bomb':
                # (a bomb : its body and its fuse)
                self.disc(surface, (cx - 4, cy + 6), h * 0.26, fill=(10, 10, 12), outline=(10, 10, 12), width=2)
                pygame.draw.line(surface, GOLD, self.point(cx + 10, cy - 12), self.point(cx + 20, cy - 24), max(2, self.size(4)))
            else:
                for sign in (1, -1):
                    pygame.draw.line(surface, WHITE, self.point(cx - 18, cy - 18 * sign), self.point(cx + 18, cy + 18 * sign), max(3, self.size(9)))

    def challenge_clock(self, text):
        ''' The countdown of the timing drawn again alone (its place kept by layout_challenge) ; its rectangle '''
        place = getattr(self, 'challenge_goal', None)
        if place is None:
            return None
        rect, size, under = place
        self.screen.blit(under, rect)
        self.text(self.screen, text, size, GOLD, center=rect.center)
        return rect

    def layout_challenge(self, surface):
        challenge = self.data['challenge']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        lang = self.display.lang
        current = players[cur]
        # The one who plays : his points, his darts, his score in the challenge, the points of a round
        color = self.left_panel(surface, radius=90, top=100)
        self.say(surface, challenge['points_label'], 34, GREY, 'mm', (300, 440), maxw=460)
        self.say(surface, current['score'], 110, WHITE, 'mm', (300, 515))
        self.note_spot(current['name'], 'score', (300, 515))
        darts = list(current.get('challenge_darts') or [None])
        w, gap = 140, 20
        left = 300 - (len(darts) * w + (len(darts) - 1) * gap) / 2
        for index, value in enumerate(darts):
            box = (left + index * (w + gap), 595, w, 86)
            self.note_dart(index, self.box_rect(box), value[1] if value and value[0] == 'text' else None)
            self.challenge_dart(surface, box, value, color)
        self.box(surface, (70, 720, 460, 320), PANEL, GOLD, 4, 20, 235)
        self.say(surface, challenge['score_label'], 32, GREY, 'mm', (300, 768), maxw=420)
        self.say(surface, '—' if challenge['score'] is None else challenge['score'], 96, GOLD, 'mm', (300, 850), maxw=420)
        for index, text in enumerate(challenge['prizes']):
            self.say(surface, text, 28, WHITE, 'mm', (300, 945 + index * 44), maxw=420)
        # The challenge of the round : its name, what to aim at, its rule
        self.box(surface, (590, 110, 1290, 450), PANEL, GOLD, 4, 24, 230)
        self.bolt(surface, 616, 130, GOLD)
        self.say(surface, lang.translate('end-of-game') if end else challenge['round'], 34, GOLD, 'lm', (652, 152), maxw=700)
        self.pill(surface, (1640, 128, 220, 52), challenge['darts'], (60, 60, 70), WHITE, 28)
        self.challenge_goal = None
        if not end:
            self.say(surface, challenge['name'], 92, WHITE, 'mm', (1235, 255), maxw=1200)
            if challenge['targets']:
                count = len(challenge['targets'])
                for index, (number, done) in enumerate(challenge['targets']):
                    box = (1235 - (count * 170 + (count - 1) * 30) / 2 + index * 200, 320, 170, 100)
                    if done:
                        self.box(surface, box, (40, 170, 70), WHITE, 3, 18, 240)
                    else:
                        self.box(surface, box, (40, 40, 48), GOLD, 4, 18, 240)
                    self.say(surface, number, 66, WHITE, 'mm', (box[0] + 85, 370))
            elif challenge['goal']:
                size = 96 if challenge['clock'] else 74
                if challenge['clock'] and (not self.in_pieces or surface.get_clip().collidepoint(self.point(1235, 372))):
                    # (the place of the countdown, drawn again alone : challenge_clock ; what is under it kept)
                    rect = self.box_rect((1035, 312, 400, 120)).clip(surface.get_rect())
                    self.challenge_goal = (rect, size, surface.subsurface(rect).copy())
                self.say(surface, challenge['goal'], size, GOLD, 'mm', (1235, 372), maxw=1200)
            self.say(surface, challenge['rule'], 36, WHITE, 'mm', (1235, 490), maxw=1220)
        # The players : their points, their score in the challenge ; the one who plays lit
        count = max(1, len(players))
        rows = 1 if count <= 4 else 2 if count <= 8 else 3
        cols = -(-count // rows)
        gap = 16
        tile_w = (1290 - gap * (cols - 1)) / cols
        tile_h = (470 - gap * (rows - 1)) / rows
        for index, entry in enumerate(players):
            row, col = divmod(index, cols)
            x, y = 590 + col * (tile_w + gap), 580 + row * (tile_h + gap)
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            fill = cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL
            self.box(surface, (x, y, tile_w, tile_h), fill, zone, 6 if lit else 3, 20, 225)
            if rows == 1:
                # (tall tiles : the avatar on top)
                radius = min(70, tile_w * 0.2)
                self.face(surface, entry, (x + tile_w / 2, y + 30 + radius), radius)
                self.say(surface, entry['name'], 36, WHITE, 'mm', (x + tile_w / 2, y + 2 * radius + 62), maxw=tile_w - 24)
                self.say(surface, entry['score'], 84, WHITE, 'mm', (x + tile_w / 2, y + tile_h - 150))
                if index != cur:
                    self.note_spot(entry['name'], 'score', (x + tile_w / 2, y + tile_h - 150))
                self.say(surface, f"{challenge['score_label']} : {'—' if entry['challenge'] is None else entry['challenge']}", 30, GREY, 'mm',
                         (x + tile_w / 2, y + tile_h - 60), maxw=tile_w - 24)
            else:
                radius = min(tile_h * 0.3, 44)
                self.face(surface, entry, (x + 16 + radius, y + tile_h / 2), radius)
                left_x = x + 30 + 2 * radius
                self.say(surface, entry['name'], min(32, tile_h * 0.24), WHITE, 'lm', (left_x, y + tile_h * 0.34), maxw=tile_w - (left_x - x) - 80)
                self.say(surface, f"{challenge['score_label']} : {'—' if entry['challenge'] is None else entry['challenge']}", min(26, tile_h * 0.2), GREY, 'lm',
                         (left_x, y + tile_h * 0.7), maxw=tile_w - (left_x - x) - 80)
                self.say(surface, entry['score'], min(56, tile_h * 0.45), WHITE, 'rm', (x + tile_w - 18, y + tile_h / 2))
                if index != cur:
                    self.note_spot(entry['name'], 'score', (x + tile_w - 40, y + tile_h / 2))

    # ------------------------------------------------------------------ Castle
    def plan_castle(self):
        return self.plan_column(700)

    def castle_picture(self, style, level, color, rect):
        '''
        The picture of a castle (castle_br_1.png... : what is not built yet in white) in the rectangle rect
        (pixels), its proportions kept, the part not built in the colour of its player ; None : no picture
        '''
        cache = self.__dict__.setdefault('castle_cache', {})
        key = (style, level, tuple(color[:3]), rect.width, rect.height)
        picture = cache.get(key)
        if picture is None:
            path = self.display.file_class.get_full_filename(f'Castle/castle_{style}_{level}', 'images')
            try:
                image = pygame.image.load(path).convert_alpha()
            except (pygame.error, FileNotFoundError, TypeError):
                return None
            scale = min(rect.width / image.get_width(), rect.height / image.get_height())
            picture = pygame.transform.smoothscale(image, (max(1, int(image.get_width() * scale)), max(1, int(image.get_height() * scale))))
            # (the white of the part not built : his colour, a shade darker)
            # (white and seen : the transparent pixels around the castle are white too)
            mask = pygame.mask.from_threshold(picture, (255, 255, 255, 255), (28, 28, 28, 255))
            mask = pygame.mask.from_surface(picture, 160).overlap_mask(mask, (0, 0))
            tint = cmodern.ModernBoard.mix(color, (16, 16, 20), 0.35)
            picture.blit(mask.to_surface(setcolor=tuple(tint[:3]) + (255,), unsetcolor=(0, 0, 0, 0)), (0, 0))
            if len(cache) > 40:
                cache.clear()
            cache[key] = picture
        return picture

    def layout_castle(self, surface):
        castle = self.data['castle']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        lives = castle['lives']
        current = players[cur]
        # The one who plays : his number, his floors, his darts, the rules
        color = self.left_panel(surface, radius=90, top=100)
        for x, label in ((180, castle['home_label']), (420, castle['count_label'])):
            self.say(surface, label, 32, GREY, 'mm', (x, 435), maxw=220)
        self.pill(surface, (100, 465, 160, 100), current['home'], color, BLACK_TEXT if self.dark(color) else WHITE, 76, radius=20)
        # (the last dart may build more floors than are left : the castle is finished)
        self.say(surface, f"{min(current['score'], lives)} / {lives}", 76, WHITE, 'mm', (420, 515), maxw=220)
        self.note_spot(current['name'], 'score', (420, 515))
        self.darts_row(surface, 70, 600, current.get('darts'), color, w=140, h=86)
        self.box(surface, (70, 720, 460, 320), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 738, GOLD)
        self.say(surface, self.display.lang.translate('end-of-game') if end else castle['title'], 32, GOLD, 'lm', (124, 760), maxw=390)
        if not end:
            for index, (icon, text) in enumerate(castle['legend']):
                y = 825 + index * 58
                if icon in ('up', 'down'):
                    # (an arrow : his castle up, that of an opponent down)
                    up = icon == 'up'
                    tip, base = (y - 15, y + 13) if up else (y + 15, y - 13)
                    pygame.draw.polygon(surface, (40, 200, 80) if up else RED,
                                        [self.point(106, tip), self.point(91, base), self.point(121, base)])
                else:
                    self.disc(surface, (106, y), 15, fill=GOLD if icon == 'bull' else (214, 132, 0))
                self.say(surface, text, 28, WHITE, 'lm', (134, y), maxw=386)
        # The castles side by side : the one who plays lit
        count = max(1, len(players))
        gap = 20
        width = (1290 - gap * (count - 1)) / count
        for index, entry in enumerate(players):
            x = 590 + index * (width + gap)
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            fill = cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL
            self.box(surface, (x, 110, width, 940), fill, zone, 6 if lit else 3, 24, 225)
            # (his castle, standing on the line of the bottom of its room)
            room = self.box_rect((x + 16, 130, width - 32, 600))
            picture = self.castle_picture(entry['style'], entry['level'], zone, room)
            if picture is not None:
                surface.blit(picture, picture.get_rect(midbottom=room.midbottom))
            radius = 36 if count > 2 else 42
            self.face(surface, entry, (x + 24 + radius, 785), radius)
            left = x + 40 + 2 * radius
            self.say(surface, entry['name'], 34, WHITE, 'lm', (left, 785), maxw=width - (left - x) - 16)
            self.pill(surface, (x + width / 2 - 70, 840, 140, 84), entry['home'], zone, BLACK_TEXT if self.dark(zone) else WHITE, 62, radius=18)
            self.say(surface, f"{min(entry['score'], lives)} / {lives}", 44, WHITE, 'mm', (x + width / 2, 960))
            if index != cur:
                self.note_spot(entry['name'], 'score', (x + width / 2, 960))
            self.bar(surface, (x + 24, 1000, width - 48, 22), entry['score'] / max(1, lives), zone)

    # ------------------------------------------------------------------ Bingo
    def plan_bingo(self):
        return self.plan_column(700)

    def bingo_shield(self, surface, cx, cy, size, fill, edge):
        ''' A shield (the box of the grid protected : double or triple) '''
        points = [(cx - size, cy - size * 0.9), (cx + size, cy - size * 0.9), (cx + size, cy - size * 0.1),
                  (cx, cy + size * 1.05), (cx - size, cy - size * 0.1)]
        pygame.draw.polygon(surface, fill, [self.point(x, y) for x, y in points])
        pygame.draw.polygon(surface, edge, [self.point(x, y) for x, y in points], max(1, self.size(3)))

    def bingo_star(self, surface, cx, cy, size, fill):
        ''' A star (a box given : it belongs to the one who plays ; grey : to nobody) '''
        points = []
        for k in range(10):
            radius = size if k % 2 == 0 else size * 0.45
            angle = math.radians(-90 + k * 36)
            points.append(self.point(cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        pygame.draw.polygon(surface, fill, points)

    def bingo_cell(self, surface, box, cell, colors):
        ''' A box of the grid : its number ; a token (simple), a shield (double, triple), its locks ; a star '''
        x, y, w, h = box
        cx, cy = x + w / 2, y + h / 2
        owner, state = cell['owner'], cell['state']
        color = colors.get(owner)
        if cell['star']:
            self.box(surface, box, (20, 20, 24), GREY if color is None else color, 3, 18, 235)
            self.bingo_star(surface, cx, cy, w * 0.36, (110, 110, 120) if color is None else color)
            return
        if color is None:
            self.box(surface, box, PANEL, (80, 80, 92), 2, 18, 225)
            self.say(surface, cell['number'], 82, WHITE, 'mm', (cx, cy))
            return
        if state >= 2:
            # (a shield : the box filled in his colour)
            self.box(surface, box, color, WHITE if cell['locked'] else color, 6 if cell['locked'] else 2, 18, 245)
            ink = BLACK_TEXT if self.dark(color) else WHITE
            self.bingo_shield(surface, x + 30, y + 30, 16, ink, ink)
            self.say(surface, cell['number'], 78, ink, 'mm', (cx, cy + 4))
            # (the option « Blocage » : one lock a touch of his own shield, all : nobody can take it)
            for pip in range(cell['blocks_max'] if cell['blocks_max'] else 0):
                px = cx + (pip - (cell['blocks_max'] - 1) / 2) * 26
                self.disc(surface, (px, y + h - 22), 9, fill=ink if pip < cell['blocks'] else None, outline=ink, width=2)
        else:
            # (a token : a disc of his colour on the box)
            self.box(surface, box, cmodern.ModernBoard.mix(PANEL, color, 0.25), color, 4, 18, 230)
            self.disc(surface, (cx, cy), w * 0.36, fill=color)
            self.say(surface, cell['number'], 70, BLACK_TEXT if self.dark(color) else WHITE, 'mm', (cx, cy))

    def layout_bingo(self, surface):
        bingo = self.data['bingo']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        colors = {index: tuple(entry['color'][:3]) for index, entry in enumerate(players)}
        current = players[cur]
        # The one who plays : his avatar, his bingos, his darts, the rules
        color = self.left_panel(surface, radius=90, top=100)
        self.say(surface, bingo['count_label'], 34, GREY, 'mm', (300, 440), maxw=460)
        self.say(surface, current['score'], 110, WHITE, 'mm', (300, 515))
        self.note_spot(current['name'], 'score', (300, 515))
        self.say(surface, bingo['goal_label'], 30, GREY, 'mm', (300, 575), maxw=460)
        self.darts_row(surface, 70, 610, current.get('darts'), color, w=140, h=86)
        self.box(surface, (70, 720, 460, 320), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 738, GOLD)
        self.say(surface, self.display.lang.translate('end-of-game') if end else bingo['title'], 32, GOLD, 'lm', (124, 760), maxw=390)
        if not end:
            step = 280 / max(1, len(bingo['legend']) + 0.4)
            for index, (icon, text) in enumerate(bingo['legend']):
                y = 812 + index * step
                if icon == 'token':
                    self.disc(surface, (106, y), 15, fill=color)
                elif icon == 'shield':
                    self.bingo_shield(surface, 106, y - 2, 13, color, color)
                elif icon == 'lock':
                    self.disc(surface, (106, y), 13, outline=WHITE, width=3)
                elif icon == 'steal':
                    # (the token of another player)
                    self.disc(surface, (106, y), 15, fill=(150, 150, 160))
                else:
                    self.disc(surface, (106, y), 15, fill=GOLD if icon == 'bull' else (214, 132, 0))
                self.say(surface, text, 28, WHITE, 'lm', (134, y), maxw=386)
        # The grid : B I N G O over its columns
        size, gap, gx, gy = 168, 10, 600, 175
        for column, letter in enumerate('BINGO'):
            self.say(surface, letter, 54, GOLD, 'mm', (gx + column * (size + gap) + size / 2, 138))
        cells = {}
        for index, cell in enumerate(bingo['cells']):
            row, column = divmod(index, 5)
            box = (gx + column * (size + gap), gy + row * (size + gap), size, size)
            self.bingo_cell(surface, box, cell, colors)
            # (lit when hit and for a bingo ; a portrait screen cut in pieces : those of the piece where
            # they are seen)
            if not self.in_pieces or surface.get_clip().collidepoint(self.box_rect(box).center):
                cells[index] = self.box_rect(box)
        if cells or not self.in_pieces:
            self.bingo_cells = cells
        # The players : their colour, their bingos
        count = max(1, len(players))
        tile_h = min(170, (900 - 12 * (count - 1)) / count)
        top = 140 + (900 - (tile_h * count + 12 * (count - 1))) / 2
        x, w = 1520, 360
        for index, entry in enumerate(players):
            y = top + index * (tile_h + 12)
            fill = cmodern.ModernBoard.mix(PANEL, entry['color'], 0.28) if index == cur and not end else PANEL
            self.box(surface, (x, y, w, tile_h), fill, entry['color'], 6 if index == cur else 4, 18, 230)
            radius = min(tile_h * 0.34, 46)
            self.face(surface, entry, (x + 16 + radius, y + tile_h / 2), radius)
            left = x + 30 + 2 * radius
            self.say(surface, entry['name'], 32, WHITE, 'lm', (left, y + tile_h * 0.36), maxw=w - (left - x) - 90)
            # (his tokens and his shields on the grid)
            tokens, shields = bingo['tiles'][index]
            row = y + tile_h * 0.7
            self.disc(surface, (left + 12, row), 12, fill=entry['color'])
            written = self.say(surface, tokens, 30, WHITE, 'lm', (left + 32, row))
            sx = self.design_x(written.right) + 34
            self.bingo_shield(surface, sx, row - 2, 11, entry['color'], entry['color'])
            self.say(surface, shields, 30, WHITE, 'lm', (sx + 20, row))
            self.say(surface, entry['score'], min(64, tile_h * 0.6), WHITE, 'rm', (x + w - 22, y + tile_h / 2))
            self.note_spot(entry['name'], 'score', (x + w - 50, y + tile_h / 2))

    def bingo_flash(self, index, color, on, number=''):
        ''' A box of the grid lit (in the colour of the one who hit it, its number) or as it was ; its rectangle, None : not drawn '''
        rect = getattr(self, 'bingo_cells', {}).get(index)
        if rect is None:
            return None
        if on:
            self.panel(self.screen, rect, color, 255, self.size(18), WHITE, max(2, self.size(6)))
            # (the size of its number : that of the box, whatever the screen)
            self.text(self.screen, number, min(rect.width, rect.height) / self.s * 0.49, BLACK_TEXT if self.dark(color) else WHITE, center=rect.center)
        else:
            self.screen.blit(self.base, rect, rect)
        return rect

    def bingo_letter(self, index, letter, color):
        ''' A box of the line of the bingo : its letter in gold on his colour '''
        rect = getattr(self, 'bingo_cells', {}).get(index)
        if rect is None:
            return None
        self.panel(self.screen, rect, color, 255, self.size(18), GOLD, max(2, self.size(8)))
        self.text(self.screen, letter, min(rect.width, rect.height) / self.s * 0.65, BLACK_TEXT if self.dark(color) else WHITE, center=rect.center)
        return rect

    def flag(self, surface, center, size):
        ''' A chequered flag on its pole '''
        cx, cy = center
        pygame.draw.line(surface, (210, 210, 210), self.point(cx - size, cy - size * 0.8), self.point(cx - size, cy + size * 0.8), max(2, self.size(4)))
        cell = size * 1.6 / 4
        for row in range(3):
            for column in range(4):
                wave = math.sin(column * 0.9) * size * 0.08
                pygame.draw.rect(surface, WHITE if (row + column) % 2 == 0 else (20, 20, 20),
                                 self.rect(cx - size + 3 + column * cell, cy - size * 0.75 + row * cell * 0.8 + wave, cell + 1, cell * 0.8 + 1))
