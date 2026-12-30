"""Opt-in Pulse/PipeWire stream routing. No change to the desktop default."""
import atexit
import json
import logging
import os
import re
import subprocess
import threading

LOG = logging.getLogger(__name__)
PLAYERS = ('off', 'spotify', 'firefox')
ERRORS = (OSError, ValueError, subprocess.SubprocessError, KeyError, TypeError, AttributeError)


def pactl(*args):
    return subprocess.run(['pactl', *args], check=True, capture_output=True,
                          text=True, timeout=1.5).stdout.strip()


def devices(kind):
    return json.loads(pactl('-f', 'json', 'list', kind)) or []


def bluetooth(sink):
    """Stable ID across profile changes, e.g. bluez_output.AA_BB_CC_DD_EE_FF.1."""
    match = re.match(r'^bluez_(?:output|sink)\.([0-9a-fA-F_]{17})(?:\.|$)', sink['name'])
    if match:
        return 'bt_' + match[1].upper()
    return None


def managed(output):
    return output == 'bluetooth' or bool(re.fullmatch(r'bt_(?:[A-F0-9]{2}_){5}[A-F0-9]{2}', str(output)))


def destination(sinks, default, output='bluetooth'):
    available = [s for s in sinks if bluetooth(s)]
    if output != 'bluetooth':
        available = [s for s in available if bluetooth(s) == output]
    return next((s for s in available if s['name'] == default), available[0] if available else None)


def outputs():
    try:
        sinks = devices('sinks')
    except ERRORS:
        return {}
    labels = {}
    for sink in sinks:
        key = bluetooth(sink)
        if key:
            labels[key] = str(sink.get('description') or 'Bluetooth')
    names = list(labels.values())
    return {k: (v if names.count(v) == 1 else f'{v} ({k[-5:].replace("_", ":")})')
            for k, v in labels.items()}


def label(output, names, translate):
    if output == 'bluetooth':
        return 'Bluetooth'
    return names.get(output, translate('bt-offline'))


def select(ui, current):
    """Refresh on demand. Escape leaves the previous choice intact."""
    tr = ui.lang.translate
    while True:
        names = outputs()
        rows = [('bluetooth', tr('bt-auto')), *names.items()]
        rows.append(('refresh', tr('bt-refresh' if names else 'bt-empty')))
        choice = ui.dropdown(ui.res['x']//5, 3*ui.res_y_16, rows,
                             navigate=current, width=ui.res['x']*3//5)
        if choice != 'refresh':
            return choice, names


def role(stream, source):
    props = stream.get('properties') or {}
    if str(props.get('application.process.id')) == str(os.getpid()):
        return 'game'
    if props.get('application.name') == 'RaspyDarts' and props.get('media.name') != 'Triple 20':
        return 'game'
    if source in PLAYERS[1:]:
        names = {str(props.get(k, '')).lower() for k in
                 ('application.process.binary', 'application.name', 'application.id')}
        if source in names or (source == 'spotify' and 'com.spotify.client' in names):
            return 'music'
    return None


def percent(value):
    try:
        return min(100, max(0, int(float(value))))
    except (ValueError, TypeError, OverflowError):
        return 50


def levels(value):
    spotify = percent(value)
    return f'{100-spotify}% / {spotify}%'


class Mixer:
    def __init__(self):
        self.output = 'auto'
        self.target = None
        self.balance = 50
        self.wake = threading.Event()
        self.stopping = False
        self.worker = None
        self.saved = {}

    def configure(self, config):
        self.output = config.get('sound_output', 'auto')
        self.target = None
        self.preview(config.get('mix_balance', 50))

    def preview(self, balance):
        self.balance = percent(balance)
        if not self.worker and managed(self.output):
            self.worker = threading.Thread(target=self.loop, name='audio-mix', daemon=True)
            self.worker.start()
            atexit.register(self.close)
        self.wake.set()

    def update(self, restore=False):
        target = None
        if not restore and managed(self.output):
            target = destination(devices('sinks'), pactl('get-default-sink'), self.output)
        self.target = target['name'] if target else None
        route = str(target['index']) if target else None
        streams = devices('sink-inputs')
        def key(s):
            p = s.get('properties') or {}
            return (str(s['index']), str(s.get('client')), str(p.get('object.serial')),
                    str(p.get('application.process.id')))
        live = {key(s) for s in streams}
        self.saved = {k:v for k,v in self.saved.items() if k in live}
        playing = [s for s in streams if not s.get('corked') and not s.get('mute')]
        source = 'spotify' if any(role(s,'spotify') == 'music' for s in playing) else 'firefox'
        active = any(role(s,source) == 'music' for s in playing)
        for s in streams:
            k = key(s)
            try:
                which = role(s,source) if target else None
                if not which or (which == 'music' and (s.get('corked') or s.get('mute'))):
                    if k in self.saved:
                        original,last,policy = self.saved[k]
                        now = tuple(int(c['value']) for c in s['volume'].values())
                        if len(now)==len(last) and all(abs(a-b)<=64 for a,b in zip(now,last)):
                            pactl('set-sink-input-volume',k[0],*map(str,original))
                        del self.saved[k]
                    continue
                moved = str(s['sink']) != route
                if moved:
                    pactl('move-sink-input', k[0], self.target)
                    LOG.info('Bluetooth %s stream %s',which,k[0])
                # Fixed reference, never multiply the previous reading. A new
                # Pygame stream can inherit the last stream's reduced level.
                share = (100-self.balance if which=='game' else self.balance) if active else 100
                policy = (route,which,share)
                if k in self.saved and self.saved[k][2] == policy and not moved:
                    continue
                now = tuple(int(c['value']) for c in s['volume'].values())
                if not now:
                    continue
                original = self.saved[k][0] if k in self.saved else now
                # Pulse volumes are cubic. Match the PCM preview's amplitude law.
                v = round(65536*(share/100)**(1/3))
                last = tuple(min(v, channel) for channel in original)
                if moved or now != last:
                    pactl('set-sink-input-volume', k[0], *map(str,last))
                self.saved[k] = (original,last,policy)
            except ERRORS as error:
                LOG.debug('Audio stream unavailable: %s', error)

    def loop(self):
        while not self.stopping:
            self.wake.clear()
            if self.stopping:
                break
            delay = None
            if managed(self.output) or self.saved:
                try:
                    self.update()
                    delay = 0.8
                except ERRORS as error:
                    LOG.debug('Audio service unavailable: %s', error)
                    delay = 4
            if not self.stopping:
                self.wake.wait(delay)

    def close(self):
        if self.stopping:
            return
        self.stopping = True
        self.wake.set()
        self.worker.join(timeout=5)
        if self.saved and not self.worker.is_alive():
            try:
                self.update(restore=True)
            except ERRORS:
                pass


mixer = Mixer()
