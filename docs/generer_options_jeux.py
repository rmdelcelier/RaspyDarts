#!/usr/bin/env python3
'''
docs/options-des-jeux.json : the options of every game of RaspyDarts, for the tournaments of RaspyHub
(the organiser imposes the options of a match, the borne locks them). Read from the games without
running them (OPTIONS, OPTION_CHOICES, OPTION_WHEN of games/<category>/<game>.py) and from the 6
language files. To run again when a game or an option changes :

    python3 docs/generer_options_jeux.py
'''
import ast
import json
import os
import re
import unicodedata
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'options-des-jeux.json')
LANGS = {'fr': 'fr_FR', 'en': 'en_GB', 'de': 'de_DE', 'es': 'es_ES', 'it': 'it_IT', 'nl': 'nl_NL'}

sys.path.insert(0, ROOT)
from include.cresult import family    # noqa: E402  pylint: disable=wrong-import-position

# Options which change only the look of the game, never its rules : left to the players even when a
# tournament imposes the others
LOOK_ONLY = ('theme', 'display', 'colorised', 'color_palette', 'video')
# Options shown only with an even number of players (teams), as in the screen of the options
TEAMS_ONLY = ('Teaming', 'optionteamscore', 'optionhandicap')
# The values of « Manches » in Qui joue ? (include/cplayersscreen.py)
SETS = [1, 2, 3, 5, 10]


def read_po(path):
    ''' {msgid: msgstr} of a language file (its lines joined) '''
    texts, key, value, field = {}, None, None, None
    def unquote(text):
        return json.loads(text) if text.startswith('"') else ''
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('msgid '):
            if key is not None and value:
                texts[key] = value
            key, value, field = unquote(line[6:].strip()), '', 'id'
        elif line.startswith('msgstr '):
            value, field = unquote(line[7:].strip()), 'str'
        elif line.startswith('"') and field == 'id':
            key += unquote(line)
        elif line.startswith('"') and field == 'str':
            value += unquote(line)
    if key is not None and value:
        texts[key] = value
    return texts


def module_constants(path, names):
    ''' Literal constants of a file read without running it (include/coptionschoice.py needs pygame) '''
    found = {}
    for node in ast.parse(open(path, encoding='utf-8').read()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id in names:
            found[node.targets[0].id] = ast.literal_eval(node.value)
    return found


_LIMITS = module_constants(os.path.join(ROOT, 'include', 'coptionschoice.py'), ('NUMBER_LIMITS', 'NUMBER_STEP', 'GRIDS'))
NUMBER_LIMITS, NUMBER_STEP, GRIDS = _LIMITS['NUMBER_LIMITS'], _LIMITS['NUMBER_STEP'], _LIMITS['GRIDS']
PO = {short: read_po(os.path.join(ROOT, 'locales', folder, 'LC_MESSAGES', 'pydarts.po')) for short, folder in LANGS.items()}


def texts(*keys, fallback=None):
    ''' {lang: text} : the first key translated, as the game looks for it ; fallback : the key itself '''
    found = {}
    for short in LANGS:
        for key in keys:
            if PO[short].get(key):
                found[short] = PO[short][key]
                break
        else:
            found[short] = fallback if fallback is not None else keys[0]
    return found


def constants(path):
    ''' The literal OPTIONS, OPTION_CHOICES, OPTION_WHEN and NB_DARTS of a game file '''
    wanted = {}
    for node in ast.parse(open(path, encoding='utf-8').read()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ('OPTIONS', 'OPTION_CHOICES', 'OPTION_WHEN', 'NB_DARTS'):
                try:
                    wanted[name] = ast.literal_eval(node.value)
                except ValueError:
                    pass
    return wanted


def plain(text):
    ''' As include/coptionschoice.plain : lower case, letters and digits, no accents '''
    text = unicodedata.normalize('NFKD', str(text)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', text.lower())


def described_options(description):
    ''' As include/coptionschoice.described_options : [(name, text)] of the lines « - Name : text » '''
    found = []
    for line in str(description).splitlines():
        stripped = line.strip()
        if stripped.startswith('- ') and ':' in stripped:
            name, text = stripped[2:].split(':', 1)
            found.append([name.strip(), text.strip()])
        elif stripped and found and found[-1] is not None:
            found[-1][1] = f'{found[-1][1]} {stripped}'.strip()
        elif not stripped and found:
            found.append(None)
    return [item for item in found if item]


def helps(game, name, labels):
    ''' {lang: help} : Help-<game>-<option>, Help-<option>, else the line of the description of the game naming it '''
    found = texts(f'Help-{game}-{name}', f'Help-{name}', fallback='')
    for short in LANGS:
        if found[short]:
            continue
        wanted = plain(labels[short])
        for described, text in described_options(PO[short].get(f'Description-{game}', '')) if wanted else []:
            own = plain(re.sub(r'\(.*?\)', '', described))
            if own and (own in wanted or wanted in own):
                found[short] = text
                break
    return found


def option_entry(game, name, default, choices, when):
    ''' What RaspyHub needs to show and check an option '''
    labels = texts(f'{game}-{name}', f'AllGame-{name}', fallback=name) if name != 'theme' else texts('colorset')
    entry = {'key': name, 'default': default, 'label': labels, 'help': helps(game, name, labels)}
    if isinstance(default, bool):
        entry['type'] = 'bool'
    elif name == 'xgrille' or choices:
        entry['type'] = 'choice'
        values = GRIDS if name == 'xgrille' else choices
        entry['choices'] = [{'value': value, 'label': texts(str(text), fallback=str(text))} for value, text in values]
    elif name == 'theme':
        # The themes are those installed on each borne : a free text, « default » = the one of the borne
        entry['type'] = 'text'
    else:
        try:
            int(str(default))
            low, high = NUMBER_LIMITS.get(name, (0, 500))
            entry.update(type='number', min=low, max=high, step=NUMBER_STEP.get(name, 1))
        except ValueError:
            entry['type'] = 'text'
    entry['look_only'] = name in LOOK_ONLY
    if name.endswith(TEAMS_ONLY):
        entry['teams_only'] = True
    if when:
        entry['shown_when'] = when
    return entry


def main():
    games = {}
    for category in sorted(os.listdir(os.path.join(ROOT, 'games'))):
        folder = os.path.join(ROOT, 'games', category)
        if not os.path.isdir(folder):
            continue
        for file_name in sorted(os.listdir(folder)):
            if not file_name.endswith('.py') or file_name.startswith(('_', 'tmp')):
                continue
            game = file_name[:-3]
            found = constants(os.path.join(folder, file_name))
            if 'OPTIONS' not in found:
                continue
            choices, when = found.get('OPTION_CHOICES') or {}, found.get('OPTION_WHEN') or {}
            games[game] = {
                'category': category,
                'family': family(game),
                'name': texts(f'{game}-name', fallback=game.replace('_', ' ')),
                'options': [option_entry(game, name, default, choices.get(name), when.get(name))
                            for name, default in found['OPTIONS'].items()],
            }
    version_file = os.path.join(ROOT, 'VERSION')
    version = open(version_file, encoding='utf-8').readline().strip() if os.path.isfile(version_file) else None
    data = {
        'about': 'Options of the games of RaspyDarts, for the tournaments of RaspyHub. Generated by docs/generer_options_jeux.py.',
        'raspydarts_version': version,
        'sets': SETS,
        'games': games,
    }
    with open(OUT, 'w', encoding='utf-8', newline='\n') as out:
        json.dump(data, out, ensure_ascii=False, indent=1)
        out.write('\n')
    print(f'{OUT} : {len(games)} jeux, {sum(len(g["options"]) for g in games.values())} options')


if __name__ == '__main__':
    main()
