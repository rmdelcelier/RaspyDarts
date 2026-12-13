"""
Commande vocale (RaspyVoice, after the work of nicolasguy30pp) : the game listens to a
microphone and does what it is told (include/cvoicewords.py : what can be said).

- The listening is a program of its own (raspydarts_voice.py), with a low priority : it reads the
  microphone (arecord), knows only the phrases it is given, and says what it heard. Nothing is
  sent anywhere : everything is done on the machine, without Internet once installed.
- Its installation : the library Vosk (the one file of it which is used) and the model of the
  language of the game, downloaded from their sites, checked (sha256), put in
  ~/.local/share/raspydarts-voice. No password, nothing else changed on the system.
- What is heard becomes a key of the game (Craspberry.read_inputs) in a game, an action of the
  menus out of it. Said where it does nothing : told in the activity indicator.
"""

import hashlib
import json
import os
import platform
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import urllib.request
import zipfile

from include import cpaths
from include import cplatform
from include import cvoicewords

SETTINGS_FILE = os.path.join(cpaths.user_dir(), 'voice.json')
DEFAULTS = {'enabled': False, 'microphone': 'auto'}
FOLDER = os.path.expanduser('~/.local/share/raspydarts-voice')
LIBRARY = os.path.join(FOLDER, 'libvosk.so')
LISTENER = os.path.join(cpaths.ROOT_DIR, 'raspydarts_voice.py')

# The library : the packages of Vosk 0.3.45 for each kind of machine (their size, their sha256)
PACKAGES = {
    'armv7l': ('32/6d/728d89a4fe8d0573193eb84761b6a55e25690bac91e5bbf30308c7f80051/vosk-0.3.45-py3-none-linux_armv7l.whl',
               2388263, '4221f83287eefe5abbe54fc6f1da5774e9e3ffcbbdca1705a466b341093b072e'),
    'aarch64': ('a4/23/3130a69fa0bf4f5566a52e415c18cd854bf561547bb6505666a6eb1bb625/vosk-0.3.45-py3-none-manylinux2014_aarch64.whl',
                2368543, '54efb47dd890e544e9e20f0316413acec7f8680d04ec095c6140ab4e70262704'),
    'x86_64': ('fc/ca/83398cfcd557360a3d7b2d732aee1c5f6999f68618d1645f38d53e14c9ff/'
               'vosk-0.3.45-py3-none-manylinux_2_12_x86_64.manylinux2010_x86_64.whl',
               7173758, '25e025093c4399d7278f543568ed8cc5460ac3a4bf48c23673ace1e25d26619f'),
}
PACKAGES_URL = 'https://files.pythonhosted.org/packages/'
# The models (the small ones : the only ones which take a list of phrases and suit a Raspberry)
MODELS = {
    'fr': ('vosk-model-small-fr-0.22', 42233323, 'cabf6180e177eb9b3a9a9d43a437bd5e549f3a7d09525e5d69a3fed787be12ad'),
    'en': ('vosk-model-small-en-us-0.15', 41205931, '30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498'),
    'de': ('vosk-model-small-de-0.15', 46499967, 'b7e53c90b1f0a38456f4cd62b366ecd58803cd97cd42b06438e2c131713d5e43'),
    'es': ('vosk-model-small-es-0.42', 39817833, '09b239888f633ef2f0b4e09736e3d9936acfd810bc65d53fad45261762c6511f'),
    'it': ('vosk-model-small-it-0.22', 49665141, '9ec65e75861d1c6c2e457cccd932705340dcdf233f5b239f00733b4de0bf3267'),
    'nl': ('vosk-model-small-nl-0.22', 40441176, '039811c3b829de64e4f123a9f684a53784005b212a346ac0b899dc7efce2ed0a'),
}
MODELS_URL = 'https://alphacephei.com/vosk/models/'
# Needed on the disk : the files downloaded, then put in place
FREE_SPACE = 250 * 1024 * 1024

# A command in a game : its key (gamecontext, include/craspberry.py)
KEYS = {'next': 'PLAYERBUTTON', 'undo': 'BACKUPBUTTON', 'miss': 'MISS', 'leave': 'GAMEBUTTON',
        'louder': 'VOLUME-UP', 'softer': 'VOLUME-DOWN', 'mute': 'VOLUME-MUTE'}
# A command waits this long for the game to take it (a drawing, an animation), then it is forgotten
WAIT = 3
# The same command twice in a shorter time : heard once
REPEAT = 1


def load():
    '''
    Its settings (those by default for what is missing)
    '''
    settings = dict(DEFAULTS)
    try:
        with open(SETTINGS_FILE, encoding='utf-8') as file:
            data = json.load(file)
        if isinstance(data, dict):
            settings.update({key: data[key] for key in DEFAULTS if key in data})
    except (OSError, ValueError):
        pass
    settings['enabled'] = settings['enabled'] is True
    settings['microphone'] = str(settings['microphone'] or 'auto')
    return settings


def save(settings, logs=None):
    '''
    Its settings written. True : written
    '''
    temporary = f'{SETTINGS_FILE}.tmp'
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(temporary, 'w', encoding='utf-8') as file:
            json.dump({key: settings.get(key, DEFAULTS[key]) for key in DEFAULTS}, file, indent=2)
        os.replace(temporary, SETTINGS_FILE)
        return True
    except OSError as error:
        if logs is not None:
            logs.error(f"Voice : settings not saved in {SETTINGS_FILE} ({error})")
        return False


def machine():
    '''
    The kind of this machine, as the packages of Vosk name it ; None : none for it. The system,
    not the kernel : a 64 bits kernel can run a 32 bits system
    '''
    name = platform.machine()
    if struct.calcsize('P') == 4:
        name = 'armv7l' if name in ('armv7l', 'armv8l', 'aarch64') else None
    return name if name in PACKAGES else None


def model_dir(language):
    return os.path.join(FOLDER, MODELS[language][0])


def installed(language):
    '''
    The library and the model of this language are there (put in place once complete)
    '''
    return os.path.isfile(LIBRARY) and os.path.isdir(model_dir(language))


def download_size(language):
    '''
    What its installation has to download (bytes)
    '''
    library = 0 if os.path.isfile(LIBRARY) or machine() is None else PACKAGES[machine()][1]
    return library + (0 if os.path.isdir(model_dir(language)) else MODELS[language][1])


def microphones():
    '''
    The sound cards able to record : [(its name for ALSA, the one to show)]. By the name of the
    card : its number changes from a start to the other
    '''
    try:
        listed = subprocess.run(['arecord', '-l'], capture_output=True, text=True, timeout=5, check=False,
                                env=dict(os.environ, LC_ALL='C')).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [(f'plughw:CARD={card},DEV={device}', name if device == '0' else f'{name} ({device})')
            for card, name, device in re.findall(r'^card \d+: (\S+) \[(.*?)\], device (\d+):', listed, re.M)]


def microphone_device(setting):
    '''
    The microphone to listen to now : the one chosen, or (auto) the first one ; None : none. On
    another computer than a Raspberry, the one chosen in its desktop
    '''
    if setting != 'auto':
        return setting
    found = microphones()
    if not found:
        return None
    return found[0][0] if cplatform.is_raspberry() else 'default'


def allow_loading(path):
    '''
    The library asks for an executable stack, by mistake of its making : refused by the recent
    systems (« cannot enable executable stack »). This request removed from its header
    '''
    with open(path, 'r+b') as file:
        head = file.read(64)
        if head[:4] != b'\x7fELF':
            raise ValueError('not a library')
        if head[4] == 2:
            start, = struct.unpack_from('<Q', head, 32)
            size, count = struct.unpack_from('<HH', head, 54)
            flags_at = 4
        else:
            start, = struct.unpack_from('<I', head, 28)
            size, count = struct.unpack_from('<HH', head, 42)
            flags_at = 24
        for index in range(count):
            file.seek(start + index * size)
            entry = file.read(size)
            # PT_GNU_STACK, its flag PF_X
            if struct.unpack_from('<I', entry)[0] == 0x6474e551:
                flags, = struct.unpack_from('<I', entry, flags_at)
                file.seek(start + index * size + flags_at)
                file.write(struct.pack('<I', flags & ~1))


class Installation:
    '''
    The library and a model downloaded in the background. state : running, done, failed ;
    error : why (space, network, or None) ; fraction : 0 to 1
    '''

    def __init__(self, logs, language):
        self.logs = logs
        self.language = language
        self.state = 'running'
        self.error = None
        self.total = max(1, download_size(language))
        self.received = 0
        threading.Thread(target=self.run, name='voice-install', daemon=True).start()

    @property
    def fraction(self):
        return min(1.0, self.received / self.total)

    def run(self):
        '''
        Its thread : everything prepared aside, then put in place
        '''
        work = os.path.join(FOLDER, 'download')
        try:
            shutil.rmtree(work, ignore_errors=True)
            os.makedirs(work)
            if shutil.disk_usage(FOLDER).free < FREE_SPACE:
                self.error = 'space'
                raise OSError('not enough space on the disk')
            if not os.path.isfile(LIBRARY):
                path, _, digest = PACKAGES[machine()]
                package = self.download(PACKAGES_URL + path, digest, os.path.join(work, 'vosk.zip'))
                library = os.path.join(work, 'libvosk.so')
                with zipfile.ZipFile(package) as archive, archive.open('vosk/libvosk.so') as source, open(library, 'wb') as file:
                    shutil.copyfileobj(source, file)
                os.remove(package)
                allow_loading(library)
                os.replace(library, LIBRARY)
            name, _, digest = MODELS[self.language]
            if not os.path.isdir(model_dir(self.language)):
                package = self.download(f'{MODELS_URL}{name}.zip', digest, os.path.join(work, 'model.zip'))
                with zipfile.ZipFile(package) as archive:
                    archive.extractall(os.path.join(work, 'model'))
                os.replace(os.path.join(work, 'model', name), model_dir(self.language))
            self.state = 'done'
            self.logs.info(f"Voice : installed ({self.language})")
        except Exception as error:    # pylint: disable=broad-except
            if self.error is None and isinstance(error, OSError):
                self.error = 'network'
            self.state = 'failed'
            self.logs.error(f"Voice : installation failed ({error})")
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def download(self, url, digest, path):
        '''
        A file downloaded and checked : its path
        '''
        check = hashlib.sha256()
        with urllib.request.urlopen(url, timeout=30) as answer, open(path, 'wb') as file:
            while True:
                data = answer.read(256 * 1024)
                if not data:
                    break
                file.write(data)
                check.update(data)
                self.received += len(data)
        if check.hexdigest() != digest:
            raise ValueError(f'{url} : not the file expected')
        return path


class Voice:
    '''
    The listening, followed by the game. state : off, missing (to install), unsupported, loading,
    ready, microphone (none found, or it does not answer), error
    '''

    def __init__(self, logs):
        self.logs = logs
        self.settings = load()
        self.language = 'fr'
        self.favorites = []
        self.state = 'off'
        self.level = 0
        # The phrases listened to, [(phrase, command)] ; those with a word unknown to the model are
        # left out as soon as the listening says them
        self.listed = []
        # The last phrase heard : (text, command or None, time)
        self.heard = None
        # The command waiting for the game : (command, time)
        self.pending = None
        # The one a menu was woken for
        self.woken = None
        # What to tell in the activity indicator : (command, None or why it was not done)
        self.notice = None
        # The screen of the voice : what is heard is shown, nothing is done
        self.trying = False
        self.installation = None
        # Why the last one failed, to tell on the screen of the voice
        self.install_error = None
        self.process = None
        self.signature = None
        self.last = (None, 0)

    # ------------------------------------------------------------------ the listening
    def configure(self, language=None, favorites=None, settings=None):
        '''
        The listening started, stopped, or started again if something changed (the language, the
        numbered favorites, the microphone)
        '''
        if settings is not None:
            self.settings = dict(settings)
        if language is not None:
            self.language = language if language in cvoicewords.LANGUAGES else 'en'
        if favorites is not None:
            self.favorites = favorites
        if not self.settings['enabled']:
            self.stop('off')
            return
        if machine() is None:
            self.stop('unsupported')
            return
        if not installed(self.language):
            self.stop('missing')
            return
        listed = cvoicewords.commands(self.language, self.favorites)
        signature = (self.language, self.settings['microphone'], tuple(listed))
        if signature == self.signature and self.process is not None and self.process.poll() is None:
            return
        self.stop('loading')
        request = {'library': LIBRARY, 'model': model_dir(self.language), 'microphone': self.settings['microphone'],
                   'phrases': [phrase for phrase, _ in listed]}
        try:
            process = subprocess.Popen([sys.executable, LISTENER], stdin=subprocess.PIPE,    # pylint: disable=consider-using-with
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=cpaths.ROOT_DIR)
            # (its input stays open : it ends with the game)
            process.stdin.write(json.dumps(request).encode() + b'\n')
            process.stdin.flush()
        except OSError as error:
            self.logs.error(f"Voice : not started ({error})")
            self.state = 'error'
            return
        self.listed, self.signature, self.process = listed, signature, process
        threading.Thread(target=self.follow, args=(process,), name='voice', daemon=True).start()
        self.logs.info(f"Voice : listening started ({self.language}, {len(listed)} phrases)")

    def stop(self, state='off'):
        '''
        The listening ended
        '''
        process, self.process = self.process, None
        self.signature = None
        self.state = state
        self.level = 0
        self.pending = None
        self.listed = []
        if process is not None:
            try:
                process.stdin.close()
            except OSError:
                pass
            process.terminate()
            threading.Thread(target=process.wait, daemon=True).start()

    def follow(self, process):
        '''
        What the program of the listening says, a line of JSON each time
        '''
        for line in process.stdout:
            try:
                said = json.loads(line)
            except ValueError:
                continue
            if process is not self.process:
                return
            if 'level' in said:
                self.level = said['level']
            elif 'text' in said:
                self.hear(said['text'])
            elif 'unknown' in said:
                unknown = set(said['unknown'])
                self.listed = [item for item in self.listed if item[0] not in unknown]
            elif 'state' in said:
                if said['state'] != self.state:
                    self.logs.info(f"Voice : {said['state']} {said.get('detail', '')}".strip())
                self.state = said['state']
                if self.state != 'ready':
                    self.level = 0
        code = process.wait()
        if process is self.process:
            self.state = 'error'
            self.level = 0
            # (0 : ended as asked, with the game)
            (self.logs.error if code else self.logs.info)(f"Voice : the listening stopped (code {code})")

    def hear(self, text):
        '''
        A phrase heard : its command kept for the game
        '''
        command = cvoicewords.find(text, self.listed)
        now = time.monotonic()
        shown = text.replace('[unk]', '…')
        if command is None:
            # (« [unk] » only : a noise, words which are not those of the phrases)
            if shown.strip('… '):
                self.heard = (shown, None, now)
            return
        self.logs.debug(f"Voice : heard « {text} » : {command}")
        repeated = self.last[0] == command and now - self.last[1] < REPEAT
        self.last = (command, now)
        self.heard = (shown, command, now)
        if not self.trying and not repeated:
            self.pending = (command, now)

    # ------------------------------------------------------------------ what to say
    def phrase_of(self, command):
        '''
        How to say a command : its first phrase (known by the model, once it is loaded)
        '''
        said = self.listed or cvoicewords.commands(self.language, self.favorites)
        return next((phrase for phrase, found in said if found == command), None)

    # ------------------------------------------------------------------ the game
    def waiting(self):
        '''
        The command waiting, None : none (or too old)
        '''
        pending = self.pending
        if pending is None:
            return None
        if time.monotonic() - pending[1] > WAIT:
            self.pending = None
            return None
        return pending[0]

    def take_key(self, question=False):
        '''
        In a game : the key of the command waiting, None : none. question : the one to leave is
        asked, where the key of the last dart cancelled leaves too : not for who says it
        '''
        command = self.waiting()
        if command is None or cvoicewords.GAME not in cvoicewords.place_of(command):
            return None
        self.pending = None
        if question and command == 'undo':
            return None
        self.notice = (command, None)
        return KEYS[command]


SHARED = []


def shared(logs):
    '''
    The one of the game
    '''
    if not SHARED:
        SHARED.append(Voice(logs))
    return SHARED[0]


def label(screen, command, favorites):
    '''
    The name of a command, in the language of the game
    '''
    if command.startswith('favorite:'):
        slot = command.split(':')[1]
        favorite = dict(favorites).get(slot, {})
        game = str(favorite.get('game', '')).replace('_', ' ')
        if game == 'Ho One':
            game += f" {(favorite.get('options') or {}).get('startingat', '')}".rstrip()
        return f"{screen.lang.translate('favorite')} {slot[3:]} : {game}"
    return screen.lang.translate(f'voice-do-{command}')


def refresh(screen):
    '''
    The main menu shown : the listening started, or started again if the favorites or the language
    changed. Nothing is done when it is not wanted
    '''
    voice = shared(screen.logs)
    if voice.settings['enabled']:
        voice.configure(screen.lang.lang, screen.favorites().numbered())


def tell(screen, voice):
    '''
    The command done, or why it was not, in the activity indicator
    '''
    (command, refused), voice.notice = voice.notice, None
    text = label(screen, command, voice.favorites)
    if refused:
        text += f" ({screen.lang.translate(refused)})"
    screen.activities.add('voice', lambda: {'text': text, 'final': True, 'final_time': 4 if refused else 2,
                                            'failed': bool(refused)}, in_game=True)


def turn(screen, can_redraw):
    '''
    At each turn of the reading of the inputs (Screen.idle_turn). True : a menu has a command to
    do (menu_command)
    '''
    if not SHARED or SHARED[0].process is None:
        return False
    voice = SHARED[0]
    if voice.notice is not None:
        tell(screen, voice)
    command = voice.waiting()
    if command is None:
        return False
    shown = getattr(screen, 'menu_shown', None)
    if screen.bganim.in_game:
        place = cvoicewords.GAME
    elif shown:
        place = cvoicewords.MAIN if shown == 'main' else cvoicewords.MENU
    else:
        # A screen of settings, a question : nothing is done there
        return False
    places = cvoicewords.place_of(command)
    if place not in places:
        voice.pending = None
        voice.notice = (command, 'voice-only-game' if cvoicewords.GAME in places else 'voice-only-main')
        return False
    # (once : a list opened over a menu is woken too, and does nothing of it)
    if not can_redraw or place == cvoicewords.GAME or voice.woken is voice.pending:
        return False
    voice.woken = voice.pending
    return True


def menu_command(screen, name):
    '''
    In a menu : the command waiting done. None : none ; True : done, the menu drawn again ; a
    dict : the button it stands for
    '''
    voice = SHARED[0] if SHARED else None
    command = voice.waiting() if voice is not None else None
    if command is None or (cvoicewords.MAIN if name == 'main' else cvoicewords.MENU) not in cvoicewords.place_of(command):
        return None
    voice.pending = None
    screen.logs.info(f"Voice : {command} in the menu {name}")
    if command in ('louder', 'softer', 'mute'):
        screen.volume_key(KEYS[command])
        return True
    if command.startswith('favorite:') and screen.favorites().get(command.split(':')[1]) is None:
        return True
    voice.notice = (command, None)
    if command.startswith('favorite:'):
        return {'id': command.split(':')[1], 'action': command}
    return {'id': f'voice-{command}', 'action': 'restart' if command == 'restart' else 'voice-theme'}


def next_theme(screen):
    '''
    Thème suivant : the one after the theme in use
    '''
    names = [theme for theme, _ in screen.theme_choices()]
    current = str(screen.config.get_value('SectionGlobals', 'colorset', False) or '')
    position = names.index(current) if current in names else -1
    screen.apply_look(theme=names[(position + 1) % len(names)])
