"""
The last picture of the video of the start of a game (videos/intros/intro_<game>), put in the window of the
game under the video (omxplayer, on its layer above the screen) : at the end of the video, its last
picture stays until the screen of the game is drawn. The screen of the options was seen again there
(the window under the video still showed it : the board is drawn once the video is over, 0.1 to 0.4 s
on a Pi 3).

Made by ffmpeg in the size of the window (whole, centred, black around, as omxplayer shows it), kept in
~/.raspydarts/cache/intro-jeux : for all the videos of the theme once the main menu is shown, in the
background, at the lowest priority (2.7 s a video on a Pi 3), one after the other ; a video without it
(just added) : made after it is played, for the next time.

omxplayer fits the video to the aspect the HDMI link gives for the screen, not to its pixels : on a
screen of 1024 x 600 given as 15/9, a video of 1920 x 1080 is 562 lines high, not 576. The picture made
the same (pixel_aspect), else it seems to grow at the end of the video.
"""

import glob
import hashlib
import os
import subprocess
import sys
import threading

from include import cpaths

DIR_NAME = os.path.join('cache', 'intro-jeux')
EXTENSIONS = ('mkv', 'mp4')
# Pictures kept at most (the oldest left out : older videos, other themes, other sizes)
KEPT = 400
# The width of a pixel for its height the pictures kept were made with : another screen, they are made again
ASPECT_FILE = 'pixels.txt'
# The aspects of the HDMI link (HDMI_ASPECT_T of the firmware) ; unknown : 16/9, as omxplayer takes it
ASPECTS = {1: 4 / 3, 2: 14 / 9, 3: 16 / 9, 4: 5 / 4, 5: 16 / 10, 6: 15 / 9, 7: 64 / 27, 8: 256 / 135}
# Asked to the firmware (vc_tv_get_display_state) in its own process : the width and the height of the
# HDMI mode, its aspect (after the repetition of the pixels, 16 bits each)
ASK_ASPECT = """
import ctypes
lib = ctypes.CDLL('/opt/vc/lib/libbcm_host.so')
lib.bcm_host_init()
state = (ctypes.c_uint32 * 64)()
if lib.vc_tv_get_display_state(state) == 0:
    print(state[2], state[3], state[7] >> 16)
"""


def pictures_dir():
    return os.path.join(cpaths.user_dir(), DIR_NAME)


def picture_of(video, size):
    '''
    The picture of the end of this video in this size (its path : another one when the video changes)
    '''
    try:
        stamp = int(os.path.getmtime(video))
    except OSError:
        stamp = 0
    key = hashlib.md5(f"{video} {stamp} {size[0]}x{size[1]}".encode('utf-8')).hexdigest()[:16]
    return os.path.join(pictures_dir(), f"{key}.jpg")


def pixel_aspect(size):
    '''
    The width of a pixel of the screen for its height, as omxplayer takes it (the aspect of the HDMI
    link for the size of its mode) ; 1 : a screen turned (not measured) ; None : not known
    '''
    try:
        told = subprocess.run([sys.executable, '-c', ASK_ASPECT], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=10, check=False).stdout.split()
        width, height, aspect = (int(value) for value in told[-3:])
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    if not width or not height:
        return None
    if size is not None and (width, height) != tuple(size):
        return 1.0
    return round(ASPECTS.get(aspect, 16 / 9) * height / width, 4)


def check_aspect(size):
    '''
    pixel_aspect of the screen ; the pictures made for other pixels (another screen) removed
    '''
    pixel = pixel_aspect(size)
    path = os.path.join(pictures_dir(), ASPECT_FILE)
    try:
        with open(path, encoding='utf-8') as file:
            kept = file.read().strip()
    except OSError:
        kept = ''
    if pixel is None:
        # The screen not known now : the pictures kept as they are
        try:
            return float(kept)
        except ValueError:
            return 1.0
    if kept != str(pixel):
        try:
            os.makedirs(pictures_dir(), exist_ok=True)
            for picture in glob.glob(os.path.join(pictures_dir(), '*.jpg')):
                os.remove(picture)
            with open(path, 'w', encoding='utf-8') as file:
                file.write(f"{pixel}\n")
        except OSError:
            pass
    return pixel


def intro_videos(file_class):
    '''
    The videos of the start of the games, as they are found (cfiles.search_full_filename) : a folder of
    videos (one at random each time) before a video alone ; the theme, then the personal folder, then
    the folder of the game. A video of the theme of size 0 : none wanted for this game
    '''
    sub_dir = file_class.config.dirs['videos'][0]
    places = (f"{file_class.theme_dir}/{sub_dir}/intros", f"{file_class.config.user_dir}/{sub_dir}/intros",
              f"{file_class.config.root_dir}/{sub_dir}/intros")
    names = set()
    for place in places:
        if os.path.isdir(place):
            names.update(os.path.splitext(name)[0] for name in os.listdir(place))
    found = []
    for name in sorted(names):
        if any(os.path.isfile(f"{places[0]}/{name}.{extension}") and os.path.getsize(f"{places[0]}/{name}.{extension}") == 0
               for extension in EXTENSIONS):
            continue
        folder = next((f"{place}/{name}" for place in places if os.path.isdir(f"{place}/{name}")
                       and os.listdir(f"{place}/{name}")), None)
        if folder is not None:
            found += sorted(path for path in glob.glob(f"{folder}/*") if path.lower().endswith(EXTENSIONS))
            continue
        alone = next((f"{place}/{name}.{extension}" for place in places for extension in EXTENSIONS
                      if os.path.isfile(f"{place}/{name}.{extension}") and os.path.getsize(f"{place}/{name}.{extension}") > 0), None)
        if alone is not None:
            found.append(alone)
    return found


def make(video, size, pixel=1.0):
    '''
    The last picture of the video in this size (ffmpeg, lowest priority, one thread), its pixels as
    omxplayer takes them (pixel_aspect) ; True : made
    '''
    picture = picture_of(video, size)
    width, height = size
    temporary = f"{picture}.tmp.jpg"
    try:
        os.makedirs(os.path.dirname(picture), exist_ok=True)
        done = subprocess.run(
            ['nice', '-n', '19', 'ffmpeg', '-v', 'error', '-y', '-threads', '1', '-sseof', '-0.1', '-i', video, '-an',
             '-update', '1', '-vf', f"format=rgb24,scale='min({width},{height}*dar/{pixel})':'min({height},{width}/dar*{pixel})',"
                                    f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2", '-q:v', '3', temporary],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120, check=False)
        if done.returncode == 0 and os.path.getsize(temporary) > 0:
            os.replace(temporary, picture)
            return True
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        os.remove(temporary)
    except OSError:
        pass
    return False


def forget_oldest():
    try:
        pictures = sorted(glob.glob(os.path.join(pictures_dir(), '*.jpg')), key=os.path.getmtime)
        for picture in pictures[:-KEPT]:
            os.remove(picture)
    except OSError:
        pass


class Preparer:
    '''
    The pictures made one after the other, in a thread : those missing of the videos given
    '''

    def __init__(self, logs):
        self.logs = logs
        self.thread = None
        self.lock = threading.Lock()
        self.waiting = []
        # The pixels of the screen (pixel_aspect), asked once
        self.pixel = None

    def add(self, videos, size):
        with self.lock:
            for video in videos:
                # (the first time, the pixels not known : the pictures there may be made again)
                if (video, size) not in self.waiting and (self.pixel is None or not os.path.isfile(picture_of(video, size))):
                    self.waiting.append((video, size))
            if not self.waiting or (self.thread is not None and self.thread.is_alive()):
                return
            self.thread = threading.Thread(target=self.run, daemon=True)
            self.thread.start()

    def run(self):
        made = 0
        while True:
            with self.lock:
                if not self.waiting:
                    # (under the lock : a video added now starts another thread)
                    self.thread = None
                    break
                video, size = self.waiting[0]
            if self.pixel is None:
                self.pixel = check_aspect(size)
                self.logs.debug(f"Pixels of the screen for the videos : {self.pixel}")
            if not os.path.isfile(picture_of(video, size)) and make(video, size, self.pixel):
                made += 1
            with self.lock:
                self.waiting.pop(0)
        if made:
            forget_oldest()
            self.logs.debug(f"Last pictures of the videos of the start of the games : {made} made")


if __name__ == '__main__':
    # Asked by scripts/Intro.sh for the last picture of the video of the start of the borne
    print(pixel_aspect(None) or '')
