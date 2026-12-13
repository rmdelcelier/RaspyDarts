import json
from pathlib import Path

from include import cpaths

CONFIG = Path(cpaths.user_dir()) / "granboard.json"

DEFAULTS = {
    "enabled": False,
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
