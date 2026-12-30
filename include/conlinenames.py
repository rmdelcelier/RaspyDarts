'''
The names shown in the online games : the account of a player plays as its pseudo (« Testeur_One » : no
space, no accent), which stays the name sent and compared everywhere ; the bornes show the « nom sur la
borne » of its account of RaspyHub instead (« Testeur One »), given by its borne to the others through
the server of the games (NAMES in READY). Only what is drawn changes (include/cfonts.py, show_names).

An account made from a player of the borne has no such name : it is given the one of the player, once
(complete), when its pseudo comes from this name. A pseudo chosen otherwise is left as it is : the name of
the player on the borne may be one he does not show.
'''
import re
import unicodedata

from include import cspectator

LONGEST = 24
MARKS = " ._'-"


def valid(name):
    '''
    The rules of RaspyHub for a name on the borne : letters, digits, space . _ ' -
    '''
    return isinstance(name, str) and 0 < len(name) <= LONGEST and name[0].isalnum() and name[-1] != ' ' \
        and all(char.isalnum() or char in MARKS for char in name) and not cspectator.ANONYMOUS_NAME.match(name)


def pseudo_of(name):
    '''
    The pseudo RaspyHub makes of the name of a player (pseudoLibre) : « Léa B » -> Lea_B
    '''
    plain = ''.join(char for char in unicodedata.normalize('NFD', name) if not 0x300 <= ord(char) <= 0x36f)
    return re.sub(r'[^A-Za-z0-9_-]', '', re.sub(r'\s+', '_', plain))[:14]


def to_complete(name, account):
    '''
    The account of the player name has no name of its own, and its pseudo is this name written as a pseudo
    (made by the borne : a number after it, another account had it)
    '''
    pseudo = str(account.get('pseudo') or '')
    base = pseudo_of(name)
    if account.get('display_name') or name == pseudo or not base or not valid(name):
        return False
    number = r'\d{0,4}' if account.get('managed') else ''
    return re.fullmatch(re.escape(base) + number, pseudo, re.IGNORECASE) is not None


def complete(version, logs):
    '''
    The name of the player given to his account (to_complete), once : taken off since, not given again
    '''
    from include import craspyhub    # pylint: disable=import-outside-toplevel
    accounts = {player.get('uid'): player for player in craspyhub.load().get('players') or []}
    named = set(craspyhub.load().get('named') or [])
    done = set()
    for name, uid in craspyhub.linked_players():
        account = accounts.get(uid) or {}
        if uid in named:
            continue
        if account.get('display_name'):
            # (a name chosen : if he takes it off, not given again)
            done.add(uid)
        elif to_complete(name, account) and craspyhub.set_display_name(uid, name, version):
            done.add(uid)
            logs.info(f"RaspyHub : the account of {name} named as him")
    kept = craspyhub.load()
    if done and kept:
        kept['named'] = sorted(named | done)
        craspyhub.save(kept)


def of_accounts(names):
    '''
    {name online : name shown} of the accounts online of this borne among these names (the others who
    play on the borne have the name of the borne already)
    '''
    from include import craspyhub    # pylint: disable=import-outside-toplevel
    shown = {player.get('uid'): player.get('display_name') for player in craspyhub.load().get('players') or []}
    accounts = {account.casefold(): uid for account, uid in craspyhub.online_accounts().items()}
    found = {name: shown.get(accounts.get(name.casefold())) for name in names}
    return {name: given for name, given in found.items() if valid(given) and given != name}


def in_room(players, given):
    '''
    The names shown in a room : those given (by its bornes) for its players ; the same name as another
    player : the pseudo said too
    '''
    given = {name: shown for name, shown in given.items() if name in players and valid(shown) and shown != name}
    drawn = [given.get(name, name).casefold() for name in players]
    names = [name.casefold() for name in players]
    found = {}
    for name, shown in given.items():
        key = shown.casefold()
        same = drawn.count(key) > 1 or any(other == key for other in names if other != name.casefold())
        found[name] = f'{shown} ({name})' if same else shown
    return found
