#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
The robots of the players and RaspyHub (include/cghost.py : a robot throws as its player does) :

- The darts of the players linked to an account who accepted « mes parties peuvent servir à créer un
  robot » (consents.robot) sent to RaspyHub (POST /robots/darts), which keeps their last 3000 darts from
  all the bornes. Each dart recorded by cghost is put in ~/.raspydarts/ghosts/raspyhub-a-envoyer.jsonl
  ([uid, aimed, hit]) while the borne is linked, sent after the games ; the darts recorded before
  (his file of the borne) sent once, when he accepts. A player who has not accepted : his darts not kept
  there, never sent.
- The robots added to the borne from compte.raspyhub.fr (GET /borne/robots : players met online) : their
  darts (GET /robots/:uid) kept in ~/.raspydarts/ghosts/raspyhub/<uid>.jsonl, their image beside, the list
  in robots.json : proposed in « Robot d'un joueur » with their level (0 to 5 : 1 = Robot Noob ... 5 =
  Robot Expert). A robot gone from the list (removed on the page, consent withdrawn) : forgotten here.

The contract : serveur/raspyjoueurs/README.md of RaspyHub (Robots).
"""

import hashlib
import json
import os
import threading
import time

from include import craspyhub
from include import cghost

PENDING = 'raspyhub-a-envoyer.jsonl'
HUB_DIR = 'raspyhub'
REGISTRY = 'robots.json'
# RaspyHub : 16 players, 1000 darts each at most in one sending
SEND_PLAYERS = 16
SEND_DARTS = 1000
# At most so many sendings after a game (the rest : after the next one)
SEND_MOST = 6
# The level of a robot (key of RaspyHub) : the robot of the game it is like (cavatars.ROBOT_LEVELS)
LEVEL_KEYS = ('noob', 'beginner', 'intermediate', 'pro', 'expert')

_lock = threading.RLock()
_registry = {'stamp': None, 'robots': []}


# ------------------------------------------------------------------ the darts sent
def pending_path():
    return os.path.join(cghost.ghost_dir(), PENDING)


def queue(player, aim, hit):
    '''
    A dart of a player of the borne (cghost.record) : kept to be sent if he is linked to an account
    '''
    if not craspyhub.linked():
        return
    uid = craspyhub.uid_of(player, craspyhub.linked_players())
    if not uid:
        return
    with _lock:
        try:
            os.makedirs(cghost.ghost_dir(), exist_ok=True)
            with open(pending_path(), 'a', encoding='utf-8') as file:
                file.write(json.dumps([uid, aim, hit]) + '\n')
        except OSError:
            pass


def take_pending():
    '''
    The darts waiting ({uid : [[aimed, hit]]}), taken out of their file (put back if not sent)
    '''
    darts = {}
    with _lock:
        try:
            with open(pending_path(), encoding='utf-8') as file:
                lines = file.readlines()
            os.remove(pending_path())
        except OSError:
            return darts
    for line in lines:
        try:
            uid, aim, hit = json.loads(line)
        except (ValueError, TypeError):
            continue
        if isinstance(uid, str):
            darts.setdefault(uid, []).append([aim, hit])
    return darts


def put_back(darts):
    ''' Darts not sent : waiting again (before those recorded meanwhile) '''
    if not darts:
        return
    with _lock:
        try:
            try:
                with open(pending_path(), encoding='utf-8') as file:
                    newer = file.read()
            except OSError:
                newer = ''
            with open(pending_path(), 'w', encoding='utf-8') as file:
                for uid, items in darts.items():
                    file.writelines(json.dumps([uid, aim, hit]) + '\n' for aim, hit in items)
                file.write(newer)
        except OSError:
            pass


def consenting():
    '''
    The linked players who accepted that their darts make a robot : {uid : their name on the borne}
    '''
    names = dict((uid, name) for name, uid in craspyhub.linked_players())
    return {player['uid']: names[player['uid']] for player in craspyhub.load().get('players') or []
            if isinstance(player, dict) and player.get('uid') in names
            and isinstance(player.get('consents'), dict) and player['consents'].get('robot') is True}


def send_darts(version, logs):
    '''
    POST /robots/darts : the darts of the consenting players, those of before first (once). The number
    of darts RaspyHub took
    '''
    allowed = consenting()
    waiting = take_pending()
    # (a player who has not accepted, or not linked any more : his darts not kept)
    waiting = {uid: items for uid, items in waiting.items() if uid in allowed}
    kept = craspyhub.load()
    backfill = dict(kept.get('robot_backfill') or {})
    for uid, name in allowed.items():
        if backfill.get(uid) == 'done':
            continue
        # His darts of before (his file of the borne, which has the waiting ones too) : from where it stopped
        old = cghost.read(name)[int(backfill.get(uid) or 0):]
        waiting[uid] = [list(item) for item in old]
        backfill[uid] = int(backfill.get(uid) or 0)
    added = 0
    try:
        for _ in range(SEND_MOST):
            if not any(waiting.values()):
                break
            players, sent = [], {}
            for uid, items in waiting.items():
                if items and len(players) < SEND_PLAYERS:
                    chunk = items[:SEND_DARTS]
                    sent[uid] = len(chunk)
                    batch = hashlib.sha1(json.dumps([uid, chunk]).encode('utf-8')).hexdigest()[:24]
                    players.append({'uid': uid, 'batch': batch, 'darts': chunk})
            status, data = craspyhub.call('POST', '/robots/darts', version, {'players': players})
            if status != 200:
                logs.warning(f"RaspyHub : robot darts not sent ({status} {data.get('error', '')}), tried again later")
                break
            for item in data.get('accepted') or []:
                if isinstance(item, dict):
                    added += int(item.get('added') or 0)
            for item in data.get('refused') or []:
                if isinstance(item, dict):
                    logs.info(f"RaspyHub : robot darts of a player refused ({item.get('error')})")
            # Answered (taken or refused) : not sent again
            for uid, count in sent.items():
                waiting[uid] = waiting[uid][count:]
                if isinstance(backfill.get(uid), int):
                    backfill[uid] += count
                    if not waiting[uid]:
                        backfill[uid] = 'done'
    finally:
        # The darts of before not sent : read again from the file next time ; the new ones : waiting again
        put_back({uid: items for uid, items in waiting.items() if items and not isinstance(backfill.get(uid), int)})
        kept = craspyhub.load()
        if kept:
            kept['robot_backfill'] = {uid: state for uid, state in backfill.items() if uid in allowed}
            craspyhub.save(kept)
    if added:
        logs.info(f"RaspyHub : {added} robot dart(s) sent")
    return added


# ------------------------------------------------------------------ the robots added to the borne
def hub_dir():
    return os.path.join(cghost.ghost_dir(), HUB_DIR)


def robots():
    '''
    The robots added from RaspyHub, as last read : [{'uid', 'name', 'darts', 'level', 'image', ...}]
    '''
    path = os.path.join(hub_dir(), REGISTRY)
    try:
        stamp = os.stat(path).st_mtime_ns
    except OSError:
        return []
    with _lock:
        if stamp != _registry['stamp']:
            try:
                with open(path, encoding='utf-8') as file:
                    items = json.load(file).get('robots')
            except (OSError, ValueError, AttributeError):
                items = []
            _registry['robots'] = [item for item in items or [] if isinstance(item, dict) and item.get('uid') and item.get('name')]
            _registry['stamp'] = stamp
        return list(_registry['robots'])


def robot_of(name):
    ''' The robot added from RaspyHub of this name (the player of a ghost), None '''
    key = str(name).casefold()
    return next((robot for robot in robots() if robot['name'].casefold() == key), None)


def darts_file(uid):
    return os.path.join(hub_dir(), f"{uid}.jsonl")


def image_of(name):
    ''' The image of a robot added from RaspyHub (a full path), None '''
    robot = robot_of(name)
    image = (robot or {}).get('image')
    return image if image and os.path.isfile(image) else None


def level_text(level, translate):
    '''
    « Robot Débutant · 2,4 / 5 » : what a level of RaspyHub is like ('' : not known)
    '''
    if not isinstance(level, dict) or not isinstance(level.get('value'), (int, float)):
        return ''
    value = f"{float(level['value']):.1f}".replace('.', ',')
    key = level.get('key')
    if key in LEVEL_KEYS:
        return f"{translate(f'robot-level-{LEVEL_KEYS.index(key) + 1}')} · {value} / 5"
    return f"{value} / 5"


def taken(name, linked_names):
    ''' A name a robot of RaspyHub must not take : a player of the borne (linked, or with darts kept) '''
    return name.casefold() in linked_names or os.path.isfile(cghost.file_of(name))


def fetch_image(uid, avatar, old, target=None):
    '''
    The image of a robot : an image of the game (its path), a photo fetched and kept beside its darts.
    old : the one kept before ({'version', 'image'}) ; target : the file of the photo, elsewhere
    '''
    from include import cavatars    # pylint: disable=import-outside-toplevel
    if not isinstance(avatar, dict):
        return None
    if avatar.get('kind') == 'game':
        return cavatars.path(str(avatar.get('ref') or ''))
    if old and old.get('avatar_version') == avatar.get('version') and old.get('image') and os.path.isfile(old['image']):
        return old['image']
    address = str(avatar.get('url') or '')
    if not address.startswith('/'):
        return None
    import io    # pylint: disable=import-outside-toplevel
    import requests    # pylint: disable=import-outside-toplevel
    from PIL import Image    # pylint: disable=import-outside-toplevel
    try:
        answer = requests.get(f'https://{craspyhub.HOST}{address}', timeout=craspyhub.TIMEOUT,
                              headers={**craspyhub.cupdate.HEADERS, 'Authorization': f"Bearer {craspyhub.load().get('token', '')}"})
        if answer.status_code != 200:
            return None
        picture = Image.open(io.BytesIO(answer.content))
        picture.load()
        target = target or os.path.join(hub_dir(), f"{uid}.png")
        picture.convert('RGBA').save(target)
        return target
    except (requests.RequestException, OSError, ValueError):
        return None


def sync(version, logs):
    '''
    GET /borne/robots : the robots added to the borne, their darts read again when they changed. The
    robots, None : RaspyHub not reached (those read before kept)
    '''
    if not craspyhub.linked():
        return None
    status, data = craspyhub.call('GET', '/borne/robots', version)
    if status != 200 or not isinstance(data.get('robots'), list):
        return None
    before = {robot['uid']: robot for robot in robots()}
    linked_names = {name.casefold() for name, _uid in craspyhub.linked_players()}
    listed = []
    os.makedirs(hub_dir(), exist_ok=True)
    for item in data['robots']:
        if not isinstance(item, dict) or not isinstance(item.get('uid'), str):
            continue
        uid, old = item['uid'], before.get(item['uid'])
        base = str(item.get('display_name') or item.get('pseudo') or 'RaspyHub').strip()[:30]
        name = base if not taken(base, linked_names) else f"{base} (RaspyHub)"
        if name.casefold() in {robot['name'].casefold() for robot in listed}:
            name = f"{base} ({uid[:4]})"
        if not old or old.get('updated_at') != item.get('updated_at') or not os.path.isfile(darts_file(uid)):
            status, darts = craspyhub.call('GET', f'/robots/{uid}', version)
            if status != 200 or not isinstance(darts.get('darts'), list):
                if old:
                    listed.append(old)
                continue
            with open(f"{darts_file(uid)}.tmp", 'w', encoding='utf-8') as file:
                file.writelines(json.dumps(dart) + '\n' for dart in darts['darts'] if isinstance(dart, list) and len(dart) == 2)
            os.replace(f"{darts_file(uid)}.tmp", darts_file(uid))
        avatar = item.get('avatar')
        listed.append({'uid': uid, 'name': name, 'pseudo': item.get('pseudo'), 'display_name': item.get('display_name'),
                       'darts': int(item.get('darts') or 0), 'updated_at': item.get('updated_at'), 'level': item.get('level'),
                       'avatar_version': avatar.get('version') if isinstance(avatar, dict) else None,
                       'image': fetch_image(uid, avatar, old)})
    # The robots gone from the list : forgotten
    for uid in set(before) - {robot['uid'] for robot in listed}:
        forget_files(uid)
    write_registry(listed)
    if len(listed) != len(before) or set(before) != {robot['uid'] for robot in listed}:
        logs.info(f"RaspyHub : {len(listed)} robot(s) added to the borne")
    return listed


def forget_files(uid):
    ''' The darts and the image of a robot of RaspyHub : deleted from the borne '''
    for path in (darts_file(uid), os.path.join(hub_dir(), f"{uid}.png")):
        try:
            os.remove(path)
        except OSError:
            pass


def write_registry(listed):
    ''' robots.json : the robots of RaspyHub of the borne '''
    os.makedirs(hub_dir(), exist_ok=True)
    with _lock:
        with open(os.path.join(hub_dir(), f"{REGISTRY}.tmp"), 'w', encoding='utf-8') as file:
            json.dump({'read_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'robots': listed}, file, ensure_ascii=False)
        os.replace(os.path.join(hub_dir(), f"{REGISTRY}.tmp"), os.path.join(hub_dir(), REGISTRY))
        # (the list known at once : the date of the file may not change between two writings close together)
        _registry['robots'] = [robot for robot in listed if robot.get('uid') and robot.get('name')]
        _registry['stamp'] = os.stat(os.path.join(hub_dir(), REGISTRY)).st_mtime_ns


def remove(uid, version, logs):
    '''
    DELETE /borne/robots/:uid : a robot of RaspyHub taken off the borne (added again from compte.raspyhub.fr
    if wanted), its darts and image deleted here. True : done (404 : already gone there too), False :
    RaspyHub not reached or refused
    '''
    status, _data = craspyhub.call('DELETE', f'/borne/robots/{uid}', version)
    if status not in (200, 404):
        return False
    write_registry([robot for robot in robots() if robot['uid'] != uid])
    forget_files(uid)
    logs.info("RaspyHub : a robot taken off the borne")
    return True
