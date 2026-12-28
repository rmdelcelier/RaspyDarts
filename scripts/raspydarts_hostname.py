#!/usr/bin/env python3
"""
RaspyDarts : le nom de la borne sur le réseau (hostname), changé depuis l'assistant
(include/chostname.py), en root : sudo python3 raspydarts_hostname.py <nom>

  - le nom du système (hostnamectl, sinon /etc/hostname) ;
  - la ligne 127.0.1.1 de /etc/hosts (sans elle, sudo attend la résolution du nom) ;
  - le hostname: du user-data de la partition de démarrage : sur une carte faite par Raspberry
    Pi Imager (Trixie), cloud-init remet ce nom à chaque démarrage (preserve_hostname: false,
    manage_etc_hosts: true) ;
  - avahi relancé : la borne répond tout de suite à <nom>.local ;
  - Samba relancé, s'il tourne : nmbd gardait l'ancien nom jusqu'au redémarrage, et Windows
    trouvait encore la borne à <ancien nom>.local.

Écrit ok, ou invalid (le nom refusé) / fail ; code de sortie 0 seulement pour ok.
"""

import os
import re
import subprocess
import sys

NAME = re.compile(r'^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$')
BOOT_DIRS = ('/boot/firmware', '/boot')


def run(*command):
    try:
        return subprocess.run(list(command), check=False, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=30).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def rewrite(path, change):
    """
    A text file changed line by line (change(line) : the new line) ; True when it changed
    """
    try:
        with open(path, encoding='utf-8') as handle:
            lines = handle.read().splitlines(keepends=True)
    except OSError:
        return False
    new = [change(line) for line in lines]
    if new == lines:
        return False
    with open(path, 'w', encoding='utf-8') as handle:
        handle.write(''.join(new))
    return True


def set_hosts(name):
    """
    /etc/hosts : the line 127.0.1.1 with the new name (added when missing ; cloud-init, when it
    manages it, writes it again at each start from the name of the user-data)
    """
    path = '/etc/hosts'
    try:
        with open(path, encoding='utf-8') as handle:
            text = handle.read()
    except OSError:
        text = '127.0.0.1\tlocalhost\n'
    if re.search(r'^127\.0\.1\.1\s', text, re.MULTILINE):
        text = re.sub(r'^127\.0\.1\.1\s.*$', f'127.0.1.1\t{name}', text, flags=re.MULTILINE)
    else:
        text = text.rstrip('\n') + f'\n127.0.1.1\t{name}\n'
    with open(path, 'w', encoding='utf-8') as handle:
        handle.write(text)


def set_user_data(name, old):
    """
    The hostname: (and fqdn: made from the old name) of the user-data of cloud-init (its
    keys at the top only)
    """
    def change(line):
        match = re.match(r'^()(hostname|fqdn)\s*:\s*(.*?)\s*$', line)
        if not match:
            return line
        indent, key, value = match.groups()
        value = value.strip('"\'')
        if key == 'fqdn':
            if not old or not (value == old or value.startswith(old + '.')):
                return line
            value = name + value[len(old):]
        else:
            value = name
        return f'{indent}{key}: "{value}"\n'

    for boot in BOOT_DIRS:
        path = os.path.join(boot, 'user-data')
        if os.path.isfile(path):
            rewrite(path, change)
            break


def main():
    if len(sys.argv) != 2:
        print('invalid')
        return 2
    name = sys.argv[1].strip().lower()
    if not NAME.match(name):
        print('invalid')
        return 2
    try:
        with open('/etc/hostname', encoding='utf-8') as handle:
            old = handle.read().strip()
    except OSError:
        old = ''
    try:
        if not run('hostnamectl', 'set-hostname', name):
            with open('/etc/hostname', 'w', encoding='utf-8') as handle:
                handle.write(name + '\n')
            run('hostname', name)
        set_hosts(name)
        set_user_data(name, old)
    except OSError as error:
        print(f'fail {error}', file=sys.stderr)
        print('fail')
        return 1
    run('systemctl', 'restart', 'avahi-daemon')
    run('systemctl', 'try-restart', 'nmbd', 'smbd')
    run('sync')
    print('ok')
    return 0


if __name__ == '__main__':
    sys.exit(main())
