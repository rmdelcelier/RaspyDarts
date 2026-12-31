"""
Output of the sound (Personnalisation du jeu > Général > Sortie du son) : HDMI, the jack of the
Raspberry, a USB sound card, or automatic (a USB card when one is plugged, else HDMI). A screen
VGA, plugged by an adapter HDMI-VGA, has no sound : a USB card gives it one.
A Bluetooth speaker too (from the pull request 44 of nicolasguy30pp), paired on the desktop : the
first one connected (bluetooth), or the one chosen (bt_AA_BB_CC_DD_EE_FF) ; not there : the
automatic output, until it is back.

The default output of PipeWire is set : the game (pygame), VLC and omxplayer (-o alsa) play on
it. The intro video, played before PipeWire starts, reads the same setting (scripts/Intro.sh).
The outputs are told apart by their card : « bcm2835 HDMI 1 », « bcm2835 Headphones », a card
on the USB bus (their names of PipeWire, mailbox.stereo-fallback..., do not say it).

The intro video plays on the card itself, before PipeWire : the output used by the game and its
volume (the general volume, desktop or Volume général of the USB pads) are kept for it in
~/.raspydarts/cache/intro-volume (« hdmi -2387 » : millibels), read again every minute.
"""

import glob
import json
import re
import os
import subprocess
import threading
import time

from include import cpaths

OUTPUTS = ('auto', 'hdmi', 'jack', 'usb')
# A Bluetooth speaker in the settings, and in the names of PipeWire (bluez_output.…) and PulseAudio
SPEAKER = re.compile(r'bt_(?:[0-9A-F]{2}_){5}[0-9A-F]{2}')
SPEAKER_SINK = re.compile(r'bluez_(?:output|sink)\.((?:[0-9A-Fa-f]{2}[_:]){5}[0-9A-Fa-f]{2})(?:\.|$)')
# The speaker wanted is looked for so often (seconds) : switched on after the game, or switched off
SPEAKER_EVERY = 5
# The wanted output, then the others if it is missing (a USB card unplugged : HDMI)
ORDER = {'auto': ('usb', 'hdmi', 'jack'), 'hdmi': ('hdmi', 'usb', 'jack'),
         'jack': ('jack', 'hdmi', 'usb'), 'usb': ('usb', 'hdmi', 'jack')}
# Outputs already set once ; then the volume of the system is the user's (Volume général of the USB
# pads, desktop). A USB card plugged is often very low : full volume. HDMI and the jack of the mode
# Buster (…mailbox…stereo-fallback) start at 40 % (-24 dB), and raspydarts-audio of the
# installation only finds a name with « hdmi » : the game was hardly heard, the intro loud. They
# are put at 100 % (PI_VOLUME ; 50 % then 75 % were not enough) : the settings only lower it from
# the volume of the system (Paramétrage du jeu > Son : Volume du Raspberry Pi, Volume général). The HDMI of the display KMS (a name with « hdmi ») : already set
# by raspydarts-audio, kept ; a PC (pci-…) : its own volume
SET_ONCE = os.path.expanduser('~/.config/raspydarts-audio-outputs')
PI_VOLUME = '100%'
# PipeWire is started with the session : it can come after the game
WAIT = 20
# A USB card plugged but not yet in PipeWire (busy with the intro video) : waited for so long (seconds)
WAIT_USB = 90
# The output and its volume, for the intro video (scripts/Intro.sh) ; read again so often (seconds)
INTRO_VOLUME = os.path.join(cpaths.user_dir(), 'cache', 'intro-volume')
INTRO_EVERY = 60
_intro = {'sink': None, 'watching': False}
# The number of the last setting applied (the thread of an older one stops)
_applied = {'number': 0}


def speaker(name):
    """
    The Bluetooth speaker of this sink, as it is kept in the settings (the same whatever its
    profile), None if it is another output
    """
    found = SPEAKER_SINK.match(str(name or ''))
    return 'bt_' + found.group(1).upper().replace(':', '_') if found else None


def is_bluetooth(setting):
    """
    True if this setting asks for a Bluetooth speaker
    """
    return setting == 'bluetooth' or SPEAKER.fullmatch(str(setting)) is not None


def kind(sink):
    """
    'hdmi', 'jack', 'usb' or 'bluetooth' : the output of this sink of PipeWire, None if unknown
    """
    if speaker(sink.get('name')):
        return 'bluetooth'
    properties = sink.get('properties') or {}
    card = str(properties.get('alsa.card_name') or properties.get('api.alsa.card.name') or '').lower()
    if str(properties.get('device.bus', '')).lower() == 'usb' or 'usb' in card:
        return 'usb'
    if 'hdmi' in card:
        return 'hdmi'
    if 'headphones' in card or 'analog' in card:
        return 'jack'
    return None


def usb_card_plugged():
    """
    True if a USB sound card with a playback is plugged (a webcam is a USB card too, with a
    microphone only), as scripts/Intro.sh looks for it
    """
    for card in glob.glob('/proc/asound/card[0-9]*'):
        if os.path.isfile(os.path.join(card, 'usbid')) and glob.glob(os.path.join(card, 'pcm*p')):
            return True
    return False


def hdmi_card():
    """
    True if the Raspberry Pi has its card of the HDMI (the display by the firmware) : it is missing in
    PipeWire while the intro plays on it (the second port of a Raspberry Pi 4, scripts/Intro.sh)
    """
    try:
        with open('/proc/asound/cards', encoding='utf-8') as cards:
            return 'bcm2835_hdmi' in cards.read()
    except OSError:
        return False


def described_sinks():
    """
    The outputs of PipeWire, as pactl describes them
    """
    try:
        text = subprocess.run(['pactl', '-f', 'json', 'list', 'sinks'], capture_output=True, text=True,
                              timeout=10, check=True).stdout
        return [sink for sink in json.loads(text) if isinstance(sink, dict)]
    except (OSError, ValueError, TypeError, subprocess.SubprocessError):
        return []


def sinks():
    """
    The outputs of PipeWire : [(kind, name)]
    """
    return [(kind(sink), sink.get('name')) for sink in described_sinks() if kind(sink)]


def speakers():
    """
    The Bluetooth speakers connected : {setting: name to show} ; two with the same name : the end of
    their address after it
    """
    names = {speaker(sink.get('name')): str(sink.get('description') or 'Bluetooth')
             for sink in described_sinks() if speaker(sink.get('name'))}
    shown = list(names.values())
    return {setting: name if shown.count(name) == 1 else f"{name} ({setting[-5:].replace('_', ':')})"
            for setting, name in names.items()}


def sink_percent(name):
    '''
    The volume of this output now (percent, the first channel), None if not read
    '''
    try:
        text = subprocess.run(['pactl', 'get-sink-volume', name], capture_output=True, text=True,
                              timeout=10, check=True).stdout
        return int(re.search(r'(\d+)%', text).group(1))
    except (OSError, AttributeError, ValueError, subprocess.SubprocessError):
        return None


def current_sink():
    '''
    The output the game plays on (its name in PipeWire), None if not known
    '''
    if _intro['sink'] is not None:
        return _intro['sink'][1]
    try:
        return subprocess.run(['pactl', 'get-default-sink'], capture_output=True, text=True,
                              timeout=10, check=True).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def set_percent(name, percent, logs=None):
    '''
    The volume of the system on this output (Paramétrage du jeu > Son > Volume du Raspberry Pi) :
    kept by PipeWire, as one set on the desktop or by the USB pads
    '''
    subprocess.run(['pactl', 'set-sink-mute', name, '0'], capture_output=True, timeout=10, check=False)
    subprocess.run(['pactl', 'set-sink-volume', name, f'{int(percent)}%'], capture_output=True, timeout=10, check=False)
    if logs is not None:
        logs.debug(f"Sound : {name} at {int(percent)} %")
        keep_intro_volume(logs)


def choose(setting, found):
    """
    The sink to use for this setting, None if none
    """
    if is_bluetooth(setting):
        for found_kind, name in found:
            if found_kind == 'bluetooth' and setting in ('bluetooth', speaker(name)):
                return found_kind, name
    for wanted in ORDER.get(setting, ORDER['auto']):
        for found_kind, name in found:
            if found_kind == wanted:
                return found_kind, name
    return None


def apply(setting, logs):
    """
    The sound sent to the output of this setting (in a thread : PipeWire may not be ready)
    """
    _applied['number'] += 1
    threading.Thread(target=keep_output, args=(setting, logs, _applied['number']), daemon=True).start()


def keep_output(setting, logs, number):
    """
    See apply. A Bluetooth speaker comes and goes (switched on after the game, or off) : looked at
    again, the sound sent to it, or to the automatic output while it is not there
    """
    set_output(setting, logs, number)
    used = _intro['sink']
    while is_bluetooth(setting) and number == _applied['number']:
        time.sleep(SPEAKER_EVERY)
        chosen = choose(setting, sinks())
        if chosen is not None and chosen != used and number == _applied['number']:
            set_output(setting, logs, number)
            used = _intro['sink']


def set_output(setting, logs, number=None):
    """
    The output of this setting made the one of the system, once PipeWire has it ; number : the one of
    this setting (see apply), another one applied since : nothing done
    """
    setting = setting if setting in OUTPUTS or is_bluetooth(setting) else 'auto'
    # (while a speaker is not there : as auto)
    wired = 'auto' if is_bluetooth(setting) else setting
    start = time.monotonic()
    while True:
        chosen = choose(setting, sinks())
        waited = time.monotonic() - start
        # A USB card plugged, not yet in PipeWire : busy with the intro video when PipeWire started,
        # shown to it at the end of the video (scripts/Intro.sh) ; waited for, else HDMI for the session
        # The same for the HDMI, when the game would go to the jack
        busy = chosen is not None and (
            chosen[0] not in ('usb', 'bluetooth') and ORDER[wired][0] == 'usb' and usb_card_plugged()
            or chosen[0] == 'jack' and wired in ('auto', 'hdmi') and hdmi_card())
        if number is not None and number != _applied['number']:
            return
        if chosen is not None and (not busy or waited > WAIT_USB):
            break
        if chosen is None and waited > WAIT:
            logs.warning(f"Sound : no output found for '{setting}'")
            return
        time.sleep(1)
    found_kind, name = chosen
    run = lambda *command: subprocess.run(['pactl', *command], capture_output=True, timeout=10, check=False)
    run('set-default-sink', name)
    run('set-sink-mute', name, '0')
    try:
        with open(SET_ONCE, encoding='utf-8') as file:
            done = file.read().split()
    except OSError:
        done = []
    pi_output = 'platform-' in name and 'hdmi' not in name.lower()
    if name not in done and (found_kind == 'usb' or pi_output):
        volume = '100%' if found_kind == 'usb' else PI_VOLUME
        now = sink_percent(name)
        if now is None or now < int(volume.rstrip('%')):
            # (only raised : a volume set higher by the owner stays)
            run('set-sink-volume', name, volume)
            logs.info(f"Sound : {found_kind} ({name}) put at {volume} once (it was at {now} %)")
        try:
            os.makedirs(os.path.dirname(SET_ONCE), exist_ok=True)
            with open(SET_ONCE, 'a', encoding='utf-8') as file:
                file.write(f"{name}\n")
        except OSError:
            pass
    if found_kind == 'bluetooth':
        # (its own volume : the one of its buttons, or of the last time)
        logs.info('Sound : Bluetooth speaker')
    elif is_bluetooth(setting):
        logs.warning(f"Sound : Bluetooth speaker not connected, sent to {found_kind} ({name}) until it is")
    elif setting not in ('auto', found_kind):
        logs.warning(f"Sound : no '{setting}' output, sent to {found_kind} ({name})")
    else:
        logs.info(f"Sound : {found_kind} ({name})")
    _intro['sink'] = (found_kind, name)
    keep_intro_volume(logs)
    if not _intro['watching']:
        _intro['watching'] = True
        threading.Thread(target=watch_intro_volume, args=(logs,), daemon=True).start()


def millibels(name):
    """
    The volume of this sink of PipeWire in millibels (its loudest channel ; muted : -6000), None if
    not known
    """
    try:
        text = subprocess.run(['pactl', '-f', 'json', 'list', 'sinks'], capture_output=True, text=True,
                              timeout=10, check=True).stdout
        sink = next((item for item in json.loads(text) if item.get('name') == name), None)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    if sink is None:
        return None
    if sink.get('mute'):
        return -6000
    levels = []
    for channel in (sink.get('volume') or {}).values():
        text = str((channel or {}).get('db', '')).replace('dB', '').strip()
        try:
            levels.append(-6000 if text in ('-inf', '-∞') else float(text) * 100)
        except ValueError:
            pass
    if not levels:
        return None
    return int(min(max(max(levels), -6000), 1200))


def keep_intro_volume(logs):
    """
    The output of the game and its volume written for the intro video, when they changed
    """
    if _intro['sink'] is None:
        return
    found_kind, name = _intro['sink']
    if found_kind == 'bluetooth':
        # (the intro plays on a card, before the speaker is connected : the volume kept for that card stays)
        return
    level = millibels(name)
    if level is None:
        return
    line = f"{found_kind} {level}\n"
    try:
        with open(INTRO_VOLUME, encoding='utf-8') as file:
            if file.read() == line:
                return
    except OSError:
        pass
    try:
        os.makedirs(os.path.dirname(INTRO_VOLUME), exist_ok=True)
        with open(f"{INTRO_VOLUME}.tmp", 'w', encoding='utf-8') as file:
            file.write(line)
        os.replace(f"{INTRO_VOLUME}.tmp", INTRO_VOLUME)
        logs.debug(f"Sound : intro at the volume of {found_kind} ({level} mB)")
    except OSError:
        pass


def watch_intro_volume(logs):
    """
    The volume of the output read again every minute (changed on the desktop, by the USB pads)
    """
    while True:
        time.sleep(INTRO_EVERY)
        keep_intro_volume(logs)
