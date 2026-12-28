#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import queue
import re
import sys
import time
import subprocess
from threading import Thread
import pygame

from include import cvideos
from include import cband
from include import cbuttonleds
from include import cautodarts
from include import cvoice
from include import cchtimiss
from include import cpaths
from include import cplatform
# The pins of the Raspberry ; on another computer (a PC with Linux, see cplatform) a stand-in
# which does nothing, and no pin is configured
if cplatform.has_gpio():
    from RPi import GPIO as gpio
else:
    from include import cgpio_none as gpio
from . import cgpio_extender
from . import cusbpads
from . import ccoins

MAX_GPIO = 27
# An input of the target refused so long (seconds) : left aside (see Raspberry.scan_setup_input)
INPUT_REFUSED_FOR = 2.0
# A button on a GPIO of the Raspberry : once per press (it came back every 86 ms while held :
# Ordinateur switched on and off as many times, its state left to chance). Those which move
# or set something repeat when held, as a key of a keyboard
GPIO_REPEAT = ('PIN_UP', 'PIN_DOWN', 'PIN_LEFT', 'PIN_RIGHT', 'PIN_PLUS', 'PIN_MINUS', 'PIN_VOLUME_UP', 'PIN_VOLUME_DOWN')
GPIO_REPEAT_DELAY = 0.5
GPIO_REPEAT_RATE = 0.15
# Held longer : stuck (left aside until released)
GPIO_STUCK = 10
# A mouse event this soon after a finger : the one the system makes for the finger (s). The
# system moves its pointer again 0.75 s after a finger is lifted (measured)
FINGER_MOUSE = 2.0
# The only keys which may repeat while they are held (the screens of the journey, the editors : see
# pygame.key.set_repeat) : those which move or adjust
REPEATED_KEYS = frozenset((pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN, pygame.K_PAGEUP, pygame.K_PAGEDOWN,
                           pygame.K_PLUS, pygame.K_MINUS, pygame.K_EQUALS, pygame.K_KP_PLUS, pygame.K_KP_MINUS))
# A motion of the mouse shows the pointer if no finger comes within this time (s) : under X11
# each touch first moves the pointer of the system, as a mouse not marked as a touch, just
# before the finger (measured with a touchscreen : the same millisecond)
POINTER_DELAY = 0.3
# A mouse at rest this long (s) : its pointer hidden
MOUSE_REST = 5
# pylint: disable=no-member
USEREVENT = pygame.USEREVENT
# Events telling that the content of the window must be sent again (names depend on the
# version of pygame)
WINDOW_REDRAW_EVENTS = tuple(getattr(pygame, name) for name in
                             ('VIDEOEXPOSE', 'WINDOWEXPOSED', 'WINDOWSIZECHANGED', 'WINDOWSHOWN', 'WINDOWRESTORED')
                             if hasattr(pygame, name))
# pylint: enable=no-member

gamecontext = {
          'escape' : 'GAMEBUTTON'
         ,'space' : 'PLAYERBUTTON'
         ,'+' : 'VOLUME-UP'
         ,'-' : 'VOLUME-DOWN'
         ,'[+]' : 'VOLUME-UP'
         ,'[-]' : 'VOLUME-DOWN'
         ,'b' : 'BACKUPBUTTON'
         ,'j' : 'JOKER'
         ,'c' : 'CHEAT'
         ,'m' : 'MISS'
         ,'p' : 'BACK'
         ,'x' : 'DEBUG'
         ,'g' : 'GAMEBUTTON'
         ,'u' : 'VOLUME-MUTE'
         }

numbers = {
         '0' : '0'
        ,'1' : '1'
        ,'2' : '2'
        ,'3' : '3'
        ,'4' : '4'
        ,'5' : '5'
        ,'6' : '6'
        ,'7' : '7'
        ,'8' : '8'
        ,'9' : '9'
        }

shiftnumbers = {
         'world 64' : '0'
        ,'0'        : '0'
        ,'&'        : '1'
        ,'1'        : '1'
        ,'world 73' : '2'
        ,'"'        : '3'
        ,'3'        : '3'
        ,"'"        : '4'
        ,"4"        : '4'
        ,'('        : '5'
        ,'5'        : '5'
        ,'-'        : '6'
        ,'6'        : '6'
        ,'world 72' : '7'
        ,'_'        : '8'
        ,'8'        : '8'
        ,'world 71' : '9'
        }

shiftalpha = {
         'world 64' : 'à',
         'world 71' : 'ç',
         'world 72' : 'è',
         'world 73' : 'é',
         ';':'.'
        }

shiftmath = {
        ':':':',
        '=':'+'
        }

buttons_list = ['NEXTPLAYER', 'BACK', 'GAMEBUTTON', 'VALIDATE', 'CANCEL', 'UP',
            'DOWN', 'LEFT', 'RIGHT', 'PLUS', 'MINUS', 'VOLUME_UP',
            'VOLUME_DOWN', 'VOLUME_MUTE', 'MISSDART', 'SHOCKSENSOR', 'CPTPLAYER']

events_list = {
         'LIGHT_FLASH': 1,
         'LIGHT_CELEBRATION': 2,
         'LIGHT_CELEBRATION2': 3,
         'STROBE': 4,
         'EVENT': 5,
         'SOUND': 6,
         'DMD': 7
#         'SCREEN': 7
         }

SCREENSAVER = True
try:
    subprocess.Popen(['xscreensaver-command', '-deactivate'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
except:
    SCREENSAVER = False
    
def wake_up(video_process, sound_process):
    '''
    In order to wake-up from screen saver and stop running video
    '''

    if video_process is not None:
        # Stop running video
        try:
            cvideos.stop_player(cvideos.find_player(), video_process)
        except Exception as error:
            print(f"exception is {error}")

    if SCREENSAVER:
        try:
            subprocess.Popen(['xscreensaver-command', '-deactivate'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as error:
            # Maybe xscreensaver is not installed
            print(f"exception is {error}")

    if sound_process is not None:
        try:
            sound_process.stop()
        except Exception as error:
            print(f"exception is {error}")

####################
# New Fresh class that handle raspberry GPIO created by Remi D. (Reredede)
####################

class Craspberry():
    """
    Raspberry class
    """
    def __init__(self, logs, config, conf_target_led, event, t_event=None):
        """
        Init class
        """
        self.logs = logs
        # Keys pressed, their release not read yet (see keyboard_mouse)
        self.keys_down = set()
        self.shift = False
        self.config = config
        self.event = event

        # Usefull for GPIO usage
        gpio.setwarnings(False)
        gpio.setmode(gpio.BCM)

        # Leds configuration
        self.pin_stripled = 0
        self.nbr_stripled = 0
        self.bri_stripled = 0.5
        self.pin_targetled = 0
        self.nbr_target_leds = 0
        self.bri_targetled = 0.5
        self.leds = config.leds
        self.conf_target_led = conf_target_led
        self.target_leds = ""
        self.target_leds_blink = ""

        # Inputs/Outputs
        self.inputs = []
        self.outputs = []
        # The inputs of the target set up for the scan of the game (pull-down), and those refused
        # since when (see scan_setup_input)
        self.inputs_ready = set()
        self.inputs_refused = {}

        # For target detection : S12 = 1310 (13 = in / 10 = out)
        self.keys = {}
        # For button detection : NEXTPLAYER / MISSDART ...
        self.pins = {}

        # MCP buttons
        self.buttons = config.config['Raspberry']
        # List of outputs
        self.conf_outputs = config.config['Raspberry_BoardPinsOuts']
        # List of inputs
        self.conf_inputs = config.config['Raspberry_BoardPinsIns']

        self.newresolution = []
        self.banned_gpio = None

        # Target read by its own process (see ctarget_reader.py). Without it, the target
        # is scanned in the loop of listen_inputs, as before
        self.target_reader = None
        # Where the last input came from (read_inputs)
        self.input_source = None
        self.target_darts = queue.Queue()
        self.pending_dart = None
        # The segment (or button) read by wait_while where the target has no reader (GranBoard, the
        # matrix of the Raspberry scanned), with the time of its contact : given first to read_inputs
        self.pending_target = None
        # Time of the contact of the last dart read (time.monotonic, None : unknown, a key), and
        # of the last move of the segments to hit (games played against time, see targets_changed)
        self.dart_time = None
        self.targets_time = None

        # The pins of the Raspberry (target matrix, buttons on GPIO) ; none on another computer :
        # the darts come from Autodarts or a target plugged by USB, the buttons from USB pads
        pins_usable = cplatform.has_gpio()
        if config.file_exists:
            # Apply configuration
            for pin_gpio in [pin for pin in self.conf_inputs.values() if pin != '' and pins_usable]:
                self.set_inputs(pin_gpio)

            for pin_gpio in [pin for pin in self.conf_outputs.values() if pin != '' and pins_usable]:
                self.set_outputs(pin_gpio)

            # Compute number of leds on target
            for key, value in self.conf_target_led.items():
                for led in value.split(','):
                    if led != '' and int(led) >= self.nbr_target_leds:
                        self.nbr_target_leds = int(led) + 1

            for key, value in self.leds.items():
                if key == 'pin_stripled':
                    self.pin_stripled = int(value)
                elif key == 'nbr_stripled':
                    self.nbr_stripled = int(value)
                elif key == 'bri_stripled':
                    self.bri_stripled = float(value)
                elif key == 'pin_targetled':
                    self.pin_targetled = int(value)
                elif key == 'bri_targetled':
                    self.bri_targetled = float(value)

            for segment in config.config['SectionKeys']:
                if config.config['SectionKeys'][segment] == '':
                    continue
                if segment in config.GPIO_BUTTONS_CONFIG:
                        if not pins_usable:
                            continue
                        pin = int(config.config['SectionKeys'][segment])
                        if not 0 < pin <= MAX_GPIO:
                            self.logs.error(f"Unexpected GPIO pin : {config.config['SectionKeys'][segment]}")
                        elif pin in self.busy_gpio():
                            # A pin of the matrix of the target (or of the LED, of another button) : its
                            # button would be pressed by the darts of this column, and the target scan
                            # disturbed (as gpio_buttons does for [Raspberry])
                            self.logs.error(f"GPIO {pin} of the button {segment} already used : left aside")
                        else:
                            self.pins[segment] = pin
                elif segment in config.default_SectionKeys:
                    self.keys[config.config['SectionKeys'][segment]] = segment
                else:
                    self.logs.error(f"Unknown {segment} configuration in [SectionKeys]")

            if pins_usable:
                # Buttons of [Raspberry] on a GPIO of the Raspberry rather than an input of an MCP
                # board (Paramétrage des boutons et toys)
                self.pins.update(self.gpio_buttons(self.buttons))
                # Before reset_gpio : the pins of the target must stay free for the reader
                self.start_target_reader()
                self.reset_gpio()

        from include import ci2c    # pylint: disable=import-outside-toplevel
        # The MCP23017 boards are on the I2C bus of the Raspberry : none on another computer
        self.gpio = cgpio_extender.Gpio_extender(self.logs, self.buttons,
                                                 use_i2c=pins_usable and not ci2c.pins_reserved(config))
        # Pads of keys and knobs plugged in USB (Paramètres > Pavés USB)
        self.usb_pads = cusbpads.shared(self.logs)
        # Autodarts (its cameras read the darts, Paramètres > Autodarts) : its darts read as those
        # of the target. autodarts_waiting : the game waits for Joueur suivant (set by the main
        # loop) ; darts_per_turn : the darts of a turn of the game played
        self.autodarts = cautodarts.shared(self.logs)
        self.autodarts_waiting = False
        self.darts_per_turn = 3
        # Asked while a dart is waited for : a key for the game, or None (raspydarts.py)
        self.on_game = None
        # The voice (Paramètres > Commande vocale) : its commands read as keys in a game
        self.voice = cvoice.shared(self.logs)
        if self.autodarts.settings.get('enabled') and self.autodarts.thread is None:
            interior = config.get_value('SectionAdvanced', 'interior', False)
            self.autodarts.configure(interior=interior is True or str(interior) == 'True')
        # Coin acceptor (Paramétrage > Monnayeur) ; on_coins : its strip of credits drawn again
        self.coins = ccoins.shared(self.logs, self.gpio)
        self.on_coins = None
        # ChtiMISS (Paramètres > ChtiMISS) : a piezo sensor counts the darts out of the target ;
        # on_chtimiss : its state drawn again (the bottom right of the screen of the game)
        self.chtimiss = cchtimiss.shared(self.logs)
        self.chtimiss_played = False
        self.on_chtimiss = None
        # LED of the buttons (Paramétrage > LED des boutons) : their states out of games and in
        # a game, their blinking ; in_game : set by the main loop
        self.button_leds = cbuttonleds.load(self.logs)
        self.in_game = False
        # State asked by the game, state given (after the settings), threads of blinking
        self.led_asked = {}
        self.led_wanted = {}
        self.led_threads = {}

        # Init MCP according to configuration

        self.set_io(self.buttons)
        self.play_sound = None
        # Target read only once the intro video is finished (see cscreen.show)
        self.target_enabled = True
        self.intro_end_event = None
        self.on_intro_end = None
        # Buttons of the music player : done by it (Screen.music_button)
        self.on_music = None
        # The emotes of the online games (include/cemotes.py), given by the screen
        self.emotes = None
        self.gpio_arrows = set()
        # Animated background of the menus (include/cbganim.py) : its turn at each turn of the
        # reading ; True : the screen shown must be drawn again ('resize')
        self.on_idle = None
        # Mode capture (Exporter le thème vers RaspyHub, include/ccapture.py) : its keys (F1,
        # Print Screen, Escape, Valider held) taken here, whatever the screen shown
        self.capture = None
        # Inputs given by the game itself (the pages of the menus drawn for their captures) : a
        # key returned, or a function called (a capture of the screen shown)
        self.scripted = []
        # Button pressed while a screen was drawing, kept for the next reading (see button_waiting)
        self.ahead = []
        self.send_insult = None
        self.t_event = t_event
        self.sleep = False
        self.old_detection = bool(config.config['SectionAdvanced']['richard-mode'])

    def set_intro_end(self, event_type, method):
        """
        Method called by the main loop when the intro video is finished
        """
        self.intro_end_event = event_type
        self.on_intro_end = method

    def set_play_sound(self, method):
        """
        In order to play sound from here
        """
        self.play_sound = method

    def set_send_insult(self, method):
        """
        In order to send text to DMD
        """
        self.send_insult = method

    def get_max_gpio():
        """
        Get max(GPIO)
        """
        return MAX_GPIO

    def start_target_reader(self):
        """
        Launch the target reader. A dart closes its contact 1.1 to 3.7 ms only : scanned
        here once per turn of listen_inputs (every 3 ms under Trixie), short contacts
        were missed. The reader sleeps until the kernel signals a contact, in its own
        process : darts are caught even while the game draws or plays a sound.
        """
        if not self.inputs or not self.outputs:
            return
        script = os.path.join(cpaths.ROOT_DIR, 'include', 'ctarget_reader.py')
        command = [sys.executable, '-u', script,
                   '--lines', ','.join(str(pin) for pin in self.inputs),
                   '--columns', ','.join(str(pin) for pin in self.outputs)]
        try:
            process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True, bufsize=1)
            # "READY" once the pins are reserved. Nothing if the reader fails (library
            # missing, pins already used) : its error is in the log of the game
            answer = process.stdout.readline().strip()
        except OSError as error:
            self.logs.error(f"Target reader not started : {error}")
            return
        if answer != 'READY':
            process.kill()
            self.logs.error("Target reader not started : the target is scanned by the game")
            return
        self.target_reader = process
        Thread(target=self.receive_darts, args=(process,), daemon=True).start()
        self.logs.info(f"Target read by its own process ({len(self.inputs)} inputs, {len(self.outputs)} outputs)"
                       f"{self.reader_real_time(process.pid)}")

    def reader_real_time(self, pid):
        """
        The reader in real time (SCHED_FIFO 20, sudo) : busy processors (the webcam : its pictures scaled
        by ffmpeg) woke it up to 6 ms late on a Pi 3, after the contact of the dart (1.1 to 3.7 ms) :
        darts lost ; at most 0.4 ms in real time. Its text for the log
        """
        try:
            done = subprocess.run(['sudo', '-n', 'chrt', '-a', '-f', '-p', '20', str(pid)], capture_output=True,
                                  text=True, timeout=5, check=False)
        except (OSError, subprocess.SubprocessError) as error:
            return f", not in real time ({error})"
        if done.returncode != 0:
            return f", not in real time ({(done.stderr or '').strip()[:120]})"
        return ", in real time"

    def receive_darts(self, process):
        """
        Thread : darts sent by the reader, one per line : its code and the time of its contact
        ("2610 123456789012", time.monotonic_ns)
        """
        for line in process.stdout:
            fields = line.split()
            if fields and fields[0] == 'LOST':
                # (a contact too short or bouncing : its column not found, the dart not played)
                line_pin, contact, searches, wake = (fields[1:] + ['?', '?', '?', '?'])[:4]
                self.logs.warning(f"Target : dart lost on input GPIO {line_pin} (contact {contact} ms, {searches} searches, "
                                  f"reader woken {wake} ms after the contact)")
                continue
            if fields and fields[0] == 'HELD':
                # (a dart keeps its segment pressed : the others of its input are not read meanwhile)
                self.logs.warning(f"Target : contact {' '.join(fields[1:2])} still closed after the dart")
                continue
            if fields:
                try:
                    contact = int(fields[1]) / 1e9
                except (IndexError, ValueError):
                    contact = time.monotonic()
                self.target_darts.put((fields[0], contact))
        if self.target_reader is process:
            # The reader stopped by itself : the game scans the target again
            self.logs.error("Target reader stopped : the target is scanned by the game")
            self.target_reader = None
            self.setup_target_pins()

    def stop_target_reader(self):
        """
        Stop the reader : its pins are configured again by the wiring assistant
        """
        process = self.target_reader
        if process is None:
            return
        self.target_reader = None
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()

    def take_dart(self):
        """
        Code of the next dart sent by the reader, None if none ; the time of its contact in
        dart_time
        """
        if self.pending_dart is not None:
            dart, self.pending_dart = self.pending_dart, None
        else:
            try:
                dart = self.target_darts.get_nowait()
            except queue.Empty:
                return None
        code, self.dart_time = dart
        return code

    @staticmethod
    def gpio_number(value):
        """
        A button of [Raspberry] on a GPIO of the Raspberry : GPIO9 (or 9, as the old pydarts.cfg)
        gives 9 ; None : an input of an MCP board (B0), nothing, or not a GPIO of the Raspberry
        """
        text = str(value or '').strip().upper()
        if text.startswith('GPIO'):
            text = text[4:].strip()
        if text.isdigit() and 2 <= int(text) <= MAX_GPIO:
            return int(text)
        return None

    def busy_gpio(self):
        """
        The GPIO of the Raspberry already used : the target, the LED, the buttons of [SectionKeys],
        the I2C bus of the MCP boards (2, 3) when one is plugged
        """
        used = set()
        for pin in list(self.inputs) + list(self.outputs):
            try:
                used.add(int(pin))
            except (TypeError, ValueError):
                pass
        # The LED of the target and the strip, as the configuration gives them (its keys in capitals)
        leds = {str(key).upper(): value for key, value in (self.config.config.get('Raspberry_Leds') or {}).items()}
        for key in ('PIN_STRIPLED', 'PIN_TARGETLED'):
            try:
                pin = int(str(leds.get(key) or 0).strip() or 0)
            except ValueError:
                pin = 0
            if pin:
                used.add(pin)
        for key, pin in self.pins.items():
            if not str(key).startswith('PIN_'):
                used.add(int(pin))
        # The inputs of the coin acceptor on a GPIO (Paramétrage > Monnayeur)
        coins = getattr(self, 'coins', None)
        if coins is not None:
            for setting in ccoins.INPUTS:
                pin = self.gpio_number(coins.settings.get(setting))
                if pin is not None:
                    used.add(pin)
        # An MCP board plugged, or inputs of one given to buttons : its I2C bus
        mcp_inputs = any(re.fullmatch(r'[A-D][0-7]', str(value or '').strip().upper()) for value in (self.buttons or {}).values())
        if mcp_inputs or getattr(getattr(self, 'gpio', None), 'mcp1', None) is not None:
            used.update((2, 3))
        return used

    def gpio_buttons(self, buttons):
        """
        The buttons of [Raspberry] given a GPIO of the Raspberry : {PIN_NEXTPLAYER : 9} (read as
        those of [SectionKeys], see read_buttons) ; a GPIO already used is left aside
        """
        found = {}
        used = self.busy_gpio()
        for key, value in (buttons or {}).items():
            name = str(key).upper()
            pin = self.gpio_number(value)
            if not name.startswith('PIN_') or pin is None:
                continue
            if pin in used or pin in found.values():
                self.logs.error(f"GPIO {pin} of the button {name} already used : left aside")
                continue
            found[name] = pin
        if found:
            self.logs.info(f"Buttons on GPIO : {', '.join(f'{name} {pin}' for name, pin in found.items())}")
        return found

    def apply_gpio_buttons(self, buttons):
        """
        The buttons of [Raspberry] on GPIO changed (Paramétrage des boutons et toys) : read at once
        """
        if not cplatform.has_gpio():
            return
        for key in [key for key in self.pins if str(key).startswith('PIN_')]:
            del self.pins[key]
        for name, pin in self.gpio_buttons(buttons).items():
            try:
                gpio.setup(pin, gpio.IN, pull_up_down=gpio.PUD_UP)
                self.pins[name] = pin
            except Exception as error: # pylint: disable=broad-except
                self.logs.error(f"GPIO {pin} ({name}) not usable, button left aside : {error}")

    def drop_darts(self, reason):
        """
        The darts read by the reader and not taken yet : forgotten (those planted while the darts
        are taken out, « Retirez vos fléchettes » : they went to the next player)
        """
        dropped = []
        if self.pending_dart is not None:
            dropped.append(self.pending_dart[0])
            self.pending_dart = None
        if self.pending_target is not None:
            dropped.append(self.pending_target[0])
            self.pending_target = None
        while True:
            try:
                dropped.append(self.target_darts.get_nowait()[0])
            except queue.Empty:
                break
        if dropped:
            self.logs.info(f"Target : {len(dropped)} dart(s) read {reason}, not played ({' '.join(str(code) for code in dropped)})")
        return dropped

    def wait_dart(self, delay):
        """
        Wait for a dart at most delay seconds, instead of looping for nothing.
        The dart is kept for take_dart
        """
        if self.pending_dart is None:
            try:
                self.pending_dart = self.target_darts.get(timeout=delay)
            except queue.Empty:
                pass

    def hold(self, delay):
        """
        Keep what is shown (the name of the next player) delay seconds at most : a dart
        or a key cuts it, like the animations. The dart is kept for the game. Without the
        reader, the target could not be watched meanwhile : nothing is held
        """
        if self.target_reader is None:
            return
        end = time.monotonic() + delay
        while self.pending_dart is None and time.monotonic() < end:
            self.wait_dart(min(0.05, max(0, end - time.monotonic())))
            pygame.event.pump()
            if pygame.event.peek((pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN)):
                break

    def wait_while(self, condition, longest):
        """
        Wait while condition() is true, longest seconds at most : a dart, a key, a click or a button of
        the borne cuts it (like hold). The dart and the button are kept for the game, the key and the
        click are not read. Without
        the reader of the target (GranBoard, the matrix of the Raspberry scanned), the target is
        read here, at each pass : its dart is kept the same (pending_target), a button of
        GranBoard (BTN_...) is an input.
        'dart' or 'input' (a key, a click, a button) : what cut it ; None : the end of the condition or of the time
        """
        end = time.monotonic() + longest
        while condition() and time.monotonic() < end:
            if self.pending_dart is not None or self.pending_target is not None:
                return 'dart'
            if self.target_reader is not None:
                self.wait_dart(0.05)
            elif self.target_enabled:
                self.dart_time = None
                value = self.read_target()
                if value:
                    self.pending_target = (value, self.dart_time)
                    return 'input' if str(value).startswith('BTN_') else 'dart'
                time.sleep(0.02)
            else:
                time.sleep(0.05)
            pygame.event.pump()
            if pygame.event.peek((pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN)):
                return 'input'
            # A button of the borne (GPIO, MCP, pad of USB) : kept for the next reading (Retour pressed
            # during the intro : the game left as soon as it is cut, not once it is over)
            if self.button_waiting():
                return 'input'
        return 'dart' if (self.pending_dart is not None or self.pending_target is not None) and condition() else None

    def setup_target_pins(self):
        """
        Pins of the target, when the game scans it
        """
        # A pin kept by the system (GPIO 2 / 3 with the I2C bus on...) : left aside, the
        # rest of the target read, the game goes on
        self.inputs_ready.clear()
        for pins, direction in ((self.inputs, gpio.IN), (self.outputs, gpio.OUT)):
            for pin in list(pins):
                try:
                    gpio.setup(pin, direction)
                except Exception as error: # pylint: disable=broad-except
                    self.logs.error(f"GPIO {pin} of the target not usable, left aside : {error}")
                    pins.remove(pin)

    def reset_gpio(self):
        """
        Init target's GPIO
        """
        if self.target_reader is None:
            self.setup_target_pins()

        for pin in [pin for pin in self.pins]:
            # default : NO button, connected between GPIO and GND
            if 0 < int(self.pins[pin]) <= MAX_GPIO:
                self.logs.debug(f"GPIO {pin} set to input NC")
                try:
                    gpio.setup(self.pins[pin], gpio.IN, pull_up_down=gpio.PUD_UP)
                except Exception as error: # pylint: disable=broad-except
                    # A pin kept by the system (GPIO 2 / 3 with the I2C bus on...) : this
                    # button left aside, the game goes on
                    self.logs.error(f"GPIO {self.pins[pin]} ({pin}) not usable, button left aside : {error}")
                    del self.pins[pin]

    def init_gpio(self, pins, direction):
        """
        Init GPIO
        Used for initial configuration
        """
        # The wiring assistant scans the target itself, on the pins it is given
        self.stop_target_reader()
        self.inputs_ready.clear()
        for pin in pins:
            try:
                if direction == 'OUT':
                    gpio.setup(int(pins[pin]), gpio.OUT)
                else:
                    gpio.setup(int(pins[pin]), gpio.IN)
            except Exception as error: # pylint: disable=broad-except
                self.logs.error(f"GPIO {pins[pin]} not usable : {error}")

    def set_inputs(self, pin_gpio):
        """
        Set inputs configuration
        Used for initial configuration
        Required for target detection
        """
        if pin_gpio != '' and 0 < int(pin_gpio) <= MAX_GPIO:
            self.inputs.append(int(pin_gpio))

    def set_outputs(self, pin_gpio):
        """
        Set outputs configuration
        Used for initial configuration
        Required for target detection
        """
        if pin_gpio != '' and 0 < int(pin_gpio) <= MAX_GPIO:
            self.outputs.append(int(pin_gpio))

    def set_buttons_conf(self, conf_buttons):
        """
        Set buttons configuration
        Used for initial configuration
        """
        for key in conf_buttons:
            self.buttons[key] = conf_buttons[key]

    def set_keys_conf(self, conf_keys):
        """
        Set keys configuration
        Used for initial configuration
        """
        for key in conf_keys:
            self.keys[conf_keys[key]] = key
        # Saved with the configuration (the calibration of the wizard was lost)
        if 'SectionKeys' not in self.config.config:
            self.config.config['SectionKeys'] = self.config.init_section('SectionKeys')
        self.config.set_config('SectionKeys', conf_keys)

    def set_inputs_conf(self, conf_inputs):
        """
        Set input pin's configuration
        Used for initial configuration
        """
        for key in conf_inputs:
            self.conf_inputs[key] = conf_inputs[key]
            self.config.inputs[key] = conf_inputs[key]

        self.logs.debug(f"conf_inputs[key]={conf_inputs[key]}")
        self.logs.debug(f"self.conf_inputs[key]={self.conf_inputs[key]}")
        self.logs.debug(f"self.config.inputs[key]={self.config.inputs[key]}")

    def set_outputs_conf(self, conf_outputs):
        """
        Set output pin's configuration
        """
        for key in conf_outputs:
            self.conf_outputs[key] = conf_outputs[key]
            self.config.outputs[key] = conf_outputs[key]

    def set_leds_conf(self, config_leds):
        """
        Set leds configuration
        """
        self.pin_stripled = int(config_leds['PIN_STRIPLED'])
        self.nbr_stripled = int(config_leds['NBR_STRIPLED'])
        self.bri_stripled = int(config_leds['BRI_STRIPLED'])
        self.pin_targetled = int(config_leds['PIN_TARGETLED'])
        self.bri_targetled = int(config_leds['BRI_TARGETLED'])

        self.config.config['Raspberry_Leds'] = config_leds

    def set_io(self, buttons):
        """
        set buttons
        """
        return self.gpio.set_io(buttons)

    def set_target_leds(self, valeur):
        """
        Set target leds values
        """
        self.target_leds = valeur

    def set_target_leds_blink(self, valeur):
        """
        Set target leds to blink
        """
        self.target_leds_blink = valeur

    def gpio_flush(self):
        """
        Flush GPIO values
        """
        self.inputs_ready.clear()
        gpio.cleanup()

    def test_target(self):
        """
        Test GPIO inputs (Target's)
        """
        if self.target_reader is not None:
            code = self.take_dart()
            if code is None:
                return []
            if self.keys.get(code) is None:
                return [1, f'ERREUR : Code : {code}']
            return [0, self.keys[code]]

        gpio_input = []
        # Read segments (S1, D2, T4...)
        if self.inputs and self.outputs:
            for pinout in self.outputs:
                gpio.output(pinout, gpio.HIGH)

                for pinin in self.inputs:
                    gpio.setup(pinin, gpio.IN, pull_up_down=gpio.PUD_DOWN)
                    if gpio.input(pinin):
                        gpio_input.append(f"{pinin}{pinout}")

                gpio.output(pinout, gpio.LOW)

        if gpio_input:
            # Return all possible values
            segments = []
            if self.keys.get(gpio_input[0], None) is not None:
                segments = [self.keys.get(gpio_input[0])]

            if len(segments) == 0:
                return [1, f'ERREUR : Code : {gpio_input[0]}']
            if len(segments) > 1:
                return [2, f"ATTENTION : {'/'.join(segments)}"]
            return [0, segments[0]]

        return gpio_input

    def read_target(self, raw=False):
        """
        Read GPIO inputs (Target's) : the segment, or the code of the contact ("2410") if
        raw (wizard of the target : no segment is known yet)
        """
        if self.target_reader is not None:
            code = self.take_dart()
            return code if raw else self.keys.get(code, None)

        gpio_input = None
        # Read segments (S1, D2, T4...)
        if self.inputs and self.outputs:
            # Make GPIO readable and value is False / Down / 0
            #for pinin in self.inputs:
            #    gpio.setup(pinin, gpio.IN, pull_up_down=gpio.PUD_DOWN)

            # Force output to False / Down / 0
            #gpio.output(self.outputs, gpio.LOW)

            # Each pin through scan_output / scan_input : a pin the system refuses (GPIO 2 / 3
            # with the I2C bus on, a pin taken by another program...) is set up again, else left
            # aside and told in the log ; the game goes on (it stopped there : issue 12)
            if self.old_detection:
                for pinout in list(self.outputs):
                    if not self.scan_output(pinout, gpio.HIGH):
                        continue

                    for pinin in list(self.inputs):
                        if self.scan_input(pinin, setup=True):
                            gpio_input = f'{pinin}{pinout}'

                    self.scan_output(pinout, gpio.LOW)
            else:
                # Make GPIO readable and value is False / Down / 0 : once (it was at each pass ;
                # under Trixie each setup frees the pin a moment, see scan_setup_input)
                for pinin in list(self.inputs):
                    if pinin not in self.inputs_ready:
                        self.scan_setup_input(pinin)

                # Force output to False / Down / 0
                for pinout in list(self.outputs):
                    self.scan_output(pinout, gpio.LOW)

                for pinout in list(self.outputs):
                    if not self.scan_output(pinout, gpio.HIGH):
                        continue

                    for pinin in list(self.inputs):
                        if self.scan_input(pinin):
                            gpio_input = f'{pinin}{pinout}'

                    self.scan_output(pinout, gpio.LOW)

        if gpio_input is not None:
            self.dart_time = time.monotonic()
        return gpio_input if raw else self.keys.get(gpio_input, None)

    def targets_changed(self):
        """
        The segments to hit moved (games played against time : Balltrap...) : a dart whose
        contact came before was thrown at the previous ones (see dart_before_targets_changed)
        """
        self.targets_time = time.monotonic()

    def dart_before_targets_changed(self):
        """
        The last dart read landed before the last move of the segments to hit : it was
        waiting while the game moved them (about 100 ms of work at each move on a Pi 3). False
        when unknown (a key, no move)
        """
        return self.dart_time is not None and self.targets_time is not None and self.dart_time < self.targets_time

    def scan_output(self, pin, value):
        """
        An output of the target set (scan of the game) : set up again once if refused, else
        left aside. True : set
        """
        try:
            gpio.output(pin, value)
            return True
        except Exception: # pylint: disable=broad-except
            try:
                gpio.setup(pin, gpio.OUT)
                gpio.output(pin, value)
                return True
            except Exception as error: # pylint: disable=broad-except
                self.logs.error(f"GPIO {pin} of the target not usable as an output, left aside : {error}")
                if pin in self.outputs:
                    self.outputs.remove(pin)
                return False

    def scan_setup_input(self, pin):
        """
        An input of the target made readable (pull-down), else left aside. True : done. A refusal
        is tried again at the next passes ("GPIO busy" : under Trixie, setup frees the pin then
        takes it again, another reading of it in between is refused) ; left aside only when it
        lasts (a pin kept by the system : GPIO 2 / 3 with the I2C bus on...). It was left aside at
        the first refusal : in the wizard, the target lost its inputs one by one
        """
        try:
            gpio.setup(pin, gpio.IN, pull_up_down=gpio.PUD_DOWN)
            self.inputs_ready.add(pin)
            self.inputs_refused.pop(pin, None)
            return True
        except Exception as error: # pylint: disable=broad-except
            self.inputs_ready.discard(pin)
            if pin not in self.inputs_refused:
                self.inputs_refused[pin] = time.monotonic()
                self.logs.warning(f"GPIO {pin} of the target refused ({error}) : tried again")
            if time.monotonic() - self.inputs_refused[pin] < INPUT_REFUSED_FOR:
                return False
            self.logs.error(f"GPIO {pin} of the target not usable as an input, left aside : {error}")
            self.inputs_refused.pop(pin, None)
            if pin in self.inputs:
                self.inputs.remove(pin)
            return False

    def scan_input(self, pin, setup=False):
        """
        An input of the target read (setup : made readable first), 0 if it cannot be
        """
        if setup and not self.scan_setup_input(pin):
            return 0
        try:
            return gpio.input(pin)
        except Exception: # pylint: disable=broad-except
            if not setup and self.scan_setup_input(pin):
                try:
                    return gpio.input(pin)
                except Exception as error: # pylint: disable=broad-except
                    self.logs.error(f"GPIO {pin} of the target not readable, left aside : {error}")
                    if pin in self.inputs:
                        self.inputs.remove(pin)
            return 0

    def arrows_held(self):
        ''' The buttons of the arrows pressed now (two together : include/cemotes.py) '''
        return {name.replace('PIN_', 'BTN_') for name in self.gpio_arrows | set(getattr(self.gpio, 'arrows_held', ()))}

    def read_buttons(self):
        """
        Read GPIO (Button's) : a button once when pressed (GPIO_REPEAT : again when held)
        """
        gpio_read = None
        p_key = None
        self.gpio_arrows = set()
        for key in list(self.pins):
            try:
                level = gpio.input(self.pins[key])
            except Exception as error: # pylint: disable=broad-except
                # A pin the system refuses : this button left aside, the game goes on
                self.logs.error(f"GPIO {self.pins[key]} ({key}) not readable, button left aside : {error}")
                del self.pins[key]
                continue
            # (the shock sensor : SHOCKSENSOR of old, PIN_MISSDART as the wizard learns it)
            shock = key in ('SHOCKSENSOR', 'PIN_MISSDART')
            if ((level == gpio.LOW and not shock)
                or
                (shock and level == gpio.HIGH)):
                # NO Button pressed (connected between GPIO and GND)
                # NC Piezzo case (connected between GPIO and +5V)
                if key != self.banned_gpio:
                    gpio_read = key
                    if key in ('PIN_UP', 'PIN_DOWN', 'PIN_LEFT', 'PIN_RIGHT'):
                        self.gpio_arrows.add(key)
                else:
                    p_key = key


        now = time.monotonic()
        if gpio_read is None:
            if p_key is None:
                self.banned_gpio = None
            self.gpio_held = None
            return None
        if gpio_read != getattr(self, 'gpio_held', None):
            # Pressed now : given once
            self.gpio_held, self.gpio_since, self.gpio_next = gpio_read, now, now + GPIO_REPEAT_DELAY
            return gpio_read.replace('PIN_', 'BTN_')
        if now - self.gpio_since > GPIO_STUCK:
            self.banned_gpio, self.gpio_held = gpio_read, None
            self.logs.warning(f"Gpio {gpio_read} is banned (held {GPIO_STUCK} s) !")
            return None
        if gpio_read in GPIO_REPEAT and now >= self.gpio_next:
            self.gpio_next = now + GPIO_REPEAT_RATE
            return gpio_read.replace('PIN_', 'BTN_')
        return None

    def test_buttons(self):
        """
        Return list of pressed buttons or key pressed if any
        Used in Test Buttons Menu
        """

        if self.gpio is None:
            return 'nogpio'

        key_pressed = None

        pygame.time.set_timer(USEREVENT, 0)
        pygame.time.set_timer(USEREVENT, 10000)

        while True:

            key_pressed = self.gpio.test_entries()

            if len(key_pressed) > 0:
                self.logs.debug(f"Input debug (MCP) : {key_pressed}")
                pygame.time.set_timer(USEREVENT, 0)
                return key_pressed

            key_pressed = self.read_buttons()
            if key_pressed is not None:
                self.logs.debug(f"Input debug (GPIO) : {key_pressed}")
                pygame.time.set_timer(USEREVENT, 0)
                return ('gpio', key_pressed)
            # The pads of USB (keys, knobs) : shown too, not left waiting (read after the test,
            # they moved the selection of the screen before)
            self.usb_pads.context = 'menus'
            key_pressed = self.usb_pads.take()
            if key_pressed:
                self.logs.debug(f"Input debug (USB pad) : {key_pressed}")
                pygame.time.set_timer(USEREVENT, 0)
                return ('usb', key_pressed)
            key_pressed = self.keyboard_mouse(['num', 'alpha', 'fx', 'arrows'],['enter', 'tab', 'backspace', 'left shift', 'escape', 'space', 'double-click', 'single-click', 'resize'],'menue')

            if key_pressed:
                self.logs.debug(f"Input debug (pyGame) : {key_pressed}")
                pygame.time.set_timer(USEREVENT, 0)
                return key_pressed

            if key_pressed is False:
                return False

    def reset_timers(self):
        """
        Called after key perssed
        """
        for index in (5, 6, 7):
            pygame.time.set_timer(USEREVENT + index, 0)

    def button_waiting(self):
        """
        A button of the cabinet (GPIO, MCP, pad of USB) pressed while a screen draws : kept for the next
        reading (read_inputs). For the drawings made in advance, stopped by it (cparcours.pressed)
        """
        if self.ahead or not self.usb_pads.inputs.empty():
            return True
        button = self.read_buttons()
        if button:
            self.ahead.append(('gpio', button))
        elif self.gpio is not None and self.gpio.mcp1 is not None:
            button = self.gpio.read_entries()
            if button:
                self.ahead.append(('mcp', button))
        return bool(self.ahead)

    def take_ahead(self, kind):
        """
        The button kept by button_waiting if it comes from there ('gpio', 'mcp'), else None
        """
        return self.ahead.pop(0)[1] if self.ahead and self.ahead[0][0] == kind else None

    def poll_menu_buttons(self):
        """
        A button of the menus pressed now (GPIO, MCP, pad of USB : the wheel of a knob gives
        BTN_LEFT / BTN_RIGHT), None if none ; without waiting. For the windows which read the
        mouse themselves (sliders dragged : Réglage fin, Définir la position)
        """
        key = self.read_buttons()
        if key and key not in ('MISSDART', 'SHOCKSENSOR'):
            return key
        if self.gpio is not None and self.gpio.mcp1 is not None:
            inputs = self.gpio.read_entries()
            first = inputs if isinstance(inputs, str) else (inputs[0] if inputs else None)
            if first and first != 'PIN_MISSDART':
                if isinstance(inputs, str):
                    self.button_led_press(inputs)
                return first.replace('PIN_', 'BTN_')
        self.usb_pads.context = 'menus'
        return self.usb_pads.take()

    def listen_inputs(self, *args, chtimiss=False, **kwargs):
        """
        Read input (see read_inputs). The time of an input is kept : the screen logs the
        delay until it shows its result (Screen.update_screen, debug level).
        A button of the music player (BTN_MUSIC_..., include/cmusic.py) is done here, in the
        menus as in a game, and the reading goes on : the screen shown never sees it.
        chtimiss : the wait for a dart of a game, ChtiMISS counts a shock out of the target (MISS)
        """
        if not chtimiss:
            return self.read_until_key(*args, **kwargs)
        self.chtimiss_played = False
        self.chtimiss.watch(True)
        try:
            key = self.read_until_key(*args, **kwargs)
        finally:
            self.chtimiss.watch(False)
        if key not in (None, False) and not self.chtimiss_played:
            # A dart of the target (or a key) : its shock is not a dart missed
            self.chtimiss.forget(cchtimiss.DEBOUNCE)
        return key

    def read_until_key(self, *args, **kwargs):
        """
        See listen_inputs
        """
        # A key read has no time of contact : only a dart of the target sets it again
        self.dart_time = None
        # An online game : its emotes sent by the arrows (include/cemotes.py), but on a screen of the
        # game which uses them itself ; a touch of their pad
        emotes = self.emotes if kwargs.get('context') == 'game' and getattr(self.emotes, 'playing', False) else None
        if self.emotes is not None:
            self.emotes.reading = emotes is not None
        arrows = emotes is not None and bool(args) and 'arrows' not in args[0]
        if arrows:
            args = (list(args[0]) + ['arrows', 'fx'],) + args[1:]
        while True:
            if self.scripted:
                item = self.scripted.pop(0)
                if callable(item):
                    item()
                    continue
                return item
            key = self.read_inputs(*args, **kwargs)
            if key == 'BTN_CAPTURE_END':
                # Valider held in the mode capture : its end, nothing for the screen shown
                if self.capture is not None:
                    self.capture.finish()
                continue
            if emotes is not None and emotes.take(key, arrows):
                continue
            if not (isinstance(key, str) and key.startswith('BTN_MUSIC_') and self.on_music is not None):
                break
            try:
                self.on_music(key)
            except Exception as error:    # pylint: disable=broad-except
                self.logs.error(f"Music : {key} ({error})")
        if kwargs.get('timeout', 0) > 0:
            # The delay given ends with this reading : left running (a key read before it), it
            # ended the next reading, of another screen, as if its own delay had passed (False)
            pygame.time.set_timer(USEREVENT, 0)
            pygame.event.clear(USEREVENT)
        if key not in (None, False):
            self.input_time = time.perf_counter()
            self.confirm_screen_mode()
        return key

    # Mode of the screen being tried (raspydarts-display, scripts/raspydarts_display.py) : kept at
    # the first action on the cabinet, a sign that the screen shows the game
    DISPLAY_TRIAL = '/run/raspydarts-display-essai'

    def confirm_screen_mode(self):
        """
        At the first action of a start where the mode of the screen is tried : it is kept
        """
        if getattr(self, 'display_trial_done', False) or not os.path.exists(self.DISPLAY_TRIAL):
            return
        self.display_trial_done = True
        try:
            subprocess.Popen(['sudo', '-n', '/usr/local/bin/raspydarts-display', '--valider'], # pylint: disable=consider-using-with
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.logs.info("Mode of the screen tried : kept (first action on the cabinet)")
        except OSError as error:
            self.logs.error(f"Unable to keep the mode of the screen tried ({error})")

    def autodarts_takeout_next(self):
        '''
        Autodarts reads the darts and its darts taken out are Joueur suivant : the game waits for
        them at the end of a turn (not the time given to take the darts out)
        '''
        return self.autodarts.active and bool(self.autodarts.settings.get('takeout_next', True))

    def read_inputs(self, k_type=['num', 'alpha', 'fx', 'arrows'], 
                      specials=['enter', 'tab', 'backspace', 'left shift', 'escape', 'space', 'double-click', 'single-click', 'resize'],
                      wait_for=None, context='menus', timeout=0, light=None, events=None, 
                      firstname=None, video_process=None, sound_process=None, camera=None, pads_context=None):
        """
        Read input : MXP, GPIO, keyboard, mouse, ... ; where the input came from in input_source
        """

        inputs = None
        # Where the input comes from : 'cible' (the target, a GranBoard), 'autodarts' (darts really
        # thrown), else 'clavier', 'voix', 'bouton' : the journal of the games tells the darts typed
        # (include/cjournal.py)
        self.input_source = 'bouton'

        if timeout > 0:
            pygame.time.set_timer(USEREVENT, 0)
            pygame.time.set_timer(USEREVENT,timeout)

        if events is not None:
            for event in events:
                if event[1] == 'STROBE' and self.gpio is not None and event[0] > 0:
                    self.logs.debug(f"Event {event[2]} initialized every {event[0]}ms")
                    pygame.time.set_timer(USEREVENT + events_list['STROBE'], event[0])
                elif event[1] in ('EVENT', 'SOUND', 'DMD') and event[0] > 0:
                    self.logs.debug(f"Event {event[2]} initialized every {event[0]}ms")
                    pygame.time.set_timer(USEREVENT + events_list[event[1]], event[0])

        if self.sleep:
            time.sleep(self.config.delay)
            self.sleep = False
        if self.gpio is not None and light is not None:
            self.gpio.light(light)

        count = 0
        miss = 0
        while True:
            count += 1
            if count % 1000 == 0:
                count = 0
                # The pointer hidden when the mouse rests (5 s without a motion) : hidden at each
                # 1000 turns, it blinked while a mouse was moved (PC Linux), shown again at once
                if time.monotonic() - getattr(self, 'last_mouse_motion', 0) > MOUSE_REST:
                    pygame.mouse.set_visible(False)

            # Read buttons connected to GPIO
            inputs = self.take_ahead('gpio') or self.read_buttons()
            if inputs and miss == 0:
                self.logs.debug(f"Input debug (GPIO) : {inputs}")
                self.reset_timers()
                wake_up(video_process, sound_process)
                if inputs in ('MISSDART', 'SHOCKSENSOR', 'BTN_MISSDART'):
                    miss = 1
                else:
                    return inputs

            # Read buttons from MCP
            if self.gpio.mcp1 is not None and miss == 0:
                if context == 'test':
                    inputs = self.gpio.test_entries()
                    # The shock sensor : as in a game (a dart just after it wins), MISS if none
                    shock = self.gpio.buttons_list.get('PIN_MISSDART')
                    if shock is not None and shock[0] in inputs:
                        inputs = 'PIN_MISSDART'
                else:
                    inputs = self.take_ahead('mcp') or self.gpio.read_entries()

                if inputs:
                    self.logs.debug(f"Input debug (ext GPIO) : {(inputs.replace('PIN_', 'BTN_') if not isinstance(inputs, list) else inputs[0].replace('PIN_', 'BTN_'))}")
                    if timeout > 0:
                        pygame.time.set_timer(USEREVENT, 0)
                    # The LED blinking at the press of this button, as set (LED des boutons)
                    if isinstance(inputs, str):
                        self.button_led_press(inputs)
                    self.reset_timers()
                    # (the test of the buttons reads their state, held ones included : a pause between two
                    # readings. Elsewhere the bounces are ignored by read_entries : the pause stopped the
                    # screen 0,1 s after each button, and lost a quick press, unlike the pads of USB)
                    self.sleep = context == 'test'
                    wake_up(video_process, sound_process)
                    if inputs == 'PIN_MISSDART':
                        miss = 1
                    else:
                        return (inputs.replace('PIN_', 'BTN_') if not isinstance(inputs, list) else inputs[0].replace('PIN_', 'BTN_'))

            # A coin arrived, a second of a game counted (mode time) : the credits shown again
            self.coins.tick(context in ('game', 'waitcomputer'))
            if self.coins.changed and self.on_coins is not None:
                self.coins.changed = False
                self.on_coins()
            # The state of ChtiMISS (the darts being taken out, its seconds left)
            if self.on_chtimiss is not None and self.chtimiss.changed():
                self.on_chtimiss()

            if self.on_idle is not None and self.on_idle('resize' in specials) and 'resize' in specials:
                return 'resize'

            # Read the pads plugged in USB : the button chosen for their key, in the menus or
            # in a game
            # pads_context : a question over a game (Escape) read as a menu by the pads (their
            # buttons of the menus), the darts and the keyboard as in the game
            self.usb_pads.context = pads_context or ('game' if context in ('game', 'waitcomputer') else 'menus')
            inputs = self.usb_pads.take()
            if inputs and miss == 0:
                self.logs.debug(f"Input debug (USB pad) : {inputs}")
                if timeout > 0:
                    pygame.time.set_timer(USEREVENT, 0)
                self.reset_timers()
                wake_up(video_process, sound_process)
                return inputs

            # Darts read by Autodarts : in a game (and the test of the target), as the darts of
            # the target. Out of a game they wait (a game which starts forgets them)
            if context in ('game', 'test') and self.autodarts.active and miss == 0:
                inputs = self.autodarts.take(self.autodarts_waiting, self.darts_per_turn)
                if inputs:
                    self.input_source = 'autodarts'
                    self.logs.debug(f"Input debug (Autodarts) : {inputs}")
                    if timeout > 0:
                        pygame.time.set_timer(USEREVENT, 0)
                    self.reset_timers()
                    wake_up(video_process, sound_process)
                    return inputs

            # Something of the game itself to tell (an online game : a player has left)
            if context == 'game' and miss == 0 and self.on_game is not None:
                inputs = self.on_game()
                if inputs:
                    if timeout > 0:
                        pygame.time.set_timer(USEREVENT, 0)
                    self.reset_timers()
                    wake_up(video_process, sound_process)
                    return inputs

            # A command said to the microphone, in a game (in the menus : Screen.idle_turn)
            if context == 'game' and miss == 0:
                inputs = self.voice.take_key(pads_context == 'menus')
                if inputs:
                    self.input_source = 'voix'
                    self.logs.debug(f"Input debug (voice) : {inputs}")
                    if timeout > 0:
                        pygame.time.set_timer(USEREVENT, 0)
                    self.reset_timers()
                    wake_up(video_process, sound_process)
                    return inputs

            # Read target
            if self.pending_target is not None:
                # A dart read while the game waited (wait_while) : given before the next ones
                inputs, self.dart_time = self.pending_target
                self.pending_target = None
            elif not self.target_enabled:
                # Darts thrown during the intro video are not played afterwards
                if self.target_reader is not None:
                    self.take_dart()
                inputs = None
            elif context == 'test':
                inputs = self.test_target()
            elif context == 'wizard':
                inputs = self.read_target(raw=True)
            else:
                inputs = self.read_target()

            if inputs:
                self.input_source = 'cible'
                self.logs.debug(f"Input debug (Serial) : {inputs}")
                self.reset_timers()
                if self.gpio is None:
                    self.sleep = True
                wake_up(video_process, sound_process)
                return inputs

            # ChtiMISS : a shock the target above did not read in its time, a dart missed
            if context == 'game' and self.chtimiss.watching:
                shock = self.chtimiss.missed()
                if shock is not None:
                    self.logs.info(f"ChtiMISS : dart missed ({shock[1]} mV)")
                    self.chtimiss_played = True
                    self.reset_timers()
                    wake_up(video_process, sound_process)
                    return 'MISS'

            # If serial returns false, try to read keyboard
            inputs = self.keyboard_mouse(k_type, specials, context, events, firstname)
            if inputs is not None:
                self.input_source = 'clavier'
                self.logs.debug(f"Input debug (pyGame) : {inputs}")
                if inputs is not False:
                    wake_up(video_process, sound_process)

            # Return Serial input if expected (or if nothing expected)
            if inputs is False or (inputs is not None and (wait_for is None or str(inputs) in wait_for)):
                self.reset_timers()
                return inputs
            
            # On affiche la camera a la zone que l'on veut avec la resolution d'affichage que l'on veut
            if camera is not None:
                # On ne choisit pas une dimension (dimension native de la webcam pour les photos)
                if len(camera) == 4:
                    camera[0].show_camera(camera[1], posX=camera[2], posY=camera[3])
                # On force la dimension de la webcam
                elif len(camera) == 6:                    
                    camera[0].show_camera(camera[1], posX=camera[2], posY=camera[3], resW=camera[4], resH=camera[5])

            if self.target_reader is not None:
                # Nothing to scan any more : wait for a dart instead of looping for nothing.
                # After a shock sensor, the turns stay as short as when the game scanned
                # the target (about 3 ms) : the 10 turns it waits for a dart last as long
                self.wait_dart(0.003 if miss > 0 else 0.010)

            if miss > 10:
                return 'MISS'
            if miss > 0:
                miss += 1

    def keyboard_mouse(self, k_type, specials, context=None, wait_events=None, firstname=None):
        """ KEYBOARD & MOUSE (from pygame)
        Context can be different, dependanding from where this method is used.  So
        far : 'menus' or 'game' or 'editing'

        pygame events are consumed here
        """
        realkey = -1
        # One by one : this method returns at the first key, the events not read yet
        # stay for the next call (pygame.event.get() took them all : keys typed
        # together, or during the name of the player, were lost)
        events = iter(pygame.event.poll, pygame.event.Event(pygame.NOEVENT))
        # A motion of the mouse without a finger after it : a mouse, its pointer shown
        # (several motions : a mouse moved ; one alone, the system placing its pointer : when the
        # window opens, at a touch)
        pending = getattr(self, 'pointer_pending', None)
        if pending is not None and time.monotonic() - pending > POINTER_DELAY:
            self.pointer_pending = None
            if getattr(self, 'pointer_motions', 0) >= 2:
                pygame.mouse.set_visible(True)

        # Look for events
        for event in events:
            # A field reached by a finger opens the keyboard on the screen (see
            # Screen.input_value_item) ; a key or a click of the mouse does not
            # A finger : the pointer hidden. Under X11 a touch moves the pointer of the system too :
            # its motion and its click come as those of a mouse (not marked as touches) just after
            # the finger, and showed the pointer (the keyboard on the screen, a touch on a button)
            if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION, pygame.FINGERUP):
                self.last_finger = time.monotonic()
                self.pointer_pending = None
                if event.type == pygame.FINGERDOWN:
                    pygame.mouse.set_visible(False)
            from_finger = event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP) and \
                (getattr(event, 'touch', False) or time.monotonic() - getattr(self, 'last_finger', 0) < FINGER_MOUSE)
            if event.type == pygame.FINGERDOWN:
                self.last_input_touch = True
            elif event.type == pygame.KEYDOWN or (event.type == pygame.MOUSEBUTTONDOWN and not from_finger):
                self.last_input_touch = False

            if event.type == USEREVENT:
                pygame.time.set_timer(USEREVENT, 0)
                return False

            if event.type == USEREVENT + 1:
                self.light_toys(['LIGHT_FLASH'], False)

            #elif event.type == USEREVENT + events_list['SCREEN']:
            #    self.t_event.set()

            elif event.type == USEREVENT + 2:
                self.light_toys(['LIGHT_CELEBRATION'], False)

            elif event.type == USEREVENT + 3:
                self.light_toys(['LIGHT_CELEBRATION2'], False)

            elif event.type == USEREVENT + events_list['STROBE'] and wait_events is not None:
                for wait_event in wait_events:
                    if wait_event[1] == 'STROBE':
                        # A LED of a button : as set (LED des boutons) ; another toy : as before
                        for toy in wait_event[2]:
                            if toy in cbuttonleds.KIND:
                                self.button_led_wait(toy)
                            else:
                                self.gpio.strobe_toys([toy], 1)

            elif event.type == USEREVENT + events_list['EVENT'] and wait_events is not None:
                for wait_event in wait_events:
                    if wait_event[1] == 'EVENT':
                        self.event.publish(wait_event[2])

            elif event.type == USEREVENT + events_list['SOUND'] and wait_events is not None:
                for wait_event in wait_events:
                    if wait_event[1] == 'SOUND':
                        self.play_sound(wait_event[2], duration=5000)

            elif event.type == USEREVENT + events_list['DMD'] and wait_events is not None:
                for wait_event in wait_events:
                    if wait_event[1] == 'DMD':
                        self.send_insult(firstname)

            # If pyGame return Exit
            elif event.type == pygame.QUIT:
                self.logs.debug("Please exit any network game before killing pyDarts :)")
                if context in ('game', 'waitcomputer'):
                    return 'GAMEBUTTON'
                return 'escape'
            # The window has just been shown, uncovered or resized : what was drawn before
            # is lost for the part concerned (a black strip stayed on screen), so the
            # screen is sent again
            if event.type in WINDOW_REDRAW_EVENTS and pygame.display.get_surface() is not None:
                pygame.display.flip()
            # The intro video is finished : the window of the game is shown
            if self.intro_end_event is not None and event.type == self.intro_end_event and self.on_intro_end:
                self.on_intro_end()

            # Case of Key UP
            if event.type == pygame.KEYUP:
                self.keys_down.discard(event.key)
                if pygame.key.name(event.key) == 'left shift':
                    self.shift = False

            # Case of key DOWN
            elif event.type == pygame.KEYDOWN:
                # A press repeated by pygame, not a new one : its release not read yet. A screen long to
                # draw (the options of a game, 0.35 s on a Pi 3) had Enter repeated though released : the
                # game started at once, its options not seen (← → : two games further for one press)
                repeated = event.key in self.keys_down
                self.keys_down.add(event.key)
                if repeated and pygame.key.get_repeat()[0] \
                        and (event.key not in REPEATED_KEYS or not pygame.key.get_pressed()[event.key]):
                    continue
                # Mode capture : F1 / Print Screen take the screen, Escape ends it (for no screen)
                if self.capture is not None and self.capture.active:
                    if event.key in (pygame.K_F1, pygame.K_PRINT, pygame.K_SYSREQ):
                        self.capture.shot()
                        continue
                    if event.key == pygame.K_ESCAPE:
                        self.capture.finish()
                        continue
                keyname = pygame.key.name(event.key)
                unicodekey = event.dict['unicode']
                # The character typed when there is one (capitals, signs of the keyboard,
                # AltGr : @ # { }...), also for the keys SDL names « world 73 »... ; not a
                # space, its name 'space' is a button
                if (len(keyname) == 1 and unicodekey != '') \
                        or (len(unicodekey) == 1 and unicodekey.isprintable() and not unicodekey.isspace()):
                    keycouple = self.real_key(unicodekey, context)
                else:
                    keycouple = self.real_key(keyname, context)
                realkey = keycouple[1]  # Get pydarts translation of key

                if realkey in specials or keycouple[0] in k_type: # return special key if allowed
                    return realkey
            # Case of resizing window - must be before click or click will take
            # precedence
            elif event.type == pygame.VIDEORESIZE:
                self.newresolution = [event.w, event.h]
                return 'resize'
            # A touch on a touchscreen comes twice : as a click simulated by SDL (touch=True),
            # often at the position of the touch before, then as a finger. Both were clicks :
            # the wrong one could press a button of the next screen. The finger only
            elif event.type == pygame.MOUSEBUTTONDOWN and from_finger:
                continue
            # The wheel of the mouse (buttons 4 and 5) : asked by the screens which scroll (wheel),
            # not a click
            elif event.type == pygame.MOUSEBUTTONDOWN and getattr(event, 'button', 1) in (4, 5) and 'wheel' in specials:
                return 'wheel-up' if event.button == 4 else 'wheel-down'
            # A finger (or the mouse, its button held) moving : asked by the screens which scroll
            # (drag) ; 'drag:<pixels>' (down : positive)
            elif 'drag' in specials and event.type == pygame.FINGERMOTION:
                moved = int(event.dy * pygame.display.get_surface().get_size()[1])
                if moved:
                    return f'drag:{moved}'
            elif 'drag' in specials and event.type == pygame.MOUSEMOTION and not from_finger and event.buttons[0] \
                    and event.rel[1]:
                self.last_mouse_motion = time.monotonic()
                return f'drag:{event.rel[1]}'
            # Case of MOUSE BUTTON PRESSED
            elif (event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.FINGERDOWN):
                # The pointer is shown for a mouse, not for a finger
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pygame.mouse.set_visible(True)
                #on click
                if 'single-click' in specials:
                    if(event.type == pygame.FINGERDOWN):
                        w, h = pygame.display.get_surface().get_size()
                        x_finger = event.x * w
                        y_finger = event.y * h
                        position = (int(x_finger), int(y_finger))
                    else:
                        # Where the click was : the pointer as pygame last saw it may be
                        # elsewhere (a pointer moved by a jump, without motion read before)
                        position = event.pos
                    # (a game drawn in the band 16:9 of a portrait screen : the place in the band)
                    return cband.to_band(position)
            elif event.type == pygame.MOUSEMOTION and not from_finger:
                self.last_mouse_motion = time.monotonic()
                # Shown if no finger follows (see POINTER_DELAY)
                if getattr(self, 'pointer_pending', None) is None:
                    self.pointer_pending, self.pointer_motions = time.monotonic(), 0
                self.pointer_motions += 1
        # All the events read : a key whose release was read elsewhere is not held any more
        if self.keys_down:
            pressed = pygame.key.get_pressed()
            self.keys_down = {key for key in self.keys_down if pressed[key]}
        # Everything above failed, return -1 (0 is a valid char)
        return None

    def real_key(self, key_pressed, context):
        """
        Return real key pressed from keyboard
        """
        if key_pressed[0:3:2] == '[]':
            key_pressed = key_pressed[1:2:1]

        #####################
        ## IN GAME CONTEXT ##
        #####################
        if context in ('game', 'waitcomputer'):
            # In-game context
            k_value = gamecontext.get(key_pressed, None)

            if k_value is not None:
                return ['special', k_value]
        ######################
        ## EDITING CONTEXT ###
        ######################
        if key_pressed == 'f' and context == 'editing':
            return ['alpha', 'f']
        #######################################
        ## NO CONTEXT SET (Default is menus) ##
        #######################################

        if not self.shift:
            k_value = numbers.get(key_pressed, None)
            if k_value is not None:
                return ['num', int(k_value)]
            k_value = shiftalpha.get(key_pressed, None)
            if k_value is not None:
                return ['alpha', k_value]

            if key_pressed in ('*', '+', '/', '-', '='):
                return ['math', key_pressed]
        else:
            # shift
            k_value = shiftnumbers.get(key_pressed, None)
            if k_value is not None:
                return ['num', int(k_value)]

            k_value = shiftmath.get(key_pressed, None)
            if k_value is not None:
                return ['num', k_value]

        if key_pressed in ('down', 'up', 'left', 'right'):
            k_value = key_pressed
            k_type = 'arrows'
        elif key_pressed in ('escape', 'space', 'backspace', 'tab', 'left shift', 'resize'): # All other context,  space means 'space'
            k_value = key_pressed
            k_type = 'special'
            if key_pressed == 'left shift':
                self.shift = True #Enable Shift !
        elif key_pressed in ('enter', 'return'): # Enter and Return are comfunded volontarily
            k_value = 'enter'
            k_type = 'special'
        elif key_pressed in ('f', 'double-click'): # Everywhere else, 'f' and double-click means "Fullscreen"
            k_value = 'TOGGLEFULLSCREEN'
            k_type = 'special'
        # Other special chars, need to be at the end (based on length)
        elif len(key_pressed) in (2,3) and key_pressed[:1] == 'f': # Detect Fx keys
            k_value = key_pressed.upper()
            k_type = 'fx'
        else:
        # Detect any other key (simple alpha keys)
            k_value = key_pressed
            k_type = 'alpha'

        return [k_type, k_value]

    def get_user_event(self, light):
        """
        Get USER_EVENT according to light
        """
        return events_list.get(light, None)

    def button_led_values(self, led):
        return self.button_leds.get(led) or cbuttonleds.DEFAULTS.get(led, {})

    def button_led_state(self, led, state):
        '''
        The state a LED of a button is given : the one asked by the game, unless its setting
        for the moment (out of games / in a game) keeps it lit or off, or its blinking is Éteinte
        (a LED blinking at a press : always off ; Joueur suivant : only while waiting)
        '''
        values = self.button_led_values(led)
        if cbuttonleds.KIND.get(led) == 'press' and values.get('mode') == 'off':
            return False
        setting = values.get('game' if self.in_game else 'menus', 'auto')
        return {'on': True, 'off': False}.get(setting, state)

    def set_button_led(self, led, state):
        '''
        A LED of a button lit or put off ; lit, blinking without stopping or by bursts : its
        thread blinks it as long as it stays lit (a LED blinking at a press)
        '''
        self.led_wanted[led] = state
        values = self.button_led_values(led)
        if state and cbuttonleds.KIND.get(led) == 'press' and values.get('mode') in cbuttonleds.CONTINUOUS:
            thread = self.led_threads.get(led)
            if thread is None or not thread.is_alive():
                self.led_threads[led] = Thread(target=self.button_led_continuous, args=(led,), daemon=True)
                self.led_threads[led].start()
            return
        self.gpio.light_toys([led], state)

    def button_led_continuous(self, led):
        '''
        Thread of a LED lit blinking without stopping (off then lit) or by bursts (N times, then
        a pause lit), until it is put off or its blinking changed
        '''
        def active():
            return self.led_wanted.get(led) and self.button_led_values(led).get('mode') in cbuttonleds.CONTINUOUS

        def wait(milliseconds):
            end = time.monotonic() + milliseconds / 1000
            while time.monotonic() < end:
                if not active():
                    return False
                time.sleep(min(0.02, max(0, end - time.monotonic())))
            return True

        try:
            while active():
                values = self.button_led_values(led)
                cycles = 1 if values['mode'] == 'blink' else int(values['flashes'])
                for _ in range(cycles):
                    self.gpio.light_toys([led], False)
                    if not wait(values['off_ms']):
                        break
                    self.gpio.light_toys([led], True)
                    if not wait(values['on_ms']):
                        break
                if values['mode'] == 'count_repeat' and active():
                    wait(values['pause_ms'])
        finally:
            self.gpio.light_toys([led], bool(self.led_wanted.get(led)))

    def button_leds_context(self, in_game):
        '''
        A game starts or ends : the LED of the buttons given their state for this moment
        '''
        self.in_game = bool(in_game)
        if self.gpio is None:
            return
        for led in cbuttonleds.LEDS:
            asked = self.led_asked.get(led)
            state = self.button_led_state(led, asked if asked is not None else False)
            if asked is not None or state is not False:
                self.set_button_led(led, state)

    def button_leds_reload(self):
        '''
        The settings saved (Paramétrage > LED des boutons) : taken at once
        '''
        self.button_leds = cbuttonleds.load(self.logs)
        self.button_leds_context(self.in_game)

    def button_led_period(self, led):
        '''
        The time between two events of the wait of Joueur suivant (ms) : a blink, a burst and
        its pause ; 0 : nothing repeated (N times then lit, lit, off)
        '''
        return self.button_led_period_of(self.button_led_values(led))

    @staticmethod
    def button_led_period_of(values):
        '''
        The same for settings given (the try of the screen, not saved)
        '''
        mode = values.get('mode')
        if mode == 'blink':
            return max(20, values['on_ms'] + values['off_ms'])
        if mode == 'count_repeat':
            return max(20, values['flashes'] * (values['on_ms'] + values['off_ms']) + values['pause_ms'])
        return 0

    def button_led_pulses(self, led, values, cycles, end_lit):
        '''
        Thread : the LED lit on_ms then off off_ms, cycles times ; end_lit : lit at the end
        (N times then lit). Returned
        '''
        def pulses():
            for cycle in range(cycles):
                self.gpio.light_toys([led], True)
                time.sleep(values['on_ms'] / 1000)
                if end_lit and cycle + 1 == cycles:
                    break
                self.gpio.light_toys([led], False)
                time.sleep(values['off_ms'] / 1000)

        thread = Thread(target=pulses, daemon=True)
        thread.start()
        return thread

    def button_led_wait_start(self, led, values=None):
        '''
        The game starts waiting for the button of this LED (Joueur suivant, end of the turn) :
        N times then lit, lit or off at once ; blinking and bursts : by the events of the wait
        '''
        if self.gpio is None:
            return None
        values = values or self.button_led_values(led)
        mode = values.get('mode')
        if mode == 'count_fixed':
            return self.button_led_pulses(led, values, int(values['flashes']), True)
        if mode in ('on', 'off'):
            self.gpio.light_toys([led], mode == 'on')
        return None

    def button_led_wait(self, led, values=None):
        '''
        An event of the wait : a blink, or a burst (its pause follows until the next event)
        '''
        values = values or self.button_led_values(led)
        if values.get('mode') == 'blink':
            return self.button_led_pulses(led, values, 1, False)
        if values.get('mode') == 'count_repeat':
            return self.button_led_pulses(led, values, int(values['flashes']), False)
        return None

    def button_led_press(self, pin):
        '''
        A button pressed : the LED blinking N times at its press do it (from their state : lit,
        they go off and come back)
        '''
        if self.gpio is None:
            return
        for led, pins in cbuttonleds.PRESSES.items():
            values = self.button_led_values(led)
            if pin in pins and values.get('mode') == 'count_fixed':
                self.gpio.blink_toy(led, int(values['flashes']), int(values['on_ms']), int(values['off_ms']))

    def light_toys(self, buttons, state=True, delay=None, raw=False):
        """
        Put OFF or ON a light, and, if applicable, start a timer to OFF the light. raw : the
        state asked, whatever the settings of the LED of the buttons (test, leaving)
        """
        self.logs.debug(f"light_toys : {state} : {buttons}")
        self.logs.debug(f"buttons={buttons}")
        if self.gpio is not None and buttons:
            leds = [button for button in buttons if button in cbuttonleds.KIND]
            others = [button for button in buttons if button not in leds]
            if others:
                self.gpio.light_toys(others, state)
            for led in leds:
                if raw:
                    # Its thread of blinking stops, the state asked written
                    self.led_wanted[led] = state
                    self.gpio.light_toys([led], state)
                    continue
                self.led_asked[led] = state
                self.set_button_led(led, self.button_led_state(led, state))

            for button in buttons:
                event = self.get_user_event(button)
                if event:
                    # Reset or cancel
                    pygame.time.set_timer(USEREVENT + event, 0)
                    if state and delay:
                        pygame.time.set_timer(USEREVENT + event, delay)

    def strobe_toys(self, buttons, iterations=3, delay_on=10, delay_off=100):
        """
        Make light strobe blink times
        Return the array of threads returned by gpio.strobe_toys
        """
        if self.gpio is not None and buttons:
            return self.gpio.strobe_toys(buttons, iterations, delay_on, delay_off)
        return []

    def get_defaults(self):
        """
        In case of no GPIO
        """
        return cgpio_extender.DEFAULTS
