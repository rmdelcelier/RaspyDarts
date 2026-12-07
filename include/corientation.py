'''
The orientation of the screen : landscape, or portrait (the screen turned to the left or to the
right). Kept in raspydarts.cfg (screen_rotation : 0, 90 or 270 ; 180 : upside down) and given to
the firmware of the Raspberry (display_rotate in config.txt, its display without KMS : the mode
Buster), which reads it at its start : a change needs a restart. The touch of a touch screen
turned with the picture (libinput, a rule of udev).

screen_rotation 90 : the picture turned a quarter clockwise (display_rotate=1), for a screen
turned a quarter to the left ; 270 : the other way (display_rotate=3), a screen turned to the right.
'''
import os
import re
import subprocess

from include import cpaths

CONFIG_FILES = ('/boot/firmware/config.txt', '/boot/config.txt')
BEGIN = '# RaspyDarts : orientation de l ecran (debut)'
END = '# RaspyDarts : orientation de l ecran (fin)'
# Degrees (screen_rotation) : display_rotate
ROTATIONS = {0: 0, 90: 1, 180: 2, 270: 3}
# The choices offered : the screen turned to the left, landscape, turned to the right
CHOICES = (90, 0, 270)
# Their names in the texts (orientation-<name>)
NAMES = {0: 'landscape', 90: 'portrait-left', 180: 'upside-down', 270: 'portrait-right'}
LINE = re.compile(r'^\s*display_(?:hdmi_)?rotate\s*=\s*(\d+)')
LINE_KEY = re.compile(r'^\s*screen_rotation\s*[:=]')
# The touch of a touch screen turned as the picture (where the finger lands on the panel : where
# it is in the picture turned)
TOUCH_RULE = '/etc/udev/rules.d/99-raspydarts-orientation-tactile.rules'
MATRICES = {90: '0 1 0 -1 0 1', 180: '-1 0 1 0 -1 1', 270: '0 -1 1 1 0 0'}
# The orientation chosen in the wizard before its restart (the wizard goes on after it)
CHOSEN = os.path.join(cpaths.user_dir(), 'orientation-assistant')


def config_file():
    return next((path for path in CONFIG_FILES if os.path.isfile(path)), None)


def supported():
    '''
    The orientation can be chosen : a Raspberry whose display is made by the firmware (no KMS :
    display_rotate is not read with KMS)
    '''
    return config_file() is not None and not os.path.exists('/dev/dri/card0')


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


def current():
    ''' The orientation config.txt gives (the last display_rotate line) : 0 when none '''
    path = config_file()
    found = 0
    if path is None:
        return 0
    try:
        with open(path, encoding='utf-8', errors='replace') as source:
            for line in source:
                match = LINE.match(line)
                if match:
                    found = int(match.group(1))
    except OSError:
        return 0
    return next((angle for angle, rotate in ROTATIONS.items() if rotate == found), 0)


def config_lines(lines, rotation):
    '''
    The lines of config.txt with this orientation : the block of RaspyDarts written again (none
    in landscape), the display_rotate lines put by hand turned into comments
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
        if LINE.match(line):
            line = f'#{line}  # (RaspyDarts : orientation choisie dans le jeu)'
        kept.append(line)
    while kept and not kept[-1].strip():
        kept.pop()
    if rotation:
        kept += ['', BEGIN, '[all]', f'display_rotate={ROTATIONS[rotation]}', END]
    return kept


def sudo_write(path, content):
    subprocess.run(['sudo', '-n', 'tee', path], input=content, text=True, check=True, timeout=10,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def write(rotation):
    '''
    config.txt and the touch screen turned to this orientation (taken at the next start). True : done
    '''
    path = config_file()
    if path is None:
        return False
    try:
        with open(path, encoding='utf-8', errors='replace') as source:
            lines = source.read().splitlines()
    except OSError:
        return False
    try:
        subprocess.run(['sudo', '-n', 'cp', path, f'{path}.avant-orientation'], check=True, timeout=10,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sudo_write(path, '\n'.join(config_lines(lines, rotation)) + '\n')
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
    The orientation of raspydarts.cfg given to the system when it differs from config.txt (a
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
    if asked == now:
        return None
    done = write(asked)
    logs.warning(f"Orientation of the screen : {now} -> {asked} degrees ({'written' if done else 'not written'}), restart needed")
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
    ''' The Raspberry restarted for the orientation (include/creboot.py) '''
    from include import creboot    # pylint: disable=import-outside-toplevel
    creboot.now()
