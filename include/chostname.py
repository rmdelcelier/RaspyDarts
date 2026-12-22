"""
The name of the borne on the network (hostname) in the wizard (include/cscreen.py wizard_step
'hostname'), after the Wi-Fi : the one chosen in Raspberry Pi Imager kept, or another one typed
on the screen (made into a name of the network : small letters without accents, digits, dashes).
Its address <name>.local said before it is changed (a Raspy2DMD on another machine looks for the
borne by it). Changed by scripts/raspydarts_hostname.py (as root)
"""

import os
import re
import socket
import subprocess
import sys
import unicodedata

from include import cpaths
from include import cwizard

SCRIPT = os.path.join(cpaths.ROOT_DIR, 'scripts', 'raspydarts_hostname.py')
NAME = re.compile(r'^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$')


def current():
    return socket.gethostname().split('.')[0]


def network_name(typed):
    '''
    A name typed made into a name of the network : « Borne du Café » -> borne-du-cafe ; '' when
    nothing is left
    '''
    text = unicodedata.normalize('NFKD', str(typed)).encode('ascii', 'ignore').decode('ascii').lower()
    text = re.sub(r'[^a-z0-9]+', '-', text).strip('-')
    return re.sub(r'-{2,}', '-', text)[:63].strip('-')


def rename(name):
    '''
    The name changed (as root) : ok, invalid or fail
    '''
    try:
        answer = subprocess.run(['sudo', '-n', sys.executable or 'python3', SCRIPT, name], check=False,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return 'fail'
    said = answer.stdout.decode('utf-8', errors='replace').split()
    return said[-1] if said and said[-1] in ('ok', 'invalid', 'fail') else 'fail'


def step(screen):
    '''
    The step of the wizard : 'next' or cwizard.BACK
    '''
    translate = screen.lang.translate
    while True:
        now = current()
        question = translate('hostname-now').replace('{name}', now)
        answer = cwizard.ask(screen, 'hostname-title', question,
                             [('keep', 'hostname-keep', None), ('change', 'hostname-change', None)])
        if answer == cwizard.BACK:
            return cwizard.BACK
        if answer == 'keep':
            screen.logs.info(f"Wizard : name of the borne kept ({now})")
            return 'next'
        if change(screen, now):
            return 'next'


def change(screen, now):
    '''
    Another name typed, said, changed : True when the borne has it
    '''
    translate = screen.lang.translate
    typed = now
    while True:
        typed = screen.input_value_item('string', typed, 1, 63, text='hostname-type')
        if typed in (False, 'escape'):
            return False
        name = network_name(typed)
        if not NAME.match(name):
            screen.message([translate('hostname-invalid')], 4000, screen.colorset['menu-ko'], 'middle', 'big')
            continue
        if name == now:
            return True
        # (a question : Oui renames, Non goes back to the name typed)
        question = translate('hostname-confirm').replace('{name}', name)
        answer = cwizard.ask(screen, 'hostname-title', question, [('yes', 'yes', None), ('no', 'no', None)])
        if answer == cwizard.BACK:
            return False
        if answer == 'no':
            typed = name
            continue
        result = rename(name)
        screen.logs.info(f"Wizard : name of the borne {now} -> {name} : {result}")
        if result == 'ok':
            screen.message([translate('hostname-done').replace('{name}', name), f"{name}.local"], 3000,
                           cwizard.color(screen, 'menu-ok', (90, 190, 110)), 'middle', 'big')
            return True
        screen.message([translate('hostname-failed')], 4000, screen.colorset['menu-ko'], 'middle', 'big')
        return False
