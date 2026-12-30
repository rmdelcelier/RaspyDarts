"""
Musique des menus : what is heard in the menus, cut when a game starts, back with the menus.

Chosen for each theme (Modifier les écrans > Musique des menus), kept in its menus (menu/menus.yaml,
defaults: {music: ...}) :
- none : nothing ;
- theme : the musics of the folder sounds/menu_music of the theme, else of ~/.raspydarts, each one
  played once before one comes back (Cfile.draw_sound, as any folder of sounds) ;
- video : the sound of the video behind the menus (include/cbganim.py), on its pictures ;
- both : the musics, and the sound of the videos over them.
Never chosen : the musics if the theme brings its own, else nothing (the themes made before stay silent).

The musics use pygame.mixer.music (read while they are played), left to the Lecteur MP3 while it plays.

The sound of a video : taken from it by ffmpeg (a file of exactly the length of its pictures, kept in
~/.raspydarts/cache/son_des_fonds), played on a channel. The video begins again with its sound, then the
pictures follow what was really played : on a Zero 2 W busy drawing, the sound misses 1 % (measured : 0.14 s
late every 10 s on the clock). pygame says it for its music only (get_pos, counted by the mixer) : without a
music, a silent one is played for that.

A thread looks at what must be heard : nothing is asked to the loop of the menus. Volume : the family
menu_music (include/csounds.py), a share of the volume of the game.
"""

import os
import shutil
import subprocess
import threading
import time
import wave

import pygame

from include import cbganim
from include import cexplorer
from include import cfiles
from include import cpaths

NAME = 'menu_music'
CHOICES = ('none', 'theme', 'both', 'video')
# Milliseconds : the music cut when a game starts, another one put in its place
FADE = 600
# Seconds : the video not seen for a moment (from a menu to the next), its sound goes on
UNSEEN = 1.0
# Seconds between the sound given to the mixer and heard (its buffer of 4096 samples, then the system)
LATENCY = 0.12
# Sounds of videos kept on the card (5 MB for 30 s)
KEPT = 8
# Room left on the card when musics are copied (bytes)
ROOM = 500 * 1048576


def cache_dir():
    return os.path.join(cpaths.user_dir(), 'cache', 'son_des_fonds')


def tracks(base):
    '''
    The musics of a folder of sounds : those of its folder menu_music, else its file menu_music
    '''
    if not base:
        return []
    found = [path for path in cfiles.Cfile.usable_files(os.path.join(base, NAME), 'sounds') if os.path.getsize(path)]
    return sorted(found) or [path for path in (os.path.join(base, NAME + kind) for kind in cfiles.SOUNDS)
                             if os.path.isfile(path) and os.path.getsize(path)]


def theme_sounds(screen):
    theme_dir = getattr(screen.file_class, 'theme_dir', None)
    return os.path.join(theme_dir, 'sounds') if theme_dir else None


def musics(screen):
    '''
    The musics heard with this theme : ('theme' : its own, 'borne' : those of the borne, None), their files
    '''
    for origin, base in (('theme', theme_sounds(screen)), ('borne', os.path.join(cpaths.user_dir(), 'sounds'))):
        try:
            found = tracks(base)
        except OSError:
            found = []
        if found:
            return origin, found
    return None, []


def choice(screen, origin):
    '''
    What was chosen for the theme shown (see the top) ; origin : of its musics
    '''
    defaults = screen.menus().data.get('defaults')
    chosen = str((defaults if isinstance(defaults, dict) else {}).get('music') or '').strip()
    return chosen if chosen in CHOICES else ('theme' if origin == 'theme' else 'none')


def has_sound(path):
    ''' This video has a sound '''
    try:
        out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=codec_type',
                              '-of', 'csv=p=0', path], capture_output=True, text=True, timeout=20, check=False).stdout
        return 'audio' in out
    except (OSError, subprocess.SubprocessError):
        return False


def video_sound(path, length, joined=False):
    '''
    The sound of a video made as long as its pictures (length, seconds : silence after its end ; joined :
    its end melted into its beginning, as them, see cbganim.turn) : its file, None : no sound in it
    '''
    target = os.path.join(cache_dir(), f'{cbganim.source_key(path)}_{round(length * 1000)}{"_joined" if joined else ""}.wav')
    if os.path.isfile(target):
        os.utime(target)
        return target
    os.makedirs(cache_dir(), exist_ok=True)
    kept = sorted((entry.path for entry in os.scandir(cache_dir()) if entry.name.endswith('.wav') and entry.name != 'silence.wav'), key=os.path.getmtime)
    for old in kept[:max(0, len(kept) - KEPT + 1)]:
        os.remove(old)
    if not has_sound(path):
        return None
    temporary = target + '.tmp'
    # (5 ms at both ends : no click from the end to the beginning)
    sound = ['-map', '0:a:0', '-af', f'apad,atrim=0:{length:.4f},afade=t=in:d=0.005,afade=t=out:st={length - 0.005:.4f}:d=0.005']
    if joined:
        join = cbganim.JOIN
# (read twice : the filter of ffmpeg which joins two sounds gives nothing with both parts of the same one)
        sound = ['-t', str(join), '-i', path, '-filter_complex',
                 f'[0:a:0]apad,atrim={join}:{length + join:.4f},asetpts=PTS-STARTPTS[end];[1:a:0]apad,atrim=0:{join}[beginning];'
                 f'[end][beginning]acrossfade=d={join}[out]', '-map', '[out]']
    subprocess.run(['nice', '-n', '10', 'ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', path, *sound, '-vn',
                    '-ac', '2', '-ar', '44100', '-c:a', 'pcm_s16le', '-f', 'wav', temporary], timeout=120, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.replace(temporary, target)
    return target


def silence():
    ''' A second of silence, the music played when there is none (see the top) '''
    path = os.path.join(cache_dir(), 'silence.wav')
    if not os.path.isfile(path):
        os.makedirs(cache_dir(), exist_ok=True)
        with wave.open(path, 'wb') as file:
            file.setparams((2, 2, 44100, 0, 'NONE', ''))
            file.writeframes(bytes(4 * 44100))
    return path


class MenuMusic:
    '''
    What is heard in the menus (Screen.menu_music)
    '''

    def __init__(self, screen):
        self.screen = screen
        self.logs = screen.logs
        # In the menus (a game cuts everything, see game)
        self.menus = False
        self.closed = False
        # What was chosen, the musics of the theme (see read)
        self.wanted = ('none', ())
        # The music played, those which could not be
        self.track = None
        self.unreadable = set()
        # The sound of the video : (video, length), its sound, its channel, how long it was played (seconds),
        # the clock and the music at the last look (see follow), the video seen for the last time
        self.video = None
        self.sound = None
        self.channel = None
        self.played = self.seen = self.looked = 0
        self.position = -1
        self.silent = set()
        # What is heard (cbganim.turn) of the videos whose still picture only is shown
        self.lengths = {}
        # The volume being tried in Paramétrage du jeu : (volume, until when)
        self.trial = None
        self.thread = None
        self.lock = threading.RLock()

    # ----- Called by the menus -----

    def read(self):
        ''' A screen of the menus shown, the theme or its music changed : what must be heard '''
        try:
            origin, files = musics(self.screen)
            wanted = (choice(self.screen, origin), tuple(files))
        except Exception as error:    # pylint: disable=broad-except
            self.logs.warning(f"Music of the menus : not read ({error})")
            wanted = ('none', ())
        if wanted != self.wanted:
            self.wanted = wanted
            self.unreadable.clear()
        self.menus = not self.closed
        if self.menus and self.thread is None and wanted[0] != 'none':
            self.thread = threading.Thread(target=self.run, daemon=True)
            self.thread.start()

    def game(self, playing):
        ''' A game starts : silence, until a screen of the menus is shown again '''
        if playing:
            self.menus = False

    def close(self):
        ''' The game is left '''
        self.closed, self.menus = True, False

    def try_volume(self, volume):
        ''' The volume chosen heard on what is played ; False : nothing is '''
        if self.track is None and self.channel is None:
            return False
        self.trial = (int(volume) / 100, time.monotonic() + 4)
        return True

    # ----- The thread -----

    def run(self):
        while True:
            pause = 0.1
            try:
                pause = self.step()
            except Exception as error:    # pylint: disable=broad-except
                self.logs.warning(f"Music of the menus : {error}")
                pause = 2
            time.sleep(pause)

    def volume(self):
        if self.trial and time.monotonic() > self.trial[1]:
            self.trial = None
        share = self.trial[0] if self.trial else self.screen.sound_share(NAME)
        return max(0, min(100, int(self.screen.sound_volume))) / 100 * share

    def step(self):
        ''' What must be heard put in place ; how long to wait before the next look (seconds) '''
        screen = self.screen
        kind, files = self.wanted
        if screen.hidden or screen.audio_deferred:
            # (the intro video is played : see Screen.play_sound)
            return 0.3
        volume = self.volume() if self.menus else 0
        if volume and kind in ('theme', 'both') and files:
            self.play_music(files, volume)
        else:
            self.play_music((silence(),) if self.channel is not None else (), 0)
        return self.play_video(volume if kind in ('video', 'both') else 0)

    def play_music(self, files, volume):
        ''' One of these musics played, the next one once it is over ; () : none '''
        player = getattr(self.screen, 'music', None)
        with player.lock if player is not None else self.lock:
            if player is not None and player.playing:
                # The Lecteur MP3 has taken the place
                self.track = None
                return
            busy = bool(pygame.mixer.get_init()) and pygame.mixer.music.get_busy()
            if self.track is not None and self.track not in files:
                if busy:
                    # (a game waits for nothing : cut by the mixer while it starts)
                    pygame.mixer.music.fadeout(FADE)
                self.logs.debug("Music of the menus : cut")
                self.track = None
                return
            files = [path for path in files if path not in self.unreadable]
            if not files:
                return
            if self.track is not None and busy:
                pygame.mixer.music.set_volume(volume)
                return
            if self.track is None and (busy or (pygame.mixer.get_init() and self.others())):
                # The one before fades, or the end of a game is still heard (its winner)
                return
            path = files[0] if len(files) == 1 else self.screen.file_class.draw_sound(os.path.dirname(files[0]), files)
            try:
                if not pygame.mixer.get_init():
                    pygame.mixer.init()
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(volume)
                pygame.mixer.music.play(-1 if len(files) == 1 else 0, 0.0, FADE)
                self.track = path
                self.logs.debug(f"Music of the menus : {path}")
            except (pygame.error, OSError) as error:
                self.unreadable.add(path)
                self.track = None
                self.logs.warning(f"Music of the menus : {path} not read ({error})")

    def others(self):
        ''' A sound of the game is heard (not the one of the video) '''
        channels = [pygame.mixer.Channel(number) for number in range(pygame.mixer.get_num_channels())]
        return any(channel.get_busy() and (self.sound is None or channel.get_sound() is not self.sound) for channel in channels)

    def shown_video(self):
        '''
        The video seen behind the menus, the length of its turn (seconds) and whether its end is melted into
        its beginning, its pictures ready ; None : no video. Its still picture (a Raspberry too small) : its sound all the same
        '''
        animated = self.screen.bganim
        source, frames, rate = animated.source, animated.frames, animated.rate
        if not source or animated.depth == 0:
            return None
        if frames and rate > 0 and animated.mode == 'layer' and animated.use_frames:
            return source, len(frames) / rate, animated.joined
        if rate <= 0 and animated.mode == 'still':
            if source not in self.lengths:
                length = cbganim.duration(source)
                self.lengths[source] = cbganim.turn(length) if length else (0, False)
            return (source, *self.lengths[source])
        return None

    def silence_video(self):
        if self.channel is not None:
            self.channel.fadeout(FADE)
            self.logs.debug("Music of the menus : sound of the video cut")
        self.video = self.sound = self.channel = None

    def play_video(self, volume):
        ''' The sound of the video seen, on its pictures ; how long to wait '''
        now = time.monotonic()
        if not volume:
            self.silence_video()
            return 0.1
        shown = self.shown_video()
        if shown is None:
            if self.video is not None and now - self.seen > UNSEEN:
                self.silence_video()
            return 0.1
        self.seen = now
        if shown != self.video:
            self.silence_video()
            if shown[0] in self.silent or shown[1] <= 0 or self.others():
                return 0.1
            path = video_sound(*shown)
            if path is None:
                self.silent.add(shown[0])
                self.logs.info(f"Music of the menus : no sound in {shown[0]}")
                return 0.1
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.sound = pygame.mixer.Sound(path)
            self.video = shown
            self.logs.info(f"Music of the menus : sound of {shown[0]} ({shown[1]:.1f} s)")
            if self.shown_video() != shown or not self.menus:
                # (changed while it was read)
                return 0
            return self.begin(volume)
        self.sound.set_volume(volume)
        if self.channel is None or self.channel.get_sound() is not self.sound or not self.channel.get_busy():
            # Every sound cut by the game (Screen.stop_sounds, a volume tried)
            return 0.1 if self.others() else self.begin(volume)
        self.follow()
        return 0.1

    def follow(self):
        '''
        The pictures put where the sound is : what the mixer played since the last look (the clock while the
        music has just changed)
        '''
        now, position = time.monotonic(), pygame.mixer.music.get_pos()
        elapsed = now - self.looked
        if 0 <= self.position <= position and position - self.position < 1000 * elapsed + 500:
            elapsed = (position - self.position) / 1000
        self.looked, self.position = now, position
        self.played += elapsed
        animated = self.screen.bganim
        if not animated.frames:
            return
        late = time.time() - self.played + LATENCY - animated.started
        # (little by little : get_pos trembles ; at once if the clock was put right by the network)
        animated.started += late if abs(late) > 0.5 else late / 5

    def begin(self, volume):
        ''' The sound and the video from their beginning, together '''
        animated = self.screen.bganim
        self.sound.set_volume(volume)
        channel = pygame.mixer.find_channel()
        if channel is None:
            return 0.1
        channel.play(self.sound, loops=-1)
        self.played, self.looked, self.position = 0, time.monotonic(), pygame.mixer.music.get_pos()
        if animated.frames:
            animated.started = time.time() + LATENCY
        self.channel = channel
        self.logs.debug(f"Music of the menus : sound and video from their beginning at {time.time() + LATENCY:.3f}")
        return 0.1


# ----- Modifier les écrans > Musique des menus -----

def state_text(screen):
    ''' The line of Modifier les écrans : what is heard with this theme, in a few letters '''
    origin, files = musics(screen)
    chosen = choice(screen, origin)
    if chosen in ('theme', 'both') and not files:
        # (its musics taken away since)
        chosen = 'none' if chosen == 'theme' else 'video'
    return screen.lang.translate('menu-music-none' if chosen == 'none' else f'menu-music-short-{chosen}').replace('{n}', str(len(files)))


def label(screen, chosen, origin, count):
    translate = screen.lang.translate
    text = translate(f'menu-music-{chosen}')
    if chosen in ('theme', 'both'):
        text = translate('menu-music-borne' if origin == 'borne' else 'menu-music-theme')
        if chosen == 'both':
            text += ' + ' + translate('menu-music-videos')
    return text.replace('{n}', str(count))


def put_in_theme(screen, source):
    '''
    A music, or those of a folder, copied in the theme (sounds/menu_music) in place of those it had, kept
    aside (~/.raspydarts/backups/musique-des-menus/<theme>, the last ones). None : done, else the text of
    what went wrong
    '''
    folder = theme_sounds(screen)
    files = [source] if os.path.isfile(source) else sorted(
        entry.path for entry in os.scandir(source)
        if entry.is_file() and not entry.name.startswith('.') and entry.name.lower().endswith(cfiles.SOUNDS))
    if not files:
        return 'menu-music-no-file'
    if folder is None:
        return 'editor-not-saved'
    target = os.path.join(folder, NAME)
    if os.path.isdir(source) and os.path.realpath(source) == os.path.realpath(target):
        return None
    temporary = f'{target}.tmp'
    try:
        shutil.rmtree(temporary, ignore_errors=True)
        os.makedirs(temporary)
        if sum(os.path.getsize(path) for path in files) + ROOM > shutil.disk_usage(temporary).free:
            shutil.rmtree(temporary, ignore_errors=True)
            return 'menu-music-no-room'
        for path in files:
            shutil.copyfile(path, os.path.join(temporary, os.path.basename(path)))
        before = [path for path in [target] + [target + kind for kind in cfiles.SOUNDS] if os.path.exists(path)]
        if before:
            aside = os.path.join(cpaths.user_dir(), 'backups', 'musique-des-menus', os.path.basename(os.path.dirname(folder)))
            shutil.rmtree(aside, ignore_errors=True)
            os.makedirs(aside)
            for path in before:
                shutil.move(path, aside)
        os.replace(temporary, target)
        screen.logs.info(f"Music of the menus : {len(files)} files of {source} copied in {target}")
        return None
    except OSError as error:
        shutil.rmtree(temporary, ignore_errors=True)
        screen.logs.error(f"Music of the menus : {source} not copied ({error})")
        return 'editor-import-failed'


def set_choice(screen, chosen):
    ''' Written in the menus of the theme, heard at once '''
    from include import cmenueditor    # pylint: disable=import-outside-toplevel

    def change(content):
        if not isinstance(content.get('defaults'), dict):
            content['defaults'] = {}
        content['defaults']['music'] = chosen
    if cmenueditor.write_theme_menus(screen, change):
        screen.menu_music.read()


def video_with_sound(screen):
    '''
    The videos behind the menus of this theme : None : none, False : without sound, True : one has a sound
    '''
    menus = screen.menus().data
    blocks = [menus.get('defaults')] + list((menus.get('menus') or {}).values())
    videos = set()
    for block in blocks:
        background = block.get('background') if isinstance(block, dict) else None
        animated = background.get('animated') if isinstance(background, dict) else None
        if isinstance(animated, dict) and animated.get('type') == 'video':
            path = cbganim.video_file(screen, animated.get('video'))
            if path and os.path.isfile(path):
                videos.add(path)
    return any(has_sound(path) for path in sorted(videos)) if videos else None


def menu(screen, keys):    # pylint: disable=unused-argument
    '''
    Nothing, the musics of the theme (or of the borne), the sound of the videos, both, or other musics : a
    file or a folder chosen, copied in the theme
    '''
    translate = screen.lang.translate
    origin, files = musics(screen)
    now = choice(screen, origin)
    values = [[name, label(screen, name, origin, len(files))] for name in CHOICES
              if files or name in ('none', 'video')]
    values += [['choose', translate('menu-music-choose')], ['escape', translate('back')]]
    chosen = screen.dropdown(screen.res['x'] * 5 / 16, 3 * screen.res_y_16, values, navigate=now, width=6 * screen.res_x_16)
    if chosen in (None, 'escape'):
        return
    if chosen == 'choose':
        source = cexplorer.explore(screen, translate('menu-music-choose'), None, kinds=cfiles.SOUNDS, pick_folder=True)
        if not source or not os.path.exists(str(source)):
            return
        screen.message([translate('menu-music-copying')], 0, None, 'middle', 'big')
        wrong = put_in_theme(screen, str(source))
        if wrong:
            screen.message([translate(wrong)], 3000, 'menu-ko', 'middle', 'big')
            return
        chosen = 'both' if now in ('video', 'both') else 'theme'
    elif chosen in ('video', 'both'):
        found = video_with_sound(screen)
        if not found:
            screen.message([translate('menu-music-no-video' if found is None else 'menu-music-video-silent')], 3500, None, 'middle', 'big')
    set_choice(screen, chosen)
