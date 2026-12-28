#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Class used to play videos
"""

from math import log as math_log
import io
import shutil
import subprocess as subp
import threading
import time

import pygame

# Players by order of preference : omxplayer on a Raspberry Pi 3 / 4 (the layer of its firmware,
# above everything) ; mpv elsewhere (a PC, a Pi 5) : over the game without taking its keyboard ;
# VLC at last (a window which takes the keyboard during the videos)
PLAYERS = ('omxplayer', 'mpv', 'cvlc')

# Options of mpv known by the one installed (read once : an unknown option stops mpv at once)
MPV_OPTIONS = []


def mpv_has(option):
    '''
    The mpv installed knows this option (focus-on : from mpv 0.38)
    '''
    if not MPV_OPTIONS:
        try:
            MPV_OPTIONS.append(subp.run(['mpv', '--list-options'], capture_output=True, text=True,
                                        timeout=10, check=False).stdout)
        except (OSError, subp.TimeoutExpired):
            MPV_OPTIONS.append('')
    return f'--{option} ' in MPV_OPTIONS[0]


def game_on_x11():
    '''
    The window of the game is shown by X11 (pygame's choice by default, also in a Wayland
    session through XWayland)
    '''
    try:
        import pygame    # pylint: disable=import-outside-toplevel
        return pygame.display.get_init() and pygame.display.get_driver() == 'x11'
    except Exception:    # pylint: disable=broad-except
        return False


def give_back_keyboard():
    '''
    An mpv without --focus-on took the keyboard when its window opened : given back to the window
    of the game (the video stays above, --ontop). X11 (and XWayland) only, by xdotool
    '''
    try:
        import pygame    # pylint: disable=import-outside-toplevel
        window = pygame.display.get_wm_info().get('window')
    except Exception:    # pylint: disable=broad-except
        return
    if not window or shutil.which('xdotool') is None:
        return

    def again():
        # Its window opens 0.2 to 0.5 s after it starts
        # Asked to the window manager (windowactivate) : it may refuse a focus set directly. The
        # game is a window without border, not a full screen one (Screen.fullscreen_mode) : the
        # video stays above it
        for delay in (0.3, 0.4, 0.6):
            time.sleep(delay)
            subp.run(['xdotool', 'windowactivate', str(window)], stdout=subp.DEVNULL, stderr=subp.DEVNULL,
                     check=False, timeout=5)
    threading.Thread(target=again, daemon=True).start()

FOUND_PLAYER = []

def find_player():
    """
    Return the first video player installed, None if there is none
    """
    if len(FOUND_PLAYER) == 0:
        FOUND_PLAYER.append(None)
        for player in PLAYERS:
            if shutil.which(player) is not None:
                FOUND_PLAYER[0] = player
                break
    return FOUND_PLAYER[0]

# Videos launched by the game (animations) : the photos and clips of the webcam are
# shown once they are over (see ccamera.show_in_turn)
PLAYING = []

def playing():
    '''
    Is a video of the game being played ?
    '''
    PLAYING[:] = [process for process in PLAYING if process.poll() is None]
    return bool(PLAYING)

# The orientation of the screen turned by the graphic server (include/corientation.py), read once
# (a change restarts the Raspberry)
TURN = []

def turn():
    ''' 0, 90, 180 or 270 : the picture turned by the graphic server '''
    if not TURN:
        try:
            from include import corientation    # pylint: disable=import-outside-toplevel
            TURN.append(corientation.xorg())
        except Exception:    # pylint: disable=broad-except
            TURN.append(0)
    return TURN[0]

def omxplayer_turned(window):
    '''
    omxplayer on a screen turned by the graphic server : it draws on a layer of the firmware, which
    is not turned. The video turned as the picture (--orientation), its window (x, y, width,
    height on the screen as seen) placed on the screen not turned. (arguments, window)
    '''
    rotation = turn()
    if not rotation:
        return [], window
    arguments = ['--orientation', f'{rotation}']
    if window is None:
        return arguments, None
    surface = pygame.display.get_surface()
    if surface is None:
        return arguments, None
    seen_width, seen_height = surface.get_size()
    pos_x, pos_y, width, height = window
    if rotation == 90:
        window = (seen_height - pos_y - height, pos_x, height, width)
    elif rotation == 270:
        window = (pos_y, seen_width - pos_x - width, height, width)
    else:
        window = (seen_width - pos_x - width, seen_height - pos_y - height, width, height)
    return arguments, window

def player_command(player, video, volume=None, window=None):
    """
    Build the command line used to play a video
    volume : in millibels (0 = original volume, -6000 = muted)
    window : (x, y, width, height) to play in a part of the screen, else fullscreen
    """
    if player == 'omxplayer':
        arguments, window = omxplayer_turned(window)
        # --no-osd : else � Pause 00:00/00:00 � written on the video while it is held (pause_player)
        command = ['omxplayer', '--no-osd'] + arguments
        if volume is not None:
            command += ['--vol', f'{volume}']
        if window is not None:
            pos_x, pos_y, width, height = window
            command += ['--win', f'{pos_x},{pos_y},{pos_x + width},{pos_y + height}', '--aspect-mode', 'letterbox']
        return command + ['-o', 'alsa', f'{video}']

    if player == 'mpv':
        # Over the game, without border nor text, the keys left to the game ; the volume in dB
        # (millibels / 100) on the sound of the file
        command = ['mpv', '--ontop', '--border=no', '--no-osc', '--osd-level=0', '--no-terminal',
                   '--no-input-default-bindings', '--input-vo-keyboard=no', '--keep-open=no']
        if mpv_has('focus-on'):
            command.append('--focus-on=never')
        if game_on_x11():
            # Shown as the game (X11, XWayland in a Wayland session) : else mpv opens a window of
            # Wayland, where staying above (--ontop) and the keyboard given back are not applied.
            # The software output (x11) if the graphic acceleration fails
            command += ['--gpu-context=x11egl', '--vo=gpu,x11']
        if volume is not None:
            command.append(f'--af=lavfi=[volume={volume / 100:.2f}dB]')
        if window is not None:
            pos_x, pos_y, width, height = window
            command.append(f'--geometry={width}x{height}+{pos_x}+{pos_y}')
        else:
            command.append('--fs')
        return command + [f'{video}']

    command = ['cvlc', '--play-and-exit', '--no-video-title-show', '--no-osd']
    if volume is not None:
        command += [f'--gain={min(10 ** (volume / 2000), 8):.3f}']
    if window is not None:
        pos_x, pos_y, width, height = window
        command += ['--no-fullscreen', '--no-embedded-video', '--no-video-deco', '--video-on-top',
                    f'--video-x={pos_x}', f'--video-y={pos_y}', f'--width={width}', f'--height={height}']
    else:
        command += ['--fullscreen']
    return command + [f'{video}']

# Duration of the videos (seconds, None : unknown), read once by file
DURATIONS = {}

def video_duration(video):
    '''
    The duration of a video in seconds (ffprobe), None if it cannot be read
    '''
    if video not in DURATIONS:
        duration = None
        if shutil.which('ffprobe'):
            try:
                out = subp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{video}'],
                               capture_output=True, text=True, timeout=10, stdin=subp.DEVNULL).stdout
                duration = float(out.strip())
            except (OSError, ValueError, subp.SubprocessError):
                duration = None
        DURATIONS[video] = duration
    return DURATIONS[video]

def stop_at_end(process, video, logs):
    '''
    omxplayer does not always stop at the end of a video : on some short ones (gooseAdv of the Game
    of Goose, 0.75 s) it waits for ever, keeping its memory of the graphic card (23 MB each : five
    of them, the LED of the target could not start any more). Stopped 3 s after the end of the video.
    Run in a thread (ffprobe takes time on a Raspberry Pi 3)
    '''
    duration = video_duration(video)
    if duration is None:
        return
    try:
        process.wait(timeout=duration + 3)
    except subp.TimeoutExpired:
        logs.debug(f"Video {video} still played {duration + 3:.1f} s after its start : stopped")
        try:
            stop_player('omxplayer', process)
        except (OSError, ValueError) as error:
            logs.debug(f"Video not stopped : {error}")

def stop_player(player, process):
    """
    Stop a video launched without waiting for its end
    """
    if process is None or not hasattr(process, 'poll') or process.poll() is not None:
        return
    if player == 'omxplayer':
        # omxplayer is a script which launch omxplayer.bin : only the 'q' key stops both (its pipe in
        # text when its lines are read, see play_until_shown : a byte refused there, the video went on)
        process.stdin.write('q' if isinstance(process.stdin, io.TextIOBase) else b'q')
        process.stdin.flush()
        process.stdin.close()
    elif player == 'mpv':
        # mpv closes at once when asked
        process.terminate()
    else:
        # vlc needs more than 2 seconds to close when asked politely
        process.kill()


def pause_player(player, process):
    '''
    A video launched without waiting for its end held on its picture, its sound cut (omxplayer, its
    « p » key) : the screen drawn under it, then stop_player ; False : not done
    '''
    if player != 'omxplayer' or not hasattr(process, 'poll') or process.poll() is not None:
        return False
    try:
        process.stdin.write('p' if isinstance(process.stdin, io.TextIOBase) else b'p')
        process.stdin.flush()
    except (OSError, ValueError, AttributeError):
        return False
    return True


class Videos():
    """
    Module used to play videos
    """

    def __init__(self, logs, c_file, level=0, volume=70, multiplier=1):
        self.logs = logs
        self.level = int(level)
        self.volume = volume
        self.file = c_file
        self.multiplier = multiplier
        # The share of the videos of the game (family of sounds videos, include/csounds.py), 0 to 1
        self.share = 1.0
        self.base_volume = 0
        self.set_volume(volume)
        self.played_video = None
        self.player = find_player()
        if self.player is None:
            self.logs.warning(f"No video player found ({' or '.join(PLAYERS)}) : videos are disabled")
        else:
            self.logs.debug(f"Video player is {self.player}")

    def set_level(self, level):
        """
        Set video level
        """
        self.logs.debug(f"Set video level to {level}")
        self.level = int(level)

    def set_volume(self, volume, share=None):
        """
        Set volume : the volume of the game (0 to 100), then share (0 to 1 : the family of sounds of the
        videos, Paramétrage du jeu > Son ; None : kept). In millibels : 0 is the full volume, -6000 muted.
        base_volume : without the share (the video of the start of a game has a family of its own)
        """
        if share is not None:
            self.share = max(0.0, min(1.0, float(share)))
        log = int(4000 - math_log(max(int(volume / 3 * self.multiplier), 1), 10) * 2000)
        self.base_volume = -log if int(volume) > 0 else -6000
        self.volume = max(-6000, self.base_volume + round(2000 * math_log(self.share, 10))) if self.share > 0 else -6000
        self.logs.debug(f"Set volume to {self.volume} (videos at {round(self.share * 100)} %)")

    def play_video(self, video, wait=False, until_shown=0):
        """
        Play video ; until_shown : seconds at most to wait for its first picture (omxplayer : its
        layer set, « PortSettingsChanged »), the screen under it drawn after (the intro of a game :
        its screen was seen half a second before the video)
        """
        if video is None or self.player is None:
            return False

        self.logs.debug(f"Play {video} wait={wait}")
        command = player_command(self.player, video, self.volume)
        if until_shown and not wait and self.player == 'omxplayer' and shutil.which('stdbuf'):
            return self.play_until_shown(video, ['stdbuf', '-oL'] + command, until_shown)

        self.logs.debug(f"{' '.join(command)}")
        if wait:
            with subp.Popen(command, stdout=subp.DEVNULL, stderr=subp.DEVNULL) as process :
                PLAYING.append(process)
                process.wait()
                return True
        else:
            # The one launched before stopped first (as play_show and play_event) : the games which
            # call play_video at each dart piled players up (omxplayer keeps its memory of the
            # graphic card while it plays : five of them, the LED of the target could not start)
            if self.played_video is not None:
                try:
                    stop_player(self.player, self.played_video)
                except Exception as error:    # pylint: disable=broad-except
                    self.logs.debug(f"Video not stopped : {error}")
            process = subp.Popen(command, stdin=subp.PIPE, stdout=subp.DEVNULL, stderr=subp.DEVNULL)
            self.played_video = process
            PLAYING.append(process)
            if self.player == 'omxplayer':
                threading.Thread(target=stop_at_end, args=(process, video, self.logs), daemon=True).start()
            if self.player == 'mpv' and not mpv_has('focus-on'):
                give_back_keyboard()
            return process

    def play_until_shown(self, video, command, longest):
        '''
        omxplayer launched, its lines read (stdbuf : else they come at its end) until its picture is
        set, longest seconds at most ; its lines read to its end after (its pipe never full)
        '''
        if self.played_video is not None:
            try:
                stop_player(self.player, self.played_video)
            except Exception as error:    # pylint: disable=broad-except
                self.logs.debug(f"Video not stopped : {error}")
        started = time.monotonic()
        process = subp.Popen(command, stdin=subp.PIPE, stdout=subp.PIPE, stderr=subp.DEVNULL, text=True, errors='replace')
        self.played_video = process
        PLAYING.append(process)
        shown = threading.Event()

        def read():
            for line in process.stdout:
                if 'PortSettingsChanged' in line:
                    shown.set()
            shown.set()
        threading.Thread(target=read, daemon=True).start()
        threading.Thread(target=stop_at_end, args=(process, video, self.logs), daemon=True).start()
        seen = shown.wait(longest)
        self.logs.debug(f"Video shown after {time.monotonic() - started:.2f} s" if seen else f"Video not shown after {longest} s")
        return process

    ################################################################
    ### Methode pour lire un plusieurs videos
    ################################################################
    def play_videos(self, videos):
        """
        Play a list of videos
        """

        self.play_video(videos.join(' '))

    ################################################################
    ### Methode pour lire les videos standard et speciales
    ################################################################
    def play_show(self, darts, hit, play_special=False):
        """
        Identify the special move, find the video and play it
        """
        if self.level < 1:
            return None
        if self.played_video is not None:
            try:
                stop_player(self.player, self.played_video)
                self.played_video = None
            except Exception as error:
                print(f"exception is {error}")            
        video = None
        # Special moves need the three darts of the round (some games give less)
        if len(darts) >= 3 and 'X' not in darts and None not in darts:
            video = self.special_move(darts[0], darts[1], darts[2], play_special)
            if video is not None:
                self.played_video = self.play_video(self.file.get_full_filename(video, 'videos'), wait=False)
                return self.played_video

        if video is None:   # and hit in ('SB', 'DB'):
            video = self.file.get_full_filename(file_name=hit, file_type='videos')

        if video is None and hit in ('SB', 'DB', 'T20', 'T19', 'T18', 'T17'):
            video = self.file.get_full_filename(file_name='big_score', file_type='videos')

        if video is not None:
            self.played_video = self.play_video(video, wait=False)
            return self.played_video

        return None

    def play_event(self, name, wait=False):
        """
        The video of a moment of the game (WINNER : the winner of the game, MISS : a dart missed),
        found as the ones of the darts (DB, SB...) : a folder videos/<name> of the theme, of the
        user or of the game (a video chosen at random in it), or a file videos/<name>.<ext>.
        The one being played stopped first. None : no video (or the videos are off)
        """
        if self.level < 1 or self.player is None:
            return None
        video = self.file.get_full_filename(file_name=name, file_type='videos')
        if video is None:
            return None
        if self.played_video is not None:
            try:
                stop_player(self.player, self.played_video)
            except Exception as error:    # pylint: disable=broad-except
                self.logs.debug(f"Video not stopped : {error}")
            self.played_video = None
        if wait:
            self.play_video(video, wait=True)
            return True
        self.played_video = self.play_video(video, wait=False)
        return self.played_video

    def dart_value(self, dart, mult=False):
        """
        Extract number from dart stroke
        """
        if dart == 'SB':
            return 25

        if dart == 'DB':
            return 50

        multiplier = 1
        if mult:
            if dart[0] == 'D':
                multiplier = 2
            elif dart[0] == 'T':
                multiplier = 3

        return int(dart[1::]) * multiplier

    def special_move(self, dart1, dart2, dart3, play_special):
        """
        Is ther any special video according to special move ?
        """
        special_move = None
        darts = [dart1.upper(), dart2.upper(), dart3.upper()]
        try:
            sorted_darts = darts
            sorted_darts.sort(key=self.dart_value)
        except: # pylint: disable=bare-except
            sorted_darts = []

        somme = 0
        for dart in darts:
            if dart == 'SB':
                somme += 25
            elif dart == 'DB':
                somme += 50
            elif dart is not None and dart[0] in ['S', 'D', 'T']:
                somme += self.dart_value(dart, True)

        self.logs.debug(f"Search for move ({play_special}/{self.level}) : {sorted_darts}")

        if all(x == 'T20' for x in darts):
            special_move = 'MAXIMUM_TON_80'

        elif play_special and self.level == 2:

            # DEVIL = S6 - S6 - S6
            if all(x == 'S6' for x in darts):
                special_move = 'DEVIL'

            # TRIPLE DEVIL = T6 - T6 - T6
            elif all(x == 'T6' for x in darts):
                special_move = 'DEVIL_TRIPLE'

            # BREAKFAST (CHIPS/CLASSIC) = S5 - S20 - S1 (peu importe l'ordre)
            elif sorted_darts == ['S1', 'S5', 'S20']:
                special_move = 'BREAKFAST'

            # CHAMPAGNE BREAKFAST (GRAND SLAM) = T5 - T1 - T20 (peu importe l'ordre)
            elif sorted_darts == ['T1', 'T5', 'T20']:
                special_move = 'CHAMPAGNE_BREAKFAST'

            # ROUND OF TERMS = T1 - T1 - T1
            elif all(x == 'T1' for x in darts):
                special_move = 'ROUND_OF_TERMS'

            # BAG (BUCKET) OF NAIL = S1 - S1- S1
            elif all(x == 'S1' for x in darts):
                special_move = 'BUCKET_OF_NAIL'

            # NOT OLD = S5 - S20 - S12 (peu importe l'ordre)
            elif sorted_darts == ['S5', 'S12', 'S20']:
                special_move = 'NOT_OLD'

        if special_move is not None:
            return special_move

        # WHITE HORSE = three triples, three numbers (as its trophy, include/ctrophies.py)
        if all(x[0:1] == 'T' for x in darts) and len({x[1:] for x in darts}) == 3:
            special_move = 'WHITE_HORSE'

        # BLACK HAT = DB - DB - DB
        elif all(x == 'DB' for x in darts):
            special_move = 'BLACK_HAT_THREE_IN_THE_BLACK'

        # RED HAT = SB - SB - SB
        elif all(x == 'SB' for x in darts):
            special_move = 'RED_HAT'

        # HAT TRICK = SB - DB - SB (3 bulls peu importe lesquelles)
        elif dart1 in ['SB', 'DB'] and dart2 in ['SB', 'DB'] and dart3 in ['SB', 'DB']:
            special_move = 'HAT_TRICK'

        # THREE IN A BED = 3 fois le meme segment
        elif all(x == dart1 for x in darts):
            special_move = 'THREE_IN_A_BED'

        # LOW TON = tot >= 100 & <= 150
        elif 99 < somme < 151:
            special_move = 'LOW_TON'

        # HIGH TON = tot >= 151 & <= 179
        elif 150 < somme < 180:
            special_move = 'HIGH_TON'

        # BAIL OUT = La 3eme flechette marque un triple eleve
        elif dart3 in ['T20', 'T19', 'T18', 'T17'] and play_special and self.level == 2:
            special_move = 'BAIL_OUT'

        return special_move
