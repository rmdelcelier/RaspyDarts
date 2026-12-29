"""
A theme made on another one (theme.json : "base": "<folder of the other theme>") : given with its
own files only (clair, made on sombre, in the example files of RaspyDarts : 9 MB instead of 400),
completed here with the files of its base it does not have.

- Hard links : no room taken on the card (a copy where a link cannot be made : another disk).
  The game and its editors write a file of a theme through a temporary one put in its place
  (os.replace) : the link is then broken, the base theme never changed through it.
- Done once (MARK in the theme) ; again at a start when the base was missing the first time.
- At each start (raspydarts.py), and after a theme is installed (cthemefiles.install).
- Exported without them (from_base) : completed again on the borne that installs it.
"""

import filecmp
import json
import os
import shutil

INFO = 'theme.json'
MARK = '.base_complete'
# Never taken from the base : what belongs to the base itself
OWN = {INFO, MARK, 'raspyhub.json'}


def base_of(folder):
    '''
    The name of the theme this one is made on, else None
    '''
    try:
        with open(os.path.join(folder, INFO), encoding='utf-8') as source:
            base = json.load(source).get('base')
    except (OSError, ValueError, AttributeError):
        return None
    base = str(base or '').strip()
    return base if base and os.sep not in base and '/' not in base and not base.startswith('.') else None


def complete(folder, logs=None, depth=0):
    '''
    The files of its base the theme does not have, linked (or copied) into it. True : done now
    '''
    base = base_of(folder)
    if base is None or os.path.exists(os.path.join(folder, MARK)) or depth > 3:
        return False
    source = os.path.join(os.path.dirname(os.path.abspath(folder)), base)
    if not os.path.isdir(source) or os.path.abspath(source) == os.path.abspath(folder):
        if logs:
            logs.warning(f"Theme {os.path.basename(folder)} : its base {base} is not here, not completed")
        return False
    # (a base made on another one : completed first)
    complete(source, logs, depth + 1)
    linked = copied = 0
    try:
        for root, folders, files in os.walk(source):
            folders[:] = [name for name in folders if not name.startswith('.')]
            relative = os.path.relpath(root, source)
            for name in files:
                if root == source and name in OWN or name.endswith(('.bak', '.tmp')):
                    continue
                target = os.path.normpath(os.path.join(folder, relative, name))
                if os.path.lexists(target):
                    continue
                os.makedirs(os.path.dirname(target), exist_ok=True)
                try:
                    os.link(os.path.join(root, name), target)
                    linked += 1
                except OSError:
                    shutil.copy2(os.path.join(root, name), target)
                    copied += 1
        with open(os.path.join(folder, MARK), 'w', encoding='utf-8') as mark:
            mark.write(base + '\n')
    except OSError as error:
        if logs:
            logs.error(f"Theme {os.path.basename(folder)} : not completed from {base} ({error})")
        return False
    if logs:
        logs.info(f"Theme {os.path.basename(folder)} completed from {base} : {linked} files linked, {copied} copied")
    return True


def from_base(folder):
    '''
    The files of a theme that are those of its base, unchanged (their paths in the theme) : not its
    own, not exported with it (AceCombat, 20 MB, was sent with the 391 MB of sombre). Empty : a theme
    made on none, or whose base is not here
    '''
    base = base_of(folder)
    source = os.path.join(os.path.dirname(os.path.abspath(folder)), base) if base else ''
    found = set()
    if not base or not os.path.isdir(source) or os.path.abspath(source) == os.path.abspath(folder):
        return found
    for root, _folders, files in os.walk(folder):
        relative = os.path.relpath(root, folder)
        for name in files:
            path, other = os.path.join(root, name), os.path.normpath(os.path.join(source, relative, name))
            try:
                # (a link : the same file ; a copy : its content compared)
                if os.path.isfile(other) and (os.path.samefile(path, other) or filecmp.cmp(path, other, shallow=False)):
                    found.add(os.path.normpath(os.path.join(relative, name)))
            except OSError:
                pass
    return found


def complete_all(themes_dir, logs=None):
    '''
    At the start : every theme made on another one, completed if not done yet
    '''
    try:
        names = sorted(entry.name for entry in os.scandir(themes_dir) if entry.is_dir() and not entry.name.startswith('.'))
    except OSError:
        return
    for name in names:
        if '.avant-import-' not in name:
            complete(os.path.join(themes_dir, name), logs)
