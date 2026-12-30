# -*- coding: utf-8 -*-
'''
The sounds of the game by family, each one with its volume (Paramétrage du jeu, tab Son) :
a percentage of the volume of the game, 0 : the family is not heard
'''
import os
import re

FAMILIES = ('start', 'start_video', 'videos', 'next', 'player', 'player_name', 'hit', 'miss', 'event', 'trophy', 'speech', 'victory', 'victory_music', 'menu',
            'menu_music', 'voices')

# A new borne (see never_played) : every family at 10 % of the volume of the game (its videos too),
# the intro at 50 % ; an updated one keeps what it heard (see convert)
NEW_SHARE = 10
NEW_INTRO = 50

MISSES = ('miss', 'penality', 'plouf', 'whatamess', 'errorsound', 'target_rate', 'target_toohigh', 'balle_ratee',
          'incendie_erreur')
# A dart which counts, told by a sound of its own
HITS = ('bullseye', 'doublebullseye', 'niceshot', 'zapdamn', 'switch_laser', 'switch_laser2')
MENUS = ('vol+', 'vol-', 'blaster', 'shakeitbaby', 'beep1')


def option(family):
    '''
    The key of the config file of a family
    '''
    return f'sounds_{family}'


def family_of(filename):
    '''
    The family of a sound, by its name (a path : the name of its file). The names of the players
    are not told by their name : the family is given by the caller
    '''
    name = os.path.basename(str(filename))
    name = name[:-4] if name.lower().endswith(('.ogg', '.wav', '.mp3')) else name
    low = name.lower()
    if low == 'game_start' or low.endswith('_intro'):
        return 'start'
    if low == 'next_player':
        return 'next'
    if low in MENUS or low.startswith('chat_'):
        return 'menu'
    if any(word in low for word in MISSES):
        return 'miss'
    if low in ('victory', 'set_victory', 'winneris', 'winnerare', 'you', 'duel_winner') or \
            re.search(r'_win\d*$', low):
        return 'victory'
    if re.fullmatch(r'[sdt]\d{1,2}|[sd]b', low) or low in HITS or \
            re.search(r'(_hit|_bull)$', low):
        return 'hit'
    return 'event'


def off(config, key):
    '''
    A switch of before said off (never written : on, as it was)
    '''
    return str(config.config['SectionGlobals'].get(key)) == 'False'


def default(config, family):
    '''
    The volume of a family never set, as the settings of before made it sound : the multiplier
    of the sounds (they were all as loud as the volume times it) ; 0 between the players if the
    music at each turn was off, and for the announcement of the player (his name said, or the beep
    in its place) if they were not announced
    '''
    if family in ('start_video', 'videos', 'voices'):
        # The sound of the videos never followed the multiplier of the sounds ; the voices of the players of
        # an online game (include/cmedias.py) were heard at the volume of the game
        return 100
    if family == 'victory_music':
        # Never set : as the victory, whose music it was
        try:
            return max(0, min(100, int(float(config.config['SectionGlobals'].get(option('victory'))))))
        except (TypeError, ValueError):
            family = 'victory'
    if family == 'menu_music':
        # Never set : behind the menus, half the volume of the musics of the games
        return max(5, volume(config, 'start') // 2)
    if (family == 'next' and off(config, 'nextplayer_music')) or (family == 'player_name' and off(config, 'play_firstname')):
        return 0
    try:
        multiplier = float(config.config['SectionGlobals'].get('sound_multiplier', 100))
    except (TypeError, ValueError):
        return 100
    return round(multiplier) if 0 <= multiplier <= 100 else 100


def volume(config, family):
    '''
    The volume of a family, 0 to 100
    '''
    # (a family absent from the file : its default, not the False of get_value, silent)
    value = config.get_value('SectionGlobals', option(family), False, None)
    try:
        return max(0, min(100, int(float(value))))
    except (TypeError, ValueError):
        return default(config, family)


def never_played(config):
    '''
    A new borne : no config file yet, or one the game never wrote (put on the card by the page of
    configuration : it has no sound_multiplier, which every version of the game writes)
    '''
    if not getattr(config, 'file_exists', True):
        return True
    try:
        with open(config.configFile, encoding='utf-8-sig') as file:
            return not any(re.match(r'\s*sound_multiplier\s*[:=]', line) for line in file)
    except (OSError, AttributeError, UnicodeDecodeError):
        return False


def convert(config):
    '''
    The families never set given the volume the settings of before made : nothing sounds
    different (the old settings are left in the file, not read any more once converted).
    True : something was written in config
    '''
    values = config.config['SectionGlobals']
    first = values.get(option('start')) in (None, '', False)
    missing = [family for family in FAMILIES if values.get(option(family)) in (None, '', False)]
    new = never_played(config)
    for family in missing:
        # (the voices of an online game : as loud as the game, a microphone is not as loud as the sounds)
        values[option(family)] = str(NEW_SHARE if new and family != 'voices' else default(config, family))
    changed = bool(missing)
    if new:
        if values.get('intro_volume') in (None, '', False):
            values['intro_volume'] = str(NEW_INTRO)
        return changed
    if first and values.get('intro_volume') in (None, '', False):
        # The intro of the Raspberry (scripts/Intro.sh) played at the volume times the multiplier of the sounds,
        # which is in no menu now : its volume is written, where it can be seen and changed
        try:
            multiplier = float(values.get('sound_multiplier', 100))
            general = float(values.get('soundvolume', 100))
        except (TypeError, ValueError):
            multiplier = 100
        if 0 <= multiplier < 100:
            values['intro_volume'] = str(round(max(0, min(100, general)) * multiplier / 100))
            changed = True
    return changed
