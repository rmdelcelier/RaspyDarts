'''
Avatars of the players online (the server of the online games, routes of chti_avatars.py) :

- the avatar of the account of the borne (the one chosen for its player on the borne, see
  include/cavatars.py) sent to the server when it changed, removed there when none is chosen any
  more (his own among the avatars of the game, drawn from his name, is the same on every borne :
  not sent) ;
- the avatars of the other players of an online game fetched in the background, kept in
  ~/.raspydarts/online_avatars/ (a file and its version by player : fetched again only when it
  changed), shown when the player has none chosen on this borne (Avatars.of).
'''
import hashlib
import json
import os
import re
import ssl
import threading
import urllib.parse
import urllib.request

from include import cpaths

CACHE_DIR_NAME = 'online_avatars'
SENT_FILE = 'online_avatar_sent.json'
NAME = re.compile(r'^[A-Za-z0-9_-]{3,18}$')
TIMEOUT = 10


def cache_dir():
    return os.path.join(cpaths.user_dir(), CACHE_DIR_NAME)


def cached(name):
    '''
    The avatar of a player online kept here, None : none
    '''
    if not isinstance(name, str) or not NAME.match(name):
        return None
    path = os.path.join(cache_dir(), f'{name.casefold()}.png')
    return path if os.path.isfile(path) else None


def _versions_file():
    return os.path.join(cache_dir(), 'versions.json')


def _read_json(path):
    try:
        with open(path, encoding='utf-8') as source:
            data = json.load(source)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = f'{path}.tmp'
    with open(temporary, 'w', encoding='utf-8') as target:
        json.dump(data, target)
    os.replace(temporary, path)


def _request(url, data=None, method='GET', headers=None):
    request = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    return urllib.request.urlopen(request, timeout=TIMEOUT, context=ssl.create_default_context())


def send_mine(session, name, logs=None):
    '''
    The avatar of the account (its player : name) sent to the server if it changed since the last
    time, or removed there if none is chosen any more. In the background
    '''
    def work():
        from include import caccount, cavatars    # pylint: disable=import-outside-toplevel
        token = (session or {}).get('token')
        if not isinstance(token, str) or not token:
            return
        avatars = cavatars.Avatars()
        chosen = avatars.chosen_of(name)
        if chosen is None and cavatars.player_of(name).casefold() != name.casefold():
            # Drawn from the name of the player on this borne : the others would draw another from the account's
            chosen = avatars.default_relative(name)
        path = cavatars.path(chosen) if chosen else None
        try:
            content = open(path, 'rb').read() if path and os.path.isfile(path) else None
        except OSError:
            content = None
        digest = hashlib.md5(content).hexdigest() if content is not None else None
        sent_path = os.path.join(cpaths.user_dir(), SENT_FILE)
        key = f"{caccount.SERVER}:{name.casefold()}"
        sent = _read_json(sent_path)
        if sent.get(key) == digest:
            return
        headers = {'Cookie': f'{caccount.COOKIE}={token}', 'Origin': caccount.BASE}
        try:
            if content is None:
                _request(caccount.BASE + '/joueurs-avatar', method='DELETE', headers=headers).close()
            else:
                headers['Content-Type'] = 'image/png' if path.lower().endswith('.png') else 'image/jpeg'
                _request(caccount.BASE + '/joueurs-avatar', data=content, method='POST', headers=headers).close()
        except Exception as error:    # pylint: disable=broad-except
            if logs is not None:
                logs.warning(f"Online avatar not sent ({error})")
            return
        if digest is None:
            sent.pop(key, None)
        else:
            sent[key] = digest
        _write_json(sent_path, sent)
        if logs is not None:
            logs.info(f"Online avatar of {name} {'sent' if content is not None else 'removed'}")
    threading.Thread(target=work, daemon=True, name='online-avatar-send').start()


def fetch(names, logs=None, done=None):
    '''
    The avatars of these players online fetched in the background (only those which changed) ;
    done() called once they are here
    '''
    names = [name for name in dict.fromkeys(names or []) if isinstance(name, str) and NAME.match(name)]
    if not names:
        return

    def work():
        from include import caccount    # pylint: disable=import-outside-toplevel
        try:
            query = urllib.parse.urlencode({'noms': ','.join(names)})
            with _request(f'{caccount.BASE}/joueurs-avatars?{query}') as response:
                versions = json.loads(response.read(65536).decode('utf-8'))
        except Exception as error:    # pylint: disable=broad-except
            if logs is not None:
                logs.warning(f"Online avatars not fetched ({error})")
            return
        known = _read_json(_versions_file())
        changed = False
        for name in names:
            key = name.casefold()
            version = versions.get(name)
            target = os.path.join(cache_dir(), f'{key}.png')
            if version is None:
                if os.path.isfile(target):
                    os.remove(target)
                    known.pop(key, None)
                    changed = True
                continue
            if known.get(key) == version and os.path.isfile(target):
                continue
            try:
                with _request(f"{caccount.BASE}/joueurs-avatar/{urllib.parse.quote(name)}.png") as response:
                    content = response.read(2 * 1024 * 1024)
                os.makedirs(cache_dir(), exist_ok=True)
                with open(f'{target}.tmp', 'wb') as out:
                    out.write(content)
                os.replace(f'{target}.tmp', target)
                known[key] = version
                changed = True
            except Exception as error:    # pylint: disable=broad-except
                if logs is not None:
                    logs.warning(f"Online avatar of {name} not fetched ({error})")
        if changed:
            _write_json(_versions_file(), known)
        if done is not None:
            done()
    threading.Thread(target=work, daemon=True, name='online-avatar-fetch').start()
