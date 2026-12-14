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

# The middle of the figures over the middle of their text, for 1 point, in the font of the game the
# screens were drawn with (unicode.compacta)
DESIGN_FIGURES = -23 / 300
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
        if anchor in ('mm', 'lm', 'rm') and str(value).lstrip('-').isdigit():
            # (a number : its figures at the height the screens were drawn for, whatever the font)
            key = 'midleft' if anchor == 'lm' else 'midright' if anchor == 'rm' else 'center'
            x, y = where[key]
            where[key] = (x, y - int((self.figures_shift() - DESIGN_FIGURES) * size * self.s))
        if maxw:
            return self.fit_text(surface, value, size, color, self.size(maxw), **where)
        return self.text(surface, value, size, color, **where)

    def figures_shift(self):
        ''' How far the middle of the figures of the font is under the middle of their text, for 1 point '''
        key = ('figures_shift',)
        if key not in self.text_cache:
            picture = self.display.get_font(100).render('0123456789', True, WHITE)
            self.text_cache[key] = (picture.get_bounding_rect().centery - picture.get_height() / 2) / 100
        return self.text_cache[key]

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
        self.note_face(surface, entry, self.point(*center), self.size(radius))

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
        self.grey_gone(data.get('players'), cards=False)
        previous, self.data = self.data, data
        self.change = self.score_anim = self.burst = self.shake = self.press = None
        self.warm = []
        started = time.perf_counter()
        display.reset_background()
        display.display_background(image=data.get('background'), veil=display.colorset.get('game-bg'))
        self.screen = display.screen
        self.base = self.screen.copy()
        self.dart_spots, self.fx_spots = {}, {}
        self.faces, self.faces_shown = [], {}
        self.draw_static(self.base)
        # (the effects of the dart : played while the next one is waited for)
        self.start_effects(previous, data)
        self.screen.blit(self.base, (0, 0))
        self.draw_faces()
        self.draw_pages(time.monotonic(), force=True)
        if self.memory is not None and self.memory.get('start') is not None:
            self.draw_memory(time.monotonic())
        if self.snap is not None:
            self.snap['step'] = None
        display.update_screen()
        display.save_background()
        self.take_samples()
        display.logs.debug(f"Moderne ({data.get('layout')}) : drawn in {int((time.perf_counter() - started) * 1000)} ms")
        self.effects_resume(began)
        self.suspended = False
        display.modern_shown = self
        display.idle_hook = None if data.get('end') else self.tick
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

    def plan_beside(self, split, main, sides, width=780):
        '''
        The column of the player who plays cut in two at the top ; under it a drawing at the same scale
        across and down (main : round or square, a piece of the rest of the screen was stretched in
        height) and beside it pieces one under the other (sides : (where in the landscape design, kept
        at the same scale too)), the others sharing the height left
        '''
        column = self.plan_column(split)[:2]
        top = column[0][1][1] + max(column[0][1][3], column[1][1][3]) + 20
        room = 1900 - top
        height = width * main[3] / main[2]
        if height > room:
            width, height = room * main[2] / main[3], room
        plan = column + [(main, (15, top + (room - height) / 2, width, height), False)]
        x = 15 + width + 15
        w = 1065 - x
        gap = 14
        fixed = sum(w * source[3] / source[2] for source, same in sides if same)
        free = max(1, sum(1 for _, same in sides if not same))
        rest = (room - fixed - gap * (len(sides) - 1)) / free
        y = top
        for source, same in sides:
            h = w * source[3] / source[2] if same else rest
            plan.append((source, (x, y, w, h), False))
            y += h + gap
        return plan

    def plan_under(self, split, main, rest):
        '''
        The column of the player who plays cut in two at the top ; under it a picture across the page at
        the same scale across and down (main : a board, its tokens placed on it), the rest of the
        screen under it
        '''
        column = self.plan_column(split)[:2]
        top = column[0][1][1] + max(column[0][1][3], column[1][1][3]) + 20
        height = 1040 * main[3] / main[2]
        return column + [(main, (20, top, 1040, height), False),
                         (rest, (20, top + height + 14, 1040, 1900 - top - height - 14), False)]

    # (a place out of the landscape screen, drawn only on a portrait page : the cards of the players)
    CARDS_AT = (0, 2000)

    def plan_under_cards(self, split, main):
        '''
        As plan_under, the players under the board on cards made for the page (cards_grid) instead of
        their band of the landscape screen stretched in height
        '''
        plan = self.plan_under(split, main, main)[:3]
        top = plan[2][1][1] + plan[2][1][3] + 14
        height = 1900 - top
        self.cards_box = (self.CARDS_AT[0], self.CARDS_AT[1], 1040, height)
        return plan + [(self.cards_box, (20, top, 1040, height), False)]

    def cards_grid(self, gap=16):
        '''
        The cards of the players on a portrait page, two by row (one by row when only one), not taller
        than needed : [(index, entry, box)] ; None on a landscape screen
        '''
        box = getattr(self, 'cards_box', None)
        if not self.in_pieces or box is None:
            return None
        players = self.data['players']
        count = max(1, len(players))
        columns = 1 if count == 1 else 2
        rows = -(-count // columns)
        x, y, w, h = box
        width = (w - gap * (columns - 1)) / columns
        height = min(360, (h - gap * (rows - 1)) / rows)
        y += (h - rows * height - gap * (rows - 1)) / 2
        return [(index, entry, (x + (index % columns) * (width + gap), y + (index // columns) * (height + gap), width, height))
                for index, entry in enumerate(players)]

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
        ''' No webcam on these screens : a memory taken in an online game is said on the avatar '''
        if self.change is not None or self.spot is None or not self.current().get('webcam') \
                or not self.snap_step(time.monotonic()):
            return None
        center = self.spot_screen['screen_center'] if self.spot_screen is not None else self.point(*self.spot['center'])
        radius = self.memory_radius()
        disc = pygame.Rect(0, 0, radius * 2, radius * 2)
        disc.center = center
        label = pygame.Rect(0, 0, self.size(280), self.size(60))
        label.center = (disc.centerx, disc.bottom - self.size(14))
        zone = disc.inflate(self.size(24), self.size(24)).union(label).clip(self.screen.get_rect())
        self.screen.blit(self.base, zone, zone)
        if self.snap is not None:
            self.draw_flash(disc, radius)
            pygame.draw.circle(self.screen, GOLD, disc.center, radius + self.size(8), self.size(8))
            self.snap_label(label.center, label.width)
        return zone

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

    def others_end(self):
        return None

    def emote_zone(self):
        '''
        On the panel of the player who plays, from his darts up to its top ; a panel where they are beside
        his avatar : right of it
        '''
        panel = self.card_rect()
        if self.spot is None and self.spot_screen is None:
            return panel
        center = self.spot_screen['screen_center'] if self.spot_screen is not None else self.point(*self.spot['center'])
        radius = self.memory_radius()
        darts = [rect for rect, _value in self.dart_spots.values() if panel.contains(rect)]
        bottom = (min(rect.y for rect in darts) if darts else panel.bottom) - self.size(10)
        if bottom - center[1] - radius >= self.size(170):
            return pygame.Rect(panel.x, panel.y, panel.width, bottom - panel.y)
        left = center[0] + radius
        return pygame.Rect(left, panel.y, panel.right - left, panel.height)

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
            # (a narrow panel, Dungeon : its text did not hold, the band across the page)
            width = self.screen.get_width()
            if band.width < 0.6 * width:
                band.width = width - self.size(40)
                band.centerx = width // 2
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
        '''
        The outline of a piece of ring (radiuses r0 to r1 of the design, angles a0 to a1 in degrees, 0 : up),
        kept for the place and the size of the piece drawn (the boards of the Thief : 75 ms a dart on a Pi 3)
        '''
        kept = self.__dict__.setdefault('robin_kept', {})
        key = (self.ox, self.oy, self.sx, self.sy, center, r0, r1, a0, a1)
        points = kept.get(key)
        if points is None:
            if len(kept) > 3000:
                kept.clear()
            points = kept[key] = self.robin_outline(center, r0, r1, a0, a1)
        return points

    def robin_outline(self, center, r0, r1, a0, a1):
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
            picture = cmodern.ModernBoard.fast(picture)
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

    # ------------------------------------------------------------------ Conquer
    # The map of the territories (the paving of the game : 20 hexagons around the block of the bull)
    CONQUER_R = 92
    CONQUER_CENTER = (1068, 654)

    def plan_conquer(self, split=585):
        # (the column of the player cut in two at the top, the map at the same scale in width and
        # height beside the players)
        return self.plan_beside(split, (590, 110, 960, 940), [((1570, 100, 320, 960), False)])

    def conquer_centers(self):
        ''' The centres of the 21 territories (design), in the order of the grid of the game (the bull last) '''
        cx, cy = self.CONQUER_CENTER
        dx, dy = self.CONQUER_R * math.sqrt(3), self.CONQUER_R * 1.5
        rows = [(-3, [0]), (-2, [-1.5, -0.5, 0.5, 1.5]), (-1, [-2, -1, 1, 2]), (0, [-2.5, -1.5, 1.5, 2.5]),
                (1, [-2, -1, 0, 1, 2]), (2, [-0.5, 0.5])]
        centers = [(cx + column * dx, cy + row * dy) for row, columns in rows for column in columns]
        return centers + [(cx, cy)]

    def conquer_bull(self, center):
        ''' The block of the bull : the centres of its three hexagons, the centre of its text '''
        r = self.CONQUER_R
        h, v = r * math.sqrt(3), r * 1.5
        cx, cy = center
        top = cy - v * 0.33
        return [(cx, top - v * 0.65), (cx - h / 2, top + v / 3), (cx + h / 2, top + v / 3)], (cx, top + v * 0.1)

    def hexagon(self, center, radius):
        ''' The corners of a hexagon (its point at the top), in pixels '''
        return [self.point(center[0] + radius * math.cos(math.radians(60 * k - 30)), center[1] + radius * math.sin(math.radians(60 * k - 30)))
                for k in range(6)]

    def conquer_shields(self, surface, center, count):
        ''' The shields of a territory (its strength) : small diamonds side by side '''
        size, step = 22, 34
        left = center[0] - ((count - 1) * step) / 2
        for k in range(count):
            x, y = left + k * step, center[1]
            points = [(x, y - size / 2), (x + size / 2, y), (x, y + size / 2), (x - size / 2, y)]
            pygame.draw.polygon(surface, (242, 244, 248), [self.point(*point) for point in points])
            pygame.draw.polygon(surface, (190, 196, 206), [self.point(*point) for point in points[1:] + [(x, y)]])
            pygame.draw.polygon(surface, (10, 10, 12), [self.point(*point) for point in points], max(1, self.size(2)))

    def conquer_cell(self, surface, index, cell, color, reach=None):
        '''
        A territory : a hexagon in relief in the colour of its owner (grey : nobody), its number, its
        shields ; reach : the colour of the player who can take it (its edge)
        '''
        r = self.CONQUER_R
        center = self.conquer_centers()[index]
        dark = cmodern.ModernBoard.mix(color, (0, 0, 0), 0.35)
        light = cmodern.ModernBoard.mix(color, (255, 255, 255), 0.3)
        if index == 20:
            # (the bull : three hexagons in one block, no line between them)
            parts, middle = self.conquer_bull(center)
            for part in parts:
                pygame.draw.polygon(surface, (0, 0, 0), self.hexagon((part[0] + 4, part[1] + 6), r))
            for part in parts:
                pygame.draw.polygon(surface, dark, self.hexagon(part, r))
            inner = [self.hexagon(part, r * 0.94) for part in parts]
            for corners in inner:
                pygame.draw.polygon(surface, color, corners)
            # (the sides they share filled : one block)
            top, left, right = inner
            for seam in ([top[2], top[3], left[5], left[0]], [top[1], top[2], right[4], right[5]],
                         [left[0], left[1], right[3], right[4]], [top[2], left[0], right[4]]):
                pygame.draw.polygon(surface, color, seam)
            top = inner[0]
            pygame.draw.lines(surface, light, False, [top[3], top[4], top[5]], max(2, self.size(4)))
            if reach is not None:
                self.conquer_reach(surface, index, reach)
            ink = BLACK_TEXT if self.dark(color) else WHITE
            self.say(surface, 'B', 64, ink, 'mm', (middle[0], middle[1] - 22))
            self.conquer_shields(surface, (middle[0], middle[1] + 36), cell['strength'])
            return
        pygame.draw.polygon(surface, (0, 0, 0), self.hexagon((center[0] + 4, center[1] + 6), r))
        outer = self.hexagon(center, r)
        pygame.draw.polygon(surface, dark, outer)
        inner = self.hexagon(center, r * 0.85)
        for k in range(6):
            # (the bevel : light at the top, shadow at the bottom)
            facet = [outer[k], outer[(k + 1) % 6], inner[(k + 1) % 6], inner[k]]
            pygame.draw.polygon(surface, light if k in (2, 3, 4, 5) else dark, facet)
        pygame.draw.polygon(surface, color, self.hexagon((center[0] - 1.5, center[1] - 1.5), r * 0.85))
        pygame.draw.polygon(surface, (10, 10, 12), outer, max(2, self.size(3)))
        if reach is not None:
            self.conquer_reach(surface, index, reach)
        ink = BLACK_TEXT if self.dark(color) else WHITE
        self.say(surface, cell['segment'], 62, ink, 'mm', (center[0], center[1] - (16 if cell['strength'] else 0)))
        self.conquer_shields(surface, (center[0], center[1] + 40), cell['strength'])

    CONQUER_FREE = (112, 112, 122)

    def conquer_reach(self, surface, index, color):
        ''' The edge of a territory the player who plays can take (in his colour, a white line inside) '''
        r = self.CONQUER_R
        center = self.conquer_centers()[index]
        if index == 20:
            # (the block of the bull : the sides of its hexagons which are not shared)
            parts = self.conquer_bull(center)[0]
            for inset, ink, width in ((4, color, 8), (11, WHITE, 2)):
                for part, sides in zip(parts, ((3, 4, 5, 0), (1, 2, 3, 4), (5, 0, 1, 2))):
                    corners = self.hexagon(part, r - inset)
                    for k in sides:
                        pygame.draw.line(surface, ink, corners[k], corners[(k + 1) % 6], max(1, self.size(width)))
            return
        pygame.draw.polygon(surface, color, self.hexagon(center, r - 4), max(3, self.size(8)))
        pygame.draw.polygon(surface, WHITE, self.hexagon(center, r - 11), max(1, self.size(2)))

    def conquer_icon(self, surface, center, size, color):
        ''' A small hexagon (the legend) '''
        pygame.draw.polygon(surface, cmodern.ModernBoard.mix(color, (0, 0, 0), 0.35), self.hexagon(center, size))
        pygame.draw.polygon(surface, color, self.hexagon(center, size * 0.8))

    def layout_conquer(self, surface):
        conquer = self.data['conquer']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        goal = conquer['goal']
        current = players[cur]
        colors = {index: tuple(entry['color'][:3]) for index, entry in enumerate(players)}
        # The one who plays : his biggest kingdom, his darts, the rules
        color = self.left_panel(surface, radius=90, top=100)
        self.say(surface, conquer['kingdom_label'], 32, GREY, 'mm', (300, 435), maxw=460)
        self.say(surface, f"{min(current['kingdom'], goal)} / {goal}", 96, WHITE, 'mm', (300, 510), maxw=440)
        self.note_spot(current['name'], 'score', (300, 510))
        self.darts_row(surface, 70, 600, current.get('darts'), color, w=140, h=86)
        self.box(surface, (70, 720, 460, 320), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 738, GOLD)
        self.say(surface, self.display.lang.translate('end-of-game') if end else conquer['title'], 32, GOLD, 'lm', (124, 760), maxw=390)
        if not end:
            enemy = next((colors[index] for index in colors if index != cur), RED)
            for index, (icon, text) in enumerate(conquer['legend']):
                y = 822 + index * 60
                if icon == 'bull':
                    self.disc(surface, (106, y), 15, fill=GOLD)
                else:
                    self.conquer_icon(surface, (106, y), 19, {'free': self.CONQUER_FREE, 'own': color}.get(icon, enemy))
                self.say(surface, text, 26, WHITE, 'lm', (136, y), maxw=384)
        # The map : the territories in the colour of their owner, those he can take edged in his colour
        reach = set(conquer['reach'])
        cells = {}
        centers = self.conquer_centers()
        for index in [20] + list(range(20)):
            cell = conquer['cells'][index]
            fill = colors.get(cell['owner'], self.CONQUER_FREE)
            self.conquer_cell(surface, index, cell, fill)
            # (blinking when hit ; a portrait screen cut in pieces : those of the piece where they are seen)
            if not self.in_pieces or surface.get_clip().collidepoint(self.point(*centers[index])):
                cells[index] = cell
        for index in reach:
            # (over all the territories : their edge is not covered by their neighbours)
            self.conquer_reach(surface, index, color)
        if cells or not self.in_pieces:
            self.conquer_cells = cells
            self.conquer_scale = (self.ox, self.oy, self.sx, self.sy, self.s)
        # The players : their territories, their biggest kingdom
        count = max(1, len(players))
        x, w = 1570, 320
        tile_h = min(230, (940 - 14 * (count - 1)) / count)
        top = 110 + (940 - (tile_h * count + 14 * (count - 1))) / 2
        for index, entry in enumerate(players):
            y = top + index * (tile_h + 14)
            zone = colors[index]
            lit = index == cur and not end
            self.box(surface, (x, y, w, tile_h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone, 6 if lit else 3, 20, 230)
            radius = min(40, tile_h * 0.2)
            self.face(surface, entry, (x + 18 + radius, y + 22 + radius), radius)
            left = x + 34 + 2 * radius
            self.say(surface, entry['name'], 32, WHITE, 'lm', (left, y + 22 + radius), maxw=w - (left - x) - 14)
            row = y + tile_h - 46
            self.conquer_icon(surface, (x + 36, row), 18, zone)
            self.say(surface, entry['cells'], 40, WHITE, 'lm', (x + 64, row))
            self.say(surface, f"{min(entry['kingdom'], goal)} / {goal}", 52, WHITE, 'rm', (x + w - 20, row - 4))
            if index != cur:
                self.note_spot(entry['name'], 'score', (x + w - 60, row))
            self.bar(surface, (x + 20, y + tile_h - 18, w - 40, 10), entry['kingdom'] / max(1, goal), zone)

    def conquer_flash(self, index, color, cell=None):
        '''
        A territory drawn again in color (None : as it is on the screen), cell : what it is now (its
        shields) ; its rectangle, None : not drawn
        '''
        cells = getattr(self, 'conquer_cells', {})
        if index not in cells:
            return None
        kept = (self.ox, self.oy, self.sx, self.sy, self.s)
        self.ox, self.oy, self.sx, self.sy, self.s = self.conquer_scale
        try:
            center = self.conquer_centers()[index]
            r = self.CONQUER_R
            parts = self.conquer_bull(center)[0] if index == 20 else [center]
            points = [corner for part in parts for corner in self.hexagon(part, r + 10)]
            xs, ys = [p[0] for p in points], [p[1] for p in points]
            rect = pygame.Rect(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)
            if color is None:
                self.screen.blit(self.base, rect, rect)
            else:
                self.screen.blit(self.base, rect, rect)
                clip = self.screen.get_clip()
                self.screen.set_clip(rect)
                try:
                    self.conquer_cell(self.screen, index, cell or cells[index], color, WHITE)
                finally:
                    self.screen.set_clip(clip)
        finally:
            self.ox, self.oy, self.sx, self.sy, self.s = kept
        return rect

    # ------------------------------------------------------------------ Dungeon
    def dungeon_tiles(self, count):
        ''' The tiles of the heroes, side by side under the boss (one or two : wide) '''
        count = max(1, count)
        gap = 20
        width = min(910, (1840 - gap * (count - 1)) / count)
        left = 40 + (1840 - (width * count + gap * (count - 1))) / 2
        return [(left + index * (width + gap), 620, width, 440) for index in range(count)]

    def plan_dungeon(self):
        # (the player who plays beside the boss, the bosses of the dungeon, the heroes two by two)
        tiles = self.dungeon_tiles(len(self.data['players']))
        rows = [(((40, 100, 520, 500), (580, 100, 760, 500)), 1, False), ((1360, 100, 520, 500), 0.8, False)]
        for index in range(0, len(tiles), 2):
            rows.append((tuple(tiles[index:index + 2]), 1.14, False))
        return self.stack(rows, gap=16)

    def dungeon_picture(self, path, width, height):
        ''' A picture of the game (the boss, a hero) in width x height pixels, its proportions kept ; None : not found '''
        if not path:
            return None
        cache = self.__dict__.setdefault('dungeon_cache', {})
        key = (path, int(width), int(height))
        picture = cache.get(key)
        if picture is None:
            try:
                image = pygame.image.load(path).convert_alpha()
            except (pygame.error, FileNotFoundError, TypeError):
                return None
            scale = min(width / image.get_width(), height / image.get_height())
            picture = cmodern.ModernBoard.fast(pygame.transform.smoothscale(image, (max(1, int(image.get_width() * scale)), max(1, int(image.get_height() * scale)))))
            if len(cache) > 60:
                cache.clear()
            cache[key] = picture
        return picture

    @staticmethod
    def faded(picture, alpha):
        ''' A copy of a picture of the game see-through (alpha 0 - 255), whatever its kind (see cmodern.fast) '''
        picture = picture.copy()
        if picture.get_flags() & pygame.SRCALPHA:
            picture.fill((255, 255, 255, alpha), special_flags=pygame.BLEND_RGBA_MULT)
        else:
            picture.set_alpha(alpha)
        return picture

    @staticmethod
    def darkened(picture, level):
        ''' A copy of a picture of the game darker (level 0 - 255 : its colours multiplied), whatever its kind '''
        picture = picture.copy()
        picture.fill((level, level, level, 255), special_flags=pygame.BLEND_RGBA_MULT)
        key = picture.get_colorkey()
        if key is not None:
            # (the colour not drawn darkened too : the same way, on a pixel)
            pixel = pygame.Surface((1, 1), 0, picture)
            pixel.fill(key)
            pixel.fill((level, level, level, 255), special_flags=pygame.BLEND_RGBA_MULT)
            picture.set_colorkey(pixel.get_at((0, 0)))
        return picture

    def dungeon_put(self, surface, path, rect):
        ''' A picture centred in rect (pixels) '''
        picture = self.dungeon_picture(path, rect.width, rect.height)
        if picture is not None:
            surface.blit(picture, picture.get_rect(center=rect.center))

    def layout_dungeon(self, surface):
        dungeon = self.data['dungeon']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        clip = surface.get_clip() if self.in_pieces else None
        seen = lambda rect: clip is None or clip.colliderect(rect)
        spots = {'heroes': {}}
        # The one who plays : his class, his power, his darts, the targets of his volley
        color = self.left_panel(surface, radius=60, top=100, height=500)
        self.say(surface, current['class'], 38, GOLD, 'mm', (300, 355), maxw=460)
        self.say(surface, current['power'], 26, WHITE, 'mm', (300, 395), maxw=470)
        self.darts_row(surface, 70, 425, current.get('darts'), color, w=140, h=80)
        if dungeon['targets']:
            self.say(surface, dungeon['targets_label'], 26, GREY, 'lm', (70, 548))
            for index, number in enumerate(dungeon['targets']):
                self.pill(surface, (200 + index * 66, 523, 58, 50), number, (150, 20, 20), WHITE, 30, radius=12)
        # The boss : hurt as it loses its life, the targets on it, its life
        self.box(surface, (580, 100, 760, 500), PANEL, (150, 20, 20), 4, 24, 200)
        self.pill(surface, (600, 116, 250, 50), dungeon['stage'], (150, 20, 20), WHITE, 30, radius=14)
        room = self.box_rect((650, 130, 620, 410))
        picture = self.dungeon_picture(dungeon['boss'], room.width, room.height)
        if picture is not None:
            place = picture.get_rect(midbottom=room.midbottom)
            surface.blit(picture, place)
            if seen(place):
                spots['boss'] = place
            if dungeon['targets']:
                # (the targets around its head, as the classic display : its picture is 540 wide there)
                k = place.width / self.s / 540
                bx, by = self.design_x(place.centerx), (place.y - self.oy) / self.sy + place.height / self.sy / 3
                count = len(dungeon['targets'])
                offsets = {3: [(-260, -70), (0, -170), (260, -70)], 4: [(-280, -60), (-125, -165), (125, -165), (280, -60)],
                           5: [(-280, -50), (-180, -130), (0, -180), (180, -130), (280, -50)]}.get(count)
                if offsets is None:
                    offsets = [((index - (count - 1) / 2) * 105, -100) for index in range(count)]
                size = 90 * k
                for number, (dx, dy) in zip(dungeon['targets'], offsets):
                    tx, ty = bx + dx * k, max(150 + size / 2, by + dy * k)
                    self.dungeon_put(surface, dungeon['target_image'], self.box_rect((tx - size / 2, ty - size / 2, size, size)))
                    self.say(surface, number, size * 0.5, WHITE, 'mm', (tx, ty))
        ratio = dungeon['boss_lives'] / max(1, dungeon['boss_max'])
        self.bar(surface, (610, 552, 700, 30), ratio, (200, 30, 30))
        self.say(surface, f"{dungeon['boss_lives']} / {dungeon['boss_max']}", 26, WHITE, 'mm', (960, 567))
        # The bosses of the dungeon : beaten crossed out, the one fought framed ; the rules
        self.box(surface, (1360, 100, 520, 500), PANEL, GREY, 3, 24, 215)
        self.say(surface, dungeon['bosses_label'], 32, GOLD, 'mm', (1620, 132), maxw=480)
        bosses = dungeon['bosses']
        size, gap = 100, 14
        for index, (path, beaten, fought) in enumerate(bosses):
            row, column = (0, index) if index < 4 else (1, index - 4)
            per_row = min(4, len(bosses)) if row == 0 else len(bosses) - 4
            x = 1620 - (per_row * size + (per_row - 1) * gap) / 2 + column * (size + gap)
            y = 160 + row * (size + gap)
            self.box(surface, (x, y, size, size), (20, 20, 24), GOLD if fought else (70, 70, 80), 5 if fought else 2, 14, 230)
            self.dungeon_put(surface, path, self.box_rect((x + 6, y + 6, size - 12, size - 12)))
            if beaten:
                self.dungeon_put(surface, dungeon['cross'], self.box_rect((x + 8, y + 8, size - 16, size - 16)))
        if not end:
            for index, (icon, text) in enumerate(dungeon['legend']):
                y = 412 + index * 48
                if icon == 'target':
                    self.disc(surface, (1392, y), 14, fill=(200, 30, 30))
                elif icon == 'trap':
                    pygame.draw.polygon(surface, (230, 120, 20), [self.point(1392, y - 15), self.point(1378, y + 12), self.point(1406, y + 12)])
                elif icon == 'bull':
                    self.disc(surface, (1392, y), 14, fill=(40, 190, 70))
                else:
                    self.bingo_star(surface, 1392, y, 16, GOLD)
                self.say(surface, text, 24, WHITE, 'lm', (1416, y), maxw=450)
        # The heroes : their card (hurt, down, winning), their life, their points ; the one who plays lit
        for index, (entry, tile) in enumerate(zip(players, self.dungeon_tiles(len(players)))):
            x, y, w, h = tile
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            edge = GOLD if entry.get('power_on') else zone
            self.box(surface, tile, cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, edge, 6 if lit else 3, 22, 225)
            card = self.box_rect((x + 14, y + 14, 230, h - 28))
            picture = self.dungeon_picture(entry['card'], card.width, card.height)
            if picture is not None:
                place = picture.get_rect(center=card.center)
                surface.blit(picture, place)
                if seen(place):
                    spots['heroes'][index] = place
            left = x + 262
            room = w - 262 - 16
            self.face(surface, entry, (left + 26, y + 46), 26)
            self.say(surface, entry['name'], 34, WHITE, 'lm', (left + 62, y + 46), maxw=room - 62)
            self.say(surface, entry['class'], 28, GOLD, 'lm', (left, y + 100), maxw=room)
            # (his power in two lines : when, then what it does)
            when, _, what = entry['power'].partition(' : ')
            lines = [when + ' :', what] if what else [when]
            for row, text in enumerate(lines):
                self.say(surface, text, 24, GREY, 'lm', (left, y + 134 + row * 28), maxw=room)
            if entry.get('power_on'):
                self.pill(surface, (left, y + 184, min(room, 170), 36), dungeon['power_label'], GOLD, BLACK_TEXT, 22, radius=12)
            low = entry['lives'] <= 5
            self.say(surface, dungeon['lives_label'], 26, GREY, 'lm', (left, y + 232))
            if entry['alive']:
                self.say(surface, f"{entry['lives']} / {entry['max_lives']}", 52, RED if low else WHITE, 'rm', (x + w - 18, y + 232), maxw=room - 60)
            else:
                self.pill(surface, (x + w - 18 - 120, y + 210, 120, 46), dungeon['ko'], RED, WHITE, 30, radius=12)
            self.bar(surface, (left, y + 270, room, 22), entry['lives'] / max(1, entry['max_lives']), RED if low else (40, 190, 70))
            self.say(surface, dungeon['points_label'], 26, GREY, 'lm', (left, y + 350))
            self.say(surface, entry['score'], 60, WHITE, 'rm', (x + w - 18, y + 350))
            self.note_spot(entry['name'], 'score', (x + w - 60, y + 350))
        if spots.get('boss') or spots['heroes'] or not self.in_pieces:
            kept = getattr(self, 'dungeon_spots', None) if self.in_pieces else None
            if kept is not None and kept.get('draw') == id(self.data):
                kept['heroes'].update(spots['heroes'])
                kept.setdefault('boss', spots.get('boss'))
                if spots.get('boss'):
                    kept['boss'] = spots['boss']
            else:
                spots['draw'] = id(self.data)
                self.dungeon_spots = spots

    def dungeon_frame(self, boss, heroes, text=None):
        ''' A picture of an animation : the boss, heroes ({index: picture}) in their frames, a text over the boss ; the rectangles drawn '''
        spots = getattr(self, 'dungeon_spots', None) or {}
        rects = []
        place = spots.get('boss')
        if place is not None and (boss or text):
            area = place.inflate(self.size(40), self.size(20))
            self.screen.blit(self.base, area, area)
            if boss:
                self.dungeon_put(self.screen, boss, place)
            else:
                self.screen.blit(self.base, place, place)
            if text:
                self.text(self.screen, text, 90, (0, 255, 255), center=place.center)
            rects.append(area)
        for index, path in heroes.items():
            card = spots.get('heroes', {}).get(index)
            if card is None:
                continue
            self.screen.blit(self.base, card, card)
            self.dungeon_put(self.screen, path, card)
            rects.append(card)
        return rects

    # ------------------------------------------------------------------ Game of Goose
    GOOSE_BOARD = (590, 100, 1290, 726)

    def plan_goose(self):
        # (his avatar and his square beside his dice and the special squares, the board under them
        # at the same scale across and down : the tokens on their squares, the players on their cards)
        return self.plan_under_cards(580, (580, 90, 1310, 746))

    def goose_picture(self, path, width, height):
        return self.dungeon_picture(path, width, height)

    def layout_goose(self, surface):
        goose = self.data['goose']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        # The one who plays : his square, his dice, what to aim at, the special squares
        color = self.left_panel(surface, radius=80, top=100)
        self.say(surface, goose['square_label'], 32, GREY, 'mm', (300, 415), maxw=460)
        self.say(surface, current['square'], 100, WHITE, 'mm', (300, 485))
        self.note_spot(current['name'], 'score', (300, 485))
        for index, path in enumerate(goose['dice']):
            box = self.box_rect((140 + index * 180, 595, 140, 140))
            picture = self.goose_picture(path, box.width, box.height)
            if picture is not None:
                surface.blit(picture, picture.get_rect(center=box.center))
        if goose['total'] is not None:
            self.say(surface, f"{goose['total_label']} : {goose['total']}", 32, GOLD, 'mm', (300, 755))
        else:
            self.say(surface, goose['level'], 26, WHITE, 'mm', (300, 755), maxw=460)
        self.box(surface, (70, 780, 460, 260), PANEL, GOLD, 4, 20, 235)
        self.say(surface, self.display.lang.translate('end-of-game') if end else goose['title'], 28, GOLD, 'mm', (300, 806), maxw=420)
        if not end:
            for index, (_, text) in enumerate(goose['legend']):
                self.say(surface, text, 23, WHITE, 'lm', (92, 840 + index * 31), maxw=420)
        # The board, the tokens on it : the avatar of each player in his colour (the one who plays bigger)
        bx, by, bw, bh = self.GOOSE_BOARD
        board = self.box_rect(self.GOOSE_BOARD)
        picture = self.goose_picture(goose['board'], board.width, board.height)
        if picture is not None:
            surface.blit(picture, picture.get_rect(center=board.center))
        pygame.draw.rect(surface, color, board.inflate(self.size(6), self.size(6)), max(2, self.size(6)), border_radius=self.size(14))
        k = bw / 1920
        at_square = {}
        order = [index for index in range(len(players)) if index != cur] + [cur]
        for index in range(len(players)):
            at_square.setdefault(players[index]['square'], []).append(index)
        for index in order:
            entry = players[index]
            square = entry['square']
            x, y = goose['coords'][square] if 0 <= square < len(goose['coords']) else goose['coords'][0]
            together = at_square[square]
            if square == 0:
                # (the start : side by side, as the classic display)
                x += index * 64
            elif len(together) > 1:
                shift = together.index(index) - (len(together) - 1) / 2
                x, y = x + shift * 26, y + shift * 16
            cx, cy = bx + (x + 30) * k, by + (y + 30) * k
            radius = 30 if index == cur and not end else 23
            if index == cur and not end:
                self.disc(surface, (cx, cy), radius + 9, fill=WHITE)
            self.face(surface, entry, (cx, cy), radius)
        # The players : their square, where they wait
        cards = self.cards_grid()
        if cards is not None:
            for index, entry, box in cards:
                self.goose_card(surface, index, entry, box, index == cur and not end, goose)
            return
        count = max(1, len(players))
        gap = 16
        width = (1290 - gap * (count - 1)) / count
        for index, entry in enumerate(players):
            x, y, h = 590 + index * (width + gap), 846, 214
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            self.box(surface, (x, y, width, h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone, 6 if lit else 3, 20, 230)
            radius = 40 if count < 4 else 34
            self.face(surface, entry, (x + 18 + radius, y + 20 + radius), radius)
            left = x + 34 + 2 * radius
            self.say(surface, entry['name'], 34, WHITE, 'lm', (left, y + 20 + radius), maxw=width - (left - x) - 16)
            if entry.get('status'):
                self.pill(surface, (x + 16, y + h - 64, min(width * 0.58, 220), 46), entry['status'], (150, 60, 20), WHITE, 24, radius=12)
            self.say(surface, entry['square'], 66, WHITE, 'rm', (x + width - 20, y + h - 52))
            if index != cur:
                self.note_spot(entry['name'], 'score', (x + width - 50, y + h - 52))
            self.bar(surface, (x + 16, y + h - 14, width - 32, 8), entry['square'] / 63, zone)

    def player_card(self, surface, entry, box, lit, alive=True):
        '''
        The card of a player on a portrait page (cards_grid) : framed in his colour (filled with it
        for the one who plays), his avatar and his name at the top ; the y under them
        '''
        x, y, w, h = box
        zone = tuple(entry['color'][:3])
        self.box(surface, box, cmodern.ModernBoard.mix(PANEL, zone, 0.3) if lit else PANEL, zone if alive else DEAD, 7 if lit else 4, 24, 235)
        radius = min(58, h * 0.17)
        self.face(surface, entry, (x + 22 + radius, y + 20 + radius), radius)
        left = x + 44 + 2 * radius
        self.say(surface, entry['name'], 46, WHITE if alive else GREY, 'lm', (left, y + 20 + radius), maxw=w - (left - x) - 20)
        return y + 40 + 2 * radius

    def goose_card(self, surface, index, entry, box, lit, goose):
        ''' A player of the Game of Goose on a portrait page : his square in big, where he waits, his way to 63 '''
        x, y, w, h = box
        zone = tuple(entry['color'][:3])
        under = self.player_card(surface, entry, box, lit)
        middle = (under + y + h - 30) / 2
        self.say(surface, goose['square_label'], 34, GREY, 'lm', (x + 24, middle), maxw=w * 0.4)
        self.say(surface, entry['square'], 120, WHITE, 'rm', (x + w - 26, middle))
        if not lit:
            self.note_spot(entry['name'], 'score', (x + w - 70, middle))
        if entry.get('status'):
            self.pill(surface, (x + 20, middle + 34, min(w * 0.55, 260), 52), entry['status'], (150, 60, 20), WHITE, 28, radius=14)
        self.bar(surface, (x + 20, y + h - 26, w - 40, 12), entry['square'] / 63, zone)

    # ------------------------------------------------------------------ Hangman
    def plan_hangman(self):
        # (the hanged man beside his errors and the rules, the word and the letters under them)
        return self.plan_column(640)

    def layout_hangman(self, surface):
        hangman = self.data['hangman']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        # The hanged man in chalk on his board, his errors, the words found
        color = cmodern.ModernBoard.mix(tuple(current['color'][:3]), WHITE, 0.0)
        if not self.in_pieces:
            self.box(surface, (40, 100, 520, 960), PANEL, color, 5, 32)
        self.spot = {'panel': self.box_rect((40, 100, 520, 960)), 'center': (110, 160), 'radius': 46}
        self.face(surface, current, (110, 160), 46)
        self.say(surface, current['name'], 48, WHITE, 'lm', (172, 160), maxw=370)
        self.box(surface, (70, 230, 460, 400), (36, 44, 40), (90, 100, 92), 3, 18, 245)
        room = self.box_rect((90, 240, 420, 380))
        picture = self.dungeon_picture(hangman['drawing'], room.width, room.height)
        if picture is not None:
            surface.blit(picture, picture.get_rect(center=room.center))
        self.say(surface, hangman['attempts_label'], 30, GREY, 'lm', (70, 680))
        for k in range(hangman['max']):
            self.disc(surface, (300 + k * 40, 680), 14, fill=RED if k < hangman['attempts'] else None, outline=RED if k < hangman['attempts'] else GREY, width=3)
        self.say(surface, hangman['words_label'], 30, GREY, 'lm', (70, 740))
        self.say(surface, hangman['words'], 64, GOLD, 'rm', (530, 740))
        self.note_spot(current['name'], 'score', (480, 740))
        self.box(surface, (70, 790, 460, 250), PANEL, GOLD, 4, 20, 235)
        self.say(surface, self.display.lang.translate('end-of-game') if end else hangman['title'], 30, GOLD, 'mm', (300, 820), maxw=420)
        if not end:
            for index, text in enumerate(hangman['legend']):
                self.say(surface, text, 24, WHITE, 'lm', (92, 868 + index * 46), maxw=420)
        # The word : its letters found, the others to find
        word = hangman['word']
        size = min(140, (1250 - 14 * (len(word) - 1)) / max(1, len(word)))
        left = 1235 - (len(word) * size + (len(word) - 1) * 14) / 2
        for index, (letter, state) in enumerate(word):
            box = (left + index * (size + 14), 120, size, 170)
            if state == 'found':
                self.box(surface, box, (40, 150, 70), WHITE, 3, 18, 240)
                self.say(surface, letter, 110, WHITE, 'mm', (box[0] + size / 2, 205))
            else:
                self.box(surface, box, PANEL, GREY, 2, 18, 225)
                if letter:
                    self.say(surface, letter, 110, RED, 'mm', (box[0] + size / 2, 205))
                else:
                    pygame.draw.line(surface, WHITE, self.point(box[0] + 24, 262), self.point(box[0] + size - 24, 262), max(2, self.size(6)))
        # The letters of the target : a number each, found in green, missed in red
        letters = hangman['letters']
        per_row = 10
        tile_w, gap = (1290 - 9 * 14) / per_row, 14
        for index, (letter, number, state) in enumerate(letters):
            row, column = divmod(index, per_row)
            x, y = 590 + column * (tile_w + gap), 330 + row * 230
            fill, edge, ink = {'good': ((40, 150, 70), WHITE, WHITE), 'bad': ((150, 30, 30), (255, 120, 120), (255, 210, 210))}.get(state, (PANEL, (120, 120, 132), WHITE))
            self.box(surface, (x, y, tile_w, 210), fill, edge, 3, 18, 235)
            self.say(surface, letter, 92, ink, 'mm', (x + tile_w / 2, y + 82))
            self.pill(surface, (x + 18, y + 150, tile_w - 36, 46), number, (20, 20, 24), GOLD, 32, radius=12)
        # The players : they look for the same word together
        count = max(1, len(players))
        width = min(420, (1290 - 14 * (count - 1)) / count)
        for index, entry in enumerate(players):
            x, y = 590 + index * (width + 14), 820
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            self.box(surface, (x, y, width, 230), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone, 6 if lit else 3, 20, 225)
            radius = min(56, width * 0.18)
            self.face(surface, entry, (x + width / 2, y + 30 + radius), radius)
            self.say(surface, entry['name'], 34, WHITE, 'mm', (x + width / 2, y + 2 * radius + 66), maxw=width - 20)
        if count == 1:
            self.darts_row(surface, 1060, 880, current.get('darts'), color, w=170, h=110)

    # ------------------------------------------------------------------ Incendie
    # The building of the game : its part with the windows (pixels of its 1920 x 1080 pictures), its
    # 20 windows (x, y of each, 175 x 119), the colours of the fires (yellow, orange, red : 1, 2, 3 jets)
    INCENDIE_CROP = (468, 40, 1086, 970)
    INCENDIE_WINDOW = (175, 119)
    INCENDIE_COLORS = {1: (255, 220, 0), 2: (255, 140, 0), 3: (230, 30, 30)}
    INCENDIE_AREA = (600, 120, 840, 730)

    def plan_incendie(self):
        # (the firefighter who plays beside his role and his darts, the building under them at the same
        # scale across and down, the rules and the team beside it)
        return self.plan_beside(670, (570, 90, 900, 980), [((1470, 90, 420, 980), False)], width=760)

    def incendie_building(self, path, flame, windows, numbers, fires, width, height):
        '''
        The building with its fires behind its windows, the numbers on them (the fires in big), in
        width x height pixels at most ; None : its picture not found
        '''
        cache = self.__dict__.setdefault('incendie_cache', {})
        key = (path, tuple(sorted(fires.items())), int(width), int(height))
        made = cache.get(key)
        if made is not None:
            return made
        raws = self.__dict__.setdefault('incendie_raw', {})

        def raw(name):
            if name not in raws:
                try:
                    raws[name] = pygame.image.load(name).convert_alpha()
                except (pygame.error, FileNotFoundError, TypeError):
                    raws[name] = None
            return raws[name]
        building = raw(path)
        if building is None:
            return None
        cx, cy, cw, ch = self.INCENDIE_CROP
        k = min(width / cw, height / ch)
        made = pygame.Surface((max(1, int(cw * k)), max(1, int(ch * k))), pygame.SRCALPHA)
        texture = raw(flame)
        ww, wh = self.INCENDIE_WINDOW
        places = {}
        for index, (x, y) in enumerate(windows):
            rect = pygame.Rect(int((x - cx) * k), int((y - cy) * k), max(1, int(ww * k)), max(1, int(wh * k)))
            places[index] = rect
            if index in fires and texture is not None:
                made.blit(pygame.transform.smoothscale(texture, rect.size), rect)
                veil = pygame.Surface(rect.size, pygame.SRCALPHA)
                veil.fill(self.INCENDIE_COLORS.get(fires[index], (255, 220, 0)) + (120,))
                made.blit(veil, rect)
            else:
                made.fill((32, 44, 70, 255), rect)
        made.blit(pygame.transform.smoothscale(building.subsurface((cx, cy, cw, ch)), made.get_size()), (0, 0))
        # (the numbers : big and outlined on the fires, small and pale on the others)
        for index, number in numbers.items():
            rect = places.get(index)
            if rect is None:
                continue
            burning = index in fires
            font = self.display.get_font(max(8, int(rect.height * (0.72 if burning else 0.4))))
            if burning:
                shadow = font.render(str(number), True, (20, 10, 10))
                for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2), (-2, 2), (2, -2)):
                    made.blit(shadow, shadow.get_rect(center=(rect.centerx + dx * max(1, k * 1.5), rect.centery + dy * max(1, k * 1.5))))
            picture = font.render(str(number), True, WHITE if burning else (150, 165, 195))
            made.blit(picture, picture.get_rect(center=rect.center))
        if len(cache) > 12:
            cache.clear()
        cache[key] = made
        return made

    def incendie_flame(self, surface, box, level):
        ''' A small window on fire (the legend) '''
        self.box(surface, box, self.INCENDIE_COLORS.get(level, (255, 220, 0)), (40, 20, 20), 2, 8, 255)

    def layout_incendie(self, surface):
        fire = self.data['incendie']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        clip = surface.get_clip() if self.in_pieces else None
        seen = lambda rect: clip is None or clip.colliderect(rect)
        spots = {}
        # The one who plays : his firefighter (spraying, missing...), his role, his power, his darts, his points
        color = self.left_panel(surface, radius=70, top=100, height=960)
        room = self.box_rect((50, 330, 500, 350))
        picture = self.dungeon_picture(current['card'], room.width, room.height)
        if picture is not None:
            place = picture.get_rect(center=room.center)
            if seen(place):
                spots['hero'] = room
                # (what is under him, kept : each picture of an animation replaces this one, see incendie_frame)
                under = room.clip(clip if clip is not None else surface.get_rect())
                if under.width > 0 and under.height > 0:
                    spots['hero_under'] = (under, surface.subsurface(under).copy())
            surface.blit(picture, place)
        if current.get('power_on'):
            self.pill(surface, (70, 610, 190, 40), fire['power_label'], GOLD, BLACK_TEXT, 24, radius=12)
            over = self.box_rect((70, 610, 190, 40))
            if seen(over):
                spots['hero_over'] = over
        self.say(surface, current['role'], 44, GOLD, 'mm', (300, 705), maxw=470)
        for row, text in enumerate(current['power']):
            self.say(surface, text, 26, WHITE, 'mm', (300, 748 + row * 32), maxw=470)
        self.darts_row(surface, 70, 830, current.get('darts'), color, w=140, h=80)
        self.say(surface, fire['points_label'], 32, GREY, 'lm', (70, 990))
        self.say(surface, current['score'], 80, WHITE, 'rm', (530, 990))
        self.note_spot(current['name'], 'score', (470, 990))
        # The building : its fires behind the windows, its numbers ; how much of it stands, the fires
        self.box(surface, (580, 100, 880, 960), PANEL, (230, 90, 30), 4, 24, 200)
        area = self.box_rect(self.INCENDIE_AREA)
        made = self.incendie_building(fire['building'], fire['flame'], fire['windows'], fire['numbers'], fire['fires'], area.width, area.height)
        if made is not None:
            place = made.get_rect(midtop=area.midtop)
            surface.blit(made, place)
            if seen(place):
                spots['building'] = place
        ratio = fire['structure'] / max(1, fire['structure_max'])
        self.say(surface, fire['structure_label'], 32, GREY, 'lm', (610, 890))
        self.say(surface, f"{fire['structure']} / {fire['structure_max']}", 48, RED if ratio < 0.3 else WHITE, 'rm', (1430, 890))
        self.bar(surface, (610, 922, 820, 30), ratio, (40, 190, 70) if ratio >= 0.6 else (255, 140, 0) if ratio >= 0.3 else (215, 40, 40))
        if end or fire.get('result'):
            won = fire.get('won')
            self.pill(surface, (700, 975, 640, 64), fire['result'], (40, 150, 70) if won else (150, 30, 30), WHITE, 40, radius=16)
        else:
            self.say(surface, fire['fires_label'], 32, GREY, 'lm', (610, 1005))
            for index, level in enumerate((1, 2, 3)):
                x = 900 + index * 180
                self.incendie_flame(surface, (x, 980, 60, 50), level)
                self.say(surface, fire['counts'][level], 48, WHITE, 'lm', (x + 76, 1005))
        # The rules : the fires, what they bring, the water tower (bull)
        self.box(surface, (1480, 100, 400, 440), PANEL, GOLD, 3, 24, 215)
        self.say(surface, fire['legend_title'], 34, GOLD, 'mm', (1680, 135), maxw=370)
        for index, (icon, text) in enumerate(fire['legend']):
            y = 188 + index * 44
            if icon in (1, 2, 3):
                self.incendie_flame(surface, (1500, y - 17, 46, 34), icon)
            elif icon == 'out':
                self.disc(surface, (1523, y), 16, fill=(40, 190, 70))
            elif icon == 'bull':
                self.disc(surface, (1523, y), 17, fill=(30, 140, 230), outline=WHITE, width=2)
            elif icon == 'miss':
                self.disc(surface, (1523, y), 16, outline=GREY, width=3)
            else:
                self.bolt(surface, 1511, y - 21, (255, 140, 0))
            self.say(surface, text, 25, WHITE, 'lm', (1560, y), maxw=310)
        # The team : each firefighter, his role, his points ; the one who plays lit
        count = max(1, len(players))
        gap = 14
        height = min(200, (500 - gap * (count - 1)) / count)
        for index, entry in enumerate(players):
            x, y, w, h = 1480, 560 + index * (height + gap), 400, height
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            self.box(surface, (x, y, w, h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, GOLD if entry.get('power_on') else zone, 6 if lit else 3, 20, 225)
            radius = min(48, h * 0.32)
            self.face(surface, entry, (x + 18 + radius, y + h / 2), radius)
            left = x + 36 + 2 * radius
            self.say(surface, entry['name'], 32, WHITE, 'lm', (left, y + h * 0.32), maxw=w - (left - x) - 110)
            self.say(surface, entry['role'], 26, GOLD, 'lm', (left, y + h * 0.7), maxw=w - (left - x) - 110)
            self.say(surface, entry['score'], 54, WHITE, 'rm', (x + w - 18, y + h / 2))
            self.note_spot(entry['name'], 'score', (x + w - 50, y + h / 2))
        if spots or not self.in_pieces:
            kept = getattr(self, 'incendie_spots', None) if self.in_pieces else None
            if kept is not None and kept.get('draw') == id(self.data):
                kept.update({key: value for key, value in spots.items()})
            else:
                spots['draw'] = id(self.data)
                self.incendie_spots = spots
            self.incendie_spots['state'] = (fire['building'], fire['flame'], fire['windows'], fire['numbers'])

    def incendie_frame(self, hero=None, fires=None, wave=None):
        '''
        A picture of an animation : the firefighter who plays (a picture), the building with these
        fires, the wave of the water tower falling on it (picture, 0 to 1) ; the rectangles drawn
        '''
        spots = getattr(self, 'incendie_spots', None) or {}
        rects = []
        room = spots.get('hero')
        if hero and room is not None:
            under = spots.get('hero_under')
            if under is not None:
                # (on what was under the picture of the board, not on it : seen through his new one)
                zone, kept = under
                self.screen.blit(kept, zone)
                keep = self.screen.get_clip()
                self.screen.set_clip(zone)
                self.dungeon_put(self.screen, hero, room)
                over = spots.get('hero_over')
                if over is not None:
                    self.screen.blit(self.base, over, over)
                self.screen.set_clip(keep)
                rects.append(zone)
            else:
                self.screen.blit(self.base, room, room)
                self.dungeon_put(self.screen, hero, room)
                rects.append(room)
        place = spots.get('building')
        if place is not None and (fires is not None or wave is not None) and spots.get('state'):
            path, flame, windows, numbers = spots['state']
            made = self.incendie_building(path, flame, windows, numbers, fires or {}, place.width + 1, place.height + 1)
            self.screen.blit(self.base, place, place)
            if made is not None:
                self.screen.blit(made, place.topleft)
            if wave is not None:
                picture, progress = wave
                water = self.dungeon_picture(picture, place.width, place.height * 0.3)
                if water is not None:
                    keep = self.screen.get_clip()
                    self.screen.set_clip(place)
                    top = place.y - water.get_height() + progress * (place.height + water.get_height())
                    self.screen.blit(water, water.get_rect(midtop=(place.centerx, int(top))))
                    self.screen.set_clip(keep)
            rects.append(place)
        return rects

    # ------------------------------------------------------------------ Morpion
    MORPION_CELL, MORPION_GAP = 290, 15
    MORPION_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

    def plan_morpion(self):
        # (his avatar and his grids beside his darts and the rules, the grid and the players under them)
        return self.plan_column(700)

    def morpion_box(self, index):
        row, column = divmod(index, 3)
        step = self.MORPION_CELL + self.MORPION_GAP
        return (620 + column * step, 130 + row * step, self.MORPION_CELL, self.MORPION_CELL)

    def layout_morpion(self, surface):
        game = self.data['morpion']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        clip = surface.get_clip() if self.in_pieces else None
        seen = lambda rect: clip is None or clip.colliderect(rect)
        # The one who plays : his grids won, his darts, the numbers which would make his line
        color = self.left_panel(surface, radius=80, top=100)
        self.say(surface, game['grids_label'], 32, GREY, 'lm', (70, 425))
        self.say(surface, f"{current['grids']} / {game['goal']}", 64, GOLD, 'rm', (530, 425))
        self.note_spot(current['name'], 'score', (480, 425))
        self.darts_row(surface, 70, 475, current.get('darts'), color, w=140, h=86)
        aim = game['threats'].get(cur, [])
        if aim and not end:
            self.say(surface, game['aim_label'], 28, GREY, 'lm', (70, 625))
            for index, number in enumerate(aim[:4]):
                self.pill(surface, (260 + index * 70, 600, 60, 50), number, tuple(color[:3]), BLACK_TEXT if self.dark(color) else WHITE, 30, radius=12)
        self.box(surface, (70, 720, 460, 320), PANEL, GOLD, 4, 20, 235)
        self.say(surface, self.display.lang.translate('end-of-game') if end else game['title'], 30, GOLD, 'mm', (300, 750), maxw=420)
        if not end:
            for index, (icon, text) in enumerate(game['legend']):
                y = 795 + index * 42
                if icon in ('silver', 'gold'):
                    self.dungeon_put(surface, game[icon], self.box_rect((80, y - 17, 30, 34)))
                elif icon == 'bull':
                    self.disc(surface, (95, y), 13, fill=(40, 190, 70))
                elif icon == 'dbull':
                    self.disc(surface, (95, y), 13, fill=RED)
                else:
                    self.disc(surface, (95, y), 9, fill=GOLD)
                self.say(surface, text, 23, WHITE, 'lm', (118, y), maxw=400)
        # The grid : the numbers, the cases taken in the colour of their player (his shield on them),
        # the free case which would make a line framed in the colour of the one who would make it
        self.box(surface, (590, 100, 960, 960), PANEL, (90, 90, 104), 3, 26, 200)
        spots = {}
        threats = {}
        for owner, cases in game['threats'].items():
            for number in cases:
                if owner == cur or number not in threats:
                    threats[number] = owner
        for index, cell in enumerate(game['cells']):
            box = self.morpion_box(index)
            x, y, w, h = box
            owner = cell['owner']
            if seen(self.box_rect(box)):
                spots[index] = self.box_rect(box)
            if owner >= 0 and cell.get('taken', True):
                zone = tuple(players[owner]['color'][:3]) if owner < len(players) else GREY
                self.box(surface, box, cmodern.ModernBoard.mix(PANEL, zone, 0.8), WHITE, 3, 22, 245)
                ink = BLACK_TEXT if self.dark(cmodern.ModernBoard.mix(PANEL, zone, 0.8)) else WHITE
                if cell['number'] is not None:
                    self.say(surface, cell['number'], 150, ink, 'mm', (x + w / 2, y + h / 2 + 6))
                if owner < len(players):
                    self.face(surface, players[owner], (x + 46, y + 46), 34)
                shield = {2: game['silver'], 3: game['gold']}.get(cell['state'])
                if shield:
                    self.dungeon_put(surface, shield, self.box_rect((x + w - 96, y + h - 106, 84, 96)))
            else:
                ring = threats.get(cell['number'])
                edge = tuple(players[ring]['color'][:3]) if ring is not None and ring < len(players) else (120, 120, 132)
                self.box(surface, box, (34, 34, 42), edge, 8 if ring is not None else 2, 22, 235)
                self.say(surface, cell['number'], 150, WHITE, 'mm', (x + w / 2, y + h / 2 + (-14 if cell.get('counts') else 6)))
            counts = cell.get('counts')
            if counts and not cell.get('taken'):
                # (the variant : how many times each player hit it, 4 to take it)
                width = (w - 20 - 8 * (len(counts) - 1)) / len(counts)
                for k, count in enumerate(counts):
                    zone = tuple(players[k]['color'][:3])
                    self.pill(surface, (x + 10 + k * (width + 8), y + h - 62, width, 48), f'{min(count, 4)}/4',
                              zone if count else (50, 50, 58), BLACK_TEXT if count and self.dark(zone) else WHITE, 26, radius=12)
        # The players : their grids won, their cases
        count = max(1, len(players))
        gap = 14
        height = min(230, (960 - gap * (count - 1)) / count)
        for index, entry in enumerate(players):
            x, y, w, h = 1570, 100 + index * (height + gap), 310, height
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            self.box(surface, (x, y, w, h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone, 6 if lit else 3, 20, 225)
            radius = min(46, h * 0.22)
            self.face(surface, entry, (x + 20 + radius, y + 20 + radius), radius)
            self.say(surface, entry['name'], 32, WHITE, 'lm', (x + 34 + 2 * radius, y + 20 + radius), maxw=w - 54 - 2 * radius)
            self.say(surface, game['cells_label'].replace('{n}', str(entry['cells'])), 26, GREY, 'lm', (x + 20, y + h - 40), maxw=w - 130)
            self.say(surface, entry['grids'], 64, GOLD, 'rm', (x + w - 20, y + h - 46))
        if spots or not self.in_pieces:
            kept = getattr(self, 'morpion_spots', None) if self.in_pieces else None
            if kept is not None and kept.get('draw') == id(self.data):
                kept.update(spots)
            else:
                spots['draw'] = id(self.data)
                self.morpion_spots = spots

    def morpion_flash(self, index, color):
        ''' A case lit in a colour (None : as drawn) ; its rectangle '''
        rect = (getattr(self, 'morpion_spots', None) or {}).get(index)
        if rect is None:
            return None
        self.screen.blit(self.base, rect, rect)
        if color is not None:
            pygame.draw.rect(self.screen, tuple(color[:3]), rect, border_radius=self.size(22))
            pygame.draw.rect(self.screen, WHITE, rect, max(2, self.size(6)), border_radius=self.size(22))
        return rect

    def morpion_win(self, cases, color):
        ''' The line made : its cases framed, a line across them in the colour of the player ; the rectangles '''
        spots = getattr(self, 'morpion_spots', None) or {}
        rects = [spots[index] for index in cases if index in spots]
        if len(rects) != len(cases) or not rects:
            return rects
        for rect in rects:
            pygame.draw.rect(self.screen, WHITE, rect, max(3, self.size(10)), border_radius=self.size(22))
        start, end = rects[0].center, rects[-1].center
        pygame.draw.line(self.screen, (20, 20, 24), start, end, max(6, self.size(34)))
        pygame.draw.line(self.screen, tuple(color[:3]), start, end, max(4, self.size(24)))
        for point in (start, end):
            pygame.draw.circle(self.screen, tuple(color[:3]), point, max(3, self.size(18)))
        return [rects[0].union(rects[-1]).union(rects[1])]

    # ------------------------------------------------------------------ Othello
    OTHELLO_BOARD = (600, 110, 940, 940)
    OTHELLO_SIDES = {1: ((22, 22, 26), (90, 90, 100), WHITE), -1: ((240, 240, 236), (255, 255, 255), BLACK_TEXT)}

    def plan_othello(self):
        # (his avatar and his pieces beside his darts and the rules, the board under them at the same
        # scale across and down : square, the sides beside it)
        return self.plan_beside(660, (580, 90, 980, 980), [((1570, 100, 320, 960), False)])

    def othello_piece(self, surface, center, radius, side):
        ''' A piece : black (1) or white (-1), lit on its top '''
        fill, light, _ = self.OTHELLO_SIDES.get(side, self.OTHELLO_SIDES[1])
        self.disc(surface, (center[0] + radius * 0.08, center[1] + radius * 0.1), radius, fill=(10, 10, 12))
        self.disc(surface, center, radius, fill=fill)
        pygame.draw.circle(surface, light, self.point(center[0] - radius * 0.25, center[1] - radius * 0.25), max(1, self.size(radius * 0.35)))
        pygame.draw.circle(surface, fill, self.point(center[0] - radius * 0.12, center[1] - radius * 0.12), max(1, self.size(radius * 0.4)))

    def layout_othello(self, surface):
        game = self.data['othello']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        side = game['side_of'][cur]
        # The one who plays : his pieces, his darts, how many places he may play
        color = self.left_panel(surface, radius=80, top=100)
        self.othello_piece(surface, (110, 430), 40, side)
        self.say(surface, game['pieces_label'], 30, GREY, 'lm', (170, 430))
        self.say(surface, game['counts'][side], 72, WHITE, 'rm', (530, 430))
        self.darts_row(surface, 70, 490, current.get('darts'), color, w=140, h=86)
        if not end:
            self.say(surface, game['moves_text'], 30, (120, 230, 120), 'mm', (300, 620), maxw=460)
        self.box(surface, (70, 680, 460, 360), PANEL, GOLD, 4, 20, 235)
        self.say(surface, self.display.lang.translate('end-of-game') if end else game['title'], 30, GOLD, 'mm', (300, 712), maxw=420)
        if not end:
            for index, text in enumerate(game['legend']):
                self.disc(surface, (95, 768 + index * 66), 9, fill=GOLD)
                lines = text.split('|')
                for row, line in enumerate(lines):
                    self.say(surface, line, 24, WHITE, 'lm', (116, 768 + index * 66 + (row - (len(lines) - 1) / 2) * 28), maxw=400)
        # The board : the pieces, the places he may play with their number, the last piece put framed
        bx, by, bw, bh = self.OTHELLO_BOARD
        n = game['size']
        self.box(surface, (bx - 16, by - 16, bw + 32, bh + 32), (16, 70, 40), (10, 40, 22), 6, 22, 250)
        cell = bw / n
        for row in range(n):
            for column in range(n):
                x, y = bx + column * cell, by + row * cell
                pygame.draw.rect(surface, (24, 120, 64), self.box_rect((x + 3, y + 3, cell - 6, cell - 6)))
        if n == 8:
            # (the four marks of the board)
            for a, b in ((2, 2), (2, 6), (6, 2), (6, 6)):
                self.disc(surface, (bx + a * cell, by + b * cell), 7, fill=(10, 40, 22))
        moves = {(x, y): number for number, x, y in game['moves']}
        flipped = set(map(tuple, game.get('flipped') or []))
        last = tuple(game['last']) if game.get('last') else None
        mine = self.OTHELLO_SIDES.get(side)[0]
        for row in range(n):
            for column in range(n):
                cx, cy = bx + (column + 0.5) * cell, by + (row + 0.5) * cell
                value = game['grid'][row][column]
                if value in (1, -1):
                    self.othello_piece(surface, (cx, cy), cell * 0.4, value)
                    if (row, column) == last:
                        self.disc(surface, (cx, cy), cell * 0.46, outline=GOLD, width=5)
                    elif (row, column) in flipped:
                        self.disc(surface, (cx, cy), cell * 0.1, fill=GOLD)
                elif (row, column) in moves and not end:
                    self.disc(surface, (cx, cy), cell * 0.36, fill=cmodern.ModernBoard.mix((24, 120, 64), mine, 0.35), outline=(200, 255, 200), width=3)
                    self.say(surface, moves[(row, column)], cell * 0.48, WHITE if side == 1 else BLACK_TEXT, 'mm', (cx, cy + 2))
        # The sides : black and white, their players, their pieces
        total = max(1, game['counts'][1] + game['counts'][-1])
        for index, value in enumerate((1, -1)):
            x, y, w, h = 1580, 110 + index * 480, 300, 460
            members = [k for k, s in enumerate(game['side_of']) if s == value]
            lit = side == value and not end
            zone = tuple(players[members[0]]['color'][:3]) if members else GREY
            self.box(surface, (x, y, w, h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone, 6 if lit else 3, 22, 225)
            self.othello_piece(surface, (x + w / 2, y + 90), 62, value)
            self.say(surface, game['counts'][value], 64, BLACK_TEXT if value == -1 else WHITE, 'mm', (x + w / 2, y + 92))
            for k, member in enumerate(members):
                entry = players[member]
                yy = y + 205 + k * 82
                self.face(surface, entry, (x + 52, yy), 32)
                self.say(surface, entry['name'], 30, WHITE if member == cur and not end else GREY, 'lm', (x + 96, yy), maxw=w - 110)
            self.bar(surface, (x + 24, y + h - 60, w - 48, 24), game['counts'][value] / total, (200, 200, 200) if value == -1 else (70, 70, 80))
            if end and game.get('winner_side') == value:
                self.pill(surface, (x + 40, y + h - 120, w - 80, 46), game['winner_label'], GOLD, BLACK_TEXT, 28, radius=14)

    # ------------------------------------------------------------------ Puissance 4
    P4_CELL = 128
    P4_BOARD = (622, 236, 896, 768)

    def plan_puissance4(self):
        # (his avatar and his fours beside his darts and the rules, the board and the teams under them)
        return self.plan_column(660)

    def p4_center(self, row, column):
        bx, by, _, _ = self.P4_BOARD
        return bx + (column + 0.5) * self.P4_CELL, by + (row + 0.5) * self.P4_CELL

    def p4_piece(self, surface, center, radius, color):
        ''' A piece in the colour of its team, its ring a little darker '''
        color = tuple(color[:3])
        self.disc(surface, center, radius, fill=cmodern.ModernBoard.mix(color, (0, 0, 0), 0.35))
        self.disc(surface, center, radius * 0.78, fill=color)
        self.disc(surface, center, radius * 0.5, outline=cmodern.ModernBoard.mix(color, (0, 0, 0), 0.25), width=4)

    def layout_puissance4(self, surface):
        game = self.data['puissance4']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        side = game['side_of'][cur]
        colors = game['colors']
        clip = surface.get_clip() if self.in_pieces else None
        # The one who plays : his team's fours, his darts, the pieces he may still put
        color = self.left_panel(surface, radius=80, top=100)
        self.p4_piece(surface, (110, 430), 40, colors[side])
        self.say(surface, game['fours_label'], 30, GREY, 'lm', (170, 430))
        self.say(surface, f"{game['scores'][side]} / {game['goal']}", 64, GOLD, 'rm', (530, 430))
        self.note_spot(current['name'], 'score', (480, 430))
        self.darts_row(surface, 70, 490, current.get('darts'), color, w=140, h=86)
        if not end:
            self.say(surface, game['pieces_text'], 30, WHITE, 'mm', (300, 620), maxw=460)
        self.box(surface, (70, 680, 460, 360), PANEL, GOLD, 4, 20, 235)
        self.say(surface, self.display.lang.translate('end-of-game') if end else game['title'], 30, GOLD, 'mm', (300, 712), maxw=420)
        if not end:
            for index, text in enumerate(game['legend']):
                self.disc(surface, (95, 768 + index * 66), 9, fill=GOLD)
                lines = text.split('|')
                for row, line in enumerate(lines):
                    self.say(surface, line, 24, WHITE, 'lm', (116, 768 + index * 66 + (row - (len(lines) - 1) / 2) * 28), maxw=400)
        # The board : the number of each column above it (the bull in the middle), the pieces
        bx, by, bw, bh = self.P4_BOARD
        cell = self.P4_CELL
        for column, (number, full) in enumerate(game['columns']):
            x = bx + column * cell + 10
            if full or end:
                self.pill(surface, (x, 120, cell - 20, 84), number, (50, 50, 58), (120, 120, 132), 52, radius=16)
            else:
                mine = tuple(colors[side][:3])
                self.pill(surface, (x, 120, cell - 20, 84), number, mine, BLACK_TEXT if self.dark(mine) else WHITE, 52, radius=16)
            pygame.draw.polygon(surface, GREY if full or end else tuple(colors[side][:3]),
                                [self.point(x + cell / 2 - 26, 212), self.point(x + cell / 2 + 6, 212), self.point(x + cell / 2 - 10, 228)])
        self.box(surface, (bx - 18, by - 14, bw + 36, bh + 32), (20, 60, 170), (10, 30, 100), 6, 26, 250)
        rect = self.box_rect((bx, by, bw, bh))
        if clip is None or clip.colliderect(rect):
            self.p4_spot = {'board': rect, 'draw': id(self.data)}
        win = set(map(tuple, game.get('line') or []))
        for row in range(6):
            for column in range(7):
                center = self.p4_center(row, column)
                value = game['grid'][row][column]
                if value in (1, -1):
                    self.p4_piece(surface, center, cell * 0.42, colors[value])
                    if (row, column) in win:
                        self.disc(surface, center, cell * 0.46, outline=WHITE, width=6)
                else:
                    self.disc(surface, center, cell * 0.42, fill=(14, 14, 20))
        # The teams : their piece, their fours, their players
        for index, value in enumerate((1, -1)):
            x, y, w, h = 1580, 110 + index * 480, 300, 460
            members = [k for k, s in enumerate(game['side_of']) if s == value]
            lit = side == value and not end
            zone = tuple(colors[value][:3])
            self.box(surface, (x, y, w, h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone, 6 if lit else 3, 22, 225)
            self.p4_piece(surface, (x + 80, y + 80), 50, colors[value])
            self.say(surface, game['scores'][value], 90, GOLD, 'rm', (x + w - 30, y + 84))
            for k, member in enumerate(members):
                entry = players[member]
                yy = y + 200 + k * 82
                self.face(surface, entry, (x + 52, yy), 32)
                self.say(surface, entry['name'], 30, WHITE if member == cur and not end else GREY, 'lm', (x + 96, yy), maxw=w - 160)
                self.say(surface, entry['score'], 34, WHITE, 'rm', (x + w - 24, yy))
            if end and game.get('winner_side') == value:
                self.pill(surface, (x + 40, y + h - 80, w - 80, 50), game['winner_label'], GOLD, BLACK_TEXT, 30, radius=14)

    def p4_frame(self, column, row, progress, color):
        ''' A piece falling in its column (progress 0 : above the board, 1 : at its row) ; the rectangle drawn '''
        spot = getattr(self, 'p4_spot', None)
        if not spot:
            return None
        board = spot['board']
        width = board.width / 7
        rect = pygame.Rect(int(board.x + column * width), board.y, int(width) + 1, board.height)
        self.screen.blit(self.base, rect, rect)
        cy = board.y + (row + 0.5) * width * progress - (1 - progress) * width * 0.5
        center = (rect.centerx, int(cy))
        radius = int(width * 0.42)
        dark = cmodern.ModernBoard.mix(tuple(color[:3]), (0, 0, 0), 0.35)
        keep = self.screen.get_clip()
        self.screen.set_clip(rect)
        pygame.draw.circle(self.screen, dark, center, radius)
        pygame.draw.circle(self.screen, tuple(color[:3]), center, int(radius * 0.78))
        self.screen.set_clip(keep)
        return rect

    # ------------------------------------------------------------------ Pursuit
    PURSUIT_TRACK = (590, 100, 1290, 726)

    def plan_pursuit(self):
        # (his avatar and what he aims beside the rules, the track under them at the same scale across
        # and down : the karts on their squares, the players on their cards)
        return self.plan_under_cards(700, (580, 90, 1310, 746))

    def pursuit_way(self, path, side):
        '''
        The sign of the way of the race in a square of side pixels, its proportions kept : its drawing
        only (pursuit_cw / ccw have an empty band on their right, for the classic display) ; None : not found
        '''
        cache = self.__dict__.setdefault('pursuit_way_cache', {})
        key = (path, int(side))
        if key not in cache:
            try:
                image = pygame.image.load(path).convert_alpha()
            except (pygame.error, FileNotFoundError, TypeError):
                return None
            drawn = image.get_bounding_rect(min_alpha=20)
            if drawn.width and drawn.height:
                image = image.subsurface(drawn)
            scale = side / max(image.get_width(), image.get_height())
            size = (max(1, int(image.get_width() * scale)), max(1, int(image.get_height() * scale)))
            cache[key] = cmodern.ModernBoard.fast(pygame.transform.smoothscale(image, size))
        return cache[key]

    def layout_pursuit(self, surface):
        game = self.data['pursuit']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        # The one who plays : the number he must hit, his darts, the one he chases, the one behind him
        color = self.left_panel(surface, radius=80, top=100)
        if current.get('alive') and not end:
            self.say(surface, game['aim_label'], 34, GREY, 'lm', (70, 425))
            zone = tuple(color[:3])
            self.pill(surface, (330, 385, 200, 84), current['target'], zone, BLACK_TEXT if self.dark(zone) else WHITE, 60, radius=18)
        self.darts_row(surface, 70, 495, current.get('darts'), color, w=140, h=86)
        for row, text in enumerate(current.get('chase') or []):
            self.say(surface, text, 28, WHITE if row == 0 else GREY, 'mm', (300, 625 + row * 40), maxw=470)
        self.box(surface, (70, 720, 460, 320), PANEL, GOLD, 4, 20, 235)
        self.say(surface, self.display.lang.translate('end-of-game') if end else game['title'], 30, GOLD, 'mm', (300, 752), maxw=420)
        if not end:
            for index, text in enumerate(game['legend']):
                self.disc(surface, (95, 802 + index * 46), 9, fill=GOLD)
                self.say(surface, text, 24, WHITE, 'lm', (116, 802 + index * 46), maxw=400)
        # The track : the number each one must hit ringed in his colour, the karts, the way of the race
        tx, ty, tw, th = self.PURSUIT_TRACK
        k = tw / 1920
        self.box(surface, (tx - 6, ty - 6, tw + 12, th + 12), PANEL, tuple(color[:3]), 6, 18, 255)
        room = self.box_rect((tx, ty, tw, th))
        picture = self.dungeon_picture(game['track'], room.width, room.height)
        if picture is not None:
            surface.blit(picture, picture.get_rect(center=room.center))
        for index, entry in enumerate(players):
            if not entry.get('alive') or entry.get('ring') is None:
                continue
            x, y = entry['ring']
            zone = tuple(entry['color'][:3])
            self.disc(surface, (tx + x * k, ty + y * k), 46 if index == cur else 38, outline=zone, width=9 if index == cur else 6)
        for index in sorted(range(len(players)), key=lambda i: i == cur):
            entry = players[index]
            if not entry.get('alive') or entry.get('spot') is None:
                continue
            x, y = entry['spot']
            w, h = 231 * k * (1.25 if index == cur else 1.0), 145 * k * (1.25 if index == cur else 1.0)
            cx, cy = tx + x * k, ty + y * k
            self.disc(surface, (cx, cy + h * 0.32), w * 0.36, fill=tuple(entry['color'][:3]))
            self.dungeon_put(surface, entry['kart'], self.box_rect((cx - w / 2, cy - h / 2, w, h)))
        sign = (tx + tw - 70, ty + th - 70)
        self.disc(surface, sign, 54, fill=(20, 20, 24), outline=WHITE, width=3)
        picture = self.pursuit_way(game['way'], self.size(78))
        if picture is not None:
            surface.blit(picture, picture.get_rect(center=self.point(*sign)))
        # The players : their kart, the number they must hit or out, the gap to the one ahead
        cards = self.cards_grid()
        if cards is not None:
            for index, entry, (x, y, w, h) in cards:
                alive = entry.get('alive')
                zone = tuple(entry['color'][:3])
                under = self.player_card(surface, entry, (x, y, w, h), index == cur and not end, alive)
                room = y + h - 18 - under
                kart_h = min(room, 150)
                self.dungeon_put(surface, entry['kart'], self.box_rect((x + 20, under + (room - kart_h) / 2, kart_h * 1.6, kart_h)))
                if alive:
                    self.pill(surface, (x + w - 170, under + (room - 110) / 2, 150, 110), entry['target'], zone, BLACK_TEXT if self.dark(zone) else WHITE, 76, radius=20)
                else:
                    self.pill(surface, (x + w - 210, under + (room - 70) / 2, 190, 70), game['out_label'], (150, 30, 30), WHITE, 36, radius=16)
            return
        count = max(1, len(players))
        gap = 14
        width = (1290 - gap * (count - 1)) / count
        for index, entry in enumerate(players):
            x, y, w, h = 590 + index * (width + gap), 846, width, 214
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            fill = cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL
            self.box(surface, (x, y, w, h), fill, zone if entry.get('alive') else DEAD, 6 if lit else 3, 20, 225)
            self.face(surface, entry, (x + 52, y + 50), 34)
            self.say(surface, entry['name'], 32, WHITE if entry.get('alive') else GREY, 'lm', (x + 96, y + 50), maxw=w - 110)
            self.dungeon_put(surface, entry['kart'], self.box_rect((x + 14, y + 96, min(170, w * 0.45), 104)))
            if entry.get('alive'):
                self.pill(surface, (x + w - 118, y + 112, 100, 70), entry['target'], zone, BLACK_TEXT if self.dark(zone) else WHITE, 46, radius=16)
            else:
                self.pill(surface, (x + w - 158, y + 120, 140, 56), game['out_label'], (150, 30, 30), WHITE, 28, radius=14)

    # ------------------------------------------------------------------ Risk
    # (the same map as Conquer : its territories, their shields, the block of the bull)
    RISK_BULL = (236, 236, 240)

    def plan_risk(self):
        # (cut under his darts)
        return self.plan_conquer(640)

    def layout_risk(self, surface):
        risk = self.data['risk']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        colors = {index: tuple(entry['color'][:3]) for index, entry in enumerate(players)}
        # The one who plays : his territories, his points, his darts, the rules
        color = self.left_panel(surface, radius=90, top=100)
        self.conquer_icon(surface, (110, 450), 30, tuple(color[:3]))
        self.say(surface, current['cells'], 72, WHITE, 'lm', (156, 450))
        self.say(surface, risk['points_label'], 30, GREY, 'rm', (400, 450))
        self.say(surface, current['score'], 72, GOLD, 'rm', (530, 450))
        self.note_spot(current['name'], 'score', (480, 450))
        self.darts_row(surface, 70, 530, current.get('darts'), color, w=140, h=86)
        self.box(surface, (70, 660, 460, 380), PANEL, GOLD, 4, 20, 235)
        self.say(surface, self.display.lang.translate('end-of-game') if end else risk['title'], 30, GOLD, 'mm', (300, 692), maxw=420)
        if not end:
            enemy = next((colors[index] for index in colors if index != cur), RED)
            for index, (icon, text) in enumerate(risk['legend']):
                y = 742 + index * 58
                if icon == 'bull':
                    self.conquer_icon(surface, (100, y), 17, self.RISK_BULL)
                elif icon == 'shield':
                    self.conquer_shields(surface, (100, y), 1)
                else:
                    self.conquer_icon(surface, (100, y), 17, {'free': self.CONQUER_FREE, 'own': tuple(color[:3])}.get(icon, enemy))
                lines = text.split('|')
                for row, line in enumerate(lines):
                    self.say(surface, line, 23, WHITE, 'lm', (128, y + (row - (len(lines) - 1) / 2) * 26), maxw=392)
        # The map : the territories in the colour of their owner (grey : neutral), their shields
        cells = {}
        centers = self.conquer_centers()
        for index in [20] + list(range(20)):
            cell = risk['cells'][index]
            fill = self.RISK_BULL if index == 20 else colors.get(cell['owner'], self.CONQUER_FREE)
            self.conquer_cell(surface, index, cell, fill)
            if not self.in_pieces or surface.get_clip().collidepoint(self.point(*centers[index])):
                cells[index] = cell
        if cells or not self.in_pieces:
            self.conquer_cells = cells
            self.conquer_scale = (self.ox, self.oy, self.sx, self.sy, self.s)
        # The players : their territories, their points ; out when they have none left
        count = max(1, len(players))
        x, w = 1570, 320
        tile_h = min(230, (940 - 14 * (count - 1)) / count)
        top = 110 + (940 - (tile_h * count + 14 * (count - 1))) / 2
        for index, entry in enumerate(players):
            y = top + index * (tile_h + 14)
            zone = colors[index]
            lit = index == cur and not end
            self.box(surface, (x, y, w, tile_h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone if entry.get('alive') else DEAD, 6 if lit else 3, 20, 230)
            radius = min(40, tile_h * 0.2)
            self.face(surface, entry, (x + 18 + radius, y + 22 + radius), radius)
            left = x + 34 + 2 * radius
            self.say(surface, entry['name'], 32, WHITE if entry.get('alive') else GREY, 'lm', (left, y + 22 + radius), maxw=w - (left - x) - 14)
            row = y + tile_h - 40
            if entry.get('alive'):
                self.conquer_icon(surface, (x + 36, row), 18, zone)
                self.say(surface, entry['cells'], 40, WHITE, 'lm', (x + 64, row))
            else:
                self.pill(surface, (x + 16, row - 22, 130, 44), risk['out_label'], (150, 30, 30), WHITE, 26, radius=12)
            self.say(surface, entry['score'], 52, GOLD, 'rm', (x + w - 20, row - 4))
            if index != cur:
                self.note_spot(entry['name'], 'score', (x + w - 60, row))

    # ------------------------------------------------------------------ Switch
    SWITCH_CENTER, SWITCH_RADIUS = (1035, 585), 380
    SWITCH_ON = (40, 200, 90)

    def plan_switch(self):
        # (his avatar and his switches lit beside the rules, his ring and the players under them)
        return self.plan_column(660)

    def switch_toggle(self, surface, box, label, on, changed=False, size=40):
        ''' A switch : lit green with its value, or dark ; framed in gold when the dart changed it '''
        x, y, w, h = box
        if on:
            self.box(surface, (x - 4, y - 4, w + 8, h + 8), cmodern.ModernBoard.mix(self.SWITCH_ON, (255, 255, 255), 0.25), None, 0, 18, 110)
        self.box(surface, box, self.SWITCH_ON if on else (34, 34, 42), GOLD if changed else (WHITE if on else (90, 90, 104)), 5 if changed else 2, 14, 245)
        self.say(surface, label, size, WHITE if on else (150, 150, 162), 'mm', (x + w / 2, y + h / 2 + 2), maxw=w - 8)

    def layout_switch(self, surface):
        game = self.data['switch']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        # The one who plays : his points, his switches lit, his darts, the rules
        color = self.left_panel(surface, radius=80, top=100)
        self.say(surface, game['lit_label'], 30, GREY, 'lm', (70, 425))
        self.say(surface, f"{current['lit']} / {game['total']}", 64, (120, 230, 140), 'rm', (530, 425))
        self.darts_row(surface, 70, 490, current.get('darts'), color, w=140, h=86)
        self.say(surface, game['points_label'], 30, GREY, 'lm', (70, 625))
        self.say(surface, current['score'], 64, GOLD, 'rm', (530, 625))
        self.note_spot(current['name'], 'score', (480, 625))
        self.box(surface, (70, 690, 460, 350), PANEL, GOLD, 4, 20, 235)
        self.say(surface, self.display.lang.translate('end-of-game') if end else game['title'], 30, GOLD, 'mm', (300, 720), maxw=420)
        if not end:
            for index, text in enumerate(game['legend']):
                self.disc(surface, (95, 770 + index * 46), 9, fill=GOLD)
                self.say(surface, text, 24, WHITE, 'lm', (116, 770 + index * 46), maxw=400)
        # His ring : the switches in the order of the target (20 at the top), the bulls in the middle
        self.box(surface, (590, 100, 890, 960), PANEL, tuple(color[:3]), 4, 26, 240)
        cx, cy = self.SWITCH_CENTER
        changed = set(game.get('changed') or [])
        switches = current['switches']
        for index, (label, on) in enumerate(switches[:20]):
            angle = math.radians((index + 1) * 18)
            x, y = cx + self.SWITCH_RADIUS * math.sin(angle), cy - self.SWITCH_RADIUS * math.cos(angle)
            self.switch_toggle(surface, (x - 50, y - 35, 100, 70), label, on, label in changed)
        self.disc(surface, (cx, cy), 250, outline=(70, 70, 82), width=2)
        for k, (label, on) in enumerate(switches[20:22]):
            self.switch_toggle(surface, (cx - 130 + k * 140, cy - 10, 120, 84), label, on, label in changed, 36)
        self.say(surface, current['name'], 40, WHITE, 'mm', (cx, cy - 120), maxw=360)
        self.say(surface, game['bulls_label'], 26, GREY, 'mm', (cx, cy - 50), maxw=360)
        # The players : their points, their 22 switches in small
        count = max(1, len(players))
        gap = 14
        height = min(230, (960 - gap * (count - 1)) / count)
        for index, entry in enumerate(players):
            x, y, w, h = 1500, 100 + index * (height + gap), 380, height
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            self.box(surface, (x, y, w, h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone, 6 if lit else 3, 20, 225)
            radius = min(36, h * 0.18)
            self.face(surface, entry, (x + 18 + radius, y + 16 + radius), radius)
            self.say(surface, entry['name'], 30, WHITE, 'lm', (x + 30 + 2 * radius, y + 16 + radius), maxw=w - 150 - 2 * radius)
            self.say(surface, entry['score'], 48, GOLD, 'rm', (x + w - 18, y + 16 + radius))
            cell, step = 28, 31
            for k, (_, on) in enumerate(entry['switches']):
                row, column = divmod(k, 11)
                bx, by = x + 20 + column * step, y + h - 70 + row * 30
                self.box(surface, (bx, by, cell, 24), self.SWITCH_ON if on else (50, 50, 60), None, 0, 6, 245)

    # ------------------------------------------------------------------ Tower
    # The picture of a tower (507 x 1978) : its floors 105 high from its bottom, the knight two floors high
    TOWER_SIZE = (507, 1978)
    TOWER_STEP = 105

    def plan_tower(self):
        return self.plan_column(690)

    def tower_quest(self, surface, icon, center, size, done):
        ''' The picture of a quest, a green tick on it when it is done (dim : not yet) '''
        rect = self.box_rect((center[0] - size / 2, center[1] - size / 2, size, size))
        picture = self.dungeon_picture(icon, rect.width, rect.height)
        if picture is not None:
            if not done:
                picture = self.faded(picture, 120)
            surface.blit(picture, picture.get_rect(center=rect.center))
        if done:
            x, y = center[0] + size * 0.32, center[1] + size * 0.32
            r = size * 0.24
            self.disc(surface, (x, y), r, fill=GREEN, outline=WHITE, width=2)
            pygame.draw.lines(surface, WHITE, False, [self.point(x - r * 0.5, y), self.point(x - r * 0.1, y + r * 0.4),
                                                       self.point(x + r * 0.55, y - r * 0.45)], max(2, self.size(r * 0.22)))

    def layout_tower(self, surface):
        tower = self.data['tower']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        floors = tower['floors']
        current = players[cur]
        icons = tower['icons']
        # The one who plays : his number, his floor, his darts, his quests
        color = self.left_panel(surface, radius=90, top=100)
        for x, label in ((180, tower['home_label']), (420, tower['floor_label'])):
            self.say(surface, label, 32, GREY, 'mm', (x, 435), maxw=220)
        self.pill(surface, (100, 465, 160, 100), current['home'], color, BLACK_TEXT if self.dark(color) else WHITE, 76, radius=20)
        self.say(surface, f"{current['floor']} / {floors}", 76, WHITE, 'mm', (420, 515), maxw=220)
        self.note_spot(current['name'], 'score', (420, 515))
        self.darts_row(surface, 70, 595, current.get('darts'), color, w=140, h=80)
        self.box(surface, (70, 700, 460, 345), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 712, GOLD)
        self.say(surface, self.display.lang.translate('end-of-game') if end else tower['title'], 30, GOLD, 'lm', (124, 733), maxw=390)
        for index, (key, text) in enumerate(current['quests']):
            y = 805 + index * 72
            done = current['done'][key]
            self.tower_quest(surface, icons[key], (115, y), 62, done)
            self.say(surface, text, 27, (150, 230, 160) if done else WHITE, 'lm', (160, y), maxw=360)
        self.say(surface, tower['bulls'], 22, GREY, 'mm', (300, 1020), maxw=440)
        # The towers side by side : the knight of each player at his floor, the floor of his diadem
        count = max(1, len(players))
        gap = 16 if count > 4 else 20
        width = (1290 - gap * (count - 1)) / count
        tw, th = self.TOWER_SIZE
        for index, entry in enumerate(players):
            x = 590 + index * (width + gap)
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            fill = cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL
            self.box(surface, (x, 110, width, 940), fill, zone, 6 if lit else 3, 24, 225)
            # (the tower standing on the bottom of its room, its proportions kept)
            scale = min((width - 30) / tw, 680 / th)
            pw, ph = tw * scale, th * scale
            left, top = x + (width - pw) / 2, 130 + 680 - ph
            self.dungeon_put(surface, entry['tower'], self.box_rect((left, top, pw, ph)))
            step = self.TOWER_STEP * scale
            bottom = top + ph
            kh = step * 2
            kw = kh * 137 / 192
            if not entry['done']['crown']:
                # (his diadem at its floor : a double or a triple there)
                cy = bottom - entry['crownfloor'] * step
                self.dungeon_put(surface, icons['marker'], self.box_rect((left + pw / 2 - kw * 0.1, cy - kw * 0.3, kw * 1.8, kw * 0.6)))
            ky = bottom - min(entry['floor'], floors) * step - kh
            self.dungeon_put(surface, entry['knight'], self.box_rect((left + pw / 2 - kw, ky, kw, kh)))
            # (his floor beside his knight, in his colour)
            label_w = min(70, width * 0.36)
            ly = max(130, min(bottom - 40, ky + kh / 2 - 22))
            self.pill(surface, (min(x + width - label_w - 6, left + pw / 2 + kw * 0.15), ly, label_w, 44), entry['floor'], zone,
                      BLACK_TEXT if self.dark(zone) else WHITE, 32, radius=12)
            if lit and not end:
                # (his number on his tower, as in the game)
                self.pill(surface, (x + width / 2 - 55, 140, 110, 74), entry['home'], GOLD, BLACK_TEXT, 54, radius=16)
            radius = 34 if count > 3 else 40
            if width >= 230:
                self.face(surface, entry, (x + 18 + radius, 860), radius)
                name_x = x + 32 + 2 * radius
                self.say(surface, entry['name'], 32, WHITE, 'lm', (name_x, 860), maxw=width - (name_x - x) - 14)
            else:
                self.face(surface, entry, (x + width / 2, 845), radius)
                self.say(surface, entry['name'], 28, WHITE, 'mm', (x + width / 2, 845 + radius + 24), maxw=width - 16)
            size = min(58, (width - 40) / 3.3)
            for k, key in enumerate(('flowers', 'dragon', 'crown')):
                self.tower_quest(surface, icons[key], (x + width / 2 + (k - 1) * (size + 10), 950), size, entry['done'][key])
            self.say(surface, f"{entry['floor']} / {floors}", 34, WHITE, 'mm', (x + width / 2, 1006))
            if index != cur:
                self.note_spot(entry['name'], 'score', (x + width / 2, 1006))
            self.bar(surface, (x + 20, 1030, width - 40, 10), entry['floor'] / max(1, floors), zone)

    # ------------------------------------------------------------------ Voleur
    def plan_voleur(self):
        # (his target under the column at the same scale across and down : round ; beside it the target
        # of the one he robs, round too, and the players)
        return self.plan_beside(660, (570, 90, 900, 980), [((1470, 90, 420, 480), True), ((1470, 570, 420, 490), False)],
                                width=760)

    def voleur_colors(self, lit, color):
        ''' The parts of a target still lit (S20, T5... and the bull) in color, for robin_board '''
        return {part: color for part in lit if not part.endswith('B')}

    def voleur_icon(self, surface, icon, center, color):
        if icon == 'off':
            self.disc(surface, center, 15, fill=self.ROBIN_EMPTY[1], outline=GREY, width=2)
        elif icon == 'bull':
            self.disc(surface, center, 16, fill=(0, 150, 60))
            self.disc(surface, center, 7, fill=RED)
        else:
            self.disc(surface, center, 15, fill={'own': color}.get(icon, GOLD))

    def layout_voleur(self, surface):
        voleur = self.data['voleur']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        victim = players[voleur['victim']]
        # The one who plays : his points, his darts, the rules
        color = self.left_panel(surface, radius=90, top=100)
        self.say(surface, voleur['score_label'], 32, GREY, 'mm', (300, 435), maxw=460)
        self.say(surface, current['score'], 96, WHITE, 'mm', (300, 510), maxw=440)
        self.note_spot(current['name'], 'score', (300, 510))
        self.darts_row(surface, 70, 590, current.get('darts'), color, w=140, h=80)
        self.box(surface, (70, 700, 460, 345), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 712, GOLD)
        self.say(surface, self.display.lang.translate('end-of-game') if end else voleur['title'], 30, GOLD, 'lm', (124, 733), maxw=390)
        if not end:
            for index, (icon, text) in enumerate(voleur['legend']):
                y = 800 + index * 62
                self.voleur_icon(surface, icon, (106, y), color)
                self.say(surface, text, 26, WHITE, 'lm', (134, y), maxw=386)
        # His target : the parts still lit for him in his colour (they score), the others put out
        victim_color = tuple(victim['color'][:3])
        self.box(surface, (1480, 100, 400, 460), PANEL, victim_color, 3, 24, 225)
        self.face(surface, victim, (1520, 145), 28)
        self.say(surface, voleur['victim_label'], 30, WHITE, 'lm', (1560, 145), maxw=300)
        stolen = {part: GOLD for part in voleur['stolen']}
        colors = self.voleur_colors(victim['lit'], victim_color)
        colors.update(stolen)
        self.robin_board(surface, (1680, 335), 136, colors, [victim_color], number_size=20)
        self.say(surface, voleur['stolen_label'], 26, GOLD if stolen else GREY, 'mm', (1680, 534), maxw=380)
        self.box(surface, (580, 100, 880, 960))
        self.robin_board(surface, (1020, 560), 370, self.voleur_colors(current['lit'], color), [color], number_size=36)
        self.say(surface, voleur['lit_label'], 30, GREY, 'mm', (1020, 1022), maxw=840)
        # The players : their points, the parts still lit (the one who is robbed edged in gold)
        count = max(1, len(players))
        columns = 1 if count <= 5 else 2
        rows = -(-count // columns)
        gap = 10
        tile_w = (400 - gap * (columns - 1)) / columns
        tile_h = min(110, (480 - gap * (rows - 1)) / rows)
        for index, entry in enumerate(players):
            row, column = divmod(index, columns)
            x, y = 1480 + column * (tile_w + gap), 580 + row * (tile_h + gap)
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            border = GOLD if index == voleur['victim'] and not end else zone
            self.box(surface, (x, y, tile_w, tile_h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, border,
                     6 if lit or border == GOLD else 3, 18, 230)
            if columns == 1:
                radius = min(32, tile_h * 0.3)
                self.face(surface, entry, (x + 12 + radius, y + tile_h / 2), radius)
                left = x + 24 + 2 * radius
                self.say(surface, entry['name'], 30, WHITE, 'lm', (left, y + tile_h * 0.32), maxw=tile_w - (left - x) - 80)
                self.say(surface, entry['lit_count'], 24, GREY, 'lm', (left, y + tile_h * 0.72), maxw=tile_w - (left - x) - 80)
                self.say(surface, entry['score'], 48, WHITE, 'rm', (x + tile_w - 14, y + tile_h / 2), maxw=90)
                spot = (x + tile_w - 50, y + tile_h / 2)
            else:
                # (two columns, narrow : the name across the card over his avatar's row, under it the parts
                # still lit in a gauge with their number, and his points)
                radius = min(24, tile_h * 0.22)
                top = y + 8 + radius
                self.face(surface, entry, (x + 10 + radius, top), radius)
                left = x + 18 + 2 * radius
                self.say(surface, entry['name'], 30, WHITE, 'lm', (left, top), maxw=tile_w - (left - x) - 10)
                low = y + tile_h - 8 - (tile_h - 16 - 2 * radius) / 2
                lit_count = sum(1 for part in entry['lit'] if not part.endswith('B'))
                self.say(surface, lit_count, 26, GREY, 'lm', (x + 12, low))
                self.bar(surface, (x + 52, low - 5, tile_w - 52 - 82, 10), lit_count / 60, zone)
                self.say(surface, entry['score'], 44, WHITE, 'rm', (x + tile_w - 10, low), maxw=72)
                spot = (x + tile_w - 40, low)
            if index != cur:
                self.note_spot(entry['name'], 'score', spot)

    # ------------------------------------------------------------------ Yahtzydarts
    # The pips of a die (a fraction of its side) for its faces 1 to 6
    PIPS = {1: [(0.5, 0.5)], 2: [(0.27, 0.27), (0.73, 0.73)], 3: [(0.27, 0.27), (0.5, 0.5), (0.73, 0.73)],
            4: [(0.27, 0.27), (0.73, 0.27), (0.27, 0.73), (0.73, 0.73)],
            5: [(0.27, 0.27), (0.73, 0.27), (0.5, 0.5), (0.27, 0.73), (0.73, 0.73)],
            6: [(0.27, 0.25), (0.73, 0.25), (0.27, 0.5), (0.73, 0.5), (0.27, 0.75), (0.73, 0.75)]}

    def plan_yahtzy(self):
        return self.plan_column(770)

    def yahtzy_die(self, surface, x, y, side, die, color):
        '''
        A die : its face (1 to 6 : the place of the number in the numbers to aim at) in pips, the
        number hit under it ; 'B' : a bull (gold), 0 : missed (red) ; None : not thrown yet
        '''
        if die is None:
            self.box(surface, (x, y, side, side), PANEL, GREY, 2, side * 0.18, 160)
            return
        face, value = die
        fill = GOLD if face == 'B' else (150, 40, 40) if face == 0 else (246, 246, 240)
        self.box(surface, (x + 3, y + 5, side, side), (0, 0, 0), radius=side * 0.18, alpha=150)
        self.box(surface, (x, y, side, side), fill, color, 3, side * 0.18, 250)
        if face in self.PIPS:
            for px, py in self.PIPS[face]:
                self.disc(surface, (x + px * side, y + py * side), side * 0.09, fill=(25, 25, 30))
        else:
            self.say(surface, 'B' if face == 'B' else '0', side * 0.6, BLACK_TEXT if face == 'B' else WHITE, 'mm', (x + side / 2, y + side / 2))

    def layout_yahtzy(self, surface):
        yahtzy = self.data['yahtzy']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        # The one who plays : his total, what to do, his dice
        color = self.left_panel(surface, radius=78, top=100)
        self.say(surface, yahtzy['total_label'], 30, GREY, 'mm', (300, 395), maxw=460)
        self.say(surface, current['score'], 76, WHITE, 'mm', (300, 450), maxw=440)
        self.note_spot(current['name'], 'score', (300, 450))
        if not end:
            choosing = yahtzy['choosing']
            self.pill(surface, (70, 505, 460, 64), yahtzy['phase'], GOLD if choosing else color,
                      BLACK_TEXT if choosing or self.dark(color) else WHITE, 28, radius=16)
        side, gap = 78, 17
        dice = list(yahtzy['dice'])[:5] + [None] * max(0, 5 - len(yahtzy['dice']))
        for index, die in enumerate(dice):
            x = 70 + index * (side + gap) + (460 - 5 * side - 4 * gap) / 2
            self.yahtzy_die(surface, x, 595, side, die, color)
            if die is not None:
                self.say(surface, die[1], 30, WHITE, 'mm', (x + side / 2, 700))
        # The numbers to aim at : the face of the die each one gives
        self.box(surface, (70, 780, 460, 265), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 792, GOLD)
        self.say(surface, self.display.lang.translate('end-of-game') if end else yahtzy['aim_label'], 30, GOLD, 'lm', (124, 813), maxw=390)
        side, gap = 56, 16
        for index, number in enumerate(yahtzy['target']):
            x = 90 + index * (side + gap)
            self.yahtzy_die(surface, x, 850, side, (index + 1, number), GOLD)
            self.say(surface, number, 34, WHITE, 'mm', (x + side / 2, 935))
        self.say(surface, yahtzy['rule1'], 23, WHITE, 'mm', (300, 985), maxw=440)
        self.say(surface, yahtzy['rule2'], 23, GREY, 'mm', (300, 1018), maxw=440)
        # The score sheet : the 15 boxes (their number : the segment which chooses them), a column for each player
        self.box(surface, (580, 100, 1300, 960))
        count = max(1, len(players))
        col_w = min(230, 760 / count)
        left = 1870 - count * col_w
        for index, entry in enumerate(players):
            x = left + index * col_w
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            self.box(surface, (x + 4, 110, col_w - 8, 58), cmodern.ModernBoard.mix(PANEL, zone, 0.35) if lit else PANEL, zone, 5 if lit else 2, 14, 230)
            self.face(surface, entry, (x + 30, 139), 20)
            self.say(surface, entry['name'], 26, WHITE, 'lm', (x + 56, 139), maxw=col_w - 66)
        rows = yahtzy['rows']
        row_h, step, top = 45, 49, 176
        for row_index, row in enumerate(rows):
            y = top + row_index * step
            total = row['kind'] != 'box'
            if row['kind'] == 'box':
                self.pill(surface, (594, y + 3, 58, row_h - 6), row['number'], (70, 70, 82), WHITE, 26, radius=10)
                self.say(surface, row['label'], 28, WHITE, 'lm', (668, y + row_h / 2), maxw=left - 680)
            else:
                self.box(surface, (590, y, 1280, row_h), SUMMARY, radius=10, alpha=200)
                self.say(surface, row['label'], 28, GOLD, 'lm', (604, y + row_h / 2), maxw=left - 616)
            for index, cell in enumerate(row['cells']):
                x = left + index * col_w
                zone = tuple(players[index]['color'][:3])
                state, value = cell
                box = (x + 8, y + 2, col_w - 16, row_h - 4)
                if state == 'pick':
                    self.box(surface, box, (40, 70, 40), GOLD, 3, 10, 235)
                    self.say(surface, value, 30, GOLD, 'mm', (x + col_w / 2, y + row_h / 2))
                elif state == 'filled':
                    self.box(surface, box, cmodern.ModernBoard.mix(PANEL, zone, 0.3), radius=10, alpha=225)
                    self.say(surface, value, 30, WHITE, 'mm', (x + col_w / 2, y + row_h / 2))
                elif total:
                    self.say(surface, value, 32 if row['kind'] == 'total' else 28, WHITE if row['kind'] == 'total' else GREY, 'mm', (x + col_w / 2, y + row_h / 2))
                    if row['kind'] == 'total' and index != cur:
                        self.note_spot(players[index]['name'], 'score', (x + col_w / 2, y + row_h / 2))
                else:
                    self.box(surface, box, CELL, radius=10, alpha=170)

    # ------------------------------------------------------------------ Balltrap
    # The hunting scene (its picture fitted in it), the band of the numbers of the target (the one
    # the duck crosses : lit), what to aim at : drawn again at each step of the duck (balltrap_frame)
    BALLTRAP_SCENE = (600, 110, 1270, 690)
    BALLTRAP_STRIP = (600, 815, 1270, 78)
    BALLTRAP_AIM = (70, 700, 460, 120)

    def plan_balltrap(self):
        # (the scene under the column at the same scale across and down, the numbers and the players under it)
        return self.plan_under(690, (590, 100, 1290, 710), (590, 805, 1290, 265))

    def balltrap_keep(self, key, surface, box):
        ''' The scale of the piece where box is drawn (a portrait screen : the one where it is seen) '''
        if not self.in_pieces or surface.get_clip().colliderect(self.box_rect(box)):
            self.__dict__.setdefault('balltrap_scales', {})[key] = (self.ox, self.oy, self.sx, self.sy, self.s,
                                                                   surface.get_clip() if self.in_pieces else None)

    def layout_balltrap(self, surface):
        balltrap = self.data['balltrap']
        players = self.data['players']
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        if not self.in_pieces or not hasattr(self, 'balltrap_scales'):
            self.balltrap_scales = {}
        # The one who plays : his points, his cartridges, what to aim at, the rules
        color = self.left_panel(surface, radius=90, top=100)
        self.say(surface, balltrap['score_label'], 32, GREY, 'mm', (300, 435), maxw=460)
        self.say(surface, current['score'], 96, WHITE, 'mm', (300, 505), maxw=440)
        self.note_spot(current['name'], 'score', (300, 505))
        for index in range(3):
            x = 300 + (index - 1) * 80
            rect = self.box_rect((x - 22, 570, 44, 88))
            picture = self.dungeon_picture(balltrap['cartridge'], rect.width, rect.height)
            if picture is not None:
                if index >= balltrap['shots']:
                    picture = self.faded(picture, 60)
                surface.blit(picture, picture.get_rect(center=rect.center))
        self.box(surface, self.BALLTRAP_AIM, PANEL, GOLD, 4, 20, 235)
        self.balltrap_keep('aim', surface, self.BALLTRAP_AIM)
        self.box(surface, (70, 840, 460, 205), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 852, GOLD)
        self.say(surface, self.display.lang.translate('end-of-game') if end else balltrap['title'], 30, GOLD, 'lm', (124, 873), maxw=390)
        if not end:
            for index, text in enumerate(balltrap['rules']):
                self.say(surface, text, 25, WHITE, 'lm', (90, 925 + index * 40), maxw=420)
        # The scene, the band of the numbers
        self.box(surface, (590, 100, 1290, 805))
        x, y, w, h = self.BALLTRAP_SCENE
        rect = self.box_rect(self.BALLTRAP_SCENE)
        picture = self.dungeon_picture(balltrap['scene'], rect.width, rect.height)
        if picture is not None:
            surface.blit(picture, picture.get_rect(center=rect.center))
        self.balltrap_keep('scene', surface, self.BALLTRAP_SCENE)
        self.balltrap_keep('strip', surface, self.BALLTRAP_STRIP)
        # The players : their points
        count = max(1, len(players))
        rows = 1 if count <= 6 else 2
        per = -(-count // rows)
        gap = 12
        tile_w = (1290 - gap * (per - 1)) / per
        tile_h = (150 - gap * (rows - 1)) / rows
        for index, entry in enumerate(players):
            row, slot = divmod(index, per)
            tx, ty = 590 + slot * (tile_w + gap), 910 + row * (tile_h + gap)
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            self.box(surface, (tx, ty, tile_w, tile_h), cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL, zone, 5 if lit else 3, 18, 230)
            radius = min(34, tile_h * 0.32)
            self.face(surface, entry, (tx + 12 + radius, ty + tile_h / 2), radius)
            left = tx + 24 + 2 * radius
            self.say(surface, entry['name'], 30 if rows == 1 else 28, WHITE, 'lm', (left, ty + tile_h / 2), maxw=tile_w - (left - tx) - 80)
            self.say(surface, entry['score'], 48 if rows == 1 else 40, WHITE, 'rm', (tx + tile_w - 14, ty + tile_h / 2), maxw=90)
            if index != cur:
                self.note_spot(entry['name'], 'score', (tx + tile_w - 40, ty + tile_h / 2))

    def balltrap_scene(self, surface, frame):
        ''' The ducks (their number on them), the hunter, the dog, « PAN ! » : positions of a screen of the game '''
        x, y, w, h = self.BALLTRAP_SCENE
        rect = self.box_rect(self.BALLTRAP_SCENE)
        picture = self.dungeon_picture(frame['scene'], rect.width, rect.height)
        if picture is not None:
            area = picture.get_rect(center=rect.center)
        else:
            area = rect
        # (the pictures of the game in pixels of its screen : in the picture of the scene)
        fx, fy = area.width / frame['res'][0], area.height / frame['res'][1]
        def put(path, px, py, pw, ph):
            image = self.dungeon_picture(path, max(1, pw * fx), max(1, ph * fy))
            if image is not None:
                surface.blit(image, image.get_rect(center=(area.x + (px + pw / 2) * fx, area.y + (py + ph / 2) * fy)))
        res_x, res_y = frame['res']
        hw, hh = 420 * res_x / 1920, 520 * res_y / 1080
        hx, hy = (res_x - hw) / 2, res_y - hh - 40
        put(frame['hunter'], hx, hy, hw, hh)
        dw, dh = 250 * res_x / 1920, 250 * res_y / 1080
        put(frame['dog'], res_x - dw - 60, res_y - dh - 60, dw, dh)
        color = frame['color']
        for path, px, py, pw, ph, index, tag in frame['ducks']:
            put(path, px, py, pw, ph)
            if tag:
                center = (area.x + (px + pw / 2) * fx, area.y + (py - 4) * fy)
                radius = max(14, int(28 * self.s))
                pygame.draw.circle(surface, color, center, radius)
                pygame.draw.circle(surface, WHITE, center, radius, max(2, self.size(3)))
                ink = BLACK_TEXT if self.dark(color) else WHITE
                font_center = (self.design_x(center[0]), (center[1] - self.oy) / self.sy if self.sy else 0)
                self.say(surface, tag, 30, ink, 'mm', font_center)
        if frame['pan']:
            self.say(surface, 'PAN !', 70, (255, 230, 0), 'mm', (x + w / 2, y + h * 0.42))

    def balltrap_band(self, surface, frame):
        ''' The 20 numbers of the target in its order, those to aim at lit (the bull : B) '''
        x, y, w, h = self.BALLTRAP_STRIP
        numbers = list(frame['order']) + ['B']
        gap = 6
        pill_w = (w - gap * (len(numbers) - 1)) / len(numbers)
        color = frame['color']
        for index, number in enumerate(numbers):
            lit = str(number) in frame['lit']
            fill = color if lit else (50, 50, 60)
            self.pill(surface, (x + index * (pill_w + gap), y + (8 if not lit else 0), pill_w, h - (16 if not lit else 0)), number, fill,
                      (BLACK_TEXT if self.dark(fill) else WHITE) if lit else GREY, 30 if lit else 24, radius=10)

    def balltrap_aim(self, surface, frame):
        x, y, w, h = self.BALLTRAP_AIM
        self.say(surface, frame['aim_label'], 30, GOLD, 'lm', (x + 24, y + h / 2), maxw=150)
        self.say(surface, frame['aim'], 76, WHITE, 'mm', (x + 300, y + h / 2), maxw=300)

    def balltrap_frame(self, frame):
        '''
        One step of the duck : the scene, the band and what to aim at drawn again over the screen (the rest
        is still) ; a portrait screen : in the piece where each one is
        '''
        scales = getattr(self, 'balltrap_scales', {})
        screen = self.display.screen
        kept = (self.ox, self.oy, self.sx, self.sy, self.s)
        rects = []
        try:
            for key, boxes, draw in (('scene', (self.BALLTRAP_SCENE,), (self.balltrap_scene,)),
                                     ('strip', (self.BALLTRAP_STRIP,), (self.balltrap_band,)),
                                     ('aim', (self.BALLTRAP_AIM,), (self.balltrap_aim,))):
                if key not in scales:
                    continue
                self.ox, self.oy, self.sx, self.sy, self.s, clip = scales[key]
                for box, painter in zip(boxes, draw):
                    rect = self.box_rect(box).inflate(4, 4)
                    if clip is not None:
                        rect = rect.clip(clip)
                    if rect.width <= 0 or rect.height <= 0:
                        continue
                    screen.blit(self.base, rect, rect)
                    old = screen.get_clip()
                    screen.set_clip(rect)
                    try:
                        painter(screen, frame)
                    finally:
                        screen.set_clip(old)
                    rects.append(rect)
        finally:
            self.ox, self.oy, self.sx, self.sy, self.s = kept
        if rects:
            self.display.update_screen(rect_array=rects)

    # ------------------------------------------------------------------ Fighters
    # The card of a fighter (368 x 670) : the heart (his lives) and the star (his points) on its band at the bottom
    FIGHTER_SIZE = (368, 670)

    def plan_fighters(self):
        # (cut above the box of the medic kit)
        return self.plan_column(680)

    def fighters_cross(self, surface, center, size, color=(0, 170, 70)):
        ''' The green cross of the care '''
        x, y = center
        arm = size / 3
        for rect in ((x - arm / 2, y - size / 2, arm, size), (x - size / 2, y - arm / 2, size, arm)):
            pygame.draw.rect(surface, color, self.box_rect(rect))

    def layout_fighters(self, surface):
        fighters = self.data['fighters']
        players = self.data['players']
        if not self.in_pieces or not hasattr(self, 'fighter_cards'):
            self.fighter_cards = {}
        cur = self.data['current']
        end = self.data.get('end')
        current = players[cur]
        top_lives = fighters['lives']
        # The one who plays : his lives, his points, his darts, his care, the rules
        color = self.left_panel(surface, radius=90, top=100)
        for x, label in ((180, fighters['lives_label']), (420, fighters['score_label'])):
            self.say(surface, label, 32, GREY, 'mm', (x, 435), maxw=220)
        self.say(surface, f"{max(0, current['lives'])} / {top_lives}", 64, WHITE, 'mm', (180, 495), maxw=220)
        self.say(surface, current['score'], 76, WHITE, 'mm', (420, 495), maxw=220)
        self.note_spot(current['name'], 'score', (420, 495))
        self.bar(surface, (80, 545, 200, 14), max(0, current['lives']) / max(1, top_lives), (220, 50, 60))
        self.darts_row(surface, 70, 585, current.get('darts'), color, w=140, h=80)
        self.box(surface, (70, 690, 460, 120), PANEL, (0, 170, 70), 4, 20, 235)
        self.dungeon_put(surface, fighters['medic_image'], self.box_rect((88, 705, 120, 90)))
        self.say(surface, fighters['medic_label'], 28, WHITE, 'lm', (222, 725), maxw=200)
        if current.get('medic'):
            self.pill(surface, (240, 748, 110, 52), current['medic'], (0, 170, 70), WHITE, 40, radius=14)
        self.box(surface, (70, 830, 460, 215), PANEL, GOLD, 4, 20, 235)
        self.bolt(surface, 90, 842, GOLD)
        self.say(surface, self.display.lang.translate('end-of-game') if end else fighters['title'], 30, GOLD, 'lm', (124, 863), maxw=390)
        if not end:
            for index, text in enumerate(fighters['rules']):
                self.say(surface, text, 24, WHITE, 'lm', (90, 912 + index * 42), maxw=420)
        # The fighters side by side : the numbers which hurt them (his care for the one who plays), their card
        count = max(1, len(players))
        gap = 20
        width = (1290 - gap * (count - 1)) / count
        fw, fh = self.FIGHTER_SIZE
        for index, entry in enumerate(players):
            x = 590 + index * (width + gap)
            zone = tuple(entry['color'][:3])
            lit = index == cur and not end
            fill = cmodern.ModernBoard.mix(PANEL, zone, 0.25) if lit else PANEL
            self.box(surface, (x, 110, width, 940), fill, zone, 6 if lit else 3, 24, 225)
            pills = entry['targets'] if not lit else ([entry['medic']] if entry.get('medic') else [])
            if entry['alive'] and pills:
                pw = min(96, (width - 30 - 10 * (len(pills) - 1)) / len(pills))
                px = x + (width - (pw * len(pills) + 10 * (len(pills) - 1))) / 2
                for k, number in enumerate(pills):
                    fill = (0, 170, 70) if lit else (200, 40, 40)
                    self.pill(surface, (px + k * (pw + 10), 125, pw, 62), number, fill, WHITE, 40, radius=14)
            # (the card, its proportions kept : the heart and the star of its band with his lives and points)
            scale = min((width - 24) / fw, 620 / fh)
            cw, ch = fw * scale, fh * scale
            cx, cy = x + (width - cw) / 2, 200 + (620 - ch) / 2
            card = self.box_rect((cx, cy, cw, ch))
            picture = self.dungeon_picture(entry['card'], card.width, card.height)
            if not self.in_pieces or surface.get_clip().colliderect(card):
                # (the card drawn again by an animation : fighters_flash)
                self.__dict__.setdefault('fighter_cards', {})[index] = (self.ox, self.oy, self.sx, self.sy, self.s, (cx, cy, cw, ch),
                                                                        surface.get_clip() if self.in_pieces else None)
            if picture is not None:
                if not entry['alive'] and fighters.get('dim_dead', True):
                    picture = self.darkened(picture, 110)
                surface.blit(picture, picture.get_rect(center=card.center))
            band = cy + ch * 0.935
            size = max(22, ch * 0.07)
            self.say(surface, max(0, entry['lives']), size, WHITE, 'mm', (cx + cw * 0.34, band))
            self.say(surface, entry['score'], size, WHITE, 'mm', (cx + cw * 0.8, band))
            if not entry['alive'] and fighters.get('ko_image'):
                self.dungeon_put(surface, fighters['ko_image'], card)
            radius = 30 if count > 3 else 36
            if width >= 260:
                self.face(surface, entry, (x + 18 + radius, 870), radius)
                name_x = x + 32 + 2 * radius
                self.say(surface, entry['name'], 32, WHITE, 'lm', (name_x, 870), maxw=width - (name_x - x) - 14)
            else:
                self.face(surface, entry, (x + width / 2, 860), radius)
                self.say(surface, entry['name'], 26, WHITE, 'mm', (x + width / 2, 860 + radius + 22), maxw=width - 16)
            self.say(surface, f"{max(0, entry['lives'])} / {top_lives}", 34, WHITE if entry['alive'] else GREY, 'mm', (x + width / 2, 975))
            if index != cur:
                self.note_spot(entry['name'], 'score', (x + width * 0.8, band))
            self.bar(surface, (x + 20, 1010, width - 40, 14), max(0, entry['lives']) / max(1, top_lives), zone if entry['alive'] else DEAD)

    def fighters_flash(self, pictures):
        '''
        Pictures shown in the place of cards (the punch, the care : {index of the player: picture}) over
        the screen ; the next drawing of the screen puts the cards back
        '''
        cards = getattr(self, 'fighter_cards', {})
        screen = self.display.screen
        kept = (self.ox, self.oy, self.sx, self.sy, self.s)
        rects = []
        try:
            for index, path in pictures.items():
                if index not in cards or not path:
                    continue
                self.ox, self.oy, self.sx, self.sy, self.s, box, clip = cards[index]
                rect = self.box_rect(box)
                if clip is not None:
                    rect = rect.clip(clip)
                if rect.width <= 0 or rect.height <= 0:
                    continue
                screen.blit(self.base, rect, rect)
                picture = self.dungeon_picture(path, self.box_rect(box).width, self.box_rect(box).height)
                if picture is not None:
                    old = screen.get_clip()
                    screen.set_clip(rect)
                    screen.blit(picture, picture.get_rect(center=self.box_rect(box).center))
                    screen.set_clip(old)
                rects.append(rect)
        finally:
            self.ox, self.oy, self.sx, self.sy, self.s = kept
        if rects:
            self.display.update_screen(rect_array=rects)
        return rects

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
