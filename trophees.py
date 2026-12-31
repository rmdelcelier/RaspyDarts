import json
import os
import re
import threading
from datetime import datetime
import pygame
from include import craspberry
from include import cfonts
from include import cpaths
from include import cshapes
from include import cjournal
from include import craspyhub
from include import ctrophies
from include.ctrophies import average_ppd, is_current_session, new_session_data

# --- MAPPING DES TOUCHES MATÉRIELLES / CLAVIER ---
ENTER_KEYS = ['enter', 'return', 'space', 'GAMEBUTTON', 'BTN_VALIDATE', 'VALIDATE', 'BTN_GAMEBUTTON', 'SB', 'DB', 'BTN_NEXTPLAYER']
ESCAPE_KEYS = ['escape', 'BTN_BACK', 'BACK', 'CANCEL', 'BTN_CANCEL']
# Right and left go through the lists too (a knob set on them)
UP_KEYS = ['up', 'BTN_UP', 'S20']
DOWN_KEYS = ['down', 'BTN_DOWN', 'S3']
LEFT_KEYS = ['left', 'BTN_LEFT', 'S11']
RIGHT_KEYS = ['right', 'BTN_RIGHT', 'S6']
DELETE_KEYS = ['delete', 'BTN_MINUS', 'VOLUME-DOWN', 'BTN_VOLUME_DOWN', 's', 'S']
INSERT_KEYS = ['insert', 'BTN_PLUS', 'VOLUME-UP', 'BTN_VOLUME_UP', 'm', 'M']

# Fichiers
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Dans le dossier du joueur (~/.raspydarts), avec ses scores et sa configuration
DATA_FILE = cpaths.trophies_file()
EVENING_SESSION_FILE = os.path.join(os.path.dirname(DATA_FILE), "session_stats.json")


# --- TRADUCTION : le texte français sert de clé (Lang.translate le rend tel quel sans traduction) ---
_translate = None


def set_translator(translate):
    global _translate
    _translate = translate


def tr(text, *values, **named):
    '''
    Un texte des écrans dans la langue de la borne (le français sans traduction), ses valeurs
    mises à leur place ({0}, {player}...)
    '''
    translated = text
    if _translate is not None:
        try:
            translated = _translate(text) or text
        except Exception:    # pylint: disable=broad-except
            translated = text
    if not values and not named:
        return translated
    try:
        return translated.format(*values, **named)
    except (KeyError, IndexError, ValueError):
        return text.format(*values, **named)


# Descriptions et noms des trophées faits sur le même modèle : traduits par leur modèle
TROPHY_PATTERNS = [
    (r'Toucher 3x (\S+) en une volée', 'Toucher 3x {0} en une volée'),
    (r'Terminer en finissant par (\S+)', 'Terminer en finissant par {0}'),
    (r'Terminer le (\d+) en (\d+) fléchettes', 'Terminer le {0} en {1} fléchettes'),
    (r'Terminer le (\d+) en (\d+) fléchettes \(Perfect\)', 'Terminer le {0} en {1} fléchettes (Perfect)'),
    (r'Valider le défi (\d+) de Routine', 'Valider le défi {0} de Routine'),
    (r'Réaliser (\d+) marques au (Cricket|Mickey)', 'Réaliser {0} marques au {1}'),
    (r'Marquer (\d+) points', 'Marquer {0} points'),
    (r'Score total entre (\d+) et (\d+) points', 'Score total entre {0} et {1} points'),
    (r'Lancer (\d+) fléchettes', 'Lancer {0} fléchettes'),
    (r'Gagner (\d+) parties', 'Gagner {0} parties'),
    (r'Toucher le simple bull (\d+) fois', 'Toucher le simple bull {0} fois'),
    (r'Toucher le double bull (\d+) fois', 'Toucher le double bull {0} fois'),
    (r'Toucher le bull (\d+) fois', 'Toucher le bull {0} fois'),
    (r'Atteindre le bull (\d+) fois', 'Atteindre le bull {0} fois'),
    (r'Toucher un double (\d+) fois', 'Toucher un double {0} fois'),
    (r'Toucher un triple (\d+) fois', 'Toucher un triple {0} fois'),
    (r'Toucher (\w+), (\w+), (\w+)', 'Toucher {0}, {1}, {2}'),
    (r'Toucher (\w+), (\w+), (\w+) \(Tous ordres?\)', 'Toucher {0}, {1}, {2} (dans n\'importe quel ordre)'),
    (r'Ho-One - Finir par (\S+)', 'Ho-One - Finir par {0}'),
    (r'(\d+) - (\d+) fléchettes', '{0} - {1} fléchettes'),
    (r'Routine - Niveau (\d+)', 'Routine - Niveau {0}'),
    (r'Fl[éè]ches Lancées \((\w+)\)', 'Flèches lancées ({0})'),
]


def trophy_text(text):
    '''
    Le nom ou la description d'un trophée dans la langue de la borne : sa traduction, sinon celle
    de son modèle, sinon le français
    '''
    translated = tr(text)
    if translated != text:
        return translated
    for pattern, model in TROPHY_PATTERNS:
        found = re.fullmatch(pattern, str(text))
        if found:
            return tr(model, *found.groups())
    return text


def level_text(name):
    '''
    Un niveau (Régulier III) dans la langue de la borne : son nom traduit, son numéro gardé
    '''
    found = re.fullmatch(r'(.+?) ([IVX]+)', str(name))
    if found:
        return f"{tr(found.group(1))} {found.group(2)}"
    return tr(name)


# --- SOURIS ET TACTILE : ce que les écrans partagent ---
def ui_scale(screen):
    '''
    Taille des éléments : 1 pour un écran de 1280 x 720 (le plus petit côté compte)
    '''
    width, height = screen.get_size()
    return min(width / 1280.0, height / 720.0)


def click_of(inp):
    '''
    Un clic ou un toucher lu par listen_inputs : sa position (x, y) ; None sinon
    '''
    if isinstance(inp, tuple) and len(inp) == 2 and all(isinstance(value, (int, float)) for value in inp):
        return (int(inp[0]), int(inp[1]))
    return None


def draw_button(surface, rect, text, font, chosen=False):
    '''
    Un bouton cliquable (Retour, pages, défilement...) : son rectangle
    '''
    rect = pygame.Rect(rect)
    radius = max(4, rect.height // 4)
    cshapes.rect(surface, (55, 70, 105) if chosen else (40, 48, 66), rect, border_radius=radius)
    cshapes.rect(surface, (100, 150, 255) if chosen else (90, 105, 135), rect, 2, border_radius=radius)
    if text in ('▲', '▼'):
        # Dessinées : la police d'un thème n'a pas toujours ces signes (un carré vide à la place)
        half = max(4, rect.height // 5)
        tip = half if text == '▼' else -half
        cshapes.polygon(surface, (255, 255, 255), [(rect.centerx - half, rect.centery - tip // 2),
                                                   (rect.centerx + half, rect.centery - tip // 2),
                                                   (rect.centerx, rect.centery + tip - tip // 2)])
        return rect
    label = font.render(text, True, (255, 255, 255))
    if label.get_width() > rect.width - 8:
        label = pygame.transform.smoothscale(label, (max(1, rect.width - 8), label.get_height()))
    surface.blit(label, label.get_rect(center=rect.center))
    return rect


def wrap_text(font, text, width, most=2):
    '''
    Un texte coupé entre les mots en lignes de cette largeur (most lignes au plus, la dernière
    terminée par … si le texte est plus long)
    '''
    words, lines, line = str(text).split(), [], ''
    for word in words:
        attempt = f"{line} {word}".strip()
        if font.size(attempt)[0] <= width or not line:
            line = attempt
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    if len(lines) > most:
        lines = lines[:most]
        lines[-1] = lines[-1].rstrip('.,;') + '…'
    return lines


ALL_TROPHIES = [
    # --- 1. Combinaisons et figures de fléchettes ---
    {"id": "BAIL_OUT", "name": "Bail Out", "desc": "La 3ème fléchette est un gros triple", "img": "bail out", "category": "Combinaisons et figures"},
    {"id": "BLACK_HAT_THREE_IN_THE_BLACK", "name": "Black Hat", "desc": "Toucher 3 Double Bull", "img": "black hat", "category": "Combinaisons et figures"},
    {"id": "BREAKFAST", "name": "Breakfast", "desc": "Toucher S1, S5, S20 (Tous ordre)", "img": "breakfast", "category": "Combinaisons et figures"},
    {"id": "BUCKET_OF_NAILS", "name": "Bucket of Nails", "desc": "Toucher S1, S1, S1", "img": "bucket of nail", "category": "Combinaisons et figures"},
    {"id": "CHAMPAGNE_BREAKFAST", "name": "Champagne Breakfast", "desc": "Toucher T1, T5, T20 (Tous ordres)", "img": "champagne breakfast", "category": "Combinaisons et figures"},
    {"id": "DEVIL", "name": "Devil", "desc": "Toucher S6, S6, S6", "img": "devil", "category": "Combinaisons et figures"},
    {"id": "HAT_TRICK", "name": "Hat Trick", "desc": "Toucher n'importe quel Bull 3x", "img": "hat trick", "category": "Combinaisons et figures"},
    {"id": "LIPSTICK", "name": "Lipstick", "desc": "Toucher un T20 dans la volée", "img": "lipstick", "category": "Combinaisons et figures"},
    {"id": "MAXIMUM_TON_80", "name": "Maximum Ton 80", "desc": "Toucher T20, T20, T20", "img": "maximum ton", "category": "Combinaisons et figures"},
    {"id": "NOT_OLD", "name": "Not Old", "desc": "Toucher S5, S12, S20 (Tous ordres)", "img": "not old", "category": "Combinaisons et figures"},
    {"id": "RED_HAT", "name": "Red Hat", "desc": "Toucher 3 simple bull", "img": "red hat", "category": "Combinaisons et figures"},
    {"id": "ROUND_OF_TERMS", "name": "Round of Terms", "desc": "Toucher n'importe quel Triple 3x", "img": "round of term", "category": "Combinaisons et figures"},
    {"id": "THREE_IN_A_BED", "name": "Three in a Bed", "desc": "3 fois le même chiffre", "img": "three on the bed", "category": "Combinaisons et figures"},
    {"id": "TRIPLE_DEVIL", "name": "Triple Devil", "desc": "Toucher T6, T6, T6", "img": "devil_triple", "category": "Combinaisons et figures"},
    {"id": "WHITE_HORSE", "name": "White Horse", "desc": "Toucher 3 Triples différents au Cricket ou à Mickey", "img": "white horse", "category": "Combinaisons et figures"},
    {"id": "MISS", "name": "3 Miss", "desc": "Rater ses 3 flèches (3 Miss)", "img": "miss", "category": "Combinaisons et figures"},

    # --- 2. Scores spécifiques de volée / Tons ---
    {"id": "2_FAT_LADIES", "name": "2 Fat Ladies", "desc": "Marquer 88 points", "img": "2fat ladies", "category": "Scores spécifiques"},
    {"id": "BABY_TON", "name": "Baby Ton", "desc": "Marquer 95 points", "img": "baby_ton", "category": "Scores spécifiques"},
    {"id": "BAG_O_NUTS", "name": "Bag O Nuts", "desc": "Marquer 45 points", "img": "bag o nuts", "category": "Scores spécifiques"},
    {"id": "FEATHERS", "name": "Feathers", "desc": "Marquer 33 points", "img": "FEATHERS", "category": "Scores spécifiques"},
    {"id": "HAPPY_MEAL", "name": "Happy Meal", "desc": "Marquer 69 points", "img": "happy meal", "category": "Scores spécifiques"},
    {"id": "HIGH_TON", "name": "High Ton", "desc": "Score total entre 151 et 179 points", "img": "high ton", "category": "Scores spécifiques"},
    {"id": "LOW_TON", "name": "Low Ton", "desc": "Score total entre 101 et 149 points", "img": "low ton", "category": "Scores spécifiques"},
    {"id": "ROUTE_66", "name": "Route 66", "desc": "Marquer 66 points", "img": "route 66", "category": "Scores spécifiques"},
    {"id": "SUNSET_STRIP", "name": "Sunset Strip", "desc": "Marquer 77 points", "img": "sunset strip", "category": "Scores spécifiques"},
    {"id": "SWAN_LAKE", "name": "Swan Lake", "desc": "Marquer 22 points", "img": "swan lake", "category": "Scores spécifiques"},
    {"id": "TON", "name": "Ton", "desc": "Marquer 100 points", "img": "TON", "category": "Scores spécifiques"},
    {"id": "TON_10", "name": "Ton 10", "desc": "Marquer 110 points", "img": "TON10", "category": "Scores spécifiques"},
    {"id": "TON_20", "name": "Ton 20", "desc": "Marquer 120 points", "img": "TON20", "category": "Scores spécifiques"},
    {"id": "TON_30", "name": "Ton 30", "desc": "Marquer 130 points", "img": "TON30", "category": "Scores spécifiques"},
    {"id": "TON_40", "name": "Ton 40", "desc": "Marquer 140 points", "img": "ton40", "category": "Scores spécifiques"},
    {"id": "TON_50", "name": "Ton 50", "desc": "Marquer 150 points", "img": "ton50", "category": "Scores spécifiques"},
    {"id": "TON_60", "name": "Ton 60", "desc": "Marquer 160 points", "img": "ton60", "category": "Scores spécifiques"},
    {"id": "TON_70", "name": "Ton 70", "desc": "Marquer 170 points", "img": "ton70", "category": "Scores spécifiques"},
    {"id": "TON_80", "name": "Ton 80", "desc": "Réaliser un 180 aux fléchettes", "img": "ton80", "category": "Scores spécifiques"},

    # --- 3. Doubles ---
    {"id": "DOUBLE_3X_D1", "name": "Double - 3x D1", "desc": "Toucher 3x D1 en une volée", "img": "double - 3xd1", "category": "Doubles"},
    {"id": "DOUBLE_3X_D2", "name": "Double - 3x D2", "desc": "Toucher 3x D2 en une volée", "img": "double - 3xd2", "category": "Doubles"},
    {"id": "DOUBLE_3X_D3", "name": "Double - 3x D3", "desc": "Toucher 3x D3 en une volée", "img": "double - 3xd3", "category": "Doubles"},
    {"id": "DOUBLE_3X_D4", "name": "Double - 3x D4", "desc": "Toucher 3x D4 en une volée", "img": "double - 3xd4", "category": "Doubles"},
    {"id": "DOUBLE_3X_D5", "name": "Double - 3x D5", "desc": "Toucher 3x D5 en une volée", "img": "double - 3xd5", "category": "Doubles"},
    {"id": "DOUBLE_3X_D6", "name": "Double - 3x D6", "desc": "Toucher 3x D6 en une volée", "img": "double - 3xd6", "category": "Doubles"},
    {"id": "DOUBLE_3X_D7", "name": "Double - 3x D7", "desc": "Toucher 3x D7 en une volée", "img": "double - 3xd7", "category": "Doubles"},
    {"id": "DOUBLE_3X_D8", "name": "Double - 3x D8", "desc": "Toucher 3x D8 en une volée", "img": "double - 3xd8", "category": "Doubles"},
    {"id": "DOUBLE_3X_D9", "name": "Double - 3x D9", "desc": "Toucher 3x D9 en une volée", "img": "double - 3xd9", "category": "Doubles"},
    {"id": "DOUBLE_3X_D10", "name": "Double - 3x D10", "desc": "Toucher 3x D10 en une volée", "img": "double - 3xd10", "category": "Doubles"},
    {"id": "DOUBLE_3X_D11", "name": "Double - 3x D11", "desc": "Toucher 3x D11 en une volée", "img": "double - 3xd11", "category": "Doubles"},
    {"id": "DOUBLE_3X_D12", "name": "Double - 3x D12", "desc": "Toucher 3x D12 en une volée", "img": "double - 3xd12", "category": "Doubles"},
    {"id": "DOUBLE_3X_D13", "name": "Double - 3x D13", "desc": "Toucher 3x D13 en une volée", "img": "double - 3xd13", "category": "Doubles"},
    {"id": "DOUBLE_3X_D14", "name": "Double - 3x D14", "desc": "Toucher 3x D14 en une volée", "img": "double - 3xd14", "category": "Doubles"},
    {"id": "DOUBLE_3X_D15", "name": "Double - 3x D15", "desc": "Toucher 3x D15 en une volée", "img": "double - 3xd15", "category": "Doubles"},
    {"id": "DOUBLE_3X_D16", "name": "Double - 3x D16", "desc": "Toucher 3x D16 en une volée", "img": "double - 3xd16", "category": "Doubles"},
    {"id": "DOUBLE_3X_D17", "name": "Double - 3x D17", "desc": "Toucher 3x D17 en une volée", "img": "double - 3xd17", "category": "Doubles"},
    {"id": "DOUBLE_3X_D18", "name": "Double - 3x D18", "desc": "Toucher 3x D18 en une volée", "img": "double - 3xd18", "category": "Doubles"},
    {"id": "DOUBLE_3X_D19", "name": "Double - 3x D19", "desc": "Toucher 3x D19 en une volée", "img": "double - 3xd19", "category": "Doubles"},
    {"id": "DOUBLE_3X_D20", "name": "Double - 3x D20", "desc": "Toucher 3x D20 en une volée", "img": "double - 3xd20", "category": "Doubles"},

    # --- 4. Triples ---
    {"id": "TRIPLE_3X_T1", "name": "Triple - 3x T1", "desc": "Toucher 3x T1 en une volée", "img": "triple - 3xt1", "category": "Triples"},
    {"id": "TRIPLE_3X_T2", "name": "Triple - 3x T2", "desc": "Toucher 3x T2 en une volée", "img": "triple - 3xt2", "category": "Triples"},
    {"id": "TRIPLE_3X_T3", "name": "Triple - 3x T3", "desc": "Toucher 3x T3 en une volée", "img": "triple - 3xt3", "category": "Triples"},
    {"id": "TRIPLE_3X_T4", "name": "Triple - 3x T4", "desc": "Toucher 3x T4 en une volée", "img": "triple - 3xt4", "category": "Triples"},
    {"id": "TRIPLE_3X_T5", "name": "Triple - 3x T5", "desc": "Toucher 3x T5 en une volée", "img": "triple - 3xt5", "category": "Triples"},
    {"id": "TRIPLE_3X_T6", "name": "Triple - 3x T6", "desc": "Toucher 3x T6 en une volée", "img": "triple - 3xt6", "category": "Triples"},
    {"id": "TRIPLE_3X_T7", "name": "Triple - 3x T7", "desc": "Toucher 3x T7 en une volée", "img": "triple - 3xt7", "category": "Triples"},
    {"id": "TRIPLE_3X_T8", "name": "Triple - 3x T8", "desc": "Toucher 3x T8 en une volée", "img": "triple - 3xt8", "category": "Triples"},
    {"id": "TRIPLE_3X_T9", "name": "Triple - 3x T9", "desc": "Toucher 3x T9 en une volée", "img": "triple - 3xt9", "category": "Triples"},
    {"id": "TRIPLE_3X_T10", "name": "Triple - 3x T10", "desc": "Toucher 3x T10 en une volée", "img": "triple - 3xt10", "category": "Triples"},
    {"id": "TRIPLE_3X_T11", "name": "Triple - 3x T11", "desc": "Toucher 3x T11 en une volée", "img": "triple - 3xt11", "category": "Triples"},
    {"id": "TRIPLE_3X_T12", "name": "Triple - 3x T12", "desc": "Toucher 3x T12 en une volée", "img": "triple - 3xt12", "category": "Triples"},
    {"id": "TRIPLE_3X_T13", "name": "Triple - 3x T13", "desc": "Toucher 3x T13 en une volée", "img": "triple - 3xt13", "category": "Triples"},
    {"id": "TRIPLE_3X_T14", "name": "Triple - 3x T14", "desc": "Toucher 3x T14 en une volée", "img": "triple - 3xt14", "category": "Triples"},
    {"id": "TRIPLE_3X_T15", "name": "Triple - 3x T15", "desc": "Toucher 3x T15 en une volée", "img": "triple - 3xt15", "category": "Triples"},
    {"id": "TRIPLE_3X_T16", "name": "Triple - 3x T16", "desc": "Toucher 3x T16 en une volée", "img": "triple - 3xt16", "category": "Triples"},
    {"id": "TRIPLE_3X_T17", "name": "Triple - 3x T17", "desc": "Toucher 3x T17 en une volée", "img": "triple - 3xt17", "category": "Triples"},
    {"id": "TRIPLE_3X_T18", "name": "Triple - 3x T18", "desc": "Toucher 3x T18 en une volée", "img": "triple - 3xt18", "category": "Triples"},
    {"id": "TRIPLE_3X_T19", "name": "Triple - 3x T19", "desc": "Toucher 3x T19 en une volée", "img": "triple - 3xt19", "category": "Triples"},
    {"id": "TRIPLE_3X_T20", "name": "Triple - 3x T20", "desc": "Toucher 3x T20 en une volée", "img": "triple - 3xt20", "category": "Triples"},

    # --- 5. Ho-One ---
    {"id": "HO_ONE_FINIR_PAR_D1", "name": "Ho-One - Finir par D1", "desc": "Terminer en finissant par D1", "img": "ho-one - finish d1", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D2", "name": "Ho-One - Finir par D2", "desc": "Terminer en finissant par D2", "img": "ho-one - finish d2", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D3", "name": "Ho-One - Finir par D3", "desc": "Terminer en finissant par D3", "img": "ho-one - finish d3", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D4", "name": "Ho-One - Finir par D4", "desc": "Terminer en finissant par D4", "img": "ho-one - finish d4", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D5", "name": "Ho-One - Finir par D5", "desc": "Terminer en finissant par D5", "img": "ho-one - finish d5", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D6", "name": "Ho-One - Finir par D6", "desc": "Terminer en finissant par D6", "img": "ho-one - finish d6", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D7", "name": "Ho-One - Finir par D7", "desc": "Terminer en finissant par D7", "img": "ho-one - finish d7", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D8", "name": "Ho-One - Finir par D8", "desc": "Terminer en finissant par D8", "img": "ho-one - finish d8", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D9", "name": "Ho-One - Finir par D9", "desc": "Terminer en finissant par D9", "img": "ho-one - finish d9", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D10", "name": "Ho-One - Finir par D10", "desc": "Terminer en finissant par D10", "img": "ho-one - finish d10", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D11", "name": "Ho-One - Finir par D11", "desc": "Terminer en finissant par D11", "img": "ho-one - finish d11", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D12", "name": "Ho-One - Finir par D12", "desc": "Terminer en finissant par D12", "img": "ho-one - finish d12", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D13", "name": "Ho-One - Finir par D13", "desc": "Terminer en finissant par D13", "img": "ho-one - finish d13", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D14", "name": "Ho-One - Finir par D14", "desc": "Terminer en finissant par D14", "img": "ho-one - finish d14", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D15", "name": "Ho-One - Finir par D15", "desc": "Terminer en finissant par D15", "img": "ho-one - finish d15", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D16", "name": "Ho-One - Finir par D16", "desc": "Terminer en finissant par D16", "img": "ho-one - finish d16", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D17", "name": "Ho-One - Finir par D17", "desc": "Terminer en finissant par D17", "img": "ho-one - finish d17", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D18", "name": "Ho-One - Finir par D18", "desc": "Terminer en finissant par D18", "img": "ho-one - finish d18", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D19", "name": "Ho-One - Finir par D19", "desc": "Terminer en finissant par D19", "img": "ho-one - finish d19", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_D20", "name": "Ho-One - Finir par D20", "desc": "Terminer en finissant par D20", "img": "ho-one - finish d20", "category": "Ho-One"},
    {"id": "HO_ONE_FINIR_PAR_DB", "name": "Ho-One - Finir par DB", "desc": "Terminer en finissant par DB", "img": "ho-one - finish db", "category": "Ho-One"},
    {"id": "HO_ONE_301_6_DARTS", "name": "301 - 6 fléchettes", "desc": "Terminer le 301 en 6 fléchettes", "img": "ho-one - 301 - 6  fleches", "category": "Ho-One"},
    {"id": "HO_ONE_301_7_DARTS", "name": "301 - 7 fléchettes", "desc": "Terminer le 301 en 7 fléchettes", "img": "ho-one - 301 - 7  fleches", "category": "Ho-One"},
    {"id": "HO_ONE_301_8_DARTS", "name": "301 - 8 fléchettes", "desc": "Terminer le 301 en 8 fléchettes", "img": "ho-one - 301 - 8  fleches", "category": "Ho-One"},
    {"id": "HO_ONE_301_9_DARTS", "name": "301 - 9 fléchettes", "desc": "Terminer le 301 en 9 fléchettes", "img": "ho-one - 301 - 9  fleches", "category": "Ho-One"},
    {"id": "HO_ONE_301_12_DARTS", "name": "301 - 12 fléchettes", "desc": "Terminer le 301 en 12 fléchettes", "img": "ho-one - 301 - 12 fleches", "category": "Ho-One"},
    {"id": "HO_ONE_501_9_DARTS", "name": "501 - 9 fléchettes", "desc": "Terminer le 501 en 9 fléchettes (Perfect)", "img": "ho-one - 501 - 9 fleches", "category": "Ho-One"},
    {"id": "HO_ONE_501_10_DARTS", "name": "501 - 10 fléchettes", "desc": "Terminer le 501 en 10 fléchettes", "img": "ho-one - 501 - 10 fleches", "category": "Ho-One"},
    {"id": "HO_ONE_501_11_DARTS", "name": "501 - 11 fléchettes", "desc": "Terminer le 501 en 11 fléchettes", "img": "ho-one - 501 - 11 fleches", "category": "Ho-One"},
    {"id": "HO_ONE_501_12_DARTS", "name": "501 - 12 fléchettes", "desc": "Terminer le 501 en 12 fléchettes", "img": "ho-one - 501 - 12 fleches", "category": "Ho-One"},
    {"id": "HO_ONE_501_15_DARTS", "name": "501 - 15 fléchettes", "desc": "Terminer le 501 en 15 fléchettes", "img": "ho-one - 501 - 15 fleches", "category": "Ho-One"},

    # --- 6. Succès de progression ---
    {"id": "FLECHES_LANCEES_100", "name": "Fléches Lancées (I)", "desc": "Lancer 100 fléchettes", "img": "fleches lancees - 100", "category": "Succès de progression"},
    {"id": "WINNER_10", "name": "Winner (I)", "desc": "Gagner 10 parties", "img": "winner - 10", "category": "Succès de progression"},
    {"id": "BULLS_10", "name": "Simple Bull (I)", "desc": "Toucher le simple bull 10 fois", "img": "bulls 10", "category": "Succès de progression"},
    {"id": "BULLS_50", "name": "Simple Bull (II)", "desc": "Atteindre le bull 50 fois", "img": "bulls 50", "category": "Succès de progression"},
    {"id": "BULLS_100", "name": "Simple Bull (III)", "desc": "Toucher le bull 100 fois", "img": "bulls 100", "category": "Succès de progression"},
    {"id": "FLECHES_LANCEES_500", "name": "Fléches Lancées (II)", "desc": "Lancer 500 fléchettes", "img": "fleches lancees - 500", "category": "Succès de progression"},
    {"id": "WINNER_50", "name": "Winner (II)", "desc": "Gagner 50 parties", "img": "winner - 50", "category": "Succès de progression"},
    {"id": "DBULLS_10", "name": "Double Bull (I)", "desc": "Toucher le double bull 10 fois", "img": "dbulls 10", "category": "Succès de progression"},
    {"id": "DBULLS_50", "name": "Double Bull (II)", "desc": "Toucher le double bull 50 fois", "img": "dbulls 50", "category": "Succès de progression"},
    {"id": "DBULLS_100", "name": "Double Bull (III)", "desc": "Toucher le double bull 100 fois", "img": "dbulls 100", "category": "Succès de progression"},
    {"id": "FLECHES_LANCEES_1000", "name": "Fléches Lancées (III)", "desc": "Lancer 1000 fléchettes", "img": "fleches lancees - 1000", "category": "Succès de progression"},
    {"id": "WINNER_100", "name": "Winner (III)", "desc": "Gagner 100 parties", "img": "winner - 100", "category": "Succès de progression"},
    {"id": "TOUCH_DOUBLE_10", "name": "Double (I)", "desc": "Toucher un double 10 fois", "img": "double - 10", "category": "Succès de progression"},
    {"id": "TOUCH_DOUBLE_50", "name": "Double (II)", "desc": "Toucher un double 50 fois", "img": "double - 50", "category": "Succès de progression"},
    {"id": "TOUCH_DOUBLE_100", "name": "Double (III)", "desc": "Toucher un double 100 fois", "img": "double - 100", "category": "Succès de progression"},
    {"id": "FLECHES_LANCEES_2500", "name": "Fléches Lancées (IV)", "desc": "Lancer 2500 fléchettes", "img": "fleches lancees - 2500", "category": "Succès de progression"},
    {"id": "WINNER_250", "name": "Winner (IV)", "desc": "Gagner 250 parties", "img": "winner - 250", "category": "Succès de progression"},
    {"id": "TOUCH_TRIPLE_10", "name": "Triple (I)", "desc": "Toucher un triple 10 fois", "img": "triple - 10", "category": "Succès de progression"},
    {"id": "TOUCH_TRIPLE_50", "name": "Triple (II)", "desc": "Toucher un triple 50 fois", "img": "triple - 50", "category": "Succès de progression"},
    {"id": "TOUCH_TRIPLE_100", "name": "Triple (III)", "desc": "Toucher un triple 100 fois", "img": "triple - 100", "category": "Succès de progression"},
    {"id": "CREATION_ARTISTIQUE", "name": "Création artistique", "desc": "Participation à la création artistique : partager un thème sur RaspyHub", "img": "creation artistique", "category": "Succès de progression"},

    # --- 8. CRICKET ---
    {"id": "3_MARK_CRICKET", "name": "3 Mark Cricket", "desc": "Réaliser 3 marques au Cricket", "img": "cricket 3 mark", "category": "Cricket / Mickey"},
    {"id": "4_MARK_CRICKET", "name": "4 Mark Cricket", "desc": "Réaliser 4 marques au Cricket", "img": "cricket 4 mark", "category": "Cricket / Mickey"},
    {"id": "5_MARK_CRICKET", "name": "5 Mark Cricket", "desc": "Réaliser 5 marques au Cricket", "img": "cricket 5 mark", "category": "Cricket / Mickey"},
    {"id": "6_MARK_CRICKET", "name": "6 Mark Cricket", "desc": "Réaliser 6 marques au Cricket", "img": "cricket 6 mark", "category": "Cricket / Mickey"},
    {"id": "7_MARK_CRICKET", "name": "7 Mark Cricket", "desc": "Réaliser 7 marques au Cricket", "img": "cricket 7 mark", "category": "Cricket / Mickey"},
    {"id": "8_MARK_CRICKET", "name": "8 Mark Cricket", "desc": "Réaliser 8 marques au Cricket", "img": "cricket 8 mark", "category": "Cricket / Mickey"},
    {"id": "9_MARK_CRICKET", "name": "9 Mark Cricket", "desc": "Réaliser 9 marques au Cricket", "img": "cricket 9 mark", "category": "Cricket / Mickey"},
    {"id": "3_MARK_MICKEY", "name": "3 Mark Mickey", "desc": "Réaliser 3 marques au Mickey", "img": "mickey 3 mark", "category": "Cricket / Mickey"},
    {"id": "4_MARK_MICKEY", "name": "4 Mark Mickey", "desc": "Réaliser 4 marques au Mickey", "img": "mickey 4 mark", "category": "Cricket / Mickey"},
    {"id": "5_MARK_MICKEY", "name": "5 Mark Mickey", "desc": "Réaliser 5 marques au Mickey", "img": "mickey 5 mark", "category": "Cricket / Mickey"},
    {"id": "6_MARK_MICKEY", "name": "6 Mark Mickey", "desc": "Réaliser 6 marques au Mickey", "img": "mickey 6 mark", "category": "Cricket / Mickey"},
    {"id": "7_MARK_MICKEY", "name": "7 Mark Mickey", "desc": "Réaliser 7 marques au Mickey", "img": "mickey 7 mark", "category": "Cricket / Mickey"},
    {"id": "8_MARK_MICKEY", "name": "8 Mark Mickey", "desc": "Réaliser 8 marques au Mickey", "img": "mickey 8 mark", "category": "Cricket / Mickey"},
    {"id": "9_MARK_MICKEY", "name": "9 Mark Mickey", "desc": "Réaliser 9 marques au Mickey", "img": "mickey 9 mark", "category": "Cricket / Mickey"},

    # --- 9. ROUTINE ---
    {"id": "ROUTINE_NV1", "name": "Routine - Niveau 1", "desc": "Valider le défi 1 de Routine", "img": "routine_nv1", "category": "Routine"},
    {"id": "ROUTINE_NV2", "name": "Routine - Niveau 2", "desc": "Valider le défi 2 de Routine", "img": "routine_nv2", "category": "Routine"},
    {"id": "ROUTINE_NV3", "name": "Routine - Niveau 3", "desc": "Valider le défi 3 de Routine", "img": "routine_nv3", "category": "Routine"},
    {"id": "ROUTINE_NV4", "name": "Routine - Niveau 4", "desc": "Valider le défi 4 de Routine", "img": "routine_nv4", "category": "Routine"},
    {"id": "ROUTINE_NV5", "name": "Routine - Niveau 5", "desc": "Valider le défi 5 de Routine", "img": "routine_nv5", "category": "Routine"},
    {"id": "ROUTINE_NV6", "name": "Routine - Niveau 6", "desc": "Valider le défi 6 de Routine", "img": "routine_nv6", "category": "Routine"},
    {"id": "ROUTINE_NV7", "name": "Routine - Niveau 7", "desc": "Valider le défi 7 de Routine", "img": "routine_nv7", "category": "Routine"},
    {"id": "ROUTINE_NV8", "name": "Routine - Niveau 8", "desc": "Valider le défi 8 de Routine", "img": "routine_nv8", "category": "Routine"},
    {"id": "ROUTINE_NV9", "name": "Routine - Niveau 9", "desc": "Valider le défi 9 de Routine", "img": "routine_nv9", "category": "Routine"},
    {"id": "ROUTINE_NV10", "name": "Routine - Niveau 10", "desc": "Valider le défi 10 de Routine", "img": "routine_nv10", "category": "Routine"},
    {"id": "ROUTINE_NV11", "name": "Routine - Niveau 11", "desc": "Valider le défi 11 de Routine", "img": "routine_nv11", "category": "Routine"},
    {"id": "ROUTINE_NV12", "name": "Routine - Niveau 12", "desc": "Valider le défi 12 de Routine", "img": "routine_nv12", "category": "Routine"},
    {"id": "ROUTINE_NV13", "name": "Routine - Niveau 13", "desc": "Valider le défi 13 de Routine", "img": "routine_nv13", "category": "Routine"},
    {"id": "ROUTINE_NV14", "name": "Routine - Niveau 14", "desc": "Valider le défi 14 de Routine", "img": "routine_nv14", "category": "Routine"},
    {"id": "ROUTINE_NV15", "name": "Routine - Niveau 15", "desc": "Valider le défi 15 de Routine", "img": "routine_nv15", "category": "Routine"},
    {"id": "ROUTINE_NV16", "name": "Routine - Niveau 16", "desc": "Valider le défi 16 de Routine", "img": "routine_nv16", "category": "Routine"},
    {"id": "ROUTINE_NV17", "name": "Routine - Niveau 17", "desc": "Valider le défi 17 de Routine", "img": "routine_nv17", "category": "Routine"},
    {"id": "ROUTINE_NV18", "name": "Routine - Niveau 18", "desc": "Valider le défi 18 de Routine", "img": "routine_nv18", "category": "Routine"},
    {"id": "ROUTINE_NV19", "name": "Routine - Niveau 19", "desc": "Valider le défi 19 de Routine", "img": "routine_nv19", "category": "Routine"},
    {"id": "ROUTINE_NV20", "name": "Routine - Niveau 20", "desc": "Valider le défi 20 de Routine", "img": "routine_nv20", "category": "Routine"},
    {"id": "ROUTINE_NV21", "name": "Routine - Niveau 21", "desc": "Valider le défi 21 de Routine", "img": "routine_nv21", "category": "Routine"},
    {"id": "ROUTINE_NV22", "name": "Routine - Niveau 22", "desc": "Valider le défi 22 de Routine", "img": "routine_nv22", "category": "Routine"},
    {"id": "ROUTINE_NV23", "name": "Routine - Niveau 23", "desc": "Valider le défi 23 de Routine", "img": "routine_nv23", "category": "Routine"},
    {"id": "ROUTINE_NV24", "name": "Routine - Niveau 24", "desc": "Valider le défi 24 de Routine", "img": "routine_nv24", "category": "Routine"},
    {"id": "ROUTINE_NV25", "name": "Routine - Niveau 25", "desc": "Valider le défi 25 de Routine", "img": "routine_nv25", "category": "Routine"},
    {"id": "ROUTINE_NV26", "name": "Routine - Niveau 26", "desc": "Valider le défi 26 de Routine", "img": "routine_nv26", "category": "Routine"},
    {"id": "ROUTINE_NV27", "name": "Routine - Niveau 27", "desc": "Valider le défi 27 de Routine", "img": "routine_nv27", "category": "Routine"},
    {"id": "ROUTINE_NV28", "name": "Routine - Niveau 28", "desc": "Valider le défi 28 de Routine", "img": "routine_nv28", "category": "Routine"},
    {"id": "ROUTINE_NV29", "name": "Routine - Niveau 29", "desc": "Valider le défi 29 de Routine", "img": "routine_nv29", "category": "Routine"},
    {"id": "ROUTINE_NV30", "name": "Routine - Niveau 30", "desc": "Valider le défi 30 de Routine", "img": "routine_nv30", "category": "Routine"},
    {"id": "ROUTINE_NV31", "name": "Routine - Niveau 31", "desc": "Valider le défi 31 de Routine", "img": "routine_nv31", "category": "Routine"},
    {"id": "ROUTINE_NV32", "name": "Routine - Niveau 32", "desc": "Valider le défi 32 de Routine", "img": "routine_nv32", "category": "Routine"},
    {"id": "ROUTINE_NV33", "name": "Routine - Niveau 33", "desc": "Valider le défi 33 de Routine", "img": "routine_nv33", "category": "Routine"},
    {"id": "ROUTINE_NV34", "name": "Routine - Niveau 34", "desc": "Valider le défi 34 de Routine", "img": "routine_nv34", "category": "Routine"},
    {"id": "ROUTINE_NV35", "name": "Routine - Niveau 35", "desc": "Valider le défi 35 de Routine", "img": "routine_nv35", "category": "Routine"}
]


NAMES_LEVELS = {
    1: "Novice I",
    2: "Novice II",
    3: "Amateur I",
    4: "Amateur II",
    5: "Amateur III",
    6: "Amateur IV",
    7: "Amateur V",
    8: "Régulier I",
    9: "Régulier II",
    10: "Régulier III",
    11: "Régulier IV",
    12: "Régulier V",
    13: "Confirmé I",
    14: "Confirmé II",
    15: "Confirmé III",
    16: "Vétéran I",
    17: "Vétéran II",
    18: "Vétéran III",
    19: "Expert I",
    20: "Expert II",
    21: "Expert III",
    22: "Maître I",
    23: "Maître II",
    24: "Maître III",
    25: "Grand Maître",
    26: "Élite",
    27: "Légende",
    28: "Champion",
    29: "Grand Champion",
    30: "Ultime Légende"
}


def average_ppd_or_others(stats, game):
    """
    PPD moyen à ce jeu, sinon la moyenne de ceux des autres jeux
    """
    ppd = average_ppd(stats, game)
    if ppd:
        return ppd
    games = {key.split('_', 2)[2] for key in stats if key.startswith(('moyenne_ppd_', 'moyenne_ppr_', 'ppr_moyen_'))}
    values = [value for value in (average_ppd(stats, other) for other in games) if isinstance(value, (int, float)) and value > 0]
    return sum(values) / len(values) if values else 0.0


def get_level_from_ppd(ppd_value):
    """
    Niveau du joueur d'après son PPD (Points Per Dart)
    """
    if ppd_value is None:
        return 1

    if ppd_value <= 10.64: return 1
    elif ppd_value <= 11.89: return 2
    elif ppd_value <= 13.14: return 3
    elif ppd_value <= 14.39: return 4
    elif ppd_value <= 15.64: return 5
    elif ppd_value <= 16.89: return 6
    elif ppd_value <= 18.14: return 7
    elif ppd_value <= 19.44: return 8
    elif ppd_value <= 20.74: return 9
    elif ppd_value <= 22.04: return 10
    elif ppd_value <= 23.34: return 11
    elif ppd_value <= 24.64: return 12
    elif ppd_value <= 25.94: return 13
    elif ppd_value <= 27.29: return 14
    elif ppd_value <= 28.64: return 15
    elif ppd_value <= 29.99: return 16
    elif ppd_value <= 31.34: return 17
    elif ppd_value <= 32.69: return 18
    elif ppd_value <= 34.04: return 19
    elif ppd_value <= 35.39: return 20
    elif ppd_value <= 36.79: return 21
    elif ppd_value <= 38.19: return 22
    elif ppd_value <= 39.59: return 23
    elif ppd_value <= 40.99: return 24
    elif ppd_value <= 42.39: return 25
    elif ppd_value <= 43.79: return 26
    elif ppd_value <= 45.19: return 27
    elif ppd_value <= 46.59: return 28
    elif ppd_value <= 47.99: return 29
    else: return 30


def get_level_from_mpr(mpr_value):
    if mpr_value <= 1.09: return 1
    elif mpr_value <= 1.19: return 2
    elif mpr_value <= 1.30: return 3
    elif mpr_value <= 1.45: return 4
    elif mpr_value <= 1.60: return 5
    elif mpr_value <= 1.75: return 6
    elif mpr_value <= 1.90: return 7
    elif mpr_value <= 2.05: return 8
    elif mpr_value <= 2.20: return 9
    elif mpr_value <= 2.35: return 10
    elif mpr_value <= 2.50: return 11
    elif mpr_value <= 2.65: return 12
    elif mpr_value <= 2.80: return 13
    elif mpr_value <= 2.95: return 14
    elif mpr_value <= 3.10: return 15
    elif mpr_value <= 3.25: return 16
    elif mpr_value <= 3.40: return 17
    elif mpr_value <= 3.56: return 18
    elif mpr_value <= 3.70: return 19
    elif mpr_value <= 3.85: return 20
    elif mpr_value <= 4.06: return 21
    elif mpr_value <= 4.27: return 22
    elif mpr_value <= 4.48: return 23
    elif mpr_value <= 4.69: return 24
    elif mpr_value <= 4.95: return 25
    elif mpr_value <= 5.21: return 26
    elif mpr_value <= 5.47: return 27
    elif mpr_value <= 5.73: return 28
    elif mpr_value <= 5.99: return 29
    else: return 30


def get_base_name_from_online(online_name):
    """
    Extrait le pseudo de base en supprimant le préfixe numérique et les symboles/séparateurs
    (dont l'espace, l'étoile, le tiret, le point médian '·' / '\u00b7', etc.).
    """
    cleaned = re.sub(r'^[0-9\s\*\-\.\_\/·\u00b7]+', '', online_name).strip()
    return cleaned if cleaned else online_name


def merge_online_player_to_base(online_name, target_name=None):
    """
    Fusionne les stats et trophées d'un joueur (online_name) vers un joueur cible
    (target_name si fourni, sinon le pseudo de base extrait automatiquement).
    """
    data = load_player_data()

    online_key = None
    for k in data.keys():
        if k.strip().lower() == online_name.strip().lower():
            online_key = k
            break

    if not online_key or online_key == "_global_stats":
        print(f"[MERGE] Joueur source introuvable : {online_name}")
        return False

    base_name = target_name.strip() if target_name else get_base_name_from_online(online_key)
    if not base_name:
        print(f"[MERGE] Cible invalide pour : {online_name}")
        return False

    base_key = None
    for k in data.keys():
        if k.strip().lower() == base_name.strip().lower() and k != online_key:
            base_key = k
            break

    if not base_key:
        data[base_name] = data.pop(online_key)
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print("[ERREUR RENOMMAGE JOUEUR] :", e)
            return False

    online_data = data[online_key]
    base_data = data[base_key]

    online_trophies = online_data.get("trophies", [])
    base_trophies = base_data.get("trophies", [])
    base_data["trophies"] = list(set(base_trophies + online_trophies))

    online_stats = online_data.get("stats", {})
    base_stats = base_data.get("stats", {})

    for stat_key, val in online_stats.items():
        if "moyenne_" in stat_key or "mpr_moyen_" in stat_key or "cumul_" in stat_key or "parties_ppd_" in stat_key or "parties_mpr_" in stat_key:
            continue

        if isinstance(val, (int, float)):
            base_stats[stat_key] = base_stats.get(stat_key, 0) + val
        elif isinstance(val, dict):
            if stat_key not in base_stats:
                base_stats[stat_key] = {}
            for sub_k, sub_v in val.items():
                if isinstance(sub_v, (int, float)):
                    base_stats[stat_key][sub_k] = base_stats[stat_key].get(sub_k, 0) + sub_v

    all_stat_keys = set(list(online_stats.keys()) + list(base_stats.keys()))

    for key in all_stat_keys:
        if key.startswith("moyenne_ppd_"):
            game_name = key.replace("moyenne_ppd_", "")
            cumul_key = f"cumul_ppd_{game_name}"
            parties_key = f"parties_ppd_{game_name}"

            base_cumul = base_stats.get(cumul_key, 0.0) + online_stats.get(cumul_key, 0.0)
            base_parties = base_stats.get(parties_key, 0) + online_stats.get(parties_key, 0)
            if base_parties <= 0:
                base_parties = base_stats.get(f"parties_jouees_{game_name}", 0)

            base_stats[cumul_key] = round(base_cumul, 4)
            base_stats[parties_key] = base_parties

            if base_parties > 0 and base_cumul > 0:
                base_stats[key] = round(base_cumul / base_parties, 2)
            else:
                base_stats[key] = round(online_stats.get(key, base_stats.get(key, 0.0)), 2)

        elif key.startswith("moyenne_mpr_") or key.startswith("mpr_moyen_"):
            game_name = key.replace("moyenne_mpr_", "").replace("mpr_moyen_", "")
            cumul_key = f"cumul_mpr_{game_name}"
            parties_key = f"parties_mpr_{game_name}"

            if cumul_key in online_stats or cumul_key in base_stats:
                base_cumul = base_stats.get(cumul_key, 0.0) + online_stats.get(cumul_key, 0.0)
                base_parties = base_stats.get(parties_key, 0) + online_stats.get(parties_key, 0)
                if base_parties <= 0:
                    base_parties = base_stats.get(f"parties_jouees_{game_name}", 0)

                base_stats[cumul_key] = round(base_cumul, 4)
                base_stats[parties_key] = base_parties

                if base_parties > 0 and base_cumul > 0:
                    base_stats[key] = round(base_cumul / base_parties, 2)
                else:
                    base_stats[key] = round(online_stats.get(key, base_stats.get(key, 0.0)), 2)
            else:
                p_base = base_stats.get(f"parties_jouees_{game_name}", 0)
                p_online = online_stats.get(f"parties_jouees_{game_name}", 0)
                m_base = base_stats.get(key, 0.0)
                m_online = online_stats.get(key, 0.0)
                if (p_base + p_online) > 0:
                    base_stats[key] = round((m_base * p_base + m_online * p_online) / (p_base + p_online), 2)

    base_data["stats"] = base_stats
    del data[online_key]

    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"[MERGE OK] '{online_key}' fusionné dans '{base_key}'.")
        return True
    except Exception as e:
        print("[ERREUR FUSION JOUEUR] :", e)
        return False


# La configuration et le journal du jeu (main) : Fusionner et Supprimer passent par Mes joueurs
# (include/cplayersdata.py), qui suit tout (fiches, journée et journées passées, records, fantôme, avatar,
# couleur, parties favorites) ; avant, seul players_data.json suivait
CONFIG = None
LOGS = None


def forget_player(name):
    """Supprimer : le joueur et tout ce qui est à lui"""
    if CONFIG is not None and LOGS is not None:
        from include import cplayersdata    # pylint: disable=import-outside-toplevel
        cplayersdata.erase(CONFIG, LOGS, name)
        return True
    return delete_player(name)


def join_players(source, target):
    """Fusionner : tout ce qui est à source passe à target"""
    if CONFIG is not None and LOGS is not None:
        from include import cplayersdata    # pylint: disable=import-outside-toplevel
        cplayersdata.merge(CONFIG, LOGS, source, target)
        return True
    return merge_online_player_to_base(source, target)


def delete_player(name):
    data = load_player_data()
    target_key = None

    for k in data.keys():
        if k.lower() == name.lower():
            target_key = k
            break

    if target_key and target_key in data:
        player_data = data[target_key]
        player_stats = player_data.get("stats", {})
        global_stats = data.get("_global_stats", {})

        if global_stats:
            total_player_parties = player_stats.get('total_parties_jouees', 0)

            game_keys = set()
            for key in player_stats.keys():
                if key.startswith("parties_jouees_"):
                    game_keys.add(key.replace("parties_jouees_", ""))

            if total_player_parties == 0 and game_keys:
                total_player_parties = sum(player_stats.get(f"parties_jouees_{g}", 0) for g in game_keys)

            if 'total_machine_parties' in global_stats and total_player_parties > 0:
                global_stats['total_machine_parties'] = max(0, global_stats['total_machine_parties'] - total_player_parties)

            for g in game_keys:
                p_count = player_stats.get(f"parties_jouees_{g}", 0)
                if p_count > 0:
                    global_key = f"parties_reelles_{g}"
                    if global_key in global_stats:
                        global_stats[global_key] = max(0, global_stats[global_key] - p_count)

        del data[target_key]

        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print("[ERREUR SUPPRESSION JOUEUR] :", e)

    return False


def load_player_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def load_favorite_names():
    data = load_player_data()
    formatted_names = [name.strip().capitalize() for name in data.keys() if name.strip() and name != "_global_stats"]
    return sorted(formatted_names, key=lambda n: n.lower())


def ensure_player_exists(name):
    data = load_player_data()
    original_key = None
    for k in data.keys():
        if k.lower() == name.lower():
            original_key = k
            break

    if original_key is None:
        data[name] = {"trophies": [], "stats": {}}
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception:
            pass


# --- GESTION DE LA SESSION DU JOUR (session_stats.json) ---
def _write_evening_session_data(payload):
    tmp_path = f"{EVENING_SESSION_FILE}.tmp"
    try:
        os.makedirs(os.path.dirname(EVENING_SESSION_FILE), exist_ok=True)
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=4, ensure_ascii=False)
        os.replace(tmp_path, EVENING_SESSION_FILE)
        return True
    except Exception as e:
        print("[ERREUR ÉCRITURE SESSION DU JOUR] :", e)
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass
        return False


def start_new_evening_session():
    """Crée ou réinitialise session_stats.json à zéro."""
    return _write_evening_session_data(new_session_data())


def load_evening_session():
    """Charge session_stats.json s'il existe ; retourne un dict vide sinon."""
    if os.path.exists(EVENING_SESSION_FILE):
        try:
            with open(EVENING_SESSION_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Une session d'un autre jour (elle repart à zéro au premier lancer, voir ctrophies.session_day) :
            # rangée dans les journées passées, une session vide à sa place (rangée une seule fois)
            if isinstance(data, dict) and isinstance(data.get("players"), dict):
                if is_current_session(data):
                    return data
                ctrophies.archive_session(data)
                start_new_evening_session()
        except Exception as e:
            print("[ERREUR CHARGEMENT SESSION DU JOUR] :", e)
    return {
        "session_id": "",
        "started_at": "",
        "last_update": "",
        "players": {},
    }


def has_evening_session_data():
    """True si session_stats.json existe et contient au moins une stat/partie enregistrée."""
    session = load_evening_session()
    players = session.get("players", {})
    if not isinstance(players, dict) or not players:
        return False
    for p_entry in players.values():
        if not isinstance(p_entry, dict):
            continue
        p_st = p_entry.get("stats", p_entry)
        if not isinstance(p_st, dict):
            continue
        if any(isinstance(v, (int, float)) and v > 0 for v in p_st.values()):
            return True
    return False


def has_any_stats_day():
    """True s'il y a des statistiques à lire : celles du jour, ou une journée passée gardée"""
    return has_evening_session_data() or bool(ctrophies.stats_days())


def _player_tiebreak_tuple(row):
    """Ordre de départage : victoires, puis bulls, triples, doubles, simples."""
    return (
        row.get("victoires", 0),
        row.get("bulls", 0),
        row.get("triples", 0),
        row.get("doubles", 0),
        row.get("simples", 0),
    )


def build_evening_tables(session_players):
    """
    Construit :
    1) general_rows trié par Joueur (ordre alphabétique)
    2) game_groups : 1 bloc par jeu (trié A-Z), avec les joueurs triés selon le même départage
       (victoires -> bulls -> triples -> doubles -> simples, puis nom) et le meilleur du jour.
    """
    general_rows = []
    games_set = set()
    player_row_map = {}

    for p_name in sorted(session_players.keys(), key=lambda s: s.lower()):
        p_entry = session_players[p_name] if isinstance(session_players[p_name], dict) else {}
        p_st = p_entry.get("stats", p_entry)
        if not isinstance(p_st, dict):
            continue

        parties = p_st.get("total_parties_jouees", 0)
        victoires = p_st.get("wins", 0)
        defaites = p_st.get("losses", 0)
        simples = p_st.get("singles_count", 0)
        doubles = p_st.get("doubles_count", p_st.get("total_doubles", 0))
        triples = p_st.get("triples_count", p_st.get("total_triples", 0))
        bulls = (
            p_st.get("sbulls_count", p_st.get("simple_bulls_count", 0))
            + p_st.get("dbulls_count", p_st.get("total_double_bulls", 0))
        )
        miss = p_st.get("misses_count", p_st.get("total_misses", 0))

        has_any = any(v > 0 for v in (parties, victoires, defaites, simples, doubles, triples, bulls, miss))
        if not has_any:
            continue

        row_obj = {
            "joueur": p_name,
            "parties": parties,
            "victoires": victoires,
            "defaites": defaites,
            "simples": simples,
            "doubles": doubles,
            "triples": triples,
            "bulls": bulls,
            "miss": miss,
        }
        general_rows.append(row_obj)
        player_row_map[p_name] = row_obj

        for k in p_st.keys():
            if k.startswith("parties_jouees_"):
                games_set.add(k.replace("parties_jouees_", ""))

    game_groups = []
    for game in sorted(games_set, key=lambda g: g.lower()):
        participants = []
        total_game_parties = 0

        for p_name in sorted(session_players.keys(), key=lambda s: s.lower()):
            p_entry = session_players[p_name] if isinstance(session_players[p_name], dict) else {}
            p_st = p_entry.get("stats", p_entry)
            if not isinstance(p_st, dict):
                continue
            g_parties = p_st.get(f"parties_jouees_{game}", 0)
            if g_parties <= 0:
                continue
            g_vic = p_st.get(f"victoire_{game}", 0)
            g_def = p_st.get(f"defaite_{game}", 0)
            base_p = player_row_map.get(p_name, {})
            if f"miss_{game}" in p_st:
                # Les fléchettes de ce jeu (comptées par jeu à la fin de chaque partie)
                counts = {kind: p_st.get(f"{kind}_{game}", 0) for kind in ("simples", "doubles", "triples", "bulls", "miss")}
            else:
                # Une journée d'avant : ses fléchettes ne sont connues que pour toute la journée
                counts = {kind: base_p.get(kind, 0) for kind in ("simples", "doubles", "triples", "bulls", "miss")}
            participants.append({
                "joueur": p_name,
                "parties": g_parties,
                "victoires": g_vic,
                "defaites": g_def,
                **counts,
            })
            total_game_parties = max(total_game_parties, g_parties)

        if participants:
            participants.sort(
                key=lambda item: (
                    -item["victoires"],
                    -item["bulls"],
                    -item["triples"],
                    -item["doubles"],
                    -item["simples"],
                    item["joueur"].lower(),
                )
            )
            top_p = participants[0]
            best_player = top_p["joueur"] if top_p["victoires"] > 0 else "-"

            game_groups.append({
                "jeu": game.upper(),
                "parties": total_game_parties,
                "meilleur": best_player,
                "joueurs": participants,
            })
            
            
    general_rows.sort(
        key=lambda r: (
            -r["victoires"],
            -r["bulls"],
            -r["triples"],
            -r["doubles"],
            -r["simples"],
            r["joueur"].lower(),
        )
    )       

    return general_rows, game_groups


def get_pyramid_color(rank_idx):
    palette = [
        (255, 215, 0),    # 1er : Or
        (200, 200, 200),  # 2e  : Argent
        (205, 127, 50),   # 3e  : Bronze
        (0, 220, 255),    # 4e  : Cyan
        (100, 175, 235),  # 5e  : Bleu acier
    ]
    if rank_idx < len(palette):
        return palette[rank_idx]
    fade = max(85, 145 - (rank_idx - 5) * 12)
    return (fade, int(fade * 1.1), int(fade * 1.3))


def draw_evening_general_table(screen, rect, general_rows, scale, title_font, header_font, cell_font):
    """Tableau 1 : Joueur - Parties - Victoires - Défaites - Simples - Doubles - Triples - Bulls - Miss."""
    cshapes.rect(screen, (25, 30, 40), rect, border_radius=8)
    cshapes.rect(screen, (70, 90, 120), rect, 1, border_radius=8)

    title = shrink(title_font.render(tr("BILAN GÉNÉRAL DU JOUR"), True, (255, 200, 50)), rect.width - int(16 * scale))
    screen.blit(title, (rect.x + int(12 * scale), rect.y + int(6 * scale)))

    cols = [
        ("Joueur", 0.20, "left"),
        ("Parties", 0.09, "center"),
        ("Victoires", 0.11, "center"),
        ("Défaites", 0.11, "center"),
        ("Simples", 0.10, "center"),
        ("Doubles", 0.10, "center"),
        ("Triples", 0.10, "center"),
        ("Bulls", 0.09, "center"),
        ("Miss", 0.10, "center"),
    ]

    pad_x = int(10 * scale)
    table_w = rect.width - 2 * pad_x
    head_y = rect.y + title.get_height() + int(12 * scale)
    head_h = int(28 * scale)

    cshapes.rect(screen, (45, 55, 75), (rect.x + pad_x, head_y, table_w, head_h), border_radius=5)
    cshapes.rect(screen, (90, 110, 150), (rect.x + pad_x, head_y, table_w, head_h), 1, border_radius=5)

    col_xs = []
    cur_x = rect.x + pad_x
    for label, ratio, align in cols:
        cw = int(table_w * ratio)
        col_xs.append((cur_x, cw, align))
        h_surf = shrink(header_font.render(tr(label), True, (255, 200, 50)), cw - int(6 * scale))
        hx = cur_x + int(4 * scale) if align == "left" else cur_x + (cw - h_surf.get_width()) // 2
        screen.blit(h_surf, (hx, head_y + (head_h - h_surf.get_height()) // 2))
        cur_x += cw

    if not general_rows:
        empty_s = cell_font.render(tr("Aucune donnée enregistrée cette journée."), True, (160, 170, 190))
        screen.blit(empty_s, empty_s.get_rect(center=(rect.centerx, head_y + head_h + int(35 * scale))))
        return

    body_y = head_y + head_h + int(4 * scale)
    avail_h = max(1, rect.bottom - body_y - int(8 * scale))
    row_h = min(int(30 * scale), max(int(20 * scale), avail_h // max(1, len(general_rows))))

    for idx, r in enumerate(general_rows):
        ry = body_y + idx * row_h
        if ry + row_h > rect.bottom - int(4 * scale):
            break

        row_bg = (30, 36, 48) if idx % 2 == 0 else (35, 42, 56)
        row_bd = (55, 65, 85)

        cshapes.rect(screen, row_bg, (rect.x + pad_x, ry, table_w, row_h - int(2 * scale)), border_radius=4)
        cshapes.rect(screen, row_bd, (rect.x + pad_x, ry, table_w, row_h - int(2 * scale)), 1, border_radius=4)

        values_colors = [
            (r["joueur"], (255, 255, 255)),
            (str(r["parties"]), (210, 215, 225)),
            (str(r["victoires"]), (0, 220, 120)),
            (str(r["defaites"]), (255, 80, 80)),
            (str(r["simples"]), (210, 215, 225)),
            (str(r["doubles"]), (0, 220, 255)),
            (str(r["triples"]), (0, 220, 255)),
            (str(r["bulls"]), (0, 220, 255)),
            (str(r["miss"]), (255, 160, 60)),
        ]

        for (cx, cw, align), (val_str, val_col) in zip(col_xs, values_colors):
            v_surf = shrink(cell_font.render(val_str, True, val_col), cw - int(6 * scale))
            vx = cx + int(4 * scale) if align == "left" else cx + (cw - v_surf.get_width()) // 2
            screen.blit(v_surf, (vx, ry + ((row_h - int(2 * scale)) - v_surf.get_height()) // 2))


def draw_evening_pyramid_podium(screen, rect, general_rows, scale, title_font, small_font):
    """Podium en pyramide adaptatif, départage : victoires -> bulls -> triples -> doubles -> simples."""
    cshapes.rect(screen, (25, 30, 40), rect, border_radius=8)
    cshapes.rect(screen, (70, 90, 120), rect, 1, border_radius=8)

    n_players = len(general_rows)
    title_txt = tr("PODIUM DU JOUR ({0})", n_players) if n_players > 0 else tr("PODIUM DU JOUR")
    title = shrink(title_font.render(title_txt, True, (255, 200, 50)), rect.width - int(16 * scale))
    screen.blit(title, (rect.x + (rect.width - title.get_width()) // 2, rect.y + int(6 * scale)))

    if n_players == 0:
        return

    ranked = sorted(
        general_rows,
        key=lambda r: (
            -r["victoires"],
            -r["bulls"],
            -r["triples"],
            -r["doubles"],
            -r["simples"],
            r["joueur"].lower(),
        ),
    )

    tied_ranks = []
    current_rank = 0
    for idx, player in enumerate(ranked):
        if idx > 0 and _player_tiebreak_tuple(player) != _player_tiebreak_tuple(ranked[idx - 1]):
            current_rank = idx
        tied_ranks.append(current_rank)

    rank_groups = {}
    for idx, rnk in enumerate(tied_ranks):
        rank_groups.setdefault(rnk, []).append(idx)

    left_cols = []
    center_cols = []
    right_cols = []
    for rnk in sorted(rank_groups.keys()):
        group = rank_groups[rnk]
        if rnk == 0:
            mid = len(group) // 2
            left_cols = group[:mid] + left_cols
            center_cols = group[mid:]
        elif rnk % 2 == 1:
            left_cols = group + left_cols
        else:
            right_cols = right_cols + group

    pyramid_indices = left_cols + center_cols + right_cols

    podium_top = rect.y + title.get_height() + int(22 * scale)
    podium_base_y = rect.bottom - int(10 * scale)
    avail_h = max(int(24 * scale), (podium_base_y - podium_top) - int(26 * scale))

    gap = max(2, int((6 if n_players <= 5 else 4) * scale))
    side_pad = int(10 * scale)
    max_col_w = int(115 * scale)
    col_w = min(max_col_w, max(16, (rect.width - 2 * side_pad - (n_players - 1) * gap) // n_players))

    total_w = n_players * col_w + (n_players - 1) * gap
    start_x = rect.x + (rect.width - total_w) // 2
    max_rank = max(tied_ranks) if tied_ranks else 0

    for col_idx, player_idx in enumerate(pyramid_indices):
        player = ranked[player_idx]
        rank_idx = tied_ranks[player_idx]
        is_tied = sum(1 for r in tied_ranks if r == rank_idx) > 1

        color = get_pyramid_color(rank_idx)
        h_ratio = 1.0 if max_rank == 0 else (1.0 - (rank_idx / max_rank) * 0.78)

        step_x = start_x + col_idx * (col_w + gap)
        step_h = max(int(18 * scale), int(avail_h * h_ratio))
        step_y = podium_base_y - step_h

        step_rect = pygame.Rect(step_x, step_y, col_w, step_h)
        bg_col = (44, 54, 74) if rank_idx == 0 else (34, 41, 56)
        cshapes.rect(screen, bg_col, step_rect, border_top_left_radius=5, border_top_right_radius=5)
        cshapes.rect(screen, color, step_rect, 2 if rank_idx < 3 else 1, border_top_left_radius=5, border_top_right_radius=5)

        name_surf = shrink(small_font.render(player["joueur"].upper(), True, color), col_w + int(2 * scale))
        screen.blit(
            name_surf,
            (step_x + (col_w - name_surf.get_width()) // 2, step_y - name_surf.get_height() - int(3 * scale))
        )

        base_lbl = "1er" if rank_idx == 0 else f"{rank_idx + 1}e"
        place_lbl = f"{base_lbl} =" if is_tied else base_lbl
        place_surf = shrink(small_font.render(place_lbl, True, color), col_w - int(4 * scale))
        screen.blit(place_surf, (step_x + (col_w - place_surf.get_width()) // 2, step_y + int(3 * scale)))

        vic_y = step_y + place_surf.get_height() + int(3 * scale)
        if vic_y + small_font.get_height() <= podium_base_y - int(2 * scale):
            vic_surf = shrink(small_font.render(f"{player['victoires']}V", True, (0, 220, 120)), col_w - int(4 * scale))
            screen.blit(vic_surf, (step_x + (col_w - vic_surf.get_width()) // 2, vic_y))


def evening_games_height(game_groups, scale):
    """Hauteur des lignes du tableau des jeux (draw_evening_games_table), sans le titre"""
    total_h = 0
    for g_idx, g in enumerate(game_groups):
        if g_idx > 0:
            total_h += int(10 * scale)
        total_h += int(28 * scale) + int(24 * scale) + 2 * int(3 * scale)
        total_h += len(g["joueurs"]) * (int(26 * scale) + int(3 * scale))
    return total_h


def draw_evening_games_table(screen, area, game_groups, scroll_offset, scale, title_font, header_font, cell_font,
                             bounds=None):
    """
    Tableau du bas (scrollable) :
    Nom du jeu (affiché une seule fois par bloc)
    Joueur - Parties - Victoires - Défaites - Meilleur du jour
    bounds : une liste qui reçoit (haut, True pour un jeu) de chaque jeu et de chaque ligne de joueur
    (sauf la première d'un jeu), où une page de l'export peut être coupée
    """
    cshapes.rect(screen, (25, 30, 40), area, border_radius=8)
    cshapes.rect(screen, (70, 90, 120), area, 1, border_radius=8)

    title = shrink(title_font.render(tr("DÉTAIL PAR JEU"), True, (255, 200, 50)), area.width - int(20 * scale))
    screen.blit(title, (area.x + int(12 * scale), area.y + int(6 * scale)))

    pad_x = int(10 * scale)
    table_w = area.width - 2 * pad_x
    body_top = area.y + title.get_height() + int(10 * scale)
    body_rect = pygame.Rect(area.x + pad_x, body_top, table_w, max(1, area.bottom - body_top - int(6 * scale)))

    game_hdr_h = int(28 * scale)
    col_hdr_h = int(24 * scale)
    player_row_h = int(26 * scale)
    gap_y = int(3 * scale)
    group_gap = int(10 * scale)

    flat_items = []
    for g_idx, g in enumerate(game_groups):
        if g_idx > 0:
            flat_items.append(("SPACER", None))
        flat_items.append(("GAME", g))
        flat_items.append(("COLS", None))
        for p_item in g["joueurs"]:
            flat_items.append(("PLAYER", (g, p_item)))

    total_h = 0
    for kind, _ in flat_items:
        if kind == "SPACER":
            total_h += group_gap
        elif kind == "GAME":
            total_h += game_hdr_h + gap_y
        elif kind == "COLS":
            total_h += col_hdr_h + gap_y
        else:
            total_h += player_row_h + gap_y

    max_scroll = max(0, total_h - body_rect.height)
    scroll_offset = max(0, min(scroll_offset, max_scroll))

    cols = [
        ("Joueur", 0.28, "center"),
        ("Parties", 0.14, "center"),
        ("Victoires", 0.16, "center"),
        ("Défaites", 0.16, "center"),
        ("Meilleur du jour", 0.26, "center"),
    ]
    col_xs = []
    cur_x = body_rect.x
    for label, ratio, align in cols:
        cw = int(table_w * ratio)
        col_xs.append((label, cur_x, cw, align))
        cur_x += cw

    old_clip = screen.get_clip()
    screen.set_clip(body_rect)

    if not game_groups:
        empty_s = cell_font.render(tr("Aucun jeu joué cette journée."), True, (160, 170, 190))
        screen.blit(empty_s, empty_s.get_rect(center=body_rect.center))
    else:
        cur_y = body_rect.y - scroll_offset
        first_player = False
        for kind, payload in flat_items:
            if kind == "SPACER":
                cur_y += group_gap
                continue

            if bounds is not None:
                if kind == "GAME":
                    bounds.append((cur_y, True))
                    first_player = True
                elif kind == "PLAYER":
                    if not first_player:
                        bounds.append((cur_y, False))
                    first_player = False

            if kind == "GAME":
                h_cur = game_hdr_h
                if cur_y + h_cur >= body_rect.y and cur_y <= body_rect.bottom:
                    cshapes.rect(screen, (50, 62, 86), (body_rect.x, cur_y, table_w, h_cur), border_radius=5)
                    cshapes.rect(screen, (110, 130, 175), (body_rect.x, cur_y, table_w, h_cur), 1, border_radius=5)
                    g_surf = shrink(header_font.render(payload["jeu"], True, (255, 200, 50)), table_w - int(16 * scale))
                    screen.blit(g_surf, (body_rect.x + (table_w - g_surf.get_width()) // 2, cur_y + (h_cur - g_surf.get_height()) // 2))
                cur_y += h_cur + gap_y

            elif kind == "COLS":
                h_cur = col_hdr_h
                if cur_y + h_cur >= body_rect.y and cur_y <= body_rect.bottom:
                    cshapes.rect(screen, (36, 46, 66), (body_rect.x, cur_y, table_w, h_cur), border_radius=4)
                    cshapes.rect(screen, (65, 85, 120), (body_rect.x, cur_y, table_w, h_cur), 1, border_radius=4)
                    for label, cx, cw, align in col_xs:
                        c_surf = shrink(cell_font.render(tr(label), True, (145, 175, 210)), cw - int(8 * scale))
                        cx_pos = cx + int(8 * scale) if align == "left" else cx + (cw - c_surf.get_width()) // 2
                        screen.blit(c_surf, (cx_pos, cur_y + (h_cur - c_surf.get_height()) // 2))
                cur_y += h_cur + gap_y

            elif kind == "PLAYER":
                grp, p_item = payload
                h_cur = player_row_h
                if cur_y + h_cur >= body_rect.y and cur_y <= body_rect.bottom:
                    cshapes.rect(screen, (28, 34, 46), (body_rect.x, cur_y, table_w, h_cur), border_radius=4)
                    cshapes.rect(screen, (55, 72, 100), (body_rect.x, cur_y, table_w, h_cur), 1, border_radius=4)

                    is_best = (grp["meilleur"] != "-" and p_item["joueur"].lower() == grp["meilleur"].lower())
                    best_txt = tr("Oui") if is_best else "-"
                    best_col = (255, 215, 0) if is_best else (130, 150, 180)

                    p_vals = [
                        (p_item["joueur"], (255, 215, 0) if is_best else (235, 245, 255)),
                        (str(p_item["parties"]), (195, 210, 230)),
                        (str(p_item["victoires"]), (0, 220, 120)),
                        (str(p_item["defaites"]), (255, 80, 80)),
                        (best_txt, best_col),
                    ]
                    for (_, cx, cw, align), (v_str, v_col) in zip(col_xs, p_vals):
                        v_surf = shrink(cell_font.render(v_str, True, v_col), cw - int(8 * scale))
                        vx = cx + int(8 * scale) if align == "left" else cx + (cw - v_surf.get_width()) // 2
                        screen.blit(v_surf, (vx, cur_y + (h_cur - v_surf.get_height()) // 2))
                cur_y += h_cur + gap_y

    screen.set_clip(old_clip)
    return max_scroll

# --- EXPORT DES STATISTIQUES D'UNE JOURNÉE (PDF dessiné comme l'écran) ---
# Les pages : A4 paysage, de la largeur d'un écran 1920 x 1080 (l'écran Statistiques à cette taille)
EXPORT_WIDTH = 1920
EXPORT_SCREEN_HEIGHT = 1080
EXPORT_PAGE_HEIGHT = round(EXPORT_WIDTH * 210 / 297)
EVENING_BACKGROUND = (20, 24, 33)


def evening_fonts(scale):
    """Les polices de l'écran Statistiques à cette taille"""
    return {
        'title': cfonts.font(int(32 * scale), bold=True),
        'panel': cfonts.font(int(20 * scale), bold=True),
        'header': cfonts.font(int(17 * scale), bold=True),
        'cell': cfonts.font(int(17 * scale)),
        'small': cfonts.font(int(15 * scale), bold=True),
        'confirm': cfonts.font(int(24 * scale), bold=True),
        'bold': cfonts.font(int(20 * scale), bold=True),
        'button': cfonts.font(int(19 * scale)),
    }


def stats_day_key(session_data):
    """Le jour (« AAAA-MM-JJ ») d'une session : celui où elle a commencé, aujourd'hui sinon"""
    day = ctrophies.session_day(str(session_data.get("started_at") or "")) if session_data else None
    return (day or ctrophies.session_day()).isoformat()


def day_label(day):
    """« AAAA-MM-JJ » écrit JJ/MM/AAAA"""
    try:
        return datetime.strptime(day, "%Y-%m-%d").strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return str(day)


def evening_title(day, today):
    """Le titre de l'écran (et de l'export) d'une journée"""
    if today:
        return tr("STATISTIQUES DU JOUR ({0})", day_label(day))
    return tr("STATISTIQUES DU {0}", day_label(day))


def draw_evening_top(surface, title_text, general_rows, scale, fonts, width, top_h):
    """Le titre, le bilan et le podium ; la hauteur où commence le tableau des jeux"""
    margin = int(24 * scale)
    title_surf = shrink(fonts['title'].render(title_text, True, (255, 255, 255)), width - 2 * margin)
    surface.blit(title_surf, (margin, int(10 * scale)))
    top_y = int(10 * scale) + title_surf.get_height() + int(10 * scale)
    gen_w = int((width - 2 * margin) * 0.56)
    pod_x = margin + gen_w + int(14 * scale)
    pod_w = width - margin - pod_x
    draw_evening_general_table(surface, pygame.Rect(margin, top_y, gen_w, top_h), general_rows, scale,
                               fonts['panel'], fonts['header'], fonts['cell'])
    draw_evening_pyramid_podium(surface, pygame.Rect(pod_x, top_y, pod_w, top_h), general_rows, scale,
                                fonts['panel'], fonts['small'])
    return top_y + top_h + int(10 * scale)


def render_evening_pages(session_data, title_text):
    """
    Les pages de l'export (surfaces A4 paysage) : l'écran Statistiques en entier, sans défilement
    (le tableau des jeux sur toute sa hauteur), coupé entre deux jeux ou deux lignes
    """
    width = EXPORT_WIDTH
    scale = min(width / 1280.0, EXPORT_SCREEN_HEIGHT / 720.0)
    fonts = evening_fonts(scale)
    margin = int(24 * scale)
    general_rows, game_groups = build_evening_tables(session_data.get("players", {}))

    # La hauteur de tout : le haut de l'écran, puis le tableau des jeux sans défilement
    games_title_h = fonts['panel'].size(tr("DÉTAIL PAR JEU"))[1]
    games_h = (games_title_h + int(10 * scale) + max(int(40 * scale), evening_games_height(game_groups, scale))
               + int(6 * scale) + int(4 * scale))
    top_h = int(EXPORT_SCREEN_HEIGHT * 0.38)
    title_h = shrink(fonts['title'].render(title_text, True, (255, 255, 255)), width - 2 * margin).get_height()
    games_top = int(10 * scale) + title_h + int(10 * scale) + top_h + int(10 * scale)
    full_h = games_top + games_h + margin

    full = pygame.Surface((width, full_h))
    full.fill(EVENING_BACKGROUND)
    draw_evening_top(full, title_text, general_rows, scale, fonts, width, top_h)
    bounds = []
    draw_evening_games_table(full, pygame.Rect(margin, games_top, width - 2 * margin, games_h), game_groups, 0,
                             scale, fonts['panel'], fonts['header'], fonts['cell'], bounds=bounds)

    # Les coupures : avant le dernier jeu qui commence dans la page (la page au moins à moitié pleine),
    # sinon après la dernière ligne qui y tient
    footer_h = int(30 * scale)
    header_h = int(10 * scale) + fonts['panel'].get_linesize() + int(10 * scale)
    slices = []
    start = 0
    room = EXPORT_PAGE_HEIGHT - footer_h
    while start < full_h:
        limit = start + room
        if limit >= full_h:
            cut = full_h
        else:
            games = [y for y, game in bounds if start + room // 2 <= y <= limit and game]
            rows = [y for y, game in bounds if start < y <= limit]
            cut = max(games) if games else (max(rows) if rows else limit)
        slices.append((start, cut))
        start = cut
        room = EXPORT_PAGE_HEIGHT - header_h - footer_h

    pages = []
    for number, (top, bottom) in enumerate(slices, start=1):
        page = pygame.Surface((width, EXPORT_PAGE_HEIGHT))
        page.fill(EVENING_BACKGROUND)
        y = 0
        if number > 1:
            head = shrink(fonts['panel'].render(f"{title_text}  ({tr('suite')})", True, (255, 255, 255)),
                          width - 2 * margin)
            page.blit(head, (margin, int(10 * scale)))
            y = header_h
        page.blit(full, (0, y), pygame.Rect(0, top, width, bottom - top))
        if len(slices) > 1:
            foot = fonts['small'].render(tr("Page {0} / {1}", number, len(slices)), True, (165, 175, 195))
            page.blit(foot, foot.get_rect(bottomright=(width - margin, EXPORT_PAGE_HEIGHT - int(8 * scale))))
        pages.append(page)
    return pages


def export_evening_stats_pdf(session_data, path, title_text):
    """Le PDF des statistiques d'une journée, dessiné comme l'écran (une page A4 paysage ou plus) : son chemin"""
    from PIL import Image    # pylint: disable=import-outside-toplevel
    pictures = []
    for page in render_evening_pages(session_data, title_text):
        raw = pygame.image.tobytes(page, "RGB") if hasattr(pygame.image, "tobytes") else pygame.image.tostring(page, "RGB")
        pictures.append(Image.frombytes("RGB", page.get_size(), raw))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp_path = f"{path}.tmp"
    # La largeur de la page : 297 mm (11,69 pouces)
    pictures[0].save(tmp_path, "PDF", resolution=EXPORT_WIDTH / 11.69, save_all=True, append_images=pictures[1:],
                     title=title_text, author="RaspyDarts")
    os.replace(tmp_path, path)
    return path


def qr_surface(url, side):
    """Le QR code d'une adresse (surface carrée de side pixels, sur fond blanc)"""
    import qrcode    # pylint: disable=import-outside-toplevel
    picture = qrcode.make(url)
    picture = picture.get_image() if hasattr(picture, "get_image") else picture
    picture = picture.convert("RGB")
    surface = pygame.image.fromstring(picture.tobytes(), picture.size, "RGB")
    return pygame.transform.scale(surface, (side, side))


class EveningStatsScreen:
    """
    Les statistiques du jour et des journées passées gardées (Jour précédent, Jour suivant) : Effacer la journée affichée,
    Exporter son PDF (dans un dossier choisi dans l'explorateur, ou sur le téléphone par un QR code)
    """
    def __init__(self, screen, rpi=None, display=None):
        self.screen = screen
        self.rpi = rpi
        # L'écran du jeu (cscreen.Screen) : l'explorateur des dossiers en a besoin
        self.display = display
        self.scroll_offset = 0
        self.max_scroll = 0
        self.days = []
        self.day_index = 0
        self.session_data = {}
        self.general_rows = []
        self.game_groups = []

    # -- les journées
    def load_days(self):
        """Aujourd'hui (None), puis les journées passées gardées (une journée effacée : la suivante au même rang)"""
        ctrophies.prune_stats_days()
        self.days = [None] + ctrophies.stats_days()
        self.day_index = max(0, min(self.day_index, len(self.days) - 1))
        self.load_day()

    def load_day(self):
        day = self.days[self.day_index]
        self.session_data = load_evening_session() if day is None else ctrophies.load_stats_day(day)
        self.general_rows, self.game_groups = build_evening_tables(self.session_data.get("players", {}))
        self.scroll_offset = 0

    def day_key(self):
        day = self.days[self.day_index]
        return stats_day_key(self.session_data) if day is None else day

    def title(self):
        return evening_title(self.day_key(), self.days[self.day_index] is None)

    # -- les actions
    def erase_day(self):
        day = self.days[self.day_index]
        if day is None:
            start_new_evening_session()
        else:
            ctrophies.delete_stats_day(day)
        self.load_days()

    def export_pdf(self, path):
        return export_evening_stats_pdf(self.session_data, path, self.title())

    def export_to_folder(self):
        """Le dossier choisi dans l'explorateur ; le message à afficher (None : abandonné)"""
        folder = None
        if self.display is not None:
            from include import cexplorer    # pylint: disable=import-outside-toplevel
            folder = cexplorer.explore(self.display, tr("Exporter les statistiques"), None, kinds=(), pick_folder=True,
                                       subtitle=tr("Choisissez le dossier où enregistrer le PDF"))
            if not folder:
                return None
        else:
            folder = cpaths.user_home()
        if not os.path.isdir(folder) or not os.access(folder, os.W_OK):
            return tr("Impossible d'écrire dans ce dossier")
        path = self.export_pdf(os.path.join(folder, f"statistiques_{self.day_key()}.pdf"))
        return tr("PDF enregistré : {0}", path)

    def export_to_phone(self):
        """Le PDF servi par la galerie de la borne : le QR code de son adresse et l'adresse"""
        from include import cgallery    # pylint: disable=import-outside-toplevel
        day = self.day_key()
        self.export_pdf(os.path.join(cgallery.STATS_PDF_DIR, f"{day}.pdf"))
        cgallery.ensure_current()
        url = cgallery.stats_address(cgallery.local_ip(), day, cgallery.settings()['password'])
        return url

    # -- le dessin
    def draw_modal(self, modal, fonts, scale, width, height):
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        self.screen.blit(overlay, (0, 0))
        if modal['kind'] == 'qr':
            side = int(min(width, height) * 0.5)
            box_w = side + int(80 * scale)
            box_h = side + int(170 * scale)
            box = pygame.Rect((width - box_w) // 2, (height - box_h) // 2, box_w, box_h)
            cshapes.rect(self.screen, (35, 42, 60), box, border_radius=12)
            cshapes.rect(self.screen, (120, 160, 220), box, 3, border_radius=12)
            head = shrink(fonts['confirm'].render(tr("Scannez avec votre téléphone"), True, (255, 255, 255)),
                          box_w - int(30 * scale))
            self.screen.blit(head, head.get_rect(center=(box.centerx, box.y + int(30 * scale))))
            qr = modal['qr']
            self.screen.blit(qr, qr.get_rect(center=(box.centerx, box.y + int(60 * scale) + side // 2)))
            for row, text in enumerate((tr("Le téléphone doit être sur le même réseau que la borne"), modal['url'])):
                line = shrink(fonts['small'].render(text, True, (190, 200, 220)), box_w - int(30 * scale))
                self.screen.blit(line, line.get_rect(center=(box.centerx, box.bottom - int((70 - 30 * row) * scale))))
            modal['rects'] = [('close', box)]
            return
        box_w = int(700 * scale)
        box_h = int(230 * scale)
        box = pygame.Rect((width - box_w) // 2, (height - box_h) // 2, box_w, box_h)
        border = (220, 80, 80) if modal['kind'] == 'reset' else (120, 160, 220)
        cshapes.rect(self.screen, (35, 42, 60), box, border_radius=12)
        cshapes.rect(self.screen, border, box, 3, border_radius=12)
        msg = shrink(fonts['confirm'].render(modal['message'], True, (255, 255, 255)), box_w - int(40 * scale))
        self.screen.blit(msg, msg.get_rect(center=(box.centerx, box.y + int(45 * scale))))
        hint = shrink(fonts['small'].render(tr("GAUCHE/DROITE : Choisir  |  ENTRÉE : Valider  |  ÉCHAP : Annuler"),
                                            True, (190, 200, 220)), box_w - int(40 * scale))
        self.screen.blit(hint, hint.get_rect(center=(box.centerx, box.y + int(85 * scale))))
        count = len(modal['choices'])
        gap = int(20 * scale)
        button_w = (box_w - int(60 * scale) - gap * (count - 1)) // count
        button_h = int(52 * scale)
        x = box.x + int(30 * scale)
        y = box.y + int(140 * scale)
        modal['rects'] = []
        for index, (ident, label) in enumerate(modal['choices']):
            rect = pygame.Rect(x, y, button_w, button_h)
            danger = modal['kind'] == 'reset' and ident == 'yes'
            chosen = index == modal['sel']
            if danger:
                fill, edge = ((200, 60, 60), (255, 120, 120)) if chosen else ((120, 40, 40), (180, 60, 60))
            else:
                fill, edge = ((70, 85, 110), (120, 160, 220)) if chosen else ((45, 55, 75), (70, 85, 110))
            cshapes.rect(self.screen, fill, rect, border_radius=8)
            cshapes.rect(self.screen, edge, rect, 2, border_radius=8)
            text = shrink(fonts['bold'].render(label, True, (255, 255, 255)), button_w - int(16 * scale))
            self.screen.blit(text, text.get_rect(center=rect.center))
            modal['rects'].append((ident, rect))
            x += button_w + gap

    def show_busy(self, fonts, width, height, text):
        """Un message pendant un travail de quelques secondes (le PDF)"""
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        self.screen.blit(overlay, (0, 0))
        busy = fonts['confirm'].render(text, True, (255, 255, 255))
        self.screen.blit(busy, busy.get_rect(center=(width // 2, height // 2)))
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        width, height = self.screen.get_size()
        scale = ui_scale(self.screen)
        fonts = evening_fonts(scale)
        self.load_days()

        scroll_step = int(64 * scale)
        modal = None
        focused_button = None
        status_message = ""
        status_until = 0

        while True:
            self.screen.fill(EVENING_BACKGROUND)
            margin = int(24 * scale)
            gap = int(12 * scale)
            top_h = int(height * 0.38)
            games_top = draw_evening_top(self.screen, self.title(), self.general_rows, scale, fonts, width, top_h)

            buttons_h = int(42 * scale)
            footer_h = int(28 * scale)
            footer_y = height - footer_h - int(6 * scale)
            buttons_y = footer_y - buttons_h - int(8 * scale)
            games_area = pygame.Rect(margin, games_top, width - 2 * margin, buttons_y - int(8 * scale) - games_top)
            self.max_scroll = draw_evening_games_table(self.screen, games_area, self.game_groups, self.scroll_offset,
                                                       scale, fonts['panel'], fonts['header'], fonts['cell'])
            self.scroll_offset = max(0, min(self.scroll_offset, self.max_scroll))

            # Les boutons : Retour, Effacer, Exporter ; la journée d'avant, d'après ; le défilement
            rects = {}
            x = margin
            for ident, label, w in (('back', tr("Retour"), 170), ('reset', tr("Effacer"), 170),
                                    ('export', tr("Exporter"), 190)):
                rects[ident] = draw_button(self.screen, (x, buttons_y, int(w * scale), buttons_h), label,
                                           fonts['button'], chosen=(focused_button == ident))
                x = rects[ident].right + gap
            navigable_buttons = ['back', 'reset', 'export']
            day_w = int(200 * scale)
            if self.day_index < len(self.days) - 1:
                rects['older'] = draw_button(self.screen, (x + gap, buttons_y, day_w, buttons_h), tr("Jour précédent"),
                                             fonts['button'], chosen=(focused_button == 'older'))
                navigable_buttons.append('older')
            if self.day_index > 0:
                rects['newer'] = draw_button(self.screen, (x + 2 * gap + day_w, buttons_y, day_w, buttons_h),
                                             tr("Jour suivant"), fonts['button'], chosen=(focused_button == 'newer'))
                navigable_buttons.append('newer')
            if self.max_scroll > 0:
                arrow_w = int(95 * scale)
                rects['down'] = draw_button(self.screen, (width - margin - arrow_w, buttons_y, arrow_w, buttons_h),
                                            "▼", fonts['button'], chosen=(focused_button == 'down'))
                rects['up'] = draw_button(self.screen, (rects['down'].x - gap - arrow_w, buttons_y, arrow_w, buttons_h),
                                          "▲", fonts['button'], chosen=(focused_button == 'up'))
                navigable_buttons.extend(['up', 'down'])
            if focused_button not in navigable_buttons:
                focused_button = None

            if status_message and pygame.time.get_ticks() < status_until:
                footer_text, footer_col = status_message, (0, 220, 140)
            else:
                status_message = ""
                footer_text = tr("HAUT/BAS : Défiler  |  GAUCHE/DROITE : Boutons  |  ENTRÉE (Nextplayer) : Valider  |  ÉCHAP : Quitter")
                footer_col = (165, 175, 195)
            footer_s = shrink(fonts['small'].render(footer_text, True, footer_col), width - 2 * margin)
            self.screen.blit(footer_s, footer_s.get_rect(center=(width // 2, footer_y + footer_h // 2)))

            if modal is not None:
                self.draw_modal(modal, fonts, scale, width, height)
            pygame.display.flip()

            # Les entrées : clavier, souris, puis cible et boutons (listen_inputs)
            actions = []
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "BACK"
                if event.type == pygame.MOUSEWHEEL and modal is None:
                    actions.append(('scroll', -event.y))
                elif event.type == pygame.KEYDOWN:
                    key = {pygame.K_ESCAPE: 'escape', pygame.K_RETURN: 'enter', pygame.K_KP_ENTER: 'enter',
                           pygame.K_UP: 'up', pygame.K_DOWN: 'down', pygame.K_LEFT: 'left',
                           pygame.K_RIGHT: 'right'}.get(event.key)
                    if key:
                        actions.append(('key', key))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    actions.append(('click', event.pos))
            if self.rpi and hasattr(self.rpi, "listen_inputs"):
                try:
                    inp = self.rpi.listen_inputs()
                    pos = click_of(inp)
                    if pos is not None:
                        actions.append(('click', pos))
                    elif inp:
                        key_str = str(inp).strip()
                        for keys, key in ((DOWN_KEYS, 'down'), (UP_KEYS, 'up'), (RIGHT_KEYS, 'right'),
                                          (LEFT_KEYS, 'left'), (ENTER_KEYS, 'enter'), (ESCAPE_KEYS, 'escape')):
                            if key_str in keys:
                                actions.append(('key', key))
                                break
                except Exception as e:    # pylint: disable=broad-except
                    print("[ERREUR LISTEN_INPUTS] :", e)

            pressed = None
            for kind, value in actions:
                if modal is not None:
                    if kind == 'click':
                        hit = next((ident for ident, rect in modal.get('rects', []) if rect.collidepoint(value)), None)
                        if modal['kind'] == 'qr' or hit is not None:
                            pressed = ('modal', hit)
                        break
                    if kind == 'key':
                        if value == 'escape' or (modal['kind'] == 'qr' and value == 'enter'):
                            modal = None
                        elif value in ('left', 'up'):
                            modal['sel'] = (modal['sel'] - 1) % len(modal['choices'])
                        elif value in ('right', 'down'):
                            modal['sel'] = (modal['sel'] + 1) % len(modal['choices'])
                        elif value == 'enter':
                            pressed = ('modal', modal['choices'][modal['sel']][0])
                            break
                    continue
                if kind == 'scroll':
                    self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset + value * scroll_step))
                elif kind == 'click':
                    hit = next((ident for ident, rect in rects.items() if rect.collidepoint(value)), None)
                    if hit is not None:
                        focused_button = hit
                        pressed = ('button', hit)
                        break
                elif value == 'escape':
                    if focused_button is not None:
                        focused_button = None
                    else:
                        return "BACK"
                elif value in ('up', 'down'):
                    step = -1 if value == 'up' else 1
                    self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset + step * scroll_step))
                elif value in ('left', 'right'):
                    step = -1 if value == 'left' else 1
                    if focused_button not in navigable_buttons:
                        focused_button = navigable_buttons[0 if step > 0 else -1]
                    else:
                        index = navigable_buttons.index(focused_button)
                        focused_button = navigable_buttons[(index + step) % len(navigable_buttons)]
                elif value == 'enter' and focused_button is not None:
                    pressed = ('button', focused_button)
                    break

            if pressed is not None:
                kind, ident = pressed
                if kind == 'modal':
                    current, modal = modal, None
                    if current['kind'] == 'reset' and ident == 'yes':
                        self.erase_day()
                        status_message, status_until = tr("Statistiques effacées"), pygame.time.get_ticks() + 2500
                        focused_button = None
                    elif current['kind'] == 'export' and ident in ('folder', 'phone'):
                        try:
                            if ident == 'folder':
                                message = self.export_to_folder()
                                if message:
                                    status_message, status_until = message, pygame.time.get_ticks() + 4000
                            else:
                                self.show_busy(fonts, width, height, tr("Préparation du PDF..."))
                                url = self.export_to_phone()
                                modal = {'kind': 'qr', 'url': url, 'qr': qr_surface(url, int(min(width, height) * 0.5)),
                                         'choices': [('close', '')], 'sel': 0}
                        except Exception as e:    # pylint: disable=broad-except
                            print("[ERREUR EXPORT STATISTIQUES] :", repr(e))
                            status_message = tr("Export impossible : {0}", e)
                            status_until = pygame.time.get_ticks() + 4000
                elif ident == 'back':
                    return "BACK"
                elif ident == 'reset':
                    day = self.days[self.day_index]
                    message = (tr("Remettre la session du jour à zéro ?") if day is None
                               else tr("Effacer les statistiques du {0} ?", day_label(day)))
                    modal = {'kind': 'reset', 'message': message, 'choices': [('no', tr("NON")), ('yes', tr("OUI"))],
                             'sel': 0}
                elif ident == 'export':
                    modal = {'kind': 'export', 'message': tr("Exporter les statistiques en PDF"),
                             'choices': [('folder', tr("Dans un dossier")), ('phone', tr("Sur le téléphone")),
                                         ('cancel', tr("Annuler"))], 'sel': 0}
                elif ident in ('older', 'newer'):
                    self.day_index += 1 if ident == 'older' else -1
                    self.day_index = max(0, min(self.day_index, len(self.days) - 1))
                    self.load_day()
                elif ident in ('up', 'down'):
                    step = -1 if ident == 'up' else 1
                    self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset + step * scroll_step))

            clock.tick(30)



# --- ÉCRAN 1.5 : SÉLECTION DE LA CATÉGORIE ---
class CategorySelectionScreen:
    def __init__(self, screen, current_player, rpi=None):
        self.screen = screen
        self.current_player = current_player
        self.rpi = rpi
        self.selected_index = 0
        self.categories = [
            "Statistiques",
            "Succès de progression",
            "Combinaisons et figures",
            "Scores spécifiques",
            "Cricket / Mickey",
            "Ho-One",
            "Routine",
            "Doubles",
            "Triples"
        ]
        all_data = load_player_data()
        player_info = {}
        for k, v in all_data.items():
            if k.strip().lower() == self.current_player.strip().lower():
                player_info = v
                break
        self.unlocked_trophies_list = player_info.get("trophies", [])

    def get_trophy_counts_for_category(self, category_name):
        if category_name == "Statistiques":
            return None, None

        total_in_cat = 0
        unlocked_in_cat = 0

        for trophy in ALL_TROPHIES:
            if trophy.get("category") == category_name:
                total_in_cat += 1
                if trophy["id"] in self.unlocked_trophies_list:
                    unlocked_in_cat += 1

        return unlocked_in_cat, total_in_cat

    def run(self):
        clock = pygame.time.Clock()
        width, height = self.screen.get_size()
        scale = ui_scale(self.screen)

        try:
            title_font = cfonts.font(int(40 * scale), bold=True)
            text_font = cfonts.font(int(26 * scale), bold=True)
            footer_font = cfonts.font(int(20 * scale))
        except Exception:
            title_font = pygame.font.Font(None, 40)
            text_font = pygame.font.Font(None, 26)
            footer_font = pygame.font.Font(None, 20)

        total_cats = len(self.categories)
        running = True

        while running:
            self.screen.fill((20, 24, 33))

            title_text = shrink(title_font.render(tr("{player} - CHOISIR UNE CATEGORIE", player=self.current_player), True, (255, 255, 255)), width - int(40 * scale))
            title_rect = title_text.get_rect(center=(width // 2, int(50 * scale)))
            self.screen.blit(title_text, title_rect)

            start_y = int(95 * scale)
            button_width = int(650 * scale)
            button_height = int(min(48 * scale, (height - start_y - int(110 * scale)) / total_cats - 10 * scale))
            button_x = (width - button_width) // 2
            zones = {}

            for idx, cat_name in enumerate(self.categories):
                by = start_y + idx * (button_height + int(10 * scale))
                b_rect = pygame.Rect(button_x, by, button_width, button_height)

                is_highlighted = (idx == self.selected_index)
                bg_color = (55, 70, 105) if is_highlighted else (35, 42, 58)
                border_color = (100, 150, 255) if is_highlighted else (60, 72, 98)
                text_color = (255, 255, 255) if is_highlighted else (200, 205, 215)
                border_width = int(3 * scale) if is_highlighted else int(2 * scale)

                cshapes.rect(self.screen, bg_color, b_rect, border_radius=int(8 * scale))
                cshapes.rect(self.screen, border_color, b_rect, border_width, border_radius=int(8 * scale))

                unlocked, total = self.get_trophy_counts_for_category(cat_name)
                if cat_name == "Statistiques":
                    display_text = tr("Statistiques Générales & Par Jeu")
                else:
                    display_text = f"{tr(cat_name)}  -  ({unlocked}/{total})"

                text_surface = text_font.render(display_text, True, text_color)
                text_rect = text_surface.get_rect(center=b_rect.center)
                self.screen.blit(text_surface, text_rect)
                zones[idx] = b_rect

            back_rect = draw_button(self.screen, (int(30 * scale), height - int(62 * scale), int(180 * scale), int(44 * scale)),
                                    tr("Retour"), footer_font)
            footer_text = footer_font.render(tr("HAUT / BAS (S20/S3) pour naviguer | ENTRÉE (Bull) ou toucher pour valider | ÉCHAP pour retour"), True, (150, 150, 150))
            room = pygame.Rect(back_rect.right + int(20 * scale), back_rect.y, width - back_rect.right - int(50 * scale), back_rect.height)
            footer_rect = fit_text(footer_text, room)
            if footer_rect is None:
                footer_rect = fit_text(footer_text, pygame.Rect(int(30 * scale), back_rect.y - back_rect.height - int(8 * scale),
                                                                width - int(60 * scale), back_rect.height), smallest=0.3)
            if footer_rect is not None:
                self.screen.blit(pygame.transform.smoothscale(footer_text, footer_rect.size), footer_rect)

            pygame.display.flip()

            navigation = 0
            action_pressed = None
            back_pressed = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "QUIT", None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        back_pressed = True
                    elif event.key in (pygame.K_DOWN, pygame.K_RIGHT):
                        navigation = 1
                    elif event.key in (pygame.K_UP, pygame.K_LEFT):
                        navigation = -1
                    elif event.key == pygame.K_RETURN:
                        action_pressed = "SELECT"

            if self.rpi and hasattr(self.rpi, "listen_inputs"):
                try:
                    inp = self.rpi.listen_inputs()
                    position = click_of(inp)
                    if position is not None:
                        if back_rect.collidepoint(position):
                            back_pressed = True
                        for idx, rect in zones.items():
                            if rect.collidepoint(position):
                                self.selected_index = idx
                                action_pressed = "SELECT"
                    elif inp:
                        key_str = str(inp).strip()
                        if key_str in UP_KEYS + LEFT_KEYS:
                            navigation = -1
                        elif key_str in DOWN_KEYS + RIGHT_KEYS:
                            navigation = 1
                        elif key_str in ENTER_KEYS:
                            action_pressed = "SELECT"
                        elif key_str in ESCAPE_KEYS:
                            back_pressed = True
                except Exception as e:
                    print("[ERREUR LISTEN_INPUTS] :", e)

            if navigation != 0:
                self.selected_index = (self.selected_index + navigation) % total_cats

            if back_pressed:
                return "BACK", None

            if action_pressed == "SELECT":
                chosen_cat = self.categories[self.selected_index]
                return "SELECT", chosen_cat

            clock.tick(30)

        return "QUIT", None


# --- ÉCRAN 1.6 : AFFICHAGE DES TROPHÉES ---
class TrophiesScreen:
    def __init__(self, screen, current_player, category, rpi=None):
        self.screen = screen
        self.current_player = current_player
        self.category = category
        self.rpi = rpi

        all_data = load_player_data()
        player_info = {}
        for k, v in all_data.items():
            if k.strip().lower() == self.current_player.strip().lower():
                player_info = v
                break
        self.unlocked_trophies = player_info.get("trophies", [])

        self.filtered_trophies = [t for t in ALL_TROPHIES if t["category"] == self.category]
        if self.category.lower() == "ho-one":
            self.items_per_page = 21
        else:
            self.items_per_page = 20
        self.current_page = 0
        self.total_pages = max(1, (len(self.filtered_trophies) + self.items_per_page - 1) // self.items_per_page)

    def run(self):
        clock = pygame.time.Clock()
        width, height = self.screen.get_size()
        scale = ui_scale(self.screen)

        try:
            title_font = cfonts.font(int(35 * scale), bold=True)
            text_font = cfonts.font(int(20 * scale), bold=True)
            small_font = cfonts.font(int(15 * scale))
            footer_font = cfonts.font(int(19 * scale))
        except Exception:
            title_font = pygame.font.Font(None, 35)
            text_font = pygame.font.Font(None, 20)
            small_font = pygame.font.Font(None, 15)
            footer_font = pygame.font.Font(None, 19)

        running = True
        back_rect = previous_rect = next_rect = None
        while running:
            try:
                self.screen.fill((20, 24, 33))

                title_text = shrink(title_font.render(f"{self.current_player} - {tr(self.category).upper()}", True, (255, 255, 255)), width - int(40 * scale))
                title_rect = title_text.get_rect(center=(width // 2, int(45 * scale)))
                self.screen.blit(title_text, title_rect)

                start_idx = self.current_page * self.items_per_page
                end_idx = start_idx + self.items_per_page
                current_trophies = self.filtered_trophies[start_idx:end_idx]

                left_margin = int(25 * scale)
                column_gap = int(12 * scale)
                col_width = (width - (left_margin * 2) - (column_gap * 4)) // 5
                start_y = int(90 * scale)
                rows = max(1, (self.items_per_page + 4) // 5)
                row_height = int(min(130 * scale, (height - start_y - int(90 * scale)) / rows))
                box_height = int(row_height * 0.86)

                for i, trophy in enumerate(current_trophies):
                    col = i % 5
                    row = i // 5
                    x = left_margin + col * (col_width + column_gap)
                    y = start_y + row * row_height

                    box_rect = pygame.Rect(x, y, col_width, box_height)
                    is_unlocked = trophy["id"] in self.unlocked_trophies

                    box_bg = (35, 42, 58) if is_unlocked else (25, 28, 35)
                    box_border = (60, 72, 98) if is_unlocked else (40, 45, 55)

                    cshapes.rect(self.screen, box_bg, box_rect, border_radius=int(6 * scale))
                    cshapes.rect(self.screen, box_border, box_rect, int(2 * scale), border_radius=int(6 * scale))

                    self.screen.set_clip(box_rect)

                    img_width = int(36 * scale)
                    img_height = int(51 * scale)
                    img_x = x + int(10 * scale)
                    img_y = y + (box_height - img_height) // 2

                    img_name = trophy["img"] if "." in trophy["img"] else trophy["img"] + ".png"
                    img_path = os.path.join(BASE_DIR, "images_trophees", img_name)
                    has_image = False
                    if os.path.exists(img_path):
                        try:
                            trophy_img = pygame.image.load(img_path).convert_alpha()
                            trophy_img = pygame.transform.smoothscale(trophy_img, (img_width, img_height))
                            if not is_unlocked:
                                trophy_img.fill((80, 80, 80, 0), special_flags=pygame.BLEND_RGBA_MULT)
                            self.screen.blit(trophy_img, (img_x, img_y))
                            has_image = True
                        except Exception:
                            pass

                    if not has_image:
                        pygame.draw.rect(self.screen, (80, 80, 80), (img_x, img_y, img_width, img_height))

                    text_x = img_x + img_width + int(10 * scale)
                    text_color = (240, 240, 240) if is_unlocked else (100, 110, 120)
                    desc_color = (170, 180, 200) if is_unlocked else (80, 85, 95)

                    name_surface = text_font.render(trophy_text(trophy["name"]), True, text_color)
                    text_width = x + col_width - text_x - int(6 * scale)
                    if name_surface.get_width() > text_width:
                        name_surface = pygame.transform.smoothscale(name_surface, (max(1, text_width), name_surface.get_height()))
                    lines = wrap_text(small_font, trophy_text(trophy["desc"]), text_width)
                    block = name_surface.get_height() + int(4 * scale) + len(lines) * small_font.get_linesize()
                    line_y = y + max(int(4 * scale), (box_height - block) // 2)
                    self.screen.blit(name_surface, (text_x, line_y))
                    line_y += name_surface.get_height() + int(4 * scale)
                    for line in lines:
                        self.screen.blit(small_font.render(line, True, desc_color), (text_x, line_y))
                        line_y += small_font.get_linesize()
                    self.screen.set_clip(None)

                button_h = int(44 * scale)
                button_y = height - int(62 * scale)
                back_rect = draw_button(self.screen, (int(30 * scale), button_y, int(180 * scale), button_h), tr("Retour"), footer_font)
                previous_rect = next_rect = None
                if self.total_pages > 1:
                    page_info = tr("Page {0} / {1} (GAUCHE / DROITE ou S11 / S6)", self.current_page + 1, self.total_pages)
                    page_surf = footer_font.render(page_info, True, (200, 200, 100))
                    button_w = int(150 * scale)
                    side = button_w + int(20 * scale)
                    room = pygame.Rect(back_rect.right + int(20 * scale) + side, button_y,
                                       width - int(30 * scale) - side - (back_rect.right + int(20 * scale) + side), button_h)
                    page_rect = fit_text(page_surf, room, smallest=0.2) or pygame.Rect(room.centerx, room.centery, 1, 1)
                    self.screen.blit(pygame.transform.smoothscale(page_surf, page_rect.size), page_rect)
                    if self.current_page > 0:
                        previous_rect = draw_button(self.screen, (page_rect.x - button_w - int(20 * scale), button_y, button_w, button_h),
                                                    tr("< Page"), footer_font)
                    if self.current_page < self.total_pages - 1:
                        next_rect = draw_button(self.screen, (page_rect.right + int(20 * scale), button_y, button_w, button_h),
                                                tr("Page >"), footer_font)
                else:
                    footer_surface = footer_font.render(tr("ÉCHAP (ou bouton retour) pour retourner aux catégories"), True, (150, 150, 150))
                    room = pygame.Rect(back_rect.right + int(20 * scale), button_y, width - back_rect.right - int(50 * scale), button_h)
                    footer_rect = fit_text(footer_surface, room, smallest=0.3)
                    if footer_rect is not None:
                        self.screen.blit(pygame.transform.smoothscale(footer_surface, footer_rect.size), footer_rect)

                pygame.display.flip()

            except Exception as e:
                print("[ERREUR DESSIN TROPHÉES] :", e)

            page_change = 0
            back_pressed = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "BACK"
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        back_pressed = True
                    elif event.key == pygame.K_RIGHT:
                        page_change = 1
                    elif event.key == pygame.K_LEFT:
                        page_change = -1

            if self.rpi and hasattr(self.rpi, "listen_inputs"):
                try:
                    inp = self.rpi.listen_inputs()
                    position = click_of(inp)
                    if position is not None:
                        if back_rect is not None and back_rect.collidepoint(position):
                            back_pressed = True
                        elif previous_rect is not None and previous_rect.collidepoint(position):
                            page_change = -1
                        elif next_rect is not None and next_rect.collidepoint(position):
                            page_change = 1
                    elif inp:
                        key_str = str(inp).strip()
                        if key_str in RIGHT_KEYS + DOWN_KEYS:
                            page_change = 1
                        elif key_str in LEFT_KEYS + UP_KEYS:
                            page_change = -1
                        elif key_str in ESCAPE_KEYS:
                            back_pressed = True
                except Exception as e:
                    print("[ERREUR LISTEN_INPUTS] :", e)

            if page_change != 0:
                new_page = self.current_page + page_change
                if 0 <= new_page < self.total_pages:
                    self.current_page = new_page

            if back_pressed:
                return "BACK"

            clock.tick(30)

        return "BACK"


# --- ÉCRAN 2 : AFFICHAGE DES STATISTIQUES ---
def shrink(surface, max_width, max_height=None):
    '''
    A text rendered no wider than max_width (nor higher than max_height) : smaller as a whole,
    not squeezed (a wide font went over its neighbours)
    '''
    factor = min(1.0, max(1, max_width) / max(1, surface.get_width()))
    if max_height is not None:
        factor = min(factor, max(1, max_height) / max(1, surface.get_height()))
    if factor >= 1.0:
        return surface
    return pygame.transform.smoothscale(surface, (max(1, int(surface.get_width() * factor)), max(1, int(surface.get_height() * factor))))


def fit_text(surface, room, smallest=0.6):
    '''
    Where a text rendered goes in a room : centred, smaller as a whole if it does not hold (not
    under smallest of its size : None, too small to be read there)
    '''
    if room.width <= 0 or room.height <= 0:
        return None
    factor = min(1.0, room.width / max(1, surface.get_width()), room.height / max(1, surface.get_height()))
    if factor < smallest:
        return None
    rect = pygame.Rect(0, 0, max(1, int(surface.get_width() * factor)), max(1, int(surface.get_height() * factor)))
    rect.center = room.center
    return rect


class StatisticsScreen:
    def __init__(self, screen, current_player, rpi=None):
        self.screen = screen
        self.current_player = current_player
        self.rpi = rpi

        all_data = load_player_data()
        self.global_data = all_data.get("_global_stats", {})
        player_info = {}
        for k, v in all_data.items():
            if k.strip().lower() == self.current_player.strip().lower():
                player_info = v
                break
        self.stats = player_info.get("stats", {})
        self.scroll_offset = 0
        self.max_scroll = 0
        # Tout / À la borne / En ligne : the games of the journal shown (include/cjournal.py)
        self.place_index = 0

    def game_rows(self, place, cards, sorted_games):
        """
        The boxes of the games for this place : {title, old (key of players_data or None), figures (journal or
        None)}. Tout : the games of the old statistics and those of the journal ; À la borne, En ligne : those of
        the journal played there
        """
        journal_games = cards[place]["games"]
        rows, seen = [], set()
        if place is None:
            for game in sorted_games:
                key = cjournal.game_key(game)
                figures = next((f for g, f in journal_games.items() if cjournal.game_key(g) == key), None)
                rows.append({"title": game.upper(), "old": game, "figures": figures})
                seen.add(key)
        for game in sorted(journal_games, key=str.lower):
            if cjournal.game_key(game) in seen:
                continue
            rows.append({"title": game.replace("_", "-").upper(), "old": None, "figures": journal_games[game]})
        return rows

    @staticmethod
    def old_games(stats, total):
        """
        The games of before the journal : those counted since the beginning (stats : the player in players_data)
        less those of the journal (total : cjournal.card), as {games, won, lost}. None : none
        """
        def count(key, new):
            try:
                return max(0, int(stats.get(key, 0) or 0) - new)
            except (TypeError, ValueError):
                return 0
        # (a tied game is counted as lost in the statistics of always)
        old = {"games": count("total_parties_jouees", total["games"]), "won": count("wins", total["won"]),
               "lost": count("losses", total["lost"] + total["tied"])}
        return old if old["games"] else None

    def run(self):
        clock = pygame.time.Clock()
        width, height = self.screen.get_size()
        scale = ui_scale(self.screen)

        all_players_data = load_player_data()
        global_stats_dict = all_players_data.get("_global_stats", {})
        total_machine_parties = global_stats_dict.get('total_machine_parties', 0)

        player_trophies_list = []
        for k, v in all_players_data.items():
            if k != "_global_stats" and k.strip().lower() == self.current_player.strip().lower():
                player_trophies_list = v.get("trophies", [])
                if "stats" in v:
                    self.stats = v.get("stats", self.stats)
                break

        unlocked_count = len(player_trophies_list)
        total_trophies_count = len(ALL_TROPHIES)

        if self.current_player and self.current_player not in all_players_data:
            all_players_data[self.current_player] = {"stats": self.stats}

        total_parties = self.stats.get('total_parties_jouees', 0)
        total_flechettes = self.stats.get('total_darts', self.stats.get('total_flechettes', 0))

        wins = self.stats.get('wins', 0)
        losses = self.stats.get('losses', 0)

        simple_bulls = self.stats.get('sbulls_count', self.stats.get('simple_bulls_count', 0))
        double_bulls = self.stats.get('dbulls_count', self.stats.get('total_double_bulls', 0))
        total_bulls = simple_bulls + double_bulls

        doubles = self.stats.get('doubles_count', self.stats.get('total_doubles', 0))
        triples = self.stats.get('triples_count', self.stats.get('total_triples', 0))
        simples = self.stats.get('singles_count', 0)
        misses = self.stats.get('misses_count', self.stats.get('total_misses', 0))

        p_win = (wins / total_parties * 100) if total_parties > 0 else 0
        p_loss = (losses / total_parties * 100) if total_parties > 0 else 0

        p_misses = (misses / total_flechettes * 100) if total_flechettes > 0 else 0
        p_simple_bulls = (simple_bulls / total_flechettes * 100) if total_flechettes > 0 else 0
        p_double_bulls = (double_bulls / total_flechettes * 100) if total_flechettes > 0 else 0
        p_bulls = (total_bulls / total_flechettes * 100) if total_flechettes > 0 else 0

        p_simples = (simples / total_flechettes * 100) if total_flechettes > 0 else 0
        p_doubles = (doubles / total_flechettes * 100) if total_flechettes > 0 else 0
        p_triples = (triples / total_flechettes * 100) if total_flechettes > 0 else 0

        def fmt_pct(val):
            return f"{val:.1f}".replace('.', ',')

        global_stats = [
            ("FLÉCHETTES", f"{total_flechettes}", ""),
            ("PARTIES", f"{total_parties}", f"/{total_machine_parties}" if total_machine_parties > 0 else ""),
            ("Victoires", f"{wins}", f"({fmt_pct(p_win)}%)" if total_parties > 0 else ""),
            ("Défaites", f"{losses}", f"({fmt_pct(p_loss)}%)" if total_parties > 0 else ""),
            ("Simples", f"{simples}", f"({fmt_pct(p_simples)}%)" if total_flechettes > 0 else ""),
            ("Doubles", f"{doubles}", f"({fmt_pct(p_doubles)}%)" if total_flechettes > 0 else ""),
            ("Triples", f"{triples}", f"({fmt_pct(p_triples)}%)" if total_flechettes > 0 else ""),
            ("MISS", f"{misses}", f"({fmt_pct(p_misses)}%)" if total_flechettes > 0 else ""),
            ("Bulls", f"{total_bulls}", f"({fmt_pct(p_bulls)}%)" if total_flechettes > 0 else ""),
            ("Simple Bull", f"{simple_bulls}", f"({fmt_pct(p_simple_bulls)}%)" if total_flechettes > 0 else ""),
            ("Double Bull", f"{double_bulls}", f"({fmt_pct(p_double_bulls)}%)" if total_flechettes > 0 else ""),
            ("", "", "")
        ]

        game_keys = set()
        for key in self.stats.keys():
            if key.startswith("parties_jouees_"):
                game_keys.add(key.replace("parties_jouees_", ""))
            elif key.startswith("victoire_"):
                game_keys.add(key.replace("victoire_", ""))
            elif key.startswith("defaite_"):
                game_keys.add(key.replace("defaite_", ""))

        player_summaries = []
        for p_name, p_content in all_players_data.items():
            if p_name == "_global_stats":
                continue
            p_st = p_content.get("stats", p_content)
            p_games = p_st.get('total_parties_jouees', 0)
            p_w = p_st.get('wins', sum(p_st.get(f"victoire_{g}", 0) for g in game_keys))
            p_l = p_st.get('losses', sum(p_st.get(f"defaite_{g}", 0) for g in game_keys))
            player_summaries.append((p_name, p_games, p_w, p_l))

        top_games = sorted(player_summaries, key=lambda x: x[1], reverse=True)[:5]
        top_wins = sorted(player_summaries, key=lambda x: x[2], reverse=True)[:5]
        top_losses = sorted(player_summaries, key=lambda x: x[3], reverse=True)[:5]

        top_played_games = []
        global_game_counts = {}

        for k, v in global_stats_dict.items():
            if k.startswith("parties_reelles_"):
                g_key = k.replace("parties_reelles_", "")
                global_game_counts[g_key] = v

        if not global_game_counts:
            for p_name, p_content in all_players_data.items():
                if p_name == "_global_stats":
                    continue
                p_st = p_content.get("stats", p_content)
                for k, v in p_st.items():
                    if k.startswith("parties_jouees_"):
                        g_key = k.replace("parties_jouees_", "")
                        global_game_counts[g_key] = global_game_counts.get(g_key, 0) + v

        sorted_global_games = sorted(global_game_counts.items(), key=lambda x: x[1], reverse=True)
        for g_name, g_val in sorted_global_games[:5]:
            formatted_name = g_name.lower().capitalize()
            if len(formatted_name) > 10:
                formatted_name = formatted_name[:9] + "."
            top_played_games.append((formatted_name, g_val))

        best_player_by_game = {}
        for game in game_keys:
            best_player_name = "-"
            max_vic = -1
            for p_name, p_content in all_players_data.items():
                if p_name == "_global_stats":
                    continue
                p_st = p_content.get("stats", p_content)
                p_vics_game = p_st.get(f"victoire_{game}", 0)
                if p_vics_game > max_vic:
                    max_vic = p_vics_game
                    best_player_name = p_name
            best_player_by_game[game] = best_player_name

        sorted_games = sorted(list(game_keys))

        title_font = cfonts.font(int(34 * scale))
        small_title_font = cfonts.font(int(20 * scale))
        label_font = cfonts.font(int(20 * scale))
        value_font = cfonts.font(int(34 * scale))
        pct_font = cfonts.font(int(18 * scale))
        panel_title_font = cfonts.font(int(24 * scale))
        rank_font = cfonts.font(int(18 * scale))
        game_title_font = cfonts.font(int(24 * scale))
        game_font = cfonts.font(int(19 * scale))
        button_font = cfonts.font(int(19 * scale))

        def blit_parts(parts, x, y, font, max_x=None):
            surfaces = [font.render(text, True, color) for text, color in parts]
            total = sum(surface.get_width() for surface in surfaces)
            factor = 1.0 if max_x is None or total <= max_x - x else max(0.1, (max_x - x) / max(1, total))
            for surface in surfaces:
                if factor < 1.0:
                    surface = pygame.transform.smoothscale(surface, (max(1, int(surface.get_width() * factor)),
                                                                     max(1, int(surface.get_height() * factor))))
                self.screen.blit(surface, (x, y))
                x += surface.get_width()
            return x

        back_rect = up_rect = down_rect = None
        scroll_step = int(60 * scale)
        places = [(None, "Tout"), ("borne", "À la borne"), ("online", "En ligne")]
        cards = {place: cjournal.card(self.current_player, place) for place, _ in places}
        rows_of = {place: self.game_rows(place, cards, sorted_games) for place, _ in places}
        # The player linked to an account of RaspyHub (include/craspyhub.py) : his card of all the
        # bornes, his level and his place among all the players, read when chosen
        hub_account = None
        try:
            if craspyhub.linked():
                hub_account = craspyhub.account_of(self.current_player)
        except (OSError, ValueError):
            hub_account = None
        hub = {"state": None, "card": None}
        if hub_account:
            places.append(("raspyhub", "RaspyHub"))
            cards["raspyhub"] = {"total": cjournal.empty(), "games": {}}
            rows_of["raspyhub"] = []

        def hub_fetch():
            try:
                found = craspyhub.card(hub_account["uid"])
            except Exception as error:    # pylint: disable=broad-except
                if LOGS is not None:
                    LOGS.error(f"RaspyHub : card of {self.current_player} not read ({error!r})")
                found = None
            hub["card"] = found
            hub["state"] = "ok" if found else "error"

        def hub_tiles(top):
            """ Niveau, Place, 30 derniers jours, Parties (the card has standing) : the bottom of the tiles """
            card = hub["card"] or {}
            standing = card.get("standing")
            if not isinstance(standing, dict):
                return top
            tiles = []
            # Rating (1 to 18) and its category (C... SA), from the 30 last games of each family
            # against an opponent : else where the player is (rating_games)
            rating = standing.get("rating")
            if isinstance(rating, dict) and rating.get("value") is not None:
                tiles.append((tr("Rating"), f"{rating['value']:.1f}".replace(".", ",") + " / 18",
                              tr("Catégorie {0}", rating.get("flight") or "—"), (255, 120, 200)))
            else:
                progress = standing.get("rating_games") or {}
                least = progress.get("min", 10)
                tiles.append((tr("Rating"), "—",
                              tr("Plus d'une fléchette sur cinq saisie à la main") if progress.get("typed") else
                              tr("{0}/{1} parties de 01, {2}/{1} de Cricket", min(progress.get("x01") or 0, least), least,
                                 min(progress.get("cricket") or 0, least)), (210, 210, 210)))
            level = standing.get("level")
            if isinstance(level, dict) and level.get("value") is not None:
                number = {"noob": 1, "beginner": 2, "intermediate": 3, "pro": 4, "expert": 5}.get(level.get("key"))
                tiles.append((tr("Niveau RaspyDarts"), f"{level['value']:.1f}".replace(".", ",") + " / 5",
                               tr(f"robot-level-{number}") if number else tr("Sous le Robot Noob"), (0, 220, 255)))
            else:
                tiles.append((tr("Niveau RaspyDarts"), "—", tr("30 fléchettes au moins"), (210, 210, 210)))
            # (the words of compte.raspyhub.fr : the same figures, the same names)
            names = {"avg3": tr("Moyenne 3 fléchettes · jeux 01"), "mpr": tr("MPR · Cricket"), "win": tr("Victoires")}
            ranked = [position for position in standing.get("positions") or []
                      if isinstance(position, dict) and position.get("rank") and position.get("crit") in names]
            if ranked:
                position = ranked[0]
                better = position.get("better_than")
                tiles.append((tr("Place"), f"{position['rank']} / {position.get('total')}",
                              tr("{0} · meilleur que {1} %", names[position["crit"]], better) if better is not None
                              else names[position["crit"]], (255, 200, 50)))
            else:
                tiles.append((tr("Place"), "—", tr("Pas encore classé"), (210, 210, 210)))
            trend = standing.get("trend") or {}
            for crit, label in (("avg3", names["avg3"]), ("mpr", names["mpr"])):
                if trend.get(crit) is not None:
                    value = trend[crit]
                    tiles.append((tr("30 derniers jours"), f"{value:+.2f}".replace(".", ","), label,
                                  (0, 220, 120) if value >= 0 else (255, 160, 40)))
                    break
            else:
                tiles.append((tr("30 derniers jours"), "—", tr("Pas assez de fléchettes"), (210, 210, 210)))
            total = card.get("total") or {}
            tiles.append((tr("Parties"), str(total.get("games", 0)), tr("Victoires : {0}", total.get("won", 0)), (0, 220, 120)))
            # Ordre du mérite : only for a player who has played a tournament already
            merit = standing.get("merit")
            if isinstance(merit, dict):
                tiles.append((tr("Ordre du mérite"), f"{merit['rank']} / {merit.get('total')}" if merit.get("rank") else "—",
                              tr("{0} points · {1} tournois", merit.get("points", 0), merit.get("tournaments", 0)), (255, 200, 50)))
            # (on one line ; the screen upright : 3 a line)
            per_line = len(tiles) if width >= height else 3
            tile_w = (width - 2 * margin - (per_line - 1) * gap) // per_line
            tile_h = int(96 * scale)
            for index, (label, value, sub, colour) in enumerate(tiles):
                box = pygame.Rect(margin + index % per_line * (tile_w + gap), top + index // per_line * (tile_h + gap), tile_w, tile_h)
                cshapes.rect(self.screen, (30, 35, 45), box, border_radius=8)
                cshapes.rect(self.screen, (60, 70, 90), box, 1, border_radius=8)
                self.screen.blit(shrink(label_font.render(label, True, (180, 180, 180)), tile_w - int(20 * scale)),
                                 (box.x + int(10 * scale), box.y + int(6 * scale)))
                value_surf = shrink(value_font.render(value, True, colour), tile_w // 2)
                self.screen.blit(value_surf, (box.x + int(10 * scale), box.bottom - value_surf.get_height() - int(6 * scale)))
                sub_surf = shrink(pct_font.render(sub, True, (160, 170, 190)), tile_w - value_surf.get_width() - int(30 * scale))
                self.screen.blit(sub_surf, (box.right - sub_surf.get_width() - int(10 * scale),
                                            box.bottom - sub_surf.get_height() - int(10 * scale)))
            return top + -(-len(tiles) // per_line) * (tile_h + gap)
        place_rects = []
        running = True
        while running:
            self.screen.fill((20, 24, 33))
            margin = int(30 * scale)
            gap = int(12 * scale)

            title_surf = title_font.render(tr("STATISTIQUES DE : {player}", player=self.current_player.upper()), True, (255, 255, 255))
            sub_surf = small_title_font.render("  " + tr("(Trophées : {0}/{1})", unlocked_count, total_trophies_count), True, (180, 190, 210))
            room = width - 2 * margin
            if title_surf.get_width() + sub_surf.get_width() > room:
                share = room / (title_surf.get_width() + sub_surf.get_width())
                title_surf = shrink(title_surf, int(title_surf.get_width() * share))
                sub_surf = shrink(sub_surf, int(sub_surf.get_width() * share))
            self.screen.blit(title_surf, (margin, int(12 * scale)))
            self.screen.blit(sub_surf, (margin + title_surf.get_width(),
                                        int(12 * scale) + (title_surf.get_height() - sub_surf.get_height()) // 2))

            top_y = int(12 * scale) + title_surf.get_height() + gap
            top_h = int(height * 0.40)
            grid_w = int((width - 2 * margin) * 0.56)
            g_cols, g_rows = 4, 3
            g_box_w = (grid_w - (g_cols - 1) * gap) // g_cols
            g_box_h = (top_h - (g_rows - 1) * gap) // g_rows
            for idx, item in enumerate(global_stats):
                label, main_val, pct_val = (list(item) + ['', '', ''])[:3]
                if not label:
                    continue
                bx = margin + (idx % g_cols) * (g_box_w + gap)
                by = top_y + (idx // g_cols) * (g_box_h + gap)
                cshapes.rect(self.screen, (30, 35, 45), (bx, by, g_box_w, g_box_h), border_radius=8)
                cshapes.rect(self.screen, (60, 70, 90), (bx, by, g_box_w, g_box_h), 1, border_radius=8)
                lbl_surf = shrink(label_font.render(tr(label), True, (180, 180, 180)), g_box_w - int(20 * scale))
                self.screen.blit(lbl_surf, (bx + int(10 * scale), by + int(8 * scale)))
                val_surf = value_font.render(str(main_val), True, (0, 220, 120))
                val_x = bx + g_box_w - val_surf.get_width() - int(10 * scale)
                val_y = by + g_box_h - val_surf.get_height() - int(6 * scale)
                self.screen.blit(val_surf, (val_x, val_y))
                if pct_val:
                    pct_surf = pct_font.render(pct_val, True, (140, 180, 160))
                    self.screen.blit(pct_surf, (val_x - pct_surf.get_width() - int(8 * scale),
                                                val_y + val_surf.get_height() - pct_surf.get_height() - int(4 * scale)))

            panel_x = margin + grid_w + int(20 * scale)
            panel_w = width - margin - panel_x
            border_color = (70, 90, 120)
            cshapes.rect(self.screen, (25, 30, 40), (panel_x, top_y, panel_w, top_h), border_radius=8)
            cshapes.rect(self.screen, border_color, (panel_x, top_y, panel_w, top_h), 1, border_radius=8)
            panel_title = shrink(panel_title_font.render(tr("CLASSEMENTS"), True, (255, 200, 50)), panel_w - int(12 * scale))
            self.screen.blit(panel_title, (panel_x + (panel_w - panel_title.get_width()) // 2, top_y + int(6 * scale)))
            columns_y = top_y + panel_title.get_height() + int(12 * scale)
            col_w = panel_w // 4
            podium_colors = [
                (255, 215, 0),    # 1er : Or
                (200, 200, 200),  # 2e  : Argent
                (205, 127, 50),   # 3e  : Bronze
                (0, 220, 255),    # 4e  : Cyan
                (140, 195, 245),  # 5e  : Bleu acier
            ]

            def draw_mini_top(title, data_list, val_idx, col_index):
                c_x = panel_x + col_index * col_w
                pygame.draw.rect(self.screen, (32, 38, 50), (c_x, columns_y, col_w, top_y + top_h - columns_y))
                pygame.draw.rect(self.screen, border_color, (c_x, columns_y, col_w, top_y + top_h - columns_y), 1)
                t_surf = shrink(rank_font.render(tr(title), True, (200, 200, 220)), col_w - int(8 * scale))
                self.screen.blit(t_surf, (c_x + (col_w - t_surf.get_width()) // 2, columns_y + int(6 * scale)))
                line_y = columns_y + t_surf.get_height() + int(10 * scale)
                pygame.draw.line(self.screen, border_color, (c_x + 4, line_y), (c_x + col_w - 4, line_y), 1)
                step = (top_y + top_h - line_y - int(8 * scale)) / 5
                for i, row_data in enumerate(data_list[:5]):
                    item_surf = rank_font.render(f"{i + 1}. {row_data[0]} ({row_data[val_idx]})", True,
                                                 podium_colors[i] if i < len(podium_colors) else (150, 220, 255))
                    item_surf = shrink(item_surf, col_w - int(12 * scale), max_height=max(1, int(step - int(2 * scale))))
                    self.screen.blit(item_surf, (c_x + int(6 * scale), int(line_y + int(5 * scale) + step * i)))

            draw_mini_top("+ de Parties", top_games, 1, 0)
            draw_mini_top("+ de Victoires", top_wins, 2, 1)
            draw_mini_top("+ de Défaites", top_losses, 3, 2)
            draw_mini_top("Top jeux", top_played_games, 1, 3)

            buttons_h = int(46 * scale)
            buttons_y = height - buttons_h - int(14 * scale)
            # Tout / À la borne / En ligne, and the averages of the games chosen
            place, _ = places[self.place_index]
            if place == "raspyhub" and hub["state"] is None:
                hub["state"] = "loading"
                threading.Thread(target=hub_fetch, daemon=True).start()
            # (being read when this drawing starts : a card come during it is drawn at once after, not at
            # the next key)
            drawn_loading = place == "raspyhub" and hub["state"] == "loading"
            if place == "raspyhub" and hub["state"] == "ok" and not rows_of["raspyhub"] and hub["card"].get("games"):
                total = dict(hub["card"]["total"])
                total["since"] = str(total.get("since") or "")[:10] or None
                cards["raspyhub"] = {"total": total, "games": hub["card"]["games"]}
                rows_of["raspyhub"] = self.game_rows("raspyhub", cards, sorted_games)
            filter_y = top_y + top_h + int(14 * scale)
            filter_h = int(40 * scale)
            filter_w = int(190 * scale)
            place_rects = []
            for index, (_, label) in enumerate(places):
                place_rects.append(draw_button(self.screen, (margin + index * (filter_w + gap), filter_y, filter_w, filter_h),
                                               tr(label), button_font, chosen=index == self.place_index))
            total = cards[place]["total"]
            grey = (210, 210, 210)
            since = total.get("since")
            since = tr("Depuis le {0} : ", "/".join(reversed(since.split("-")))) if since else ""
            summary = [(since + tr("Parties : {0}", total["games"]) + "  •  " + tr("Victoires : "), grey), (str(total["won"]), (0, 220, 120)),
                       ("  •  " + tr("Défaites : {0}", total["lost"]), grey)]
            # Tout : the games of before the journal counted too, then on a second line the old ones and the new ones
            # (the averages, on the first line : those of the new ones, in their colour)
            old = self.old_games(self.stats, total) if place is None else None
            split = None
            if old is not None:
                summary = [(tr("Parties : {0}", old["games"] + total["games"]) + "  •  " + tr("Victoires : "), grey),
                           (str(old["won"] + total["won"]), (0, 220, 120)),
                           ("  •  " + tr("Défaites : {0}", old["lost"] + total["lost"]), grey)]
                split = [(tr("Anciennes : {0}", old["games"]), (255, 200, 50)),
                         (" (" + tr("Victoires : ") + f"{old['won']}, " + tr("Défaites : {0}", old["lost"]) + ")  •  ", grey),
                         ((since + str(total["games"])) if since else tr("Nouvelles : {0}", total["games"]), (0, 220, 255))]
                if total["games"]:
                    split.append((" (" + tr("Victoires : ") + f"{total['won']}, " + tr("Défaites : {0}", total["lost"]) + ")", grey))
            if total.get("avg3") is not None:
                summary += [("  •  " + tr("Moyenne 01 : "), grey), (f"{total['avg3']:.2f}".replace('.', ','), (0, 220, 255))]
            if total.get("mpr") is not None:
                summary += [("  •  " + tr("MPR : "), grey), (f"{total['mpr']:.2f}".replace('.', ','), (0, 220, 255))]
            if place == "raspyhub" and hub["state"] != "ok":
                summary = [(tr("Lecture de la fiche RaspyHub…") if hub["state"] == "loading"
                            else tr("RaspyHub injoignable pour l'instant"), grey)]
            elif place == "raspyhub":
                summary = [(tr("Toutes les bornes") + "  •  ", (0, 220, 255))] + summary
            summary_x = place_rects[-1].right + int(20 * scale)
            summary_y = filter_y + (filter_h - game_font.get_linesize()) // 2
            under = 0
            if split is not None and sum(game_font.size(text)[0] for text, _ in split) > (width - margin - summary_x) * 1.1:
                # No room beside the buttons (the one of RaspyHub there too) : on its own line under them
                blit_parts(split, margin, filter_y + filter_h + int(8 * scale), game_font, width - margin)
                under = game_font.get_linesize() + int(4 * scale)
            elif split is not None:
                blit_parts(split, summary_x, summary_y + game_font.get_linesize() // 2, game_font, width - margin)
                summary_y -= game_font.get_linesize() // 2
            blit_parts(summary, summary_x, summary_y, game_font, width - margin)

            area_top = filter_y + filter_h + int(12 * scale) + under
            if place == "raspyhub" and hub["state"] == "ok":
                area_top = hub_tiles(area_top)
            rows = rows_of[place]
            area = pygame.Rect(margin, area_top, width - 2 * margin, buttons_y - int(12 * scale) - area_top)
            cols = 3
            box_w = (area.width - (cols - 1) * gap) // cols
            box_h = int(game_title_font.get_linesize() + 2 * game_font.get_linesize() + int(22 * scale))
            total_rows = (len(rows) + cols - 1) // cols
            self.max_scroll = max(0, total_rows * (box_h + gap) - gap - area.height)
            self.scroll_offset = max(0, min(self.scroll_offset, self.max_scroll))
            self.screen.set_clip(area)
            if not rows:
                empty_surf = game_font.render(tr("Aucune partie ici pour l'instant"), True, (150, 150, 170))
                self.screen.blit(empty_surf, (area.x, area.y + int(10 * scale)))
            for index, row in enumerate(rows):
                game = row["old"]
                figures = row["figures"]
                box_x = area.x + (index % cols) * (box_w + gap)
                box_y = area.y + (index // cols) * (box_h + gap) - self.scroll_offset
                if box_y + box_h < area.y or box_y > area.bottom:
                    continue
                cshapes.rect(self.screen, (35, 40, 50), (box_x, box_y, box_w, box_h), border_radius=8)
                cshapes.rect(self.screen, (90, 100, 130), (box_x, box_y, box_w, box_h), 2, border_radius=8)
                text_x = box_x + int(12 * scale)
                line_y = box_y + int(8 * scale)
                self.screen.blit(shrink(game_title_font.render(row["title"], True, (255, 200, 50)), box_w - int(24 * scale)), (text_x, line_y))
                line_y += game_title_font.get_linesize()

                if place is None and game is not None:
                    # Tout : the games counted since the beginning (all the statistics of the borne)
                    p_jouees = self.stats.get(f"parties_jouees_{game}", 0)
                    victoires = self.stats.get(f"victoire_{game}", 0)
                    defaites = self.stats.get(f"defaite_{game}", 0)
                else:
                    p_jouees, victoires, defaites = figures["games"], figures["won"], figures["lost"]
                vic_color = (0, 220, 120) if victoires > defaites else ((255, 80, 80) if victoires < defaites else (210, 210, 210))
                blit_parts([(tr("Parties : {0}", p_jouees) + "  •  " + tr("Victoires : "), grey), (str(victoires), vic_color),
                            ("  •  " + tr("Défaites : {0}", defaites), grey)], text_x, line_y, game_font, box_x + box_w - int(12 * scale))
                line_y += game_font.get_linesize()

                parts = []
                if figures is not None and figures.get("avg3") is not None:
                    # Average of 3 darts and best volley, from the journal of the games
                    parts += [(tr("Moyenne : "), grey), (f"{figures['avg3']:.2f}".replace('.', ','), (0, 220, 255)), ("  •  ", grey),
                              (tr("Meilleure volée : "), grey), (str(figures["best_volley"]), (0, 220, 255)), ("  •  ", grey)]
                elif figures is not None and figures.get("mpr") is not None:
                    parts += [(tr("MPR : "), grey), (f"{figures['mpr']:.2f}".replace('.', ','), (0, 220, 255)), ("  •  ", grey)]
                elif figures is not None and figures.get("best_score") is not None:
                    parts += [(tr("Meilleur score : "), grey), (str(figures["best_score"]), (0, 220, 255)), ("  •  ", grey)]
                elif game is not None:
                    # Never played since the journal : the average of before
                    game_lower = game.lower()
                    if game_lower in ["cricket", "mickey"]:
                        mpr_val = self.stats.get(f"moyenne_mpr_{game}", self.stats.get(f"mpr_moyen_{game}", 0.0))
                        parts += [(tr("MPR : "), grey), (f"{mpr_val:.2f}".replace('.', ','), (0, 220, 255)), (tr(" (avant)") + "  •  ", grey)]
                    elif game_lower in ["321_zlip", "batard", "highscore", "shoot-out", "up_and_down", "sabotage", "chaos", "low_score", "ho-one", "chti-501"]:
                        ppd_val = average_ppd(self.stats, game_lower)
                        parts += [(tr("PPD : "), grey), (f"{ppd_val:.2f}".replace('.', ','), (0, 220, 255)), (tr(" (avant)") + "  •  ", grey)]
                if place is None and game is not None:
                    parts += [(tr("Meilleur joueur : "), grey), (f"{best_player_by_game.get(game, '-')}", (0, 220, 255))]
                elif parts:
                    parts[-1] = (parts[-1][0].rstrip(" •"), parts[-1][1])
                blit_parts(parts, text_x, line_y, game_font, box_x + box_w - int(12 * scale))
            self.screen.set_clip(None)

            back_rect = draw_button(self.screen, (margin, buttons_y, int(180 * scale), buttons_h), tr("Retour"), button_font)
            ranking_rect = None
            if place == "raspyhub" and hub["state"] == "ok":
                ranking_rect = draw_button(self.screen, (back_rect.right + gap, buttons_y, int(240 * scale), buttons_h),
                                           tr("Classement"), button_font)
            up_rect = down_rect = None
            if self.max_scroll > 0:
                arrow_w = int(110 * scale)
                down_rect = draw_button(self.screen, (width - margin - arrow_w, buttons_y, arrow_w, buttons_h), "▼", button_font)
                up_rect = draw_button(self.screen, (down_rect.x - gap - arrow_w, buttons_y, arrow_w, buttons_h), "▲", button_font)
            hint_surf = pct_font.render(tr("Échap : retour  |  Haut / Bas : défiler  |  Gauche / Droite : Tout, À la borne, En ligne, RaspyHub  |  Entrée : classement")
                                        if ranking_rect is not None else
                                        tr("Échap : retour  |  Haut / Bas : défiler  |  Gauche / Droite : Tout, À la borne, En ligne, RaspyHub")
                                        if hub_account else
                                        tr("Échap : retour  |  Haut / Bas : défiler  |  Gauche / Droite : Tout, À la borne, En ligne"), True, (150, 150, 170))
            left = (ranking_rect or back_rect).right
            room = pygame.Rect(left + gap, buttons_y, (up_rect.x if up_rect else width - margin) - gap - left - gap, buttons_h)
            hint_rect = fit_text(hint_surf, room, smallest=0.35)
            if hint_rect is not None:
                self.screen.blit(pygame.transform.smoothscale(hint_surf, hint_rect.size), hint_rect)

            pygame.display.flip()

            back_pressed = False
            open_ranking = False
            navigation = 0
            switch = 0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "BACK"
                elif event.type == pygame.MOUSEWHEEL:
                    navigation = -event.y
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        back_pressed = True
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        open_ranking = ranking_rect is not None
                    elif event.key == pygame.K_DOWN:
                        navigation = 1
                    elif event.key == pygame.K_UP:
                        navigation = -1
                    elif event.key == pygame.K_RIGHT:
                        switch = 1
                    elif event.key == pygame.K_LEFT:
                        switch = -1

            if self.rpi and hasattr(self.rpi, "listen_inputs"):
                try:
                    # (the card of RaspyHub being read : the screen drawn again when it comes, without a key)
                    inp = self.rpi.listen_inputs(timeout=300) if drawn_loading or hub["state"] == "loading" else self.rpi.listen_inputs()
                    position = click_of(inp)
                    if position is not None:
                        chosen = next((index for index, rect in enumerate(place_rects) if rect.collidepoint(position)), None)
                        if chosen is not None:
                            switch = chosen - self.place_index
                        elif ranking_rect is not None and ranking_rect.collidepoint(position):
                            open_ranking = True
                        elif back_rect.collidepoint(position):
                            back_pressed = True
                        elif up_rect is not None and up_rect.collidepoint(position):
                            navigation = -1
                        elif down_rect is not None and down_rect.collidepoint(position):
                            navigation = 1
                    elif inp:
                        key_str = str(inp).strip()
                        if key_str in DOWN_KEYS:
                            navigation = 1
                        elif key_str in UP_KEYS:
                            navigation = -1
                        elif key_str in RIGHT_KEYS:
                            switch = 1
                        elif key_str in LEFT_KEYS:
                            switch = -1
                        elif key_str in ESCAPE_KEYS:
                            back_pressed = True
                        elif key_str in ENTER_KEYS:
                            open_ranking = ranking_rect is not None
                except Exception as e:
                    print("[ERREUR LISTEN_INPUTS] :", e)

            if switch != 0:
                self.place_index = (self.place_index + switch) % len(places)
                self.scroll_offset = 0

            if navigation != 0:
                self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset + navigation * scroll_step))

            if back_pressed:
                return "BACK"

            if open_ranking:
                RankingScreen(self.screen, self.rpi, hub_account["uid"], self.current_player).run()

            clock.tick(30)

        return "BACK"


# The ranking of RaspyHub (GET /ranking) : the criteria and the periods of compte.raspyhub.fr
RANKING_CRITS = [("rating", "Rating"), ("avg3", "Moyenne 01"), ("mpr", "MPR"), ("win", "Victoires"), ("ton80", "180"),
                 ("checkout", "Checkout"), ("games", "Parties"), ("merit", "Ordre du mérite")]
RANKING_PERIODS = [("year", "Cette année"), ("30d", "30 jours"), ("all", "Depuis toujours")]
# (their own periods : the 30 last games of each family, the tournaments of 104 weeks)
RANKING_NO_PERIOD = ("rating", "merit")


def ranking_value(crit, value):
    """
    A figure of the ranking as on the site : 2 decimals for the averages, a % for the wins, 1 decimal
    for the Rating
    """
    if value is None:
        return "—"
    if crit == "win":
        return f"{value:.1f} %".replace(".", ",")
    if crit == "rating":
        return f"{value:.1f}".replace(".", ",")
    if crit in ("avg3", "mpr"):
        return f"{value:.2f}".replace(".", ",")
    return str(int(value))


class RankingScreen:
    """
    The ranking of all the players of RaspyHub, the place of a player linked to an account among them
    (include/craspyhub.py) : a criterion and a period chosen, read in the background
    """

    def __init__(self, screen, rpi, uid, name):
        self.screen = screen
        self.rpi = rpi
        self.uid = uid
        self.name = name

    def run(self):
        clock = pygame.time.Clock()
        width, height = self.screen.get_size()
        scale = ui_scale(self.screen)
        title_font = cfonts.font(int(44 * scale))
        button_font = cfonts.font(int(24 * scale))
        line_font = cfonts.font(int(26 * scale))
        small_font = cfonts.font(int(20 * scale))
        margin, gap = int(30 * scale), int(12 * scale)
        crit_index, period_index, scroll = 0, 0, 0
        read = {}
        focus = ("crit", 0)
        display = getattr(ctrophies, "_DISPLAY_INSTANCE", None)

        def fetch(crit, period):
            try:
                found = craspyhub.ranking(crit, period, self.uid)
            except Exception as error:    # pylint: disable=broad-except
                if LOGS is not None:
                    LOGS.error(f"RaspyHub : ranking not read ({error!r})")
                found = None
            read[(crit, period)] = {"state": "ok" if found else "error", "data": found}

        while True:
            crit = RANKING_CRITS[crit_index][0]
            period = "all" if crit in RANKING_NO_PERIOD else RANKING_PERIODS[period_index][0]
            entry = read.get((crit, period))
            if entry is None:
                entry = read[(crit, period)] = {"state": "loading", "data": None}
                threading.Thread(target=fetch, args=(crit, period), daemon=True).start()

            self.screen.fill((20, 24, 32))
            title = shrink(title_font.render(tr("Classement de tous les joueurs"), True, (255, 255, 255)), width - 2 * margin)
            self.screen.blit(title, (margin, int(16 * scale)))
            name_surf = small_font.render("RaspyHub  •  " + self.name, True, (0, 220, 255))
            self.screen.blit(name_surf, (width - margin - name_surf.get_width(), int(30 * scale)))

            rects = {}
            row_y = int(90 * scale)
            button_h = int(46 * scale)
            # (the screen upright : 2 lines of 4)
            per_line = len(RANKING_CRITS) if width >= height else 4
            crit_w = (width - 2 * margin - (per_line - 1) * gap) // per_line
            for index, (_, label) in enumerate(RANKING_CRITS):
                rects[("crit", index)] = draw_button(self.screen, (margin + index % per_line * (crit_w + gap),
                                                                   row_y + index // per_line * (button_h + gap), crit_w, button_h),
                                                     tr(label), button_font, chosen=index == crit_index)
            row_y += -(-len(RANKING_CRITS) // per_line) * (button_h + gap)
            data = entry["data"] or {}
            if crit in RANKING_NO_PERIOD:
                # (no period : how they are counted, the scale in service for the Ordre du mérite)
                if crit == "rating":
                    how = tr("Les {0} dernières parties de 01 et de Cricket contre un adversaire, {1} au moins dans une famille ; recalculé chaque jour.",
                             30, data.get("min_games", 10))
                else:
                    points = data.get("scale") or {}
                    how = tr("Points par tournoi : vainqueur {0}, finale {1}, demi-finale {2}, quart {3}, huitième {4}, participation {5} ; sur {6} semaines.",
                             *(points.get(part, "—") for part in ("win", "final", "semi", "quarter", "last16", "played", "weeks")))
                if entry["state"] == "ok":
                    how_surf = small_font.render(how, True, (150, 150, 170))
                    how_rect = fit_text(how_surf, pygame.Rect(margin, row_y, width - 2 * margin, button_h), smallest=0.35)
                    if how_rect is not None:
                        self.screen.blit(pygame.transform.smoothscale(how_surf, how_rect.size), how_rect)
            else:
                period_w = int(260 * scale)
                for index, (_, label) in enumerate(RANKING_PERIODS):
                    rects[("period", index)] = draw_button(self.screen, (margin + index * (period_w + gap), row_y, period_w, button_h),
                                                           tr(label), button_font, chosen=index == period_index)
            row_y += button_h + int(20 * scale)

            grey = (210, 210, 210)
            if entry["state"] == "loading":
                place_text, place_colour = tr("Lecture du classement…"), grey
            elif entry["state"] == "error":
                place_text, place_colour = tr("RaspyHub injoignable pour l'instant"), (255, 160, 40)
            else:
                me = data.get("me") or {}
                if me.get("rank"):
                    place_text = tr("Votre place") + f" : {me['rank']} / {data.get('total')}  •  " + (
                        tr("{0} points", ranking_value(crit, me.get("value"))) if crit == "merit" else ranking_value(crit, me.get("value")))
                    flight = (me.get("detail") or {}).get("flight") if crit == "rating" else None
                    if flight:
                        place_text += "  •  " + tr("Catégorie {0}", flight)
                    if me.get("better_than") is not None:
                        place_text += "  •  " + tr("meilleur que {0} %", me["better_than"])
                    place_colour = (255, 200, 50)
                elif me.get("reason") == "typed":
                    place_text, place_colour = tr("Pas classé : plus d'une fléchette sur cinq saisie à la main sur cette période."), grey
                elif crit == "rating":
                    place_text, place_colour = tr("Pas encore classé : il faut au moins {0} parties de 01 ou de Cricket contre un adversaire.",
                                                  data.get("min_games", 10)), grey
                elif crit == "merit":
                    place_text, place_colour = tr("Pas encore classé : aucun tournoi joué."), grey
                else:
                    place_text, place_colour = tr("Pas encore classé : il faut au moins {0} parties sur cette période.",
                                                  data.get("min_games", 10)), grey
                place_text += "    " + tr("Joueurs classés : {0}", data.get("total", 0))
            self.screen.blit(shrink(line_font.render(place_text, True, place_colour), width - 2 * margin), (margin, row_y))
            row_y += line_font.get_linesize() + int(14 * scale)

            buttons_h = int(64 * scale)
            buttons_y = height - buttons_h - int(20 * scale)
            line_h = int(46 * scale)
            rows = (data.get("top") or []) if entry["state"] == "ok" else []
            columns = (margin + int(20 * scale), margin + int(130 * scale), width - margin - int(260 * scale), width - margin - int(20 * scale))
            header_y = row_y
            # (ranked by their number of games : the column of the games once only)
            headers = [(tr("Rang"), columns[0], False), (tr("Joueur"), columns[1], False), (tr(RANKING_CRITS[crit_index][1]), columns[2], True)]
            if crit == "rating":
                headers.append((tr("Catégorie"), columns[2] + int(130 * scale), True))
            if crit != "games":
                headers.append((tr("Tournois") if crit == "merit" else tr("Parties"), columns[3], True))
            for text, x, right in headers:
                surf = small_font.render(text, True, (255, 200, 50))
                self.screen.blit(surf, (x - surf.get_width() if right else x, header_y))
            list_top = header_y + small_font.get_linesize() + int(6 * scale)
            visible = max(1, (buttons_y - int(14 * scale) - list_top) // line_h)
            most = max(0, len(rows) - visible)
            scroll = max(0, min(scroll, most))
            if entry["state"] == "ok" and not rows:
                self.screen.blit(line_font.render(tr("Personne n'est encore classé ici."), True, grey), (columns[0], list_top))
            for index, row in enumerate(rows[scroll:scroll + visible]):
                box = pygame.Rect(margin, list_top + index * line_h, width - 2 * margin, line_h - int(4 * scale))
                mine = bool(row.get("me"))
                if not mine and row.get("uid"):
                    # (another player : his card compared with the one of the player)
                    rects[("row", scroll + index)] = box
                cshapes.rect(self.screen, (60, 52, 20) if mine else (30, 35, 45), box, border_radius=6)
                colour = (255, 200, 50) if mine else (235, 235, 235)
                text_y = box.y + (box.h - line_font.get_linesize()) // 2
                self.screen.blit(line_font.render(str(row.get("rank", "")), True, colour), (columns[0], text_y))
                who = row.get("display_name") or row.get("pseudo") or "?"
                self.screen.blit(shrink(line_font.render(who, True, colour), columns[2] - columns[1] - int(200 * scale)), (columns[1], text_y))
                figures = [(ranking_value(crit, row.get("value")), columns[2])]
                if crit == "rating":
                    figures.append((row.get("flight") or "—", columns[2] + int(130 * scale)))
                if crit != "games":
                    figures.append((str(row.get("games", "")), columns[3]))
                for text, right in figures:
                    surf = line_font.render(text, True, colour if mine else (0, 220, 255))
                    self.screen.blit(surf, (right - surf.get_width(), text_y))

            rects[("back", 0)] = draw_button(self.screen, (margin, buttons_y, int(180 * scale), buttons_h), tr("Retour"), button_font)
            others = [(name, uid) for name, uid in craspyhub.linked_players() if uid != self.uid]
            if others:
                rects[("compare", 0)] = draw_button(self.screen, (rects[("back", 0)].right + gap, buttons_y, int(240 * scale), buttons_h),
                                                    tr("Comparer"), button_font)
            if most > 0:
                arrow_w = int(110 * scale)
                rects[("down", 0)] = draw_button(self.screen, (width - margin - arrow_w, buttons_y, arrow_w, buttons_h), "▼", button_font)
                rects[("up", 0)] = draw_button(self.screen, (width - margin - 2 * arrow_w - gap, buttons_y, arrow_w, buttons_h), "▲", button_font)
            if entry["state"] == "ok" and crit not in ("games",) + RANKING_NO_PERIOD:
                # (RaspyHub : 10 games at least for the averages and the wins, 1 for the others ; the darts typed
                # count for all but the number of games)
                rules = small_font.render(tr("Classés : au moins {0} parties sur la période, et pas plus d'une fléchette sur cinq saisie à la main.",
                                             data.get("min_games", 10)) if data.get("min_games", 10) > 1 else
                                          tr("Classés : pas plus d'une fléchette sur cinq saisie à la main sur la période."), True, (150, 150, 170))
                left = rects[("compare", 0)].right if others else rects[("back", 0)].right
                room = pygame.Rect(left + gap, buttons_y, (rects[("up", 0)].x if most > 0 else width - margin) - gap - left - gap, buttons_h)
                rules_rect = fit_text(rules, room, smallest=0.35)
                if rules_rect is not None:
                    self.screen.blit(pygame.transform.smoothscale(rules, rules_rect.size), rules_rect)
            if focus not in rects:
                focus = ("crit", crit_index)
            cshapes.rect(self.screen, (255, 200, 50), rects[focus].inflate(int(8 * scale), int(8 * scale)), 3, border_radius=10)
            pygame.display.flip()

            key = None
            chosen = None
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.MOUSEWHEEL:
                    scroll -= event.y
                elif event.type == pygame.KEYDOWN:
                    key = {pygame.K_UP: "up", pygame.K_DOWN: "down", pygame.K_LEFT: "left", pygame.K_RIGHT: "right",
                           pygame.K_RETURN: "enter", pygame.K_KP_ENTER: "enter", pygame.K_ESCAPE: "escape"}.get(event.key, key)
            if key is None and self.rpi and hasattr(self.rpi, "listen_inputs"):
                try:
                    # (the ranking being read : the screen drawn again when it comes, without a key)
                    inp = self.rpi.listen_inputs(timeout=300) if entry["state"] == "loading" else self.rpi.listen_inputs()
                    position = click_of(inp)
                    if position is not None:
                        chosen = next((item for item, rect in rects.items() if rect.collidepoint(position)), None)
                    elif inp:
                        key = str(inp).strip()
                except Exception as error:    # pylint: disable=broad-except
                    print("[ERREUR LISTEN_INPUTS] :", error)
            if key in ESCAPE_KEYS:
                return
            if key in ENTER_KEYS:
                chosen = focus
            elif key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
                if display is not None and hasattr(display, "spatial_step"):
                    focus = display.spatial_step(list(rects.items()), focus, key)
                else:
                    order = list(rects)
                    step = -1 if key in UP_KEYS + LEFT_KEYS else 1
                    focus = order[(order.index(focus) + step) % len(order)]
            if chosen is not None:
                focus = chosen
                kind, index = chosen
                if kind == "crit":
                    crit_index, scroll = index, 0
                elif kind == "period":
                    period_index, scroll = index, 0
                elif kind == "back":
                    return
                elif kind == "up":
                    scroll -= visible
                elif kind == "down":
                    scroll += visible
                elif kind == "row" and index < len(rows):
                    row = rows[index]
                    CompareScreen(self.screen, self.rpi, self.uid, row["uid"],
                                  row.get("display_name") or row.get("pseudo") or "?").run()
                elif kind == "compare":
                    picked = PickPlayerScreen(self.screen, self.rpi, others).run()
                    if picked is not None:
                        CompareScreen(self.screen, self.rpi, self.uid, picked[1], picked[0]).run()
            clock.tick(30)


def screen_keys(rpi, waiting):
    """
    The key or the click of a screen of RaspyHub : (key, position). waiting : something is read in the
    background, the screen drawn again without a key (listen_inputs given a delay)
    """
    key = None
    position = None
    wheel = 0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return "escape", None, 0
        if event.type == pygame.MOUSEWHEEL:
            wheel -= event.y
        elif event.type == pygame.KEYDOWN:
            key = {pygame.K_UP: "up", pygame.K_DOWN: "down", pygame.K_LEFT: "left", pygame.K_RIGHT: "right",
                   pygame.K_RETURN: "enter", pygame.K_KP_ENTER: "enter", pygame.K_ESCAPE: "escape"}.get(event.key, key)
    if key is None and not wheel and rpi and hasattr(rpi, "listen_inputs"):
        try:
            inp = rpi.listen_inputs(timeout=300) if waiting else rpi.listen_inputs()
            position = click_of(inp)
            if position is None and inp:
                key = str(inp).strip()
        except Exception as error:    # pylint: disable=broad-except
            print("[ERREUR LISTEN_INPUTS] :", error)
    return key, position, wheel


def focus_step(rects, focus, key):
    """
    The arrows on a screen of RaspyHub : the closest button in the direction (Screen.spatial_step)
    """
    display = getattr(ctrophies, "_DISPLAY_INSTANCE", None)
    if display is not None and hasattr(display, "spatial_step"):
        return display.spatial_step(list(rects.items()), focus, key)
    order = list(rects)
    if focus not in order:
        return order[0]
    step = -1 if key in UP_KEYS + LEFT_KEYS else 1
    return order[(order.index(focus) + step) % len(order)]


class PickPlayerScreen:
    """
    The other players linked to RaspyHub on this borne : the one whose card is compared, None : Retour
    """

    def __init__(self, screen, rpi, players):
        self.screen = screen
        self.rpi = rpi
        self.players = players    # [(name on the borne, uid)]

    def run(self):
        clock = pygame.time.Clock()
        width, height = self.screen.get_size()
        scale = ui_scale(self.screen)
        title_font = cfonts.font(int(44 * scale))
        button_font = cfonts.font(int(28 * scale))
        margin, gap = int(30 * scale), int(14 * scale)
        focus = ("player", 0)
        while True:
            self.screen.fill((20, 24, 32))
            title = shrink(title_font.render(tr("Comparer avec qui ?"), True, (255, 255, 255)), width - 2 * margin)
            self.screen.blit(title, (margin, int(16 * scale)))
            rects = {}
            button_w, button_h = int(560 * scale), int(64 * scale)
            columns = max(1, (width - 2 * margin + gap) // (button_w + gap))
            for index, (name, _) in enumerate(self.players[:3 * columns * 2]):
                x = margin + (index % columns) * (button_w + gap)
                y = int(110 * scale) + (index // columns) * (button_h + gap)
                rects[("player", index)] = draw_button(self.screen, (x, y, button_w, button_h), name, button_font)
            buttons_h = int(64 * scale)
            rects[("back", 0)] = draw_button(self.screen, (margin, height - buttons_h - int(20 * scale), int(180 * scale), buttons_h),
                                             tr("Retour"), button_font)
            if focus not in rects:
                focus = ("back", 0)
            cshapes.rect(self.screen, (255, 200, 50), rects[focus].inflate(int(8 * scale), int(8 * scale)), 3, border_radius=10)
            pygame.display.flip()

            key, position, _ = screen_keys(self.rpi, False)
            chosen = None
            if position is not None:
                chosen = next((item for item, rect in rects.items() if rect.collidepoint(position)), None)
            elif key in ESCAPE_KEYS:
                return None
            elif key in ENTER_KEYS:
                chosen = focus
            elif key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
                focus = focus_step(rects, focus, key)
            if chosen is not None:
                if chosen[0] == "back":
                    return None
                return self.players[chosen[1]]
            clock.tick(30)


class CompareScreen:
    """
    The card of another player of RaspyHub compared with the one of the player who looks (as on
    compte.raspyhub.fr) : his figures, the player's own ones in small under them, green where he does
    better ; the same place (Tout, À la borne, En ligne) for both
    """

    PLACES = [(None, "Tout"), ("borne", "À la borne"), ("online", "En ligne")]

    def __init__(self, screen, rpi, mine, other, other_name):
        self.screen = screen
        self.rpi = rpi
        self.mine = mine
        self.other = other
        self.other_name = other_name

    @staticmethod
    def figures(card):
        """ The figures compared : [(label, value, shown, higher is better)] """
        total = (card or {}).get("total") or {}
        games = total.get("games") or 0
        won = total.get("won") or 0
        level = ((card or {}).get("standing") or {}).get("level") or {}

        def number(value, digits=2):
            return "—" if value is None else f"{value:.{digits}f}".replace(".", ",")
        rate = won * 100 / games if games else None
        return [(tr("Parties"), games, str(games), True),
                (tr("Victoires"), rate, "—" if rate is None else f"{won} ({number(rate, 0)} %)", True),
                (tr("Moyenne 3 fléchettes · jeux 01"), total.get("avg3"), number(total.get("avg3")), True),
                (tr("MPR · Cricket"), total.get("mpr"), number(total.get("mpr")), True),
                (tr("180"), total.get("ton80"), str(total.get("ton80") or 0), True),
                (tr("Meilleure volée"), total.get("best_volley"), str(total.get("best_volley") or "—"), True),
                (tr("Meilleur checkout"), total.get("best_checkout"), str(total.get("best_checkout") or "—"), True),
                (tr("Niveau RaspyDarts"), level.get("value"), number(level.get("value"), 1) + (" / 5" if level.get("value") is not None else ""), True)]

    @staticmethod
    def game_figure(figures):
        """ The figure of a game : (value, shown, higher is better) """
        if not figures:
            return None, "—", True
        if figures.get("avg3") is not None:
            return figures["avg3"], tr("Moyenne : ") + f"{figures['avg3']:.2f}".replace(".", ","), True
        if figures.get("mpr") is not None:
            return figures["mpr"], tr("MPR : ") + f"{figures['mpr']:.2f}".replace(".", ","), True
        if figures.get("best_score") is not None:
            return figures["best_score"], tr("Meilleur score : ") + str(figures["best_score"]), not figures.get("low")
        return None, "—", True

    def run(self):
        clock = pygame.time.Clock()
        width, height = self.screen.get_size()
        scale = ui_scale(self.screen)
        title_font = cfonts.font(int(40 * scale))
        button_font = cfonts.font(int(24 * scale))
        value_font = cfonts.font(int(32 * scale))
        small_font = cfonts.font(int(20 * scale))
        line_font = cfonts.font(int(24 * scale))
        margin, gap = int(30 * scale), int(12 * scale)
        place_index, scroll = 0, 0
        read = {}
        focus = ("place", 0)
        green, grey, blue = (0, 220, 120), (170, 175, 190), (0, 220, 255)

        def fetch(place):
            try:
                found = (craspyhub.card(self.other, place), craspyhub.card(self.mine, place))
            except Exception as error:    # pylint: disable=broad-except
                if LOGS is not None:
                    LOGS.error(f"RaspyHub : cards not read ({error!r})")
                found = (None, None)
            read[place] = {"state": "ok" if found[0] and found[1] else "error", "cards": found}

        while True:
            place = self.PLACES[place_index][0]
            entry = read.get(place)
            if entry is None:
                entry = read[place] = {"state": "loading", "cards": (None, None)}
                threading.Thread(target=fetch, args=(place,), daemon=True).start()
            other, mine = entry["cards"]

            self.screen.fill((20, 24, 32))
            title = shrink(title_font.render(tr("Vous comparez votre fiche à celle de {0}", self.other_name), True, (255, 255, 255)),
                           width - 2 * margin)
            self.screen.blit(title, (margin, int(16 * scale)))
            rects = {}
            row_y = int(80 * scale)
            button_h = int(46 * scale)
            place_w = int(220 * scale)
            for index, (_, label) in enumerate(self.PLACES):
                rects[("place", index)] = draw_button(self.screen, (margin + index * (place_w + gap), row_y, place_w, button_h),
                                                      tr(label), button_font, chosen=index == place_index)
            legend = small_font.render(tr("En petit : vous, en vert quand vous faites mieux"), True, grey)
            self.screen.blit(legend, (width - margin - legend.get_width(), row_y + (button_h - legend.get_height()) // 2))
            row_y += button_h + int(16 * scale)

            buttons_h = int(64 * scale)
            buttons_y = height - buttons_h - int(20 * scale)
            if entry["state"] != "ok":
                text = tr("Lecture des fiches…") if entry["state"] == "loading" else tr("RaspyHub injoignable pour l'instant")
                self.screen.blit(line_font.render(text, True, grey), (margin, row_y))
                lines, most, visible = [], 0, 1
            else:
                # The tiles of the figures : 4 by line
                tile_w = (width - 2 * margin - 3 * gap) // 4
                tile_h = int(92 * scale)
                for index, (his, ours) in enumerate(zip(self.figures(other), self.figures(mine))):
                    box = pygame.Rect(margin + (index % 4) * (tile_w + gap), row_y + (index // 4) * (tile_h + gap), tile_w, tile_h)
                    cshapes.rect(self.screen, (30, 35, 45), box, border_radius=8)
                    cshapes.rect(self.screen, (60, 70, 90), box, 1, border_radius=8)
                    self.screen.blit(shrink(small_font.render(his[0], True, (180, 180, 180)), tile_w - int(20 * scale)),
                                     (box.x + int(10 * scale), box.y + int(6 * scale)))
                    value_surf = shrink(value_font.render(his[2], True, blue), tile_w // 2)
                    self.screen.blit(value_surf, (box.x + int(10 * scale), box.bottom - value_surf.get_height() - int(6 * scale)))
                    better = his[1] is not None and ours[1] is not None and ((ours[1] > his[1]) == his[3]) and ours[1] != his[1]
                    mine_surf = shrink(small_font.render(tr("Vous : {0}", ours[2]), True, green if better else grey),
                                       tile_w - value_surf.get_width() - int(30 * scale))
                    self.screen.blit(mine_surf, (box.right - mine_surf.get_width() - int(10 * scale),
                                                 box.bottom - mine_surf.get_height() - int(10 * scale)))
                row_y += 2 * (tile_h + gap) + int(6 * scale)
                # Game by game : the games of both
                his_games, our_games = (other or {}).get("games") or {}, (mine or {}).get("games") or {}
                lines = sorted(set(his_games) | set(our_games), key=str.lower)
                columns = (margin + int(16 * scale), int(width * 0.30), int(width * 0.65))
                for text, x in ((tr("Jeu"), columns[0]), (self.other_name, columns[1]), (tr("Vous"), columns[2])):
                    self.screen.blit(shrink(small_font.render(text, True, (255, 200, 50)), int(width * 0.3)), (x, row_y))
                row_y += small_font.get_linesize() + int(4 * scale)
                line_h = int(42 * scale)
                visible = max(1, (buttons_y - int(12 * scale) - row_y) // line_h)
                most = max(0, len(lines) - visible)
                scroll = max(0, min(scroll, most))
                for index, game in enumerate(lines[scroll:scroll + visible]):
                    box = pygame.Rect(margin, row_y + index * line_h, width - 2 * margin, line_h - int(4 * scale))
                    cshapes.rect(self.screen, (30, 35, 45), box, border_radius=6)
                    text_y = box.y + (box.h - line_font.get_linesize()) // 2
                    self.screen.blit(line_font.render(game.replace("_", "-").upper(), True, (255, 200, 50)), (columns[0], text_y))
                    his_value, his_text, higher = self.game_figure(his_games.get(game))
                    our_value, our_text, _ = self.game_figure(our_games.get(game))
                    his_count = (his_games.get(game) or {}).get("games", 0)
                    our_count = (our_games.get(game) or {}).get("games", 0)
                    better = his_value is not None and our_value is not None and our_value != his_value and ((our_value > his_value) == higher)
                    room = columns[2] - columns[1] - int(20 * scale)
                    self.screen.blit(shrink(line_font.render(tr("Parties : {0}", his_count) + "  •  " + his_text, True, (235, 235, 235)), room),
                                     (columns[1], text_y))
                    self.screen.blit(shrink(line_font.render(tr("Parties : {0}", our_count) + "  •  " + our_text, True, green if better else grey),
                                            box.right - columns[2] - int(10 * scale)), (columns[2], text_y))

            rects[("back", 0)] = draw_button(self.screen, (margin, buttons_y, int(180 * scale), buttons_h), tr("Retour"), button_font)
            if most > 0:
                arrow_w = int(110 * scale)
                rects[("down", 0)] = draw_button(self.screen, (width - margin - arrow_w, buttons_y, arrow_w, buttons_h), "▼", button_font)
                rects[("up", 0)] = draw_button(self.screen, (width - margin - 2 * arrow_w - gap, buttons_y, arrow_w, buttons_h), "▲", button_font)
            if focus not in rects:
                focus = ("place", place_index)
            cshapes.rect(self.screen, (255, 200, 50), rects[focus].inflate(int(8 * scale), int(8 * scale)), 3, border_radius=10)
            pygame.display.flip()

            key, position, wheel = screen_keys(self.rpi, entry["state"] == "loading")
            scroll += wheel
            chosen = None
            if position is not None:
                chosen = next((item for item, rect in rects.items() if rect.collidepoint(position)), None)
            elif key in ESCAPE_KEYS:
                return
            elif key in ENTER_KEYS:
                chosen = focus
            elif key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
                focus = focus_step(rects, focus, key)
            if chosen is not None:
                focus = chosen
                kind, index = chosen
                if kind == "place":
                    place_index, scroll = index, 0
                elif kind == "back":
                    return
                elif kind == "up":
                    scroll -= visible
                elif kind == "down":
                    scroll += visible
            clock.tick(30)


def get_player_logo(player_name, scale, game_type="ho-one", all_players_data=None):
    """
    Récupère et charge le logo du joueur en fonction de son niveau calculé (1 à 30),
    en respectant le format d'origine 136x52.
    """
    try:
        player_stats = {}

        if all_players_data and isinstance(all_players_data, dict):
            p_content = None
            for k, v in all_players_data.items():
                if k.strip().lower() == player_name.strip().lower():
                    p_content = v
                    break

            if p_content:
                if isinstance(p_content, dict) and "stats" in p_content:
                    player_stats = p_content["stats"]
                else:
                    player_stats = p_content

        game_lower = game_type.lower()
        level = 1

        if "cricket" in game_lower:
            mpr_value = player_stats.get("moyenne_mpr_cricket", player_stats.get("mpr_moyen_cricket", 0.0))
            level = get_level_from_mpr(mpr_value)
        elif "mickey" in game_lower:
            mpr_value = player_stats.get("moyenne_mpr_mickey", player_stats.get("mpr_moyen_mickey", 0.0))
            level = get_level_from_mpr(mpr_value)
        elif "highscore" in game_lower:
            level = get_level_from_ppd(average_ppd_or_others(player_stats, "highscore"))
        else:
            level = get_level_from_ppd(average_ppd_or_others(player_stats, "ho-one"))

        logo_filename = f"{level}.png"
        logo_path = os.path.join(BASE_DIR, "images_trophees", "logos", logo_filename)

        if os.path.exists(logo_path):
            logo_img = pygame.image.load(logo_path).convert_alpha()
            orig_w, orig_h = 136, 52
            target_height = int(32 * scale)
            target_width = int(target_height * (orig_w / orig_h))
            logo_img = pygame.transform.smoothscale(logo_img, (target_width, target_height))
            return logo_img
        return None

    except Exception as e:
        print(f"[DEBUG LOGO] -> Erreur critique : {e}")
        return None

def level_label(level):
    """ « Niveau 18 · Vétéran III » : the level of the trophies, its name, never alone (not the categories of the Rating) """
    return tr("Niveau {0} · {1}", level, level_text(NAMES_LEVELS.get(level, "")))


# The Rating of the players linked to RaspyHub, for « Choisir un joueur » : {uid: {"at", "state", "rating"}},
# read in the background, kept 10 minutes
HUB_RATINGS = {}
HUB_RATINGS_KEPT = 600


def hub_rating(uid):
    """
    The Rating of a player linked to RaspyHub (his card read in the background) : {"state": "loading" | "ok" |
    "error", "rating": standing.rating or None, "games": standing.rating_games or None}
    """
    import time    # pylint: disable=import-outside-toplevel
    entry = HUB_RATINGS.get(uid)
    if entry is not None and (entry["state"] == "loading" or time.time() - entry["at"] < HUB_RATINGS_KEPT):
        return entry
    entry = HUB_RATINGS[uid] = {"at": time.time(), "state": "loading", "rating": None, "games": None}

    def fetch():
        try:
            card = craspyhub.card(uid)
        except Exception as error:    # pylint: disable=broad-except
            if LOGS is not None:
                LOGS.error(f"RaspyHub : rating of {uid} not read ({error!r})")
            card = None
        standing = (card or {}).get("standing") or {}
        # (a new dict : the screen sees it whole)
        HUB_RATINGS[uid] = {"at": time.time(), "state": "ok" if card else "error",
                            "rating": standing.get("rating") if isinstance(standing.get("rating"), dict) else None,
                            "games": standing.get("rating_games") if isinstance(standing.get("rating_games"), dict) else None}
    threading.Thread(target=fetch, daemon=True).start()
    return entry


class PlayerSelectionScreen:
    def __init__(self, screen, rpi=None):
        self.screen = screen
        self.rpi = rpi
        self.selected_index = 0
        self.popup_scroll_offset = 0

    def draw_hub_cell(self, player_name, hub_players, center, col_w, row_y, row_height, scale, bold_font, tiny_font):
        """
        The cell RaspyHub of a player : his Rating and its category, what he lacks, or « pas relié ». True :
        being read
        """
        uid = craspyhub.uid_of(player_name, hub_players)
        grey = (130, 135, 150)
        if uid is None:
            lines = [(tiny_font, tr("pas relié"), grey)]
            pill = None
        else:
            entry = hub_rating(uid)
            rating = entry.get("rating")
            if entry["state"] == "loading":
                lines, pill = [(tiny_font, tr("Lecture…"), grey)], None
            elif entry["state"] == "error":
                lines, pill = [(tiny_font, tr("RaspyHub injoignable pour l'instant"), grey)], None
            elif rating and rating.get("value") is not None:
                pill = tr("Rating") + " " + f"{rating['value']:.1f}".replace(".", ",")
                lines = [(tiny_font, tr("Catégorie {0}", rating.get("flight") or "—"), (220, 200, 215))]
            else:
                games = entry.get("games") or {}
                least = games.get("min", 10)
                pill = tr("Rating") + " —"
                lines = [(tiny_font, tr("Plus d'une fléchette sur cinq saisie à la main") if games.get("typed") else
                          tr("{0}/{1} parties de 01, {2}/{1} de Cricket", min(games.get("x01") or 0, least), least,
                             min(games.get("cricket") or 0, least)), grey)]
        surfaces = []
        if pill:
            text = shrink(bold_font.render(pill, True, (255, 120, 200)), col_w - int(30 * scale))
            box = pygame.Surface((text.get_width() + int(24 * scale), text.get_height() + int(8 * scale)), pygame.SRCALPHA)
            cshapes.rect(box, (70, 30, 60), box.get_rect(), border_radius=box.get_height() // 2)
            cshapes.rect(box, (255, 120, 200), box.get_rect(), max(1, int(2 * scale)), border_radius=box.get_height() // 2)
            box.blit(text, text.get_rect(center=box.get_rect().center))
            surfaces.append(box)
        for font, text, colour in lines:
            surfaces.append(shrink(font.render(text, True, colour), col_w))
        gap = int(4 * scale)
        y = row_y + (row_height - sum(s.get_height() for s in surfaces) - gap * (len(surfaces) - 1)) // 2
        for surface in surfaces:
            self.screen.blit(surface, (center - surface.get_width() // 2, y))
            y += surface.get_height() + gap
        return uid is not None and hub_rating(uid)["state"] == "loading"

    def run(self):
        clock = pygame.time.Clock()
        width, height = self.screen.get_size()
        scale = ui_scale(self.screen)

        try:
            title_font = cfonts.font(int(35 * scale), bold=True)
            text_font = cfonts.font(int(22 * scale))
            bold_font = cfonts.font(int(22 * scale), bold=True)
            footer_font = cfonts.font(int(19 * scale))
            small_font = cfonts.font(int(16 * scale))
            tiny_font = cfonts.font(int(15 * scale))
            error_font = cfonts.font(int(20 * scale))
            confirm_font = cfonts.font(int(24 * scale), bold=True)
        except Exception:
            title_font = pygame.font.Font(None, 35)
            text_font = pygame.font.Font(None, 22)
            bold_font = pygame.font.Font(None, 22)
            footer_font = pygame.font.Font(None, 16)
            small_font = pygame.font.Font(None, 12)
            tiny_font = pygame.font.Font(None, 11)
            error_font = pygame.font.Font(None, 20)
            confirm_font = pygame.font.Font(None, 24)

        max_visible_items = 6
        running = True

        # États : "NORMAL", "INFO_POPUP", "SELECT_MERGE_TARGET", "CONFIRM_MERGE", "CONFIRM_DELETE"
        screen_state = "NORMAL"
        player_target = None
        target_base_name = None
        confirm_choice = 0
        focused_button = None

        merge_candidates = []
        merge_target_index = 0
        merge_target_rects = []

        ppd_thresholds_list = [
            "<10.64", "<11.89", "<13.14", "<14.39", "<15.64", "<16.89", "<18.14", "<19.44", "<20.74", "<22.04",
            "<23.34", "<24.64", "<25.94", "<27.29", "<28.64", "<29.99", "<31.34", "<32.69", "<34.04", "<35.39",
            "<36.79", "<38.19", "<39.59", "<40.99", "<42.39", "<43.79", "<45.19", "<46.59", "<47.99", ">47.99"
        ]
        mpr_thresholds_list = [
            "<1.09", "<1.19", "<1.30", "<1.45", "<1.60", "<1.75", "<1.90", "<2.05", "<2.20", "<2.35",
            "<2.50", "<2.65", "<2.80", "<2.95", "<3.10", "<3.25", "<3.40", "<3.56", "<3.70", "<3.85",
            "<4.06", "<4.27", "<4.48", "<4.69", "<4.95", "<5.21", "<5.47", "<5.73", "<5.99", ">5.99"
        ]

        while running:
            players = load_favorite_names()
            total_players = len(players)
            session_has_data = has_any_stats_day()
            hub_loading = False

            if total_players > 0:
                self.selected_index = self.selected_index % total_players
            else:
                self.selected_index = 0

            self.screen.fill((20, 24, 33))

            title_text = shrink(
                title_font.render(tr("CHOISIR UN JOUEUR"), True, (255, 255, 255)),
                width - int(60 * scale),
            )
            title_rect = title_text.get_rect(midleft=(int(30 * scale), int(40 * scale)))
            self.screen.blit(title_text, title_rect)

            player_rects = []
            all_data = load_player_data()

            if total_players == 0:
                err_surf = error_font.render(tr("Erreur : Aucun joueur trouvé dans '{0}'.", DATA_FILE), True, (255, 100, 100))
                err_rect = err_surf.get_rect(center=(width // 2, height // 2))
                self.screen.blit(err_surf, err_rect)
            else:
                start_offset = 0
                if total_players > max_visible_items:
                    start_offset = self.selected_index - (max_visible_items // 2)
                    if start_offset < 0:
                        start_offset = 0
                    elif start_offset > total_players - max_visible_items:
                        start_offset = total_players - max_visible_items

                end_offset = min(start_offset + max_visible_items, total_players)
                visible_players = players[start_offset:end_offset]

                table_width = int(1100 * scale)
                table_x = (width - table_width) // 2
                start_y = int(85 * scale)

                header_rect = pygame.Rect(table_x, start_y, table_width, int(40 * scale))
                cshapes.rect(self.screen, (45, 55, 75), header_rect, border_radius=6)
                cshapes.rect(self.screen, (90, 110, 150), header_rect, 1, border_radius=6)

                # The players linked to RaspyHub : a column of their Rating (read in the background)
                try:
                    hub_players = craspyhub.linked_players() if craspyhub.linked() else []
                except (OSError, ValueError):
                    hub_players = []
                if hub_players:
                    col_name_center = table_x + int(95 * scale)
                    col_hoone_center = table_x + int(290 * scale)
                    col_highscore_center = table_x + int(470 * scale)
                    col_cricket_center = table_x + int(650 * scale)
                    col_mickey_center = table_x + int(825 * scale)
                    col_hub_center = table_x + int(995 * scale)
                    col_w = int(170 * scale)
                else:
                    col_name_center = table_x + int(110 * scale)
                    col_hoone_center = table_x + int(360 * scale)
                    col_highscore_center = table_x + int(590 * scale)
                    col_cricket_center = table_x + int(820 * scale)
                    col_mickey_center = table_x + int(1010 * scale)
                    col_w = int(200 * scale)

                headers = [
                    (tr("NOM DU JOUEUR"), col_name_center),
                    ("PPD (Ho-One)", col_hoone_center),
                    ("PPD (Highscore)", col_highscore_center),
                    ("MPR (Cricket)", col_cricket_center),
                    ("MPR (Mickey)", col_mickey_center)
                ]
                if hub_players:
                    headers.append(("RASPYHUB", col_hub_center))

                for h_text, h_x in headers:
                    h_surf = shrink(bold_font.render(h_text, True, (255, 200, 50)), col_w - int(10 * scale))
                    self.screen.blit(h_surf, (h_x - h_surf.get_width() // 2, start_y + int(10 * scale)))

                row_y = start_y + int(48 * scale)
                row_height = int(68 * scale)

                blink_factor = abs((pygame.time.get_ticks() // 300) % 2)
                # (a Rating being read : the screen drawn again when it comes, without a key)
                hub_loading = False

                for idx, player_name in enumerate(visible_players):
                    real_index = start_offset + idx
                    is_selected_player = (real_index == self.selected_index)
                    is_active_row = is_selected_player and (focused_button is None)

                    r_rect = pygame.Rect(table_x, row_y, table_width, row_height)
                    player_rects.append((r_rect, real_index))

                    if is_active_row:
                        bg_color = (65, 85, 125) if blink_factor == 1 else (45, 60, 95)
                        border_color = (255, 220, 100) if blink_factor == 1 else (100, 150, 255)
                        border_w = int(3 * scale)
                    elif is_selected_player:
                        bg_color = (42, 52, 72)
                        border_color = (120, 165, 235)
                        border_w = int(2 * scale)
                    else:
                        bg_color = (30, 36, 48)
                        border_color = (50, 60, 80)
                        border_w = 1

                    cshapes.rect(self.screen, bg_color, r_rect, border_radius=6)
                    cshapes.rect(self.screen, border_color, r_rect, border_w, border_radius=6)

                    name_color = (255, 255, 255) if is_selected_player else (210, 215, 225)
                    name_surf = shrink(bold_font.render(player_name.upper(), True, name_color), col_w)
                    self.screen.blit(name_surf, (col_name_center - name_surf.get_width() // 2, row_y + (row_height - name_surf.get_height()) // 2))

                    p_content = next((v for k, v in all_data.items() if k.strip().lower() == player_name.strip().lower()), {})
                    p_st = p_content.get("stats", {}) if isinstance(p_content, dict) else {}

                    # Ho-One
                    ppd_val = average_ppd(p_st, "ho-one")
                    lvl_num = get_level_from_ppd(ppd_val)
                    rank_name = level_label(lvl_num)
                    score_hoone_surf = small_font.render(f"{ppd_val:.2f}".replace('.', ','), True, (0, 220, 255))
                    level_text_surf = shrink(tiny_font.render(rank_name, True, (180, 190, 210)), col_w)
                    logo_hoone = get_player_logo(player_name, scale, game_type="ho-one", all_players_data=all_data)
                    if ppd_val == 0.0:
                        logo_hoone = None

                    if logo_hoone:
                        spacing = int(6 * scale)
                        combined_w = logo_hoone.get_width() + spacing + score_hoone_surf.get_width()
                        block_left_x = col_hoone_center - combined_w // 2
                        top_h = max(logo_hoone.get_height(), score_hoone_surf.get_height())
                        inner_spacing = int(3 * scale)
                        text_h = level_text_surf.get_height()
                        total_content_h = top_h + inner_spacing + text_h
                        block_y = row_y + (row_height - total_content_h) // 2
                        self.screen.blit(logo_hoone, (block_left_x, block_y))
                        score_y = block_y + (logo_hoone.get_height() - score_hoone_surf.get_height()) // 2 + int(6 * scale)
                        self.screen.blit(score_hoone_surf, (block_left_x + logo_hoone.get_width() + spacing, score_y))
                        text_x = block_left_x + (logo_hoone.get_width() - level_text_surf.get_width()) // 2
                        self.screen.blit(level_text_surf, (text_x, block_y + top_h + inner_spacing))
                    else:
                        no_logo_text = tiny_font.render(tr("Débutant"), True, (150, 150, 150))
                        fallback_spacing = int(2 * scale)
                        fallback_total_h = no_logo_text.get_height() + fallback_spacing + score_hoone_surf.get_height()
                        fallback_y = row_y + (row_height - fallback_total_h) // 2
                        self.screen.blit(no_logo_text, (col_hoone_center - no_logo_text.get_width() // 2, fallback_y))
                        self.screen.blit(score_hoone_surf, (col_hoone_center - score_hoone_surf.get_width() // 2, fallback_y + no_logo_text.get_height() + fallback_spacing))

                    # Highscore
                    ppd_hs_val = average_ppd(p_st, "highscore")
                    score_hs_surf = small_font.render(f"{ppd_hs_val:.2f}".replace('.', ','), True, (0, 220, 255))
                    level_text_hs_surf = shrink(tiny_font.render(level_label(get_level_from_ppd(ppd_hs_val)), True, (180, 190, 210)), col_w)
                    logo_hs = get_player_logo(player_name, scale, game_type="highscore", all_players_data=all_data)
                    if ppd_hs_val == 0.0:
                        logo_hs = None
                    if logo_hs:
                        spacing = int(6 * scale)
                        combined_w = logo_hs.get_width() + spacing + score_hs_surf.get_width()
                        block_left_x = col_highscore_center - combined_w // 2
                        top_h = max(logo_hs.get_height(), score_hs_surf.get_height())
                        inner_spacing = int(3 * scale)
                        text_h = level_text_hs_surf.get_height()
                        total_content_h = top_h + inner_spacing + text_h
                        block_y = row_y + (row_height - total_content_h) // 2
                        self.screen.blit(logo_hs, (block_left_x, block_y))
                        score_y = block_y + (logo_hs.get_height() - score_hs_surf.get_height()) // 2 + int(6 * scale)
                        self.screen.blit(score_hs_surf, (block_left_x + logo_hs.get_width() + spacing, score_y))
                        text_x = block_left_x + (logo_hs.get_width() - level_text_hs_surf.get_width()) // 2
                        self.screen.blit(level_text_hs_surf, (text_x, block_y + top_h + inner_spacing))
                    else:
                        self.screen.blit(score_hs_surf, (col_highscore_center - score_hs_surf.get_width() // 2, row_y + (row_height - score_hs_surf.get_height()) // 2))

                    # Cricket
                    mpr_val = p_st.get('moyenne_mpr_cricket', p_st.get('mpr_moyen_cricket', 0.0))
                    score_cricket_surf = small_font.render(f"{mpr_val:.2f}".replace('.', ','), True, (0, 220, 255))
                    level_text_c_surf = shrink(tiny_font.render(level_label(get_level_from_mpr(mpr_val)), True, (180, 190, 210)), col_w)
                    logo_cricket = get_player_logo(player_name, scale, game_type="cricket", all_players_data=all_data)
                    if mpr_val == 0.0:
                        logo_cricket = None
                    if logo_cricket:
                        spacing = int(6 * scale)
                        combined_w = logo_cricket.get_width() + spacing + score_cricket_surf.get_width()
                        block_left_x = col_cricket_center - combined_w // 2
                        top_h = max(logo_cricket.get_height(), score_cricket_surf.get_height())
                        inner_spacing = int(3 * scale)
                        text_h = level_text_c_surf.get_height()
                        total_content_h = top_h + inner_spacing + text_h
                        block_y = row_y + (row_height - total_content_h) // 2
                        self.screen.blit(logo_cricket, (block_left_x, block_y))
                        score_y = block_y + (logo_cricket.get_height() - score_cricket_surf.get_height()) // 2 + int(6 * scale)
                        self.screen.blit(score_cricket_surf, (block_left_x + logo_cricket.get_width() + spacing, score_y))
                        text_x = block_left_x + (logo_cricket.get_width() - level_text_c_surf.get_width()) // 2
                        self.screen.blit(level_text_c_surf, (text_x, block_y + top_h + inner_spacing))
                    else:
                        self.screen.blit(score_cricket_surf, (col_cricket_center - score_cricket_surf.get_width() // 2, row_y + (row_height - score_cricket_surf.get_height()) // 2))

                    # Mickey
                    mpr_m_val = p_st.get('moyenne_mpr_mickey', p_st.get('mpr_moyen_mickey', 0.0))
                    score_mickey_surf = small_font.render(f"{mpr_m_val:.2f}".replace('.', ','), True, (0, 220, 255))
                    level_text_m_surf = shrink(tiny_font.render(level_label(get_level_from_mpr(mpr_m_val)), True, (180, 190, 210)), col_w)
                    logo_mickey = get_player_logo(player_name, scale, game_type="mickey", all_players_data=all_data)
                    if mpr_m_val == 0.0:
                        logo_mickey = None
                    if logo_mickey:
                        spacing = int(6 * scale)
                        combined_w = logo_mickey.get_width() + spacing + score_mickey_surf.get_width()
                        block_left_x = col_mickey_center - combined_w // 2
                        top_h = max(logo_mickey.get_height(), score_mickey_surf.get_height())
                        inner_spacing = int(3 * scale)
                        text_h = level_text_m_surf.get_height()
                        total_content_h = top_h + inner_spacing + text_h
                        block_y = row_y + (row_height - total_content_h) // 2
                        self.screen.blit(logo_mickey, (block_left_x, block_y))
                        score_y = block_y + (logo_mickey.get_height() - score_mickey_surf.get_height()) // 2 + int(6 * scale)
                        self.screen.blit(score_mickey_surf, (block_left_x + logo_mickey.get_width() + spacing, score_y))
                        text_x = block_left_x + (logo_mickey.get_width() - level_text_m_surf.get_width()) // 2
                        self.screen.blit(level_text_m_surf, (text_x, block_y + top_h + inner_spacing))
                    else:
                        self.screen.blit(score_mickey_surf, (col_mickey_center - score_mickey_surf.get_width() // 2, row_y + (row_height - score_mickey_surf.get_height()) // 2))

                    if hub_players:
                        hub_loading = self.draw_hub_cell(player_name, hub_players, col_hub_center, col_w, row_y, row_height,
                                                         scale, bold_font, tiny_font) or hub_loading

                    row_y += row_height + int(8 * scale)

                if total_players > max_visible_items:
                    scroll_info = f"({self.selected_index + 1} / {total_players})"
                    scroll_surf = footer_font.render(scroll_info, True, (120, 130, 150))
                    scroll_rect = scroll_surf.get_rect(center=(width // 2, height - int(95 * scale)))
                    self.screen.blit(scroll_surf, scroll_rect)

            btn_cancel_rect = None
            btn_conf_rect = None
            merge_target_rects = []

            if screen_state == "INFO_POPUP":
                overlay = pygame.Surface((width, height), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 190))
                self.screen.blit(overlay, (0, 0))

                box_w = int(1240 * scale)
                box_h = int(720 * scale)
                box_x = (width - box_w) // 2
                box_y = (height - box_h) // 2
                box_rect = pygame.Rect(box_x, box_y, box_w, box_h)

                cshapes.rect(self.screen, (25, 32, 48), box_rect, border_radius=12)
                cshapes.rect(self.screen, (0, 220, 255), box_rect, 3, border_radius=12)

                p_content = next((v for k, v in all_data.items() if k.strip().lower() == player_target.strip().lower()), {})
                p_st = p_content.get("stats", {}) if isinstance(p_content, dict) else {}

                user_ppd_hoone = average_ppd(p_st, "ho-one")
                user_ppd_hs = average_ppd(p_st, "highscore")
                user_mpr_cricket = p_st.get('moyenne_mpr_cricket', p_st.get('mpr_moyen_cricket', 0.0))
                user_mpr_mickey = p_st.get('moyenne_mpr_mickey', p_st.get('mpr_moyen_mickey', 0.0))

                lvl_hoone = get_level_from_ppd(user_ppd_hoone)
                lvl_hs = get_level_from_ppd(user_ppd_hs)
                lvl_cricket = get_level_from_mpr(user_mpr_cricket)
                lvl_mickey = get_level_from_mpr(user_mpr_mickey)

                name_hoone = level_text(NAMES_LEVELS.get(lvl_hoone, "Débutant"))
                name_hs = level_text(NAMES_LEVELS.get(lvl_hs, "Débutant"))
                name_cricket = level_text(NAMES_LEVELS.get(lvl_cricket, "Débutant"))
                name_mickey = level_text(NAMES_LEVELS.get(lvl_mickey, "Débutant"))

                info_title = shrink(confirm_font.render(tr("TABLEAU DES NIVEAUX - PROFIL DE {player}", player=player_target.upper()), True, (255, 220, 50)), box_w - int(30 * scale))
                self.screen.blit(info_title, info_title.get_rect(center=(box_x + box_w // 2, box_y + int(25 * scale))))

                sub_title_font = cfonts.font(int(15 * scale), bold=True) if hasattr(cfonts, 'font') else pygame.font.Font(None, 18)

                sub_col_w = int(270 * scale)
                col_gap = int(10 * scale)
                block_w = (sub_col_w * 2) + col_gap

                total_content_w = (block_w * 2) + int(40 * scale)
                start_x_blocks = box_x + (box_w - total_content_w) // 2

                main_col1_x = start_x_blocks
                main_col2_x = main_col1_x + block_w + int(40 * scale)

                frame_padding = int(10 * scale)
                frame_y = box_y + int(52 * scale)
                frame_h = int(605 * scale)
                frame_rect1 = pygame.Rect(main_col1_x - frame_padding, frame_y, block_w + (frame_padding * 2), frame_h)
                frame_rect2 = pygame.Rect(main_col2_x - frame_padding, frame_y, block_w + (frame_padding * 2), frame_h)

                cshapes.rect(self.screen, (0, 220, 255), frame_rect1, 2, border_radius=8)
                cshapes.rect(self.screen, (0, 220, 255), frame_rect2, 2, border_radius=8)

                head1 = shrink(sub_title_font.render(tr("Points Par Flèche (PPD)"), True, (0, 220, 255)), block_w)
                head2 = shrink(sub_title_font.render(tr("Mark Per Round (MPR)"), True, (0, 220, 255)), block_w)

                self.screen.blit(head1, (main_col1_x + (block_w - head1.get_width()) // 2, box_y + int(60 * scale)))
                self.screen.blit(head2, (main_col2_x + (block_w - head2.get_width()) // 2, box_y + int(60 * scale)))

                subhead_hoone = shrink(tiny_font.render(f"Ho-one - {tr('Nv')} {lvl_hoone} : {user_ppd_hoone:.2f} - {name_hoone}", True, (255, 200, 50)), sub_col_w - int(6 * scale))
                subhead_hs = shrink(tiny_font.render(f"Highscore - {tr('Nv')} {lvl_hs} : {user_ppd_hs:.2f} - {name_hs}", True, (255, 200, 50)), sub_col_w - int(6 * scale))
                subhead_cricket = shrink(tiny_font.render(f"Cricket - {tr('Nv')} {lvl_cricket} : {user_mpr_cricket:.2f} - {name_cricket}", True, (255, 200, 50)), sub_col_w - int(6 * scale))
                subhead_mickey = shrink(tiny_font.render(f"Mickey - {tr('Nv')} {lvl_mickey} : {user_mpr_mickey:.2f} - {name_mickey}", True, (255, 200, 50)), sub_col_w - int(6 * scale))

                col_hoone_x = main_col1_x
                col_hs_x = main_col1_x + sub_col_w + col_gap
                col_cricket_x = main_col2_x
                col_mickey_x = main_col2_x + sub_col_w + col_gap

                self.screen.blit(subhead_hoone, (col_hoone_x + (sub_col_w - subhead_hoone.get_width()) // 2, box_y + int(85 * scale)))
                self.screen.blit(subhead_hs, (col_hs_x + (sub_col_w - subhead_hs.get_width()) // 2, box_y + int(85 * scale)))
                self.screen.blit(subhead_cricket, (col_cricket_x + (sub_col_w - subhead_cricket.get_width()) // 2, box_y + int(85 * scale)))
                self.screen.blit(subhead_mickey, (col_mickey_x + (sub_col_w - subhead_mickey.get_width()) // 2, box_y + int(85 * scale)))

                list_area_y = box_y + int(115 * scale)
                list_area_h = int(530 * scale)

                old_clip = self.screen.get_clip()
                clip_rect = pygame.Rect(box_x + int(15 * scale), list_area_y, box_w - int(30 * scale), list_area_h)
                self.screen.set_clip(clip_rect)

                is_blink = (pygame.time.get_ticks() // 300) % 2 == 0
                row_h = int(34 * scale)

                def draw_sub_column(start_x, thresholds, user_lvl):
                    for lvl in range(1, 31):
                        ry = list_area_y + (lvl - 1) * row_h - self.popup_scroll_offset
                        r_box = pygame.Rect(start_x, ry, sub_col_w, row_h - int(4 * scale))

                        is_current = (lvl == user_lvl)
                        if is_current:
                            if is_blink:
                                row_bg = (70, 110, 160)
                                border_col = (255, 220, 50)
                            else:
                                row_bg = (40, 60, 95)
                                border_col = (0, 255, 150)
                        else:
                            row_bg = (32, 40, 56) if lvl % 2 == 0 else (28, 35, 48)
                            border_col = (50, 65, 90)

                        cshapes.rect(self.screen, row_bg, r_box, border_radius=4)
                        cshapes.rect(self.screen, border_col, r_box, 1, border_radius=4)

                        lvl_label = f"{tr('Niv')} {lvl:2d} :"
                        seuil_str = thresholds[lvl - 1]
                        rank_title = level_text(NAMES_LEVELS.get(lvl, "Amateur"))

                        line_str = f"{lvl_label} {seuil_str} {rank_title}"
                        line_txt = shrink(small_font.render(line_str, True, (255, 255, 255) if not is_current else (255, 230, 100)),
                                          sub_col_w - int(40 * scale))

                        text_y = r_box.y + (r_box.height - line_txt.get_height()) // 2
                        self.screen.blit(line_txt, (r_box.x + int(6 * scale), text_y))

                        logo_filename = f"{lvl}.png"
                        logo_path = os.path.join(BASE_DIR, "images_trophees", "logos", logo_filename)
                        if os.path.exists(logo_path):
                            try:
                                l_img = pygame.image.load(logo_path).convert_alpha()
                                target_h = int(18 * scale)
                                target_w = int(target_h * (136 / 52))
                                l_img = pygame.transform.smoothscale(l_img, (target_w, target_h))
                                text_end_x = r_box.x + int(6 * scale) + line_txt.get_width() + int(4 * scale)
                                logo_y = r_box.y + (r_box.height - target_h) // 2
                                self.screen.blit(l_img, (text_end_x, logo_y))
                            except Exception:
                                pass

                draw_sub_column(col_hoone_x, ppd_thresholds_list, lvl_hoone)
                draw_sub_column(col_hs_x, ppd_thresholds_list, lvl_hs)
                draw_sub_column(col_cricket_x, mpr_thresholds_list, lvl_cricket)
                draw_sub_column(col_mickey_x, mpr_thresholds_list, lvl_mickey)

                self.screen.set_clip(old_clip)

            elif screen_state == "SELECT_MERGE_TARGET":
                overlay = pygame.Surface((width, height), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 175))
                self.screen.blit(overlay, (0, 0))

                box_w = int(680 * scale)
                box_h = int(520 * scale)
                box_x = (width - box_w) // 2
                box_y = (height - box_h) // 2
                box_rect = pygame.Rect(box_x, box_y, box_w, box_h)

                cshapes.rect(self.screen, (30, 38, 54), box_rect, border_radius=12)
                cshapes.rect(self.screen, (0, 220, 255), box_rect, 3, border_radius=12)

                m_title = confirm_font.render(tr("FUSIONNER '{player}' AVEC :", player=player_target.upper()), True, (255, 220, 50))
                self.screen.blit(m_title, m_title.get_rect(center=(box_x + box_w // 2, box_y + int(32 * scale))))

                if not merge_candidates:
                    empty_surf = text_font.render(tr("Aucun autre joueur disponible."), True, (220, 100, 100))
                    self.screen.blit(empty_surf, empty_surf.get_rect(center=(box_x + box_w // 2, box_y + box_h // 2)))
                else:
                    max_m_vis = 6
                    m_start = 0
                    if len(merge_candidates) > max_m_vis:
                        m_start = max(0, min(merge_target_index - (max_m_vis // 2), len(merge_candidates) - max_m_vis))
                    m_end = min(m_start + max_m_vis, len(merge_candidates))

                    item_w = int(560 * scale)
                    item_h = int(52 * scale)
                    item_x = box_x + (box_w - item_w) // 2
                    cur_y = box_y + int(75 * scale)

                    for i in range(m_start, m_end):
                        cand_name = merge_candidates[i]
                        is_sel = (i == merge_target_index)
                        ir = pygame.Rect(item_x, cur_y, item_w, item_h)
                        merge_target_rects.append((ir, i))

                        bg_c = (60, 90, 140) if is_sel else (40, 48, 66)
                        bd_c = (0, 220, 255) if is_sel else (70, 85, 110)
                        cshapes.rect(self.screen, bg_c, ir, border_radius=8)
                        cshapes.rect(self.screen, bd_c, ir, int(2.5 * scale) if is_sel else 1, border_radius=8)

                        c_surf = bold_font.render(cand_name.upper(), True, (255, 255, 255) if is_sel else (200, 210, 225))
                        self.screen.blit(c_surf, c_surf.get_rect(center=ir.center))
                        cur_y += item_h + int(8 * scale)

                hint_m = small_font.render(tr("HAUT/BAS : Choisir | ENTRÉE : Valider | ÉCHAP : Annuler"), True, (170, 185, 210))
                self.screen.blit(hint_m, hint_m.get_rect(center=(box_x + box_w // 2, box_y + box_h - int(25 * scale))))

            elif screen_state == "CONFIRM_DELETE":
                overlay = pygame.Surface((width, height), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 160))
                self.screen.blit(overlay, (0, 0))

                box_w = int(600 * scale)
                box_h = int(250 * scale)
                box_x = (width - box_w) // 2
                box_y = (height - box_h) // 2
                box_rect = pygame.Rect(box_x, box_y, box_w, box_h)

                cshapes.rect(self.screen, (35, 42, 60), box_rect, border_radius=12)
                cshapes.rect(self.screen, (220, 80, 80), box_rect, 3, border_radius=12)

                msg_text = tr("Effacer le joueur '{player}' ?", player=player_target) if player_target else tr("Effacer le joueur ?")
                msg_surf = confirm_font.render(msg_text, True, (255, 255, 255))
                self.screen.blit(msg_surf, (box_x + (box_w - msg_surf.get_width()) // 2, box_y + int(35 * scale)))

                sub_msg = small_font.render(tr("Cette action est irréversible (stats & trophées perdus)."), True, (200, 180, 180))
                self.screen.blit(sub_msg, (box_x + (box_w - sub_msg.get_width()) // 2, box_y + int(75 * scale)))

                btn_w = int(220 * scale)
                btn_h = int(50 * scale)
                btn_y = box_y + int(145 * scale)

                btn_cancel_rect = pygame.Rect(box_x + int(50 * scale), btn_y, btn_w, btn_h)
                c_bg = (70, 85, 110) if confirm_choice == 0 else (45, 55, 75)
                c_border = (120, 160, 220) if confirm_choice == 0 else (70, 85, 110)
                cshapes.rect(self.screen, c_bg, btn_cancel_rect, border_radius=8)
                cshapes.rect(self.screen, c_border, btn_cancel_rect, 2, border_radius=8)
                txt_cancel = bold_font.render(tr("ANNULER"), True, (255, 255, 255))
                self.screen.blit(txt_cancel, txt_cancel.get_rect(center=btn_cancel_rect.center))

                btn_conf_rect = pygame.Rect(box_x + box_w - btn_w - int(50 * scale), btn_y, btn_w, btn_h)
                f_bg = (200, 60, 60) if confirm_choice == 1 else (120, 40, 40)
                f_border = (255, 120, 120) if confirm_choice == 1 else (180, 60, 60)
                cshapes.rect(self.screen, f_bg, btn_conf_rect, border_radius=8)
                cshapes.rect(self.screen, f_border, btn_conf_rect, 2, border_radius=8)
                txt_conf = bold_font.render(tr("EFFACER"), True, (255, 255, 255))
                self.screen.blit(txt_conf, txt_conf.get_rect(center=btn_conf_rect.center))

            elif screen_state == "CONFIRM_MERGE":
                overlay = pygame.Surface((width, height), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 160))
                self.screen.blit(overlay, (0, 0))

                box_w = int(750 * scale)
                box_h = int(260 * scale)
                box_x = (width - box_w) // 2
                box_y = (height - box_h) // 2
                box_rect = pygame.Rect(box_x, box_y, box_w, box_h)

                cshapes.rect(self.screen, (35, 42, 60), box_rect, border_radius=12)
                cshapes.rect(self.screen, (100, 180, 255), box_rect, 3, border_radius=12)

                msg_text = tr("pseudo : {player} va être fusionné", player=player_target)
                msg_surf = confirm_font.render(msg_text, True, (255, 255, 255))
                self.screen.blit(msg_surf, (box_x + (box_w - msg_surf.get_width()) // 2, box_y + int(30 * scale)))

                msg_text2 = tr("avec pseudo : {player}", player=target_base_name)
                msg_surf2 = confirm_font.render(msg_text2, True, (0, 220, 255))
                self.screen.blit(msg_surf2, (box_x + (box_w - msg_surf2.get_width()) // 2, box_y + int(70 * scale)))

                btn_w = int(220 * scale)
                btn_h = int(50 * scale)
                btn_y = box_y + int(155 * scale)

                btn_cancel_rect = pygame.Rect(box_x + int(50 * scale), btn_y, btn_w, btn_h)
                c_bg = (70, 85, 110) if confirm_choice == 0 else (45, 55, 75)
                c_border = (120, 160, 220) if confirm_choice == 0 else (70, 85, 110)
                cshapes.rect(self.screen, c_bg, btn_cancel_rect, border_radius=8)
                cshapes.rect(self.screen, c_border, btn_cancel_rect, 2, border_radius=8)
                txt_cancel = bold_font.render(tr("ANNULER"), True, (255, 255, 255))
                self.screen.blit(txt_cancel, txt_cancel.get_rect(center=btn_cancel_rect.center))

                btn_conf_rect = pygame.Rect(box_x + box_w - btn_w - int(50 * scale), btn_y, btn_w, btn_h)
                f_bg = (60, 160, 100) if confirm_choice == 1 else (40, 100, 60)
                f_border = (120, 220, 160) if confirm_choice == 1 else (60, 140, 90)
                cshapes.rect(self.screen, f_bg, btn_conf_rect, border_radius=8)
                cshapes.rect(self.screen, f_border, btn_conf_rect, 2, border_radius=8)
                txt_conf = bold_font.render(tr("FUSIONNER"), True, (255, 255, 255))
                self.screen.blit(txt_conf, txt_conf.get_rect(center=btn_conf_rect.center))

            footer_text_str = tr("HAUT/BAS : Joueur | GAUCHE/DROITE : Boutons | ENTRÉE (nextplayer) : Valider | M (+) : Fusion | S (-) : Supprimer | ÉCHAP : Quitter")
            if screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE"):
                footer_text_str = tr("GAUCHE/DROITE : Choisir | ENTRÉE : Valider | ÉCHAP : Annuler")
            elif screen_state == "SELECT_MERGE_TARGET":
                footer_text_str = tr("HAUT/BAS : Choisir la cible | ENTRÉE : Confirmer | ÉCHAP : Annuler")
            elif screen_state == "INFO_POPUP":
                footer_text_str = tr("HAUT/BAS : Défiler le tableau | DROITE (ou ÉCHAP) : Fermer le popup")

            action_rects = {}
            navigable_buttons = ["back"]
            buttons_h = int(44 * scale)
            buttons_y = height - buttons_h - int(14 * scale)
            if screen_state == "NORMAL":
                action_rects['back'] = draw_button(
                    self.screen,
                    (int(30 * scale), buttons_y, int(180 * scale), buttons_h),
                    tr("Retour"),
                    footer_font,
                    chosen=(focused_button == "back"),
                )
                if total_players > 0:
                    button_w = int(180 * scale)
                    session_w = int(210 * scale)
                    right = width - int(30 * scale)

                    for name, text in (('delete', tr("Supprimer")), ('merge', tr("Fusionner")), ('info', tr("Infos joueur"))):
                        right -= button_w
                        action_rects[name] = draw_button(
                            self.screen,
                            (right, buttons_y, button_w, buttons_h),
                            text,
                            footer_font,
                            chosen=(focused_button == name),
                        )
                        right -= int(10 * scale)

                    right -= session_w
                    session_rect = pygame.Rect(right, buttons_y, session_w, buttons_h)
                    action_rects['session'] = session_rect
                    s_label = tr("Statistiques") if session_has_data else tr("stats ; jouer 1 partie")
                    draw_button(
                        self.screen,
                        session_rect,
                        s_label,
                        footer_font,
                        chosen=(focused_button == "session"),
                    )

                    navigable_buttons = ["back", "session", "info", "merge", "delete"]

            if focused_button not in navigable_buttons:
                focused_button = None

            if screen_state == "NORMAL":
                room = pygame.Rect(int(20 * scale), buttons_y - int(6 * scale) - int(34 * scale), width - int(40 * scale), int(34 * scale))
            else:
                room = pygame.Rect(int(20 * scale), height - int(52 * scale), width - int(40 * scale), int(34 * scale))
            footer_rect = fit_text(footer_font.render(footer_text_str, True, (150, 150, 150)), room, smallest=0.3)
            if footer_rect is not None:
                self.screen.blit(pygame.transform.smoothscale(footer_font.render(footer_text_str, True, (150, 150, 150)), footer_rect.size), footer_rect)

            pygame.display.flip()

            action_pressed = None
            navigation = 0
            horizontal_nav = 0
            trigger_session_action = False
            trigger_delete_popup = False
            trigger_merge_popup = False
            toggle_info_popup = False
            popup_scroll_change = 0
            merge_nav = 0
            merge_confirm_target = False
            clicks = []

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "QUIT", None
                elif event.type == pygame.MOUSEWHEEL:
                    if screen_state == "INFO_POPUP":
                        self.popup_scroll_offset -= event.y * 30
                        if self.popup_scroll_offset < 0:
                            self.popup_scroll_offset = 0
                        max_s = max(0, (30 * int(34 * scale)) - int(490 * scale))
                        if self.popup_scroll_offset > max_s:
                            self.popup_scroll_offset = max_s
                    elif screen_state == "SELECT_MERGE_TARGET" and len(merge_candidates) > 0:
                        merge_target_index = (merge_target_index - event.y) % len(merge_candidates)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    clicks.append(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE", "INFO_POPUP", "SELECT_MERGE_TARGET"):
                            screen_state = "NORMAL"
                        elif focused_button is not None:
                            focused_button = None
                        else:
                            return "QUIT", None
                    elif event.key == pygame.K_DOWN:
                        if screen_state == "NORMAL":
                            focused_button = None
                            navigation = 1
                        elif screen_state == "INFO_POPUP":
                            popup_scroll_change = int(170 * scale)
                        elif screen_state == "SELECT_MERGE_TARGET":
                            merge_nav = 1
                    elif event.key == pygame.K_UP:
                        if screen_state == "NORMAL":
                            focused_button = None
                            navigation = -1
                        elif screen_state == "INFO_POPUP":
                            popup_scroll_change = int(-170 * scale)
                        elif screen_state == "SELECT_MERGE_TARGET":
                            merge_nav = -1
                    elif event.key == pygame.K_RIGHT:
                        if screen_state == "NORMAL":
                            horizontal_nav = 1
                        elif screen_state == "INFO_POPUP":
                            screen_state = "NORMAL"
                        elif screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE"):
                            horizontal_nav = 1
                    elif event.key == pygame.K_LEFT:
                        if screen_state == "NORMAL":
                            horizontal_nav = -1
                        elif screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE"):
                            horizontal_nav = -1
                    elif event.key == pygame.K_RETURN:
                        if screen_state == "INFO_POPUP":
                            screen_state = "NORMAL"
                        elif screen_state == "SELECT_MERGE_TARGET":
                            merge_confirm_target = True
                        elif screen_state == "NORMAL" and focused_button is not None:
                            if focused_button == "session":
                                trigger_session_action = True
                            elif focused_button == "back":
                                return "QUIT", None
                            elif focused_button == "info":
                                toggle_info_popup = True
                                self.popup_scroll_offset = 0
                            elif focused_button == "merge":
                                trigger_merge_popup = True
                            elif focused_button == "delete":
                                trigger_delete_popup = True
                        else:
                            action_pressed = "SELECT"
                    elif event.key == pygame.K_s:
                        if screen_state == "NORMAL" and total_players > 0:
                            trigger_delete_popup = True
                    elif event.key in (pygame.K_f, pygame.K_m):
                        if screen_state == "NORMAL" and total_players > 0:
                            trigger_merge_popup = True

            if self.rpi and hasattr(self.rpi, "listen_inputs"):
                try:
                    inp = self.rpi.listen_inputs(timeout=300) if hub_loading else self.rpi.listen_inputs()
                    if click_of(inp) is not None:
                        clicks.append(click_of(inp))
                    elif inp:
                        key_str = str(inp).strip()
                        if key_str in UP_KEYS:
                            if screen_state == "NORMAL":
                                focused_button = None
                                navigation = -1
                            elif screen_state == "INFO_POPUP":
                                popup_scroll_change = int(-170 * scale)
                            elif screen_state == "SELECT_MERGE_TARGET":
                                merge_nav = -1
                        elif key_str in DOWN_KEYS:
                            if screen_state == "NORMAL":
                                focused_button = None
                                navigation = 1
                            elif screen_state == "INFO_POPUP":
                                popup_scroll_change = int(170 * scale)
                            elif screen_state == "SELECT_MERGE_TARGET":
                                merge_nav = 1
                        elif key_str in RIGHT_KEYS:
                            if screen_state == "NORMAL":
                                horizontal_nav = 1
                            elif screen_state == "INFO_POPUP":
                                screen_state = "NORMAL"
                            elif screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE"):
                                horizontal_nav = 1
                        elif key_str in LEFT_KEYS:
                            if screen_state == "NORMAL":
                                horizontal_nav = -1
                            elif screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE"):
                                horizontal_nav = -1
                        elif key_str in ENTER_KEYS:
                            if screen_state == "INFO_POPUP":
                                screen_state = "NORMAL"
                            elif screen_state == "SELECT_MERGE_TARGET":
                                merge_confirm_target = True
                            elif screen_state == "NORMAL" and focused_button is not None:
                                if focused_button == "session":
                                    trigger_session_action = True
                                elif focused_button == "back":
                                    return "QUIT", None
                                elif focused_button == "info":
                                    toggle_info_popup = True
                                    self.popup_scroll_offset = 0
                                elif focused_button == "merge":
                                    trigger_merge_popup = True
                                elif focused_button == "delete":
                                    trigger_delete_popup = True
                            else:
                                action_pressed = "SELECT"
                        elif key_str in ESCAPE_KEYS:
                            if screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE", "INFO_POPUP", "SELECT_MERGE_TARGET"):
                                screen_state = "NORMAL"
                            elif focused_button is not None:
                                focused_button = None
                            else:
                                return "QUIT", None
                        elif key_str in DELETE_KEYS:
                            if screen_state == "NORMAL" and total_players > 0:
                                trigger_delete_popup = True
                        elif key_str in INSERT_KEYS:
                            if screen_state == "NORMAL" and total_players > 0:
                                trigger_merge_popup = True
                except Exception as e:
                    print("[ERREUR LISTEN_INPUTS] :", e)

            for mouse_pos in clicks:
                if screen_state == "NORMAL":
                    hit = next((name for name, rect in action_rects.items() if rect.collidepoint(mouse_pos)), None)
                    if hit == 'back':
                        focused_button = "back"
                        return "QUIT", None
                    if hit == 'session':
                        focused_button = "session"
                        trigger_session_action = True
                        continue
                    if hit == 'info':
                        focused_button = "info"
                        toggle_info_popup = True
                        self.popup_scroll_offset = 0
                        continue
                    if hit == 'merge':
                        focused_button = "merge"
                        trigger_merge_popup = True
                        continue
                    if hit == 'delete':
                        focused_button = "delete"
                        trigger_delete_popup = True
                        continue
                    for r_rect, r_idx in player_rects:
                        if r_rect.collidepoint(mouse_pos):
                            focused_button = None
                            if self.selected_index == r_idx:
                                action_pressed = "SELECT"
                            else:
                                self.selected_index = r_idx
                            break
                elif screen_state == "INFO_POPUP":
                    if btn_cancel_rect and btn_cancel_rect.collidepoint(mouse_pos):
                        screen_state = "NORMAL"
                elif screen_state == "SELECT_MERGE_TARGET":
                    for ir, m_idx in merge_target_rects:
                        if ir.collidepoint(mouse_pos):
                            merge_target_index = m_idx
                            target_base_name = merge_candidates[merge_target_index]
                            confirm_choice = 0
                            screen_state = "CONFIRM_MERGE"
                            break
                elif screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE"):
                    if btn_cancel_rect and btn_cancel_rect.collidepoint(mouse_pos):
                        screen_state = "NORMAL"
                    elif btn_conf_rect and btn_conf_rect.collidepoint(mouse_pos):
                        if screen_state == "CONFIRM_DELETE":
                            forget_player(player_target)
                            if self.selected_index >= len(players) - 1:
                                self.selected_index = max(0, len(players) - 2)
                        elif screen_state == "CONFIRM_MERGE":
                            join_players(player_target, target_base_name)
                        screen_state = "NORMAL"

            if trigger_session_action and screen_state == "NORMAL":
                if session_has_data:
                    return "EVENING_STATS", None
                else:
                    try:
                        if not pygame.mixer.get_init():
                            pygame.mixer.init()
                        plouf = pygame.mixer.Sound(os.path.join(os.getcwd(), "sounds", "plouf.ogg"))
                        plouf.set_volume(ctrophies.sound_volume())
                        plouf.play()
                    except Exception as e:
                        print("[ERREUR SON PLOUF] :", e)

            if popup_scroll_change != 0 and screen_state == "INFO_POPUP":
                self.popup_scroll_offset += popup_scroll_change
                if self.popup_scroll_offset < 0:
                    self.popup_scroll_offset = 0
                max_s = max(0, (30 * int(34 * scale)) - int(490 * scale))
                if self.popup_scroll_offset > max_s:
                    self.popup_scroll_offset = max_s

            if toggle_info_popup:
                if screen_state == "NORMAL":
                    screen_state = "INFO_POPUP"
                    player_target = players[self.selected_index]
                elif screen_state == "INFO_POPUP":
                    screen_state = "NORMAL"

            if trigger_delete_popup:
                screen_state = "CONFIRM_DELETE"
                player_target = players[self.selected_index]
                confirm_choice = 0

            if trigger_merge_popup:
                player_target = players[self.selected_index]
                merge_candidates = [p for p in players if p.strip().lower() != player_target.strip().lower()]
                merge_target_index = 0
                screen_state = "SELECT_MERGE_TARGET"

            if screen_state == "NORMAL":
                if horizontal_nav != 0 and navigable_buttons:
                    if focused_button not in navigable_buttons:
                        focused_button = navigable_buttons[0 if horizontal_nav > 0 else -1]
                    else:
                        idx_b = navigable_buttons.index(focused_button)
                        focused_button = navigable_buttons[(idx_b + horizontal_nav) % len(navigable_buttons)]

                if navigation != 0 and total_players > 0:
                    self.selected_index = (self.selected_index + navigation) % total_players

                if action_pressed == "SELECT" and total_players > 0:
                    chosen_player = players[self.selected_index]
                    return "SELECT", chosen_player

            elif screen_state == "SELECT_MERGE_TARGET":
                if merge_nav != 0 and len(merge_candidates) > 0:
                    merge_target_index = (merge_target_index + merge_nav) % len(merge_candidates)

                if merge_confirm_target:
                    if len(merge_candidates) > 0:
                        target_base_name = merge_candidates[merge_target_index]
                        confirm_choice = 0
                        screen_state = "CONFIRM_MERGE"
                    else:
                        screen_state = "NORMAL"

            elif screen_state in ("CONFIRM_DELETE", "CONFIRM_MERGE"):
                if horizontal_nav != 0:
                    confirm_choice = 1 - confirm_choice

                if action_pressed == "SELECT":
                    if confirm_choice == 1:
                        if screen_state == "CONFIRM_DELETE":
                            forget_player(player_target)
                            if self.selected_index >= len(players) - 1:
                                self.selected_index = max(0, len(players) - 2)
                        elif screen_state == "CONFIRM_MERGE":
                            join_players(player_target, target_base_name)
                    screen_state = "NORMAL"

            clock.tick(30)

        return "QUIT", None

# --- FONCTION PRINCIPALE ---
def main(rpi=None, translate=None, display=None, config=None, logs=None):
    global CONFIG, LOGS
    CONFIG, LOGS = config, logs
    set_translator(translate)
    if display is not None:
        # (le volume des sons : celui du jeu, même sans partie jouée depuis le lancement)
        ctrophies.init_trophy_display(display)
    screen = pygame.display.get_surface()
    if screen is None:
        screen = pygame.display.set_mode((1920, 1080), pygame.FULLSCREEN)

    pygame.display.set_caption("Gestionnaire de Trophées Fléchettes")

    current_state = "PLAYER_SELECT"
    active_player = None
    active_category = None
    running = True

    while running:
        if current_state == "PLAYER_SELECT":
            selector = PlayerSelectionScreen(screen, rpi=rpi)
            action, active_player = selector.run()

            if action == "SELECT" and active_player:
                current_state = "CATEGORY_SELECT"
            elif action == "EVENING_STATS":
                current_state = "EVENING_STATS"
            else:
                running = False

        elif current_state == "EVENING_STATS":
            evening_screen = EveningStatsScreen(screen, rpi=rpi, display=display)
            action = evening_screen.run()

            if action == "BACK":
                current_state = "PLAYER_SELECT"
            else:
                running = False

        elif current_state == "CATEGORY_SELECT":
            cat_selector = CategorySelectionScreen(screen, active_player, rpi=rpi)
            action, active_category = cat_selector.run()

            if action == "SELECT" and active_category:
                if active_category == "Statistiques":
                    current_state = "STATISTICS"
                else:
                    current_state = "TROPHIES"
            elif action == "BACK":
                current_state = "PLAYER_SELECT"
            else:
                running = False

        elif current_state == "STATISTICS":
            stats_screen = StatisticsScreen(screen, current_player=active_player, rpi=rpi)
            action = stats_screen.run()

            if action == "BACK":
                current_state = "CATEGORY_SELECT"
            else:
                running = False

        elif current_state == "TROPHIES":
            trophy_screen = TrophiesScreen(screen, current_player=active_player, category=active_category, rpi=rpi)
            action = trophy_screen.run()

            if action == "BACK":
                current_state = "CATEGORY_SELECT"
            else:
                running = False


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1024, 480))
    main()
    pygame.quit()
