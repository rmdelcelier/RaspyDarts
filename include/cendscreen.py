'''
The screen of the end of the game, common to all the games (display « Moderne ») : the winner in big on
one side (his cup, his name, three figures), the ranking of all the players on the other, with their
cup (gold, silver, bronze, the others « participants ») ; the buttons Statistiques, Menu, Rejouer.

Its show : the lines of the ranking come face down, turn one after the other from the last to the
second, a moment, then the first one ; the cup of the winner opens, his name, the confetti, the
buttons. A key or a dart during the show : all of it at once (not taken as a choice).

What a game may change (include/cgame.py) : end_columns(player), the three figures of a player
(label, value ; the last one the big one) ; end_ranking(players, winners), the order of the players.

Drawn fast on a Pi 3 : the cups made opaque on what is under them (their transparency by pixel takes
ages to lay), the panels opaque, a line turning made from its picture ready ; once still, only the
cups (their 9 images) and the button chosen are drawn again.
'''
import math
import random
import time

import pygame

from include import cemotes, cmedias, cmodern, cshapes
from include.cgamechoice import ENTER_KEYS

WHITE = (255, 255, 255)
GREY = (150, 150, 150)
GOLD = (255, 200, 0)
BACK = (14, 14, 18)
LINE = (32, 32, 38)
LINE_FIRST = (60, 52, 20)
HIDDEN = (45, 45, 55)
HIDDEN_EDGE = (80, 80, 90)
BUTTON = (70, 70, 80)
BUTTON_GO = (40, 170, 70)
CONFETTI = ((255, 200, 0), (230, 50, 50), (60, 220, 60), (40, 120, 255), (240, 40, 240), (255, 255, 255))
CUPS = ('or', 'argent', 'bronze', 'participants')
CUP_FRAME = 0.11       # seconds an image of the cups
FRAME = 1 / 30         # a frame of the show at most every
PULSES = 12            # images of the « ? » beating
GROW_STEP = 0.05       # the cup growing : an image every
# « Et le gagnant est... » : the winner shown after it, this long after the start at most
ANNOUNCE_LONGEST = 3.0
BURST_TIME = 3.3       # the two handfuls of confetti : from their throw to their fall


def memory_state():
    '''
    The memory free for the programs and the swap used (MB), for the log : '' where /proc/meminfo is not
    '''
    values = {}
    try:
        with open('/proc/meminfo', encoding='utf-8') as meminfo:
            for line in meminfo:
                name, _, rest = line.partition(':')
                if name in ('MemAvailable', 'SwapTotal', 'SwapFree'):
                    values[name] = int(rest.split()[0]) // 1024
    except (OSError, ValueError, IndexError):
        return ''
    swap = values.get('SwapTotal', 0) - values.get('SwapFree', 0)
    return f"{values.get('MemAvailable', '?')} MB free, swap {swap} MB used"


def colour_of(value):
    ''' The colour of a player : numbers (r, g, b...) or a name (Horse : 'green') ; grey when neither '''
    try:
        if isinstance(value, str):
            return tuple(pygame.Color(value))[:3]
        return tuple(int(part) for part in value[:3])
    except (TypeError, ValueError):
        return GREY


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def back_ease(x):
    x = max(0.0, min(1.0, x))
    return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


class EndScreen:
    '''
    The end of the game : made from the game and its players (EndScreen.make), drawn at each turn of
    the reading of the inputs (tick, Screen.idle_hook)
    '''
    def __init__(self, display, rows, winners, title, buttons, nowinner_text):
        # (the arrows choose the buttons here : the pad of the emotes goes)
        display.emotes.reading = False
        display.emotes.shows = []
        self.display = display
        self.lang = display.lang
        self.rows = rows                  # [{'name', 'avatar', 'color', 'rank', 'cup', 'columns'}], in order
        self.winners = winners            # the rows of the winners (several : a tie, none : no winner)
        self.title = title
        self.buttons = buttons            # [(name, text)] : stats, continue, restart
        self.nowinner_text = nowinner_text
        self.selected = len(buttons) - 1  # Rejouer (else Menu)
        if buttons and buttons[-1][0] == 'note':
            self.selected -= 1
        self.moved = False                # the player has chosen another button
        self.zones = {}
        self.board = cmodern.ModernBoard(display)
        self.board.setup_scale()
        self.portrait = self.board.portrait
        self.started = time.monotonic()
        self.skipped = 0.0
        self.last_frame = 0.0
        self.still = None
        self.cup_index = -1
        self.frames = 0
        self.qr = None                    # {'picture'} : the QR code of the memories, when it is ready
        self.qr_drawn = False
        # An online game : the avatars where the webcams of the other bornes go, what is shown there,
        # the buttons of the webcam, the microphone and the voices (tick_medias)
        self.media_faces = []
        self.media_shown = {}
        self.media_buttons = {}
        self.media_state = {}
        # (the one of them chosen by the arrows, None : a button of the bottom)
        self.media_at = None
        # « Et le gagnant est... » said from the start of the show (seconds) : the card of the
        # winner turns, his name shown, once it is said (see announce)
        self.announce_time = 0.0
        self.layout()
        self.timeline()
        self.prepare()
        # (the show from now : its pictures are ready)
        self.started = time.monotonic()

    # ------------------------------------------------------------------ made from a game
    @classmethod
    def make(cls, display, game, players, winner, nb_sets, stat_button, qr=None):
        '''
        The screen for a game ended : winner as the main loop has it (the ident of a player, names
        separated by commas for a tie, None, -1 : the game won by itself)
        '''
        from include import cavatars    # pylint: disable=import-outside-toplevel
        lang = display.lang
        if nb_sets and int(nb_sets) > 1:
            best = max(player.sets for player in players)
            winners = [player for player in players if player.sets == best]
        elif isinstance(winner, str) and ',' in winner:
            names = [name.strip() for name in winner.split(',')]
            winners = [player for player in players if player.name in names]
        elif isinstance(winner, int) and winner >= 0:
            winners = [player for player in players if player.ident == winner]
        else:
            winners = []
        try:
            ordered = game.end_ranking(players, winners)
        except Exception:    # pylint: disable=broad-except
            ordered = None
        if not ordered:
            low = game.modern_low_wins() if hasattr(game, 'modern_low_wins') else False
            many = nb_sets and int(nb_sets) > 1

            def key(player):
                score = player.score if isinstance(player.score, (int, float)) else 0
                return (player not in winners, -player.sets if many else 0, score if low else -score)
            ordered = sorted(players, key=key)
        avatars = cavatars.Avatars()
        rows = []
        previous = None
        for place, player in enumerate(ordered):
            columns = cls.columns_of(game, player, nb_sets)
            if player in winners:
                rank = 1
            elif previous is not None and not previous[2] and columns[-1][1] == previous[1]:
                rank = previous[0]      # the same figure : the same place
            else:
                rank = max(place + 1, 2 if winners else 1)
            previous = (rank, columns[-1][1], player in winners)
            cup = CUPS[min(rank, 4) - 1] if winners else 'participants'
            rows.append({'name': player.name, 'avatar': avatars.of(player.name), 'color': colour_of(player.color),
                         'rank': rank, 'cup': cup, 'columns': columns, 'first': player in winners})
        try:
            title = f"{game.modern_title()} · {lang.translate('end-ranking')}"
        except Exception:    # pylint: disable=broad-except
            title = lang.translate('end-ranking')
        buttons = []
        if stat_button:
            buttons.append(('stats', lang.translate('statistics')))
        buttons.append(('continue', lang.translate('back-to-menu')))
        if display.game_type != 'online':
            buttons.append(('restart', lang.translate('restart')))
        else:
            buttons += cls.online_buttons(display)
        text = display.end_of_game_winner if winner == -1 and display.end_of_game_winner else lang.translate('nowinner')
        end = cls(display, rows, [row for row in rows if row['first']], title, buttons, text)
        end.qr = qr
        return end

    @staticmethod
    def online_buttons(display):
        '''
        An online game : another one in the same room (include/creplay.py), or why there is none (a text,
        not a button : 'note')
        '''
        replay = getattr(display, 'replay', None)
        if replay is None:
            return []
        phase = replay.phase()
        if phase in ('unknown', 'started', 'old'):
            return []
        if phase in ('alone', 'players', 'closed'):
            return [('note', display.lang.translate('bad-numberofplayers' if phase == 'players' else 'online-replay-alone'))]
        return [('change', display.lang.translate('online-replay-change')), ('restart', display.lang.translate('restart'))]

    def follow_room(self):
        ''' The buttons of an online game, as the others leave or the server answers '''
        kept = [button for button in self.buttons if button[0] in ('stats', 'continue')]
        buttons = kept + self.online_buttons(self.display)
        if buttons == self.buttons:
            return
        chosen = self.buttons[self.selected][0]
        self.buttons = buttons
        names = [name for name, _ in buttons]
        if chosen == 'continue' and 'restart' in names and not self.moved:
            chosen = 'restart'
        self.selected = names.index(chosen) if chosen in names else names.index('continue')
        self.buttons_dirty = True

    def whole(self):
        ''' All of it at once, drawn now (before a window over it) '''
        self.skip()
        self.last_frame = 0.0
        self.tick()

    @staticmethod
    def columns_of(game, player, nb_sets):
        ''' The three figures of a player (label, value), the last one the big one '''
        try:
            columns = list(game.end_columns(player))
        except Exception:    # pylint: disable=broad-except
            columns = []
        if len(columns) != 3:
            lang = game.display.lang
            columns = [(lang.translate('end-ppd'), '0'), (lang.translate('end-darts'), str(player.stat_darts)),
                       (lang.translate('end-points'), str(player.score))]
        if nb_sets and int(nb_sets) > 1:
            columns = columns[:2] + [(game.display.lang.translate('end-sets'), str(player.sets))]
        return [(str(label), str(value)) for label, value in columns]

    # ------------------------------------------------------------------ places
    def layout(self):
        n = max(1, len(self.rows))
        if self.portrait:
            self.title_at = (540, 50)
            self.cup_at, self.cup_width = (540, 280), 340
            self.label_at, self.name_at, self.chips_y = (540, 488), (540, 570), 680
            self.list_x, self.list_w, top, bottom = 40, 1000, 850, 1700
            self.buttons_y, self.buttons_x, self.buttons_w, button_h = 1760, 40, 1000, 110
        else:
            self.title_at = (1380, 60)
            self.cup_at, self.cup_width = (450, 300), 430
            self.label_at, self.name_at, self.chips_y = (450, 545), (450, 650), 750
            self.list_x, self.list_w, top, bottom = 880, 1000, 150, 930
            self.buttons_y, self.buttons_x, self.buttons_w, button_h = 960, 880, 1000, 90
        self.button_h = button_h
        self.row_step = min(118, (bottom - top) / n)
        self.row_h = self.row_step - max(6, self.row_step * 0.1)
        self.row_top = top
        self.scale = min(1.0, self.row_h / 104)
        width = self.list_w
        self.cols = {'rank': width * 0.46, 'small1': width * 0.64, 'small2': width * 0.79, 'big': width - 30}

    def timeline(self):
        n = len(self.rows)
        step = min(0.4, 2.2 / max(1, n - 2))
        self.flip_at = [0.0] * n
        for index in range(n - 1, -1, -1):
            if self.rows[index]['first']:
                continue
            self.flip_at[index] = 0.6 + (n - 1 - index) * step
        last_other = max([self.flip_at[i] for i in range(n) if not self.rows[i]['first']] or [0.3])
        for index in range(n):
            if self.rows[index]['first']:
                self.flip_at[index] = max(last_other + 0.7, self.announce_time + 0.1)
        self.reveal = max(self.flip_at) + 0.35 if n else 0.5
        self.buttons_at = self.reveal + 1.0
        self.done_at = self.buttons_at + 0.8
        self.end_at = max(self.done_at, self.reveal + 0.15 + BURST_TIME) + 0.1

    # ------------------------------------------------------------------ pictures made once
    def fs(self, value):
        return max(18, int(value * self.scale))

    def sheet(self, cup):
        ''' The 9 images of a cup, the last one asked kept (6 MB each : the four together were too much for a small machine) '''
        if cup not in self.sheets:
            self.sheets = {}
            self.sheets = {cup: self.read_sheet(cup)}
        return self.sheets[cup]

    def read_sheet(self, cup):
        path = self.display.file_class.get_full_filename(f'end_screen/trophy_{cup}.png', 'images')
        try:
            picture = pygame.image.load(path).convert_alpha()
        except (pygame.error, OSError, TypeError):
            return None
        width = picture.get_width() // 9
        return [picture.subsurface((index * width, 0, width, picture.get_height())) for index in range(9)]

    def cup_frames(self, cup, width, under):
        '''
        The 9 images of a cup at a width (pixels), laid on what is under them (a colour, or a picture
        of the same size) : opaque, laid fast
        '''
        frames = self.sheet(cup)
        if not frames:
            return None
        height = int(width * frames[0].get_height() / frames[0].get_width())
        made = []
        for frame in frames:
            picture = pygame.Surface((width, height)).convert()
            if isinstance(under, pygame.Surface):
                picture.blit(pygame.transform.smoothscale(under, (width, height)) if under.get_size() != (width, height) else under, (0, 0))
            else:
                picture.fill(under)
            picture.blit(pygame.transform.smoothscale(frame, (width, height)), (0, 0))
            made.append(picture)
        return made

    def prepare(self):
        board = self.board
        screen = self.display.screen
        self.sheets = {}
        # The back : dark, a glow where the cup of the winner opens
        self.back = pygame.Surface(screen.get_size()).convert()
        self.back.fill(BACK)
        glow = (230, 50, 50) if self.winners else (60, 160, 140)
        center = board.point(*self.cup_at)
        for step in range(24, 0, -1):
            radius = board.size(self.cup_width * 0.95 * step / 24)
            cshapes.circle(self.back, board.mix(BACK, glow, 0.20 * (1 - step / 24) ** 1.5 + 0.02), center, radius)
        board.text(self.back, self.title, 44, (200, 200, 200), center=board.point(*self.title_at))
        header_y = self.row_top - 22
        for key, index in (('small1', 0), ('small2', 1), ('big', 2)):
            if self.rows:
                board.text(self.back, self.rows[0]['columns'][index][0], 28, GREY,
                           midright=board.point(self.list_x + self.cols[key], header_y))
        # The big cup, on the glow
        cup = 'or' if self.winners else 'participants'
        width = board.size(self.cup_width)
        frames = self.sheet(cup)
        self.big_cup = None
        self.big_spot = pygame.Rect(center, (0, 0))
        if frames:
            height = int(width * frames[0].get_height() / frames[0].get_width())
            spot = pygame.Rect(0, 0, width, height)
            spot.center = center
            self.big_spot = spot
            self.big_cup = self.cup_frames(cup, width, self.back.subsurface(spot.clip(self.back.get_rect())).copy()
                                           if self.back.get_rect().contains(spot) else BACK)
            # (while it grows : with its transparency, else its square of back shows, smaller than the glow)
            self.big_alpha = pygame.transform.smoothscale(frames[0], (width, height))
        self.grow_rect = self.big_spot.inflate(self.big_spot.width // 6, self.big_spot.height // 6) if self.big_cup else None
        self.prepare_winner()
        # The lines : face up and face down, ready
        self.row_rects = []
        self.faces = []
        self.backs = []
        self.small_cups = {}
        for index, row in enumerate(self.rows):
            rect = board.rect(self.list_x, self.row_top + index * self.row_step, self.list_w, self.row_h)
            self.row_rects.append(rect)
            self.faces.append(self.make_face(row, rect.size))
            self.backs.append(self.make_back(row, rect.size))
        # Confetti : falling from the top when the winner is shown
        # Two handfuls of confetti and streamers, thrown from the bottom corners of the winner's side,
        # crossing over his cup, falling together (draw_confetti)
        self.sheets = {}
        random.seed(4)
        self.confetti = [(side, random.uniform(0.82, 1.18), random.uniform(-0.12, 0.12), random.uniform(0, 6.28),
                          random.choice(CONFETTI), random.uniform(0.5, 1.6)) for side in (0, 1) for _ in range(34)]
        self.streamers = [(side, random.uniform(0.85, 1.1), random.uniform(-0.08, 0.08), random.uniform(0, 6.28),
                           random.choice(CONFETTI)) for side in (0, 1) for _ in range(3)]

    def prepare_winner(self):
        '''
        The winner's side drawn once (the panel : his texts, his figures, on the back) ; the parts of it
        shown one after the other (blocks : place, time) ; the place of the « ? » before him
        '''
        board = self.board
        # (the winner's side only, from the corner of the screen : the same places in them ; in portrait,
        # his figures come down on the ranking)
        side = self.regions()[0]
        side.height = max(side.height, board.point(0, self.chips_y + 135)[1])
        side = side.clip(self.back.get_rect())
        self.panel = self.back.subsurface(side).copy()
        self.draw_winner(self.panel, self.reveal + 60)
        self.base = self.back.subsurface(side).copy()            # under the confetti : the back, the texts shown
        width = 1080 if self.portrait else self.list_x - 20
        label_y, name_y = self.label_at[1], self.name_at[1]
        bounds = self.panel.get_rect()
        if len(self.winners) == 1:
            self.blocks = [(board.rect(0, label_y - 40, width, name_y + 95 - (label_y - 40)), self.reveal + 0.3)]
            for index in range(3):
                x = self.cup_at[0] - 200 + index * 200
                self.blocks.append((board.rect(x - 96, self.chips_y - 6, 192, 132), self.reveal + 0.5 + index * 0.1))
        else:
            self.blocks = [(board.rect(0, label_y - 40, width, self.chips_y + 135 - (label_y - 40)), self.reveal + 0.3)]
        self.blocks = [(rect.clip(bounds), at) for rect, at in self.blocks]
        self.blocks_done = set()
        radius = board.size(self.cup_width * 0.4 * 1.05) + board.size(8)
        center = board.point(*self.cup_at)
        self.suspense_rect = pygame.Rect(center[0] - radius, center[1] - radius, radius * 2, radius * 2).union(
            board.rect(0, name_y - 55, width, 110)).clip(bounds)
        # The « ? » beating : its 12 images ready, opaque on the back (a square around it)
        self.pulse_rect = pygame.Rect(center[0] - radius, center[1] - radius, radius * 2, radius * 2).clip(bounds)
        self.pulses = []
        for step in range(PULSES):
            picture = self.back.subsurface(self.pulse_rect).copy()
            self.draw_pulse(picture, 1 + 0.04 * math.sin(2 * math.pi * step / PULSES),
                            (center[0] - self.pulse_rect.x, center[1] - self.pulse_rect.y))
            self.pulses.append(picture)
        self.pulse_index = -1
        # The cup growing : its images ready (every GROW_STEP s of its growth), opaque on the back
        self.grows = []
        if self.big_cup:
            frame = self.big_alpha
            for step in range(int(0.6 / GROW_STEP) + 1):
                grow = back_ease(step * GROW_STEP / 0.6)
                size = (max(2, int(frame.get_width() * grow)), max(2, int(frame.get_height() * grow)))
                spot = pygame.Rect((0, 0), size)
                spot.center = center
                spot = spot.clip(bounds)
                picture = self.back.subsurface(spot).copy()
                scaled = pygame.transform.smoothscale(frame, size)
                picture.blit(scaled, scaled.get_rect(center=(center[0] - spot.x, center[1] - spot.y)))
                self.grows.append((picture, spot))
        self.grow_index = -1
        self.confetti_rects = []
        self.revealed = False
        self.grown = False
        self.big_index = -1
        self.row_drawn = [None] * len(self.rows)
        self.buttons_dirty = False
        self.buttons_shown = False

    def row_cup_place(self, rect_height):
        size = int(rect_height * 0.95)
        return size, (int(rect_height * 0.15) + size // 2, rect_height // 2)

    def make_face(self, row, size):
        board = self.board
        width, height = size
        surface = pygame.Surface(size).convert()
        surface.fill(BACK)
        fill = LINE_FIRST if row['first'] else LINE
        radius = max(6, int(board.size(22) * self.scale))
        cshapes.rect(surface, fill, surface.get_rect(), border_radius=radius)
        cshapes.rect(surface, row['color'], surface.get_rect(), board.size(4 if row['first'] else 3), border_radius=radius)
        cup_size, _ = self.row_cup_place(height)
        key = (row['cup'], cup_size, fill)
        if key not in self.small_cups:
            self.small_cups[key] = self.cup_frames(row['cup'], cup_size, fill)
        middle = height // 2
        x_avatar = int(height * 0.3) + cup_size + int(height * 0.4)
        radius = max(8, int(height * 0.31))
        board.avatar(surface, row['avatar'], (x_avatar, middle), radius, row['color'], max(3, board.size(5 * self.scale)))
        row['face'] = pygame.Rect(x_avatar - radius, middle - radius, radius * 2, radius * 2)
        board.fit_text(surface, row['name'], self.fs(54), WHITE, int(width * 0.38 - x_avatar - height * 0.5),
                       midleft=(x_avatar + int(height * 0.5), middle))
        scale = board.s
        board.text(surface, board.rank_label(row['rank']), self.fs(44), row['color'], midright=(int(self.cols['rank'] * scale), middle))
        board.text(surface, row['columns'][0][1], self.fs(44), (210, 210, 210), midright=(int(self.cols['small1'] * scale), middle))
        board.text(surface, row['columns'][1][1], self.fs(44), (210, 210, 210), midright=(int(self.cols['small2'] * scale), middle))
        board.text(surface, row['columns'][2][1], self.fs(64), WHITE, midright=(int(self.cols['big'] * scale), middle))
        return surface

    def make_back(self, row, size):
        board = self.board
        width, height = size
        surface = pygame.Surface(size).convert()
        surface.fill(BACK)
        radius = max(6, int(board.size(22) * self.scale))
        cshapes.rect(surface, HIDDEN, surface.get_rect(), border_radius=radius)
        cshapes.rect(surface, HIDDEN_EDGE, surface.get_rect(), board.size(3), border_radius=radius)
        board.text(surface, board.rank_label(row['rank']), self.fs(50), (130, 130, 140), midleft=(board.size(30), height // 2))
        board.text(surface, '?', self.fs(60), (110, 110, 120), midright=(width - board.size(30), height // 2))
        return surface

    # ------------------------------------------------------------------ the show
    def now(self):
        return time.monotonic() - self.started + self.skipped

    @property
    def showing(self):
        ''' The show still going on (a key : skip) '''
        return self.now() < self.buttons_at

    def announce(self, seconds):
        '''
        « Et le gagnant est... » started with the show, this long : the winner shown after it (his
        name said then, see Screen.end_screen_menu)
        '''
        # (a long one, the music of the theme with the announcement in it : 3 s of suspense at most)
        self.announce_time = min(ANNOUNCE_LONGEST, max(0.0, float(seconds or 0)))
        self.timeline()

    def skip(self):
        ''' All of it at once '''
        self.skipped += max(0.0, self.done_at - self.now())

    def regions(self):
        '''
        The parts of the screen drawn again during the show (pixels) : the winner's side (the confetti
        fall there), the ranking, the buttons ; the rest (title, headers) stays
        '''
        board = self.board
        width, height = self.display.screen.get_size()
        last = self.row_top + len(self.rows) * self.row_step
        if self.portrait:
            left = pygame.Rect(0, 0, width, board.point(0, self.row_top - 45)[1])
            ranking = pygame.Rect(0, left.bottom, width, board.point(0, last + 10)[1] - left.bottom)
        else:
            left = pygame.Rect(0, 0, board.point(self.list_x - 20, 0)[0], height)
            top = board.point(0, self.row_top - 8)[1]
            ranking = pygame.Rect(left.right, top, width - left.right, board.point(0, last + 10)[1] - top)
        return left, ranking

    def tick(self):
        now = time.monotonic()
        if now - self.last_frame < FRAME:
            return
        self.last_frame = now
        t = self.now()
        self.tick_qr(t)
        if t >= self.end_at and self.still is not None:
            self.tick_still(t)
            return
        screen = self.display.screen
        changed = []
        if self.frames == 0:
            screen.blit(self.back, (0, 0))
            changed.append(screen.get_rect())
        changed += self.tick_winner(screen, t)
        changed += self.tick_rows(screen, t)
        changed += self.tick_buttons(screen, t, self.back)
        bounds = screen.get_rect()
        self.display.update_screen(rect_array=[rect.clip(bounds) for rect in changed if rect.width > 0 and rect.height > 0])
        self.frames += 1
        if t >= self.end_at:
            # The show over : what it was made of let go (25 MB in 1080p) ; the picture of the screen is
            # used by the webcams of an online game only
            self.still = screen.copy() if self.display.game_type == 'online' else self.back
            self.panel = self.base = None
            self.pulses, self.grows = [], []
            logs = getattr(self.display, 'logs', None)
            if logs is not None:
                logs.debug(f"End screen : {self.frames} images in {t:.1f} s ({self.frames / max(0.1, t):.0f} a second ; {memory_state()})")

    def tick_qr(self, t):
        '''
        The QR code of the memories (photos, videos of the game), once it is ready and the winner shown :
        a card on the winner's side, laid in every picture kept (it stays)
        '''
        if self.qr_drawn or not self.qr or self.qr.get('picture') is None or t < self.buttons_at or self.frames == 0:
            return
        self.qr_drawn = True
        try:
            card = self.draw_qr(self.qr['picture'])
        except Exception as error:    # pylint: disable=broad-except
            logs = getattr(self.display, 'logs', None)
            if logs is not None:
                logs.error(f"End screen : QR code not drawn ({error})")
            return
        screen = self.display.screen
        for picture in (self.back, self.base, self.panel, self.still):
            if picture is not None:
                picture.blit(card, self.qr_rect)
        screen.blit(card, self.qr_rect)
        self.display.update_screen(rect_array=[self.qr_rect])

    def draw_qr(self, image):
        ''' The card of the QR code (on the back) : landscape under the figures of the winner, portrait at the right of his cup '''
        board = self.board
        if self.portrait:
            rect = board.rect(765, 105, 280, 340)
        else:
            rect = board.rect(self.cup_at[0] - 230, self.chips_y + 140, 460, 175)
        self.qr_rect = rect
        card = self.back.subsurface(rect).copy()
        inside = card.get_rect()
        radius = board.size(20)
        cshapes.rect(card, (40, 40, 48), inside, border_radius=radius)
        cshapes.rect(card, GOLD, inside, board.size(3), border_radius=radius)
        image = image.convert('RGB')
        picture = pygame.image.fromstring(image.tobytes(), image.size, 'RGB').convert()
        pad = board.size(12)
        if self.portrait:
            side = inside.width - 2 * board.size(40)
            spot = pygame.Rect(0, 0, side, side)
            spot.midbottom = (inside.centerx, inside.bottom - pad)
            card.blit(pygame.transform.scale(picture, spot.size), spot)
            board.fit_text(card, self.lang.translate('end-memories'), 40, GOLD, inside.width - 2 * pad, center=(inside.centerx, board.size(30)))
            board.fit_text(card, self.lang.translate('end-scan'), 24, GREY, inside.width - 2 * pad, center=(inside.centerx, board.size(62)))
        else:
            side = inside.height - 2 * pad
            spot = pygame.Rect(inside.x + pad, inside.y + pad, side, side)
            card.blit(pygame.transform.scale(picture, spot.size), spot)
            left = spot.right + board.size(18)
            width = inside.right - pad - left
            board.fit_text(card, self.lang.translate('end-memories'), 46, GOLD, width, midleft=(left, inside.centery - board.size(22)))
            board.fit_text(card, self.lang.translate('end-scan'), 26, GREY, width, midleft=(left, inside.centery + board.size(26)))
        return card

    def tick_winner(self, screen, t):
        '''
        The winner's side, only where it changes : the pieces of confetti put back (base : the back and
        the texts already shown), the cup (hidden, growing, its images), the texts once each (opaque,
        from the panel ready), the confetti ; the places drawn
        '''
        changed = []
        for rect in self.confetti_rects:
            screen.blit(self.base, rect, rect)
        changed += self.confetti_rects
        if t < self.reveal:
            if self.frames == 0:
                self.draw_suspense_text(screen)
            step = int(t * 7 / (2 * math.pi) * PULSES) % PULSES
            if step != self.pulse_index:
                self.pulse_index = step
                screen.blit(self.pulses[step], self.pulse_rect)
                changed.append(self.pulse_rect)
        else:
            if not self.revealed:
                self.revealed = True
                screen.blit(self.back, self.suspense_rect, self.suspense_rect)
                changed.append(self.suspense_rect)
            index = int(t / CUP_FRAME) % 9
            step = int((t - self.reveal) / GROW_STEP)
            if self.grows and step < len(self.grows) - 1:
                picture, spot = self.grows[step]
                if step != self.grow_index:
                    # (smaller than before when it comes back from beyond : the place of the biggest)
                    self.grow_index = step
                    screen.blit(self.base, self.grow_rect, self.grow_rect)
                    screen.blit(picture, spot)
                    changed.append(self.grow_rect)
                elif self.confetti_rects:
                    screen.blit(picture, spot)
                    changed.append(spot)
            elif self.big_cup and not self.grown:
                self.grown = True
                self.big_index = index
                screen.blit(self.base, self.grow_rect, self.grow_rect)
                screen.blit(self.big_cup[index], self.big_spot)
                changed.append(self.grow_rect)
            elif self.big_cup and (index != self.big_index or self.confetti_rects):
                self.big_index = index
                screen.blit(self.big_cup[index], self.big_spot)
                changed.append(self.big_spot)
            for number, (rect, at) in enumerate(self.blocks):
                if number in self.blocks_done or t < at:
                    continue
                shown = ease((t - at) / 0.4) if number == 0 else 1.0
                if shown >= 0.999:
                    part = rect
                    self.blocks_done.add(number)
                else:
                    # (the name opening from its middle, as a curtain)
                    height = max(2, int(rect.height * shown))
                    part = pygame.Rect(rect.x, rect.centery - height // 2, rect.width, height)
                screen.blit(self.panel, part, part)
                self.base.blit(self.panel, part, part)
                changed.append(part)
        self.confetti_rects = self.draw_confetti(screen, t, self.regions()[0])
        changed += self.confetti_rects
        return changed

    def tick_rows(self, screen, t):
        ''' The lines of the ranking which move or turn, the cups of the others at their next image '''
        changed = []
        index = int(t / CUP_FRAME) % 9
        new_image = index != self.cup_index
        self.cup_index = index
        width = screen.get_width()
        for number, row in enumerate(self.rows):
            rect = self.row_rects[number]
            place = self.row_state(number, t, width)
            if place is None:
                continue
            if place != self.row_drawn[number]:
                self.row_drawn[number] = place
                area = pygame.Rect(rect.x, rect.y, width - rect.x, rect.height)
                screen.blit(self.back, area, area)
                self.draw_row(screen, number, place, index)
                changed.append(area)
            elif new_image and place[1] == 'face':
                spot = self.draw_row_cup(screen, number, place[0], index)
                if spot is not None:
                    changed.append(spot)
        return changed

    def row_state(self, number, t, width):
        ''' Where a line is at t, which side and how high (x, side, height) ; None : not come yet '''
        rect = self.row_rects[number]
        arrive = ease((t - number * 0.04) / 0.35)
        if arrive <= 0:
            return None
        x = rect.x + int((1 - arrive) * (width - rect.x))
        turn = (t - self.flip_at[number]) / 0.35
        side = 'back' if turn < 0.5 else 'face'
        height = rect.height
        if 0 < turn < 1:
            height = max(2, int(rect.height * max(0.05, abs(math.cos(math.pi * turn)))))
        return (x, side, height)

    def draw_row(self, screen, number, place, cup_index):
        x, side, height = place
        rect = self.row_rects[number]
        picture = self.backs[number] if side == 'back' else self.faces[number]
        if height != rect.height:
            screen.blit(pygame.transform.scale(picture, (rect.width, height)), (x, rect.centery - height // 2))
            return
        screen.blit(picture, (x, rect.y))
        if side == 'face':
            self.draw_row_cup(screen, number, x, cup_index)

    def draw_row_cup(self, screen, number, x, cup_index):
        row = self.rows[number]
        rect = self.row_rects[number]
        cup_size, (cx, cy) = self.row_cup_place(rect.height)
        frames = self.small_cups.get((row['cup'], cup_size, LINE_FIRST if row['first'] else LINE))
        if not frames:
            return None
        frame = frames[cup_index]
        spot = frame.get_rect(center=(x + cx, rect.y + cy))
        screen.blit(frame, spot)
        return spot

    def tick_buttons(self, screen, t, under):
        '''
        The buttons : all of them while they come (or another one chosen), then only the one chosen
        breathing ; under : what is under them (the back, the still screen)
        '''
        if not self.buttons or t < self.buttons_at:
            return []
        arrived = t >= self.buttons_at + 0.12 * (len(self.buttons) - 1) + 0.45
        if not arrived or self.buttons_dirty or not self.buttons_shown:
            self.buttons_shown = arrived
            self.buttons_dirty = False
            area = self.button_area()
            screen.blit(under, area, area)
            self.draw_buttons(screen, t)
            return [area]
        zone = self.zones.get(self.buttons[self.selected][0])
        if zone is None:
            return []
        area = zone.inflate(int(zone.width * 0.05) + self.board.size(12), int(zone.height * 0.05) + self.board.size(12))
        screen.blit(under, area, area)
        self.draw_buttons(screen, t, only=self.selected)
        return [area]

    def draw_all(self, t):
        ''' The whole screen at a moment (the trials out of the borne) '''
        screen = self.display.screen
        screen.blit(self.back, (0, 0))
        self.draw_winner(screen, t)
        self.draw_rows(screen, t)
        self.draw_confetti(screen, t, self.regions()[0])
        self.draw_buttons(screen, t)

    def draw_rows(self, screen, t):
        width = screen.get_width()
        for number in range(len(self.rows)):
            place = self.row_state(number, t, width)
            if place is not None:
                self.draw_row(screen, number, place, int(t / CUP_FRAME) % 9)

    def flight(self, area, side, power, spread, t):
        '''
        Where a piece thrown from a bottom corner of area is after t seconds : up and across to the
        other side over the cup, slowed by the air, then falling slowly ; None before its throw
        '''
        if t < 0:
            return None
        board = self.board
        cup_x, cup_y = board.point(*self.cup_at)
        x0 = area.x + area.width * (0.06 if side == 0 else 0.94)
        y0 = area.bottom
        top = cup_y - board.size(self.cup_width * 0.55)          # where they cross
        rise = 0.75 * power                                     # seconds to the top
        gravity = 2 * (y0 - top) / (rise * rise)
        up = gravity * rise
        fall = board.size(430)                                  # their slow fall (pixels a second)
        turn = (up + fall) / gravity
        if t < turn:
            y = y0 - up * t + gravity * t * t / 2
        else:
            y = y0 - up * turn + gravity * turn * turn / 2 + fall * (t - turn)
        drag = 1.6
        # (they stop across, at a quarter of the other side : the air)
        reach = (cup_x - x0) * (1.55 + spread * 3) * drag
        x = x0 + reach * (1 - math.exp(-drag * t)) / drag
        return x, y

    def draw_confetti(self, screen, t, area):
        ''' The two handfuls of confetti and the streamers over the winner's side (none without a winner) '''
        start = self.reveal + 0.15
        if not self.winners or not start <= t < start + BURST_TIME:
            return []
        board = self.board
        drawn = []
        since = t - start
        size = board.size(14)
        # (only over the winner's side : the rest is not drawn again, a piece would stay on it)
        clip = screen.get_clip()
        screen.set_clip(area)
        for side, power, spread, phase, color, flutter in self.confetti:
            spot = self.flight(area, side, power, spread, since)
            if spot is None:
                continue
            x, y = spot
            x += board.size(26) * math.sin(phase + since * 5 * flutter) * min(1.0, since)
            if area.y < y < area.bottom - size:
                width = max(2, int(board.size(12) * abs(math.sin(phase + since * 9 * flutter))))
                drawn.append(screen.fill(color, (int(x), int(y), width, size)))
        for side, power, spread, phase, color in self.streamers:
            # (a streamer : its last places, no longer than a hand : straight lines when it flies fast)
            points = []
            length = 0.0
            for step in range(14):
                spot = self.flight(area, side, power, spread, since - step * 0.03)
                if spot is None:
                    break
                point = (int(spot[0] + board.size(18) * math.sin(phase + (since - step * 0.03) * 11)), int(spot[1]))
                if points:
                    length += math.hypot(point[0] - points[-1][0], point[1] - points[-1][1])
                    if length > board.size(170):
                        break
                points.append(point)
            if len(points) > 1:
                drawn.append(pygame.draw.lines(screen, color, False, points, max(2, board.size(5))).inflate(4, 4).clip(area))
        screen.set_clip(clip)
        return [rect for rect in drawn if rect.width > 0 and rect.height > 0]

    def draw_suspense(self, screen, t):
        ''' Before the winner : a « ? » beating where his cup will open '''
        board = self.board
        self.draw_pulse(screen, 1 + 0.04 * math.sin(t * 7), board.point(*self.cup_at))
        self.draw_suspense_text(screen)

    def draw_suspense_text(self, screen):
        board = self.board
        text = self.lang.translate('end-suspense') if self.winners else ''
        if text:
            board.text(screen, text, 60, (200, 200, 200), center=board.point(*self.name_at))

    def draw_pulse(self, screen, pulse, center):
        board = self.board
        radius = board.size(self.cup_width * 0.4 * pulse)
        cshapes.circle(screen, (40, 40, 50), center, radius)
        cshapes.circle(screen, (90, 90, 100), center, radius, board.size(6))
        board.text(screen, '?', int(220 * pulse), (110, 110, 120), center=center)

    def draw_winner(self, screen, t):
        board = self.board
        center = board.point(*self.cup_at)
        if t < self.reveal:
            self.draw_suspense(screen, t)
            return
        grow = back_ease((t - self.reveal) / 0.6)
        if self.big_cup:
            frame = self.big_cup[int(t / CUP_FRAME) % 9]
            if grow < 0.999:
                frame = self.big_alpha
                size = (max(2, int(frame.get_width() * grow)), max(2, int(frame.get_height() * grow)))
                frame = pygame.transform.scale(frame, size)
            screen.blit(frame, frame.get_rect(center=center))
        shown = ease((t - self.reveal - 0.3) / 0.4)
        if shown <= 0:
            return
        lift = int(board.size(40) * (1 - shown))
        if len(self.winners) == 1:
            row = self.winners[0]
            board.text(screen, self.lang.translate('end-winner'), 46, GOLD, center=board.point(*self.label_at))
            name_x, name_y = board.point(self.name_at[0] + 50, self.name_at[1])
            rect = board.fit_text(screen, row['name'], 150, WHITE, board.size(560), center=(name_x, name_y + lift))
            center, radius = (rect.left - board.size(80), name_y + lift), board.size(60)
            board.avatar(screen, row['avatar'], center, radius, row['color'], board.size(9))
            row['big_face'] = pygame.Rect(center[0] - radius, center[1] - radius, radius * 2, radius * 2)
            for index, (label, value) in enumerate(row['columns']):
                if ease((t - self.reveal - 0.5 - index * 0.1) / 0.3) <= 0:
                    continue
                x = self.cup_at[0] - 200 + index * 200
                chip = board.rect(x - 90, self.chips_y, 180, 120)
                cshapes.rect(screen, (40, 40, 48), chip, border_radius=board.size(20))
                if index == 2:
                    cshapes.rect(screen, row['color'], chip, board.size(4), border_radius=board.size(20))
                board.fit_text(screen, value, 60, WHITE, chip.width - board.size(12), center=(chip.centerx, chip.y + board.size(45)))
                board.fit_text(screen, label, 28, GREY, chip.width - board.size(12), center=(chip.centerx, chip.y + board.size(95)))
        elif self.winners:
            board.text(screen, self.lang.translate('end-tie'), 46, GOLD, center=board.point(*self.label_at))
            names = ' · '.join(row['name'] for row in self.winners)
            board.fit_text(screen, names, 110, WHITE, board.size(780), center=(center[0], board.point(*self.name_at)[1] + lift))
            count = len(self.winners)
            for index, row in enumerate(self.winners[:6]):
                x = self.cup_at[0] + (index - (min(count, 6) - 1) / 2) * 130
                center, radius = board.point(x, self.chips_y + 60), board.size(50)
                board.avatar(screen, row['avatar'], center, radius, row['color'], board.size(7))
                row['big_face'] = pygame.Rect(center[0] - radius, center[1] - radius, radius * 2, radius * 2)
        else:
            board.fit_text(screen, self.nowinner_text, 90, WHITE, board.size(780), center=(center[0], board.point(*self.name_at)[1] + lift))

    def draw_buttons(self, screen, t, only=None):
        ''' The buttons (only : that one alone, the others where they are) '''
        board = self.board
        self.zones = {}
        if t < self.buttons_at:
            return
        count = len(self.buttons)
        gap = 20
        width = (self.buttons_w - gap * (count - 1)) / count
        # The same size of text for all of them : the one of the longest
        size = 46
        longest = board.rect(0, 0, width, 1).width - board.size(34)
        texts = [text for name, text in self.buttons if name != 'note']
        while size > 12 and max(self.display.get_font(board.size(size)).size(text)[0] for text in texts) > longest:
            size -= 2
        for index, (name, text) in enumerate(self.buttons):
            arrive = ease((t - self.buttons_at - index * 0.12) / 0.45)
            if arrive <= 0:
                continue
            x = self.buttons_x + index * (width + gap)
            y = self.buttons_y + (1 - arrive) * 160
            rect = board.rect(x, y, width, self.button_h)
            if name == 'note':
                if only is None:
                    board.fit_text(screen, text, 36, GREY, rect.width, center=rect.center)
                continue
            self.zones[name] = board.rect(x, self.buttons_y, width, self.button_h)
            if only is not None and index != only:
                continue
            chosen = index == self.selected and self.media_at is None
            # (Rejouer green all the time looked chosen when it was not)
            fill = BUTTON_GO if chosen else BUTTON
            if chosen:
                pulse = 0.03 * math.sin(t * 4)
                rect = rect.inflate(int(rect.width * pulse), int(rect.height * pulse))
            cshapes.rect(screen, fill, rect, border_radius=rect.height // 2)
            if chosen:
                cshapes.rect(screen, GOLD, rect, board.size(5), border_radius=rect.height // 2)
            board.text(screen, text, size, WHITE, center=rect.center)

    def tick_still(self, t):
        '''
        Once still : the cups (their images) and the button chosen drawn again, nothing else
        '''
        screen = self.display.screen
        index = int(t / CUP_FRAME) % 9
        changed = []
        if index != self.cup_index:
            self.cup_index = index
            if self.big_cup:
                screen.blit(self.big_cup[index], self.big_spot)
                changed.append(self.big_spot)
            for number in range(len(self.rows)):
                spot = self.draw_row_cup(screen, number, self.row_rects[number].x, index)
                if spot is not None:
                    changed.append(spot)
        # The button chosen breathing (the back under the buttons : nothing else there)
        changed += self.tick_buttons(screen, t, self.back)
        changed += self.tick_medias(screen)
        if changed:
            self.display.update_screen(rect_array=changed)

    # ------------------------------------------------------------------ an online game
    def tick_medias(self, screen):
        '''
        The show over, in an online game : the webcams of the players of the other bornes on their avatars
        (ringed with green : heard), and the buttons which cut the webcam, the microphone, the voices. What changed
        '''
        display = self.display
        if display.game_type != 'online':
            return []
        if not self.media_faces:
            for number, row in enumerate(self.rows):
                if row['name'] not in (display.remote_players or ()):
                    continue
                rect = self.row_rects[number]
                self.media_faces.append((row['name'], row['face'].move(rect.topleft)))
                if 'big_face' in row:
                    self.media_faces.append((row['name'], row['big_face']))
        medias, changed = display.medias, []
        winner = next((row['name'] for row in self.winners), None)
        for index, (name, disc) in enumerate(self.media_faces):
            if not medias.shown_on(name, winner):
                continue
            picture, number = medias.picture(name, disc.size, disc=True)
            state = (number, medias.talking(name))
            if state == self.media_shown.get(index, (0, False)):
                continue
            self.media_shown[index] = state
            wide = max(3, disc.width // 18)
            zone = disc.inflate(wide * 4, wide * 4).clip(screen.get_rect())
            screen.blit(self.still, zone, zone)
            if picture is not None:
                screen.blit(picture, disc)
            if state[1]:
                cshapes.circle(screen, cmodern.TALKING_COLOR, disc.center, disc.width // 2 + wide, wide)
            changed.append(zone)
        buttons = display.emotes.media_buttons()
        if self.media_at not in buttons:
            self.media_at = None
        state = (buttons, self.media_at)
        if state != self.media_state:
            self.media_state = state
            side = self.board.size(96)
            self.media_buttons = {}
            # (one under the other : no hole for a webcam or a microphone which this borne has not)
            for place, name in enumerate(list(buttons) + [None] * (3 - len(buttons))):
                rect = pygame.Rect(self.board.point(40, 120 + place * 120), (side, side))
                screen.blit(self.still, rect, rect)
                changed.append(rect)
                if name in buttons:
                    cmedias.draw_button(screen, rect, name, buttons[name], display.file_class)
                    if name == self.media_at:
                        cshapes.circle(screen, GOLD, rect.center, side // 2, self.board.size(7))
                    self.media_buttons[name] = rect
        return changed

    def media_chosen(self, key):
        ''' An input for the buttons of the webcam, the microphone, the voices : done, True '''
        name = None
        if isinstance(key, tuple):
            name = next((name for name, rect in self.media_buttons.items() if rect.collidepoint(key[0], key[1])), None)
        elif isinstance(key, str):
            name = self.media_at if key in ENTER_KEYS else cemotes.CORNER_KEYS.get(key)
        if name not in self.media_buttons:
            return False
        self.display.medias.toggle(name)
        return True

    def button_area(self):
        if not self.buttons:
            return None
        rect = self.board.rect(self.buttons_x, self.buttons_y, self.buttons_w, self.button_h)
        rect = rect.inflate(self.board.size(60), self.board.size(30))
        # (down to the bottom : they come from under the screen)
        bounds = self.display.screen.get_rect()
        rect.height = bounds.bottom - rect.y
        return rect.clip(bounds)

    def choose(self, index):
        ''' Another button chosen (a name : one of the webcam, the microphone, the voices) : all the buttons drawn again at the next image '''
        self.moved = True
        self.media_at = index if isinstance(index, str) else None
        if self.media_at is None:
            self.selected = index
        self.buttons_dirty = True
        if self.still is not None:
            self.tick_buttons(self.display.screen, self.now(), self.back)
            self.display.update_screen(rect_array=[self.button_area()])
