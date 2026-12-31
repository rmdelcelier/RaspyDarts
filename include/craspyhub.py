#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
The borne linked to RaspyHub (the accounts of the players, compte.raspyhub.fr) :

- Relier : the borne asks a code (POST /device), shows it in a QR code (the page /relier of
  compte.raspyhub.fr on a phone) and in letters, then asks every few seconds if the person has
  accepted it (POST /device/token). Accepted : RaspyHub gives the key of the borne, kept in
  ~/.raspydarts/raspyhub.json (read by its user only), with its identifier, its name and its owner.
- Then every call is made with this key (Authorization: Bearer). A key RaspyHub does not know any
  more (401 borne_unknown : the borne reset on the page) : forgotten here, the borne can be linked
  again.
- The games of the journal (include/cjournal.py) with a player linked to an account sent
  (POST /games, after each game and at the start of the game) ; ~/.raspydarts/journal/raspyhub.json
  : those RaspyHub has answered for.
- The trophies of the linked players sent at the same times (POST /trophies) : all those they have the
  first time, then the new ones ; ~/.raspydarts/journal/raspyhub_trophies.json : those already sent.
- Délier : POST /borne/forget (no owner nor players any more, the key worth nothing), the key
  forgotten here.

Opened from the last screen of the wizard (« Plus tard » : skipped) and from Divers > Réglages
jeux en ligne. The contract : serveur/raspyjoueurs/README.md of RaspyHub.
"""
import json
import os
import re
import socket
import threading
import time

from include import cpaths
from include import cupdate

API = 'https://raspystats.raspyhub.fr/api/v1/raspydarts/players'
HOST = 'raspystats.raspyhub.fr'
KEY_FILE = os.path.join(cpaths.user_dir(), 'raspyhub.json')
TIMEOUT = 10
# The page where the code is typed by hand (no reader of QR code)
TYPED_PAGE = 'compte.raspyhub.fr/relier'


def load():
    '''
    What the borne keeps of RaspyHub : {'id', 'name', 'owner', 'token'}, {} : not linked
    '''
    try:
        with open(KEY_FILE, encoding='utf-8') as file:
            data = json.load(file)
        return data if isinstance(data, dict) and data.get('token') else {}
    except (OSError, ValueError):
        return {}


def save(data):
    '''
    Kept, read by the user of the game only (the key opens the borne on RaspyHub)
    '''
    os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)
    temporary = KEY_FILE + '.tmp'
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=1)
    os.replace(temporary, KEY_FILE)


def forget_key():
    '''
    The key forgotten here (the borne not linked any more)
    '''
    try:
        os.remove(KEY_FILE)
    except OSError:
        pass


def linked():
    '''
    The borne has its key
    '''
    return bool(load())


def online():
    '''
    RaspyHub reached (5 s at most)
    '''
    try:
        socket.create_connection((HOST, 443), timeout=5).close()
        return True
    except OSError:
        return False


def shown_id(ident):
    '''
    The identifier of the borne as RaspyHub shows it : XXXX-XXXX
    '''
    ident = str(ident or '')
    return f'{ident[:4]}-{ident[4:]}' if len(ident) == 8 else ident


def shown_name(person):
    '''
    The name of a player or of the owner : the name on the borne, else the pseudo
    '''
    if not isinstance(person, dict):
        return ''
    return person.get('display_name') or person.get('pseudo') or ''


def call(method, path, version, body=None, key=True, data=None, headers=None):
    '''
    A request to the API : (status, answer as a dict). (None, {}) : RaspyHub not reached.
    401 borne_unknown with the key : the key forgotten. data : a body as it is (an image),
    headers : more headers
    '''
    import requests    # pylint: disable=import-outside-toplevel
    headers_given = headers or {}
    headers = dict(cupdate.HEADERS)
    ident = cupdate.machine_id()
    if ident:
        headers['X-Machine-Id'] = ident
    if version:
        headers['X-RaspyDarts-Version'] = str(version)
    if key:
        token = load().get('token')
        if not token:
            return 401, {'error': 'borne_unknown'}
        headers['Authorization'] = f'Bearer {token}'
    headers.update(headers_given)
    try:
        answer = requests.request(method, API + path, json=body, data=data, headers=headers, timeout=TIMEOUT)
    except requests.RequestException:
        return None, {}
    try:
        result = answer.json()
    except ValueError:
        result = {}
    if not isinstance(result, dict):
        result = {}
    if key and answer.status_code == 401 and result.get('error') == 'borne_unknown':
        forget_key()
    return answer.status_code, result


def ask_code(version, local_name=None):
    '''
    A code to link the borne (local_name : a player of the borne, linked to an account) : the
    answer of POST /device, or (None, error)
    '''
    if local_name:
        status, data = call('POST', '/device', version, {'purpose': 'joueur', 'local_name': local_name})
    else:
        name = socket.gethostname() or 'RaspyDarts'
        status, data = call('POST', '/device', version, {'purpose': 'borne', 'machine_id': cupdate.machine_id(),
                                                         'version': str(version or ''), 'name': name[:40]}, key=False)
    if status == 200 and data.get('device_code'):
        return data, None
    return None, data.get('error') or ('unreachable' if status is None else str(status))


def ask_token(device_code, version):
    '''
    The code accepted yet ? ('ok', the borne or the player) ; ('pending' | 'slow_down' | 'access_denied' |
    'expired_token' | 'invalid_grant' | 'unreachable', None)
    '''
    status, data = call('POST', '/device/token', version, {'device_code': device_code}, key=False)
    if status == 200 and isinstance(data.get('borne'), dict) and data['borne'].get('token'):
        return 'ok', data
    if status == 200 and isinstance(data.get('player'), dict) and data['player'].get('uid'):
        return 'ok', data
    if status is None or status >= 500 or status == 429:
        return 'unreachable', None
    error = data.get('error') or 'invalid_grant'
    return ('pending' if error == 'authorization_pending' else error), None


def keep_borne(data):
    '''
    The borne of an answer kept (with its key)
    '''
    borne = data['borne']
    save({'id': borne.get('id'), 'name': borne.get('name'), 'owner': borne.get('owner'), 'token': borne['token'],
          'players': players_kept(borne.get('players')), 'linked_at': time.strftime('%Y-%m-%dT%H:%M:%S%z')})


def players_kept(players):
    '''
    What the borne keeps of its linked players
    '''
    return [{key: player.get(key) for key in ('uid', 'pseudo', 'display_name', 'local_name', 'managed', 'consents')}
            for player in players or [] if isinstance(player, dict) and player.get('uid')]


# Its number changes with the players linked to the borne (one added on compte.raspyhub.fr) : the
# screens of the players look at it while they wait (the players read in the background)
_players = {'changes': 0}


def players_changes():
    return _players['changes']


def refresh(version):
    '''
    GET /borne : its name and its owner kept up to date. The borne, 'unknown' (its key forgotten),
    None (RaspyHub not reached)
    '''
    status, data = call('GET', '/borne', version)
    if status == 200 and data.get('id'):
        kept = load()
        if kept:
            before = kept.get('players')
            kept.update({'id': data.get('id'), 'name': data.get('name'), 'owner': data.get('owner'),
                         'players': players_kept(data.get('players'))})
            # (a player taken off on compte.raspyhub.fr : linked again later, he is a new one)
            uids = {player['uid'] for player in kept['players']}
            for key in ('renamed', 'taken'):
                if isinstance(kept.get(key), dict):
                    kept[key] = {uid: name for uid, name in kept[key].items() if uid in uids}
            # (the images of the accounts : compared with those of the borne, sync_avatars)
            kept['server_avatars'] = {player['uid']: player.get('avatar') for player in data.get('players') or []
                                      if isinstance(player, dict) and player.get('uid')}
            save(kept)
            if kept['players'] != before:
                _players['changes'] += 1
        return data
    if status == 401:
        return 'unknown'
    return None


def refresh_later(version, logs):
    '''
    The linked players read again in the background (a screen of the players opened) : those added on
    compte.raspyhub.fr are there at once, with the image of their account
    '''
    def work():
        # (the games being sent : the players were read first, there too)
        if not _sending.acquire(blocking=False):
            return
        try:
            before = players_changes()
            if refresh(version) not in (None, 'unknown') and players_changes() != before:
                sync_avatars(version, logs)
        except Exception as error:    # pylint: disable=broad-except
            logs.error(f"RaspyHub : players not read ({error})")
        finally:
            _sending.release()
    if linked():
        threading.Thread(target=work, daemon=True).start()


def players_to_take(known, had_before):
    '''
    The linked players the borne has not taken among its own yet (added on compte.raspyhub.fr, without
    the QR code) : their names, each given once (one taken off the borne afterwards does not come
    back). known(name) : a player of the borne already ; had_before(name) : one it has had (his
    trophies) : at the first time only, he was taken off on purpose
    '''
    kept = load()
    players = linked_players()
    if not players:
        return []
    first = not isinstance(kept.get('taken'), dict)
    taken = {} if first else kept['taken']
    names = []
    changed = first
    for name, uid in players:
        if uid in taken:
            continue
        # (the names are kept in raspydarts.cfg, separated by commas : what would cut them taken off)
        clean = ' '.join(re.sub('[,#%]', ' ', str(name)).split())
        if clean and clean != name:
            kept.setdefault('renamed', {})[uid] = clean
        if clean and not known(clean) and not (first and had_before(clean)):
            names.append(clean)
        taken[uid] = clean
        changed = True
    if changed:
        kept['taken'] = taken
        save(kept)
    return names


def unlink(version):
    '''
    POST /borne/forget, then the key forgotten here. True : done (or RaspyHub did not know the
    key any more), False : RaspyHub not reached (the key kept)
    '''
    status, _data = call('POST', '/borne/forget', version)
    if status == 200 or status == 401:
        forget_key()
        return True
    return False


def linked_players():
    '''
    The players of the borne linked to an account : [(their name on the borne, uid)] (a player
    renamed on the borne : his new name, RaspyHub keeps the one he had when linked)
    '''
    kept = load()
    renamed = kept.get('renamed') or {}
    found = []
    for player in kept.get('players') or []:
        if isinstance(player, dict) and player.get('uid'):
            # ('' : the player erased on the borne, his account linked to nobody here)
            name = renamed[player['uid']] if player['uid'] in renamed else player.get('local_name')
            if name:
                found.append((name, player['uid']))
    return found


def online_accounts():
    '''
    The accounts of the server of the games (online games) said to be a player of the borne linked to
    RaspyHub : {their name online : uid}. Only those whose player is still linked
    '''
    known = {uid for _name, uid in linked_players()}
    kept = load().get('online_accounts') or {}
    return {name: uid for name, uid in kept.items() if isinstance(name, str) and uid in known}


def set_online_account(name, uid):
    '''
    The account online name is the player of RaspyHub uid (None : nobody). False : the borne not linked
    '''
    from include import cjournal    # pylint: disable=import-outside-toplevel
    kept = load()
    if not kept or not name:
        return False
    accounts = kept.setdefault('online_accounts', {})
    for key in [key for key in accounts if cjournal.same(key, name)]:
        accounts.pop(key)
    if uid:
        accounts[name] = uid
    save(kept)
    return True


def players_with_accounts():
    '''
    The players linked (linked_players) and the accounts online said to be one of them : their
    games and their tickets carry his uid (the first player of an online game is the account of the
    server of the games, named as it, not as the player of the borne)
    '''
    from include import cjournal    # pylint: disable=import-outside-toplevel
    players = linked_players()
    extra = [(name, uid) for name, uid in online_accounts().items()
             if not any(cjournal.same(name, local_name) for local_name, _uid in players)]
    return players + extra


def account_of(name):
    '''
    The account a player of the borne is linked to : {'uid', 'pseudo', 'display_name', ...}, None
    '''
    uid = uid_of(name, linked_players())
    if uid is None:
        return None
    return next((player for player in load().get('players') or [] if player.get('uid') == uid), None)


def renamed(old, new):
    '''
    A player of the borne renamed or merged into another (new), or erased (None) : his account
    follows him (merged into a player linked already : the account of this one kept)
    '''
    players = linked_players()
    uid = uid_of(old, players)
    kept = load()
    if uid is None or not kept:
        return
    if new is not None and uid_of(new, players) not in (None, uid):
        new = None
    kept.setdefault('renamed', {})[uid] = new or ''
    save(kept)


def game_version():
    '''
    The version of the game (a screen without the configuration : the statistics)
    '''
    try:
        with open(cupdate.VERSION_FILE, encoding='utf-8') as file:
            return file.readline().strip()
    except OSError:
        return ''


def card(uid, place=None, version=None):
    '''
    GET /card/:uid : the card of a player on all the bornes (place : borne, online, None : all),
    with his level and his place (standing). None : RaspyHub not reached, or not linked any more
    '''
    status, data = call('GET', f'/card/{uid}' + (f'?place={place}' if place else ''), version or game_version())
    return data if status == 200 and isinstance(data.get('total'), dict) else None


def ranking(crit, period, uid, place=None, version=None):
    '''
    GET /ranking : the players ranked for a criterion over a period, the place of this one. None :
    RaspyHub not reached
    '''
    query = f'?crit={crit}&period={period}&uid={uid}' + (f'&place={place}' if place else '')
    status, data = call('GET', '/ranking' + query, version or game_version())
    return data if status == 200 and isinstance(data.get('top'), list) else None


_matches = {'list': [], 'read': 0.0}


def tournament_matches(version=None, logs=None):
    '''
    GET /tournaments : the matches the linked players have to play (tournaments of compte.raspyhub.fr),
    kept for the screen of the players. The list, None : RaspyHub not reached (the last one kept)
    '''
    if not linked():
        _matches.update(list=[], read=time.time())
        return []
    status, data = call('GET', '/tournaments', version or game_version())
    if status != 200 or not isinstance(data.get('matches'), list):
        if logs is not None and status is not None:
            logs.warning(f"RaspyHub : tournament matches not read ({status} {data.get('error', '')})")
        return None
    found = [item for item in data['matches'] if isinstance(item, dict) and isinstance(item.get('match'), int)
             and isinstance(item.get('tournament'), dict) and isinstance(item.get('opponent'), dict)]
    _matches.update(list=found, read=time.time())
    return found


def matches_here():
    '''
    The matches which can be played on this borne : the two players linked to it (their names on the
    borne), the game of the tournament : [{'match', 'player', 'opponent', 'tournament', ...}]
    '''
    names = {uid: name for name, uid in linked_players()}
    here = []
    seen = set()
    for item in _matches['list']:
        # (the two players linked here : the match given once for each of them, shown once)
        if item['match'] in seen:
            continue
        place = (item['tournament'].get('place') or 'any')
        mine, theirs = names.get(item.get('player')), names.get(item['opponent'].get('uid'))
        if mine and theirs and item['opponent'].get('here') is not False and place in ('any', 'borne'):
            here.append({**item, 'player_name': mine, 'opponent_name': theirs})
            seen.add(item['match'])
    return here


def tournament_matches_later(version, logs):
    ''' tournament_matches in the background (the screen of the players never waits) '''
    def work():
        try:
            tournament_matches(version, logs)
        except Exception as error:    # pylint: disable=broad-except
            if logs is not None:
                logs.error(f"RaspyHub : tournament matches not read ({error})")
    threading.Thread(target=work, daemon=True).start()


def tickets(host, port, names, version=None):
    '''
    POST /tickets : the players of the borne linked to an account proved to a server of the games
    (online games) : {their name : a ticket}, given to the server, which asks RaspyHub whose they
    are (2 minutes, once). The server known by its address alone, else with its port ; {} : none
    linked, RaspyHub not reached, or a server it does not know (the players « non vérifiés »)
    '''
    if not linked():
        return {}
    players = players_with_accounts()
    uids = {}
    for name in names:
        uid = uid_of(name, players)
        if uid and uid not in uids.values():
            uids[name] = uid
    if not uids:
        return {}
    for server in (str(host), f'{host}:{port}'):
        status, data = call('POST', '/tickets', version or game_version(),
                            {'server': server, 'uids': list(uids.values())[:16]})
        if status == 404 and data.get('error') == 'unknown_server':
            continue
        if status != 200 or not isinstance(data.get('tickets'), list):
            return {}
        given = {item.get('uid'): item.get('ticket') for item in data['tickets'] if isinstance(item, dict)}
        return {name: given[uid] for name, uid in uids.items() if isinstance(given.get(uid), str)}
    return {}


def set_display_name(uid, name, version):
    '''
    PATCH /borne/players/:uid : the name on the bornes of an account (the same everywhere). True :
    done, False : refused or RaspyHub not reached
    '''
    status, data = call('PATCH', f'/borne/players/{uid}', version, {'display_name': name})
    if status == 200:
        kept = load()
        if kept:
            kept['players'] = players_kept(data.get('players'))
            save(kept)
        return True
    return False


def create_managed(local_name, version):
    '''
    POST /borne/managed : an account managed by the owner of the borne (a child, a player without
    a phone), linked to this player of the borne ; he can take it later (a code given on
    compte.raspyhub.fr), his games kept. (True, None) : done ; (False, error) : 'no_owner',
    'unreachable' or the error of RaspyHub
    '''
    status, data = call('POST', '/borne/managed', version, {'local_name': local_name})
    if status in (200, 201) and isinstance(data.get('player'), dict) and data['player'].get('uid'):
        # The players of the borne read again (the new one with his consents, his image)
        if refresh(version) in (None, 'unknown'):
            kept = load()
            if kept:
                kept['players'] = (kept.get('players') or []) + players_kept([data['player']])
                save(kept)
        return True, None
    return False, data.get('error') or ('unreachable' if status is None else str(status))


def unlink_player(uid, version):
    '''
    DELETE /borne/players/:uid (his account stays). True : done, False : RaspyHub not reached
    '''
    status, data = call('DELETE', f'/borne/players/{uid}', version)
    if status in (200, 404):
        kept = load()
        if kept:
            kept['players'] = players_kept(data.get('players')) if status == 200 else \
                [player for player in kept.get('players') or [] if player.get('uid') != uid]
            (kept.get('renamed') or {}).pop(uid, None)
            save(kept)
        return True
    return False


def uid_of(name, players):
    '''
    The account of a player of the borne (his name in the journal), None : not linked
    '''
    from include import cjournal    # pylint: disable=import-outside-toplevel
    for local_name, uid in players:
        if cjournal.same(local_name, name):
            return uid
    return None


def outgoing(entry, players):
    '''
    A game of the journal as RaspyHub takes it : the uid on the line of a linked player, no name
    for the others (their place, their result and their figures only) but the robots. None : no
    linked player in it (RaspyHub would not keep it)
    '''
    rows = []
    found = False
    for row in entry.get('players') or []:
        row = dict(row)
        uid = uid_of(row.get('name'), players) if row.get('kind') == 'local' else None
        if uid:
            row['uid'] = uid
            found = True
        if row.get('kind') != 'robot':
            # (RaspyHub knows the linked players by their uid)
            row['name'] = ''
        rows.append(row)
    if not found:
        return None
    game = dict(entry)
    game['players'] = rows
    return game


def sent_file():
    from include import cjournal    # pylint: disable=import-outside-toplevel
    return os.path.join(os.path.dirname(cjournal.path()), 'raspyhub.json')


def sent_ids():
    '''
    The games of the journal RaspyHub has answered for (accepted, already there, ignored, refused)
    '''
    try:
        with open(sent_file(), encoding='utf-8') as file:
            data = json.load(file)
        return set(data.get('done') or [])
    except (OSError, ValueError, AttributeError):
        return set()


def keep_sent(done):
    temporary = sent_file() + '.tmp'
    with open(temporary, 'w', encoding='utf-8') as file:
        json.dump({'done': sorted(done)}, file)
    os.replace(temporary, sent_file())


def avatar_local(avatars, name):
    '''
    The image chosen for a player on the borne, as compared with RaspyHub : 'category/file.png', the
    full path of an image, None : none chosen
    '''
    return avatars.chosen_of(name) or None


def push_avatar(uid, chosen, base, version):
    '''
    The image chosen on the borne sent to the account (PUT, DELETE when none) : (status, answer)
    '''
    from include import cavatars    # pylint: disable=import-outside-toplevel
    headers = {'X-Avatar-Base': base or 'none'}
    if chosen is None:
        return call('DELETE', f'/avatars/{uid}', version, headers=headers)
    if not os.path.isabs(chosen) and chosen.split('/', 1)[0] in cavatars.CATEGORIES:
        return call('PUT', f'/avatars/{uid}', version, {'game': chosen}, headers=headers)
    file = cavatars.path(chosen)
    if not file or not os.path.isfile(file):
        return None, {}
    with open(file, 'rb') as source:
        content = source.read()
    if len(content) > 1024 ** 2:
        return None, {}
    headers['Content-Type'] = 'image/jpeg' if file.lower().endswith(('.jpg', '.jpeg')) else 'image/png'
    return call('PUT', f'/avatars/{uid}', version, data=content, headers=headers)


def adopt_avatar(avatars, name, avatar, version, logs):
    '''
    The image of the account taken on the borne : an image of the game (if the borne has it), a
    photo fetched and kept with his images, none (his own again, drawn from his name). False : not
    taken (fetched badly, an image of the game this borne has not)
    '''
    from include import cavatars    # pylint: disable=import-outside-toplevel
    if not avatar:
        avatars.choose(name, None)
        return True
    if avatar.get('kind') == 'game':
        ref = str(avatar.get('ref') or '')
        if cavatars.path(ref) and os.path.isfile(cavatars.path(ref)):
            avatars.choose(name, ref)
            return True
        logs.info(f"RaspyHub : image {ref} of an account not in this version of the game, kept as it is")
        return False
    import io    # pylint: disable=import-outside-toplevel
    import requests    # pylint: disable=import-outside-toplevel
    from PIL import Image    # pylint: disable=import-outside-toplevel
    address = str(avatar.get('url') or '')
    if not address.startswith('/'):
        return False
    try:
        answer = requests.get(f'https://{HOST}{address}', timeout=TIMEOUT,
                              headers={**cupdate.HEADERS, 'Authorization': f"Bearer {load().get('token', '')}"})
        if answer.status_code != 200:
            return False
        picture = Image.open(io.BytesIO(answer.content))
        picture.load()
    except (requests.RequestException, OSError, ValueError):
        return False
    avatars.choose(name, cavatars.save_own(name, picture))
    return True


def sync_avatars(version, logs):
    '''
    The images of the linked players and of their accounts made the same : changed on the borne
    since the last time (avatars.json) : sent ; else changed on RaspyHub (its version) : taken. A
    player linked just now : the image of his account if he has one, else the one of the borne sent
    '''
    from include import cavatars    # pylint: disable=import-outside-toplevel
    kept = load()
    server = kept.get('server_avatars') or {}
    states = kept.get('avatars') or {}
    avatars = cavatars.Avatars(logs)
    changed = False
    for name, uid in linked_players():
        remote = server.get(uid)
        remote_version = remote.get('version') if isinstance(remote, dict) else None
        local = avatar_local(avatars, name)
        state = states.get(uid)
        if state is None and remote_version is None and local is None:
            states[uid] = {'version': None, 'local': None}
            changed = True
            continue
        if state is not None and local != state.get('local') or (state is None and remote_version is None):
            # Changed on the borne (or nothing on the account yet) : sent
            status, data = push_avatar(uid, local, (state or {}).get('version'), version)
            if status == 200:
                answer = data.get('avatar')
                states[uid] = {'version': answer.get('version') if isinstance(answer, dict) else None, 'local': local}
                logs.info(f"RaspyHub : image of {name} sent to his account")
                changed = True
                continue
            if status == 409 and 'avatar' in data:
                remote = data.get('avatar')
                remote_version = remote.get('version') if isinstance(remote, dict) else None
            else:
                logs.warning(f"RaspyHub : image of {name} not sent ({status} {data.get('error', '')})")
                continue
        elif state is not None and remote_version == state.get('version'):
            continue
        # Changed on RaspyHub (or changed on both : the last one, RaspyHub's) : taken
        if adopt_avatar(avatars, name, remote, version, logs):
            logs.info(f"RaspyHub : image of the account of {name} taken")
        states[uid] = {'version': remote_version, 'local': avatar_local(avatars, name)}
        changed = True
    if changed:
        kept = load()
        if kept:
            kept['avatars'] = states
            save(kept)


# At most in one sending of trophies (RaspyHub : 16 players), and what it takes as a trophy
TROPHY_PLAYERS = 16
TROPHY_ID = re.compile(r'[A-Z0-9_]{2,64}')
# The accounts which do not keep their statistics : not asked again before the next start of the game
_no_trophies = set()


def trophies_file():
    from include import cjournal    # pylint: disable=import-outside-toplevel
    return os.path.join(os.path.dirname(cjournal.path()), 'raspyhub_trophies.json')


def trophies_state():
    '''
    {uid: {'sent': [the trophies RaspyHub has], 'waiting': {trophy: when it was seen, None : before
    the first sending}}}
    '''
    try:
        with open(trophies_file(), encoding='utf-8') as file:
            data = json.load(file)
        return {uid: {'sent': list(kept.get('sent') or []), 'waiting': dict(kept.get('waiting') or {})}
                for uid, kept in data.items()}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


def keep_trophies(state):
    os.makedirs(os.path.dirname(trophies_file()), exist_ok=True)
    temporary = trophies_file() + '.tmp'
    with open(temporary, 'w', encoding='utf-8') as file:
        json.dump(state, file)
    os.replace(temporary, trophies_file())


def send_trophies(version, logs):
    '''
    The trophies of the linked players not sent yet, sent to RaspyHub (POST /trophies). A trophy
    unlocked while RaspyHub is not reached keeps its date. The number of trophies new for RaspyHub
    '''
    from include import cjournal, ctrophies    # pylint: disable=import-outside-toplevel
    try:
        with open(ctrophies.DATA_FILE, encoding='utf-8') as file:
            cards = json.load(file)
    except (OSError, ValueError):
        # (no player yet, or the file being written : the next time)
        return 0
    before = trophies_state()
    now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    # (an account not linked any more is forgotten : linked again, all is sent again)
    state = {}
    for name, uid in linked_players():
        owned = {trophy for key, card_kept in cards.items() if isinstance(card_kept, dict) and cjournal.same(key, name)
                 for trophy in card_kept.get('trophies') or [] if isinstance(trophy, str) and TROPHY_ID.fullmatch(trophy)}
        kept = before.get(uid)
        sent = set(kept['sent']) if kept else set()
        dates = kept['waiting'] if kept else {}
        state[uid] = {'sent': sorted(sent),
                      'waiting': {trophy: dates.get(trophy, now if kept else None) for trophy in sorted(owned - sent)}}
    if state != before:
        keep_trophies(state)
    waiting = [uid for uid, kept in state.items() if kept['waiting'] and uid not in _no_trophies]
    count = 0
    while waiting:
        batch, waiting = waiting[:TROPHY_PLAYERS], waiting[TROPHY_PLAYERS:]
        status, data = call('POST', '/trophies', version, {'players': [
            {'uid': uid, 'trophies': [{'id': trophy, 'at': when} if when else trophy
                                      for trophy, when in state[uid]['waiting'].items()]} for uid in batch]})
        if status != 200:
            logs.warning(f"RaspyHub : trophies not sent ({status} {data.get('error', '')}), tried again later")
            break
        for answer in data.get('accepted') or []:
            kept = state.get(answer.get('uid'))
            if kept is None:
                continue
            kept['sent'] = sorted(set(kept['sent']) | set(kept['waiting']))
            kept['waiting'] = {}
            count += answer.get('added') or 0
            if (answer.get('total') or 0) < len(kept['sent']):
                # Erased on RaspyHub since (the statistics refused, then kept again) : all sent the next time
                kept['waiting'] = {trophy: None for trophy in kept['sent']}
                kept['sent'] = []
        for refused in data.get('refused') or []:
            logs.warning(f"RaspyHub : trophies of a player refused ({refused.get('error')})")
            if refused.get('error') == 'no_consent' and refused.get('uid') in state:
                # (RaspyHub keeps nothing of him : all of them to send if he changes his mind)
                kept = state[refused['uid']]
                kept['waiting'].update({trophy: None for trophy in kept['sent']})
                kept['sent'] = []
                _no_trophies.add(refused['uid'])
        keep_trophies(state)
    if count:
        logs.info(f"RaspyHub : {count} trophy(ies) sent")
    return count


# At most in one sending (RaspyHub : 25 games, 64 ko)
SEND_MOST = 25
SEND_BYTES = 60000
_sending = threading.Lock()


def send_games(version, logs):
    '''
    The games of the journal not sent yet with a linked player in them, sent to RaspyHub
    (POST /games, by 25) ; the players linked read again first (a player linked since : his
    games played before sent too). The number of games sent ; RaspyHub not reached : tried again
    after the next game
    '''
    from include import cjournal    # pylint: disable=import-outside-toplevel
    if not linked() or not _sending.acquire(blocking=False):
        return 0
    try:
        if refresh(version) in (None, 'unknown'):
            return 0
        try:
            sync_avatars(version, logs)
        except Exception as error:    # pylint: disable=broad-except
            logs.error(f"RaspyHub : images not made the same ({error})")
        # The accounts made from a player of the borne, without a name of their own : his
        try:
            from include import conlinenames    # pylint: disable=import-outside-toplevel
            conlinenames.complete(version, logs)
        except Exception as error:    # pylint: disable=broad-except
            logs.error(f"RaspyHub : accounts not named ({error})")
        # The darts of the players for their robots, the robots added to the borne (include/craspyhubrobots.py)
        try:
            from include import craspyhubrobots    # pylint: disable=import-outside-toplevel
            craspyhubrobots.send_darts(version, logs)
            craspyhubrobots.sync(version, logs)
        except Exception as error:    # pylint: disable=broad-except
            logs.error(f"RaspyHub : robots not sent or not read ({error})")
        # The matches of tournaments to play (the screen of the players : include/cplayersscreen.py)
        try:
            tournament_matches(version, logs)
        except Exception as error:    # pylint: disable=broad-except
            logs.error(f"RaspyHub : tournament matches not read ({error})")
        try:
            send_trophies(version, logs)
        except Exception as error:    # pylint: disable=broad-except
            logs.error(f"RaspyHub : trophies not sent ({error})")
        players = players_with_accounts()
        if not players:
            return 0
        done = sent_ids()
        waiting = []
        for entry in cjournal.entries():
            if entry.get('id') in done:
                continue
            game = outgoing(entry, players)
            if game is not None:
                waiting.append(game)
        count = 0
        while waiting:
            batch = waiting[:SEND_MOST]
            while len(batch) > 1 and len(json.dumps({'games': batch}, ensure_ascii=False).encode('utf-8')) > SEND_BYTES:
                batch = batch[:len(batch) // 2]
            status, data = call('POST', '/games', version, {'games': batch})
            if status != 200:
                logs.warning(f"RaspyHub : games not sent ({status} {data.get('error', '')}), tried again later")
                break
            answered = set(data.get('accepted') or []) | set(data.get('duplicate') or []) | set(data.get('ignored') or [])
            for refused in data.get('rejected') or []:
                if isinstance(refused, dict):
                    answered.add(refused.get('id'))
                    logs.warning(f"RaspyHub : game {refused.get('id')} refused ({refused.get('error')})")
            # (an answer without the games sent : not sent again and again in this loop)
            answered |= {game['id'] for game in batch}
            done |= answered
            keep_sent(done & {entry.get('id') for entry in cjournal.entries()})
            count += len(data.get('accepted') or [])
            waiting = waiting[len(batch):]
        if count:
            logs.info(f"RaspyHub : {count} game(s) sent")
        return count
    except Exception as error:    # pylint: disable=broad-except
        logs.error(f"RaspyHub : games not sent ({error})")
        return 0
    finally:
        _sending.release()


def send_games_later(version, logs):
    '''
    send_games in the background : the game never waits for the network
    '''
    if linked():
        threading.Thread(target=send_games, args=(version, logs), daemon=True).start()


class Pairing:
    '''
    The code asked, then RaspyHub asked every few seconds (a thread) until it is accepted, refused,
    out of time, or the screen left. state : 'asking', 'waiting', 'ok', 'denied', 'expired', 'error'
    '''

    def __init__(self, version, logs, local_name=None):
        self.version = version
        self.logs = logs
        self.local_name = local_name
        self.player = None
        self.state = 'asking'
        self.code = None
        self.error = None
        self.ends = 0
        self.stopped = threading.Event()
        threading.Thread(target=self.work, daemon=True).start()

    def stop(self):
        self.stopped.set()

    def work(self):
        code, error = ask_code(self.version, self.local_name)
        if self.stopped.is_set():
            return
        if code is None:
            self.logs.error(f"RaspyHub : no code to link the borne ({error})")
            self.error = error
            self.state = 'error'
            return
        self.code = code
        self.ends = time.monotonic() + int(code.get('expires_in') or 600)
        interval = max(2, int(code.get('interval') or 5))
        self.state = 'waiting'
        self.logs.info(f"RaspyHub : code {code.get('user_code')} shown to link the borne")
        while not self.stopped.wait(interval):
            result, data = ask_token(code['device_code'], self.version)
            if self.stopped.is_set():
                return
            if result == 'ok':
                if self.local_name:
                    self.player = data['player']
                    # (the list of the players of the borne read again : his uid kept)
                    refresh(self.version)
                    self.logs.info("RaspyHub : a player of the borne linked to an account")
                else:
                    keep_borne(data)
                    self.logs.info(f"RaspyHub : borne linked ({data['borne'].get('id')})")
                self.state = 'ok'
                return
            if result == 'slow_down':
                interval += 5
            elif result == 'access_denied':
                self.state = 'denied'
                return
            elif result in ('expired_token', 'invalid_grant') or time.monotonic() > self.ends:
                self.state = 'expired'
                return


def link_screen(screen, wizard=False, local_name=None):
    '''
    The screen to link the borne (local_name : one of its players, to his account) : the QR code
    of the page and the code in letters, until the code is accepted ('linked'), Retour ('back') or
    Plus tard in the wizard ('later')
    '''
    import pygame    # pylint: disable=import-outside-toplevel
    from include import cbganim    # pylint: disable=import-outside-toplevel
    from include import clogsend    # pylint: disable=import-outside-toplevel
    from include.cscreen import ENTER_KEYS, ESCAPE_KEYS, LEFT_KEYS, RIGHT_KEYS    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    colors = screen.colorset
    version = screen.config.pyDartsVersion

    @cbganim.moving
    def shown(screen):
        pairing = Pairing(version, screen.logs, local_name)
        width, height = screen.res['x'], screen.res['y']
        portrait = height > width
        unit_y = height / 16
        area = pygame.Rect(int(width * .06), int(2.6 * unit_y), int(width * .88), int(10.6 * unit_y))
        font = screen.get_font(max(10, int(min(width, height) / 32)))
        big = screen.get_font(max(16, int(min(width, height) / 10)))
        picture = None
        buttons = ('back', 'later') if wizard else ('back',)
        selected = buttons[-1]
        try:
            while True:
                if pairing.state == 'ok':
                    shown.player = pairing.player
                    return 'linked'
                if pairing.code and picture is None:
                    side = int(min(area.w * (1 if portrait else .42), area.h * (.5 if portrait else .95)))
                    picture = clogsend.qr_picture(pairing.code.get('verification_uri_complete') or 'https://' + TYPED_PAGE, side, False)
                screen.display_background()
                white = screen.text_on_background()
                if local_name:
                    screen.menu_header(translate('raspyhub-player-title').replace('{name}', local_name),
                                       translate('raspyhub-player-sub'))
                else:
                    screen.menu_header(translate('raspyhub-link-title'), translate('raspyhub-link-sub'))
                texts = area.copy()
                if picture is not None and pairing.state == 'waiting':
                    if portrait:
                        screen.screen.blit(picture, (area.centerx - picture.get_width() // 2, area.y))
                        texts = pygame.Rect(area.x, area.y + picture.get_height() + screen.margin, area.w,
                                            area.h - picture.get_height() - screen.margin)
                    else:
                        screen.screen.blit(picture, (area.x, area.centery - picture.get_height() // 2))
                        texts = pygame.Rect(area.x + picture.get_width() + 2 * screen.margin, area.y,
                                            area.w - picture.get_width() - 2 * screen.margin, area.h)
                lines = []
                if pairing.state == 'asking':
                    lines.append((translate('raspyhub-link-asking'), font, white))
                elif pairing.state == 'waiting':
                    lines.append((translate('raspyhub-player-scan' if local_name else 'raspyhub-link-scan'), font,
                                  white))
                    lines.append((translate('raspyhub-link-type').replace('{page}', TYPED_PAGE), font, white))
                    lines.append((pairing.code.get('user_code', ''), big, white))
                    left = max(0, int(pairing.ends - time.monotonic()))
                    lines.append((translate('raspyhub-link-waiting').replace('{time}', f'{left // 60}:{left % 60:02d}'), font,
                                  colors.get('menu-warning') or white))
                else:
                    key = {'denied': 'raspyhub-link-denied', 'expired': 'raspyhub-link-expired'}.get(pairing.state, 'raspyhub-link-error')
                    lines.append((translate(key), font, colors['menu-ko']))
                    lines.append((translate('raspyhub-link-again'), font, white))
                if wizard:
                    lines.append((translate('raspyhub-link-where'), font, white))
                rendered = []
                for text, used, color in lines:
                    for line in screen.wrapped_lines(text, used, int(texts.w * .95)):
                        rendered.append((used.render(line, True, color), used.get_linesize()))
                pos_y = texts.centery - sum(step for _, step in rendered) // 2
                for surface, step in rendered:
                    screen.screen.blit(surface, (texts.centerx - surface.get_width() // 2, pos_y + (step - surface.get_height()) // 2))
                    pos_y += step
                if wizard:
                    # The buttons of the other screens of the wizard (Retour, Suivant), not those of
                    # the theme : a new borne has none yet, they were not seen
                    from include import cwizard    # pylint: disable=import-outside-toplevel
                    zones = {'back': cwizard.back_button(screen, focused=selected == 'back'),
                             'later': cwizard.next_button(screen, focused=selected == 'later')}
                else:
                    zones = {'back': screen.display_button(selected == 'back', 'back', special='escape')}
                screen.update_screen()

                key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'PLAYERBUTTON',
                                                            'BACKUPBUTTON'], timeout=500)
                if key is False:
                    continue
                clicked = screen.is_clicked(zones, key)
                if clicked is not False and clicked is not None:
                    return clicked
                if key in ESCAPE_KEYS or key in ('escape', 'BACKUPBUTTON'):
                    return 'back'
                if key in LEFT_KEYS + RIGHT_KEYS and len(buttons) > 1:
                    selected = buttons[(buttons.index(selected) + 1) % len(buttons)]
                elif key in ENTER_KEYS or key in ('enter', 'space', 'PLAYERBUTTON'):
                    if pairing.state in ('denied', 'expired', 'error'):
                        # A new code
                        pairing.stop()
                        pairing = Pairing(version, screen.logs, local_name)
                        picture = None
                    else:
                        return selected
        finally:
            pairing.stop()

    shown.player = None
    result = shown(screen)
    if result == 'linked' and local_name:
        player = shown.player or {}
        clogsend.window(screen, [(translate('raspyhub-player-linked'), .08, colors['menu-ok']),
                                 (local_name, .07, colors['menu-text-white']),
                                 (translate('raspyhub-player-account').replace('{name}', shown_name(player))
                                  .replace('{pseudo}', player.get('pseudo') or ''), .055, colors['menu-text-white'])])
    elif result == 'linked':
        done_window(screen)
        # (its players already linked if it was linked before : their games sent)
        send_games_later(version, screen.logs)
    return result


def done_window(screen):
    '''
    Linked : the name of the borne, its identifier and its owner
    '''
    from include import clogsend    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    colors = screen.colorset
    kept = load()
    rows = [(translate('raspyhub-linked'), .09, colors['menu-ok']),
            (kept.get('name') or '', .07, colors['menu-text-white']),
            (translate('raspyhub-id').replace('{id}', shown_id(kept.get('id'))), .055, colors['menu-text-white'])]
    owner = shown_name(kept.get('owner'))
    if owner:
        rows.append((translate('raspyhub-owner').replace('{name}', owner), .055, colors['menu-text-white']))
    rows.append((translate('raspyhub-linked-then'), .045, colors['menu-text-white']))
    clogsend.window(screen, rows)


def borne_screen(screen):
    '''
    The borne linked : what RaspyHub knows of it now (its name, identifier, owner, players)
    '''
    import queue    # pylint: disable=import-outside-toplevel
    from include import caccount    # pylint: disable=import-outside-toplevel
    from include import clogsend    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    colors = screen.colorset
    results = queue.Queue(maxsize=1)
    threading.Thread(target=lambda: results.put((refresh(screen.config.pyDartsVersion), None)), daemon=True).start()
    borne, _error = caccount.wait_screen(screen, ('raspyhub-reading',), results)
    if borne == 'unknown':
        screen.message([translate('raspyhub-unknown')], 3500, colors['menu-ko'])
        return
    kept = load()
    rows = [(kept.get('name') or '', .08, colors['menu-text-white']),
            (translate('raspyhub-id').replace('{id}', shown_id(kept.get('id'))), .055, colors['menu-text-white'])]
    owner = shown_name(kept.get('owner'))
    if owner:
        rows.append((translate('raspyhub-owner').replace('{name}', owner), .055, colors['menu-text-white']))
    if isinstance(borne, dict):
        players = [shown_name(player) for player in borne.get('players') or []]
        rows.append((translate('raspyhub-players').replace('{count}', str(len(players))), .05, colors['menu-text-white']))
        if players:
            rows.append((', '.join(name for name in players if name), .045, colors['menu-text-white']))
    else:
        rows.append((translate('raspyhub-unreachable'), .05, colors['menu-ko']))
    clogsend.window(screen, rows)


def unlink_screen(screen):
    '''
    Délier, asked first
    '''
    import queue    # pylint: disable=import-outside-toplevel
    from include import caccount    # pylint: disable=import-outside-toplevel
    if not screen.wait_validation('raspyhub-unlink-question'):
        return
    results = queue.Queue(maxsize=1)
    threading.Thread(target=lambda: results.put((unlink(screen.config.pyDartsVersion), None)), daemon=True).start()
    done, _error = caccount.wait_screen(screen, ('raspyhub-unlinking',), results)
    if done is None:
        return
    if done:
        screen.logs.info("RaspyHub : borne unlinked")
    screen.message([screen.lang.translate('raspyhub-unlinked' if done else 'raspyhub-unreachable')], 2500,
                   screen.colorset['menu-ok' if done else 'menu-ko'])
