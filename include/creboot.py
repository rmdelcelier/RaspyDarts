'''
The Raspberry restarted by the game (orientation of the screen, I2C bus, reserve CMA, resolution).

The game must stop at once when the system stops it : SDL turns the SIGTERM of the stop into an
event « quit » which nobody reads while the game waits, and the system waited 90 s before killing
it (a restart of 1 min 40 s instead of a few seconds). Its message stays on the screen until then.
'''
import os
import signal
import subprocess
import time


def now():
    ''' The restart asked ; the game ended by the SIGTERM of the stop, nothing else done meanwhile '''
    signal.signal(signal.SIGTERM, lambda *_: os._exit(0))    # pylint: disable=protected-access
    subprocess.run(['sudo', '-n', 'systemctl', 'reboot'], check=False, timeout=30)
    time.sleep(120)
