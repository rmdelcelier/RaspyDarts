"""
Spectators of an online game : a light copy of the match, sent by the thread of the chat
(include/cchat.py), nothing on the network from the thread of the game. The players who stay
anonymous (hidden_among) : « Joueur 2 » for the spectators, never for the players of the game
"""
import math
import re

# Columns of a Cricket, players sent at most
CRICKET_COLUMNS = 7
MOST_PLAYERS = 26

# The name told outside of the game for a player who stays anonymous (his place in the game) : the same
# on every borne of the room, written in the language of the one which shows it (shown_name)
ANONYMOUS = 'Joueur {}'
ANONYMOUS_NAME = re.compile(r'^Joueur (\d{1,2})$')


def hidden_among(names, config):
    '''
    Those of these players of this borne who stay anonymous for the spectators : all of them (Paramètres >
    Réglages jeux en ligne > Montrer nos noms : Non), else those whose account of RaspyHub is not
    « visible des autres »
    '''
    from include import craspyhub    # pylint: disable=import-outside-toplevel
    if str(config.get_value('SectionGlobals', 'online_names', False, None)) == 'False':
        return list(names)
    accounts = craspyhub.players_with_accounts()
    consents = {player.get('uid'): player.get('consents') for player in craspyhub.load().get('players') or []
                if isinstance(player, dict)}
    hidden = []
    for name in names:
        given = consents.get(craspyhub.uid_of(name, accounts))
        if isinstance(given, dict) and not given.get('visible'):
            hidden.append(name)
    return hidden


def public_names(names, hidden):
    '''
    The names of the players of a game as the spectators read them
    '''
    return [ANONYMOUS.format(index + 1) if name in hidden else name for index, name in enumerate(names)]


def shown_name(name, translate):
    '''
    A name received, written here : « Joueur 2 » in the language of the borne
    '''
    found = ANONYMOUS_NAME.match(str(name))
    return translate('watch-anonymous').replace('{n}', found.group(1)) if found else str(name)


def cricket_snapshot(game, players):
    '''
    The real columns of a Cricket (its score is not computed again), None for another game
    '''
    name = f'{getattr(game, "logo", "")} {type(game).__module__}'
    if 'cricket' not in name.lower():
        return None
    targets = getattr(game, 'headers', ())
    if not isinstance(targets, (list, tuple)) or len(targets) != CRICKET_COLUMNS:
        return None
    targets = [str(value) for value in targets]
    if any(value != 'B' and value not in [str(number) for number in range(1, 21)] for value in targets):
        return None
    try:
        # Before the first dart, a column can still be empty
        marks = [[max(0, min(3, int(player.columns[column][0] or 0))) for column in range(CRICKET_COLUMNS)]
                 for player in players[:MOST_PLAYERS]]
    except (TypeError, ValueError, AttributeError, IndexError, OverflowError):
        return None
    return {'targets': targets, 'marks': marks,
            'cutthroat': bool(getattr(game, 'cutthroat', False)),
            'crazy': bool(getattr(game, 'crazy', False))}


def snapshot(game, players, room, server, actual_round, actual_player, set_number, nb_sets, hidden=()):
    '''
    The state of the match : the room, its players and their scores, the darts of the turn, the
    columns of a Cricket. hidden : the players who stay anonymous, their name not in it. None : nothing to show
    '''
    if game is None or not players:
        return None
    roster = []
    names = public_names([player.name for player in players], hidden)
    for name, player in zip(names[:MOST_PLAYERS], players):
        score = getattr(player, 'score', None)
        if isinstance(score, (int, float)) and not isinstance(score, bool) and math.isfinite(score):
            score = str(round(score, 2))[:16]
        else:
            score = None
        roster.append({'name': str(name)[:40], 'score': score})
        if player.name in hidden:
            roster[-1]['anonymous'] = True
    data = {'room': str(room)[:80], 'server': str(server)[:160],
            'round': int(actual_round), 'max_round': int(getattr(game, 'max_round', 0) or 0),
            'active': int(actual_player), 'set': int(set_number), 'max_sets': int(nb_sets),
            'players': roster}
    # The darts of the turn of the active player
    darts = getattr(players[actual_player], 'darts', []) if 0 <= actual_player < len(players) else []
    if not isinstance(darts, (list, tuple)):
        darts = []
    data['darts'] = [str(hit)[:8] if hit is not None else '' for hit in darts[:3]]
    data['darts'] += [''] * (3 - len(data['darts']))
    cricket = cricket_snapshot(game, players)
    if cricket is not None:
        data['cricket'] = cricket
    return data


def publish(display, data):
    '''
    The state of the match (snapshot) given to the client of the chat, which sends it when it can.
    The borne which created the game is the source for all the players (each one, when a player stays
    anonymous : a borne which does not know how to hide him is not listened to)
    '''
    client = getattr(display, '_lobby_chat_client', None)
    if client is None or not data:
        return
    data = dict(data, type='match_live')
    with client.lock:
        activity = client.game_activity
        names = [row['name'] for row in data['players']]
        if activity.get('playing') and activity.get('players') != names:
            client.game_activity = dict(activity, players=names)
            client.activity_version += 1
        client.match_live = data
