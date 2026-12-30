'''
The two servers of the LED (addons/TargetLeds_Server.py, addons/StripLeds_Server.py, run with sudo : they listen
to the messages of the dispatcher) : started with the configuration of the LED, stopped while the LED are tried in
Paramétrage > Paramétrage des leds (both cannot use the same GPIO), started again with the new configuration.
'''
import time
from subprocess import Popen, TimeoutExpired, run

from include import cpaths

# The only GPIO of a Raspberry for the LED
PINS = ('10', '12', '18', '21')
# A server told to stop waits 1 s before it ends
STOP_WAIT = 6


def granboard_plays():
    '''
    The game played on a Bluetooth board (Paramètres > Cible Bluetooth) : the target wired to the Raspberry is not used, its LED
    stay off
    '''
    from include import cgranboardmenu    # pylint: disable=import-outside-toplevel
    return cgranboardmenu.granboard_inputs is not None


def type_of(value):
    ''' The order of the colours of the LED (rgb or grb) as the servers read it '''
    return 'rgb' if str(value or '').strip().lower() == 'rgb' else 'grb'


class LedServers:
    ''' target, strip : their processes (None : not started) '''

    def __init__(self, logs, config, dispatcher, broker, colours):
        self.logs = logs
        self.config = config
        self.dispatcher = dispatcher
        self.broker = broker
        self.colours = colours    # the colours of the segments (-bgcolors)
        self.target = None
        self.strip = None

    def launch(self, command, log):
        self.logs.debug(f"Launched {' '.join(command)}")
        with open(log, 'w', 1, encoding='utf-8') as output:
            process = Popen(command, stdout=output)    # pylint: disable=consider-using-with
        time.sleep(0.5)
        return process

    def start(self, leds, target_leds):
        '''
        The servers of the LED which have a GPIO (leds : the section Raspberry_Leds ; target_leds : the LED of the
        segments)
        '''
        self.strip = self.target = None
        if self.config.file_exists and str(leds['PIN_STRIPLED']) in PINS:
            self.logs.debug("Starting Strip Leds Server")
            self.strip = self.launch(['sudo', 'python3', 'addons/StripLeds_Server.py', f'-host={self.broker}',
                                      f"-type={type_of(leds.get('TYP_STRIPLED'))}", '9', f'{self.dispatcher.strip_topic}',
                                      f"{leds['PIN_STRIPLED']}", f"{leds['NBR_STRIPLED']}", f"{leds['BRI_STRIPLED']}"],
                                     'logs/StripLeds.log')
        if self.config.file_exists and str(leds['PIN_TARGETLED']) in PINS and granboard_plays():
            # (they keep what was lit when the game stopped : off once)
            self.logs.info("Bluetooth board : the LED of the target stay off")
            self.launch(['sudo', 'python3', f'{cpaths.ROOT_DIR}/addons/TargetLeds_Server.py', '-off',
                         f"-type={type_of(leds.get('TYP_TARGETLED'))}", '10', f'{self.dispatcher.target_topic}', f'{target_leds}',
                         f"{leds['PIN_TARGETLED']}", f"{leds['BRI_TARGETLED']}"], 'logs/TargetLeds.log')
        elif self.config.file_exists and str(leds['PIN_TARGETLED']) in PINS:
            self.logs.debug("Starting Target Leds Server")
            self.logs.debug(f"Using this configuration : {target_leds}")
            self.target = self.launch(['sudo', 'python3', f'{cpaths.ROOT_DIR}/addons/TargetLeds_Server.py', f'-host={self.broker}',
                                       f"-type={type_of(leds.get('TYP_TARGETLED'))}", f'-bgcolors={self.colours}',
                                       f"-bgbrightness={self.config.get_value('SectionAdvanced', 'target-bgbrightness')}", '10',
                                       f'{self.dispatcher.target_topic}', f'{target_leds}', f"{leds['PIN_TARGETLED']}",
                                       f"{leds['BRI_TARGETLED']}"], 'logs/TargetLeds.log')
        self.dispatcher.strip_leds = self.strip is not None
        self.dispatcher.target_leds = self.target is not None

    def stop(self):
        '''
        Told to stop, and waited for (they free their GPIO) : put out, then quit at once (not the event quit, whose
        animation is the long rainbow of the end of the game, played before they stop)
        '''
        for process, topic in ((self.target, self.dispatcher.target_topic), (self.strip, self.dispatcher.strip_topic)):
            if process is not None and process.poll() is None:
                self.dispatcher.mqtt_publish(topic, 'off')
                self.dispatcher.mqtt_publish(topic, 'quit')
        for name, process in (('strip', self.strip), ('target', self.target)):
            if process is None:
                continue
            try:
                process.wait(timeout=STOP_WAIT)
            except TimeoutExpired:
                # Busy, not reading its messages : stopped all the same (left, it lit the GPIO with what comes next,
                # the wizard trying the LED or the server started again)
                self.logs.error(f"LED server of the {name} : still running, stopped")
                run(['sudo', '-n', 'pkill', '-TERM', '-P', str(process.pid)], check=False)
                try:
                    process.wait(timeout=2)
                except TimeoutExpired:
                    run(['sudo', '-n', 'pkill', '-KILL', '-P', str(process.pid)], check=False)
        self.strip = self.target = None
        self.dispatcher.strip_leds = self.dispatcher.target_leds = False

    def ended(self):
        ''' A server which ended by itself : no more messages for it '''
        if self.target is not None and self.target.poll() is not None:
            self.dispatcher.target_leds = False
        if self.strip is not None and self.strip.poll() is not None:
            self.dispatcher.strip_leds = False
