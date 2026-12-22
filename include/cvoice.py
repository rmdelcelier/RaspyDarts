"""
Commande vocale (RaspyVoice, after the work of nicolasguy30pp) : the game listens to a
microphone and does what it is told (include/cvoicewords.py : what can be said).

- The listening is a program of its own (raspydarts_voice.py), with a low priority : it reads the
  microphone (arecord), knows only the phrases it is given, and says what it heard. Nothing is
  sent anywhere : everything is done on the machine, without Internet once installed.
- Its installation : the library Vosk (the one file of it which is used) and the model of the
  language of the game, downloaded from their sites, checked (sha256), put in
  ~/.local/share/raspydarts-voice. No password, nothing else changed on the system.
- Called by its name (cvoicewords.WAKE, or the word chosen by the user), the game shows at once
  that it listens, the voice and what it understands (the activity indicator).
- What is heard becomes a key of the game (Craspberry.read_inputs) in a game, an action of the
  menus out of it. Said where it does nothing : told in the activity indicator.
"""

import collections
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
# (wakes : the name called first chosen by the user, {language : name} ; names : those chosen for the
# numbered favorites, {language : {fav1 : {game, name}}})
DEFAULTS = {'enabled': False, 'microphone': 'auto', 'wakes': {}, 'names': {}}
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
# The name called alone : the command can be said without it during this time (s)
WINDOW = 6
# A question asked to who spoke (relaunch the game ?) : without an answer in this time (s), no
ANSWER_TIME = 15
# Pieces of sound whose level is told (raspydarts_voice.py) : by second, by block
PIECES, BLOCK_PIECES = 20, 5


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
    wakes = settings['wakes'] if isinstance(settings['wakes'], dict) else {}
    settings['wakes'] = {language: wake for language, wake in wakes.items() if isinstance(wake, str) and wake.strip()}
    names = settings['names'] if isinstance(settings['names'], dict) else {}
    settings['names'] = {language: {slot: name for slot, name in chosen.items() if isinstance(name, dict)
                                    and isinstance(name.get('name'), str) and name['name'].strip()}
                         for language, chosen in names.items() if isinstance(chosen, dict)}
    return settings


def save(settings, logs=None):
    '''
    Its settings written. True : written
    '''
    temporary = f'{SETTINGS_FILE}.tmp'
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(temporary, 'w', encoding='utf-8') as file:
            json.dump({key: settings.get(key, DEFAULTS[key]) for key in DEFAULTS}, file, indent=2, ensure_ascii=False)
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
        # The same without the name called first, done a short time after the name alone
        self.orders = []
        # Until when the game listens to a command without its name ; opening : the name is only in
        # what is being said, it can still change
        self.window = 0
        self.opening = False
        # A question asked to who spoke : [until when, the answer : 'yes', 'no' or None]
        self.question = None
        # Cancelled while the game asks whether to leave it : the answer to give (a key)
        self.reply = None
        # What is understood, shown while it is said : (text, until when)
        self.live = None
        # The levels of the sound, the oldest first ; when the last ones came
        self.wave = collections.deque([0] * 60, maxlen=60)
        self.wave_time = 0
        # The name called first being chosen (its screen) : the words heard are not commands.
        # free : any word is heard ; dictated : (what is said, its end reached) ; checked : see check
        self.learning = False
        self.free = False
        self.dictated = None
        self.checked = None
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
        self.favorites = [(slot, dict(favorite, said=self.name_of(slot, favorite))) for slot, favorite in self.favorites]
        if not self.settings['enabled'] and not self.learning:
            self.stop('off')
            return
        if machine() is None:
            self.stop('unsupported')
            return
        if not installed(self.language):
            self.stop('missing')
            return
        orders = cvoicewords.orders(self.language, self.favorites)
        listed = cvoicewords.called(orders, self.wakes())
        signature = (self.language, self.settings['microphone'], tuple(listed))
        if signature == self.signature and self.process is not None and self.process.poll() is None:
            return
        self.stop('loading')
        request = {'library': LIBRARY, 'model': model_dir(self.language), 'microphone': self.settings['microphone'],
                   'phrases': [phrase for phrase, _ in listed + orders] + list(self.wakes())}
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
        self.listed, self.orders = listed, orders
        self.signature, self.process = signature, process
        threading.Thread(target=self.follow, args=(process,), name='voice', daemon=True).start()
        self.logs.info(f"Voice : listening started ({self.language}, {len(listed)} phrases)")

    def wakes(self):
        '''
        The names called first : the one chosen by the user, else those of the language
        '''
        chosen = self.settings['wakes'].get(self.language)
        return (chosen,) if chosen else cvoicewords.WAKE[self.language]

    def name_of(self, slot, favorite):
        '''
        The name chosen by the user for a numbered favorite, None : none. Chosen for another game,
        there before : not for this one
        '''
        chosen = self.settings['names'].get(self.language, {}).get(slot)
        return chosen['name'] if chosen and chosen.get('game') == favorite.get('game') else None

    def rename(self, slot, name):
        '''
        The name chosen by the user for a numbered favorite (None : its game's again), saved
        '''
        names = self.settings['names'].setdefault(self.language, {})
        names.pop(slot, None)
        if name:
            names[slot] = {'game': dict(self.favorites)[slot]['game'], 'name': name}
        save(self.settings, self.logs)

    def order(self, **asked):
        '''
        An order to the program of the listening (raspydarts_voice.py)
        '''
        if self.process is not None:
            try:
                self.process.stdin.write(json.dumps(asked).encode() + b'\n')
                self.process.stdin.flush()
            except (OSError, ValueError) as error:
                self.logs.error(f"Voice : order not given ({error})")

    def learn(self, on):
        '''
        The name called first being chosen, or not any more : the program of the listening runs,
        even if the game does not listen
        '''
        self.learning = on
        self.dictated = None
        self.pending = None
        self.live = None
        self.window = 0
        self.configure()
        # (some seconds the first time : asked at once, while the user reads)
        self.free = False
        self.order(free=on)

    def dictate(self):
        '''
        A word to be said from now on : dictated, once free
        '''
        self.dictated = None
        self.free = False
        self.order(free=True)

    def check(self, words):
        '''
        These words looked for in those of the model, with the accents forgotten too : checked,
        then, is the list of those found (None : unknown)
        '''
        self.checked = None
        self.order(check=[cvoicewords.spellings(word) for word in words])

    def stop(self, state='off'):
        '''
        The listening ended
        '''
        process, self.process = self.process, None
        self.signature = None
        self.state = state
        self.level = 0
        self.pending = None
        self.live = None
        self.window = 0
        self.listed = []
        self.orders = []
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
                self.wave.extend(said['wave'])
                self.wave_time = time.monotonic()
            elif 'text' in said or 'partial' in said:
                text, over = said.get('text') or said.get('partial', ''), 'text' in said
                if self.learning:
                    if said['free'] and self.free:
                        self.dictated = (text, over)
                elif not said['free']:
                    (self.hear if over else self.hearing)(text)
            elif 'mode' in said:
                self.free = said['mode'] == 'free'
            elif 'checked' in said:
                self.checked = said['checked']
            elif 'unknown' in said:
                unknown = set(said['unknown'])
                self.listed = [item for item in self.listed if item[0] not in unknown]
                self.orders = [item for item in self.orders if item[0] not in unknown]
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

    def shown(self, text):
        '''
        What is understood, to show : from the name called first
        '''
        text = f" {' '.join(text.split())} "
        starts = [text.find(f' {wake} ') for wake in self.wakes()]
        text = text[min((start for start in starts if start >= 0), default=0):]
        return re.sub(r'(…\s*)+', '… ', text.replace('[unk]', '…')).strip()

    def hearing(self, text):
        '''
        What is being said : shown as soon as the name called first is in it
        '''
        now = time.monotonic()
        if cvoicewords.says(text, self.wakes()):
            self.opening = self.opening or now >= self.window
            self.window = now + WINDOW
        elif self.opening and text:
            # Another word finally
            self.opening, self.window, self.live = False, 0, None
        if text and now < self.window:
            self.window = max(self.window, now + WINDOW / 2)
            self.live = (self.shown(text), min(self.window, now + WINDOW))

    def levels(self, count):
        '''
        The last levels of the sound, 0 to 1, the newest first. Those of a block come together :
        shown one after the other
        '''
        late = min(BLOCK_PIECES, int((time.monotonic() - self.wave_time) * PIECES))
        values = list(self.wave)
        values = values[:len(values) - BLOCK_PIECES + late][-count:]
        # (the noise of a room : about 20)
        return [min(1.0, max(0.0, (value - 20) / 55)) for value in reversed(values)]

    def hear(self, text):
        '''
        A phrase heard : its command kept for the game
        '''
        command = cvoicewords.find(text, self.listed, self.language)
        now = time.monotonic()
        called = cvoicewords.says(text, self.wakes())
        if command is None and now < self.window and not called and not self.opening:
            command = cvoicewords.find(text, self.orders, self.language)
        if command is not None:
            self.window = 0
            self.live = (self.shown(text), now + WAIT)
        elif called:
            self.window = max(self.window, now + WINDOW)
            self.live = (self.shown(text), now + WINDOW)
        elif self.opening:
            self.window, self.live = 0, None
        self.opening = False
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
        if command in ('cancel', 'confirm'):
            self.answered(command, now)
            return
        if self.question is not None:
            # (another command : the question is still asked)
            self.window, self.live = self.question[0], None
            return
        if self.trying:
            # (its name shown, nothing done)
            self.notice = (command, None)
        elif not repeated:
            self.pending = (command, now)

    def answered(self, command, now):
        '''
        Cancelled, or confirmed : the question asked answered ; nothing asked, the command being
        said given up
        '''
        self.reply = (command, now)
        if self.question is not None:
            self.question[1] = 'yes' if command == 'confirm' else 'no'
        if command == 'cancel':
            self.pending = None
            self.notice = (command, None)
        else:
            self.live = None

    # ------------------------------------------------------------------ what to say
    def phrase_of(self, command):
        '''
        How to say a command : its first phrase (known by the model, once it is loaded)
        '''
        said = self.listed or cvoicewords.called(cvoicewords.orders(self.language, self.favorites), self.wakes())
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
        if question:
            # (answered without the name called first)
            now = time.monotonic()
            self.window = max(self.window, now + 1)
            reply, self.reply = self.reply, None
            if reply is not None and now - reply[1] < REPEAT:
                return KEYS['leave'] if reply[0] == 'confirm' else 'enter'
        command = self.waiting()
        if command is None or cvoicewords.GAME not in cvoicewords.place_of(command):
            return None
        self.pending = None
        self.live = None
        if question and command == 'undo':
            return None
        self.notice = (command, None)
        return KEYS[command]


SHARED = []


def holds_microphone():
    '''
    True while the listening holds a microphone of the Raspberry : it opens it itself (arecord on
    plughw), nothing else can read it then. The webcam records without its sound (a webcam whose
    microphone is listened to : its recording waited for the sound for ever, no photo nor video)
    '''
    if not SHARED:
        return False
    voice = SHARED[0]
    if voice.process is None or voice.process.poll() is not None:
        return False
    # (on a PC, « auto » is the microphone of the desktop, shared)
    return voice.settings.get('microphone', 'auto') != 'auto' or cplatform.is_raspberry()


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
    voice.live = None
    screen.activities.remove('voice-live')
    text = screen.lang.translate('voice-cancelled') if command == 'cancel' else label(screen, command, voice.favorites)
    if refused:
        text += f" ({screen.lang.translate(refused)})"
    screen.activities.add('voice', lambda: {'text': text, 'final': True, 'final_time': 4 if refused else 2,
                                            'failed': bool(refused)}, in_game=True)


def tell_live(screen, voice):
    '''
    The game called by its name : the voice and what is understood, in the activity indicator
    '''
    def state():
        live = voice.live
        if live is None or time.monotonic() > live[1]:
            return None
        # The name alone : the game says that it listens
        text = screen.lang.translate('voice-listening') if live[0].strip('… ') in voice.wakes() else live[0]
        return {'text': text, 'wave': voice.levels(16)}

    screen.activities.remove('voice')
    screen.activities.add('voice-live', state, in_game=True, lively=True)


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
    live = voice.live
    if live is not None and time.monotonic() < live[1] and 'voice-live' not in screen.activities.items:
        tell_live(screen, voice)
    if voice.question is not None:
        if voice.question[1] is None and time.monotonic() > voice.question[0]:
            voice.question[1] = 'no'
        return can_redraw and voice.question[1] is not None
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
    if voice is not None and voice.question is not None:
        answer = voice.question[1] if name == 'question' else None
        return {'id': answer, 'action': answer} if answer else None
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


def confirm_restart(screen):
    '''
    Relancer RaspyDarts said : asked first, answered by the voice too. Without an answer : no
    '''
    voice = SHARED[0]
    phrases = cvoicewords.PHRASES[voice.language]
    explanation = screen.lang.translate('voice-answer').replace('{yes}', phrases['confirm'][0]).replace('{no}', phrases['cancel'][0])
    voice.question = [time.monotonic() + ANSWER_TIME, None]
    voice.window = voice.question[0]
    try:
        return screen.ask_yes_no(screen.lang.translate('voice-restart-question'), explanation, default_no=True) is True
    finally:
        voice.question = None
        voice.window = 0


def next_theme(screen):
    '''
    Thème suivant : the one after the theme in use
    '''
    names = [theme for theme, _ in screen.theme_choices()]
    current = str(screen.config.get_value('SectionGlobals', 'colorset', False) or '')
    position = names.index(current) if current in names else -1
    screen.apply_look(theme=names[(position + 1) % len(names)])
