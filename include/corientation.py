'''
The orientation of the screen : landscape, or portrait (the screen turned to the left or to the
right). Kept in raspydarts.cfg (screen_rotation : 0, 90 or 270 ; 180 : upside down) and given to
the system, which takes it at its start (a change needs a restart) :
- the graphic server turns the picture (Option "Rotate" of its display /dev/fb0, the mode Buster) :
  it turns only what changes on the screen. Turned by the firmware (display_rotate in config.txt,
  until 4.6.8), the whole Raspberry was slowed down (the picture read across the memory, all the
  time : 15 s more to start, the database twice slower) ; an old display_rotate is taken away ;
- the videos of omxplayer, on a layer of the firmware, turned by themselves (include/cvideos.py) ;
- the console (fbcon=rotate in cmdline.txt) and the picture of the start (the script of plymouth,
  in the initramfs, made again before the restart) ;
- the touch of a touch screen (libinput, a rule of udev).

screen_rotation 90 : the picture turned a quarter clockwise, for a screen turned a quarter to the
left ; 270 : the other way, a screen turned to the right.

A Raspberry Pi 5 or a PC (the display by KMS, the graphic server X11) : the graphic server turns the
screen at once (xrandr), at each start of the game before its window is made, and the touch with it
(xinput) ; nothing to restart but the game. A session Wayland (a desktop of a PC) : not offered.
'''
import os
import re
import shutil
import subprocess
import sys

from include import cpaths

CONFIG_FILES = ('/boot/firmware/config.txt', '/boot/config.txt')
CMDLINE_FILES = ('/boot/firmware/cmdline.txt', '/boot/cmdline.txt')
BEGIN = '# RaspyDarts : orientation de l ecran (debut)'
END = '# RaspyDarts : orientation de l ecran (fin)'
# Degrees (screen_rotation) : display_rotate of the firmware (the orientation until 4.6.8), fbcon=rotate
ROTATIONS = {0: 0, 90: 1, 180: 2, 270: 3}
# The graphic server : its display and how it turns it
XORG_CONF = '/etc/X11/xorg.conf.d/98-raspydarts-fbdev.conf'
XORG_ROTATE = {90: 'CW', 180: 'UD', 270: 'CCW'}
XORG_DEFAULT = ('# RaspyDarts : affichage gere par le firmware (sans vc4-kms-v3d), comme sous Buster\n'
                'Section "Device"\n    Identifier "FBDEV"\n    Driver "fbdev"\n    Option "fbdev" "/dev/fb0"\nEndSection\n\n'
                'Section "Screen"\n    Identifier "FBSCREEN"\n    Device "FBDEV"\nEndSection\n')
ROTATE_LINE = re.compile(r'^\s*Option\s+"Rotate"\s+"(\w+)"', re.IGNORECASE)
# The picture of the start (scripts/reglages_systeme.sh) : its orientation
PLYMOUTH_SCRIPT = '/usr/share/plymouth/themes/pix/pix.script'
PLYMOUTH_LINE = re.compile(r'^global\.turn = \d+;$', re.MULTILINE)
# The initramfs to make again (the picture of the start changed) before the restart
INITRAMFS_PENDING = os.path.join(cpaths.user_dir(), 'orientation-initramfs')
# The choices offered : the screen turned to the left, landscape, turned to the right
CHOICES = (90, 0, 270)
# Their names in the texts (orientation-<name>)
NAMES = {0: 'landscape', 90: 'portrait-left', 180: 'upside-down', 270: 'portrait-right'}
LINE = re.compile(r'^\s*display_(?:hdmi_)?rotate\s*=\s*(\d+)')
LINE_KEY = re.compile(r'^\s*screen_rotation\s*[:=]')
FBCON = re.compile(r'\s*\bfbcon=rotate:\d')
# The touch of a touch screen turned as the picture (where the finger lands on the panel : where
# it is in the picture turned)
TOUCH_RULE = '/etc/udev/rules.d/99-raspydarts-orientation-tactile.rules'
MATRICES = {90: '0 1 0 -1 0 1', 180: '-1 0 1 0 -1 1', 270: '0 -1 1 1 0 0'}
# The orientation chosen in the wizard before its restart (the wizard goes on after it)
CHOSEN = os.path.join(cpaths.user_dir(), 'orientation-assistant')


def config_file():
    return next((path for path in CONFIG_FILES if os.path.isfile(path)), None)


def buster():
    ''' A Raspberry whose display is made by the firmware, the graphic server on /dev/fb0 (no KMS : the mode Buster) '''
    return config_file() is not None and not os.path.exists('/dev/dri/card0')


# The graphic server X11 turning the screen itself (a Pi 5, a PC) : xrandr's names of the orientations
XRANDR_ROTATE = {0: 'normal', 90: 'right', 180: 'inverted', 270: 'left'}
XRANDR_OUTPUT = re.compile(r'^(\S+) connected (primary )?(?:\d+x\d+\+\d+\+\d+ )?(normal|left|inverted|right)?', re.MULTILINE)


def xrandr_query():
    ''' What xrandr says of the screens, None without it (no X11, a session Wayland) '''
    if buster() or shutil.which('xrandr') is None or not os.environ.get('DISPLAY'):
        return None
    if os.environ.get('WAYLAND_DISPLAY') or os.environ.get('XDG_SESSION_TYPE') == 'wayland':
        # (XWayland answers, but does not turn the screen : the compositor does)
        return None
    try:
        result = subprocess.run(['xrandr', '--query'], capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout if result.returncode == 0 else None


def xrandr_screen():
    ''' The screen of the game (the main one, else the first one plugged) : (name, rotation), None if none '''
    found = XRANDR_OUTPUT.findall(xrandr_query() or '')
    if not found:
        return None
    name, _primary, rotation = next((item for item in found if item[1]), found[0])
    return name, next((angle for angle, word in XRANDR_ROTATE.items() if word == (rotation or 'normal')), 0)


def supported():
    '''
    The orientation can be chosen : the mode Buster (the graphic server turns /dev/fb0), or the
    graphic server X11 of a Pi 5 or a PC (xrandr)
    '''
    return buster() or xrandr_screen() is not None


def degrees(value):
    ''' A value of screen_rotation (text, number) : 0, 90, 180 or 270 (0 when not one of them) '''
    try:
        value = int(str(value).strip()) % 360
    except (TypeError, ValueError):
        return 0
    return value if value in ROTATIONS else 0


def wanted(config):
    ''' The orientation raspydarts.cfg asks '''
    return degrees(config.get_value('SectionGlobals', 'screen_rotation', False, 0))


def read_lines(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as source:
            return source.read().splitlines()
    except (OSError, TypeError):
        return None


def firmware():
    ''' The orientation display_rotate of config.txt gives (the last line, until 4.6.8) : 0 when none '''
    found = 0
    for line in read_lines(config_file()) or []:
        match = LINE.match(line)
        if match:
            found = int(match.group(1))
    return next((angle for angle, rotate in ROTATIONS.items() if rotate == found), 0)


def xorg():
    ''' The orientation the graphic server gives : 0 when none '''
    found = 0
    for line in read_lines(XORG_CONF) or []:
        match = ROTATE_LINE.match(line)
        if match:
            found = next((angle for angle, name in XORG_ROTATE.items() if name == match.group(1).upper()), 0)
    return found


def current():
    ''' The orientation of the system : the graphic server's, or the firmware's (until 4.6.8) '''
    if not buster():
        screen = xrandr_screen()
        return screen[1] if screen else 0
    return xorg() or firmware()


def xrandr_write(rotation):
    '''
    The screen turned at once by the graphic server X11 (a Pi 5, a PC), the touch of a touch screen
    with it. True : done
    '''
    screen = xrandr_screen()
    if screen is None:
        return False
    try:
        result = subprocess.run(['xrandr', '--output', screen[0], '--rotate', XRANDR_ROTATE[rotation]],
                                capture_output=True, text=True, timeout=15, check=False)
    except (OSError, subprocess.SubprocessError):
        return False
    if result.returncode != 0:
        return False
    xinput_touch(rotation)
    return True


def xinput_touch(rotation):
    ''' The touch screens turned as the picture (xinput, at once ; nothing without xinput) '''
    if shutil.which('xinput') is None:
        return
    matrix = (MATRICES.get(rotation, '1 0 0 0 1 0') + ' 0 0 1').split()
    try:
        names = subprocess.run(['xinput', 'list', '--name-only'], capture_output=True, text=True, timeout=10,
                               check=False).stdout.splitlines()
    except (OSError, subprocess.SubprocessError):
        return
    for name in names:
        if 'touch' not in name.lower():
            continue
        subprocess.run(['xinput', 'set-prop', name, 'Coordinate Transformation Matrix'] + matrix,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=False)


def config_lines(lines, rotation=0):
    '''
    The lines of config.txt without an orientation : the block of RaspyDarts taken away (its
    display_rotate until 4.6.8), the display_rotate lines put by hand turned into comments (the
    graphic server turns the picture)
    '''
    kept, inside = [], False
    for line in lines:
        if line.strip() == BEGIN:
            inside = True
            continue
        if inside:
            if line.strip() == END:
                inside = False
            continue
        if LINE.match(line) and not line.lstrip().startswith('#'):
            line = f'#{line}  # (RaspyDarts : orientation choisie dans le jeu)'
        kept.append(line)
    while kept and not kept[-1].strip():
        kept.pop()
    return kept


def xorg_lines(lines, rotation):
    ''' The configuration of the graphic server with this orientation (Option "Rotate" of its display) '''
    if not lines:
        lines = XORG_DEFAULT.splitlines()
    kept = [line for line in lines if not ROTATE_LINE.match(line)]
    if rotation not in XORG_ROTATE:
        return kept
    device = False
    for index, line in enumerate(kept):
        words = line.split()
        if words[:1] == ['Section'] and len(words) > 1 and words[1].strip('"') == 'Device':
            device = True
        elif device and words[:1] == ['EndSection']:
            return kept[:index] + [f'    Option "Rotate" "{XORG_ROTATE[rotation]}"'] + kept[index:]
    return kept + ['', 'Section "Device"', '    Identifier "FBDEV"', '    Driver "fbdev"',
                   '    Option "fbdev" "/dev/fb0"', f'    Option "Rotate" "{XORG_ROTATE[rotation]}"', 'EndSection']


def cmdline_text(text, rotation):
    ''' The command line of the kernel (one line) with the console turned to this orientation '''
    line = FBCON.sub('', text.splitlines()[0] if text.strip() else '').rstrip()
    if rotation:
        line += f' fbcon=rotate:{ROTATIONS[rotation]}'
    return line + '\n'


def sudo_write(path, content):
    subprocess.run(['sudo', '-n', 'tee', path], input=content, text=True, check=True, timeout=10,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def sudo_change(path, content):
    ''' A file of the system written again if it changes, its first version kept. True : changed '''
    lines = read_lines(path)
    if lines is not None and '\n'.join(lines) + '\n' == content:
        return False
    if lines is not None:
        subprocess.run(['sudo', '-n', 'cp', '-n', path, f'{path}.avant-orientation'], check=False, timeout=10,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sudo_write(path, content)
    return True


def plymouth(rotation):
    ''' The picture of the start turned to this orientation ; its initramfs to make again before the restart '''
    try:
        with open(PLYMOUTH_SCRIPT, encoding='utf-8') as source:
            script = source.read()
    except OSError:
        return
    if not PLYMOUTH_LINE.search(script):
        return
    turned = PLYMOUTH_LINE.sub(f'global.turn = {rotation};', script)
    if turned != script:
        sudo_write(PLYMOUTH_SCRIPT, turned)
        try:
            with open(INITRAMFS_PENDING, 'w', encoding='utf-8') as target:
                target.write(f'{rotation}\n')
        except OSError:
            pass


def write(rotation, firmware_display=None):
    '''
    The system turned to this orientation (taken at the next start) : graphic server, console,
    picture of the start, touch screen ; display_rotate of the firmware taken away. True : done.
    A Pi 5, a PC : the screen turned at once by the graphic server X11.
    firmware_display : the display made by the firmware (True : the installer, which has just put it
    for the next start, the one running is still KMS) ; None : looked at
    '''
    if not (buster() if firmware_display is None else firmware_display):
        return xrandr_write(rotation)
    path = config_file()
    lines = read_lines(path)
    if lines is None:
        return False
    try:
        sudo_change(XORG_CONF, '\n'.join(xorg_lines(read_lines(XORG_CONF), rotation)) + '\n')
        sudo_change(path, '\n'.join(config_lines(lines)) + '\n')
        cmdline = next((name for name in CMDLINE_FILES if os.path.isfile(name)), None)
        if cmdline is not None:
            with open(cmdline, encoding='utf-8', errors='replace') as source:
                sudo_change(cmdline, cmdline_text(source.read(), rotation))
        plymouth(rotation)
        if rotation in MATRICES:
            sudo_write(TOUCH_RULE, '# RaspyDarts : le toucher d un ecran tactile tourne avec l image (orientation de l ecran)\n'
                                   f'ENV{{ID_INPUT_TOUCHSCREEN}}=="1", ENV{{LIBINPUT_CALIBRATION_MATRIX}}="{MATRICES[rotation]}"\n')
        else:
            subprocess.run(['sudo', '-n', 'rm', '-f', TOUCH_RULE], check=True, timeout=10,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return False
    return True


def in_file(config):
    ''' raspydarts.cfg has the line screen_rotation (else : its default, not a choice) '''
    try:
        with open(config.configFile, encoding='utf-8', errors='replace') as source:
            return any(LINE_KEY.match(line) for line in source)
    except (OSError, AttributeError):
        return False


def follow(config, logs):
    '''
    The orientation of raspydarts.cfg given to the system when it differs from the system's (a
    configuration made on the site, put on the SD card, or changed in Personnalisation). None :
    nothing to do ; (rotation, written) : the change, written in config.txt or not (no rights)
    '''
    if not config.file_exists or not supported():
        return None
    now = current()
    if not in_file(config):
        # A configuration written before the setting (or by hand without it) : the orientation of the
        # system kept and written down, never turned back (a display_rotate put by hand)
        config.config['SectionGlobals']['screen_rotation'] = now
        config.write_file()
        logs.info(f"Orientation of the screen : {now} degrees, as the system has it (screen_rotation added)")
        return None
    asked = wanted(config)
    if not buster():
        # (a Pi 5, a PC : turned now, before the window of the game is made ; nothing to restart)
        if asked != now:
            done = xrandr_write(asked)
            logs.info(f"Orientation of the screen : {now} -> {asked} degrees by xrandr ({'done' if done else 'not done'})")
        return None
    if asked == now and not firmware():
        return None
    done = write(asked)
    how = ' (turned by the graphic server instead of the firmware)' if firmware() == asked else ''
    logs.warning(f"Orientation of the screen : {now} -> {asked} degrees{how} ({'written' if done else 'not written'}), restart needed")
    return asked, done


def chosen_in_wizard():
    ''' The orientation chosen in the wizard before its restart, None if none '''
    try:
        with open(CHOSEN, encoding='utf-8') as source:
            return degrees(source.read())
    except OSError:
        return None


def keep_wizard_choice(rotation):
    try:
        with open(CHOSEN, 'w', encoding='utf-8') as target:
            target.write(f'{rotation}\n')
    except OSError:
        pass


def forget_wizard_choice():
    try:
        os.remove(CHOSEN)
    except OSError:
        pass


def restart():
    '''
    The Raspberry restarted for the orientation (include/creboot.py) (a Pi 5, a PC : the game only) ; first the initramfs made
    again when the picture of the start was turned (about a minute on a Raspberry Pi 3 : the
    restart before its end would leave the Raspberry without a start)
    '''
    from include import creboot    # pylint: disable=import-outside-toplevel
    if not buster():
        # (never the computer restarted : the game, started again by RaspyDarts.sh, its window made
        # at the size of the screen turned)
        with open('restart', 'w', encoding='utf-8'):
            pass
        sys.exit(0)
    if os.path.exists(INITRAMFS_PENDING):
        result = subprocess.run(['sudo', '-n', 'update-initramfs', '-u'], check=False, timeout=600,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode == 0:
            forget_initramfs()
    creboot.now()


def forget_initramfs():
    try:
        os.remove(INITRAMFS_PENDING)
    except OSError:
        pass
