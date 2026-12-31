"""
« Regarder » : a game being played online, watched from the list of the rooms (Partie en réseau). Its
players, their scores, the darts of the turn, the columns of a Cricket, read again every 2 seconds :

- from RaspyHub when the borne is linked to it (GET /live : with the images of the accounts) ;
- else from the server of the online games (/joueurs-salles, open to all).

Only what the bornes of the game tell of it : nothing is asked of them. No webcam nor microphone here :
the server of the games gives them to the bornes which play together only (include/cmedias.py is not used).
A player who stays anonymous is « Joueur 2 » (include/cspectator.py), without image.
"""
import os
import threading
import time

import pygame

from include import cbganim
from include import cpaths
from include import cshapes
from include import craspyhub
from include import cspectator
from include.cchat import draw_line
from include.cgranboardmenu import ask

# Seconds : between two readings (RaspyHub says its own, never under LEAST), the game no longer told by
# anybody before it is said to be over, without any answer before it is said
INTERVAL = 2
LEAST = 1
OVER = 7
SILENT = 8
MOST_PLAYERS = 12


def images_dir():
    return os.path.join(cpaths.user_dir(), 'online_avatars')


def image_of(row, known):
    '''
    The image of a player : the one of his account (RaspyHub : only if he is visible to the others), else
    the one of the game drawn from his name, None. known : {uid : (version, file)}, kept while watching
    '''
    from include import cavatars    # pylint: disable=import-outside-toplevel
    from include import craspyhubrobots    # pylint: disable=import-outside-toplevel
    if row.get('anonymous') or cspectator.ANONYMOUS_NAME.match(row['name']):
        return None
    avatar, uid = row.get('avatar'), row.get('uid')
    if isinstance(avatar, dict) and isinstance(uid, str) and uid.replace('-', '').isalnum():
        version = (avatar.get('kind'), avatar.get('ref'), avatar.get('version'))
        if uid not in known or known[uid][0] != version:
            target = os.path.join(images_dir(), f'watch-{uid}.png')
            os.makedirs(images_dir(), exist_ok=True)
            known[uid] = (version, craspyhubrobots.fetch_image(uid, avatar, None, target))
        if known[uid][1]:
            return known[uid][1]
    # (never the image chosen on this borne for a player of the same name : not him)
    return cavatars.Avatars().default_of(row['name'])


def readable(game):
    '''
    The state of a game as it is drawn, whatever its source : None when it cannot be read
    '''
    rows = game.get('players') if isinstance(game, dict) else None
    if not isinstance(rows, list) or not rows or not all(isinstance(row, dict) and row.get('name') for row in rows):
        return None

    def number(key):
        value = game.get(key)
        return value if isinstance(value, int) and not isinstance(value, bool) else 0

    players = [{'name': str(row['name']), 'score': None if row.get('score') is None else str(row['score']),
                'anonymous': bool(row.get('anonymous')), 'uid': row.get('uid'), 'avatar': row.get('avatar')}
               for row in rows[:MOST_PLAYERS]]
    darts = game.get('darts') if isinstance(game.get('darts'), list) else []
    state = {'players': players, 'round': number('round'), 'max_round': number('max_round'), 'set': number('set'),
             'max_sets': number('max_sets'), 'active': game.get('active') if isinstance(game.get('active'), int) else -1,
             'darts': ([str(dart or '') for dart in darts] + ['', '', ''])[:3], 'cricket': None}
    cricket = game.get('cricket')
    if isinstance(cricket, dict) and isinstance(cricket.get('targets'), list) and isinstance(cricket.get('marks'), list) \
            and len(cricket['marks']) >= len(players) \
            and all(isinstance(marks, list) and len(marks) == len(cricket['targets']) for marks in cricket['marks']):
        state['cricket'] = {'targets': [str(target) for target in cricket['targets']], 'marks': cricket['marks']}
    return state


class Reader:
    '''
    The game read again and again by a thread of its own, until stop(). state : what is shown (None : not
    known yet) ; names : its players when their scores are not told ; over ; silent (no answer)
    '''
    def __init__(self, screen, room):
        self.logs = screen.logs
        self.room, self.server = str(room.get('GAMENAME')), str(room.get('LOBBY_SERVER') or '').casefold()
        self.names = [str(name) for name in room.get('LOBBY_NAMES') or []]
        # The game : another one after « Changer de jeu » in the same room (told by RaspyHub : the name in
        # the list of the server may still be the first one)
        self.game, self.game_told = str(room.get('GAMETYPE') or '?'), False
        self.state = None
        self.over = False
        self.silent = False
        self.interval = INTERVAL
        self.images = {}
        self.stopped = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True, name='watch')
        self.thread.start()

    def stop(self):
        self.stopped.set()

    def from_raspyhub(self):
        ''' (answered, the game or None) '''
        if not craspyhub.linked():
            return False, None
        status, data = craspyhub.call('GET', '/live', craspyhub.game_version())
        if status != 200 or not isinstance(data.get('games'), list):
            return False, None
        try:
            self.interval = max(LEAST, float(data.get('interval') or INTERVAL))
        except (TypeError, ValueError):
            self.interval = INTERVAL
        found = next((game for game in data['games'] if isinstance(game, dict) and game.get('room') == self.room), None)
        if found is not None and found.get('game'):
            self.game, self.game_told = str(found['game']), True
        return True, found

    def from_server(self):
        ''' (answered, playing, the state or None) '''
        from include.crooms import active_rooms    # pylint: disable=import-outside-toplevel
        try:
            rooms = active_rooms(None)
        except Exception as error:    # pylint: disable=broad-except
            self.logs.debug(f"Watch : the server does not answer ({error})")
            return False, False, None
        for room in rooms:
            if isinstance(room, dict) and room.get('state') == 'En cours' and room.get('name') == self.room \
                    and str(room.get('server', '')).casefold() == self.server:
                names = room.get('players')
                if isinstance(names, list) and names:
                    self.names = [str(name) for name in names]
                if room.get('game') and not self.game_told:
                    self.game = str(room['game'])
                return True, True, room.get('live')
        return True, False, None

    def read(self):
        ''' One reading : (answered, playing, the state or None) '''
        answered, game = self.from_raspyhub()
        state = readable(game)
        if state is not None:
            return True, True, state
        known, playing, game = self.from_server()
        return answered or known, playing, readable(game)

    def run(self):
        seen = answered_at = time.monotonic()
        while not self.stopped.is_set():
            started = time.monotonic()
            try:
                answered, playing, state = self.read()
                if state is not None:
                    for row in state['players']:
                        row['image'] = image_of(row, self.images)
                    self.state = state
            except Exception as error:    # pylint: disable=broad-except
                self.logs.warning(f"Watch : game not read ({error})")
                answered, playing = False, False
            now = time.monotonic()
            if answered:
                answered_at = now
            if playing or not answered:
                # (no answer : nobody said the game is over)
                seen = now
            self.over = now - seen >= OVER
            self.silent = now - answered_at >= SILENT
            self.stopped.wait(max(0.2, self.interval - (time.monotonic() - started)))


def draw_mark(surface, center, size, marks, color):
    '''
    The marks of a number of a Cricket : /, X, X in a circle
    '''
    wide = max(3, size // 4)
    x, y = center
    if marks >= 1:
        cshapes.line(surface, color, (x - size, y + size), (x + size, y - size), wide)
    if marks >= 2:
        cshapes.line(surface, color, (x - size, y - size), (x + size, y + size), wide)
    if marks >= 3:
        cshapes.circle(surface, color, center, int(size * 1.5), wide)


class Pictures:
    '''
    The images of the players at their size, kept while the screen is shown
    '''
    def __init__(self):
        self.kept = {}

    def get(self, path, size):
        if (path, size) not in self.kept:
            try:
                self.kept[(path, size)] = pygame.transform.smoothscale(pygame.image.load(path).convert_alpha(), (size, size))
            except (pygame.error, OSError, TypeError, ValueError):
                self.kept[(path, size)] = None
        return self.kept[(path, size)]


def subtitle(reader, translate):
    '''
    Tour 3 / 20 - Manche 1 / 3
    '''
    state = reader.state
    if state is None:
        return translate('watch-title')
    parts = [f"{translate('round')} {state['round']}" + (f" / {state['max_round']}" if state['max_round'] else '')]
    if state['max_sets'] > 1:
        parts.append(f"{translate('set')} {state['set']} / {state['max_sets']}")
    return ' - '.join(parts)


def notice(reader, translate):
    '''
    What is said under the players : the game over, the server silent, the scores not told
    '''
    if reader.over:
        return translate('watch-over')
    if reader.silent:
        return translate('watch-silent')
    if reader.state is None:
        return translate('watch-no-score')
    return ''


def draw(screen, reader, title, pictures):
    '''
    The screen : its zones
    '''
    translate, colors = screen.lang.translate, screen.colorset
    width, height = screen.res['x'], screen.res['y']
    tall = height > width
    screen.display_background()
    screen.menu_header(title, subtitle(reader, translate))
    state = reader.state
    players = state['players'] if state else [{'name': name, 'score': None, 'image': None} for name in reader.names[:MOST_PLAYERS]]
    cricket = state['cricket'] if state else None

    left, wide = int(width * .04), int(width * .92)
    top, bottom = int(height * .185), int(height * (.80 if tall else .745))
    head = int(height * (.028 if tall else .045)) if cricket else 0
    count = max(1, len(players))
    step = min((bottom - top - head) // count, int(height * (.085 if tall else .13)))
    line = int(step * .88)
    # (name, the columns of a Cricket, the score)
    score_wide = int(wide * (.2 if tall else .17))
    marks_wide = int(wide * (.44 if tall else .46)) if cricket else 0
    marks_left = left + wide - score_wide - marks_wide
    if cricket:
        bar = pygame.Rect(left, top, wide, int(head * .92))
        screen.new_blit_rect2(bar, colors['menu-header'], corners='All', border_radius=bar.height // 4)
        cell = marks_wide / len(cricket['targets'])
        for column, target in enumerate(cricket['targets']):
            draw_line(screen, target, pygame.Rect(int(marks_left + column * cell), bar.y, int(cell), bar.height),
                      screen.text_on(colors['menu-header'], 'menu-text'), align='Center')
    for index, player in enumerate(players):
        rect = pygame.Rect(left, top + head + index * step, wide, line)
        active = state is not None and index == state['active'] and not reader.over
        color = colors['menu-selected' if active else 'menu-buttons']
        screen.new_blit_rect2(rect, color, corners='All', border_radius=line // 6)
        ink = screen.text_on(color, 'menu-text-black')
        side = int(line * .84)
        picture = pictures.get(player['image'], side) if player.get('image') else None
        middle = (rect.x + line // 2 + line // 12, rect.centery)
        if picture is not None:
            screen.blit(picture, (middle[0] - side // 2, middle[1] - side // 2))
        else:
            # No image (a player who stays anonymous) : a silhouette
            cshapes.circle(screen.screen, (70, 70, 78), middle, side // 2)
            cshapes.circle(screen.screen, (190, 190, 198), (middle[0], middle[1] - side // 9), side // 6)
            cshapes.circle(screen.screen, (190, 190, 198), (middle[0], middle[1] + side // 4), side // 5)
        name_left = rect.x + int(line * 1.2)
        text = min(int(line * .5), int(height * .045))
        name_right = marks_left if cricket else rect.right - score_wide
        draw_line(screen, cspectator.shown_name(player['name'], translate),
                  pygame.Rect(name_left, rect.y, name_right - name_left - line // 6, line), ink, size=text)
        if cricket:
            for column, marks in enumerate(cricket['marks'][index]):
                draw_mark(screen.screen, (int(marks_left + (column + .5) * cell), rect.centery), int(min(line * .2, cell * .2)),
                          marks if isinstance(marks, int) else 0, ink[:3])
        if player['score'] is not None:
            draw_line(screen, player['score'], pygame.Rect(rect.right - score_wide, rect.y, score_wide - line // 6, line), ink,
                      size=min(int(line * .7), int(height * .07)), align='Center')

    # The darts of the turn, or what there is to say
    foot = pygame.Rect(left, bottom + int(height * .012), wide, int(height * (.055 if tall else .085)))
    said = notice(reader, translate)
    if said:
        color = colors['menu-ko' if reader.silent and not reader.over else 'menu-header']
        screen.new_blit_rect2(foot, color, corners='All', border_radius=foot.height // 5)
        draw_line(screen, said, foot.inflate(-foot.height // 2, 0), screen.text_on(color, 'menu-text'),
                  size=int(foot.height * .5), align='Center')
    elif state is not None:
        space = foot.height // 5
        box_wide = (min(wide, int(height * .9)) - 2 * space) // 3
        start = foot.centerx - (3 * box_wide + 2 * space) // 2
        for index, dart in enumerate(state['darts']):
            box = pygame.Rect(start + index * (box_wide + space), foot.y, box_wide, foot.height)
            screen.new_blit_rect2(box, colors['menu-header'], corners='All', border_radius=space)
            draw_line(screen, dart or '-', box, screen.text_on(colors['menu-header'], 'menu-text'),
                      size=int(box.height * .6), align='Center')
    zones = {'back': screen.display_button(True, 'back', special='escape')}
    screen.update_screen()
    return zones


@cbganim.moving
def watch(screen, room):
    '''
    The game of this room watched, until Retour
    '''
    reader = Reader(screen, room)
    pictures = Pictures()
    try:
        while True:
            zones = draw(screen, reader, reader.game.replace('_', ' '), pictures)
            _selected, done = ask(screen, zones, 'back', 500)
            if done:
                return
    finally:
        reader.stop()
