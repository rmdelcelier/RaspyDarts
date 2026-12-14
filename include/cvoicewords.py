"""
Commande vocale : what can be said, in the 6 languages of the game, and the command found in a
phrase heard.

- A command is said after the name called first (WAKE, or the one chosen by the user) :
  « fléchettes, joueur suivant ». It is looked for inside the phrase heard (a crowd adds words
  before and after it). The name alone : the game listens, the command can come just after.
- Each language has its own phrases, made of words known by its model (include/cvoice.py) : a
  word the model does not know is never heard. The reader leaves such a phrase out and says it
  (the name of a game, above all : its favorite is then called by its number, or by the name
  chosen by the user, see orders).
- The commands which would annoy (the last dart cancelled, the game left) are said in several
  words : a single word was found once in the noise of a crowd.
"""

import itertools
import re
import unicodedata

# Where a command does something : in a game, in the main menu, in the other menus
GAME, MAIN, MENU = 'game', 'main', 'menu'
PLACES = {'next': (GAME,), 'undo': (GAME,), 'miss': (GAME,), 'leave': (GAME,),
          'louder': (GAME, MAIN, MENU), 'softer': (GAME, MAIN, MENU), 'mute': (GAME, MAIN, MENU),
          'theme': (MAIN,), 'restart': (MAIN,), 'favorite': (MAIN,)}
# The order of the list shown
COMMANDS = ('next', 'undo', 'miss', 'leave', 'louder', 'softer', 'mute', 'theme', 'restart', 'cancel')
# Understood too, not in the list shown : the answer to a question (the other one : cancel)
ANSWERS = ('confirm',)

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
        'cancel': ('annule', 'annuler', 'stop'),
        'confirm': ('confirme', 'confirmer'),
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
        'cancel': ('cancel', 'stop'),
        'confirm': ('confirm',),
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
        'cancel': ('abbrechen', 'stopp'),
        'confirm': ('bestätigen',),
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
        'cancel': ('cancela', 'cancelar'),
        'confirm': ('confirma', 'confirmar'),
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
        'cancel': ('annulla', 'stop'),
        'confirm': ('conferma',),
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
        'cancel': ('annuleren', 'stop'),
        'confirm': ('bevestigen',),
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
    'fr': {3: ('trois cent un', 'trois cent', 'trois cents un'), 5: ('cinq cent un', 'cinq cent', 'cinq cents un'),
           7: ('sept cent un', 'sept cent', 'sept cents un'), 9: ('neuf cent un', 'neuf cent', 'neuf cents un')},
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
# Other ways to say a game, after its name : in all the languages, then in one
SPOKEN = {'Pingpong': ('ping pong',), 'Balltrap': ('ball trap',), 'Kapital': ('capital',)}
SPOKEN_IN = {
    'fr': {'Practice': ('entraînement',), 'Mickey': ('miquet',), 'Bob27': ('bob vingt sept',), '321_Zlip': ('trois cent vingt et un',),
           'Kinito': ('kini to',), 'Hangman': ('pendu',), 'Conquer': ('conquête',)},
    'en': {'Bob27': ('bob twenty seven',)},
}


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
    others = SPOKEN_IN.get(language, {}).get(game, ()) + SPOKEN.get(game, ())
    name = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', game)
    name = numbers_said(re.sub(r'[_\-\s]+', ' ', name).strip().lower(), language)
    if any(character.isdigit() for character in name):
        # (321 Zlip : called in another way, or by the number of the favorite)
        return others
    return (name,) + others


def numbers_said(text, language):
    '''
    The numbers of a text in words : 1 to 9, 301, 501... (the others stay as they are)
    '''
    def said(found):
        number = int(found.group())
        if 1 <= number <= 9:
            word = NUMBERS[language][number - 1]
        elif number % 100 == 1 and number // 100 in HUNDREDS[language]:
            word = HUNDREDS[language][number // 100][0]
        else:
            return found.group()
        return f' {word} '

    return ' '.join(re.sub(r'\d+', said, text).split())


def orders(language, favorites=()):
    '''
    The commands, without the name called first : [(phrase, command)]. favorites : those
    numbered, [(fav1, {game, options, said})]. said : the name chosen by the user, said alone too ;
    it comes before the names of the games (« cricket » can be another favorite than the first
    Cricket). Two of the same name : the first one has it
    '''
    said = PHRASES[language]
    found = []
    taken = set()

    def add(phrase, command):
        if phrase not in taken:
            taken.add(phrase)
            found.append((phrase, command))

    for command in COMMANDS + ANSWERS:
        for phrase in said[command]:
            add(phrase, command)
    for slot, favorite in favorites:
        if favorite.get('said'):
            for phrase in said['game'] + ('{game}',):
                add(phrase.format(game=favorite['said']), f'favorite:{slot}')
    for slot, favorite in favorites:
        command = f'favorite:{slot}'
        for name in game_names(str(favorite.get('game') or ''), favorite.get('options'), language):
            for phrase in said['game']:
                add(phrase.format(game=name), command)
        for phrase in said['favorite']:
            add(phrase.format(n=NUMBERS[language][int(slot[3:]) - 1]), command)
    return found


def called(listed, wakes):
    '''
    The commands with the names called first
    '''
    return [(f'{wake} {phrase}', command) for phrase, command in listed for wake in wakes]


def says(text, wakes):
    '''
    One of the names called first is in this text
    '''
    text = f' {" ".join(str(text).split())} '
    return any(f' {wake} ' in text for wake in wakes)


# Letters of a name typed without its accents
ACCENTS = {'a': 'àâäá', 'e': 'éèêë', 'i': 'îïíì', 'o': 'ôöóò', 'u': 'ùûüú', 'c': 'ç', 'n': 'ñ'}
# Spellings tried for a word
SPELLINGS = 3000


def wake_words(text, language):
    '''
    A name to call the game by, said or typed : (its words, None), or (its words, why it cannot be :
    short, long, command)
    '''
    text = unicodedata.normalize('NFC', str(text)).lower().replace('’', "'")
    words = re.sub(r"[^\w' ]|[\d_]", ' ', text).split()
    wake = ' '.join(words)
    if len(words) > 3:
        return words, 'long'
    if sum(character.isalpha() for character in wake) < 4:
        return words, 'short'
    if any(f' {wake} ' in f' {phrase} ' for phrase, _ in orders(language)):
        return words, 'command'
    return words, None


def name_words(text, language, wakes, others=()):
    '''
    A name to launch a favorite by, said or typed : as wake_words. « fléchettes, lance un cricket »
    is « cricket ». others : the names of the other favorites
    '''
    text = ' '.join(re.sub(r"[^\w' ]", ' ', numbers_said(unicodedata.normalize('NFC', str(text)).lower(), language)).split())
    starts = list(wakes) + sorted((phrase.replace('{game}', '').strip() for phrase in PHRASES[language]['game']), key=len, reverse=True)
    for start in starts:
        if text.startswith(f'{start} '):
            text = text[len(start) + 1:]
    words, refused = wake_words(text, language)
    if refused is None and ' '.join(words) in others:
        refused = 'command'
    return words, refused


def spellings(word):
    '''
    The word as it is, then with one accent, two... : « flechettes » is not a word, « fléchettes » is
    '''
    places = [position for position, letter in enumerate(word) if letter in ACCENTS]
    found = [word]
    for count in range(1, len(places) + 1):
        for chosen in itertools.combinations(places, count):
            for letters in itertools.product(*(ACCENTS[word[position]] for position in chosen)):
                spelled = list(word)
                for position, letter in zip(chosen, letters):
                    spelled[position] = letter
                found.append(''.join(spelled))
                if len(found) >= SPELLINGS:
                    return found
    return found


def find(text, listed, language):
    '''
    The command said in a phrase heard (the longest one found), None : no command. The word which
    cancels said after it : cancel
    '''
    text = f' {" ".join(str(text).split())} '
    best = max((item for item in listed if f' {item[0]} ' in text), key=lambda item: len(item[0]), default=None)
    if best is None:
        return None
    after = text[text.rindex(f' {best[0]} ') + len(best[0]) + 1:]
    return 'cancel' if any(f' {word} ' in after for word in PHRASES[language]['cancel']) else best[1]


def place_of(command):
    '''
    Where this command does something
    '''
    return PLACES[command.split(':')[0]]
