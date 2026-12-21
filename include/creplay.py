'''
Another game in the same room, once an online game is over : « Rejouer » (the same game) or « Changer de
jeu » on the screen of the winner. One borne proposes it ; the others accept it by themselves after
ACCEPT_AFTER seconds, or leave ; the borne which proposed it starts it once everybody is ready.

Replay : the state of the room, asked every second in the background from the end of the game until the
next one ; Panel : its window, over the screen shown.
'''

import math
import threading
import time

import pygame
from include import cshapes

from include import cendscreen
from include import cmodern
from include.cscreen import ARROW_KEYS, ENTER_KEYS, CONTINUE_KEYS, ESCAPE_KEYS, BACK_KEYS

PERIOD = 1.0            # seconds between two questions to the server
ACCEPT_AFTER = 10       # seconds before a proposal is accepted without an answer
START_ANYWAY = 30       # seconds before the game starts without those who said nothing (a borne frozen)
GIVE_UP = 90            # seconds after which a proposal which does not start is given up


class Replay:
    '''
    The room after a game. phase() : 'unknown' (not asked yet), 'idle', 'choosing' (another borne chooses a
    game), 'vote' (proposal of another borne, not answered yet), 'waiting' (accepted, or proposed by this
    one), 'started', 'alone' (nobody left), 'players' (the game cannot be played by those who are left),
    'closed' (the room is closed, or the server lost), 'old' (the server, or a borne, of before : no other
    game in the room)
    '''
    def __init__(self, logs, client, epoch=0):
        self.logs = logs
        self.client = client
        self.epoch = epoch          # the last proposal played (or 0)
        self.seen = None            # the last answer of the server
        self.lost = False
        self.asking = threading.RLock()
        self.vote = None            # (epoch, when it was seen)
        self.allowed = None         # the proposal of this borne : number of players -> bool
        self.refused = False
        self.running = True
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    # ------------------------------------------------------------------ the server
    def ask(self, request, **values):
        ''' A request of the replay : its error, None if it was accepted '''
        with self.asking:
            if self.lost:
                return 'LOST'
            try:
                self.seen = self.client.replay(request, **values)
            except Exception as error:    # pylint: disable=broad-except
                self.logs.warning(f"Online game : the room is lost ({error})")
                self.lost = True
                return 'LOST'
            return self.seen.get('ERROR')

    def run(self):
        while self.running and not self.lost:
            started = time.monotonic()
            self.ask('REPLAY_STATUS')
            try:
                self.follow()
            except Exception as error:    # pylint: disable=broad-except
                self.logs.error(f"Online game : state of the room not understood ({error})")
                self.lost = True
            if self.phase() == 'started':
                return
            time.sleep(max(0.1, PERIOD - (time.monotonic() - started)))

    def follow(self):
        ''' What this borne does by itself : accept a proposal, start its own '''
        seen = self.seen
        if self.lost or seen is None or seen.get('STATE') != 'VOTE':
            self.vote = None
            return
        if self.vote is None or self.vote[0] != seen['EPOCH']:
            self.vote = (seen['EPOCH'], time.monotonic())
        waited = time.monotonic() - self.vote[1]
        me = self.me()
        if not me.get('PROPOSER'):
            if not me.get('READY') and waited >= ACCEPT_AFTER:
                self.accept()
            return
        members = seen['MEMBERS']
        late = waited > START_ANYWAY
        if len(members) < 2 or not (late or all(member['READY'] for member in members)):
            return
        count = sum(len(member['PLAYERS']) for member in members if member['READY'])
        if self.allowed is not None and not self.allowed(count):
            self.refused = True
            return
        self.ask('REPLAY_START', EPOCH=seen['EPOCH'], KICK_PENDING=late)

    def accept(self):
        seen = self.seen or {}
        return self.ask('REPLAY_ACCEPT', EPOCH=seen.get('EPOCH'))

    def choose(self, choosing=True):
        return self.ask('REPLAY_CHOOSE', CHOOSING=choosing)

    def decline(self):
        ''' The proposal does not suit : given up for all the room, this borne chooses another game '''
        return self.ask('REPLAY_DECLINE', EPOCH=(self.seen or {}).get('EPOCH'), CHOOSING=True)

    def propose(self, game, options, nb_sets, order, allowed):
        self.allowed = allowed
        error = self.ask('REPLAY_PROPOSE', PROPOSAL={'GAME': game, 'OPTIONS': options, 'NBSETS': int(nb_sets), 'ORDER': order})
        if error is None:
            self.vote = (self.seen['EPOCH'], time.monotonic())
        return error

    def stop(self):
        self.running = False
        # (the end of the question under way : the connection is used by the game again)
        self.thread.join(timeout=15)

    # ------------------------------------------------------------------ the state
    def me(self):
        return next((member for member in (self.seen or {}).get('MEMBERS', []) if member.get('YOU')), {})

    def phase(self):
        seen = self.seen
        if self.lost:
            return 'closed'
        if seen is None:
            return 'unknown'
        state = seen.get('STATE')
        if state == 'STARTED' and seen.get('EPOCH', 0) > self.epoch:
            return 'started'
        if state not in ('IDLE', 'VOTE', 'STARTED') or seen.get('ERROR') == 'UNKNOWN_REQUEST':
            return 'closed'
        if self.refused:
            return 'players'
        if len(seen.get('MEMBERS', [])) < 2:
            return 'alone'
        if not seen.get('SUPPORTED') or not self.me():
            return 'old'
        if state == 'VOTE':
            if self.vote is not None and time.monotonic() - self.vote[1] > GIVE_UP:
                return 'closed'
            return 'waiting' if self.me().get('READY') else 'vote'
        if any(member.get('CHOOSING') and not member.get('YOU') for member in seen['MEMBERS']):
            return 'choosing'
        return 'idle'

    def left(self):
        ''' Seconds left to answer a proposal '''
        return ACCEPT_AFTER if self.vote is None else max(0, int(ACCEPT_AFTER - (time.monotonic() - self.vote[1]) + 0.99))

    def who(self, mark):
        ''' The player who proposes (PROPOSER) or chooses (CHOOSING) : the first one of its borne '''
        names = next((member.get('PLAYERS') for member in (self.seen or {}).get('MEMBERS', []) if member.get(mark)), None)
        return names[0] if names else '?'

    def players(self):
        ''' The players of the bornes still in the room '''
        return [name for member in (self.seen or {}).get('MEMBERS', []) for name in member.get('PLAYERS', [])]

    def wanted(self):
        ''' The room asks for something : the screen shown (statistics) goes back to the winner '''
        return self.phase() in ('vote', 'choosing', 'waiting', 'started')


def game_label(display, game):
    ''' The name of a game as the menus say it '''
    game = str(game or '').replace(' ', '_')
    name = display.lang.translate(f'{game}-name')
    return game.replace('_', ' ') if name == f'{game}-name' else name


class Panel:
    '''
    A window over the screen shown, which follows the room (run), or asks a question (ask)
    '''
    def __init__(self, display, replay):
        self.display = display
        self.lang = display.lang
        self.replay = replay
        self.under = display.screen.copy()
        self.board = cmodern.ModernBoard(display)
        self.board.setup_scale()
        self.selected = None
        self.names = None
        self.zones = {}
        self.drawn = None

    # ------------------------------------------------------------------ what it says
    def words(self, phase):
        ''' (title, lines, buttons) of a state of the room '''
        say = self.lang.translate
        leave = ('leave', say('back-to-menu'))
        proposal = (self.replay.seen or {}).get('PROPOSAL') or {}
        game = game_label(self.display, proposal.get('GAME'))
        if int(proposal.get('NBSETS') or 1) > 1:
            game = f"{game} · {proposal['NBSETS']} {say('set')}s"
        if phase == 'vote':
            return (say('online-replay-asked').replace('{name}', self.replay.who('PROPOSER')),
                    [(game, 'big'), (str(self.replay.left()), 'count'), (say('online-replay-auto'), 'small')],
                    [leave, ('change', say('online-replay-change')), ('accept', say('online-replay-accept'))])
        if phase == 'waiting':
            lines = [(game, 'big')]
            for member in (self.replay.seen or {}).get('MEMBERS', []):
                state = say('online-replay-ready' if member.get('READY') else 'online-replay-not-yet')
                lines.append((f"{', '.join(member.get('PLAYERS', []))} : {state}", 'ready' if member.get('READY') else 'small'))
            # The time left to those who have not answered (they accept by themselves at the end)
            lines.insert(1, (str(self.replay.left()), 'count'))
            return say('online-replay-waiting'), lines, [leave, ('change', say('online-replay-change'))]
        return (say('online-replay-choosing').replace('{name}', self.replay.who('CHOOSING')),
                [(say('online-replay-choosing-help'), 'small')], [leave])

    # ------------------------------------------------------------------ the drawing
    def draw(self, title, lines, buttons, waiting=False):
        names = [name for name, _ in buttons]
        if names != self.names:
            # Other buttons : the last one chosen (going on) ; while waiting : none, one more press on
            # Valider must not leave the room nor give the proposal up (an arrow chooses one)
            self.names = names
            self.selected = None if waiting else names[-1]
        content = (title, tuple(lines), tuple(buttons), self.selected)
        if content == self.drawn:
            return
        self.drawn = content
        board = self.board
        screen = self.display.screen
        heights = {'big': 86, 'count': 170}
        body = sum(heights.get(look, 54) for _, look in lines)
        width = 960 if board.portrait else 1120
        height = 130 + body + 40 + 110 + 40
        box = board.rect((board.W - width) / 2, (board.H - height) / 2, width, height)
        veil = pygame.Surface(screen.get_size()).convert()
        veil.set_alpha(150)
        screen.blit(self.under, (0, 0))
        screen.blit(veil, (0, 0))
        cshapes.rect(screen, cendscreen.LINE, box, border_radius=board.size(34))
        cshapes.rect(screen, cendscreen.GOLD, box, board.size(4), border_radius=board.size(34))
        inside = box.width - board.size(80)
        top = box.y + board.size(75)
        board.fit_text(screen, title, 54, cendscreen.WHITE, inside, center=(box.centerx, top))
        top += board.size(65)
        for text, look in lines:
            step = heights.get(look, 54)
            if look == 'count':
                self.countdown((box.centerx, top + board.size(step / 2)), int(text))
                top += board.size(step)
                continue
            color = {'big': cendscreen.GOLD, 'ready': (90, 220, 120)}.get(look, (205, 205, 210))
            board.fit_text(screen, text, 62 if look == 'big' else 38, color, inside, center=(box.centerx, top + board.size(step / 2)))
            top += board.size(step)
        self.zones = {}
        gap = board.size(24)
        button_w = min(board.size(560), (inside - gap * (len(buttons) - 1)) // len(buttons))
        left = box.centerx - (button_w * len(buttons) + gap * (len(buttons) - 1)) // 2
        for index, (name, text) in enumerate(buttons):
            zone = pygame.Rect(left + index * (button_w + gap), box.bottom - board.size(140), button_w, board.size(100))
            self.zones[name] = zone
            chosen = name == self.selected
            cshapes.rect(screen, cendscreen.BUTTON_GO if chosen else cendscreen.BUTTON, zone, border_radius=zone.height // 2)
            if chosen:
                cshapes.rect(screen, cendscreen.GOLD, zone, board.size(5), border_radius=zone.height // 2)
            board.fit_text(screen, text, 44, cendscreen.WHITE, zone.width - board.size(50), center=zone.center)
        self.display.update_screen()

    def countdown(self, center, left):
        ''' The seconds left in a ring which empties '''
        board, screen = self.board, self.display.screen
        radius, width = board.size(70), max(2, board.size(12))
        pygame.draw.circle(screen, (62, 62, 70), center, radius, width)
        # (small discs along the arc : pygame's thick arcs have holes)
        steps = int(120 * min(1.0, left / ACCEPT_AFTER))
        for step in range(steps + 1 if steps else 0):
            angle = math.radians(-90 + step * 3)
            spot = (center[0] + (radius - width / 2) * math.cos(angle), center[1] + (radius - width / 2) * math.sin(angle))
            pygame.draw.circle(screen, cendscreen.GOLD, spot, width / 2)
        board.fit_text(screen, str(left), 76, cendscreen.WHITE, radius * 2 - board.size(40), center=center)

    def restore(self):
        ''' The screen it covered, as it was '''
        self.display.screen.blit(self.under, (0, 0))
        self.display.update_screen()

    # ------------------------------------------------------------------ the answers
    def read(self, buttons, timeout=0, waiting=False):
        ''' The button chosen, None : nothing yet '''
        names = [name for name, _ in buttons]
        options = {'timeout': timeout} if timeout else {}
        key = self.display.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'TOGGLEFULLSCREEN', 'BACKUPBUTTON', 'GAMEBUTTON',
                                                          'PLAYERBUTTON', 'single-click'], **options)
        if not key:
            return None
        if key in ARROW_KEYS:
            if self.selected is None:
                self.selected = names[0]
                return None
            places = [(index, self.zones.get(name)) for index, name in enumerate(names)]
            self.selected = names[self.display.spatial_step(places, names.index(self.selected), key)]
            return None
        clicked = self.display.is_clicked(self.zones, key)
        if clicked:
            return clicked
        if key in ENTER_KEYS:
            return self.selected
        if key in CONTINUE_KEYS and not waiting:
            return names[-1]
        if key in ESCAPE_KEYS + BACK_KEYS:
            return names[0]
        return None

    def run(self):
        '''
        Follows the room : 'started', 'leave' (the player goes back to the menus), 'change' (the proposal
        given up, this borne chooses another game), or the state which ends
        the window ('idle', 'alone', 'players', 'closed')
        '''
        hook, self.display.idle_hook = self.display.idle_hook, None
        try:
            while True:
                phase = self.replay.phase()
                if phase not in ('vote', 'waiting', 'choosing', 'unknown'):
                    self.restore()
                    return phase
                if phase == 'unknown':
                    time.sleep(0.05)
                    continue
                title, lines, buttons = self.words(phase)
                waiting = phase != 'vote'
                self.draw(title, lines, buttons, waiting)
                answer = self.read(buttons, timeout=200, waiting=waiting)
                if answer == 'leave':
                    return 'leave'
                if answer == 'accept':
                    self.replay.accept()
                # (refused : the game starts, or another borne chooses already)
                if answer == 'change' and self.replay.decline() is None:
                    self.restore()
                    return 'change'
        finally:
            self.display.idle_hook = hook

    def ask(self, title, lines, buttons):
        ''' A question : the name of the button chosen (the first one : Retour) '''
        while True:
            self.draw(title, lines, buttons)
            answer = self.read(buttons)
            if answer is not None:
                return answer
