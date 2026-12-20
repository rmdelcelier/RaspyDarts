# -*- coding: utf-8 -*-
'''
The sounds of the game by family, each one with its volume (Paramétrage du jeu, tab Son) :
a percentage of the volume of the game, 0 : the family is not heard
'''
import os
import re

FAMILIES = ('start', 'next', 'player', 'hit', 'miss', 'event', 'trophy', 'speech', 'victory', 'victory_music', 'menu')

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
    music at each turn was off, and for the name of the player if they were not announced
    '''
    if family == 'victory_music':
        # Never set : as the victory, whose music it was
        try:
            return max(0, min(100, int(float(config.config['SectionGlobals'].get(option('victory'))))))
        except (TypeError, ValueError):
            family = 'victory'
    if (family == 'next' and off(config, 'nextplayer_music')) or (family == 'player' and off(config, 'play_firstname')):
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


def convert(config, own_sounds=lambda: False):
    '''
    The families never set given the volume the settings of before made : nothing sounds
    different (the old settings are left in the file, not read any more once converted).
    True : something was written in config. own_sounds : whether a player has a sound of his own
    (heard even with the players not announced : their name then kept on, only asked if needed)
    '''
    values = config.config['SectionGlobals']
    missing = [family for family in FAMILIES if values.get(option(family)) in (None, '', False)]
    for family in missing:
        value = default(config, family)
        if family == 'player' and off(config, 'play_firstname') and own_sounds():
            value = default(config, 'hit')
        values[option(family)] = str(value)
    return bool(missing)
