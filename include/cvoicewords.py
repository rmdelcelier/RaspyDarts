"""
Commande vocale : what can be said, in the 6 languages of the game, and the command found in a
phrase heard.

- A command is always said after the name called first (WAKE) : « fléchettes, joueur suivant ».
  It is looked for inside the phrase heard (a crowd adds words before and after it).
- Each language has its own phrases, made of words known by its model (include/cvoice.py) : a
  word the model does not know is never heard. The reader leaves such a phrase out and says it
  (the name of a game, above all : its favorite is then called by its number).
- The commands which would annoy (the last dart cancelled, the game left) are said in several
  words : a single word was found once in the noise of a crowd.
"""

import re

# Where a command does something : in a game, in the main menu, in the other menus
GAME, MAIN, MENU = 'game', 'main', 'menu'
PLACES = {'next': (GAME,), 'undo': (GAME,), 'miss': (GAME,), 'leave': (GAME,),
          'louder': (GAME, MAIN, MENU), 'softer': (GAME, MAIN, MENU), 'mute': (GAME, MAIN, MENU),
          'theme': (MAIN,), 'restart': (MAIN,), 'favorite': (MAIN,)}
# The order of the list shown
COMMANDS = ('next', 'undo', 'miss', 'leave', 'louder', 'softer', 'mute', 'theme', 'restart')

WAKE = {
    'fr': ('fléchettes', 'fléchette'),
    'en': ('darts', 'dart'),
    'de': ('darts', 'pfeile'),
    'es': ('dardos', 'dardo'),
    'it': ('freccette', 'freccetta'),
    'nl': ('darts', 'pijltjes'),
}

# The first phrase of a command is the one shown on the screen. {n} : the number of a favorite,
# {game} : its game
PHRASES = {
    'fr': {
        'next': ('joueur suivant',),
        'undo': ('annule le dernier tir', 'annuler le dernier tir', 'annule la dernière fléchette'),
        'miss': ('tir manqué', 'tir raté'),
        'leave': ('retour au menu', 'menu principal'),
        'louder': ('monte le son', 'augmente le volume', 'monte le volume'),
        'softer': ('baisse le son', 'baisse le volume'),
        'mute': ('coupe le son',),
        'theme': ('thème suivant', 'change de thème'),
        'restart': ('relance le logiciel', 'redémarre le logiciel'),
        'favorite': ('lance le favori {n}', 'lance favori {n}'),
        'game': ('lance {game}', 'lance un {game}', 'lance le {game}'),
    },
    'en': {
        'next': ('next player',),
        'undo': ('undo last throw', 'undo the last throw', 'cancel last throw', 'cancel the last throw'),
        'miss': ('missed throw', 'missed dart'),
        'leave': ('back to the menu', 'back to menu', 'main menu'),
        'louder': ('volume up', 'turn up the volume'),
        'softer': ('volume down', 'turn down the volume'),
        'mute': ('mute the sound', 'sound off'),
        'theme': ('next theme', 'change the theme'),
        'restart': ('restart the software',),
        'favorite': ('start favourite {n}', 'start favorite {n}'),
        'game': ('start {game}', 'play {game}'),
    },
    'de': {
        'next': ('nächster spieler', 'nächste spielerin'),
        'undo': ('letzten wurf zurücknehmen', 'letzten wurf löschen'),
        'miss': ('wurf daneben', 'wurf verfehlt'),
        'leave': ('zurück zum menü', 'zurück zum hauptmenü'),
        'louder': ('ton lauter', 'lauter machen'),
        'softer': ('ton leiser', 'leiser machen'),
        'mute': ('ton aus',),
        'theme': ('nächstes thema', 'thema wechseln', 'nächstes design'),
        'restart': ('software neu starten', 'programm neu starten'),
        'favorite': ('starte favorit {n}',),
        'game': ('starte {game}', 'spiele {game}'),
    },
    'es': {
        'next': ('siguiente jugador', 'jugador siguiente'),
        'undo': ('anula el último tiro', 'anular el último tiro', 'anula el último dardo'),
        'miss': ('tiro fallado',),
        'leave': ('volver al menú', 'menú principal'),
        'louder': ('sube el volumen', 'sube el sonido'),
        'softer': ('baja el volumen', 'baja el sonido'),
        'mute': ('quita el sonido',),
        'theme': ('siguiente tema', 'cambia de tema'),
        'restart': ('reinicia el programa',),
        'favorite': ('lanza el favorito {n}', 'lanza favorito {n}'),
        'game': ('lanza {game}', 'lanza el {game}'),
    },
    'it': {
        'next': ('prossimo giocatore', 'giocatore successivo'),
        'undo': ('annulla ultimo tiro', "annulla l'ultimo tiro", "annulla l' ultimo tiro"),
        'miss': ('tiro mancato', 'tiro sbagliato'),
        'leave': ('torna al menu', 'menu principale'),
        'louder': ('alza il volume',),
        'softer': ('abbassa il volume',),
        'mute': ('togli il suono',),
        'theme': ('prossimo tema', 'cambia tema'),
        'restart': ('riavvia il programma',),
        'favorite': ('avvia il preferito {n}', 'avvia preferito {n}'),
        'game': ('avvia {game}', 'avvia il {game}'),
    },
    'nl': {
        'next': ('volgende speler',),
        'undo': ('laatste worp annuleren', 'laatste worp ongedaan maken'),
        'miss': ('worp gemist', 'pijl gemist'),
        'leave': ('terug naar het menu', 'terug naar menu'),
        'louder': ('geluid harder', 'volume omhoog'),
        'softer': ('geluid zachter', 'volume omlaag'),
        'mute': ('geluid uit',),
        'theme': ('volgende thema', 'ander thema'),
        'restart': ('programma opnieuw starten', 'software opnieuw starten'),
        'favorite': ('start favoriet {n}',),
        'game': ('start {game}', 'speel {game}'),
    },
}

# 1 to 9, then « cent un » : 301, 501... (a part : what is said after the number of hundreds)
NUMBERS = {
    'fr': ('un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf'),
    'en': ('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'),
    'de': ('eins', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun'),
    'es': ('uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve'),
    'it': ('uno', 'due', 'tre', 'quattro', 'cinque', 'sei', 'sette', 'otto', 'nove'),
    'nl': ('één', 'twee', 'drie', 'vier', 'vijf', 'zes', 'zeven', 'acht', 'negen'),
}
HUNDREDS = {
    'fr': {3: ('trois cent un', 'trois cent'), 5: ('cinq cent un', 'cinq cent'), 7: ('sept cent un', 'sept cent'),
           9: ('neuf cent un', 'neuf cent')},
    'en': {3: ('three oh one', 'three hundred and one'), 5: ('five oh one', 'five hundred and one'),
           7: ('seven oh one', 'seven hundred and one'), 9: ('nine oh one', 'nine hundred and one')},
    'de': {3: ('dreihunderteins', 'drei hundert eins'), 5: ('fünfhunderteins', 'fünf hundert eins'),
           7: ('siebenhunderteins', 'sieben hundert eins'), 9: ('neunhunderteins', 'neun hundert eins')},
    'es': {3: ('trescientos uno',), 5: ('quinientos uno',), 7: ('setecientos uno',), 9: ('novecientos uno',)},
    'it': {3: ('trecentouno', 'trecento uno'), 5: ('cinquecentouno', 'cinquecento uno'),
           7: ('settecentouno', 'settecento uno'), 9: ('novecentouno', 'novecento uno')},
    'nl': {3: ('driehonderdeen', 'driehonderd één', 'drie honderd één'), 5: ('vijfhonderdeen', 'vijfhonderd één', 'vijf honderd één'),
           7: ('zevenhonderdeen', 'zevenhonderd één', 'zeven honderd één'), 9: ('negenhonderdeen', 'negenhonderd één', 'negen honderd één')},
}
LANGUAGES = tuple(WAKE)


def game_names(game, options, language):
    '''
    How a game can be said, the best first : its name ; 301, 501... for a Ho One, by its number
    '''
    if game == 'Ho_One':
        try:
            start = int((options or {}).get('startingat') or 301)
        except (TypeError, ValueError):
            start = 301
        return HUNDREDS[language].get(start // 100, ()) if start % 100 == 1 else ()
    if any(character.isdigit() for character in game):
        # (321 Zlip, Big6... : called by the number of the favorite)
        return ()
    name = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', game)
    return (re.sub(r'[_\-\s]+', ' ', name).strip().lower(),)


def commands(language, favorites=()):
    '''
    All that can be said : [(phrase, command)] with the name called first. favorites : those
    numbered, [(fav1, {game, options})] ; two of the same name : the first one has it
    '''
    said = PHRASES[language]
    found = []
    taken = set()

    def add(phrase, command):
        if phrase not in taken:
            taken.add(phrase)
            found.extend((f'{wake} {phrase}', command) for wake in WAKE[language])

    for command in COMMANDS:
        for phrase in said[command]:
            add(phrase, command)
    for slot, favorite in favorites:
        command = f'favorite:{slot}'
        for name in game_names(str(favorite.get('game') or ''), favorite.get('options'), language):
            for phrase in said['game']:
                add(phrase.format(game=name), command)
        for phrase in said['favorite']:
            add(phrase.format(n=NUMBERS[language][int(slot[3:]) - 1]), command)
    return found


def find(text, listed):
    '''
    The command said in a phrase heard (the longest one found), None : no command
    '''
    text = f' {" ".join(str(text).split())} '
    best = max((item for item in listed if f' {item[0]} ' in text), key=lambda item: len(item[0]), default=None)
    return best[1] if best else None


def place_of(command):
    '''
    Where this command does something
    '''
    return PLACES[command.split(':')[0]]
