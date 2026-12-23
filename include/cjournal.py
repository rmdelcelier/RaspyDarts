#!/usr/bin/env python
"""
Journal of the games of the borne : one line per game played to its end (~/.raspydarts/journal/parties.jsonl),
with the summary of each player (include/cresult.py, the same as the one of an online game). The card of a
player (statistics screen, « D'habitude », handicap) is computed from it, with the formulas of the darts :
average of 3 darts = points × 3 / darts, MPR = marks × 3 / darts, over all the darts (weighted), game by game ;
filtered « En ligne » / « À la borne ». It will be the queue of the games sent to RaspyHub.

A line : {"v": 1, "id", "game" (file name : Ho_One), "family" (x01, cricket, other), "place" (borne, online),
"start", "end", "sets", "low", "x01_start" (301, 501... : Ho_One, Chti_501 only), "match" (a match of a
tournament of RaspyHub), "players": [{"name", "kind" (local, robot, remote, removed : forgotten), "won", "sets", "team",
"score", "darts", "typed" (darts not read by the target), "points" (x01, High_Score), "points80" and "darts80" (until
80 % of x01_start is scored), "marks", "ton80", "best_volley",
"checkout", "uid" (a player of another borne : his account of RaspyHub, proved by the server of the games)}]}.
Only the local players have a card : robots, ghosts and the players of the other bornes are
there for who played against whom.
"""
import json
import os
import re
import threading
import uuid
from datetime import datetime

from include import cpaths

VERSION = 1
DIR_NAME = 'journal'
FILE_NAME = 'parties.jsonl'
PLACES = ('borne', 'online')

_lock = threading.Lock()
_cache = {'key': None, 'entries': []}


def path():
    return os.path.join(cpaths.user_dir(), DIR_NAME, FILE_NAME)


def same(first, second):
    """ The same player : names compared without case nor spaces around """
    return str(first).strip().casefold() == str(second).strip().casefold()


def game_key(name):
    """ A name of game compared to another : Ho_One, HO-ONE, ho-one are the same game """
    return re.sub(r'[^a-z0-9]', '', str(name).lower())


def kind_of(player, remote_players=(), remote_robots=()):
    """ local, robot (robots and ghosts, the robots of an online game) or remote (a player of another borne in an online game) """
    name = str(getattr(player, 'name', player))
    if getattr(player, 'computer', False) or name.startswith('[GhosT]') or name in remote_robots:
        return 'robot'
    if name in remote_players:
        return 'remote'
    return 'local'


def add(result, players, game, place, start, remote_players=(), logs=None, remote_uids=None, match=None, options=None,
        remote_robots=()):
    """
    A game played to its end written in the journal. result : OnlineResult.make() ; players : the players of
    the game (their kind, their darts typed) ; remote_uids : the accounts of RaspyHub of the players of the
    other bornes, as the server of the games proved them (online games) ; match : the match of a tournament of
    RaspyHub this game was played for ; options : the options it was played with (RaspyHub : a match whose options
    are imposed counts only with them) ; remote_robots : the players of the room played by the program of the
    robots (the server said so) : robots, never counted. The line written, None if it could not be
    """
    by_name = {player.name: player for player in players}
    rows = []
    for row in result.get('players', []):
        player = by_name.get(row.get('name'))
        row = dict(row)
        row['kind'] = kind_of(player if player is not None else row.get('name'), remote_players, remote_robots or ())
        row['typed'] = int(getattr(player, 'typed_darts', 0) or 0)
        if row['kind'] == 'remote' and (remote_uids or {}).get(row.get('name')):
            row['uid'] = remote_uids[row['name']]
        rows.append(row)
    entry = {'v': VERSION, 'id': uuid.uuid4().hex, 'game': str(game).replace(' ', '_'),
             'family': result.get('family', 'other'), 'place': place if place in PLACES else 'borne',
             'start': start.astimezone().isoformat(timespec='seconds') if isinstance(start, datetime) else start,
             'end': datetime.now().astimezone().isoformat(timespec='seconds'),
             'sets': int(result.get('sets', 1) or 1), 'low': bool(result.get('low')), 'players': rows}
    if result.get('x01_start'):
        entry['x01_start'] = int(result['x01_start'])
    if isinstance(match, int):
        entry['match'] = match
    if isinstance(options, dict) and options:
        entry['options'] = options
    if not any(row['kind'] == 'local' for row in rows):
        return None
    try:
        with _lock:
            os.makedirs(os.path.dirname(path()), exist_ok=True)
            with open(path(), 'a', encoding='utf-8') as file:
                file.write(json.dumps(entry, ensure_ascii=False) + '\n')
    except OSError as error:
        if logs is not None:
            logs.error(f"Journal : game not written ({error})")
        return None
    if logs is not None:
        logs.info(f"Journal : {entry['game']} ({entry['place']}) written for "
                  f"{', '.join(row['name'] for row in rows if row['kind'] == 'local')}")
    return entry


def entries():
    """ All the lines of the journal (read again when the file changed) """
    file = path()
    try:
        status = os.stat(file)
    except OSError:
        return []
    key = (status.st_mtime_ns, status.st_size)
    with _lock:
        if _cache['key'] == key:
            return _cache['entries']
        found = []
        try:
            with open(file, encoding='utf-8') as source:
                for line in source:
                    try:
                        entry = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(entry, dict) and isinstance(entry.get('players'), list):
                        found.append(entry)
        except OSError:
            return []
        _cache['key'], _cache['entries'] = key, found
        return found


def rewrite(change):
    """ Each line given to change(entry) : the entry to keep (changed or not), None to leave it out """
    file = path()
    if not os.path.isfile(file):
        return
    with _lock:
        kept = []
        with open(file, encoding='utf-8') as source:
            for line in source:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                entry = change(entry)
                if entry is not None:
                    kept.append(entry)
        with open(f"{file}.tmp", 'w', encoding='utf-8') as target:
            target.writelines(json.dumps(entry, ensure_ascii=False) + '\n' for entry in kept)
        os.replace(f"{file}.tmp", file)
        _cache['key'] = None


def follow(old, new):
    """
    A player of the borne renamed or merged into new. new None : the player forgotten, his rows kept without name
    (kind 'removed') for the results of the others, the games without any player of the borne left out
    """
    def change(entry):
        for row in entry.get('players', []):
            if row.get('kind') == 'local' and same(row.get('name'), old):
                if new is None:
                    row['kind'], row['name'] = 'removed', ''
                else:
                    row['name'] = new
        return entry if any(row.get('kind') == 'local' for row in entry.get('players', [])) else None
    rewrite(change)


def result_of(entry, row):
    """ won, lost (an opponent won) or tied, as the statistics of the online games """
    if row.get('won'):
        return 'won'
    team = row.get('team')
    for other in entry.get('players', []):
        if other is row or not other.get('won'):
            continue
        if team is None or other.get('team') != team:
            return 'lost'
    return 'tied'


def empty():
    return {'games': 0, 'won': 0, 'lost': 0, 'tied': 0, 'darts': 0, 'typed': 0, 'points': 0, 'marks': 0,
            'ton80': 0, 'best_volley': 0, 'best_checkout': 0, 'best_score': None, 'family': 'other', 'low': False,
            'since': None}


def averages(figures):
    """ The averages of figures (in place) : avg3 for the x01 games, mpr for the cricket ones """
    darts = figures['darts']
    figures['avg3'] = round(figures['points'] * 3 / darts, 2) if darts and figures['family'] == 'x01' else None
    figures['mpr'] = round(figures['marks'] * 3 / darts, 2) if darts and figures['family'] == 'cricket' else None
    return figures


def card(name, place=None):
    """
    The card of a player of the borne : {'total': figures, 'games': {game: figures}} from the journal ; place
    'borne' or 'online' : those games only. total['since'] : the day of the first game (AAAA-MM-JJ)
    """
    total, games = empty(), {}
    for entry in entries():
        if place is not None and entry.get('place') != place:
            continue
        for row in entry.get('players', []):
            if row.get('kind') != 'local' or not same(row.get('name'), name):
                continue
            figures = games.setdefault(entry.get('game', '?'), empty())
            figures['family'], figures['low'] = entry.get('family', 'other'), bool(entry.get('low'))
            result = result_of(entry, row)
            start = str(entry.get('start') or '')[:10]
            if start and (total['since'] is None or start < total['since']):
                total['since'] = start
            for target in (total, figures):
                target['games'] += 1
                target[result] += 1
                target['typed'] += int(row.get('typed') or 0)
                target['ton80'] += int(row.get('ton80') or 0)
            for key in ('darts', 'points', 'marks'):
                figures[key] += int(row.get(key) or 0)
            figures['best_volley'] = max(figures['best_volley'], int(row.get('best_volley') or 0))
            figures['best_checkout'] = max(figures['best_checkout'], int(row.get('checkout') or 0))
            total['best_volley'] = max(total['best_volley'], figures['best_volley'])
            total['best_checkout'] = max(total['best_checkout'], figures['best_checkout'])
            score = row.get('score')
            if isinstance(score, (int, float)) and figures['family'] != 'x01':
                best = figures['best_score']
                figures['best_score'] = score if best is None else (min(best, score) if figures['low'] else max(best, score))
            break
    games = {game: averages(figures) for game, figures in games.items()}
    # The averages of all the games of each family (a 501 and a 301 together)
    for family, key, figure in (('x01', 'points', 'avg3'), ('cricket', 'marks', 'mpr')):
        darts = sum(figures['darts'] for figures in games.values() if figures['family'] == family)
        value = sum(figures[key] for figures in games.values() if figures['family'] == family)
        total[figure] = round(value * 3 / darts, 2) if darts else None
    return {'total': total, 'games': games}


def game_figures(name, game, place=None):
    """ The figures of a player in a game (any spelling of its name : HO-ONE, Ho_One...), None if never played """
    wanted = game_key(game)
    for played, figures in card(name, place)['games'].items():
        if game_key(played) == wanted:
            return figures
    return None
