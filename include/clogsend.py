#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Écran F9 > Envoyer mes journaux : the folder logs of the game (and raspydarts.cfg) sent to RaspyHub,
with the name of the person and what goes wrong (both asked), for the one who looks after the game.
RaspyHub gives back a short code (« 4F7K ») the person gives with his message.

- The archive : journaux.tar.gz, every file of logs/ (the biggest ones cut to their end) and the
  configuration ; the passwords, tokens and keys masked first (the logs write the whole sections of
  the configuration : Config[Gallery]={'password': ...}).
- Sent by the borne itself when it reaches RaspyHub (the API of the logs, Serveur Télémétrie) ;
  without Internet : the other ways (page of the borne, Bluetooth, summary in a QR code) come later.
- RaspyHub keeps them 30 days.
"""
import io
import json
import os
import re
import socket
import tarfile
import time

from include import cpaths
from include import cupdate

API = 'https://raspystats.raspyhub.fr/api/v1/raspydarts/logs'
# Public (in the code of the borne and in the pages of RaspyHub) : the server limits the sendings
API_KEY = 'raspydarts_logs_2026'
HUB_HOST = 'raspystats.raspyhub.fr'
LIMITS = {'max_mb': 10, 'per_day': 5, 'retention_days': 30, 'name_max': 40, 'comment_max': 1000}
# Typed on the borne : shorter than what the server takes
COMMENT_MOST = 500
# A file of the logs bigger than this : its end only (the last starts of the game)
FILE_MOST = 3 * 1024 ** 2
LOGS_DIR = os.path.join(cpaths.ROOT_DIR, 'logs')
REMEMBERED = os.path.join(cpaths.user_dir(), 'cache', 'journaux.json')
# The refusals of the server shown in the language of the borne
ERRORS = {'too_large': 'logs-error-too-large', 'too_many': 'logs-error-too-many'}

# A name of setting which holds a secret : its value masked (password, token, psk, api_key, secret...)
SECRET = r'[\w.-]*(?:pass(?:word|wd|phrase)?|token|secret|psk|api[_-]?key|credential|mot[_ -]de[_ -]passe)[\w.-]*'
SECRET_PAIR = re.compile(r'''(?ix)
    (["']?)(''' + SECRET + r''')\1        # the name, quoted or not
    (\s*[:=]\s*)                          # : or =
    (?:"[^"]*"|'[^']*'|[^\s,;}\]]+)       # the value, quoted or not
''')
BEARER = re.compile(r'(?i)\b(bearer|basic)\s+[A-Za-z0-9._~+/=-]{8,}')
# user:password@ in an address (smb://, http://)
URL_PASSWORD = re.compile(r'(?i)\b([a-z][a-z0-9+.-]*://[^/\s:@]+):[^@\s/]+@')


# A line which may hold a secret : the others are not looked at closely (the whole logs through
# SECRET_PAIR : 6.7 s on a Pi 3 for 1.3 Mo, the screen stayed on « Préparation des journaux »)
MAYBE_SECRET = re.compile(r'(?i)pass|token|secret|psk|api.?key|credential|mot.de.passe|bearer|basic|://')


def scrub(text):
    '''
    A text of the logs without its secrets (the names kept, the values replaced by ***)
    '''
    lines = text.split('\n')
    for index, line in enumerate(lines):
        if MAYBE_SECRET.search(line):
            lines[index] = scrub_line(line)
    return '\n'.join(lines)


def scrub_line(text):
    '''
    A line which may hold a secret, its values masked
    '''
    text = SECRET_PAIR.sub(lambda match: f"{match.group(1)}{match.group(2)}{match.group(1)}{match.group(3)}'***'", text)
    text = BEARER.sub(lambda match: f"{match.group(1)} ***", text)
    return URL_PASSWORD.sub(lambda match: f"{match.group(1)}:***@", text)


def files():
    '''
    The files sent : [(name in the archive, path)], the logs then the configuration
    '''
    found = []
    try:
        for name in sorted(os.listdir(LOGS_DIR)):
            path = os.path.join(LOGS_DIR, name)
            if os.path.isfile(path):
                found.append((f"logs/{name}", path))
    except OSError:
        pass
    config = cpaths.config_file()
    if config and os.path.isfile(config):
        found.append((os.path.basename(config), config))
    return found


def archive():
    '''
    journaux.tar.gz in memory (bytes) : every file cleaned of its secrets, the biggest cut to their end
    '''
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w:gz', compresslevel=9) as tar:
        for name, path in files():
            try:
                with open(path, 'rb') as source:
                    size = os.fstat(source.fileno()).st_size
                    cut = size > FILE_MOST
                    if cut:
                        source.seek(size - FILE_MOST)
                    data = source.read()
            except OSError:
                continue
            text = data.decode('utf-8', errors='replace')
            if cut:
                text = f"[... {size - FILE_MOST} octets plus anciens non envoyés ...]\n" + text.split('\n', 1)[-1]
            content = scrub(text).encode('utf-8')
            info = tarfile.TarInfo(name)
            info.size = len(content)
            try:
                info.mtime = int(os.path.getmtime(path))
            except OSError:
                info.mtime = int(time.time())
            tar.addfile(info, io.BytesIO(content))
    return buffer.getvalue()


def remembered_name():
    '''
    The name typed the last time (asked again, already filled)
    '''
    try:
        with open(REMEMBERED, encoding='utf-8') as source:
            return str(json.load(source).get('name') or '')
    except (OSError, ValueError, AttributeError):
        return ''


def remember_name(name):
    try:
        os.makedirs(os.path.dirname(REMEMBERED), exist_ok=True)
        with open(REMEMBERED + '.tmp', 'w', encoding='utf-8') as target:
            json.dump({'name': name}, target, ensure_ascii=False)
        os.replace(REMEMBERED + '.tmp', REMEMBERED)
    except OSError:
        pass


def online():
    '''
    RaspyHub reached (5 s at most)
    '''
    try:
        socket.create_connection((HUB_HOST, 443), timeout=5).close()
        return True
    except OSError:
        return False


def limits(logs):
    '''
    The limits of the server, LIMITS when they cannot be read
    '''
    found = dict(LIMITS)
    try:
        import requests    # pylint: disable=import-outside-toplevel
        answer = requests.get(f"{API}/limits", headers={'X-API-Key': API_KEY}, timeout=8)
        answer.raise_for_status()
        found.update({key: value for key, value in answer.json().items() if isinstance(value, (int, float))})
    except Exception as error:    # pylint: disable=broad-except
        logs.warning(f"Logs : limits of RaspyHub not read ({error}), those of the borne used")
    return found


def send(logs, name, comment, infos, version, data):
    '''
    The sending : ('ok', code) or ('error', key of the text shown)
    '''
    try:
        import requests    # pylint: disable=import-outside-toplevel
        answer = requests.post(API + '/', headers={'X-API-Key': API_KEY},
                               data={'machine_id': cupdate.machine_id() or '?', 'version': version, 'name': name,
                                     'comment': comment, 'infos': infos, 'source': 'borne'},
                               files={'logs': ('journaux.tar.gz', data, 'application/gzip')}, timeout=(10, 120))
    except Exception as error:    # pylint: disable=broad-except
        logs.error(f"Logs : not sent ({error})")
        return 'error', 'logs-error-network'
    try:
        body = answer.json()
    except ValueError:
        body = {}
    if answer.status_code == 200 and body.get('code'):
        logs.info(f"Logs : sent to RaspyHub, code {body['code']} ({len(data)} bytes)")
        return 'ok', str(body['code'])
    logs.error(f"Logs : refused by RaspyHub ({answer.status_code} {str(answer.text)[:200]})")
    return 'error', ERRORS.get(body.get('error'), 'logs-error-refused')


def typed(screen, value, most, key, long=False):
    '''
    A text typed on the borne (keyboard, buttons, knob) : None if given up or empty ; long : in a
    wide box, on several lines
    '''
    answer = screen.input_value_item('string', str(value or ''), 1, most, text=key, long=long)
    if answer in (None, False, 'escape') or not str(answer).strip():
        return None
    return ' '.join(str(answer).split())[:most]


def run(screen, version, infos):
    '''
    Envoyer mes journaux (écran F9) : the name and the comment asked, what is sent said, the
    sending, its code shown until a touch
    '''
    def say(key, wait=3000, color='menu-ko', **values):
        text = screen.lang.translate(key)
        for name, value in values.items():
            text = text.replace('{' + name + '}', str(value))
        screen.message([text], wait, color, 'middle', 'big')

    if not online():
        say('logs-no-internet', 4000)
        return
    most = limits(screen.logs)
    name = typed(screen, remembered_name(), int(most.get('name_max') or 40), 'logs-name')
    if name is None:
        return
    remember_name(name)
    comment = typed(screen, '', min(COMMENT_MOST, int(most.get('comment_max') or COMMENT_MOST)), 'logs-comment', long=True)
    if comment is None:
        say('logs-comment-needed', 3000)
        return
    if not screen.ask_yes_no(screen.lang.translate('logs-question'),
                             screen.lang.translate('logs-explain').replace('{days}', str(most.get('retention_days') or 30))):
        return
    say('logs-preparing', 0, None)
    try:
        data = archive()
    except (OSError, tarfile.TarError) as error:
        screen.logs.error(f"Logs : archive not made ({error})")
        say('logs-error-refused')
        return
    if len(data) > float(most.get('max_mb') or 10) * 1024 ** 2:
        say('logs-error-too-large', 4000)
        return
    say('logs-sending', 0, None)
    outcome, value = send(screen.logs, name, comment, infos, version, data)
    if outcome != 'ok':
        say(value, 4000)
        return
    sent_window(screen, value, cupdate.machine_id() or '?')


def sent_window(screen, code, ident):
    '''
    Sent : the code of the sending in big, the identifier of the borne (the one of the screen F9)
    under it, both to give with the message ; until a button, a key or a touch
    '''
    import pygame    # pylint: disable=import-outside-toplevel
    colors = screen.colorset
    translate = screen.lang.translate
    width, height = screen.screen.get_size()
    # (the band « Envoi en cours » goes away)
    screen.display_background()
    window = pygame.Rect(0, 0, int(width * .6), int(height * .6))
    window.center = (width // 2, height // 2)
    screen.new_blit_rect2(window, colors['menu-header'], corners='All', border_radius=int(window.h / 12), alpha=255)
    rows = [(translate('logs-sent-title'), .09, colors['menu-ok']),
            (translate('logs-sent-code'), .05, colors['menu-text-white']),
            (code, .16, colors['menu-text-white']),
            (translate('logs-sent-id').replace('{id}', ident), .055, colors['menu-text-white']),
            (translate('logs-sent-give'), .045, colors['menu-text-white'])]
    lines = []
    for text, size, color in rows:
        font = screen.get_font(max(10, int(window.h * size)))
        for line in screen.wrapped_lines(text, font, int(window.w * .9)):
            lines.append((font.render(line, True, color), font.get_linesize()))
    top = window.centery - sum(step for _, step in lines) // 2
    for picture, step in lines:
        screen.screen.blit(picture, (window.centerx - picture.get_width() // 2, top + (step - picture.get_height()) // 2))
        top += step
    screen.update_screen()
    time.sleep(0.5)
    screen.wait_touch()
