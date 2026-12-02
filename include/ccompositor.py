"""
The compositor of the desktop (picom, set by the installer : it waits for the sweep of the screen,
no torn frames) lets RaspyDarts draw straight on the screen : --unredir-if-possible.

Measured on a Pi 3 in 1920 x 1080 (/dev/fb0, 24/11/2026) : through picom, 30 frames a second at
most and half of them lost on a big message ; straight on the screen, every frame of the
animated messages shown (60 a second), the screen sent 5 to 10 times faster.

The bornes installed before : at the start of the game, the line of picom of their session gets
the option (its file kept as .avant-unredir).

With the option, picom keeps a picture of the whole screen in Xorg each time the window of the game
closes (8 Mo in 1920 x 1080, measured on 02/12/2026 : going back to the desktop, a crash, a restart
of the game) ; after some sixty starts the Pi had no memory left and Xorg was killed. Started
again, picom gives it all back : on a Raspberry, picom is started again when the game starts after
another window of the game closed with this picom (the first start of a session costs nothing :
the intro must not wait), as its own systemd unit (started from the service of the game, it would
be stopped with it), with the options of the line of the session (at the start of the session,
picom can be seen without them).
"""

import os
import subprocess
import threading
import time

from include import cplatform

OPTION = '--unredir-if-possible'
SESSIONS = ('/etc/xdg/lxsession/rpd-x/autostart',
            os.path.expanduser('~/.config/lxsession/rpd-x/autostart'))


def patched(text):
    '''
    The session with the option on the line of picom ; None if nothing to change
    '''
    lines = text.split('\n')
    changed = False
    for index, line in enumerate(lines):
        if line.startswith('@picom ') and OPTION not in line.split():
            lines[index] = f'{line.rstrip()} {OPTION}'
            changed = True
    return '\n'.join(lines) if changed else None


def patch_session(path, logs):
    '''
    The option added to the session file (sudo for the one of the system). True if changed
    '''
    try:
        with open(path, encoding='utf-8') as source:
            text = source.read()
    except OSError:
        return False
    content = patched(text)
    if content is None:
        return False
    try:
        if os.access(path, os.W_OK):
            with open(f'{path}.avant-unredir', 'w', encoding='utf-8') as backup:
                backup.write(text)
            with open(path, 'w', encoding='utf-8') as target:
                target.write(content)
        else:
            subprocess.run(['sudo', '-n', 'cp', path, f'{path}.avant-unredir'], check=True, timeout=10,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(['sudo', '-n', 'tee', path], input=content, text=True, check=True, timeout=10,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError) as error:
        logs.warning(f"Compositor : {path} not changed ({error})")
        return False
    logs.info(f"Compositor : {OPTION} added to {path}")
    return True


UNIT = 'raspydarts-picom'
# The picom seen at the last start of the game (/tmp : emptied at each start of the Pi)
SEEN = '/tmp/raspydarts-picom.pid'


def picom_arguments(words):
    '''
    The options of picom to start it again : with the option, without -b (it stays in the
    foreground, followed by its systemd unit)
    '''
    arguments = [word for word in words if word not in ('-b', '--daemon')]
    if OPTION not in arguments:
        arguments.append(OPTION)
    return arguments


def session_arguments():
    '''
    The options of picom written in the session (the line @picom), None if there is none
    '''
    for path in SESSIONS:
        try:
            with open(path, encoding='utf-8') as source:
                for line in source:
                    if line.startswith('@picom '):
                        return line.split()[1:]
        except OSError:
            continue
    return None


def already_seen(pid):
    '''
    True if this picom was there at the last start of the game (a window of the game has closed
    since : picom keeps its picture) ; this one written for the next start
    '''
    try:
        with open(SEEN, encoding='utf-8') as source:
            seen = source.read().strip() == str(pid)
    except OSError:
        seen = False
    try:
        with open(SEEN, 'w', encoding='utf-8') as target:
            target.write(str(pid))
    except OSError:
        pass
    return seen


def running_picom():
    '''
    The picom running : (its pid, its options), None if it does not run
    '''
    try:
        found = subprocess.run(['pgrep', '-a', '-x', 'picom'], capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    lines = [line.split() for line in found.stdout.splitlines() if line.strip()]
    return (lines[0][0], lines[0][2:]) if lines else None


def restart_picom(logs):
    '''
    picom running since the last start of the game : started again (the pictures it kept in Xorg
    given back), with the option
    '''
    found = running_picom()
    if found is None or not already_seen(found[0]):
        return
    arguments = picom_arguments(session_arguments() or found[1])
    try:
        subprocess.run(['systemctl', '--user', 'stop', UNIT], timeout=10, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(['pkill', '-x', 'picom'], timeout=5, check=False)
        for _ in range(50):
            if subprocess.run(['pgrep', '-x', 'picom'], stdout=subprocess.DEVNULL, timeout=5,
                              check=False).returncode != 0:
                break
            time.sleep(0.1)
        environment = [f'--setenv={name}={os.environ[name]}' for name in ('DISPLAY', 'XAUTHORITY')
                       if os.environ.get(name)]
        result = subprocess.run(['systemd-run', '--user', f'--unit={UNIT}', '--collect', '--quiet']
                                + environment + ['picom'] + arguments,
                                capture_output=True, text=True, timeout=10, check=False)
        if result.returncode != 0:
            logs.warning(f"Compositor : systemd-run refused ({result.stderr.strip()}), picom started with the game")
            subprocess.Popen(['picom'] + arguments, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,    # pylint: disable=consider-using-with
                             stderr=subprocess.DEVNULL, start_new_session=True)
        logs.info(f"Compositor : picom started again ({' '.join(arguments)})")
        # The new picom written for the next start (systemd-run can return before it runs)
        for _ in range(30):
            found = running_picom()
            if found is not None:
                already_seen(found[0])
                break
            time.sleep(0.1)
    except (OSError, subprocess.SubprocessError) as error:
        logs.warning(f"Compositor : picom not started again ({error})")


def follow(logs):
    '''
    At the start of the game (in the background) : the sessions with the option, picom started again
    '''
    def work():
        for path in SESSIONS:
            patch_session(path, logs)
        if cplatform.is_raspberry():
            restart_picom(logs)
    threading.Thread(target=work, daemon=True, name='compositor').start()
