"""
The Bluetooth board of the game (~/.raspydarts/granboard.json) : enabled (the game reads it), family (the
one used : include/cbluetoothboards.py) and the board chosen in each family (address : the GranBoard, as in
the files of before ; <family>_address : the others)
"""
import json
from pathlib import Path

from include import cbluetoothboards
from include import cpaths

CONFIG = Path(cpaths.user_dir()) / "granboard.json"

DEFAULTS = {
    "enabled": False,
    "family": "granboard",
    "address": ""
}


def load():
    settings = DEFAULTS.copy()
    try:
        settings.update(json.loads(CONFIG.read_text()))
    except (OSError, ValueError, TypeError):
        pass
    return settings


def save(settings):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    temporary = CONFIG.with_suffix(".tmp")
    temporary.write_text(json.dumps(settings, indent=4))
    temporary.replace(CONFIG)


def enabled():
    return load().get("enabled") is True


def family():
    '''
    The family of the board used
    '''
    return cbluetoothboards.get(load().get("family"))


def address_key(code):
    return "address" if code == "granboard" else f"{code}_address"


def address(code=None):
    '''
    The board chosen in a family (the one used), '' : none
    '''
    return str(load().get(address_key(code or family().code)) or "").strip().upper()


def remember(code, found, use=False):
    '''
    The board chosen in a family ; use : read by the game from its next start
    '''
    settings = load()
    settings[address_key(code)] = found
    if use:
        settings.update(enabled=True, family=code)
    save(settings)


def use(code):
    '''
    The board of this family read by the game from its next start, None : no Bluetooth board
    '''
    settings = load()
    settings["enabled"] = code is not None
    if code is not None:
        settings["family"] = code
    save(settings)
