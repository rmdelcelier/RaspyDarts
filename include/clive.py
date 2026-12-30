"""
Online games seen on RaspyHub (« En direct ») : the state of the match of this borne sent to
RaspyHub (POST /live) by a thread of its own, never by the thread of the game. Each borne of the
room sends it, with the uid of its players linked to RaspyHub only ; RaspyHub puts them together
by their names and forgets a game 20 seconds after its last state
"""
import threading
import time

from include import craspyhub

# Seconds : between two states (RaspyHub says its own, never under one second), the same state
# sent again (a player thinking : the game stays shown), a request not answered
INTERVAL = 2
LEAST = 1
AGAIN = 10
RETRY = 15

_lock = threading.Lock()
_changed = threading.Condition(_lock)
_state = {'match': None, 'local': (), 'version': 0, 'thread': None}


def publish(match, local_names, logs=None):
    '''
    The state of the match (include/cspectator.py snapshot, with the key of the game) and the
    names of the players of this borne. Called at each dart : nothing on the network here
    '''
    if not match:
        return
    with _lock:
        if match == _state['match'] and tuple(local_names) == _state['local']:
            return
        _state.update(match=match, local=tuple(local_names), logs=logs)
        _state['version'] += 1
        if _state['thread'] is None:
            _state['thread'] = threading.Thread(target=_run, daemon=True)
            _state['thread'].start()
        _changed.notify()


def leave():
    '''
    The game left : RaspyHub told at once (the game no longer shown)
    '''
    with _lock:
        if _state['match'] is None:
            return
        _state['match'] = None
        _state['version'] += 1
        _changed.notify()


def _body(match, local):
    '''
    The match as RaspyHub takes it : the uid of the players of this borne linked to RaspyHub (an
    account online said to be one of them too), never the one of a player who stays anonymous
    '''
    linked = craspyhub.players_with_accounts()
    players = []
    for row in match['players']:
        row = dict(row)
        uid = craspyhub.uid_of(row['name'], linked) if row['name'] in local and not row.get('anonymous') else None
        if uid:
            row['uid'] = uid
        players.append(row)
    return {'match': dict(match, players=players)}


def _run():
    sent_version, sent_match, sent_at = 0, None, 0.0
    interval = INTERVAL
    # (server, room) RaspyHub does not know : nothing more sent for that game
    refused = set()
    while True:
        with _lock:
            while True:
                now = time.monotonic()
                due = _state['version'] != sent_version or (_state['match'] is not None and now - sent_at >= AGAIN)
                if due and now - sent_at >= interval:
                    break
                if not due and _state['match'] is None:
                    # No game : asleep until the next one
                    _changed.wait()
                    continue
                _changed.wait(timeout=max(0.2, (sent_at + (interval if due else AGAIN)) - now))
            version, match, local, logs = _state['version'], _state['match'], _state['local'], _state.get('logs')
        sent_at = time.monotonic()
        sent_version = version
        if match is None and sent_match is None:
            continue
        if match is not None and (match.get('server'), match.get('room')) in refused:
            continue
        if not craspyhub.linked():
            continue
        try:
            status, answer = craspyhub.call('POST', '/live', craspyhub.game_version(),
                                            {'match': None} if match is None else _body(match, local))
        except Exception as error:    # pylint: disable=broad-except
            status, answer = None, {'error': str(error)}
        if status == 200:
            sent_match = match
            try:
                interval = max(LEAST, float(answer.get('interval') or INTERVAL))
            except (TypeError, ValueError):
                interval = INTERVAL
        elif status == 404 and answer.get('error') == 'unknown_server' and match is not None:
            refused.add((match.get('server'), match.get('room')))
            sent_match = None
            if logs:
                logs.info(f"RaspyHub : live not sent, server {match.get('server')} unknown")
        else:
            # Not reached, refused : tried again later (the last state, not every dart)
            sent_version = -1
            sent_at = time.monotonic() + RETRY - interval
            if logs:
                logs.debug(f"RaspyHub : live not sent ({status} {answer.get('error')})")
