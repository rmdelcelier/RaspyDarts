#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
The power supply of the Raspberry in the log of the game : the drops of voltage (and the processor
slowed down or too hot), as they happen. The firmware forgets them when the Raspberry restarts :
after a cut, only this log tells them. Its lines are written on the card at once.
'''

import os
import subprocess
import sys
import threading
import time

from include import cplatform

PERIOD = 1          # seconds between 2 readings (5 ms each on a Pi 3)
MAX_LINES = 300     # for one start of the game : a bad power supply changes all the time

LOW_VOLTAGE = 0x1
SLOWED = 0x2 | 0x4
HOT = 0x8
NOW = LOW_VOLTAGE | SLOWED | HOT
# The same ones, happened since the power on
SINCE = 16


def read_state():
    ''' The state kept by the firmware (« vcgencmd get_throttled »), None if it is not known '''
    try:
        told = subprocess.run(['vcgencmd', 'get_throttled'], capture_output=True, text=True, timeout=5, check=False).stdout
        return int(told.strip().split('=')[1], 16)
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None


def describe(state):
    ''' What the bits 0 to 3 mean '''
    words = []
    if state & LOW_VOLTAGE:
        words.append('voltage too low')
    if state & SLOWED:
        words.append('processor slowed down')
    if state & HOT:
        words.append('too hot')
    return ', '.join(words) or 'normal'


def changes(before, state):
    '''
    The lines to log between 2 readings : [(level, text)]. A drop shorter than the period is seen by
    the bits « since the power on », the first time
    '''
    lines = []
    now, was = state & NOW, before & NOW
    if now != was:
        lines.append(('WARNING' if now else 'INFO', f"Power supply : {describe(now)} ({state:#x})"))
    elif (state >> SINCE) & NOW & ~(before >> SINCE):
        new = (state >> SINCE) & NOW & ~(before >> SINCE)
        lines.append(('WARNING', f"Power supply : {describe(new)}, for less than {PERIOD} s ({state:#x})"))
    return lines


def write_now():
    ''' The log on the card at once (kept in memory, it is lost by a cut of the power) '''
    try:
        sys.stdout.flush()
        os.fsync(sys.stdout.fileno())
    except (OSError, ValueError):
        pass


def watch(logs):
    ''' Read the state every second, log its changes '''
    state = read_state()
    if state is None:
        logs.debug('Power supply : state not known')
        return
    since = (state >> SINCE) & NOW
    text = f"Power supply : {describe(state & NOW)} ({state:#x})"
    if since:
        text += f", since the power on : {describe(since)}"
    logs.log('WARNING' if state else 'INFO', text)
    count = 0
    while count < MAX_LINES:
        time.sleep(PERIOD)
        before, state = state, read_state()
        if state is None:
            state = before
            continue
        for level, line in changes(before, state):
            logs.log(level, line)
            count += 1
            write_now()
    logs.warning('Power supply : too many changes, no longer logged')


def start(logs):
    ''' Watch the power supply in the background (nothing on another computer than a Raspberry) '''
    if cplatform.is_raspberry():
        threading.Thread(target=watch, args=(logs,), name='power', daemon=True).start()
