"""
RaspyHub : the players of this borne linked to RaspyHub said to be at the borne (POST /presence,
their friends see « À la borne ») and the messages they received told by a popup alone
(« Message reçu de XXX. Consultez votre compte RaspyHub ») : never the text of a message, nor an
action on the friends at the borne, anyone could read or act for the player. A thread of its own,
nothing on the network from the thread of the game
"""
import os
import subprocess
import sys
import threading
import time

from include import caccess
from include import cpaths
from include import craspyhub

# Seconds : between two presences (RaspyHub says its own), at least between two (a game started)
INTERVAL = 30
LEAST = 5
# Seconds the popup of a message is shown
POPUP_MS = 10000
MOST_PLAYERS = 32
# Seconds after the end of the last game : its players no longer said at the borne
STAY = 15 * 60

_lock = threading.Lock()
_changed = threading.Condition(_lock)
_state = {'names': (), 'game': None, 'version': 0, 'thread': None, 'translate': None, 'logs': None,
          'ended_at': None}


def start(translate=None, logs=None, config=None):
    '''
    The thread started once (it sends nothing while the borne is not linked to RaspyHub). config :
    the configuration of the game (the password of the gallery written in it)
    '''
    with _lock:
        _state['config'] = config or _state.get('config')
        _state['translate'] = translate or _state['translate']
        _state['logs'] = logs or _state['logs']
        if _state['thread'] is None:
            _state['thread'] = threading.Thread(target=_run, daemon=True)
            _state['thread'].start()


def set_players(names):
    '''
    The players at the borne : those of the game (this borne's own), kept after it until the next
    one, or STAY seconds without a game
    '''
    names = tuple(str(name) for name in names if name)
    with _lock:
        if names == _state['names']:
            return
        _state['names'] = names
        _state['version'] += 1
        _changed.notify()


def set_game(key=None, online=False):
    '''
    The game played ({key, online}), None : none
    '''
    game = {'key': str(key), 'online': bool(online)} if key else None
    with _lock:
        if game == _state['game']:
            return
        _state['game'] = game
        _state['ended_at'] = None if game else time.monotonic()
        _state['version'] += 1
        _changed.notify()


def _uids(names):
    '''
    The uid of the players at the borne linked to RaspyHub (an account online said to be one of
    them too), each once
    '''
    linked = craspyhub.players_with_accounts()
    found = []
    for name in names:
        uid = craspyhub.uid_of(name, linked)
        if uid and uid not in found:
            found.append(uid)
    return found[:MOST_PLAYERS]


def _player_name(uid):
    return next((name for name, linked_uid in craspyhub.linked_players() if linked_uid == uid), '')


def _sender(notice):
    sender = notice.get('from') or {}
    return str(sender.get('display_name') or sender.get('pseudo') or '?')


def _popup(title, text, logs):
    '''
    The popup over the game (include/cpopup_manager.py, a program of its own : never blocks)
    '''
    script = os.path.join(cpaths.ROOT_DIR, 'include', 'cpopup_manager.py')
    if not os.path.isfile(script):
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cpopup_manager.py')
    try:
        subprocess.Popen([sys.executable, script, 'text', title, text, str(POPUP_MS)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError as error:
        if logs:
            logs.warning(f"RaspyHub : popup of a message not shown ({error})")


def _notices(uids, several, translate, logs):
    '''
    The messages received and not read yet since the last ones told : one popup by player
    '''
    kept = craspyhub.load()
    if not kept:
        return
    after = dict(kept.get('notices_after') or {})
    changed = False
    for uid in uids:
        status, answer = craspyhub.call('GET', f'/notices/{uid}?after={int(after.get(uid) or 0)}',
                                        craspyhub.game_version())
        if status != 200:
            # (403 managed : a managed account has no messages)
            continue
        notices = [notice for notice in answer.get('notices') or [] if isinstance(notice, dict)]
        last = answer.get('last_id')
        if isinstance(last, int) and last != after.get(uid):
            after[uid] = last
            changed = True
        if not notices:
            continue
        senders = list(dict.fromkeys(_sender(notice) for notice in notices))
        text = translate('raspyhub-message-received').replace('{name}', ', '.join(senders))
        if several:
            text = f"{_player_name(uid)} : {text}"
        _popup('RaspyHub', text, logs)
        if logs:
            logs.info(f"RaspyHub : {len(notices)} message(s) told for {uid}")
    if changed:
        kept = craspyhub.load()
        if kept:
            kept['notices_after'] = after
            craspyhub.save(kept)


def _run():
    interval = INTERVAL
    sent_at = 0.0
    sent_version = None
    while True:
        with _lock:
            while True:
                now = time.monotonic()
                wait = (sent_at + (LEAST if _state['version'] != sent_version else interval)) - now
                if wait <= 0:
                    break
                _changed.wait(timeout=wait)
            if _state['ended_at'] is not None and time.monotonic() - _state['ended_at'] >= STAY:
                # (nobody played for a while : the players are gone)
                _state['names'], _state['ended_at'] = (), None
                _state['version'] += 1
            version, names, game = _state['version'], _state['names'], _state['game']
            translate, logs, config = _state['translate'], _state['logs'], _state.get('config')
        sent_at = time.monotonic()
        sent_version = version
        try:
            if not craspyhub.linked():
                continue
            uids = _uids(names)
            status, answer = craspyhub.call('POST', '/presence', craspyhub.game_version(),
                                            {'players': uids, 'game': game})
            if status == 200:
                try:
                    interval = max(LEAST, float(answer.get('interval') or INTERVAL))
                except (TypeError, ValueError):
                    interval = INTERVAL
            elif logs:
                logs.debug(f"RaspyHub : presence not sent ({status} {answer.get('error')})")
            if uids and translate is not None:
                _notices(uids, len(uids) > 1, translate, logs)
            # The protected accesses managed on compte.raspyhub.fr (include/caccess.py)
            caccess.apply_secrets(config, logs)
            caccess.push_gallery(logs)
        except Exception as error:    # pylint: disable=broad-except
            if logs:
                logs.warning(f"RaspyHub : presence ({error})")
