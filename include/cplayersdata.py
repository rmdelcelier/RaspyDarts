'''
Mes joueurs (include/cmyplayers.py) : the players of the borne and what is kept for each of them.

The players are kept in raspydarts.cfg as before, so that the other screens and the versions of
before read them as they did :
- SectionAdvanced > localplayers : all the players of the borne (the « bank of firstnames » of
  before, which the button Ajouter of Choix des joueurs offers) ;
- Favorites > firstnames : the favorite players among them (placed at the start of each game, the
  direct launch). « Joueur 1 »... can be one of them (kept on purpose by some : not taken off).
The robots and the ghosts are not players of the borne : players for a game only (Choix des
joueurs), never kept in these lists.

What is kept for a player, followed when he is renamed, merged into another one or erased :
- his colour (Favorites > players_color) ;
- his avatar chosen (avatars.json) and his photos and drawings (avatars/<his name>-...png) ;
- his trophies and his statistics (players_data.json), those of the evening (session_stats.json) ;
- his scores in the history of the games (scores.db : the games themselves are kept, the other
  players lose nothing) ;
- his darts for his ghost (ghosts/<his name>-....jsonl) ;
- his name in the numbered favorite games whose players are chosen (favorites.yaml).
The statistics already sent to the server raspystats stay as they are (said in the screen).
'''
import json
import os
import re
import sqlite3

from include import cavatars, cghost, cpaths

# The favorites are the players of the start of a game : 12 at most (the games, the colours)
MAX_FAVORITES = 12
# The names given by the game to a player without one (Joueur 3), in the 6 languages
GENERIC = re.compile(r'^(Joueur|Player|Spieler|Jugador|Giocatore|Speler) \d+$', re.IGNORECASE)


# ------------------------------------------------------------------ names
def same(first, second):
    '''
    The same player : his name whatever its case and its spaces around (Rémi, rémi, ' Rémi')
    '''
    return str(first).strip().casefold() == str(second).strip().casefold()


def is_bonus(name):
    '''
    A robot or a ghost : a player for a game only
    '''
    return cavatars.robot_level(name) is not None or cghost.is_ghost(name)


def is_generic(name):
    return bool(GENERIC.match(str(name).strip()))


def split_names(value):
    return [name.strip() for name in str(value or '').split(',') if name.strip()]


def unique(names):
    '''
    Each player once (the first way of writing his name kept)
    '''
    kept = []
    for name in names:
        if not any(same(name, other) for other in kept):
            kept.append(name)
    return kept


def ordered(names):
    '''
    In alphabetical order (whatever the case and the accents of the first letter)
    '''
    return sorted(names, key=lambda name: (name.casefold(), name))


def find(names, name):
    '''
    The way a player is written in a list, None : not in it
    '''
    return next((other for other in names if same(other, name)), None)


# ------------------------------------------------------------------ the lists of raspydarts.cfg
def read(config):
    '''
    (players, favorites) : all the players of the borne and the favorites among them, in
    alphabetical order, without the robots and the ghosts
    '''
    bank = split_names(config.get_value('SectionAdvanced', 'localplayers', False, ''))
    favorites = unique([name for name in split_names(config.get_value('Favorites', 'firstnames', False, ''))
                        if not is_bonus(name)])
    players = unique(favorites + [name for name in bank if not is_bonus(name)])
    return ordered(players), ordered(favorites)


def write(config, players, favorites):
    '''
    The players and the favorites written in raspydarts.cfg (the favorites : those of the players)
    '''
    players = ordered(unique([name for name in players if not is_bonus(name)]))
    favorites = ordered([name for name in players if find(favorites, name) is not None])
    config.config['SectionAdvanced']['localplayers'] = ','.join(players)
    config.config['Favorites']['firstnames'] = ','.join(favorites)
    config.write_file()


def normalize(config):
    '''
    At the start : the favorites among the players (both lists of before put together), the robots
    and the ghosts taken off. True if raspydarts.cfg was written
    '''
    players, favorites = read(config)
    before = (str(config.get_value('SectionAdvanced', 'localplayers', False, '') or ''),
              str(config.get_value('Favorites', 'firstnames', False, '') or ''))
    # Once (a marker in the folder of the user) : the players known by their trophies put in
    # Disponibles ; one taken off afterwards does not come back
    marker = os.path.join(cpaths.user_dir(), '.mes-joueurs')
    if not os.path.exists(marker):
        players = players + trophy_players(config)
        try:
            with open(marker, 'w', encoding='utf-8') as file:
                file.write('Mes joueurs : joueurs des trophées repris\n')
        except OSError:
            pass
    if before == (','.join(ordered(unique(players))), ','.join(favorites)):
        return False
    write(config, players, favorites)
    return True


def add_known(config, names):
    '''
    The players of a game (Choix des joueurs) not known yet added to the players of the borne (not
    the robots, the ghosts, Joueur 3...). True if one was added
    '''
    players, favorites = read(config)
    added = [name.strip() for name in names if name and name.strip() and not is_bonus(name) and not is_generic(name)
             and find(players, name) is None]
    added = unique(added)
    if not added:
        return False
    write(config, players + added, favorites)
    return True


def take_linked(config, logs):
    '''
    The players added to the borne on compte.raspyhub.fr (Mes bornes > Ajouter des joueurs) put among its
    players : the QR code links a player the borne has, they come without one. True if one was added
    '''
    from include import craspyhub    # pylint: disable=import-outside-toplevel
    try:
        if not craspyhub.linked():
            return False
        players, _favorites = read(config)
        had = trophy_players(config)
        names = craspyhub.players_to_take(lambda name: find(players, name) is not None,
                                          lambda name: find(had, name) is not None)
        if not names or not add_known(config, names):
            return False
        logs.info(f"Players : {len(names)} player(s) added from RaspyHub")
        return True
    except (OSError, ValueError) as error:
        logs.error(f"Players : those of RaspyHub not added ({error})")
        return False


def trophy_players(config):
    '''
    The players the borne knows by their trophies and statistics, not among its players (Joueur 3,
    the robots, the ghosts and the totals of the file left out)
    '''
    players, _favorites = read(config)
    data = load_json(cpaths.trophies_file())
    names = [str(name).strip() for name in data if isinstance(name, str) and name.strip() and not name.startswith('_')]
    return ordered(unique([name for name in names if not is_generic(name) and not is_bonus(name)
                           and find(players, name) is None]))


# ------------------------------------------------------------------ the colours
def colours(config):
    return config.get_players_color()


def write_colours(config, values):
    config.config['Favorites']['players_color'] = str(values)


# ------------------------------------------------------------------ files
def load_json(path):
    try:
        with open(path, encoding='utf-8') as file:
            data = json.load(file)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_json(path, data):
    temporary = f"{path}.tmp"
    with open(temporary, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    os.replace(temporary, path)


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def merged_stats(target, source):
    '''
    The statistics of two players as one : the counts and the sums added, the averages of each game
    computed again from them (as include/ctrophies.py does), the other values : the target's
    '''
    result = dict(target)
    for key, value in source.items():
        if key.startswith(('moyenne_', 'ppr_moyen_')):
            continue
        if number(value) and number(result.get(key, 0)):
            result[key] = result.get(key, 0) + value
        elif key not in result:
            result[key] = value
    keys = set(target) | set(source)
    for key in keys:
        if key.startswith('moyenne_mpr_'):
            game = key[len('moyenne_mpr_'):]
            games = result.get(f"parties_jouees_{game}")
            if number(result.get(f"cumul_mpr_{game}")) and number(games) and games:
                result[key] = round(result[f"cumul_mpr_{game}"] / games, 2)
        elif key.startswith('moyenne_ppd_'):
            game = key[len('moyenne_ppd_'):]
            games = result.get(f"parties_ppd_{game}")
            if number(result.get(f"cumul_ppd_{game}")) and number(games) and games:
                result[key] = round(result[f"cumul_ppd_{game}"] / games, 2)
        elif key.startswith(('moyenne_ppr_', 'ppr_moyen_')):
            # The averages of before 10/2026 : weighed by the games of each
            game = key[len('moyenne_ppr_'):] if key.startswith('moyenne_ppr_') else key[len('ppr_moyen_'):]
            first, second = target.get(key), source.get(key)
            if number(first) and number(second):
                weight1 = target.get(f"parties_jouees_{game}") if number(target.get(f"parties_jouees_{game}")) else 1
                weight2 = source.get(f"parties_jouees_{game}") if number(source.get(f"parties_jouees_{game}")) else 1
                result[key] = round((first * weight1 + second * weight2) / max(1, weight1 + weight2), 2)
            elif number(second):
                result[key] = second
        elif key.startswith('moyenne_') and key not in result:
            # (another average : the target's, else the source's)
            result[key] = source[key]
    return result


def merged_entry(target, source):
    '''
    A player of players_data.json or session_stats.json merged into another one
    '''
    result = dict(target) if isinstance(target, dict) else {}
    source = source if isinstance(source, dict) else {}
    if isinstance(source.get('trophies'), list) or isinstance(result.get('trophies'), list):
        trophies = list(result.get('trophies') or [])
        trophies += [trophy for trophy in source.get('trophies') or [] if trophy not in trophies]
        result['trophies'] = trophies
    result['stats'] = merged_stats(result.get('stats') or {}, source.get('stats') or {})
    for key, value in source.items():
        if key not in result:
            result[key] = value
    return result


def follow_entries(players, old, new):
    '''
    In a dict of players : old renamed new (new None : old taken off ; new there already : merged).
    True if it changed
    '''
    key = next((name for name in players if isinstance(name, str) and not name.startswith('_') and same(name, old)), None)
    if key is None:
        return False
    entry = players.pop(key)
    if new is None:
        return True
    target = next((name for name in players if isinstance(name, str) and same(name, new)), None)
    if target is None:
        players[new] = entry
    else:
        players[target] = merged_entry(players[target], entry)
    return True


def follow_trophies(old, new, logs):
    '''
    The trophies and the statistics (players_data.json), those of the evening (session_stats.json)
    and of the days before (stats_jour/AAAA-MM-JJ.json)
    '''
    path = cpaths.trophies_file()
    days = os.path.join(os.path.dirname(path), 'stats_jour')
    files = [(path, None), (os.path.join(os.path.dirname(path), 'session_stats.json'), 'players')]
    if os.path.isdir(days):
        files += [(os.path.join(days, name), 'players') for name in sorted(os.listdir(days)) if name.endswith('.json')]
    for file, inside in files:
        if not os.path.isfile(file):
            continue
        try:
            data = load_json(file)
            players = data.get(inside) if inside else data
            if isinstance(players, dict) and follow_entries(players, old, new):
                save_json(file, data)
        except OSError as error:
            logs.warning(f"Players : {file} not changed for {old} ({error})")


def follow_scores(old, new, logs):
    '''
    The scores of the history of the games (scores.db) : renamed, or taken off (new None)
    '''
    path = os.path.join(cpaths.user_dir(), 'scores.db')
    if not os.path.isfile(path):
        return
    try:
        with sqlite3.connect(path) as base:
            names = [row[0] for row in base.execute('SELECT DISTINCT playername FROM scores') if row[0]]
            for name in names:
                if not same(name, old):
                    continue
                if new is None:
                    base.execute('DELETE FROM scores WHERE playername = ?', (name,))
                else:
                    base.execute('UPDATE scores SET playername = ? WHERE playername = ?', (new, name))
    except sqlite3.Error as error:
        logs.warning(f"Players : scores of {old} not changed ({error})")


def follow_ghost(old, new, logs):
    '''
    His darts for his ghost : renamed (added to those of new if he has some), or deleted
    '''
    source = cghost.file_of(old)
    try:
        if os.path.isfile(source):
            if new is None:
                os.remove(source)
            else:
                target = cghost.file_of(new)
                if target != source:
                    if os.path.isfile(target):
                        with open(source, encoding='utf-8') as file:
                            lines = file.readlines()
                        with open(target, 'a', encoding='utf-8') as file:
                            file.writelines(lines)
                        os.remove(source)
                        darts = cghost.read(new)
                        with open(f"{target}.tmp", 'w', encoding='utf-8') as file:
                            file.writelines(json.dumps(item) + '\n' for item in darts[-cghost.KEPT:])
                        os.replace(f"{target}.tmp", target)
                    else:
                        os.replace(source, target)
    except OSError as error:
        logs.warning(f"Players : darts of {old} for his ghost not changed ({error})")
    cghost.forget()


def follow_avatar(old, new):
    '''
    His avatar chosen and his photos and drawings : named after new (new keeps his own avatar if he
    has one : a merge), or deleted (new None)
    '''
    avatars = cavatars.Avatars()
    avatars.refresh()
    old_key = avatars.key(old)
    chosen = avatars.chosen.get(old_key)
    if new is None:
        for file in cavatars.own_images(old):
            try:
                os.remove(file)
            except OSError:
                pass
        if avatars.chosen.pop(old_key, None) is not None:
            avatars.save()
        return
    renamed = cavatars.rename_own(old, new, chosen)
    new_key = avatars.key(new)
    if old_key == new_key:
        if renamed != chosen and chosen is not None:
            avatars.chosen[new_key] = renamed
            avatars.save()
        return
    avatars.chosen.pop(old_key, None)
    if chosen is not None and avatars.chosen.get(new_key) is None:
        avatars.chosen[new_key] = renamed
    avatars.save()


def follow_colour(config, old, new):
    values = colours(config)
    key = next((name for name in values if same(name, old)), None)
    if key is None:
        return
    value = values.pop(key)
    if new is not None and find(list(values), new) is None:
        values[new] = value
    write_colours(config, values)


def follow_favorite_games(old, new, logs):
    '''
    His name in the numbered favorite games whose players are chosen : renamed, or taken off (a
    favorite left without a player : its players asked at its launch)
    '''
    from include import cfavorites    # pylint: disable=import-outside-toplevel
    favorites = cfavorites.Favorites(logs)
    data = favorites.read()
    changed = False
    for favorite in data.values():
        if not isinstance(favorite, dict) or not isinstance(favorite.get('names'), list):
            continue
        names = [str(name) for name in favorite['names']]
        if find(names, old) is None:
            continue
        names = unique([new if same(name, old) else name for name in names if new is not None or not same(name, old)])
        favorite['names'] = names
        if not names and favorite.get('mode') == 'choose':
            favorite['mode'] = 'ask'
        if favorite.get('mode') == 'choose':
            favorite['players'] = max(1, len(names))
        changed = True
    if changed:
        try:
            favorites.write(data)
        except Exception as error:    # pylint: disable=broad-except
            logs.warning(f"Players : favorite games not changed for {old} ({error})")


def follow_journal(old, new, logs):
    '''
    His lines of the journal of the games (include/cjournal.py) : renamed, merged, or left out (new None)
    '''
    from include import cjournal    # pylint: disable=import-outside-toplevel
    try:
        cjournal.follow(old, new)
    except (OSError, ValueError) as error:
        logs.warning(f"Players : journal of the games not changed for {old} ({error})")


def follow_raspyhub(old, new, logs):
    '''
    His account of RaspyHub (include/craspyhub.py) follows him
    '''
    from include import craspyhub    # pylint: disable=import-outside-toplevel
    try:
        craspyhub.renamed(old, new)
    except (OSError, ValueError) as error:
        logs.warning(f"Players : account of RaspyHub not followed for {old} ({error})")


def follow_everywhere(config, logs, old, new):
    follow_colour(config, old, new)
    follow_raspyhub(old, new, logs)
    follow_journal(old, new, logs)
    follow_avatar(old, new)
    follow_trophies(old, new, logs)
    follow_scores(old, new, logs)
    follow_ghost(old, new, logs)
    follow_favorite_games(old, new, logs)


# ------------------------------------------------------------------ what Mes joueurs does
def rename(config, logs, old, new):
    '''
    A player renamed, everything of his with him (new is not the name of another player : see merge)
    '''
    players, favorites = read(config)
    favorite = find(favorites, old) is not None
    players = [new if same(name, old) else name for name in players]
    favorites = [new if same(name, old) else name for name in favorites]
    if favorite and find(favorites, new) is None:
        favorites.append(new)
    follow_everywhere(config, logs, old, new)
    write(config, players, favorites)
    logs.info(f"Players : {old} renamed {new}")


def merge(config, logs, source, target):
    '''
    A player merged into another one : his statistics, trophies, scores, darts and photos are the
    target's now, he is gone (a favorite : the target is one)
    '''
    players, favorites = read(config)
    favorite = find(favorites, source) is not None
    players = [name for name in players if not same(name, source)]
    favorites = [name for name in favorites if not same(name, source)]
    if favorite and find(favorites, target) is None and len(favorites) < MAX_FAVORITES:
        favorites.append(target)
    follow_everywhere(config, logs, source, target)
    write(config, players, favorites)
    logs.info(f"Players : {source} merged into {target}")


def forget(config, logs, name):
    '''
    A player taken off the players of the borne : everything of his kept (his colour too : he finds
    it all again if he comes back)
    '''
    players, favorites = read(config)
    write(config, [other for other in players if not same(other, name)], [other for other in favorites if not same(other, name)])
    logs.info(f"Players : {name} taken off (everything of his kept)")


def erase(config, logs, name):
    '''
    A player taken off and everything of his erased (but what the server raspystats received)
    '''
    players, favorites = read(config)
    follow_everywhere(config, logs, name, None)
    write(config, [other for other in players if not same(other, name)], [other for other in favorites if not same(other, name)])
    logs.info(f"Players : {name} erased with everything of his")


def add(config, name):
    '''
    A player added to the players of the borne (not a favorite)
    '''
    players, favorites = read(config)
    if find(players, name) is None:
        write(config, players + [name], favorites)


def set_favorite(config, name, favorite):
    '''
    A player made a favorite or not. False : 12 favorites already
    '''
    players, favorites = read(config)
    if favorite:
        if find(favorites, name) is not None:
            return True
        if len(favorites) >= MAX_FAVORITES:
            return False
        favorites.append(name)
    else:
        favorites = [other for other in favorites if not same(other, name)]
    write(config, players, favorites)
    return True
