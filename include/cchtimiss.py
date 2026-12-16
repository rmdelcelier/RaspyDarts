"""
ChtiMISS (after the work of Pascal62110) : a piezo sensor in the cabinet, read by an ADS1015 or an
ADS1115 (I2C, address 0x48, its input A0), counts the darts out of the target.

- Sensor : the converter read (mV), its rest measured, the peaks of a time (the screen of its
  settings, include/cchtimissmenu.py).
- Detector : during a game, the sensor read by a program of its own (python3 -m include.cchtimiss,
  started once a game). A shock over the threshold, while the darts are waited for, is a dart
  missed (MISS, Raspberry.read_inputs) if the target reads none just after : the target has
  priority. After the turn of a player, the
  time given to take the darts out (its own, not the one of the game) : nothing counted meanwhile.
  Its state is shown at the bottom right of the screen of the game (Screen.chtimiss_over).

Settings in chtimiss.json of the folder of the user, as those of the voice (voice.json).
"""

import json
import os
import subprocess
import sys
import threading
import time

from include import cpaths

SETTINGS_FILE = os.path.join(cpaths.user_dir(), 'chtimiss.json')
# enabled : the detection during the games ; threshold : a shock from this amplitude (mV) ;
# takeout : the time to take the darts out after a turn (s)
DEFAULTS = {'enabled': False, 'threshold': 12.0, 'takeout': 10}
# The keys of the first version of Pascal62110 (its file kept)
OLD_KEYS = {'active': 'enabled', 'seuil': 'threshold', 'retrait': 'takeout'}
THRESHOLDS = (1.0, 40.0)
TAKEOUTS = (1, 30)

BUS = 1
ADDRESS = 0x48
# Its configuration : A0 against the ground, +-4.096 V, continuous, its fastest rate (860
# conversions a second for the ADS1115, 3300 for the ADS1015), no comparator
CONFIG = [0xC2, 0xE3]
# V for a unit of its register : 4.096 / 32768 (the 12 bits of the ADS1015 are on the left of
# its register : the same unit)
UNIT = 0.000125
# The sensor read at the pace of the ADS1115 : faster gives the same conversion again, and took
# the processor (a Pi 3 : 11 % of a core at 1160 readings a second, the same conversions read twice)
PERIOD = 1 / 860
# A shock : others not counted during this time (its vibrations)
DEBOUNCE = 0.3
# A shock is a dart missed if the target reads none during this time
WINDOW = 0.3
# A shock older than this when the darts are waited for again : forgotten (a knock on the
# cabinet in a screen of the game)
FORGOTTEN = 5.0
# The rest follows its slow drift (temperature) between the shocks : its part at each reading
DRIFT = 0.0005


def load():
    '''
    The settings (their values of always for those missing or wrong)
    '''
    settings = dict(DEFAULTS)
    try:
        with open(SETTINGS_FILE, encoding='utf-8') as file:
            data = json.load(file)
        if isinstance(data, dict):
            for key, value in data.items():
                key = OLD_KEYS.get(key, key)
                if key in DEFAULTS:
                    settings[key] = value
    except (OSError, ValueError):
        pass
    try:
        settings['enabled'] = bool(settings['enabled'])
        settings['threshold'] = min(THRESHOLDS[1], max(THRESHOLDS[0], round(float(settings['threshold']), 1)))
        settings['takeout'] = min(TAKEOUTS[1], max(TAKEOUTS[0], int(settings['takeout'])))
    except (TypeError, ValueError):
        settings = dict(DEFAULTS)
    return settings


def save(settings, logs=None):
    '''
    The settings written (whole, a file written at once)
    '''
    temporary = f'{SETTINGS_FILE}.tmp'
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(temporary, 'w', encoding='utf-8') as file:
            json.dump({key: settings.get(key, DEFAULTS[key]) for key in DEFAULTS}, file, indent=2)
        os.replace(temporary, SETTINGS_FILE)
    except OSError as error:
        if logs is not None:
            logs.error(f"ChtiMISS : settings not saved in {SETTINGS_FILE} ({error})")


def sensitivity(threshold):
    '''
    The sensitivity shown (%) of a threshold : 0 % = 40 mV, 100 % = 5 mV
    '''
    return max(0, min(100, round((40 - threshold) / 0.35)))


def threshold_of(percent):
    '''
    The threshold (mV) of a sensitivity (%)
    '''
    return round(40 - max(0, min(100, float(percent))) * 0.35, 1)


def proposed(noise, peaks):
    '''
    The threshold proposed by the calibration : over twice the noise at rest (5 mV at least),
    under the smallest shock measured (80 % of it), 12 mV at most. None : the shocks are too
    close to the noise
    '''
    if not peaks:
        return None
    low = max(5, noise * 2)
    high = min(peaks) * 0.8
    if low >= high:
        return None
    return round(max(low, min(12, high)), 1)


class Sensor:
    '''
    The converter on the I2C bus. OSError (or ImportError) : none there
    '''

    def __init__(self):
        try:
            import smbus    # pylint: disable=import-outside-toplevel
        except ImportError:
            import smbus2 as smbus    # pylint: disable=import-outside-toplevel
        self.bus = smbus.SMBus(BUS)
        try:
            self.bus.write_i2c_block_data(ADDRESS, 0x01, CONFIG)
        except OSError:
            self.bus.close()
            raise
        # Its first conversions
        time.sleep(0.01)
        self.rest = 0.0

    def read(self):
        '''
        The voltage (V)
        '''
        data = self.bus.read_i2c_block_data(ADDRESS, 0x00, 2)
        return int.from_bytes(bytes(data), 'big', signed=True) * UNIT

    def amplitude(self):
        '''
        Away from the rest (mV)
        '''
        return abs(self.read() - self.rest) * 1000

    def calibrate(self, duration):
        '''
        The rest : the mean of this time, and its noise (mV, the farthest from it)
        '''
        values = []
        end = time.monotonic() + duration
        while time.monotonic() < end:
            values.append(self.read())
            time.sleep(PERIOD)
        self.rest = sum(values) / len(values)
        return self.rest, max(abs(value - self.rest) for value in values) * 1000

    def peak(self, duration):
        '''
        The strongest shock of this time (mV)
        '''
        highest = 0.0
        end = time.monotonic() + duration
        while time.monotonic() < end:
            highest = max(highest, self.amplitude())
            time.sleep(PERIOD)
        return round(highest, 1)

    def close(self):
        try:
            self.bus.close()
        except OSError:
            pass


class Detector:
    '''
    The detection during a game (Raspberry.chtimiss). Its state shown : state().
    The sensor is read by a program of its own (read_shocks, another core of the Raspberry) : read
    by a thread of the game, it took the game 14 % of its time when it draws (a Pi 3), and was
    read 165 times a second only meanwhile (its turn waited for between those of the game). The
    game reads its shocks only
    '''

    def __init__(self, logs):
        self.logs = logs
        self.settings = load()
        self.process = None
        self.thread = None
        self.ready = False
        self.lock = threading.Lock()
        # The time of a shock not played yet
        self.shock = None
        self.ignored_until = 0.0
        # The darts out : until the next wait for a dart (True), then until this time
        self.takeout_pending = False
        self.takeout_until = 0.0
        # A dart is waited for (the main reading of a game)
        self.watching = False
        self.shown = None

    @property
    def running(self):
        return self.ready and self.process is not None

    def start(self, autodarts=False):
        '''
        A game starts : the sensor read, if its detection is on (not with Autodarts : its cameras
        read the darts out of the target)
        '''
        self.stop()
        self.settings = load()
        self.takeout_pending, self.takeout_until = False, 0.0
        self.shock, self.ignored_until = None, 0.0
        if not self.settings['enabled'] or autodarts:
            return
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        try:
            self.process = subprocess.Popen([sys.executable, '-u', '-m', 'include.cchtimiss', str(self.settings['threshold'])],    # pylint: disable=consider-using-with
                                            cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                            stderr=subprocess.STDOUT, text=True)
        except OSError as error:
            self.logs.error(f"ChtiMISS : its reading not started ({error})")
            self.process = None
            return
        self.thread = threading.Thread(target=self.listen, args=(self.process,), name='chtimiss', daemon=True)
        self.thread.start()

    def stop(self):
        '''
        Out of a game : the reading of the sensor stopped
        '''
        process, self.process = self.process, None
        self.ready = False
        self.watching = False
        if process is not None:
            process.terminate()
            try:
                process.wait(2)
            except subprocess.TimeoutExpired:
                process.kill()
        if self.thread is not None:
            self.thread.join(1)
            self.thread = None

    def listen(self, process):
        '''
        What the program of the sensor says : ready, a shock (its time, its amplitude), an error
        '''
        for line in process.stdout:
            words = line.split()
            if not words:
                continue
            if words[0] == 'shock' and len(words) == 3:
                moment, amplitude = float(words[1]), float(words[2])
                if moment >= self.ignored_until and self.armed(moment):
                    with self.lock:
                        if self.shock is None:
                            self.shock = (moment, amplitude)
            elif words[0] == 'ready':
                self.ready = True
                self.logs.info(f"ChtiMISS : on, {' '.join(words[1:])}, threshold {self.settings['threshold']} mV, "
                               f"takeout {self.settings['takeout']} s")
            else:
                self.logs.error(f"ChtiMISS : {line.strip()}")
        if process is self.process and self.ready:
            # (not stopped by the game, the sensor lost : said by it)
            self.logs.error("ChtiMISS : the reading of the sensor stopped")
        if process is self.process:
            self.ready = False

    def armed(self, now=None):
        '''
        Its shocks counted : the darts are not being taken out
        '''
        return not self.takeout_pending and (now or time.monotonic()) >= self.takeout_until

    def takeout(self):
        '''
        The turn of a player ended : the darts taken out from the next wait for a dart, during
        the time set
        '''
        if self.running:
            self.takeout_pending = True
            self.forget()

    def watch(self, watching):
        '''
        A dart is waited for (True) or not any more
        '''
        if watching and self.takeout_pending:
            self.takeout_pending = False
            self.takeout_until = time.monotonic() + self.settings['takeout']
        self.watching = watching

    def forget(self, during=0.0):
        '''
        A dart played (or the darts taken out) : its shock forgotten, and those of this time
        '''
        with self.lock:
            self.shock = None
        if during:
            self.ignored_until = max(self.ignored_until, time.monotonic() + during)

    def missed(self):
        '''
        A shock the target did not read in its time : (its time, its amplitude), the shock played.
        None : none, or its time not passed (the shock kept)
        '''
        if not self.running:
            return None
        now = time.monotonic()
        with self.lock:
            shock = self.shock
            if shock is None:
                return None
            if now - shock[0] > FORGOTTEN or not self.armed(now):
                self.shock = None
                return None
            if now - shock[0] < WINDOW:
                return None
            self.shock = None
        return shock

    def state(self):
        '''
        Shown during a game : None (nothing), ('ready', None) or ('wait', seconds left or None)
        '''
        if not self.running:
            return None
        if self.takeout_pending:
            return 'wait', None
        left = self.takeout_until - time.monotonic()
        if left > 0:
            return 'wait', int(left + 0.999)
        return 'ready', None

    def changed(self):
        '''
        Its state not the one shown : to show again
        '''
        state = self.state()
        if state == self.shown:
            return False
        self.shown = state
        return True


def read_shocks(threshold):
    '''
    The program of the sensor (Detector) : its shocks over the threshold told on its output
    (« shock <time> <mV> », the time of time.monotonic, the same for all the programs), until the
    game stops it or is gone
    '''
    try:
        sensor = Sensor()
        rest, noise = sensor.calibrate(0.3)
    except (ImportError, OSError) as error:
        print(f"no sensor at 0x{ADDRESS:02x} on the I2C bus {BUS} ({error})")
        return
    print(f"ready rest {rest:.4f} V, noise {noise:.1f} mV")
    parent = os.getppid()
    ignored_until, checked = 0.0, 0.0
    # A reading at each conversion (a reading lasts 0.6 ms on a Pi 3 : the time to wait after it
    # is shorter)
    following = time.monotonic()
    try:
        while True:
            value = sensor.read()
            amplitude = abs(value - sensor.rest) * 1000
            now = time.monotonic()
            if amplitude >= threshold:
                if now >= ignored_until:
                    ignored_until = now + DEBOUNCE
                    print(f"shock {now:.4f} {amplitude:.1f}")
            elif now >= ignored_until:
                sensor.rest += (value - sensor.rest) * DRIFT
            if now - checked > 1:
                checked = now
                if os.getppid() != parent:
                    return
            following = max(following + PERIOD, now)
            time.sleep(max(0.0, following - time.monotonic()))
    except OSError as error:
        print(f"sensor lost ({error})")
    finally:
        sensor.close()


_SHARED = None


def shared(logs):
    '''
    The detector of the game (one for all)
    '''
    global _SHARED    # pylint: disable=global-statement
    if _SHARED is None:
        _SHARED = Detector(logs)
    return _SHARED


if __name__ == '__main__':
    try:
        read_shocks(float(sys.argv[1]))
    except KeyboardInterrupt:
        pass
