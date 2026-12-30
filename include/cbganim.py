"""
Animated background of the menus (the screens before the games) : a video (MP4, GIF, WebM...)
chosen by the user, shown behind the buttons.

Measured on a Pi 3 B+ (1920x1080, pygame without NEON) :
- decoding the video while it is shown costs about a core (MP4 960x540 20 i/s : 86 % of the
  whole processor with the menu) ; its frames prepared once, in 256 colours (one palette for
  the whole video, ffmpeg palettegen / paletteuse), 0.5 MB a frame in 960x540) :
  20 i/s, 57 % of the processor. They stay on the card, read when they are shown (Frames) ;
- a layer with an alpha channel over the video costs 460 ms a frame : the menu is drawn as
  always, on a surface of its own (the layer) whose background is filled with a key colour,
  and blitted over the video with that colour transparent (2 to 12 ms). The key colour is
  the average colour of the video : the soft edges of the texts drawn on the background
  blend with a colour close to the video, the translucent buttons become opaque ;
- the hardware decoder of the Pi 3 is slower than the processor : not used.

The frames prepared (preparation : once per video and per rate, in the background, in a
temporary file checked then renamed ; paused during the games) are kept in
~/.raspydarts/cache/fond_anime. Until they are ready, and on the Pi too small for it, the
background is a still picture of the video.

Settings : in the menus of the theme (themes/<theme>/menu/menus.yaml), the background of a screen
written {animated: {type, video, rate, scene, scene-color, effect, effect-color, effect-amount,
effect-speed}} : in defaults (Fond des écrans : all the screens) or in the menu of one screen (its
own, Boutons et raccourcis). The type (none, effect, scene, scene-effect, video) says what is used.
They were in raspydarts.cfg (SectionGlobals animated_*) : moved once into the theme (migrate).
"""

import functools
import hashlib
import json
import os
import shutil
import signal
import subprocess
import threading
import time

import pygame

from include import ceffects
from include import cmemory
from include import cpaths

# Size of the frames kept (made bigger on the screen) ; 256 colours : a byte a pixel and the
# palette after each frame (rawvideo pal8 of ffmpeg)
WIDTH, HEIGHT = 960, 540
FRAME_BYTES = WIDTH * HEIGHT + 1024
RATES = ('auto', '30', '20', '15', '10', 'still')
# Longest video kept (seconds) : a background loops
LONGEST = 30
# A longer one, its beginning only : its end melted into its first second (seconds), to begin again
# without a jump and always forwards
JOIN = 1
# The frames stay on the card (see Frames), those of a few videos (a theme has one for several screens) :
# this size at most (MB), this room left on the card, and a month at most without being shown (seconds)
CACHE_MB = 1500
ROOM_MB = 1000
UNUSED = 30 * 86400


# Someone looking at the screen of the cabinet with VNC (remote help) : the animations slowed down
# to this rate, their places sent in a few bands (each place changed is encoded and sent by the
# server of VNC : 80 places 20 times a second left it unusable)
REMOTE_RATE = 6
REMOTE_BANDS = 6
_remote = [0.0, False]


def remote_viewer():
    '''
    A VNC viewer connected to the cabinet (port 5900, read every 5 seconds)
    '''
    now = time.time()
    if now - _remote[0] < 5:
        return _remote[1]
    found = False
    for name in ('/proc/net/tcp', '/proc/net/tcp6'):
        try:
            with open(name, encoding='ascii') as table:
                next(table)
                for line in table:
                    fields = line.split()
                    # Local port 5900 (170C), state ESTABLISHED (01)
                    if fields[1].endswith(':170C') and fields[3] == '01':
                        found = True
                        break
        except (OSError, StopIteration, IndexError):
            continue
        if found:
            break
    _remote[0], _remote[1] = now, found
    return found


def bands(rects, height):
    '''
    Places changed gathered in a few horizontal bands (fewer places to send)
    '''
    step = max(1, height // REMOTE_BANDS)
    gathered = {}
    for rect in rects:
        for band in range(rect.top // step, rect.bottom // step + 1):
            part = rect.clip(pygame.Rect(0, band * step, 1 << 15, step))
            if part.width and part.height:
                gathered[band] = gathered[band].union(part) if band in gathered else part
    return list(gathered.values())


def cache_dir():
    return os.path.join(cpaths.user_dir(), 'cache', 'fond_anime')


def pi_model():
    try:
        with open('/proc/device-tree/model', encoding='utf-8') as model:
            return model.read().rstrip('\x00').strip()
    except OSError:
        return ''


def profile(model=None):
    '''
    What this machine can show, from the data of the maker (only the Pi 3 B+ was measured) :
    rate (frames a second, 0 : a still picture), video (False : never the frames of a video).
    Pi Zero 2 W (4 x A53 1 GHz, 512 MB) : 20 (30 seen fluid by a player) ;
    Pi 3 A+ (4 x A53 1.4 GHz, 512 MB) : 10 ;
    Pi 3 B (4 x A53 1.2 GHz, 1 GB) : 15 ; Pi 3 B+ (4 x A53 1.4 GHz, 1 GB, measured) : 20 ;
    Pi 4 / 400 / 5 (A72 1.5-1.8 GHz, A76 2.4 GHz) : 30 ; the older ones : still
    '''
    model = pi_model() if model is None else model
    if 'Raspberry' not in model:
        rate = 30
    elif 'Pi 3 Model A' in model:
        rate = 10
    elif 'Zero 2' in model or 'Pi 3 Model B Plus' in model:
        rate = 20
    elif 'Pi 3' in model or 'Compute Module 3' in model:
        rate = 15
    elif any(name in model for name in ('Pi 4', 'Pi 400', 'Compute Module 4', 'Pi 5', 'Pi 500', 'Compute Module 5')):
        rate = 30
    else:
        rate = 0
    return {'rate': rate, 'video': rate > 0, 'name': model or '?'}


def wanted_rate(setting, machine):
    '''
    Rate of the frames prepared and shown : the setting (auto : the one of this Pi). 0 : a
    still picture
    '''
    setting = str(setting or 'auto')
    if setting == 'still':
        return 0
    if setting.isdigit():
        return int(setting) if machine['video'] else 0
    return machine['rate']


def source_key(path):
    '''
    Name of the files prepared from a video : changes with the video (the file, its size, date) ;
    the same for its links (a theme completed from its base, include/cthemebase.py : the video of
    sombre in clair, prepared once for both)
    '''
    try:
        stat = os.stat(path)
        text = f"{stat.st_dev}:{stat.st_ino}|{stat.st_size}|{int(stat.st_mtime)}"
    except OSError:
        text = os.path.realpath(path)
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:12]


def keep_source(path, logs=None):
    '''
    The video chosen kept where it stays : from a USB key (/media, /mnt), copied in
    ~/.raspydarts/images/fond_anime (it is prepared again when the rate changes). Its path, None :
    not copied
    '''
    full = os.path.realpath(path)
    if not full.startswith(('/media/', '/mnt/')):
        return full
    target_dir = os.path.join(cpaths.user_dir(), 'images', 'fond_anime')
    try:
        os.makedirs(target_dir, exist_ok=True)
        target = os.path.join(target_dir, os.path.basename(full))
        if not os.path.exists(target) or os.path.getsize(target) != os.path.getsize(full):
            shutil.copyfile(full, target + '.tmp')
            os.replace(target + '.tmp', target)
        return target
    except OSError as error:
        if logs is not None:
            logs.error(f"Animated background : {path} not copied ({error})")
        return None


def room_mb():
    ''' The room left on the card (MB) '''
    try:
        return shutil.disk_usage(cache_dir()).free // 1048576
    except OSError:
        return 0


def clean_cache(path=None, rate=0, busy=None):
    '''
    The frames of the videos not shown for the longest time removed (8 MB for a second of video at
    15 i/s) : above CACHE_MB, or less room than ROOM_MB on the card, or not shown for a month ;
    and those made before the frames stayed on the card (the beginning of the videos only).
    path, rate : the video chosen, kept ; busy : the source_key of one being prepared, kept too
    '''
    kept = {busy} if busy else set()
    if path:
        kept.add(source_key(path))
    groups = {}
    try:
        for entry in os.scandir(cache_dir()):
            key = entry.name[:12]
            old = entry.name.endswith(('.pal8', '.json')) and f"_{LONGEST}s." not in entry.name
            if old or (key != busy and '.tmp' in entry.name):
                os.remove(entry.path)
                continue
            # The same video at another rate : not shown any more
            if path and rate and key == source_key(path) and key != busy and entry.name.endswith(('.pal8', '.json')) \
                    and entry.path not in frames_paths(path, rate):
                os.remove(entry.path)
                continue
            stat = entry.stat()
            group = groups.setdefault(key, {'files': [], 'size': 0, 'used': 0})
            group['files'].append(entry.path)
            group['size'] += stat.st_size
            group['used'] = max(group['used'], stat.st_mtime)
    except OSError:
        return
    total, room = sum(group['size'] for group in groups.values()), room_mb()
    for key, group in sorted(groups.items(), key=lambda item: item[1]['used']):
        if key in kept:
            continue
        if total > CACHE_MB * 1048576 or room < ROOM_MB or group['used'] < time.time() - UNUSED:
            for name in group['files']:
                try:
                    os.remove(name)
                except OSError:
                    pass
            total -= group['size']
            room += group['size'] // 1048576


def video_file(screen, path):
    '''
    The file of the video of a background : its path, or one in the folder of the theme (a theme
    given with its video : images/background/arena.mp4), then in ~/.raspydarts ; not found : as given
    '''
    path = str(path or '').strip()
    if path and not os.path.isabs(path):
        for folder in (getattr(getattr(screen, 'file_class', None), 'theme_dir', None), cpaths.user_dir()):
            if folder and os.path.isfile(os.path.join(str(folder), path)):
                return os.path.join(str(folder), path)
    return path


def still_path(path):
    return os.path.join(cache_dir(), f"{source_key(path)}.png")


def frames_paths(path, rate):
    base = os.path.join(cache_dir(), f"{source_key(path)}_{WIDTH}x{HEIGHT}_{rate}_{LONGEST}s")
    return base + '.pal8', base + '.json'


def forget_cut(frames_file, meta_file):
    '''
    The frames of a video cut without its end melted into its beginning (made before) : prepared again
    '''
    try:
        with open(meta_file, encoding='utf-8') as meta:
            info = json.load(meta)
        if not info.get('joined') and turn(info.get('length'))[1] and info['frames'] / info['rate'] > 3 * JOIN:
            os.remove(frames_file)
    except (OSError, ValueError, KeyError, TypeError):
        pass


def duration(path):
    try:
        out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                             capture_output=True, text=True, timeout=20, check=False).stdout.strip()
        return float(out)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def turn(length, longest=LONGEST):
    '''
    What is shown of a video of this length (seconds, None : unknown) before it begins again : how long,
    and whether its end is melted into its beginning (longer than what is kept of it)
    '''
    joined = bool(length and length > longest + 0.5 and longest > 3 * JOIN)
    if joined:
        return longest - JOIN, True
    return (min(longest, length) if length else longest), False


def make_still(path, size=(1920, 1080)):
    '''
    A still picture of the video (its first second), the size of the screen : the background
    until its frames are ready, or on a Pi too small. Its file, None : not made
    '''
    target = still_path(path)
    if os.path.exists(target):
        return target
    os.makedirs(cache_dir(), exist_ok=True)
    temporary = target + '.tmp.png'
    for start in ('1', '0'):
        try:
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', start, '-i', path, '-frames:v', '1',
                            '-vf', f"scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase,crop={size[0]}:{size[1]}",
                            temporary], timeout=60, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.replace(temporary, target)
            return target
        except (OSError, subprocess.SubprocessError):
            continue
    return None


class Frames:
    '''
    The frames of a video prepared, read from the card one at a time when they are shown : a video of
    30 s takes 230 MB there, and a MB of memory (all of them in memory before : 6 s of video only on a
    Raspberry of 512 MB). The next one is read in advance by a thread (soon) : 25 to 60 ms from the
    card on a Zero 2 W, the menus do not wait for it
    '''

    def __init__(self, name):
        self.file = open(name, 'rb', buffering=0)    # pylint: disable=consider-using-with
        self.count = os.fstat(self.file.fileno()).st_size // FRAME_BYTES
        self.file.seek(WIDTH * HEIGHT)
        raw = self.file.read(1024)
        self.palette = [(raw[index * 4 + 2], raw[index * 4 + 1], raw[index * 4]) for index in range(256)]
        self.surface = pygame.Surface((WIDTH, HEIGHT), 0, 8)
        self.surface.set_palette(self.palette)
        self.lock = threading.Lock()
        self.asked = threading.Event()
        self.next, self.after, self.ready, self.closed = 0, 1, (None, None), False
        self.asked.set()
        threading.Thread(target=self.ahead, daemon=True).start()

    def __len__(self):
        return self.count

    def pixels(self, index):
        with self.lock:
            self.file.seek(index * FRAME_BYTES)
            return self.file.read(WIDTH * HEIGHT)

    def ahead(self):
        ''' The thread : the next frame read, the one after asked to the system '''
        while True:
            self.asked.wait()
            self.asked.clear()
            if self.closed:
                self.file.close()
                return
            index, after = self.next, self.after
            try:
                if self.ready[0] != index:
                    self.ready = (index, self.pixels(index))
                if hasattr(os, 'posix_fadvise'):
                    # (and those around : the one shown depends on the moment)
                    os.posix_fadvise(self.file.fileno(), min(index, after) * FRAME_BYTES,
                                     min(4, abs(after - index) + 2) * FRAME_BYTES, os.POSIX_FADV_WILLNEED)
            except (OSError, ValueError):
                pass

    def read(self, index):
        ''' A frame (the same surface each time), None : not read '''
        known, pixels = self.ready
        if known != index:
            try:
                pixels = self.pixels(index)
            except (OSError, ValueError):
                return None
        if pixels is None or len(pixels) != WIDTH * HEIGHT:
            return None
        self.surface.get_buffer().write(pixels, 0)
        return self.surface

    def soon(self, index, after):
        ''' The frame which should be shown next, and the one after it '''
        self.next, self.after = index, after
        self.asked.set()

    def close(self):
        ''' Another video : its thread ends, its file is closed (removed from the card or not) '''
        self.closed = True
        self.asked.set()


class Preparation:
    '''
    The frames of a video prepared in the background (ffmpeg, lowest priority) : its palette
    from a part of its frames (a few seconds), then all the frames in 256 colours, written in
    a temporary file renamed once checked. Paused during the games (the processor reads the
    darts). progress() : (done, total) ; state : running, paused, done, failed
    '''

    def __init__(self, logs, path, rate):
        self.logs = logs
        self.path = path
        self.rate = rate
        self.frames_file, self.meta_file = frames_paths(path, rate)
        self.temporary = self.frames_file + '.tmp'
        # (a card almost full : its beginning only)
        os.makedirs(cache_dir(), exist_ok=True)
        longest = self.longest = min(LONGEST, int((room_mb() - ROOM_MB // 2) * 1048576 / FRAME_BYTES / rate))
        found = duration(path)
        self.length = found
        self.seconds, self.joined = turn(found, longest)
        self.total = max(1, int(self.seconds * rate))
        self.done = 0
        # palette (its length unknown), then frames
        self.phase = 'palette'
        self.state = 'running'
        self.process = None
        self.paused = False
        self.lock = threading.Lock()
        threading.Thread(target=self.run, daemon=True).start()

    def progress(self):
        return self.done, self.total

    def pictures(self, crop, palette):
        '''
        The inputs of ffmpeg and its filter. A video cut (joined) : from its second JOIN on, and over the
        last one its beginning coming little by little ; what follows is then what comes after it
        '''
        colours = '[1:v]paletteuse=dither=bayer:bayer_scale=3'
        if not self.joined:
            return ['-t', str(self.seconds), '-i', self.path, '-i', palette, '-an', '-filter_complex',
                    f"[0:v]fps={self.rate},{crop}[v];[v]{colours}"]
        return ['-ss', str(JOIN), '-t', str(self.seconds), '-i', self.path, '-i', palette, '-t', str(JOIN), '-i', self.path,
                '-an', '-filter_complex',
                f"[0:v]fps={self.rate},{crop}[end];"
                f"[2:v]fps={self.rate},{crop},format=yuva420p,fade=t=in:st=0:d={JOIN}:alpha=1,"
                f"setpts=PTS+{self.seconds - JOIN}/TB[beginning];"
                f"[end][beginning]overlay=eof_action=pass[v];[v]{colours}"]

    def start(self, command):
        def lowest():
            os.nice(19)
        with self.lock:
            if self.state == 'cancelled':
                return None
            self.process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,  # pylint: disable=consider-using-with
                                            stdin=subprocess.DEVNULL, preexec_fn=lowest)
            if self.paused:
                self.process.send_signal(signal.SIGSTOP)
            return self.process

    def run(self):
        os.makedirs(cache_dir(), exist_ok=True)
        palette = self.frames_file + '.palette.png'
        crop = f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase:flags=bicubic,crop={WIDTH}:{HEIGHT}"
        started = time.time()
        try:
            if self.longest < 1:
                raise RuntimeError(f"no room on the card, {room_mb()} MB")
            # The palette : from a frame every half second (all of them took minutes on a Pi 3)
            # On a small machine, one thread : 12 MB less, and not slower (measured on a Zero 2 W)
            single = ['-threads', '1', '-filter_threads', '1', '-filter_complex_threads', '1'] if cmemory.small() else []
            process = self.start(['ffmpeg', '-nostdin', '-v', 'error', '-y', *single, '-t', str(self.seconds + (JOIN if self.joined else 0)),
                                  '-i', self.path, '-vf', f"fps=2,{crop},palettegen=stats_mode=full", palette])
            if process is None or process.wait() != 0 or not os.path.exists(palette):
                raise RuntimeError(f"palette : {process.stderr.read().decode(errors='replace')[-300:] if process else 'cancelled'}")
            # The frames, counted as they come (-progress)
            self.phase = 'frames'
            process = self.start(['ffmpeg', '-nostdin', '-v', 'error', '-y', *single, '-progress', 'pipe:2', '-stats_period', '1',
                                  *self.pictures(crop, palette),
                                  '-pix_fmt', 'pal8', '-f', 'rawvideo', self.temporary])
            if process is None:
                raise RuntimeError('cancelled')
            errors = []
            for line in process.stderr:
                line = line.decode(errors='replace').strip()
                if line.startswith('frame='):
                    try:
                        self.done = min(self.total, int(line[6:]))
                    except ValueError:
                        pass
                elif '=' not in line and line:
                    errors.append(line)
            code = process.wait()
            size = os.path.getsize(self.temporary) if os.path.exists(self.temporary) else 0
            frames = size // FRAME_BYTES
            if code != 0 or frames < 1 or size % FRAME_BYTES:
                raise RuntimeError(f"ffmpeg {code}, {size} octets : {' '.join(errors)[-300:]}")
            key = average_color(self.temporary, frames)
            with open(self.meta_file, 'w', encoding='utf-8') as meta:
                json.dump({'frames': frames, 'rate': self.rate, 'width': WIDTH, 'height': HEIGHT, 'key': key,
                           'source': self.path, 'length': self.length, 'joined': self.joined}, meta)
            os.replace(self.temporary, self.frames_file)
            self.done = self.total = frames
            self.state = 'done'
            self.logs.info(f"Animated background : {frames} frames of {self.path} prepared in {time.time() - started:.0f} s")
        except Exception as error:    # pylint: disable=broad-except
            if self.state != 'cancelled':
                self.state = 'failed'
                self.logs.error(f"Animated background : {self.path} not prepared ({error})")
            for name in (self.temporary,):
                try:
                    os.remove(name)
                except OSError:
                    pass
        finally:
            try:
                os.remove(palette)
            except OSError:
                pass

    def pause(self, paused):
        '''
        Paused during the games : the process stopped as it is, then going on (nothing lost)
        '''
        with self.lock:
            self.paused = paused
            if self.process is not None and self.process.poll() is None:
                self.process.send_signal(signal.SIGSTOP if paused else signal.SIGCONT)
        if self.state in ('running', 'paused'):
            self.state = 'paused' if paused else 'running'

    def cancel(self):
        with self.lock:
            self.state = 'cancelled'
            if self.process is not None and self.process.poll() is None:
                self.process.send_signal(signal.SIGCONT)
                self.process.kill()


def average_color(frames_file, frames):
    '''
    The key colour of the menus over this video : its average colour (a few frames), slightly
    changed so that no pixel of a button is exactly it
    '''
    totals, count = [0, 0, 0], 0
    try:
        with open(frames_file, 'rb') as data:
            for index in range(0, frames, max(1, frames // 8)):
                data.seek(index * FRAME_BYTES)
                chunk = data.read(FRAME_BYTES)
                if len(chunk) < FRAME_BYTES:
                    break
                palette = chunk[WIDTH * HEIGHT:]
                for pixel in chunk[0:WIDTH * HEIGHT:997]:
                    totals[0] += palette[pixel * 4 + 2]
                    totals[1] += palette[pixel * 4 + 1]
                    totals[2] += palette[pixel * 4]
                    count += 1
    except OSError:
        pass
    if not count:
        return [17, 3, 29]
    red, green, blue = (int(total / count) for total in totals)
    # Odd / even mixed : a plain grey or a colour of the theme is never it exactly
    return [red | 1, green & 254, blue | 1]


class Sheet:
    '''
    The layer of a menu kept in small pieces, its key colour transparent, blitted over each frame of
    the video. Compressed (RLEACCEL) a piece is blitted 6 times faster, but changing it decodes it and
    encodes it again : in one piece of the size of the screen, 200 ms at each move from a button to
    another (the video jumped). Here only the pieces changed are made again : used at once as they
    are, compressed a few at a time between the next frames ; those empty are not blitted at all
    '''
    SIZE = (240, 120)

    def __init__(self, size, like):
        self.size, self.like = size, like
        self.key = None
        width, height = self.SIZE
        self.places = {(x, y): pygame.Rect(x * width, y * height, width, height).clip((0, 0) + tuple(size))
                       for y in range((size[1] + height - 1) // height) for x in range((size[0] + width - 1) // width)}
        # {place : [surface, the part of it which is not transparent]}, none : empty
        self.pieces = {}
        self.fresh = []

    def get_size(self):
        return self.size

    def clear(self, key):
        self.key = tuple(key)
        self.pieces.clear()
        self.fresh.clear()

    def around(self, rect):
        ''' The places of the pieces under rect (None : all) '''
        if rect is None:
            return list(self.places)
        rect = pygame.Rect(rect).clip((0, 0) + tuple(self.size))
        if not rect.width or not rect.height:
            return []
        width, height = self.SIZE
        return [(x, y) for y in range(rect.top // height, (rect.bottom - 1) // height + 1)
                for x in range(rect.left // width, (rect.right - 1) // width + 1)]

    def take(self, layer, rects=None):
        ''' What the menu drew in rects (None : everything), the pieces it touches taken again '''
        touched = {place for rect in (rects if rects is not None else [None]) for place in self.around(rect)}
        for place in sorted(touched):
            area = self.places[place]
            surface = pygame.Surface(area.size, 0, self.like)
            surface.blit(layer, (0, 0), area)
            surface.set_colorkey(self.key)
            self.pieces[place] = [surface, surface.get_rect()]
            if place not in self.fresh:
                self.fresh.append(place)

    def lighten(self, count):
        ''' A few of the pieces changed made lighter for the next frames : compressed, the empty ones left out '''
        while self.fresh and count:
            place = self.fresh.pop(0)
            count -= 1
            piece = self.pieces.get(place)
            if piece is None:
                continue
            drawn = piece[0].get_bounding_rect()
            if not drawn.width or not drawn.height:
                del self.pieces[place]
                continue
            piece[0].set_colorkey(self.key, pygame.RLEACCEL)
            piece[1] = drawn

    def draw(self, target, rect=None):
        ''' Over the frame (rect : this part only) '''
        for place in self.around(rect) if rect is not None else list(self.pieces):
            piece = self.pieces.get(place)
            if piece is None:
                continue
            surface, part = piece
            area = self.places[place]
            if rect is not None:
                part = part.clip(pygame.Rect(rect).move(-area.x, -area.y))
                if not part.width or not part.height:
                    continue
            target.blit(surface, (area.x + part.x, area.y + part.y), part)


class AnimatedBackground:
    '''
    The animated background of a Screen (cscreen) : the frames of its video, the layer the menus
    are drawn on (screen.screen while a menu is shown), the frame shown at each turn of the
    reading of the inputs (tick)
    '''

    def __init__(self, screen):
        self.owner = screen
        self.logs = screen.logs
        self.machine = profile()
        self.source = None
        self.rate = 0
        self.frames = []
        # The length of the video (s) : its frames may be its beginning only
        self.length, self.joined = None, False
        self.palette = None
        self.key = (17, 2, 29)
        # The light left to the video on this screen (see shade_of)
        self.shade = 1.0
        self.still = None
        self.still_picture = None
        self.loading = None
        # The preparation of the video of this screen, and the one going on (of another screen maybe)
        self.preparation = None
        self.running = None
        # The screens of the menus being shown (see scope) ; the layer mode
        # The screens shown, one over the other : (name, opened from a menu), see enter
        self.entered = []
        self.layer = None
        self.keyed = None
        self.scaled = None
        self.real = None
        self.mode = None
        self.started = time.time()
        self.next_frame = 0
        self.shown = -1
        self.cost = 0.0
        self.effective = 0
        self.redraw = False
        self.in_game = False
        self.lock = threading.Lock()
        # The drawn effect (include/ceffects.py) : its settings, the effect, the background it is
        # drawn over when there is no video (the one of the menu, made at its first drawing)
        self.effect_settings = ('none', 'auto', 'normal', 'normal')
        self.effect = None
        # An animated background drawn (include/ceffects.py SCENES : starry sky, logo...) : its own
        # background, the effect over it ; a video chosen comes first
        self.scene_name = 'none'
        self.scene = None
        self.base = None
        self.bases = {}
        self.base_key = None
        self.use_frames = False
        self.last_step = time.time()
        # The settings shown (see work_for)
        self.work = None
        self.logs.info(f"Animated background : {self.machine['name']}, rate {self.machine['rate']} i/s")

    # ------------------------------------------------------------------ settings
    def block_of(self, name):
        '''
        The background of a screen in the menus of the theme (its own, else the one of all the
        screens ; the screens before a game : else the one of the main screen)
        '''
        try:
            menus = self.owner.menus()
            block = menus.menu(name).get('background')
            if block is None and name in getattr(self.owner, 'FOLLOW_MAIN', ()):
                block = menus.menu('main').get('background')
            return block
        except Exception:    # pylint: disable=broad-except
            return None

    def work_for(self, name):
        '''
        The settings of the animated background of a screen : {} : none
        '''
        block = self.block_of(name)
        if isinstance(block, dict) and isinstance(block.get('animated'), dict):
            return dict(block['animated'])
        return {}

    def settings(self):
        work = self.work or {}
        path = video_file(self.owner, work.get('video')) if work.get('type') == 'video' else ''
        rate = str(work.get('rate') or 'auto').strip()
        return path, rate

    def effect_wanted(self):
        work = self.work or {}
        values = [str(work.get('effect') or 'none') if work.get('type') in ('effect', 'scene-effect') else 'none']
        for key, default in (('effect-color', 'auto'), ('effect-amount', 'normal'), ('effect-speed', 'normal')):
            values.append(str(work.get(key) or default).strip())
        if values[0] not in ceffects.EFFECTS:
            values[0] = 'none'
        return tuple(values)

    def apply_settings(self):
        '''
        The video and the rate of the settings : its still picture at once, its frames read
        (prepared first if needed, in the background)
        '''
        if self.work is None or self.depth == 0:
            # Out of the screens : those of the main screen (the theme may have changed)
            self.work = self.work_for('main')
        path, setting = self.settings()
        rate = wanted_rate(setting, self.machine)
        effect = self.effect_wanted()
        if effect != self.effect_settings:
            # Made again at the size of the screen (see make_layer)
            self.effect_settings = effect
            self.effect = None
            self.redraw = True
        work = self.work or {}
        scene = str(work.get('scene') or 'none').strip() if work.get('type') in ('scene', 'scene-effect') else 'none'
        scene = scene if scene in ceffects.SCENES else 'none'
        color = str(work.get('scene-color') or 'auto').strip()
        if (scene, color) != (self.scene_name, getattr(self, 'scene_color', 'auto')):
            self.scene_name = scene
            self.scene_color = color
            self.scene = None
            self.bases.clear()
            self.redraw = True
        if path and not os.path.exists(path):
            self.logs.warning(f"Animated background : {path} not found")
            path = ''
        if (path, rate) == (self.source, self.rate):
            return
        running = self.running
        if running is not None and running.state in ('running', 'paused') and not self.useful(running, path, rate):
            running.cancel()
        self.preparation = running if running is not None and running.state != 'cancelled' \
            and (running.path, running.rate) == (path, rate) else None
        self.source, self.rate = path or None, rate
        clean_cache(path or None, rate, source_key(running.path) if self.preparing() else None)
        self.length, self.joined = None, False
        if self.frames:
            self.frames.close()
        self.frames = []
        self.palette = None
        self.still = None
        self.still_picture = None
        self.redraw = True
        if not path:
            return
        threading.Thread(target=self.load, args=(path, rate), daemon=True).start()

    def preparing(self):
        ''' A video being prepared (the one of this screen or another) '''
        return self.running is not None and self.running.state in ('running', 'paused')

    def useful(self, running, path, rate):
        '''
        The preparation going on finished even so : the video of another screen of the same theme (coming
        and going between the screens, it began again each time)
        '''
        if running.path == path:
            return running.rate == rate
        theme = getattr(getattr(self.owner, 'file_class', None), 'theme_dir', None)
        return bool(theme) and running.path.startswith(os.path.join(str(theme), ''))

    def load(self, path, rate):
        self.still = make_still(path, self.owner.screen.get_size())
        self.redraw = True
        if rate <= 0:
            return
        frames_file, meta_file = frames_paths(path, rate)
        forget_cut(frames_file, meta_file)
        while not os.path.exists(frames_file):
            with self.lock:
                # One at a time : the one of another screen first (on a small machine, none during a game)
                while self.preparing() and (self.running.path, self.running.rate) != (path, rate) \
                        or cmemory.small() and self.in_game:
                    time.sleep(0.5)
                    if (path, rate) != (self.source, self.rate):
                        return
                if (path, rate) != (self.source, self.rate):
                    return
                if os.path.exists(frames_file):
                    started = False
                elif self.preparing():
                    started = False
                    self.preparation = self.running
                else:
                    started = True
                    self.preparation = self.running = Preparation(self.logs, path, rate)
                    self.preparation.pause(self.in_game)
            if started:
                # Followed in the activity indicator (include/cactivity.py)
                activities = getattr(self.owner, 'activities', None)
                if activities is not None:
                    activities.add('bganim', self.activity)
            while (path, rate) == (self.source, self.rate) and self.preparation is not None \
                    and self.preparation.state in ('running', 'paused'):
                time.sleep(1)
            if (path, rate) != (self.source, self.rate):
                return
            if not os.path.exists(frames_file) and not (cmemory.small() and self.preparation is not None
                                                        and self.preparation.state == 'cancelled'):
                return
            # (given up for a game, see game : begun again after it)
        try:
            with open(meta_file, encoding='utf-8') as meta:
                info = json.load(meta)
            frames = Frames(frames_file)
            # (the last ones shown : kept, see clean_cache)
            os.utime(frames_file)
            if (path, rate) != (self.source, self.rate) or self.frames:
                frames.close()
                return
            self.key = tuple(info.get('key') or self.key)
            self.length, self.joined = info.get('length'), bool(info.get('joined'))
            self.palette = frames.palette
            self.frames = frames
            # (its still picture, 8 MB : read again if it is asked)
            self.still_picture = None
            self.started = time.time()
            self.effective = rate
            self.redraw = True
            self.logs.info(f"Animated background : {len(frames)} frames of {path} ready ({len(frames) / rate:.0f} s)")
        except Exception as error:    # pylint: disable=broad-except
            self.logs.error(f"Animated background : frames of {path} not read ({error})")

    def status(self):
        '''
        For the screen of the settings : ('none'|'still'|'preparing'|'ready'|'failed', done, total)
        '''
        if not self.source:
            return 'none', 0, 0
        if not self.frames and self.preparation is not None and self.preparation.state in ('running', 'paused'):
            done, total = self.preparation.progress()
            return 'preparing', done, total
        if self.preparation is not None and self.preparation.state == 'failed' and not self.frames:
            return 'failed', 0, 0
        if self.frames:
            return 'ready', len(self.frames), self.rate
        return ('still' if self.rate <= 0 else 'preparing'), 0, 0

    def activity(self):
        '''
        The preparation in the activity indicator : its percentage, then its end
        '''
        preparation = self.running
        translate = self.owner.lang.translate
        if preparation is None or preparation.state == 'cancelled':
            return None
        if preparation.state in ('running', 'paused'):
            done, total = preparation.progress()
            fraction = done / total if total and preparation.phase == 'frames' else None
            text = translate('activity-bganim')
            if fraction is not None:
                text += f" {int(fraction * 100)} %"
            if preparation.state == 'paused':
                text += ' ' + translate('activity-paused')
            return {'text': text, 'fraction': fraction}
        return {'text': translate('activity-bganim-done' if preparation.state == 'done' else 'activity-bganim-failed'),
                'final': True}

    def game(self, playing):
        '''
        A game starts (True) or ends : the preparation paused meanwhile. On a small machine, it is given
        up (ffmpeg paused kept its 44 MB during the whole game) and begins again after the game (see load)
        '''
        self.in_game = playing
        music = getattr(self.owner, 'menu_music', None)
        if music is not None:
            music.game(playing)
        if self.running is not None:
            if playing and cmemory.small() and self.preparing():
                self.running.cancel()
            else:
                self.running.pause(playing)

    def forget(self):
        ''' The pictures kept for the menus forgotten during a game (a whole screen each) : made again after '''
        self.still_picture = None
        if self.mode is None:
            self.bases.clear()
            self.base = None
            self.layer = None
            self.keyed = None
            self.scaled = None

    # ------------------------------------------------------------------ the screens of the menus
    def wanted(self, name):
        '''
        This menu shows the video : one is chosen, the menu has no background of its own in the
        files of menus (the drawn effect is shown over its own background)
        '''
        # (the settings are those of this screen : its video is its own)
        return bool(self.source)

    def scope(self, name, loose=False):
        return _Scope(self, name, loose)

    # The screens of the choice of a game : their texts are written on the video itself
    SHADED = ('categories', 'games', 'options')

    def shade_of(self, name):
        '''
        The light left to the video on a screen (1 : as it is) : darker under the texts of the choice of
        a game, as their veil says (its palette changed : it costs nothing, a veil over it 460 ms a frame)
        '''
        if name not in self.SHADED:
            return 1.0
        from include import cparcours    # pylint: disable=import-outside-toplevel
        try:
            if not cparcours.used(self.owner, name):
                return 1.0
            return max(0.1, 1 - 0.35 * cparcours.settings(self.owner)['veil'] / 100)
        except Exception:    # pylint: disable=broad-except
            return 1.0

    def shown_key(self, shade=None):
        ''' The key colour under this light : the average of the video as it is seen '''
        red, green, blue = (int(part * (self.shade if shade is None else shade)) for part in self.key)
        return (red | 1, green & 254, blue | 1)

    def video_under(self, name):
        '''
        The video is (or will be, the screen name being drawn in advance from another one) under this
        screen : the key colour to leave where it is seen, None : not it
        '''
        if self.mode != 'layer' or not self.use_frames or not self.frames:
            return None
        work = self.work_for(name)
        if work.get('type') != 'video' or video_file(self.owner, work.get('video')) != self.source:
            return None
        return self.shown_key(self.shade_of(name))

    def enter(self, name, loose=False):
        '''
        A screen shown : its animated background. loose : a screen opened from a menu (see moving),
        in the background of that menu ; a menu opened from it takes its own again
        '''
        self.entered.append((name, loose))
        # (the music of the menus : back after a game, include/cmenumusic.py)
        music = getattr(self.owner, 'menu_music', None)
        if music is not None and not self.in_game:
            music.read()
        if self.depth > 1 and (loose or not self.entered[-2][1]):
            return
        self.activate(name)

    @property
    def depth(self):
        ''' The screens shown one over the other (0 : none of them, no animated background) '''
        return len(self.entered)

    def activate(self, name):
        ''' The animated background of this screen shown '''
        # The settings of this screen (its own animated background, else the one of all the screens)
        work = self.work_for(name)
        # (the same settings in another theme : its own video, at the same place in it)
        if work != self.work or (self.settings()[0] or None) != self.source:
            self.work = work
            self.apply_settings()
        self.shade = self.shade_of(name)
        self.scope_ok = self.wanted(name)
        # A still background of its own (an image) : no animated background drawn under the effect
        block = self.block_of(name)
        self.menu_own = block is not None and not (isinstance(block, dict) and 'animated' in block)
        # The background under the effect : the one of this menu, made at its first drawing and
        # kept (the menus keep theirs : drawn again from their copy, the background not asked)
        self.base_key = (name, tuple(self.owner.screen.get_size()), getattr(self.owner.file_class, 'theme_dir', None),
                         self.owner.background, bool(self.source and self.scope_ok and self.still))
        self.base = self.bases.get(self.base_key)
        self.set_mode(self.wanted_mode())

    def scene_shown(self):
        '''
        The animated background drawn on this menu (not on one with a background of its own)
        '''
        return self.scene is not None and not getattr(self, 'menu_own', False)

    def with_effect(self):
        '''
        Something drawn without a video : the effect, an animated background
        '''
        return self.effect_settings[0] != 'none' or self.scene_name != 'none'

    def wanted_mode(self):
        '''
        layer : the video, or the drawn effect over the background of the menu ; still : the
        still picture of the video ; None : the background of the menu as always
        '''
        video = getattr(self, 'scope_ok', False) and bool(self.frames)
        if video or self.with_effect():
            return 'layer'
        if self.source and getattr(self, 'scope_ok', False) and self.still:
            return 'still'
        return None

    def leave(self):
        loose = self.entered.pop()[1] if self.entered else True
        if not self.entered:
            self.set_mode(None)
        elif self.entered[-1][1] and not loose:
            # Back from a menu to the screen which opened it
            self.activate(self.entered[-1][0])

    def set_mode(self, mode):
        owner = self.owner
        if mode != self.mode or (mode == 'layer' and self.use_frames != (getattr(self, 'scope_ok', False) and bool(self.frames))):
            # Backgrounds and buttons kept by the menus : drawn on another background
            owner.menu_backgrounds.clear()
            owner.menu_composites.clear()
        if mode == 'layer':
            if self.mode != 'layer':
                self.real = owner.screen
            self.use_frames = getattr(self, 'scope_ok', False) and bool(self.frames)
            self.make_layer()
            owner.screen = self.layer
            self.redraw = False
            self.effective = self.rate if self.use_frames else self.effect_rate()
        elif self.mode == 'layer':
            owner.screen = self.real
            self.report()
        if mode == 'layer' and self.mode != 'layer':
            self.counted = [time.time(), 0, 0.0]
        self.mode = mode
        if mode != 'layer':
            self.redraw = False

    def effect_rate(self):
        '''
        Frames a second of an effect alone (only its places drawn : light, even on a small Pi)
        '''
        return 30 if self.machine['rate'] >= 15 else 20

    def report(self):
        '''
        How it went, in the log, when a screen of the menus is left (a few seconds at least)
        '''
        counted = getattr(self, 'counted', None)
        if counted is None:
            return
        elapsed = time.time() - counted[0]
        if elapsed >= 5 and counted[1]:
            what = 'video' if self.use_frames else f"{self.scene_name} + {self.effect_settings[0]}"
            self.logs.info(f"Animated background : {counted[1] / elapsed:.1f} i/s for {elapsed:.0f} s, {what} "
                           f"({counted[2] / counted[1] * 1000:.0f} ms a frame, rate {self.effective})")
        self.counted = None

    def make_layer(self):
        size = self.real.get_size()
        if self.layer is None or self.layer.get_size() != size:
            self.layer = pygame.Surface(size, 0, self.real)
            self.keyed = Sheet(size, self.real)
        key = self.shown_key()
        self.layer.fill(key)
        self.keyed.clear(key)
        if self.scene_name != 'none' and (self.scene is None or (self.scene.width, self.scene.height) != size):
            self.scene = ceffects.make_scene(self.scene_name, size, os.path.join(cpaths.ROOT_DIR, 'images', 'boot_logo.png'),
                                             theme_color=self.owner.colorset.get('menu-selected'),
                                             color=getattr(self, 'scene_color', 'auto'))
        elif self.scene_name == 'none':
            self.scene = None
        if self.effect_settings[0] != 'none' and (self.effect is None or (self.effect.width, self.effect.height) != size):
            name, color, amount, speed = self.effect_settings
            self.effect = ceffects.make(name, size, color, amount, speed,
                                        theme_color=self.owner.colorset.get('menu-selected'))
        self.last_step = time.time()
        if self.use_frames:
            if self.scaled is None or self.scaled.get_size() != size:
                self.scaled = pygame.Surface(size, 0, 8)
            self.scaled.set_palette([tuple(int(part * self.shade) for part in colour[:3]) for colour in self.palette])
            self.draw_frame(force=True)

    def display_changed(self):
        '''
        The window made again (full screen, size) : the layer the size of the new one
        '''
        if self.mode == 'layer':
            self.real = self.owner.screen
            self.base = None
            self.bases.clear()
            self.make_layer()
            self.owner.screen = self.layer
        self.still_picture = None

    def background(self, rect=None):
        '''
        The background of a menu shown with the animated one (Screen.display_background) : the
        key colour on the layer (its background under the effect kept first), else the still
        picture. False : not this background
        '''
        if self.mode == 'layer':
            if not self.use_frames and self.base is None:
                self.base = self.make_base()
            self.owner.screen.fill(self.shown_key(), rect)
            return True
        if self.mode == 'still':
            picture = self.still_surface()
            if picture is None:
                return False
            if rect is None:
                self.owner.screen.blit(picture, (0, 0))
            else:
                self.owner.screen.blit(picture, rect, rect)
            return True
        return False

    def make_base(self):
        '''
        The background the effect is drawn over : the still picture of the video (a Pi too
        small for it), else the background of the menu as always (its own image, the theme).
        Kept for this menu
        '''
        owner = self.owner
        surface = pygame.Surface(self.real.get_size(), 0, self.real)
        while len(self.bases) >= 6:
            self.bases.pop(next(iter(self.bases)))
        self.bases[self.base_key] = surface
        if self.scene_shown():
            surface.blit(self.scene.background(), (0, 0))
            return surface
        if self.source and getattr(self, 'scope_ok', False) and self.still and self.still_surface() is not None:
            surface.blit(self.still_surface(), (0, 0))
            return surface
        screen, mode = owner.screen, self.mode
        owner.screen, self.mode = surface, None
        try:
            owner.display_background()
        finally:
            owner.screen, self.mode = screen, mode
        return surface

    def still_surface(self):
        size = self.owner.screen.get_size()
        if self.still_picture is None or self.still_picture.get_size() != size:
            try:
                picture = pygame.image.load(self.still).convert()
                if picture.get_size() != size:
                    picture = pygame.transform.smoothscale(picture, size)
                self.still_picture = picture
            except Exception:    # pylint: disable=broad-except
                return None
        return self.still_picture

    # ------------------------------------------------------------------ showing
    def under(self):
        '''
        What is under the menu : the frame of the video, else the background of the menu
        '''
        if self.use_frames:
            return self.scaled
        if self.base is None and self.mode == 'layer':
            self.base = self.make_base()
        return self.base

    def compose(self, rect=None):
        '''
        The screen made again from what is under the menu, the effect and the menu (a part)
        '''
        under = self.under()
        if under is not None:
            if rect is None:
                self.real.blit(under, (0, 0))
            else:
                self.real.blit(under, rect, rect)
        if self.scene_shown() and not self.use_frames:
            self.scene.draw(self.real, rect)
        if self.effect is not None:
            self.effect.draw(self.real, rect)
        if rect is None:
            self.keyed.draw(self.real)
        else:
            self.keyed.draw(self.real, rect)

    def present(self, rects=None):
        '''
        What the menu drew (rects, None : everything) sent to the screen over the video
        '''
        if rects is None:
            self.keyed.take(self.layer)
            self.compose()
            self.activity_over()
            pygame.display.update()
            return
        rects = [pygame.Rect(rect) for rect in rects if rect is not None]
        self.keyed.take(self.layer, rects)
        for rect in rects:
            self.compose(rect)
        drawn = self.activity_over()
        pygame.display.update(rects + ([drawn] if drawn is not None else []))

    def activity_over(self):
        '''
        The activity indicator over the frame sent (made again from the video, the effect and
        the layer : nothing to restore) ; gone : its place made again. The place to send
        '''
        drawn = self.activity_drawn()
        # The frame of the mode capture (include/ccapture.py) over the frame sent too
        capture = getattr(getattr(self.owner, 'rpi', None), 'capture', None)
        if capture is not None and capture.active:
            capture.draw(self.real)
        return drawn

    def activity_drawn(self):
        '''
        The activity indicator drawn over the frame (see activity_over) : the place to send
        '''
        activities = getattr(self.owner, 'activities', None)
        if activities is None:
            return None
        previous = activities.drawn_rect
        drawn = activities.draw(self.real)
        if drawn is not None and previous is not None and not drawn.contains(previous):
            # Smaller than before : the place left made again
            self.compose(previous)
            drawn = activities.draw(self.real)
            return drawn.union(previous) if drawn is not None else previous
        if drawn is not None:
            return drawn
        gone = activities.erase_rect()
        if gone is not None:
            self.compose(gone)
        return gone

    def draw_frame(self, force=False):
        '''
        The frame of the moment made the size of the screen (scaled) : True if it changed
        '''
        if not self.frames:
            return False
        step = int((time.time() - self.started) * self.rate)
        index = self.frame_at(step)
        if index == self.shown and not force:
            return False
        frame = self.frames.read(index)
        if frame is None:
            return False
        self.shown = index
        pygame.transform.scale(frame, self.scaled.get_size(), self.scaled)
        # The next one : some are left out when the machine is slower than the video
        stride = max(1, round(self.rate / max(1, self.effective)))
        self.frames.soon(self.frame_at(step + stride), self.frame_at(step + 2 * stride))
        return True

    def frame_at(self, step):
        ''' The frame shown after this number of steps '''
        return step % len(self.frames)

    def tick(self, can_redraw=False):
        '''
        At each turn of the reading of the inputs : the next frame when it is time. True : the
        screen shown must be drawn again (the frames are ready, the background changed) ; only
        for a screen which can (can_redraw : it takes 'resize'), the others keep their
        background until the next screen
        '''
        if self.depth == 0:
            return False
        if self.redraw:
            wanted = self.wanted_mode()
            changed = wanted != self.mode or (wanted == 'layer' and (
                self.use_frames != (getattr(self, 'scope_ok', False) and bool(self.frames))
                or (self.effect_settings[0] != 'none') != (self.effect is not None)
                or (self.scene_name != 'none') != (self.scene is not None)))
            if not changed:
                self.redraw = False
            elif can_redraw:
                if self.effect_settings[0] == 'none':
                    self.effect = None
                if self.scene_name == 'none':
                    self.scene = None
                self.base = None
                self.bases.clear()
                self.set_mode(None)
                self.set_mode(wanted)
                return True
        if self.mode != 'layer':
            return False
        now = time.time()
        if now < self.next_frame:
            return False
        started = time.perf_counter()
        elapsed, self.last_step = now - self.last_step, now
        if self.use_frames:
            new_frame = self.draw_frame()
            self.keyed.lighten(4)
            if not new_frame and self.effect is None:
                return False
            if self.effect is not None:
                self.effect.step(elapsed)
            self.compose()
            self.activity_over()
            pygame.display.update()
        elif (self.effect is not None or self.scene_shown()) and self.under() is not None:
            # Over the background of the menu (or of the scene) : the places changed only
            rects = (self.scene.step(elapsed) if self.scene_shown() else []) + \
                (self.effect.step(elapsed) if self.effect is not None else [])
            for rect in rects:
                self.real.blit(self.base, rect, rect)
            if self.scene_shown():
                self.scene.draw(self.real)
            if self.effect is not None:
                self.effect.draw(self.real)
            for rect in rects:
                self.keyed.draw(self.real, rect)
            drawn = self.activity_over()
            sent = bands(rects, self.real.get_height()) if remote_viewer() else rects
            pygame.display.update(sent + ([drawn] if drawn is not None else []))
        else:
            return False
        cost = time.perf_counter() - started
        counted = getattr(self, 'counted', None)
        if counted is not None:
            counted[1] += 1
            counted[2] += cost
        # Slower than its rate (the processor busy elsewhere, a small Pi) : fewer frames shown,
        # the video keeping its speed ; the rate back when it is fast enough again
        top = self.rate if self.use_frames else self.effect_rate()
        if remote_viewer():
            top = min(top, REMOTE_RATE)
            self.effective = min(self.effective, top)
        self.cost = self.cost * 0.9 + cost * 0.1
        if self.cost > 0.8 / max(1, self.effective) and self.effective > 5:
            self.effective -= 1
        elif self.cost < 0.5 / max(1, self.effective) and self.effective < top:
            self.effective += 1
        self.next_frame = now + 1 / max(1, self.effective)
        return False


class _Scope:
    '''
    with animated.scope(name) : a screen of the menus (before the games)
    '''

    def __init__(self, animated, name, loose=False):
        self.animated = animated
        self.name = name
        self.loose = loose

    def __enter__(self):
        self.animated.enter(self.name, self.loose)
        return self.animated

    def __exit__(self, *args):
        self.animated.leave()
        return False


def moving(method):
    '''
    A screen opened from a menu (a method of Screen, of an object with its .screen or .display, or a
    function given the Screen) : over the animated background of that menu. Not in a game. Not for the
    screens which need the whole processor or show the background itself : the camera, the test and the
    calibration of the target, the editors, the wizard
    '''
    @functools.wraps(method)
    def run(owner, *args, **kwargs):
        screen = next((one for one in (owner, getattr(owner, 'screen', None), getattr(owner, 'display', None))
                       if isinstance(getattr(one, 'bganim', None), AnimatedBackground)), None)
        if screen is None or screen.bganim.in_game:
            return method(owner, *args, **kwargs)
        with screen.bganim.scope(getattr(screen, 'backdrop_menu', None) or 'main', loose=True):
            return method(owner, *args, **kwargs)
    return run


# The settings of before, in raspydarts.cfg (SectionGlobals) : (key of the theme, key of the file, default)
OLD_KEYS = (('video', 'animated_background', ''), ('rate', 'animated_background_rate', 'auto'),
            ('scene', 'animated_scene', 'none'), ('scene-color', 'animated_scene_color', 'auto'),
            ('effect', 'animated_effect', 'none'), ('effect-color', 'animated_effect_color', 'auto'),
            ('effect-amount', 'animated_effect_amount', 'normal'), ('effect-speed', 'animated_effect_speed', 'normal'))


def migrate(screen):
    '''
    The animated background of raspydarts.cfg (before) moved into the theme shown (the background of
    all its screens, unless it has one), then removed from the file : the screen stays the same
    '''
    try:
        globals_ = screen.config.config['SectionGlobals']
        old = {theme_key: str(globals_.get(key) or default).strip() for theme_key, key, default in OLD_KEYS}
        if old['video']:
            kind = 'video'
        elif old['scene'] != 'none':
            kind = 'scene-effect' if old['effect'] != 'none' else 'scene'
        else:
            kind = 'effect' if old['effect'] != 'none' else 'none'
        if kind == 'none':
            return
        from include import cmenueditor    # pylint: disable=import-outside-toplevel
        old['type'] = kind

        def change(content):
            defaults = content.setdefault('defaults', {})
            if defaults.get('background') is None:
                defaults['background'] = {'animated': old}
        if cmenueditor.write_theme_menus(screen, change, quiet=True):
            for _theme_key, key, default in OLD_KEYS:
                globals_[key] = default
            screen.config.write_file()
            screen.logs.info(f"Animated background : {kind} moved from raspydarts.cfg into the theme")
    except Exception as error:    # pylint: disable=broad-except
        screen.logs.error(f"Animated background : not moved into the theme ({error})")
