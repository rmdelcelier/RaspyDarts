#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Écran F9 > Envoyer mes journaux : the folder logs of the game (and raspydarts.cfg) sent to RaspyHub,
with the name of the person and what goes wrong (both asked), for the one who looks after the game.
RaspyHub gives back a short code (« 4F7K ») the person gives with his message.

- The archive : journaux.tar.gz, every file of logs/ (the biggest ones cut to their end) and the
  configuration ; the passwords, tokens and keys masked first (the logs write the whole sections of
  the configuration : Config[Gallery]={'password': ...}).
- Sent by the borne itself when it reaches RaspyHub (the API of the logs, Serveur Télémétrie).
- Without Internet, the archive is made once (PAGE_DIR) and given another way, chosen :
  - the borne on a network : a QR code opens its page (include/cgallery.py, /journaux) on a phone of
    this network ; the phone gets the archive from the borne, then sends it (by its mobile data) ;
  - Bluetooth : a QR code opens the page of RaspyHub (HUB_PAGE) which reads the borne in Bluetooth
    (include/clogble.py) ; beside it, a QR code « résumé » (the last errors in the address itself)
    for an iPhone without Bluefy ;
  - a USB key : the archive written on it, sent later from a computer (HUB_PAGE).
- RaspyHub keeps them 30 days.
"""
import base64
import hashlib
import io
import json
import os
import re
import secrets
import socket
import subprocess
import sys
import tarfile
import threading
import time
import urllib.parse
import zlib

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
# Without Internet : the archive and what goes with it, for the page of the borne and the Bluetooth
PAGE_DIR = os.path.join(cpaths.user_dir(), 'cache', 'journaux')
PAGE_ARCHIVE = os.path.join(PAGE_DIR, 'journaux.tar.gz')
PAGE_META = os.path.join(PAGE_DIR, 'journaux.json')
# The page of the borne gives the archive this time after it is made (then : make it again)
PAGE_LIFE = 3600
# The page of RaspyHub : Bluetooth (#b=), summary (#r=), a file sent from a computer
HUB_PAGE = 'https://raspydarts.raspyhub.fr/journaux'
MAIN_LOG = os.path.join(LOGS_DIR, 'raspydarts.log')
# The address of the summary at most (a QR code a phone reads on the screen)
SUMMARY_MOST = 1100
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


def system_state():
    '''
    systeme.txt : the sound and the screen as they are when the logs are sent (to compare with
    logs/intro.log, written by the intro video at the start) ; nothing personal
    '''
    def command(*args):
        try:
            done = subprocess.run(list(args), capture_output=True, text=True, timeout=10, check=False)
            return (done.stdout + done.stderr).strip() or '(rien)'
        except (OSError, subprocess.SubprocessError) as error:
            return f"(non disponible : {type(error).__name__})"

    def read(path, keep=None):
        try:
            with open(path, encoding='utf-8', errors='replace') as file:
                lines = file.read().splitlines()
        except OSError:
            return '(absent)'
        if keep is not None:
            lines = [line for line in lines if keep(line)]
        return '\n'.join(lines) or '(rien)'

    tvservice = next((path for path in ('/usr/bin/tvservice', '/opt/vc/bin/tvservice') if os.path.exists(path)), 'tvservice')
    boot = '/boot/firmware/config.txt' if os.path.exists('/boot/firmware/config.txt') else '/boot/config.txt'
    sound = re.compile(r'^\s*(sound_output|soundvolume|sound_multiplier|videosound_multiplier|intro_volume|game_intro_video|sounds_[a-z_]+)\s*:')
    hdmi = re.compile(r'^\s*[^#].*(hdmi|audio|dtoverlay=vc4|display_|disable_overscan|include)', re.I)
    parts = [
        ('Allumé depuis (s)', read('/proc/uptime').split(' ')[0]),
        ('HDMI', command(tvservice, '-s')),
        ('Ports HDMI', command(tvservice, '-l')),
        ("Son déclaré par l'écran", command(tvservice, '-a')),
        ('Cartes son', read('/proc/asound/cards')),
        ('Sorties de PipeWire', command('pactl', 'list', 'short', 'sinks')),
        ('Sortie par défaut', command('pactl', 'get-default-sink')),
        ('Volume de la sortie par défaut', command('pactl', 'get-sink-volume', '@DEFAULT_SINK@')),
        ('Coupée', command('pactl', 'get-sink-mute', '@DEFAULT_SINK@')),
        ("Volume gardé pour l'intro", read(os.path.join(cpaths.user_dir(), 'cache', 'intro-volume'))),
        ('Réglages du son', read(cpaths.config_file() or '', lambda line: sound.match(line) is not None)),
        (boot, read(boot, lambda line: hdmi.match(line) is not None)),
        # A borne slow : its memory (swap, CMA of the video), the programs which take it, its power and its heat
        ('Mémoire', read('/proc/meminfo', lambda line: line.split(':')[0] in
                         ('MemTotal', 'MemAvailable', 'SwapTotal', 'SwapFree', 'CmaTotal', 'CmaFree'))),
        ('Programmes qui prennent le plus de mémoire (Ko, % du processeur)',
         '\n'.join(command('ps', '-eo', 'rss,pcpu,comm', '--sort=-rss', '--no-headers').splitlines()[:8])),
        ('Charge', read('/proc/loadavg')),
        ('Alimentation et chauffe (vcgencmd)', '\n'.join(command('vcgencmd', *args) for args in
                                                        (('get_throttled',), ('measure_temp',), ('measure_clock', 'arm'), ('get_mem', 'gpu')))),
    ]
    return '\n\n'.join(f"== {title}\n{text}" for title, text in parts) + '\n'


def archive(version='', infos=''):
    '''
    journaux.tar.gz in memory (bytes) : every file cleaned of its secrets, the biggest cut to their end ;
    first borne.json (identifier, version, infos of F9) : a file sent from a computer says its borne
    '''
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w:gz', compresslevel=9) as tar:
        about = json.dumps({'machine_id': cupdate.machine_id() or '?', 'version': version, 'infos': infos,
                            'date': time.strftime('%Y-%m-%d %H:%M:%S')}, ensure_ascii=False, indent=1).encode('utf-8')
        info = tarfile.TarInfo('borne.json')
        info.size = len(about)
        info.mtime = int(time.time())
        tar.addfile(info, io.BytesIO(about))
        state = scrub(system_state()).encode('utf-8')
        info = tarfile.TarInfo('systeme.txt')
        info.size = len(state)
        info.mtime = int(time.time())
        tar.addfile(info, io.BytesIO(state))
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


def say(screen, key, wait=3000, color='menu-ko', **values):
    '''
    A message in the middle of the screen (wait 0 : stays, the next screen replaces it)
    '''
    text = screen.lang.translate(key)
    for name, value in values.items():
        text = text.replace('{' + name + '}', str(value))
    screen.message([text], wait, color, 'middle', 'big')


def run(screen, version, infos):
    '''
    Envoyer mes journaux (écran F9) : sent by the borne when it reaches RaspyHub, else the other ways
    '''
    if online():
        direct(screen, version, infos)
    else:
        other_ways(screen, version, infos)


def explanation(translate, most):
    '''
    What is sent and how long it is kept (retention_days of RaspyHub : 0 = kept until RaspyHub deletes it)
    '''
    days = most.get('retention_days')
    if days == 0:
        return translate('logs-explain-keep')
    return translate('logs-explain').replace('{days}', str(int(days or LIMITS['retention_days'])))


def direct(screen, version, infos):
    '''
    The borne on Internet : the name and the comment asked, what is sent said, the sending, its code
    shown until a touch
    '''
    most = limits(screen.logs)
    name = typed(screen, remembered_name(), int(most.get('name_max') or 40), 'logs-name')
    if name is None:
        return
    remember_name(name)
    comment = typed(screen, '', min(COMMENT_MOST, int(most.get('comment_max') or COMMENT_MOST)), 'logs-comment', long=True)
    if comment is None:
        say(screen, 'logs-comment-needed', 3000)
        return
    if not screen.ask_yes_no(screen.lang.translate('logs-question'), explanation(screen.lang.translate, most)):
        return
    say(screen, 'logs-preparing', 0, None)
    try:
        data = archive(version, infos)
    except (OSError, tarfile.TarError) as error:
        screen.logs.error(f"Logs : archive not made ({error})")
        say(screen, 'logs-error-refused')
        return
    if len(data) > float(most.get('max_mb') or 10) * 1024 ** 2:
        say(screen, 'logs-error-too-large', 4000)
        return
    say(screen, 'logs-sending', 0, None)
    outcome, value = send(screen.logs, name, comment, infos, version, data)
    if outcome != 'ok':
        say(screen, value, 4000)
        return
    sent_window(screen, value, cupdate.machine_id() or '?')


# ------------------------------------------------------------------ without Internet
def prepare(version, infos):
    '''
    The archive kept for the page of the borne, the Bluetooth and the USB key, with what goes with
    it (journaux.json : read by the page of the borne and by clogble) : (archive, meta)
    '''
    data = archive(version, infos)
    meta = {'machine_id': cupdate.machine_id() or '?', 'version': version, 'infos': infos, 'size': len(data),
            'sha256': hashlib.sha256(data).hexdigest(), 'until': int(time.time()) + PAGE_LIFE,
            'api': API, 'key': API_KEY, 'limits': LIMITS}
    os.makedirs(PAGE_DIR, exist_ok=True)
    for path, content in ((PAGE_ARCHIVE, data), (PAGE_META, json.dumps(meta, ensure_ascii=False).encode('utf-8'))):
        with open(path + '.tmp', 'wb') as target:
            target.write(content)
        os.replace(path + '.tmp', path)
    return data, meta


def page_meta():
    '''
    What the page of the borne gives (None : not made, or made more than PAGE_LIFE ago)
    '''
    try:
        with open(PAGE_META, encoding='utf-8') as source:
            meta = json.load(source)
    except (OSError, ValueError):
        return None
    if not isinstance(meta, dict) or meta.get('until', 0) < time.time() or not os.path.isfile(PAGE_ARCHIVE):
        return None
    return meta


# « [ERROR] 2026-12-15 12:27:31.655982 - text » : the level, the day and the time
LEVEL = re.compile(r'^\[(ERROR|FATAL|WARNING|INFO|DEBUG)\] \d{4}-(\d\d-\d\d \d\d:\d\d:\d\d)\.?\d* - ')


def summary_lines():
    '''
    The lines of the summary : the errors (with the two lines before) and warnings of the journal of
    the game (a Traceback whole), then its last lines ; short (a letter for the level, no year) ; the same message
    once, the last time, with its count
    '''
    try:
        with open(MAIN_LOG, 'rb') as source:
            size = os.fstat(source.fileno()).st_size
            source.seek(max(0, size - 512 * 1024))
            lines = scrub(source.read().decode('utf-8', 'replace')).split('\n')
    except OSError:
        return []
    if size > 512 * 1024:
        lines = lines[1:]
    wanted = set(range(len(lines) - 12, len(lines)))
    inside = False
    for number, line in enumerate(lines):
        if 'Traceback' in line:
            inside = True
        elif line.startswith('['):
            inside = False
        if inside or line.startswith('[WARNING]'):
            wanted.add(number)
        elif line.startswith(('[ERROR]', '[FATAL]')):
            # With the two lines before it : what was being done
            wanted.update((number - 2, number - 1, number))
    kept = []
    for number, line in enumerate(lines):
        if number not in wanted or not line.strip():
            continue
        found = LEVEL.match(line)
        if found:
            kept.append((f"{found.group(1)[0]} {found.group(2)} ", line[found.end():][:300]))
        else:
            kept.append(('', line[:300]))
    counts = {}
    for _stamp, message in kept:
        counts[message] = counts.get(message, 0) + 1
    result, seen = [], set()
    for stamp, message in reversed(kept):
        # A line of a Traceback is kept each time : the same lines mean other things
        if stamp and message in seen:
            continue
        seen.add(message)
        many = counts[message]
        result.append(f"{stamp}{message}" + (f" (x{many})" if stamp and many > 1 else ''))
    return list(reversed(result))


def summary_address(meta, lines=None):
    '''
    The address of the page of RaspyHub with the summary in it (#r= : JSON, deflate, base64url) :
    the most recent lines which hold in SUMMARY_MOST
    '''
    lines = summary_lines() if lines is None else lines

    def address(kept, infos):
        payload = json.dumps({'v': 1, 'id': meta['machine_id'], 'ver': meta['version'], 'infos': infos,
                              'log': '\n'.join(kept)}, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        packer = zlib.compressobj(9, zlib.DEFLATED, -15)
        packed = packer.compress(payload) + packer.flush()
        return f"{HUB_PAGE}#r={base64.urlsafe_b64encode(packed).decode('ascii').rstrip('=')}"

    infos = str(meta.get('infos') or '')
    while infos and len(address([], infos)) > SUMMARY_MOST:
        infos = infos[:len(infos) * 3 // 4]
    # The first line kept : as early as it holds
    low, high = 0, len(lines)
    while low < high:
        middle = (low + high) // 2
        if len(address(lines[middle:], infos)) <= SUMMARY_MOST:
            high = middle
        else:
            low = middle + 1
    return address(lines[low:], infos)


def other_ways(screen, version, infos):
    '''
    No Internet : the ways the borne can (its page on a phone of its network, Bluetooth, USB key)
    '''
    from include import cgallery    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    ip = cgallery.local_ip()
    network = bool(re.fullmatch(r'\d+\.\d+\.\d+\.\d+', ip)) and not ip.startswith('127.')
    choices = (['phone'] if network else []) + ['bluetooth', 'usb']
    items = [{'id': way, 'action': way, 'text': f'logs-way-{way}', 'shortcut': f'F{number}'}
             for number, way in enumerate(choices, 1)]
    escape = {'id': 'back', 'action': 'back', 'text': 'back', 'shortcut': 'escape'}
    previous = screen.current_look
    screen.current_look = None
    try:
        way = screen.run_menu('question', items, items + [escape], title=translate('logs-no-internet-title'),
                              subtitle=translate('logs-no-internet-ways' if network else 'logs-no-network-ways')).get('id')
    finally:
        screen.current_look = previous
    if way not in choices:
        return
    say(screen, 'logs-preparing', 0, None)
    try:
        data, meta = prepare(version, infos)
    except (OSError, tarfile.TarError) as error:
        screen.logs.error(f"Logs : archive not made ({error})")
        say(screen, 'logs-error-refused')
        return
    screen.logs.info(f"Logs : {len(data)} bytes ready, given by : {way}")
    if way == 'phone':
        cgallery.ensure_current(screen.logs)
        url = cgallery.logs_address(ip, cgallery.settings()['password'])
        qr_screen(screen, translate('logs-way-phone'),
                  [(url, False, [url.split('?')[0], translate('logs-phone-how'),
                                 translate('logs-sent-id').replace('{id}', meta['machine_id'])])])
    elif way == 'bluetooth':
        bluetooth(screen, meta)
    else:
        usb(screen, data, meta)


def bluetooth(screen, meta):
    '''
    The QR code of the page of RaspyHub which reads the borne in Bluetooth (clogble running while it
    is shown), and beside it the QR code « résumé » ; what the phone does written under them
    '''
    translate = screen.lang.translate
    code = f"{secrets.randbelow(10 ** 6):06d}"
    state = {'name': None, 'failed': None, 'status': 'logs-ble-waiting', 'values': {}}
    process = None
    # Its errors in a file : a pipe nobody reads while the screen is shown could fill and stop it
    errors_path = os.path.join(PAGE_DIR, 'clogble.err')
    try:
        with open(errors_path, 'w', encoding='utf-8') as errors:
            process = subprocess.Popen([sys.executable, '-u', os.path.join(cpaths.ROOT_DIR, 'include', 'clogble.py'), PAGE_DIR,
                                        code], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errors, text=True)
    except OSError as error:
        state['failed'] = str(error)

    def errors_written():
        try:
            with open(errors_path, encoding='utf-8', errors='replace') as source:
                return source.read().strip()[-300:]
        except OSError:
            return ''

    def follow():
        for line in process.stdout:
            word, _, rest = line.strip().partition(' ')
            if word == 'ready':
                state['name'] = '' if rest == '-' else rest
            elif word == 'none':
                state['failed'] = rest or '?'
            elif word in ('connected', 'authorized', 'refused', 'done', 'locked'):
                state['status'] = f'logs-ble-{word}'
                state['values'] = {}
            elif word == 'progress':
                number, total = (int(value) for value in rest.split())
                state['status'] = 'logs-ble-progress'
                state['values'] = {'percent': int(100 * number / max(1, total))}
        if state['name'] is None and state['failed'] is None:
            process.wait()
            state['failed'] = errors_written() or 'stopped'

    if process is not None:
        threading.Thread(target=follow, daemon=True).start()
        say(screen, 'logs-ble-starting', 0, None)
        limit = time.monotonic() + 8
        while state['name'] is None and state['failed'] is None and time.monotonic() < limit:
            time.sleep(0.1)
        if state['name'] is None and state['failed'] is None:
            state['failed'] = 'no answer'
    if state['failed']:
        screen.logs.warning(f"Logs : no Bluetooth ({state['failed']})")
    else:
        screen.logs.info(f"Logs : Bluetooth ready ({state['name'] or 'no name'})")
    ident = translate('logs-sent-id').replace('{id}', meta['machine_id'])
    blocks = []
    if not state['failed']:
        address = f"{HUB_PAGE}#b={code}" + (f"&n={urllib.parse.quote(state['name'])}" if state['name'] else '')
        blocks.append((address, False, [translate('logs-ble-how'), translate('logs-ble-iphone'),
                                        translate('logs-ble-code').replace('{code}', f"{code[:3]} {code[3:]}")]))
    blocks.append((summary_address(meta), True, [translate('logs-summary-how'), ident]))

    def status():
        if state['failed']:
            return translate('logs-ble-none'), 'menu-ko'
        text = translate(state['status'])
        for name, value in state['values'].items():
            text = text.replace('{' + name + '}', str(value))
        return text, 'menu-ko' if state['status'] in ('logs-ble-refused', 'logs-ble-locked') else 'menu-ok'

    try:
        qr_screen(screen, translate('logs-way-bluetooth'), blocks, status)
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()


def usb_keys():
    '''
    The USB keys plugged in (mounted, writable)
    '''
    from include import cexplorer    # pylint: disable=import-outside-toplevel
    found = []
    for base in cexplorer.MOUNTS:
        for root, folders, _files in os.walk(base):
            if root.count(os.sep) - base.count(os.sep) >= 2:
                folders.clear()
            if os.path.ismount(root) and root != base and os.access(root, os.W_OK):
                found.append(root)
    return found


def usb(screen, data, meta):
    '''
    The archive written on a USB key, to send from a computer (page of RaspyHub)
    '''
    keys = usb_keys()
    if not keys:
        say(screen, 'logs-usb-none', 4000)
        return
    name = f"journaux-{meta['machine_id'][:8]}-{time.strftime('%Y%m%d-%H%M')}.tar.gz"
    try:
        with open(os.path.join(keys[0], name), 'wb') as target:
            target.write(data)
            target.flush()
            os.fsync(target.fileno())
    except OSError as error:
        screen.logs.error(f"Logs : not written on {keys[0]} ({error})")
        say(screen, 'logs-usb-error', 4000)
        return
    screen.logs.info(f"Logs : written on {keys[0]}/{name}")
    translate = screen.lang.translate
    colors = screen.colorset
    window(screen, [(translate('logs-usb-done'), .1, colors['menu-ok']),
                    (name, .065, colors['menu-text-white']),
                    (translate('logs-usb-then').replace('{page}', HUB_PAGE.split('://', 1)[1]), .065, colors['menu-text-white']),
                    (translate('logs-sent-id').replace('{id}', meta['machine_id']), .055, colors['menu-text-white'])])


def qr_picture(url, side, low):
    '''
    A QR code at this size at most (low : the error correction L, for a long address)
    '''
    import pygame    # pylint: disable=import-outside-toplevel
    import qrcode    # pylint: disable=import-outside-toplevel
    maker = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L if low else qrcode.constants.ERROR_CORRECT_M,
                          box_size=1, border=2)
    maker.add_data(url)
    maker.make(fit=True)
    picture = maker.make_image()
    picture = (picture.get_image() if hasattr(picture, 'get_image') else picture).convert('RGB')
    surface = pygame.image.fromstring(picture.tobytes(), picture.size, 'RGB')
    # A whole number of pixels for each square : read better
    modules = picture.size[0]
    size = modules * (side // modules) if side >= modules else side
    return pygame.transform.scale(surface, (size, size))


def qr_screen(screen, subtitle, blocks, status=None):
    '''
    QR codes side by side (one above the other on a screen in height), each with its texts under
    it ; a line of state at the bottom (status() : (text, color) or None), until a key or a touch.
    blocks : [(address, long address, [texts])]
    '''
    import pygame    # pylint: disable=import-outside-toplevel
    from include import cbganim    # pylint: disable=import-outside-toplevel

    width, height = screen.res['x'], screen.res['y']
    unit_y = height / 16
    top, bottom = int(2.6 * unit_y), int(13.3 * unit_y)
    font = screen.get_font(max(10, int(min(width, height) / 34)))
    big = screen.get_font(max(12, int(min(width, height) / 26)))
    step = font.get_linesize()
    count = len(blocks)
    if height > width:
        cells = [pygame.Rect(0, top + number * (bottom - top) // count, width, (bottom - top) // count) for number in range(count)]
    else:
        cells = [pygame.Rect(number * width // count, top, width // count, bottom - top) for number in range(count)]
    drawn = []
    for cell, (address, low, texts) in zip(cells, blocks):
        lines = []
        for text in texts:
            lines += screen.wrapped_lines(text, font, int(cell.w * .86))
        side = max(60, int(min(cell.w * .62, cell.h - len(lines) * step - 2 * screen.margin)))
        drawn.append((cell, qr_picture(address, side, low), lines))

    @cbganim.moving
    def shown(screen):
        while True:
            screen.display_background()
            white = screen.text_on_background()
            screen.menu_header(screen.lang.translate('logs-send-button'), subtitle)
            for cell, picture, lines in drawn:
                pos_y = cell.y + (cell.h - picture.get_height() - screen.margin - len(lines) * step) // 2
                screen.screen.blit(picture, (cell.centerx - picture.get_width() // 2, pos_y))
                pos_y += picture.get_height() + screen.margin
                for line in lines:
                    rendered = font.render(line, True, white)
                    screen.screen.blit(rendered, (cell.centerx - rendered.get_width() // 2, pos_y))
                    pos_y += step
            state = status() if status else None
            if state:
                rendered = big.render(state[0], True, screen.colorset[state[1]])
                screen.screen.blit(rendered, (width // 2 - rendered.get_width() // 2, int(13.5 * unit_y)))
            screen.display_button(True, 'back', special='escape')
            screen.update_screen()
            key = screen.rpi.listen_inputs(['arrows', 'fx'], ['escape', 'enter', 'space', 'single-click', 'PLAYERBUTTON',
                                                               'BACKUPBUTTON'], timeout=500)
            if key is not False:
                return

    shown(screen)


def sent_window(screen, code, ident):
    '''
    Sent : the code of the sending in big, the identifier of the borne (the one of the screen F9)
    under it, both to give with the message ; until a button, a key or a touch
    '''
    translate = screen.lang.translate
    colors = screen.colorset
    window(screen, [(translate('logs-sent-title'), .09, colors['menu-ok']),
                    (translate('logs-sent-code'), .05, colors['menu-text-white']),
                    (code, .16, colors['menu-text-white']),
                    (translate('logs-sent-id').replace('{id}', ident), .055, colors['menu-text-white']),
                    (translate('logs-sent-give'), .045, colors['menu-text-white'])])


def window(screen, rows):
    '''
    A window in the middle of the screen with these lines [(text, size from its height, color)],
    until a button, a key or a touch
    '''
    import pygame    # pylint: disable=import-outside-toplevel
    width, height = screen.screen.get_size()
    # (the band « Envoi en cours » goes away)
    screen.display_background()
    frame = pygame.Rect(0, 0, int(width * .6), int(height * .6))
    frame.center = (width // 2, height // 2)
    screen.new_blit_rect2(frame, screen.colorset['menu-header'], corners='All', border_radius=int(frame.h / 12), alpha=255)
    plain = screen.text_on(screen.colorset['menu-header'])
    lines = []
    for text, size, color in rows:
        if color == screen.colorset['menu-text-white']:
            color = plain
        font = screen.get_font(max(10, int(frame.h * size)))
        for line in screen.wrapped_lines(text, font, int(frame.w * .9)):
            lines.append((font.render(line, True, color), font.get_linesize()))
    top = frame.centery - sum(step for _, step in lines) // 2
    for picture, step in lines:
        screen.screen.blit(picture, (frame.centerx - picture.get_width() // 2, top + (step - picture.get_height()) // 2))
        top += step
    screen.update_screen()
    time.sleep(0.5)
    screen.wait_touch()
