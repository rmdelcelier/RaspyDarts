"""
The ghost of a player (Choix des joueurs > Ajouter un robot > Robot d'un joueur) : a player of the
computer who throws as this player does, his own mistakes replayed.

Each dart of a player (not of the computer) is recorded with what he aimed at : the segments the game
lights to be hit (Raspberry.target_leds, set before the dart : a target, a finish...), the one nearest
to where the dart landed. A game which lights nothing (301, 501... : he aims where he wants, mostly the
big segments) : the dart is recorded as thrown freely ('*'), what it gives is learnt as it is (how
often the triple 20, the 1, the 5, a miss... : his chances on each segment). Too many numbers lit (what
he aimed at is not known) : not recorded. Kept in ~/.raspydarts/ghosts/<player>.jsonl, the last ones.

What is learnt : for each ring aimed at (single, double, triple, bull), the darts as they landed
around it : how many segments beside (left, right), which ring (the same one, another, the bull,
missed). Several rings of the number lit (round the clock, Shanghai... : any of them counts) : the
number is aimed at ('N20'), not one of its rings, the dart kept as it landed (segments beside, ring).
The ghost aims at what the game lights (the highest number : its only ring lit, else the number) and
throws one of these darts again around it : his good and bad darts in their proportions. When the game lights nothing,
it throws one of his free darts again (each segment as often as he hit it), else at the triple 20.
"""

import hashlib
import json
import os
import random
import re
import unicodedata

from include import cpaths

MARK = '[GhosT]'
DIR_NAME = 'ghosts'
# Darts kept for each player, darts needed before his ghost can play
KEPT = 3000
NEEDED = 30
# A dart is recorded when the game lights at most this many numbers (else what was aimed is not known)
MOST_AIMED = 4
# The numbers of the board, clockwise from the top
BOARD = (20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5)
# A dart thrown freely (nothing lit : what was aimed at is not known)
FREE = '*'
# A place from the middle (for the nearest aim) : rings
RADIUS = {'DB': 0.0, 'SB': 1.0, 'T': 3.0, 'S': 2.5, 'D': 5.0, 'MISS': 6.0}
SEGMENT = re.compile(r'^([ESDT])?(\d{1,2}|B)')
# The number aimed at, any of its rings (several lit) : 'N20'
NUMBER = 'N'


# ------------------------------------------------------------------ the name of a ghost
def is_ghost(name):
    return str(name).startswith(MARK)


def source_of(name):
    '''
    The player of a ghost ('[GhosT]Rémi' : Rémi)
    '''
    return str(name)[len(MARK):] if is_ghost(name) else None


def ghost_name(player):
    return f"{MARK}{player}"


# ------------------------------------------------------------------ segments
def parse(segment):
    '''
    A segment of a dart or of a light : (ring, number) ; ring S, D, T, SB, DB or MISS ; None : not one
    '''
    text = str(segment or '').strip().upper()
    if not text:
        return None
    if text == 'MISS':
        return ('MISS', None)
    if text in ('SB', 'DB', 'B', 'SBULL', 'DBULL'):
        return ('DB' if text.startswith('D') else 'SB', 25)
    match = SEGMENT.match(text)
    if match is None:
        return None
    ring = {'E': 'S', None: 'S'}.get(match.group(1), match.group(1))
    if match.group(2) == 'B':
        return ('DB' if ring == 'D' else 'SB', 25)
    number = int(match.group(2))
    if number not in BOARD:
        return None
    return (ring, number)


def parse_aim(text):
    '''
    What was aimed at : a segment (parse) or a number, any of its rings ('N20' : ('N', 20))
    '''
    text = str(text or '').strip().upper()
    if text.startswith(NUMBER) and text[1:].isdigit() and int(text[1:]) in BOARD:
        return (NUMBER, int(text[1:]))
    return parse(text)


def ring_aimed(targets, number):
    '''
    What is aimed at on this number among the segments lit : its only ring lit, the number (several
    lit : any counts), the bull
    '''
    rings = [target for target in targets if target[1] == number]
    if number != 25 and len(rings) > 1:
        return (NUMBER, number)
    return choose_aim(rings)


def text_of(ring, number):
    if ring in ('SB', 'DB', 'MISS'):
        return ring
    return f"{ring}{number}"


def lit(target_leds):
    '''
    The segments lit by the game ('T20#red|S20$|...') : [(ring, number)]
    '''
    found = []
    for part in str(target_leds or '').split('|'):
        segment = parse(part.split('#')[0].strip(' $*'))
        if segment is not None and segment[0] != 'MISS' and segment not in found:
            found.append(segment)
    return found


def sector_gap(first, second):
    '''
    Segments from one number to the other, clockwise (-10 to 9)
    '''
    gap = (BOARD.index(second) - BOARD.index(first)) % 20
    return gap - 20 if gap >= 10 else gap


def distance(aim, hit):
    if hit[0] == 'MISS':
        return 99
    bull = aim[0] in ('SB', 'DB') or hit[0] in ('SB', 'DB')
    around = 0 if bull else abs(sector_gap(aim[1], hit[1]))
    return around + abs(RADIUS[aim[0]] - RADIUS[hit[0]])


def aimed(target_leds, hit):
    '''
    What the player aimed at, from the segments lit : the one nearest to his dart ; None : not known
    (nothing lit, too many numbers)
    '''
    targets = lit(target_leds)
    if not targets or len({number for _ring, number in targets}) > MOST_AIMED:
        return None
    if hit[0] == 'MISS':
        # Missed : what a ghost would have aimed at
        return ring_aimed(targets, choose_aim(targets)[1])
    # The number nearest to the dart, then what is aimed at on it : its only ring lit, else the number
    # (the single, the double and the triple lit : a single 20 is not a triple missed)
    nearest = min(targets, key=lambda target: distance(target, hit))[1]
    return ring_aimed(targets, nearest)


def choose_aim(targets):
    '''
    What a ghost aims at among the segments lit : the highest number, its triple first ; nothing lit :
    the triple 20
    '''
    if not targets:
        return ('T', 20)
    order = {'T': 0, 'DB': 0, 'D': 1, 'SB': 1, 'S': 2}
    return min(targets, key=lambda target: (-(target[1] or 0), order.get(target[0], 3)))


# ------------------------------------------------------------------ the darts of a player
def ghost_dir():
    return os.path.join(cpaths.user_dir(), DIR_NAME)


def file_of(player):
    key = str(player).casefold()
    plain = unicodedata.normalize('NFKD', key).encode('ascii', 'ignore').decode()
    readable = re.sub(r'[^a-z0-9]+', '_', plain).strip('_')[:20] or 'joueur'
    return os.path.join(ghost_dir(), f"{readable}-{hashlib.md5(key.encode('utf-8')).hexdigest()[:8]}.jsonl")


def record(player, target_leds, dart, logs=None):
    '''
    A dart of a player kept with what he aimed at (if it is known)
    '''
    hit = parse(dart)
    if hit is None or not player or is_ghost(player):
        return
    if not lit(target_leds):
        # Nothing lit : thrown freely (301, 501...)
        aim_text = FREE
    else:
        aim = aimed(target_leds, hit)
        if aim is None:
            return
        aim_text = text_of(*aim)
    try:
        os.makedirs(ghost_dir(), exist_ok=True)
        path = file_of(player)
        with open(path, 'a', encoding='utf-8') as file:
            file.write(json.dumps([aim_text, text_of(*hit)]) + '\n')
        # A player linked to an account of RaspyHub : sent there for his robot (include/craspyhubrobots.py)
        from include import craspyhubrobots    # pylint: disable=import-outside-toplevel
        craspyhubrobots.queue(player, aim_text, text_of(*hit))
        # Now and then : the oldest ones left out
        if os.path.getsize(path) > KEPT * 40:
            darts = read(player)
            with open(f"{path}.tmp", 'w', encoding='utf-8') as file:
                file.writelines(json.dumps(item) + '\n' for item in darts[-KEPT:])
            os.replace(f"{path}.tmp", path)
    except OSError as error:
        if logs is not None:
            logs.warning(f"Ghost : dart of {player} not kept ({error})")


def read(player, path=None):
    '''
    The darts kept of a player : [[aimed, hit]], the oldest first (path : another file, a robot of RaspyHub)
    '''
    darts = []
    try:
        with open(path or file_of(player), encoding='utf-8') as file:
            for line in file:
                try:
                    item = json.loads(line)
                except ValueError:
                    continue
                if isinstance(item, list) and len(item) == 2 and (item[0] == FREE or parse_aim(item[0])) and parse(item[1]):
                    darts.append(item)
    except OSError:
        return []
    return darts[-KEPT:]


def count(player):
    return len(read(player))


def robot_file(player):
    '''
    The darts of a robot added from RaspyHub (include/craspyhubrobots.py) of this name, None : a player
    of the borne
    '''
    from include import craspyhubrobots    # pylint: disable=import-outside-toplevel
    robot = craspyhubrobots.robot_of(player)
    return craspyhubrobots.darts_file(robot['uid']) if robot else None


# ------------------------------------------------------------------ the ghost throwing
class Ghost:
    '''
    The darts of a player turned into his ways around what he aims at
    '''

    def __init__(self, player):
        self.player = player
        # For each ring aimed at : [(segments beside, ring it landed in or 'same')] ; a number (any ring) :
        # [(segments beside, ring it landed in)] ; the bull : the darts
        self.around = {'S': [], 'D': [], 'T': [], NUMBER: []}
        self.bull = []
        # The darts thrown freely (nothing lit) : as they landed
        self.free = []
        for aim_text, hit_text in read(player, robot_file(player)):
            if aim_text == FREE:
                self.free.append(hit_text)
                continue
            aim, hit = parse_aim(aim_text), parse(hit_text)
            if aim[0] in ('SB', 'DB'):
                self.bull.append(hit)
                continue
            if hit[0] in ('SB', 'DB', 'MISS'):
                self.around[aim[0]].append((0, hit[0]))
            else:
                self.around[aim[0]].append((sector_gap(aim[1], hit[1]), 'same' if hit[0] == aim[0] else hit[0]))
        self.all = [item for items in self.around.values() for item in items]
        if not self.all and self.free:
            # Only free darts (301, 501...) : his precision taken from them, as aimed at the triple 20
            # (where most of them go) : the segments beside, the ring
            for hit_text in self.free:
                hit = parse(hit_text)
                if hit[0] in ('SB', 'DB', 'MISS'):
                    self.all.append((0, hit[0]))
                elif abs(sector_gap(20, hit[1])) <= 3:
                    # (farther : aimed elsewhere, the triple 19...)
                    self.all.append((sector_gap(20, hit[1]), 'same' if hit[0] == 'T' else hit[0]))

    def ready(self):
        return len(self.all) + len(self.bull) + len(self.free) >= NEEDED

    def dart(self, target_leds):
        '''
        A dart of the ghost at what the game lights (else the triple 20) : its segment ('T20', 'SB', 'MISS')
        '''
        targets = lit(target_leds)
        if not targets and len(self.free) >= 10:
            # Nothing lit : one of his free darts again (each segment as often as he hits it)
            return random.choice(self.free)
        aim = ring_aimed(targets, choose_aim(targets)[1]) if targets else choose_aim(targets)
        if aim[0] in ('SB', 'DB'):
            if len(self.bull) >= 5:
                hit = random.choice(self.bull)
                return text_of(*hit)
            # Few darts at the bull : as precise as at the other rings
            pool = self.all or [(0, 'same')]
            gap, ring = random.choice(pool)
            if gap == 0 and ring == 'same':
                return aim[0]
            return text_of('S', BOARD[random.randrange(20)]) if ring != 'MISS' else 'MISS'
        pool = self.around.get(aim[0]) if len(self.around.get(aim[0], ())) >= 8 else self.all
        # A number aimed at (any ring) : a dart of another aim which landed in its ring, the single
        ring_of_aim = 'S' if aim[0] == NUMBER else aim[0]
        if not pool:
            return text_of(ring_of_aim, aim[1])
        gap, ring = random.choice(pool)
        if ring in ('SB', 'DB', 'MISS'):
            return ring
        number = BOARD[(BOARD.index(aim[1]) + gap) % 20]
        return text_of(ring_of_aim if ring == 'same' else ring, number)


_ghosts = {}


def dart(player, target_leds):
    '''
    A dart of the ghost of this player (his darts read once per game : see forget)
    '''
    if player not in _ghosts:
        _ghosts[player] = Ghost(player)
    return _ghosts[player].dart(target_leds)


def forget():
    '''
    A new game : the darts of the players read again (those of the last game counted)
    '''
    _ghosts.clear()
