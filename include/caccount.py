"""
Account of the borne on the server of the online games : one of its players linked to RaspyHub
(include/craspyhub.py). RaspyHub gives the borne a ticket for this server, which asks RaspyHub whose
it is and opens a session (no password typed on the borne) ; the session kept private.
"""
import json
import os
import queue
import ssl
import threading
import time
import urllib.request
import urllib.error
from http.cookies import SimpleCookie
from pathlib import Path

from include import cbganim
from include import cpaths

# Server of the online games (accounts, chat, rooms) : the first of the favorite servers
# (Divers > Favoris), chosen again in the online games screen
SERVER = 'video.chtiraspycard.fr'
BASE = 'https://' + SERVER
COOKIE = '__Host-chti_session'
# Where the players create and manage their account (QR codes of the screens)
ACCOUNT_PAGE = 'https://compte.raspyhub.fr'


def set_server(host):
    """
    Server of the online games (a favorite server : name, or name:port of the former network
    games, the port left out), the default one if none given
    """
    global SERVER, BASE
    host = str(host or '').strip().rstrip('/')
    for prefix in ('https://', 'http://', 'wss://'):
        if host.startswith(prefix):
            host = host[len(prefix):]
    host = host.split('/')[0].split(':')[0]
    if host and host not in ('False', 'None'):
        SERVER = host
        BASE = 'https://' + SERVER


def session_file():
    return Path(cpaths.user_dir()) / 'online_account.json'


def forget_session():
    try:
        session_file().unlink()
    except FileNotFoundError:
        pass


def read_session():
    try:
        data = json.loads(session_file().read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def load_session():
    try:
        data = read_session()
        if (isinstance(data.get('hub_uid'), str) and isinstance(data.get('token'), str)
                and 30 <= len(data['token']) <= 128
                and all(c.isalnum() or c in '_-' for c in data['token'])
                and isinstance(data.get('user'), dict)
                and isinstance(data['user'].get('id'), int)
                and isinstance(data['user'].get('username'), str)
                and data.get('expires', 0) > time.time()
                # An account of this server, entered by RaspyHub (sessions of before : asked again)
                and data.get('server') == SERVER):
            return data
    except (OSError, ValueError, TypeError):
        pass
    return None


def save_session(data):
    path = session_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name+'.tmp')
    fd = os.open(str(temp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as file:
            json.dump(data, file)
        os.replace(str(temp), str(path))
    finally:
        try:
            temp.unlink()
        except FileNotFoundError:
            pass


def hub_authenticate(uid, version):
    """
    The player uid of the borne (linked to RaspyHub) as the account of the borne on the server : a
    ticket of RaspyHub for this server, given to it. The session, ValueError : the key of the text
    """
    from include import craspyhub    # pylint: disable=import-outside-toplevel
    status, data = craspyhub.call('POST', '/tickets', version, {'server': SERVER, 'uids': [uid]})
    if status is None:
        raise ValueError('online-error-unreachable')
    given = [item.get('ticket') for item in data.get('tickets') or []
             if isinstance(item, dict) and item.get('uid') == uid] if status == 200 else []
    if not given or not isinstance(given[0], str):
        raise ValueError('online-error-unavailable')
    payload = json.dumps({'ticket': given[0], 'remember': True}).encode('utf-8')
    request = urllib.request.Request(BASE+'/joueurs-auth/raspyhub', data=payload,
        headers={'Content-Type':'application/json', 'Origin':BASE}, method='POST')
    try:
        with urllib.request.urlopen(request, timeout=15, context=ssl.create_default_context()) as response:
            data = json.loads(response.read(8192).decode('utf-8'))
            cookie = SimpleCookie()
            for value in response.headers.get_all('Set-Cookie', []):
                cookie.load(value)
            token = cookie[COOKIE].value
        return {'token':token, 'user':data['user'], 'server':SERVER, 'hub_uid':uid,
                'expires':time.time()+30*86400}
    except urllib.error.HTTPError as error:
        if error.code == 403:
            raise ValueError('online-error-blocked')
        if error.code == 429:
            raise ValueError('online-error-attempts')
        raise ValueError('online-error-unavailable')
    except (OSError, ValueError, KeyError):
        raise ValueError('online-error-unreachable')


def game_ticket(session):
    """
    A ticket for the server of the games, which proves the account of the borne (used once, two
    minutes at most) : the session itself is not given to it. None : the players of the borne are
    shown « not verified »
    """
    if not isinstance(session, dict) or not session.get('token'):
        return None
    request = urllib.request.Request(BASE+'/partie-jeton', data=b'{}',
        headers={'Content-Type':'application/json', 'Origin':BASE,
                 'Cookie':COOKIE+'='+session['token']}, method='POST')
    try:
        with urllib.request.urlopen(request, timeout=5, context=ssl.create_default_context()) as response:
            ticket = json.loads(response.read(4096).decode('utf-8')).get('ticket')
        return ticket if isinstance(ticket, str) else None
    except (OSError, ValueError, AttributeError):
        return None


@cbganim.moving
def wait_screen(display, texts, results):
    """
    Texts shown (keys of the translations) while a request runs in a thread, until its result
    is in results : (result, error). Back : None, None (the request ends alone)
    """
    import pygame
    from include.cchat import draw_line
    from include.cscreen import ESCAPE_KEYS
    w, h = display.res['x'], display.res['y']
    display.display_background()
    white = display.text_on_background()
    for index, text in enumerate(texts):
        draw_line(display, display.lang.translate(text), pygame.Rect(int(w*.1), int(h*(.3+index*.13)), int(w*.8), int(h*.08)),
                  white, align='Center')
    display.update_screen()
    while True:
        try:
            return results.get_nowait()
        except queue.Empty:
            pass
        if display.rpi.listen_inputs(['arrows'], ['escape'], timeout=100) in ESCAPE_KEYS:
            return None, None


def choose_player(display, players):
    """
    The player of the borne who plays online, among those linked to RaspyHub [(name, uid)] : the
    one of the last time if still linked, the only one, else chosen. None : given up
    """
    last = read_session().get('hub_uid')
    if len(players) == 1 or last in [uid for _name, uid in players]:
        return next(uid for _name, uid in players if len(players) == 1 or uid == last)
    items = [{'id': f'player{index}', 'action': 'player', 'text': name, 'shortcut': f'F{index + 1}' if index < 12 else None}
             for index, (name, _uid) in enumerate(players)]
    back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
    choice = display.run_menu('online_players_choice', items + [back], items + [back],
                              title=display.lang.translate('online-hub-choose')).get('id')
    if not isinstance(choice, str) or not choice.startswith('player'):
        return None
    return players[int(choice[6:])][1]


def login_dialog(display):
    """
    Account of the borne : one of its players linked to RaspyHub (the borne linked first if it is
    not). The session, None : given up
    """
    from include import craspyhub    # pylint: disable=import-outside-toplevel
    translate = display.lang.translate
    if not craspyhub.linked() and craspyhub.link_screen(display) != 'linked':
        return None
    players = craspyhub.linked_players()
    if not players:
        display.message([translate('online-hub-no-player')], 4000, display.colorset['menu-ko'])
        return None
    uid = choose_player(display, players)
    if uid is None:
        return None
    results = queue.Queue(maxsize=1)
    version = display.config.pyDartsVersion

    def worker():
        try:
            results.put((hub_authenticate(uid, version), None))
        except Exception as error:    # pylint: disable=broad-except
            results.put((None, str(error)))
    threading.Thread(target=worker, daemon=True).start()
    result, error = wait_screen(display, ('online-checking-account', 'online-escape-back'), results)
    if result:
        try:
            save_session(result)
        except OSError:
            # (the session kept in memory only)
            pass
        # Its games and tickets carry the uid of the player (the first player of an online game is
        # named as the account)
        craspyhub.set_online_account(result['user'].get('username'), uid)
        display.message([translate('online-logged-in').format(name=result['user'].get('username', ''))],
                        2000, display.colorset['menu-ok'])
        return result
    if error is not None:
        display.message([translate(error)], 2500, display.colorset['menu-ko'])
    return None


def logout(display):
    session = getattr(display, '_lobby_account_session', None)
    client = getattr(display, '_lobby_chat_client', None)
    if client:
        client.stop()
    display._lobby_chat_client = None
    display._lobby_account_session = None
    display._lobby_ready_online = False
    display._lobby_chat_status = 'online-account-required'
    display._lobby_chat_retry = 0
    try:
        forget_session()
    except OSError:
        pass
    if session:
        def revoke():
            request=urllib.request.Request(BASE+'/joueurs-auth/logout',data=b'{}',
                headers={'Origin':BASE,'Content-Type':'application/json',
                         'Cookie':COOKIE+'='+session['token']},method='POST')
            try:
                urllib.request.urlopen(request,timeout=8,context=ssl.create_default_context()).close()
            except Exception:
                pass
        threading.Thread(target=revoke,daemon=True).start()
