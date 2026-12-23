'''
The webcams and the microphones of an online game : those of this borne given to the other bornes of the
game, theirs shown on their players and heard.

By one encrypted connection to the server of the online games (/partie-medias, with the account of the
borne). The server gives what it receives to the bornes of the same game only (it knows them from the game
server), at once, and keeps nothing. Nothing is sent while nobody can receive it.

- Images : the last picture of the webcam (include/ccamera.py), small (a JPEG of 320 x 240 or so), EVERY
  seconds at most : no encoding of a video, about nothing for a Pi 3 (10 to 18 ms an image).
- Sound : 16 kHz, mono, 8 bits (µ-law), the silences not sent ; the echo of the speakers and the noise
  taken out of the microphone by PipeWire (its module echo-cancel, a third of a core of a Pi 3 while the
  microphone is open).

What is sent is chosen by the player (Réglages jeux en ligne, and during the game) : online_share_webcam
and online_share_mic, no until he says yes ; what is received too : online_webcam, online_voices.
'''
import collections
import io
import json
import os
import select
import ssl
import subprocess
import tempfile
import threading
import time

import pygame

from include import caccount, cshapes

# The webcam of this borne among the images (the others : the number of their account)
OWN = 0
# Seconds between two images sent
EVERY = 0.125
# The window of the display « Classique » : its part of the width of the screen
CLASSIC_WIDTH = 0.235
# The images sent : their side at most, their quality
SIDE = 400
QUALITY = 55
# An image received is shown this long without another one (seconds)
FRESH = 4.0
# A voice is heard (its microphone shown) this long after its last sound
TALKING = 0.6
# The sound : samples a second, samples of a piece (40 ms), pieces waiting for each voice at most
RATE = 16000
PIECE = 640
LATE = 6
# Under this level (0 to 32767) for QUIET_PIECES pieces : a silence, not sent
QUIET = 350
QUIET_PIECES = 12
# The players stop the sound : nothing played for this long
PLAYER_REST = 10
# The player of the voices failed : started again after so many seconds, so many times in a game
RETRY_AFTER = 5
ATTEMPTS = 3
MICRO = 'raspydarts-micro'
ECHO_CANCEL = '''
context.properties = { log.level = 1 }
context.spa-libs = { audio.convert.* = audioconvert/libspa-audioconvert support.* = support/libspa-support }
context.modules = [
  { name = libpipewire-module-rt flags = [ ifexists nofail ] }
  { name = libpipewire-module-protocol-native }
  { name = libpipewire-module-client-node }
  { name = libpipewire-module-adapter }
  { name = libpipewire-module-echo-cancel
    args = { monitor.mode = true audio.rate = 16000 audio.channels = 1 audio.position = [ MONO ]
      library.name = aec/libspa-aec-webrtc
      source.props = { node.name = "NAME" node.description = "RaspyDarts" }
      capture.props = { node.name = "NAME-capture" } } }
]
'''.replace('NAME', MICRO)

# What can be chosen : (its name in SectionGlobals, its value without it)
CHOICES = {'webcam': ('online_share_webcam', False), 'mic': ('online_share_mic', False),
           'webcams': ('online_webcam', True), 'voices': ('online_voices', True)}


def chosen(config, what):
    name, usual = CHOICES[what]
    value = str(config.get_value('SectionGlobals', name, False, None))
    return value == 'True' if not usual else value != 'False'


def choose(config, what, value):
    config.config['SectionGlobals'][CHOICES[what][0]] = value
    config.write_file()


def small_picture(path, flips=(False, False)):
    '''
    The last picture of the webcam as it is sent : divided by 2, 4 or 8 while it is read (nothing to scale
    afterwards, the slowest part on a Pi 3)
    '''
    from PIL import Image    # pylint: disable=import-outside-toplevel
    with open(path, 'rb') as file:
        data = file.read()
    picture = Image.open(io.BytesIO(data))
    part = next((part for part in (1, 2, 4) if max(picture.size) // part <= SIDE), 8)
    if part > 1:
        picture.draft('RGB', (picture.width // part, picture.height // part))
    picture = picture.convert('RGB')
    if max(picture.size) > SIDE:
        picture.thumbnail((SIDE, SIDE))
    for flip, way in zip(flips, (Image.FLIP_LEFT_RIGHT, Image.FLIP_TOP_BOTTOM)):
        if flip:
            picture = picture.transpose(way)
    out = io.BytesIO()
    picture.save(out, 'JPEG', quality=QUALITY)
    return out.getvalue()


def paint_button(surface, rect, name, state):
    '''
    A round button painted by the game : the webcam, the microphone, the voices of the others, the messages. Crossed and red
    when it is cut ; ringed with green while the microphone hears ('loud')
    '''
    s = rect.width / 100
    at = lambda x, y: (rect.x + x * s, rect.y + y * s)
    box = lambda x, y, w, h: pygame.Rect(int(rect.x + x * s), int(rect.y + y * s), max(1, int(w * s)), max(1, int(h * s)))
    thick = max(2, int(6 * s))
    white = (255, 255, 255, 255)
    cshapes.circle(surface, (18, 18, 22, 235) if state else (170, 25, 25, 235), rect.center, rect.width // 2)
    cshapes.circle(surface, (60, 220, 90, 255) if state == 'loud' else (255, 255, 255, 200), rect.center, rect.width // 2,
                       max(2, int((9 if state == 'loud' else 4) * s)))
    if name == 'webcam':
        cshapes.rect(surface, white, box(22, 34, 38, 32), border_radius=int(6 * s))
        cshapes.polygon(surface, white, [at(63, 47), at(78, 36), at(78, 64), at(63, 53)])
    elif name == 'mic':
        cshapes.rect(surface, white, box(40, 20, 20, 36), border_radius=int(10 * s))
        cshapes.arc(surface, white, box(30, 28, 40, 40), 3.25, 6.17, thick)
        pygame.draw.line(surface, white, at(50, 67), at(50, 79), thick)
        pygame.draw.line(surface, white, at(38, 79), at(62, 79), thick)
    elif name == 'voices':
        cshapes.polygon(surface, white, [at(22, 42), at(34, 42), at(50, 28), at(50, 72), at(34, 58), at(22, 58)])
        if state:
            cshapes.arc(surface, white, box(44, 36, 22, 28), -1.0, 1.0, thick)
            cshapes.arc(surface, white, box(44, 24, 36, 52), -1.0, 1.0, thick)
    elif name == 'phrases':
        cshapes.rect(surface, white, box(24, 28, 52, 34), border_radius=int(9 * s))
        cshapes.polygon(surface, white, [at(34, 58), at(50, 58), at(34, 76)])
        for x in (38, 50, 62):
            cshapes.circle(surface, (18, 18, 22, 255), at(x, 45), max(1, int(4 * s)))
    if not state:
        cshapes.line(surface, (18, 18, 22, 255), at(24, 22), at(80, 78), thick * 2)
        cshapes.line(surface, white, at(22, 24), at(76, 78), thick)


# The pictures of the theme for an online game : images/online/<name>.png
PICTURES = 'online'
# The buttons already made : (picture of the theme or None, name, state, side) -> surface
BUTTONS = {}


def theme_picture(files, name):
    ''' A picture of images/online given by the theme, None when it has none '''
    return files.get_full_filename(f'{PICTURES}/{name}', 'images') if files is not None else None


def draw_button(surface, rect, name, state, files=None):
    '''
    A round button : the picture of the theme (files : screen.file_class) webcam, mic, voices or phrases ; the
    same with -off when it is cut, mic-loud while the microphone hears. Without one : painted by the game
    '''
    side = rect.width
    path = theme_picture(files, name if state is True else f'{name}-{state or "off"}')
    key = (path, name, state, side)
    if key not in BUTTONS:
        picture = None
        if path:
            try:
                picture = pygame.image.load(path).convert_alpha()
            except (pygame.error, OSError):
                picture = None
        if picture is None:
            # (four times larger, then reduced : smooth edges)
            picture = pygame.Surface((side * 4, side * 4), pygame.SRCALPHA)
            paint_button(picture, picture.get_rect(), name, state)
        if len(BUTTONS) > 60:
            BUTTONS.clear()
        BUTTONS[key] = pygame.transform.smoothscale(picture, (side, side))
    surface.blit(BUTTONS[key], rect)


class Law:
    '''
    The samples in 8 bits (µ-law) and back, by tables
    '''
    def __init__(self):
        import numpy    # pylint: disable=import-outside-toplevel
        self.numpy = numpy
        codes = numpy.arange(256)
        size = (codes & 127) / 127.0
        values = ((256.0 ** size) - 1) / 255 * 32767
        self.back = numpy.where(codes & 128, -values, values).astype(numpy.int16)
        samples = numpy.arange(-32768, 32768, dtype=numpy.float64)
        packed = numpy.round(numpy.log1p(255 * numpy.minimum(abs(samples), 32767) / 32767) / numpy.log(256) * 127)
        self.forth = (packed.astype(numpy.uint8) | numpy.where(samples < 0, 128, 0).astype(numpy.uint8))

    def pack(self, samples):
        return self.forth[samples.astype(self.numpy.int32) + 32768].tobytes()

    def unpack(self, data):
        return self.back[self.numpy.frombuffer(data, self.numpy.uint8)]


class Microphone(threading.Thread):
    '''
    The sound of the microphone, given piece by piece while it is not a silence, until stop
    '''
    def __init__(self, give, logs):
        super().__init__(daemon=True, name='medias-micro')
        self.give, self.logs = give, logs
        self.stopped = threading.Event()
        self.cancel = self.record = None

    def stop(self):
        self.stopped.set()
        for process in (self.record, self.cancel):
            if process is not None and process.poll() is None:
                process.terminate()

    @staticmethod
    def launch(command, **more):
        return subprocess.Popen(command, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **more)

    def open(self):
        '''
        The microphone without the echo of the speakers ; as it is where PipeWire has no such module
        '''
        with tempfile.NamedTemporaryFile('w', suffix='.conf', prefix='raspydarts-micro-', delete=False) as file:
            file.write(ECHO_CANCEL)
        try:
            self.cancel = self.launch(['pipewire', '-c', file.name], stdout=subprocess.DEVNULL)
            # (its microphone is there once it has started ; gone at once : no such module)
            ready = not self.stopped.wait(1.5) and self.cancel.poll() is None
        except OSError:
            ready = False
        finally:
            os.remove(file.name)
        if not ready and not self.stopped.is_set():
            self.logs.warning("Microphone : the echo of the speakers cannot be taken out here")
        command = ['pw-record', '--rate', str(RATE), '--channels', '1', '--format', 's16', '--raw', '--latency', '40ms']
        self.record = self.launch(command + (['--target', MICRO] if ready else []) + ['-'], stdout=subprocess.PIPE, bufsize=0)

    def run(self):
        try:
            law = Law()
            self.open()
            quiet, waiting = QUIET_PIECES, b''
            while not self.stopped.is_set():
                data = self.record.stdout.read(PIECE * 2 - len(waiting))
                if not data:
                    break
                waiting += data
                if len(waiting) < PIECE * 2:
                    continue
                samples, waiting = law.numpy.frombuffer(waiting, '<i2'), b''
                quiet = quiet + 1 if int(abs(samples.astype('int32')).max()) < QUIET else 0
                if quiet < QUIET_PIECES:
                    self.give(law.pack(samples))
            if not self.stopped.is_set():
                self.logs.warning("Microphone : no sound (no microphone, or PipeWire stopped)")
        except Exception as error:    # pylint: disable=broad-except
            if not self.stopped.is_set():
                self.logs.error(f"Microphone : {error}")
        finally:
            self.stop()


def default_output():
    '''
    The output of PipeWire the voices are played on (its name), '?' if not known
    '''
    try:
        return subprocess.run(['pactl', 'get-default-sink'], capture_output=True, text=True, timeout=2).stdout.strip() or '?'
    except (OSError, subprocess.SubprocessError):
        return '?'


class Voices(threading.Thread):
    '''
    The voices of the others, mixed and played : a short wait for each (LATE pieces at most : a voice late
    is cut rather than heard later and later)
    '''
    def __init__(self, logs, volume):
        super().__init__(daemon=True, name='medias-voix')
        self.logs, self.volume = logs, volume
        self.lock = threading.Condition()
        self.waiting = {}
        self.started = set()
        self.stopped = False
        # It failed ATTEMPTS times (no PipeWire...) : not tried again in this game ; the first sound played said
        # once in the journal (the microphone of a player shown moving said only that his sound arrived)
        self.failed = False
        self.player = None
        self.played = False
        self.errors = None

    def give(self, source, data):
        with self.lock:
            self.waiting.setdefault(source, collections.deque(maxlen=LATE)).append(data)
            self.lock.notify()

    def stop(self):
        with self.lock:
            self.stopped = True
            self.lock.notify()

    def open(self):
        # (its messages kept : why it stopped, in the journal)
        self.errors = tempfile.TemporaryFile()
        self.player = subprocess.Popen(['pw-play', '--rate', str(RATE), '--channels', '1', '--format', 's16', '--raw', '--latency', '40ms', '-'],
                                       stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=self.errors, bufsize=0)
        try:
            import fcntl    # pylint: disable=import-outside-toplevel
            # (a small pipe : the writes wait for the loudspeaker, its clock is the only one)
            fcntl.fcntl(self.player.stdin.fileno(), 1031, 4096)    # F_SETPIPE_SZ
        except (ImportError, OSError):
            pass

    def close(self):
        player, self.player = self.player, None
        if player is not None:
            try:
                player.stdin.close()
            except OSError:
                pass
            player.terminate()
            try:
                player.wait(timeout=2)
            except subprocess.TimeoutExpired:
                player.kill()
        errors, self.errors = self.errors, None
        if errors is not None:
            errors.close()

    def why(self):
        '''
        What pw-play said, and how it ended (once it is closed)
        '''
        player, errors = self.player, self.errors
        said = ''
        if errors is not None:
            try:
                errors.seek(0)
                said = errors.read().decode('utf-8', 'replace').strip().splitlines()[-1:]
                said = said[0] if said else ''
            except OSError:
                pass
        if player is None:
            return f"{said} (pw-play not started)".strip()
        code = player.poll()
        return f"{said} (pw-play {'ended ' + str(code) if code is not None else 'running'})"

    def piece(self):
        '''
        The next pieces, one of each voice. A voice which starts waits for two pieces (the network is not regular)
        '''
        pieces = []
        for source, queue in self.waiting.items():
            if source not in self.started and len(queue) < 2:
                continue
            if queue:
                self.started.add(source)
                pieces.append(queue.popleft())
            else:
                self.started.discard(source)
        return pieces

    def run(self):
        for attempt in range(1, ATTEMPTS + 1):
            if self.play(attempt):
                return
            with self.lock:
                if self.stopped:
                    return
                # (the pieces received meanwhile : too old to be heard)
                self.waiting.clear()
                self.started.clear()
                self.lock.wait(RETRY_AFTER)
        self.failed = True
        self.logs.error(f"Voices of the others : not played ({ATTEMPTS} attempts), not tried again in this game")

    def play(self, attempt):
        '''
        The voices played until the game stops them (True) or the player fails (False)
        '''
        try:
            law = Law()
            numpy = law.numpy
            rest = 0
            while True:
                with self.lock:
                    if self.player is None:
                        while not self.stopped and not any(self.waiting.values()):
                            self.lock.wait()
                    if self.stopped:
                        return True
                    pieces = self.piece()
                if self.player is None:
                    self.open()
                mixed = numpy.zeros(PIECE, numpy.int32)
                for data in pieces:
                    samples = law.unpack(data[:PIECE])
                    mixed[:len(samples)] += samples
                level = max(0.0, min(1.0, self.volume()))
                self.player.stdin.write(numpy.clip(mixed * level, -32767, 32767).astype('<i2').tobytes())
                if pieces and not self.played:
                    self.played = True
                    self.logs.info(f"Voices of the others : played (volume {round(level * 100)} %, output {default_output()})")
                rest = 0 if pieces else rest + 1
                if rest * PIECE > PLAYER_REST * RATE:
                    self.close()
                    rest = 0
        except Exception as error:    # pylint: disable=broad-except
            self.logs.error(f"Voices of the others : {error}, attempt {attempt}/{ATTEMPTS} : {self.why()}")
            return False
        finally:
            self.close()


class Medias:
    '''
    The webcams and the microphones of the online game being played on this borne
    '''
    def __init__(self, screen):
        self.owner = screen
        self.logs = screen.logs
        self.lock = threading.Lock()
        self.run_number = 0
        self.playing = False
        self.connected = False
        # The other bornes : account -> the names of their players
        self.others = {}
        # account -> (the last image received, its time, its number), the time of the last sound
        self.images, self.heard = {}, {}
        # (name, size, round) -> (the number of the image, the picture made)
        self.made = {}
        # The display « Classique » : account -> (what it shows, its picture), the avatars of the names
        self.classic_made, self.avatars = {}, {}
        self.queue = collections.deque(maxlen=40)
        self.wake = None
        self.microphone = self.voices = None
        self.filmed = False
        self.loud = 0.0

    # ------------------------------------------------------------------ the game
    def wanted(self, what):
        return chosen(self.owner.config, what)

    def play(self, playing):
        '''
        An online game starts, or the room is left
        '''
        playing = bool(playing)
        if playing == self.playing:
            return
        self.playing = playing
        self.run_number += 1
        if not playing:
            self.hush()
            self.forget()
            self.ring()
            return
        session = self.owner.online_known_session()
        if session is None:
            self.playing = False
            return
        for work in (self.connect, self.film):
            threading.Thread(target=work, args=(self.run_number, session), daemon=True, name='medias').start()

    def forget(self):
        with self.lock:
            self.others, self.images, self.heard, self.made = {}, {}, {}, {}

    def current(self, number):
        return self.playing and number == self.run_number

    def ring(self):
        ''' The connection looks at what it has to send '''
        wake = self.wake
        if wake is not None:
            try:
                os.write(wake, b'.')
            except OSError:
                pass

    def send(self, data):
        if self.connected and self.others:
            self.queue.append(data)
            self.ring()

    def toggle(self, what):
        '''
        A choice changed during the game, kept for the next ones : its new value
        '''
        value = not self.wanted(what)
        choose(self.owner.config, what, value)
        self.logs.info(f"Online game : {CHOICES[what][0]} {value}")
        if what == 'webcam' and not value:
            self.images.pop(OWN, None)
            self.send(b'V')
        if what == 'mic':
            self.listen()
        if what == 'voices' and not value:
            with self.lock:
                voices, self.voices = self.voices, None
            if voices is not None:
                voices.stop()
        return value

    def listen(self):
        ''' The microphone open while it is wanted and somebody can hear it '''
        wanted = self.playing and self.connected and bool(self.others) and self.wanted('mic')
        with self.lock:
            open_now = self.microphone is not None and self.microphone.is_alive()
            if wanted == open_now:
                return
            microphone = self.microphone
            self.microphone = Microphone(self.talk, self.logs) if wanted else None
            if wanted:
                self.microphone.start()
        if not wanted and microphone is not None:
            microphone.stop()

    def talk(self, data):
        self.loud = time.monotonic()
        self.send(b'A' + data)

    def hush(self):
        with self.lock:
            microphone, self.microphone = self.microphone, None
            voices, self.voices = self.voices, None
        for thread in (microphone, voices):
            if thread is not None:
                thread.stop()

    # ------------------------------------------------------------------ the webcam of this borne
    def filming(self):
        ''' This borne has a webcam '''
        camera = getattr(self.owner, 'camera', None)
        return camera is not None and bool(camera.is_connected())

    def available(self, what):
        ''' This borne has a webcam, a microphone (the others : always) : without it, no button for it '''
        if what == 'webcam':
            return self.filming()
        if what == 'mic':
            try:
                with open('/proc/asound/pcm', encoding='utf-8') as devices:
                    return 'capture' in devices.read()
            except OSError:
                return False
        return True

    def need_webcam(self, needed):
        '''
        The webcam recorded for the others even without memories, and on the screen of the winner : its last
        picture only, beside what the game records
        '''
        from include import ccamera    # pylint: disable=import-outside-toplevel
        if needed == ('online' in ccamera.RECORDER.users):
            return
        if needed:
            device, width, height, fps, kept, _filter, flips = self.owner.camera.record_settings[:7]
            ccamera.RECORDER.also('online', (device, width, height, fps, kept, None, flips, False, False), self.logs)
        else:
            ccamera.RECORDER.release('online')

    def film(self, number, _session):
        ''' Its last picture sent, a new one only, while it is wanted '''
        from include import ccamera    # pylint: disable=import-outside-toplevel
        last, failed = None, False
        while self.current(number):
            began = time.monotonic()
            try:
                wanted = self.connected and bool(self.others) and self.wanted('webcam') and self.filming()
                self.need_webcam(wanted)
                path = ccamera.RECORDER.last_picture() if wanted else None
                written = os.path.getmtime(path) if path else None
                if path and written != last:
                    camera = getattr(self.owner, 'camera', None)
                    flips = [bool(getattr(camera, name, False)) for name in ('flip_horizontal', 'flip_vertical')]
                    image = small_picture(path, flips)
                    with self.lock:
                        self.images[OWN] = (image, time.monotonic(), self.images.get(OWN, (None, 0, 0))[2] + 1)
                    self.prepare(OWN)
                    if not any(data[:1] == b'V' for data in list(self.queue)):
                        # (the network slower than the webcam : an image not sent yet is enough)
                        self.send(b'V' + image)
                    last, self.filmed = written, True
                elif path is None and self.filmed:
                    self.filmed = False
                    self.images.pop(OWN, None)
                    self.send(b'V')
            except Exception as error:    # pylint: disable=broad-except
                # (a picture being replaced : the next one)
                if not failed:
                    self.logs.warning(f"Webcam : image not sent ({error})")
                    failed = True
            time.sleep(max(0.02, EVERY - (time.monotonic() - began)))
        if not self.playing:
            self.need_webcam(False)

    # ------------------------------------------------------------------ the connection
    def connect(self, number, session):
        '''
        The connection, opened again when it is lost, until the room is left. Read and written by this
        thread only (a TLS connection is not made for two)
        '''
        import websocket    # pylint: disable=import-outside-toplevel
        wait = 2
        while self.current(number):
            connection = None
            reader, self.wake = os.pipe()
            try:
                connection = websocket.create_connection(
                    'wss://' + caccount.SERVER + '/partie-medias', timeout=6,
                    header=['Authorization: Bearer ' + session['token']], sslopt=self.security())
                self.logs.debug("Online game : connection of the webcams open")
                wait = 2
                self.queue.clear()
                self.connected = True
                self.exchange(number, connection, reader)
            except websocket.WebSocketBadStatusException as error:
                if getattr(error, 'status_code', 0) in (401, 403, 404):
                    # (a server without webcams, an account refused : not asked again)
                    self.logs.warning(f"Online game : no webcams nor microphones on this server ({error.status_code})")
                    return
            except (OSError, ValueError, websocket.WebSocketException) as error:
                self.logs.debug(f"Online game : connection of the webcams lost ({error})")
            finally:
                self.connected = False
                wake, self.wake = self.wake, None
                for end in (reader, wake):
                    os.close(end)
                if connection is not None:
                    try:
                        connection.close(timeout=1)
                    except Exception:    # pylint: disable=broad-except
                        pass
                if self.current(number):
                    self.forget()
                    self.listen()
            end = time.monotonic() + wait
            wait = min(30, wait * 2)
            while self.current(number) and time.monotonic() < end:
                time.sleep(0.2)

    @staticmethod
    def security():
        return {'cert_reqs': ssl.CERT_REQUIRED}

    def exchange(self, number, connection, reader):
        import websocket    # pylint: disable=import-outside-toplevel
        sock = connection.sock
        while self.current(number):
            pending = getattr(sock, 'pending', lambda: 0)()
            ready = [sock] if pending else select.select([sock, reader], [], [], 1)[0]
            if reader in ready:
                os.read(reader, 4096)
            while self.queue:
                connection.send(self.queue.popleft(), opcode=websocket.ABNF.OPCODE_BINARY)
            if sock not in ready:
                continue
            kind, data = connection.recv_data()
            if kind == websocket.ABNF.OPCODE_TEXT:
                self.told(json.loads(data))
            elif kind == websocket.ABNF.OPCODE_BINARY:
                self.received(data)
            elif kind == websocket.ABNF.OPCODE_CLOSE:
                raise ConnectionError('closed by the server')

    def told(self, event):
        ''' The other bornes of the game '''
        if not isinstance(event, dict) or event.get('type') != 'with':
            return
        others = {row['account']: [str(name) for name in row['names']] for row in event.get('players') or []
                  if isinstance(row, dict) and isinstance(row.get('names'), list)}
        with self.lock:
            self.others = others
            self.images = {account: image for account, image in self.images.items() if account in others or account == OWN}
            self.made = {}
        self.logs.info(f"Online game : webcams and microphones with {len(others)} other bornes")
        self.listen()

    def received(self, data):
        kind, account, content = data[:1], int.from_bytes(data[1:5], 'big'), data[5:]
        if account not in self.others:
            return
        now = time.monotonic()
        if kind == b'V':
            with self.lock:
                if content:
                    self.images[account] = (content, now, self.images.get(account, (None, 0, 0))[2] + 1)
                else:
                    self.images.pop(account, None)
            if content:
                self.prepare(account)
        elif kind == b'A' and content and self.wanted('voices'):
            self.heard[account] = now
            with self.lock:
                if self.voices is not None and self.voices.failed:
                    return
                if self.voices is None or not self.voices.is_alive():
                    self.voices = Voices(self.logs, self.volume)
                    self.voices.start()
                voices = self.voices
            voices.give(account, content)

    def volume(self):
        '''
        The volume of the voices : the one of the sounds of the game, times their share (Paramétrage du jeu,
        Son > Réglage fin des sons : Voix : joueurs en ligne)
        '''
        from include import csounds    # pylint: disable=import-outside-toplevel
        try:
            share = csounds.volume(self.owner.config, 'voices') / 100
        except Exception:    # pylint: disable=broad-except
            share = 1.0
        try:
            return float(self.owner.sound_volume) / 100 * share
        except (TypeError, ValueError):
            return share

    # ------------------------------------------------------------------ what is shown
    def account_of(self, name):
        for account, names in list(self.others.items()):
            if name in names:
                return account
        return None

    def showing(self, name):
        '''
        A player of another borne, filmed now : True
        '''
        account = self.account_of(name)
        image = self.images.get(account) if account is not None else None
        return image is not None and time.monotonic() - image[1] < FRESH and self.wanted('webcams')

    def shown_on(self, name, playing=None):
        '''
        Several players on the same borne : its webcam is shown once, on the one who plays, else on the first
        '''
        names = self.others.get(self.account_of(name)) or [name]
        return name == (playing if playing in names else names[0])

    def giving(self):
        ''' The webcam of this borne is given to the others now '''
        return self.connected and bool(self.others) and self.wanted('webcam')

    def talking(self, name):
        ''' A player of another borne being heard '''
        account = self.account_of(name)
        return account is not None and time.monotonic() - self.heard.get(account, -TALKING) < TALKING

    def picture(self, name, size, disc=False):
        '''
        The webcam of a player of another borne, the whole of size (what is too much cut), in a disc or not :
        (picture, its number), (None, 0) if he is not filmed
        '''
        account = self.account_of(name)
        if account is None or not self.showing(name):
            return None, 0
        return self.sized(account, size, disc)

    def sized(self, account, size, disc=False):
        ''' The last image of a borne (OWN : of this one) at a size '''
        key = (account, tuple(size), disc)
        with self.lock:
            made, image = self.made.get(key), self.images.get(account)
        if made is None and image is not None:
            made = self.make(key, image)
        if made is None:
            return None, 0
        made['asked'] = time.monotonic()
        return made['picture'], made['number']

    # ------------------------------------------------------------------ the display « Classique »
    def classic(self):
        '''
        The display « Classique » has no avatars : the webcam of the player who plays in a window at the top
        right (where the photos of the memories are shown), those who wait under it, in discs. What is to be
        shown : [(name, image number, heard, size, place, round)], empty without a webcam
        '''
        owner = self.owner
        if not self.playing or not self.connected or owner.modern_shown is not None or not self.wanted('webcams'):
            return []
        playing = owner.turn_name
        tiles = []
        for account, names in sorted(self.others.items()):
            if playing not in names and self.showing(names[0]):
                tiles.append((account, names[0]))
        account = self.account_of(playing)
        if account is None and playing not in (owner.remote_players or ()):
            account = OWN
        image = self.images.get(account)
        if image is not None and time.monotonic() - image[1] > FRESH:
            image = None
        if image is None and not tiles:
            return []
        width, height = owner.screen.get_size()
        margin = min(width, height) // 60
        wide = int(width * CLASSIC_WIDTH)
        if owner.classic_table:
            # (over the table, under the darts left ; those who wait at its left)
            top = height * 11 // 100
            wide = min(wide, (height * 34 // 100 - top) * 4 // 3)
            big = pygame.Rect(width - wide - margin, top, wide, wide * 3 // 4)
            high = (big.height - margin // 2) // 2
            places = [pygame.Rect(big.x - (index // 2 + 1) * (high * 4 // 5 + margin), big.y + index % 2 * (high + margin // 2), high * 4 // 5, high)
                      for index in range(6)]
        else:
            big = pygame.Rect(width - wide - margin, margin, wide, wide * 3 // 4)
            side = (wide - 2 * margin) // 3
            places = [pygame.Rect(big.x + index % 3 * (side + margin), big.bottom + margin + index // 3 * (side * 5 // 4 + margin), side, side * 5 // 4)
                      for index in range(6)]
        found = [(account, playing, image[2] if image else 0, self.talking(playing),
                  big, False)]
        for (other, name), place in zip(tiles, places):
            number = self.images.get(other, (None, 0, 0))[2]
            found.append((other, name, number, self.talking(name), place, True))
        return found

    def classic_picture(self, item):
        ''' One of them, ready to be laid '''
        account, name, _number, heard, place, disc = item
        key = (item[:4], place.size)
        if self.classic_made.get(account, (None,))[0] == key:
            return self.classic_made[account][1]
        owner = self.owner
        surface = pygame.Surface(place.size, pygame.SRCALPHA if disc else 0)
        edge = max(2, place.width // 90)
        line = max(12, place.height // (6 if disc else 11))
        color = (60, 220, 90) if heard else (255, 255, 255)
        text = owner.get_font(int(line * 0.8)).render(name, True, (255, 255, 255))
        if text.get_width() > place.width - line // 2:
            text = pygame.transform.smoothscale(text, (place.width - line // 2, text.get_height() * (place.width - line // 2) // text.get_width()))
        if disc:
            side = place.width
            picture, _ = self.sized(account, (side, side), True)
            if picture is not None:
                surface.blit(picture, (0, 0))
            cshapes.circle(surface, color, (side // 2, side // 2), side // 2, edge * (2 if heard else 1) + 1)
            surface.blit(text, text.get_rect(midtop=(side // 2, side)))
        else:
            surface.fill((20, 20, 24))
            picture, _ = self.sized(account, place.size)
            if picture is not None and item[2]:
                surface.blit(picture, (0, 0))
                tag = pygame.Rect(line // 2, line // 2, int(line * 2.6), line)
                cshapes.rect(surface, (18, 18, 22), tag, border_radius=line // 2)
                cshapes.circle(surface, (230, 30, 30), (tag.x + line // 2, tag.centery), line // 5)
                live = owner.get_font(int(line * 0.7)).render('LIVE', True, (255, 255, 255))
                surface.blit(live, live.get_rect(midleft=(tag.x + line * 9 // 10, tag.centery)))
            else:
                from include import cavatars    # pylint: disable=import-outside-toplevel
                side = int(place.height * 0.7)
                avatar = self.avatars.get(name)
                if avatar is None:
                    avatar = self.avatars[name] = pygame.transform.smoothscale(pygame.image.load(cavatars.Avatars().of(name)).convert_alpha(), (side, side))
                surface.blit(avatar, avatar.get_rect(center=(place.width // 2, place.height // 2 - line // 2)))
            band = text.get_rect(midbottom=(place.width // 2, place.height - edge * 2)).inflate(line // 2, 0)
            cshapes.rect(surface, (18, 18, 22), band, border_radius=line // 3)
            surface.blit(text, text.get_rect(center=band.center))
            pygame.draw.rect(surface, color, surface.get_rect(), edge * (2 if heard else 1))
        self.classic_made[account] = (key, surface)
        return surface

    def prepare(self, account):
        ''' The sizes asked lately, made for an image just received (here : the screen only lays them) '''
        with self.lock:
            image = self.images.get(account)
            keys = [key for key, made in self.made.items() if key[0] == account]
        for key in keys:
            made = self.made.get(key)
            if made is not None and time.monotonic() - made['asked'] < 2:
                self.make(key, image)
            elif made is not None:
                with self.lock:
                    self.made.pop(key, None)

    def make(self, key, image):
        _account, (width, height), disc = key
        content, _at, number = image
        try:
            picture = pygame.image.load(io.BytesIO(content), 'webcam.jpg')
            # (cut to the shape of the place, then scaled)
            wide, high = picture.get_size()
            if wide > 640 or high > 640:
                return None
            part = min(wide / width, high / height)
            area = pygame.Rect(0, 0, max(1, int(width * part)), max(1, int(height * part)))
            area.center = (wide // 2, high // 2)
            picture = pygame.transform.smoothscale(picture.subsurface(area), (width, height))
            if disc:
                round_one = pygame.Surface((width, height), pygame.SRCALPHA)
                cshapes.circle(round_one, (255, 255, 255, 255), (width // 2, height // 2), width // 2)
                round_one.blit(picture, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                picture = round_one
        except (pygame.error, ValueError) as error:
            self.logs.debug(f"Webcam of another borne : image not read ({error})")
            return None
        with self.lock:
            before = self.made.get(key)
            made = self.made[key] = {'picture': picture, 'number': number, 'asked': before['asked'] if before else time.monotonic()}
        return made
