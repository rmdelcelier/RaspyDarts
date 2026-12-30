# -*- coding: utf-8 -*-
"""
Fiesta : une suite de mini-jeux, d'après le jeu proposé par kekus22 (PR n° 13)
+ intégration des défis issus de Challenge.py (3 fléchettes + option 1 flèche)
+ barème positif +2 / +1 / 0 avec gestion des égalités
+ option penalty_mode : mode pénalité historique (+1, x2 dernière manche, x2 Diable, moins de points gagne)
+ tableau récapitulatif entre chaque manche (score de la manche + score réel cumulé).
"""

import random
import time
from functools import lru_cache
import pygame
from include import cplayer
from include import cfonts
from include import cgame

#
VERSION = '1.31'
# Its screens are drawn for a portrait screen too (not in the band 16:9 of include/cband.py)
PORTRAIT_READY = True
LOGO = 'Fiesta.png'  # Background image - relative to images folder
HEADERS = ['D1', 'D2', 'D3', 'Cible', 'Manche', 'Diable', 'Pts']  # Columns headers - Must be a string
OPTIONS = {'theme': 'default', 'max_round': 8, 'devil': True, 'devil_chance': 20, 'timing_games': True,
           'choose_game': False, 'drink_mode': False, 'include_challenge': True, 'three_darts_only': True,
           'penalty_mode': False}
NB_DARTS = 3
GAME_RECORDS = {'Points': 'DESC', 'Won Rounds': 'DESC', 'Devil Modes': 'DESC'}

# Points de manche (+2 / +1 / 0 par rang dense)
RANK_POINTS = {0: 2, 1: 1}
SOLO_WIN_POINTS = 2
LAST_ROUND_MULT = 2    # Derniere manche : multiplicateur (points ou penalites)

# Penalites (mode penalty_mode)
PENALTY = 1            # Points de penalite pour un perdant de manche
DEVIL_PENALTY_MULT = 2 # Devil mode : penalite doublee

WORST_SCORE = -10000   # Score "pire que tout" (fleche non lancee pour les jeux de timing)
RECAP_TIMEOUT = 8.0    # Duree max d'affichage du tableau recapitulatif entre manches (secondes)
BOMB_LED_BLINK_DURATION = 2.0  # Duree de clignotement des LED bombes avant extinction (secondes)

# Suites, voisins et multiples issus de Challenge.py
CHALLENGE_SUITES = [
    [1, 2, 3], [2, 3, 4], [3, 4, 5], [4, 5, 6], [5, 6, 7], [6, 7, 8],
    [7, 8, 9], [8, 9, 10], [9, 10, 11], [10, 11, 12], [11, 12, 13],
    [12, 13, 14], [13, 14, 15], [14, 15, 16], [15, 16, 17], [16, 17, 18],
    [17, 18, 19], [18, 19, 20]
]
CHALLENGE_VOISINS = [
    [1, 18, 4], [18, 4, 13], [4, 13, 6], [13, 6, 10], [6, 10, 15],
    [10, 15, 2], [15, 2, 17], [2, 17, 3], [17, 3, 19], [3, 19, 7],
    [19, 7, 16], [7, 16, 8], [16, 8, 11], [8, 11, 14], [11, 14, 9],
    [14, 9, 12], [9, 12, 5], [12, 5, 20]
]
CHALLENGE_MULTIPLES = {
    3: [3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60],
    4: [4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 60],
    5: [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60],
    6: [6, 12, 18, 24, 30, 36, 42, 48, 54, 60],
}
CHALLENGE_WHITE_HITS = {
    'S20', 'S18', 'S13', 'S10', 'S2', 'S3', 'S7', 'S8', 'S14', 'S12',
    'D1', 'D4', 'D6', 'D15', 'D17', 'D19', 'D16', 'D11', 'D9', 'D5',
    'T1', 'T4', 'T6', 'T15', 'T17', 'T19', 'T16', 'T11', 'T9', 'T5'
}
CHALLENGE_BLUE_HITS = {
    'S1', 'S4', 'S6', 'S15', 'S17', 'S19', 'S16', 'S11', 'S9', 'S5',
    'D20', 'D18', 'D13', 'D10', 'D2', 'D3', 'D7', 'D8', 'D14', 'D12',
    'T20', 'T18', 'T13', 'T10', 'T2', 'T3', 'T7', 'T8', 'T14', 'T12'
}

# Catalogue des mini-jeux
MINI_GAMES = {
    'PLEIN_CENTRE': {'name': 'PLEIN CENTRE', 'darts': 3, 'mode': 'low',
        'rule': "Touchez le Bull un maximum de fois (DB = 2)",
        'devil': "Seul le Double Bull compte"},
    'CHASSE_DOUBLES': {'name': 'CHASSE AUX DOUBLES', 'darts': 3, 'mode': 'low',
        'rule': "Touchez les doubles allumés : {targets}",
        'devil': "Un seul double valide : {targets}"},
    'CHASSE_TRIPLES': {'name': 'CHASSE AUX TRIPLES', 'darts': 3, 'mode': 'low',
        'rule': "Touchez les triples allumés : {targets}",
        'devil': "Un seul triple valide : {targets}"},
    'COUNT_UP_SANS_BULL': {'name': 'COUNT-UP SANS BULL', 'darts': 3, 'mode': 'low',
        'rule': "Count-Up, mais le Bull efface votre manche !",
        'devil': "Le Bull efface la manche et termine le tour"},
    'CIBLE_BALADEUSE': {'name': 'CIBLE BALADEUSE', 'darts': 3, 'mode': 'low',
        'rule': "Touchez le {target} (S = 1, D = 2, T = 3)",
        'devil': "Seuls le double et le triple du {target} comptent"},
    'ZONE_ROUGE': {'name': 'ZONE ROUGE', 'darts': 3, 'mode': 'fail',
        'rule': "Évitez les {count} segments rouges, la zone grandit !",
        'devil': "Évitez les {count} segments rouges, il n'en restera qu'un !"},
    'COUNT_UP': {'name': 'COUNT-UP', 'darts': 3, 'mode': 'low',
        'rule': "Marquez un maximum de points",
        'devil': "Les simples valent 0"},
    'COUNT_UP_CENTRE': {'name': 'COUNT-UP AU CENTRE', 'darts': 3, 'mode': 'low',
        'rule': "Près du centre = des points (DB 100, SB 80, T 50, S 40, D 10)",
        'devil': "Seuls les Bulls comptent"},
    'COUNT_UP_NUMERO': {'name': 'COUNT-UP DU {target}', 'darts': 3, 'mode': 'low',
        'rule': "Seul le {target} rapporte des points",
        'devil': "Seuls le double et le triple du {target} comptent"},
    'COUNT_UP_CHANCE': {'name': 'COUNT-UP DE LA CHANCE', 'darts': 3, 'mode': 'low',
        'rule': "Multiplicateur de cette fléchette : x{mult}",
        'devil': "Multiplicateur (risqué !) : x{mult}"},
    'COUNT_UP_BOULE_NEIGE': {'name': 'COUNT-UP BOULE DE NEIGE', 'darts': 3, 'mode': 'low',
        'rule': "Double, triple ou Bull doublent le multiplicateur : x{mult}",
        'devil': "Un simple casse la chaîne : x{mult}"},
    'COUNT_UP_VERT_ROUGE': {'name': 'COUNT-UP VERT OU ROUGE', 'darts': 3, 'mode': 'low',
        'rule': "Vert = des points en plus, rouge = des points en moins",
        'devil': "Rouge = deux fois plus de points en moins"},
    'PLUS_OU_MOINS': {'name': 'PLUS OU MOINS', 'darts': 3, 'mode': 'fail',
        'rule': "Faites {sign} {target} en 3 fléchettes",
        'devil': "Cible durcie : faites {sign} {devil_target}"},
    'CARROUSEL': {'name': 'CARROUSEL', 'darts': 3, 'mode': 'low',
        'rule': "Or x4 : {gold} / Bleu x2 : {blue}",
        'devil': "Or x4 : {gold} / Bleu x2 : {blue} / le reste x0"},
    'MACHINE_A_SOUS': {'name': 'MACHINE À SOUS', 'darts': 3, 'mode': 'low', 'timing': True,
        'rule': "Chaque fléchette fige un chiffre : unités, dizaines, centaines",
        'devil': "Les compteurs défilent plus vite !"},
    'CHRONO_ZERO': {'name': 'CHRONO ZÉRO', 'darts': 1, 'mode': 'low', 'timing': True,
        'rule': "Arrêtez le compteur au plus près de 0 sans dépasser !",
        'devil': "Compteur masqué dès 3 s !"},
    'ZONE_ECLAIR': {'name': 'ZONE ÉCLAIR', 'darts': 3, 'mode': 'low', 'timing': True,
        'rule': "Touchez la zone verte un maximum de fois, elle bouge toutes les 2 s",
        'devil': "Touchez la zone verte un maximum de fois, elle bouge chaque seconde"},
    'COUP_UNIQUE': {'name': 'COUP UNIQUE', 'darts': 1, 'mode': 'fail',
        'rule': "Une seule fléchette : touchez le {target}",
        'devil': "Une seule fléchette : double ou triple {target}"},
    'COUNT_UP_UNE_FLECHE': {'name': 'COUNT-UP UNE FLÈCHE', 'darts': 1, 'mode': 'low',
        'rule': "Une seule fléchette : un maximum de points",
        'devil': "Une seule fléchette : les simples valent 0"},
    'COUNT_UP_UNE_FLECHE_CENTRE': {'name': 'COUNT-UP UNE FLÈCHE AU CENTRE', 'darts': 1, 'mode': 'low',
        'rule': "Une seule fléchette, au plus près du centre",
        'devil': "Une seule fléchette : seuls les Bulls comptent"},
    # --- Défis (3 fléchettes) issus de Challenge.py ---
    'CHALLENGE_SUITE': {'name': 'DÉFI SUITE ({suite_label})', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Touchez les numéros de la suite : {suite_label}",
        'devil': "Touchez la suite dans l'ordre (prochain : {next_num})"},
    'CHALLENGE_VOISINS': {'name': 'DÉFI VOISINS ({voisin_label})', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Touchez les voisins allumés : {voisin_label}",
        'devil': "Les 3 voisins doivent être touchés sur cette manche !"},
    'CHALLENGE_MULTIPLE': {'name': 'DÉFI MULTIPLE DE {mult}', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Marquez un maximum de multiples de {mult}",
        'devil': "Seuls les Doubles, Triples ou Bull multiples de {mult} comptent"},
    'CHALLENGE_PARITE': {'name': 'DÉFI {parity}', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Marquez des points sur les nombres {parity}",
        'devil': "Nombres {parity} uniquement, Bull interdit !"},
    'CHALLENGE_COULEUR': {'name': 'DÉFI COULEUR {color_name}', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Marquez des points sur la zone {color_name}",
        'devil': "Seuls les Doubles et Triples de la zone {color_name} comptent"},
    'CHALLENGE_BOMBE': {'name': 'DÉFI BOMBE', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Évitez les 10 bombes et le Bull (clignotement 2 s) : +1 pt par cible sûre",
        'devil': "10 bombes ou Bull (clignotement 2 s) : score à 0 et fin du tour !"},
    'CHALLENGE_ANIMAL': {'name': 'DÉFI ANIMAL ({animal})', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Touchez le numéro de l'animal : {animal} (+1 pt)",
        'devil': "Seuls les Doubles et Triples du {animal} rapportent +1 pt !"},
    'CHALLENGE_777': {'name': 'DÉFI 777', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Approchez-vous de 777 sans dépasser ({start_777} -> {target_777}) : BUST = 0 pt",
        'devil': "Dépasser {target_777} = BUST (0 pt) et fin du tour !"},
    'CHALLENGE_SUP_INF': {'name': 'DÉFI ESCALIER {sup_inf_sign}', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Chaque fléchette doit être {sup_inf_label} la précédente",
        'devil': "Un échec remet le score de la manche à 0 !"},
    'CHALLENGE_FORTUNE_BASE': {'name': 'DÉFI FORTUNE x1/x2/x3', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Multiplicateurs par fléchette : x1 / x2 / x3",
        'devil': "Multiplicateurs x1 / x2 / x3, mais un 0 remet le score à 0 !"},
    'CHALLENGE_FORTUNE': {'name': 'DÉFI FORTUNE x5/x10/x15', 'darts': 3, 'mode': 'low', 'challenge': True,
        'rule': "Multiplicateurs par fléchette : x5 / x10 / x15",
        'devil': "Multiplicateurs x5 / x10 / x15, mais un 0 remet le score à 0 !"},
    'CHALLENGE_LIMITE': {'name': 'DÉFI {limit_sign} {limit_val}', 'darts': 3, 'mode': 'fail', 'challenge': True,
        'rule': "Faites {limit_sign} {limit_val} points en 3 fléchettes",
        'devil': "Faites {limit_sign} {limit_devil} points en 3 fléchettes"},
    'CHALLENGE_CIBLE_SCORE': {'name': 'DÉFI ENTRE {min_s} ET {max_s}', 'darts': 3, 'mode': 'fail', 'challenge': True,
        'rule': "Terminez entre {min_s} et {max_s} points en 3 fléchettes",
        'devil': "Zone resserrée : entre {devil_min} et {devil_max} points !"},
    'CHALLENGE_CHRONO_AVEUGLE': {'name': 'DÉFI CHRONO AVEUGLE', 'darts': 3, 'mode': 'low', 'timing': True, 'challenge': True,
        'rule': "3 flèches (10 s / flèche, masqué après 5 s) : cumul le plus faible, MISS = +2.000 s",
        'devil': "3 flèches (10 s / flèche, masqué après 3 s) : cumul le plus faible, MISS = +2.000 s"},
    # --- Défis (1 fléchette) issus de Challenge.py ---
    'CHALLENGE_1_FLECHE': {'name': 'DÉFI 1 FLÈCHE', 'darts': 1, 'mode': 'low', 'challenge': True,
        'rule': "1 fléchette : marquez un maximum de points",
        'devil': "1 fléchette : x2 sur un Simple, 0 sinon"},
    'CHALLENGE_1_BULL': {'name': 'DÉFI 1 FLÈCHE BULL', 'darts': 1, 'mode': 'low', 'challenge': True,
        'rule': "1 fléchette : visez le Bull (DB 100 / SB 50)",
        'devil': "1 fléchette : seul le Double Bull (100) compte"},
    'CHALLENGE_1_TRIPLE': {'name': 'DÉFI 1 FLÈCHE TRIPLE', 'darts': 1, 'mode': 'low', 'challenge': True,
        'rule': "1 fléchette : touchez n'importe quel Triple",
        'devil': "1 fléchette : visez le Triple 20"},
    'CHALLENGE_1_DOUBLE': {'name': 'DÉFI 1 FLÈCHE DOUBLE', 'darts': 1, 'mode': 'low', 'challenge': True,
        'rule': "1 fléchette : touchez n'importe quel Double",
        'devil': "1 fléchette : visez le Double 20"},
    'CHALLENGE_1_SIMPLE': {'name': 'DÉFI 1 FLÈCHE SIMPLE', 'darts': 1, 'mode': 'low', 'challenge': True,
        'rule': "1 fléchette : touchez n'importe quel Simple",
        'devil': "1 fléchette : visez le Simple 20"},
    'CHALLENGE_1_ANIMAL': {'name': 'DÉFI 1 FLÈCHE ANIMAL ({animal})', 'darts': 1, 'mode': 'low', 'challenge': True,
        'rule': "1 fléchette : touchez le {animal} (+1 pt)",
        'devil': "1 fléchette : Double ou Triple du {animal} (+1 pt)"},
    'CHALLENGE_1_CHRONO': {'name': 'DÉFI 1 FLÈCHE CHRONO', 'darts': 1, 'mode': 'low', 'timing': True, 'challenge': True,
        'rule': "1 fléchette : arrêtez le chrono au plus près de 0.00 s",
        'devil': "1 fléchette : chrono masqué après 3 s"},
}

# Solo : score minimum de la manche pour gagner +2 points (ou eviter la penalite en penalty_mode)
SOLO_GOALS = {
    'PLEIN_CENTRE': 1,
    'CHASSE_DOUBLES': 1,
    'CHASSE_TRIPLES': 1,
    'COUNT_UP_SANS_BULL': 60,
    'CIBLE_BALADEUSE': 2,
    'COUNT_UP': 60,
    'COUNT_UP_CENTRE': 130,
    'COUNT_UP_NUMERO': None,
    'COUNT_UP_CHANCE': 60,
    'COUNT_UP_BOULE_NEIGE': 100,
    'COUNT_UP_VERT_ROUGE': 30,
    'CARROUSEL': 80,
    'MACHINE_A_SOUS': 500,
    'CHRONO_ZERO': -50,
    'ZONE_ECLAIR': 2,
    'COUNT_UP_UNE_FLECHE': 20,
    'COUNT_UP_UNE_FLECHE_CENTRE': 50,
    'CHALLENGE_SUITE': 2,
    'CHALLENGE_VOISINS': 2,
    'CHALLENGE_MULTIPLE': 2,
    'CHALLENGE_PARITE': 40,
    'CHALLENGE_COULEUR': 40,
    'CHALLENGE_BOMBE': 2,
    'CHALLENGE_ANIMAL': 1,
    'CHALLENGE_777': 30,
    'CHALLENGE_SUP_INF': 2,
    'CHALLENGE_FORTUNE_BASE': 60,
    'CHALLENGE_FORTUNE': 250,
    'CHALLENGE_CHRONO_AVEUGLE': 120,
    'CHALLENGE_1_FLECHE': 20,
    'CHALLENGE_1_BULL': 50,
    'CHALLENGE_1_TRIPLE': 20,
    'CHALLENGE_1_DOUBLE': 20,
    'CHALLENGE_1_SIMPLE': 10,
    'CHALLENGE_1_ANIMAL': 1,
    'CHALLENGE_1_CHRONO': -60,
}

CENTER_POINTS = {'DB': 100, 'SB': 80, 'T': 50, 'S': 40, 'D': 10}
CHOICE_COLUMNS = 3  # Colonnes du menu de choix du mini-jeu
CHOICE_WIDTH = 0.72  # Taille de la fenetre du menu de choix (part de l'ecran)
CHOICE_HEIGHT = 0.78
CHOICE_BACK = 'BACK'  # Choix 'Retour' : la partie est abandonnee
SPEED_ZONE_SIZE = 3            # Zone éclair : nombre de segments cote a cote de la zone
SPEED_ZONE_PERIOD = 2          # La zone se deplace toutes les ... secondes
SPEED_ZONE_PERIOD_DEVIL = 1    # Idem en devil mode
SPEED_MAX_LIFE = 120           # La zone ne bouge plus au dela (securite)
OUT_START = 7                  # Zone rouge : segments OUT au depart
OUT_GROW = 1                   # Segments ajoutes a chaque flechette
OUT_START_DEVIL = 15           # Idem en devil mode (15, 17, 19 : il ne reste qu'un segment)
OUT_GROW_DEVIL = 2
SILENT_HIT_GAMES = ('CHRONO_ZERO', 'MACHINE_A_SOUS', 'CHALLENGE_CHRONO_AVEUGLE', 'CHALLENGE_1_CHRONO')
SILENT_HIT_SOUND = 'target_hit'
CHRONO_ZERO_DURATION = 10   # Compte a rebours du Chrono zéro / Défi chrono aveugle (secondes)
CHRONO_ZERO_HIDE = 5        # Le compteur est masque apres ce temps (secondes)
CHRONO_ZERO_HIDE_DEVIL = 3  # Idem en devil mode
CHRONO_ZERO_MAX_LIFE = 15   # Le compteur n'est plus dessine au dela (securite)
BLIND_MISS_PENALTY_CS = 2000  # Penalite MISS / depassement sur Defi chrono aveugle (2secs en centiemes)
DIGITS_SPEEDS = (2, 4, 6)  ### avant 4, 7, 12     # Machine à sous : chiffres par seconde (unites, dizaines, centaines)
DIGITS_DEVIL_FACTOR = 1.3  ### avant 1.5          # Devil mode : compteurs plus rapides
DIGITS_MAX_LIFE = 120       # Les compteurs ne sont plus dessines au dela (securite)
ANIMATION_TICK = 60         # Rafraichissement des animations (ms)


def rolling_digit(elapsed, index, devil=False):
    """
    Machine à sous : digit displayed after 'elapsed' seconds (index 0=units, 1=tens, 2=hundreds)
    """
    speed = DIGITS_SPEEDS[index] * (DIGITS_DEVIL_FACTOR if devil else 1)
    return int(elapsed * speed) % 10


# Zone éclair palette (dark glass panel, works with every theme)
CD_PANEL = (11, 17, 30)
CD_MINT = (52, 211, 153)
CD_MUTED = (148, 163, 184)

# LED console palette (dark screen in a steel frame, works with every theme)
LED_SCREEN = (5, 8, 13)
LED_LIME = (205, 255, 70)
LED_AMBER = (255, 186, 32)
LED_RED = (255, 72, 72)
LED_RED_DIM = (120, 34, 38)
LED_CYAN = (80, 220, 255)
LED_WHITE = (245, 247, 250)
LED_MUTED = (130, 140, 158)
STEEL_LIGHT = (214, 220, 230)
STEEL_DARK = (40, 45, 56)
LED_SKEW = 0.07         # Italic of the 7 segment digits (part of the digit height)
LED_GHOST = 0.10        # Brightness of the switched off segments
LED_RATIO = 0.56        # Digit width / digit height
CONSOLE_WIDTH = 0.38    # Console size (part of the screen)
CONSOLE_HEIGHT = 0.28
CONSOLE_TOP = 0.260     # Console top (part of the screen height) : below prediction, over player cards
BAR_LEDS = 20           # Chrono zéro : leds of the time bar

# Lit segments of each character
SEGMENTS = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd',
            '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', '-': 'g', ' ': ''}


def mix(color_a, color_b, amount):
    """
    Blend two (r, g, b) colours : amount 0 gives color_a, 1 gives color_b
    """
    return tuple(int(a + (b - a) * amount) for a, b in zip(color_a, color_b))


def rounded_panel(width, height, radius, fill, border=None, border_width=0, scale=3):
    """
    Rounded rectangle with an optional border, drawn big then scaled down (smooth corners).
    """
    big_w, big_h = width * scale, height * scale
    surface = pygame.Surface((big_w, big_h), pygame.SRCALPHA, 32)
    surface.fill(tuple(border or fill) + (0,))

    def shape(color, inset, rad):
        w, h = big_w - 2 * inset, big_h - 2 * inset
        pygame.draw.rect(surface, color, (inset + rad, inset, w - 2 * rad, h))
        pygame.draw.rect(surface, color, (inset, inset + rad, w, h - 2 * rad))
        for center_x in (inset + rad, inset + w - rad - 1):
            for center_y in (inset + rad, inset + h - rad - 1):
                pygame.draw.circle(surface, color, (center_x, center_y), rad)

    inset = 0
    if border:
        shape(tuple(border) + (255,), 0, radius * scale)
        inset = border_width * scale
    shape(tuple(fill) + (255,), inset, max(radius * scale - inset, 1))
    return pygame.transform.smoothscale(surface, (width, height))


def vertical_gradient(width, height, top, bottom):
    """
    Opaque surface going from colour 'top' to colour 'bottom'
    """
    surface = pygame.Surface((width, height), pygame.SRCALPHA, 32)
    for line in range(height):
        color = mix(top, bottom, line / max(height - 1, 1))
        pygame.draw.line(surface, color + (255,), (0, line), (width - 1, line))
    return surface


def rounded_mask(surface, radius):
    """
    Make the corners of a surface transparent (rounded rectangle).
    """
    mask = rounded_panel(surface.get_width(), surface.get_height(), max(int(radius), 1), (255, 255, 255), scale=2)
    surface.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return surface


def segment_polygons(width, height):
    """
    Polygons of the 7 segments of a digit drawn in a width x height box (slanted)
    """
    body = width - height * LED_SKEW
    half = body * 0.2 / 2
    gap = half * 0.28

    def slant(points):
        return [(pos_x + (height - pos_y) * LED_SKEW, pos_y) for pos_x, pos_y in points]

    def horizontal(pos_y):
        left, right = half + gap, body - half - gap
        return slant([(left, pos_y), (left + half, pos_y - half), (right - half, pos_y - half),
                      (right, pos_y), (right - half, pos_y + half), (left + half, pos_y + half)])

    def vertical(pos_x, top, bottom):
        return slant([(pos_x, top), (pos_x + half, top + half), (pos_x + half, bottom - half),
                      (pos_x, bottom), (pos_x - half, bottom - half), (pos_x - half, top + half)])

    middle = height / 2
    return {'a': horizontal(half), 'g': horizontal(middle), 'd': horizontal(height - half),
            'f': vertical(half, half + gap, middle - gap), 'b': vertical(body - half, half + gap, middle - gap),
            'e': vertical(half, middle + gap, height - half - gap),
            'c': vertical(body - half, middle + gap, height - half - gap)}


@lru_cache(maxsize=512)
def led_glyph(char, width, height, color, glow=True):
    """
    7 segment character ('0'-'9', '-', ' ', '.') with dim switched off segments and a soft halo.
    """
    scale = 3
    halo = max(int(height * 0.12), 2)
    full_w, full_h = width + 2 * halo, height + 2 * halo
    big = pygame.Surface((full_w * scale, full_h * scale), pygame.SRCALPHA, 32)
    big.fill(color + (0,))
    lit = big.copy()
    if char == '.':
        center = (int((halo + width * 0.35) * scale), int((halo + height - width * 0.32) * scale))
        for surface in (big, lit):
            pygame.draw.circle(surface, color + (255,), center, int(width * 0.32 * scale))
    else:
        off = mix(LED_SCREEN, color, LED_GHOST) + (255,)
        for name, points in segment_polygons(width * scale, height * scale).items():
            points = [(pos_x + halo * scale, pos_y + halo * scale) for pos_x, pos_y in points]
            if name in SEGMENTS.get(char, ''):
                pygame.draw.polygon(big, color + (255,), points)
                pygame.draw.polygon(lit, color + (255,), points)
            else:
                pygame.draw.polygon(big, off, points)
    image = pygame.transform.smoothscale(big, (full_w, full_h))
    if not glow:
        return fast(image)
    small = pygame.transform.smoothscale(lit, (max(int(full_w / 10), 1), max(int(full_h / 10), 1)))
    result = pygame.transform.smoothscale(small, (full_w, full_h))
    result.fill((255, 255, 255, 150), special_flags=pygame.BLEND_RGBA_MULT)
    result.blit(image, (0, 0))
    return fast(result)


def fast(surface):
    """
    Surface in the screen pixel format (faster blits on the Raspberry)
    """
    try:
        return surface.convert_alpha()
    except pygame.error:
        return surface


@lru_cache(maxsize=32)
def label_font(path, size):
    """
    Font of the console labels (kept in memory)
    """
    return cfonts.Font(path, max(int(size), 8))


class Overlay:
    """
    Animation drawn in the middle of the screen while the game waits for a dart.
    """
    def __init__(self, display, start, max_life):
        self.display = display
        self.start_time = start
        self.max_life = max_life
        # (the larger and the smaller side : the same box on a portrait screen as in landscape)
        self.width = int(max(display.res_x, display.res_y) / 3)
        self.height = int(min(display.res_x, display.res_y) / 4)
        self.pos_x = int((display.res_x - self.width) / 2)
        self.pos_y = int((display.res_y - self.height) / 2)
        self.background = display.colorset.get('game-bg') or (0, 0, 0)
        self.last_elapsed = None

    def draw(self, elapsed):
        """
        Draw the content of a frame (implemented by subclasses)
        """

    def paint_background(self, elapsed):
        """
        Draw the panel under the frame content (subclasses may replace it)
        """
        self.display.blit_rect(self.pos_x, self.pos_y, self.width, self.height,
                               self.background, border=4, Alpha=235)

    def frame(self):
        """
        Draw one frame. Return False when the animation is over
        """
        elapsed = time.monotonic() - self.start_time
        if elapsed > self.max_life:
            return False
        self.paint_background(elapsed)
        self.draw(elapsed)
        self.display.update_screen((self.pos_x, self.pos_y, self.width, self.height))
        self.last_elapsed = elapsed
        return True


class Console(Overlay):
    """
    LED console : steel frame, dark screen, title plate, 7 segment digits.
    """
    panels = {}

    def __init__(self, display, start, max_life, accent, title):
        super().__init__(display, start, max_life)
        self.width = min(int(max(display.res_x, display.res_y) * CONSOLE_WIDTH), int(display.res_x * 0.94))
        self.height = int(min(display.res_x, display.res_y) * CONSOLE_HEIGHT)
        self.pos_x = int((display.res_x - self.width) / 2)
        self.pos_y = int(display.res_y * CONSOLE_TOP)
        self.accent = accent
        self.title = title
        self.bezel = max(int(self.height * 0.055), 4)
        self.pad = max(int(self.height * 0.045), 3)
        self.plate_height = int(self.height * 0.14)
        self.label_height = int(self.height * 0.085)
        top = self.pos_y + self.bezel + self.pad + self.plate_height + self.pad
        self.content = pygame.Rect(self.pos_x + self.bezel + 2 * self.pad, top,
                                   self.width - 2 * (self.bezel + 2 * self.pad),
                                   self.pos_y + self.height - self.bezel - self.pad - top)
        self.font_path = console_font(display)
        self.panel = None
        try:
            key = (self.width, self.height, accent, title, self.font_path)
            if key not in Console.panels:
                Console.panels[key] = self.build_panel()
            self.panel = Console.panels[key]
            self.build()
        except Exception as exception: # pylint: disable=broad-except
            self.panel = None
            display.logs.log("ERROR", f"Fiesta : LED console unavailable : {exception}")

    def build_panel(self):
        """
        Steel frame, screen and title plate, rendered once
        """
        width, height, bezel = self.width, self.height, self.bezel
        radius = int(height * 0.09)
        panel = rounded_mask(vertical_gradient(width, height, STEEL_LIGHT, STEEL_DARK), radius)
        inset = int(bezel * 0.4)
        bevel = vertical_gradient(width - 2 * inset, height - 2 * inset, STEEL_DARK, mix(STEEL_LIGHT, STEEL_DARK, 0.35))
        panel.blit(rounded_mask(bevel, radius - inset), (inset, inset))
        screen_w, screen_h = width - 2 * bezel, height - 2 * bezel
        screen_radius = max(radius - bezel, 4)
        panel.blit(rounded_panel(screen_w, screen_h, screen_radius, mix(LED_SCREEN, self.accent, 0.55)), (bezel, bezel))
        screen = vertical_gradient(screen_w - 4, screen_h - 4, mix(LED_SCREEN, self.accent, 0.10), LED_SCREEN)
        lines = pygame.Surface(screen.get_size(), pygame.SRCALPHA, 32)
        lines.fill((0, 0, 0, 0))
        for line in range(0, screen_h, 3):
            pygame.draw.line(lines, (0, 0, 0, 90), (0, line), (screen_w, line))
        gloss_h = int(screen_h * 0.4)
        for line in range(gloss_h):
            pygame.draw.line(lines, (255, 255, 255, int(16 * (1 - line / gloss_h))), (0, line), (screen_w, line))
        screen.blit(lines, (0, 0))
        panel.blit(rounded_mask(screen, screen_radius - 2), (bezel + 2, bezel + 2))
        font = label_font(self.font_path, self.plate_height * 0.78)
        text = font.render(self.title, True, LED_SCREEN)
        plate_w = min(text.get_width() + 2 * self.plate_height, screen_w - 2 * self.pad)
        plate = vertical_gradient(plate_w, self.plate_height, mix(self.accent, LED_WHITE, 0.45), self.accent)
        plate = rounded_mask(plate, int(self.plate_height / 2))
        if text.get_width() > plate_w - self.plate_height:
            text = pygame.transform.smoothscale(text, (plate_w - self.plate_height, text.get_height()))
        plate.blit(text, (int((plate_w - text.get_width()) / 2), int((self.plate_height - text.get_height()) / 2)))
        panel.blit(plate, (int((width - plate_w) / 2), bezel + self.pad))
        return fast(panel)

    def build(self):
        """
        Pre-render what does not change (subclasses)
        """

    def paint_background(self, elapsed):
        if self.panel is None:
            return super().paint_background(elapsed)
        self.display.blit(self.panel, (self.pos_x, self.pos_y))

    def draw(self, elapsed):
        if self.panel is None:
            return self.draw_classic(elapsed)
        return self.draw_console(elapsed)

    def draw_console(self, elapsed):
        """
        Content of the console (subclasses)
        """

    def draw_classic(self, elapsed):
        """
        Plain look, when the console is unavailable (subclasses)
        """

    def label(self, text, color, rect, align='Left'):
        """
        Small text in a rect
        """
        if not text:
            return
        image = label_font(self.font_path, rect.height).render(str(text), True, color)
        if image.get_width() > rect.width:
            image = pygame.transform.smoothscale(image, (rect.width, image.get_height()))
        if align == 'Left':
            pos_x = rect.x
        elif align == 'Right':
            pos_x = rect.right - image.get_width()
        else:
            pos_x = rect.centerx - int(image.get_width() / 2)
        self.display.blit(image, (pos_x, rect.centery - int(image.get_height() / 2)))

    @staticmethod
    def cell_width(char, height):
        """
        Width of a 7 segment cell
        """
        if char == '.':
            return int(height * 0.24)
        return int(height * LED_RATIO)

    def led_layout(self, text, rect):
        """
        Fixed-width cells of a 7 segment text centered in rect.
        """
        height = rect.height
        while True:
            gap = int(height * 0.08)
            widths = [self.cell_width(char, height) for char in text]
            total = sum(widths) + gap * (len(text) - 1)
            if total <= rect.width or height < 10:
                break
            height = int(height * rect.width / total)
        cells = []
        pos_x = rect.centerx - int(total / 2)
        for char, width in zip(text, widths):
            cells.append((char, pos_x + int(width / 2), width))
            pos_x += width + gap
        return height, cells

    def led_text(self, text, color, rect, glow=True):
        """
        7 segment text centered in rect
        """
        height, cells = self.led_layout(text, rect)
        for char, center_x, width in cells:
            image = led_glyph(char, width, height, color, glow)
            self.display.blit(image, (center_x - int(image.get_width() / 2),
                                      rect.centery - int(image.get_height() / 2)))

    def prime(self, sample, chars, color, rect):
        """
        Render the glyphs used by led_text(sample-like text, color, rect) before the first frame.
        """
        height = self.led_layout(sample, rect)[0]
        for char in chars:
            led_glyph(char, self.cell_width(char, height), height, color, True)


class DigitsRoller(Console):
    """
    Machine à sous : 3 rolling digits.
    Each dart freezes a digit (units, then tens, then hundreds)
    """
    CAPTIONS = {2: 'x100', 1: 'x10', 0: 'x1'}

    def __init__(self, display, start, devil):
        self.devil = devil
        self.frozen = {}
        self.windows = {}
        title = tr_display(display, 'Fiesta-name-MACHINE_A_SOUS', MINI_GAMES['MACHINE_A_SOUS']['name'])
        if devil:
            title += ' - ' + tr_display(display, 'Fiesta-devil-tag', 'DIABLE')
        super().__init__(display, start, DIGITS_MAX_LIFE, LED_RED if devil else LED_AMBER, title)

    def build(self):
        content = self.content
        self.window_gap = int(content.width * 0.06)
        self.window_w = int((content.width - 2 * self.window_gap) / 3)
        self.window_h = content.height - self.label_height - int(self.pad / 2)
        radius = int(self.window_h / 10)
        for state, rim in (('idle', mix(LED_SCREEN, STEEL_LIGHT, 0.25)), ('active', self.accent), ('frozen', LED_LIME)):
            self.windows[state] = fast(rounded_panel(self.window_w, self.window_h, radius,
                                                      mix(LED_SCREEN, rim, 0.08), mix(LED_SCREEN, rim, 0.8), 3))
        self.digit_rect = pygame.Rect(0, 0, int(self.window_w * 0.8), int(self.window_h * 0.78))
        for color in (self.accent, LED_LIME):
            self.prime('0', '0123456789', color, self.digit_rect)

    def freeze(self, index, digit):
        """
        Freeze a digit
        """
        self.frozen[index] = digit

    def draw_console(self, elapsed):
        content = self.content
        active = len(self.frozen)
        blink = int(elapsed * 4) % 2 == 0
        for column, index in enumerate((2, 1, 0)):
            pos_x = content.x + column * (self.window_w + self.window_gap)
            frozen = index in self.frozen
            if frozen:
                state = 'frozen'
            else:
                state = 'active' if index == active and blink else 'idle'
            self.display.blit(self.windows[state], (pos_x, content.y))
            digit = self.frozen[index] if frozen else rolling_digit(elapsed, index, self.devil)
            rect = self.digit_rect.copy()
            rect.center = (pos_x + int(self.window_w / 2), content.y + int(self.window_h / 2))
            self.led_text(str(digit), LED_LIME if frozen else self.accent, rect)
            color = LED_LIME if frozen else (self.accent if index == active else LED_MUTED)
            self.label(self.CAPTIONS[index], color, pygame.Rect(pos_x, content.bottom - self.label_height,
                                                                self.window_w, self.label_height), align='Center')

    def draw_classic(self, elapsed):
        display = self.display
        cell = int(self.width / 3)
        for column, index in enumerate((2, 1, 0)):
            cell_x = self.pos_x + column * cell
            if index in self.frozen:
                digit = self.frozen[index]
                display.blit_rect(cell_x + 4, self.pos_y + 4, cell - 8, self.height - 8, (0, 110, 0), Alpha=255)
            else:
                digit = rolling_digit(elapsed, index, self.devil)
            display.blit_text(str(digit), cell_x, self.pos_y, cell, self.height,
                              color=display.colorset['game-title2'])


class GlassOverlay(Overlay):
    """
    Overlay with the same dark rounded panel as the countdown.
    """
    def __init__(self, display, start, max_life, rim):
        super().__init__(display, start, max_life)
        self.rim = rim
        self.pad = int(self.width / 24)
        self.label_height = int(self.height / 9)
        self.panel = None
        self.glyphs = {}
        try:
            self.panel = rounded_panel(self.width, self.height, int(self.height / 9), CD_PANEL,
                                       mix(CD_PANEL, rim, 0.5), 3)
            self.build()
        except Exception as exception: # pylint: disable=broad-except
            self.panel = None
            display.logs.log("ERROR", f"Fiesta : modern panel unavailable : {exception}")

    def build(self):
        """
        Pre-render what does not change (subclasses)
        """

    def paint_background(self, elapsed):
        if self.panel is None:
            return super().paint_background(elapsed)
        self.display.blit(self.panel, (self.pos_x, self.pos_y))

    def caption(self, text, pos_x, pos_y, width, color=CD_MUTED, align='Left'):
        """
        Small label
        """
        self.display.blit_text(text, pos_x, pos_y, width, self.label_height, color=color,
                               align=align, margin=False, divider=1.2)


class SpeedOverlay(GlassOverlay):
    """
    Zone éclair : current zone (the same as the one lit on the board)
    """
    def __init__(self, display, start, zone):
        self.zone = zone
        super().__init__(display, start, SPEED_MAX_LIFE, CD_MINT)

    def draw(self, elapsed):
        zone = ' - '.join(str(num) for num in self.zone())
        if self.panel is None:
            return self.display.blit_text(zone, self.pos_x, self.pos_y, self.width, self.height,
                                          color=self.display.colorset['game-green'])
        self.caption('ZONE', self.pos_x + self.pad, self.pos_y + int(self.pad * 0.8), self.width - 2 * self.pad)
        top = self.pos_y + self.pad + self.label_height
        self.display.blit_text(zone, self.pos_x + self.pad, top, self.width - 2 * self.pad,
                               self.height - 2 * self.pad - self.label_height, color=CD_MINT)


class Countdown(Console):
    """
    Chrono zéro / Challenge chrono aveugle / Défi 1 flèche chrono countdown, hidden after a while.
    """
    def __init__(self, display, start, hide_after, goal=None, labels=None, devil=False):
        self.hide_after = hide_after
        self.goal = goal
        labels = labels or {}
        self.labels = {'time': labels.get('time', 'TEMPS RESTANT'),
                       'hidden': labels.get('hidden', 'CHRONO MASQUÉ'),
                       'goal': labels.get('goal', 'OBJECTIF'),
                       'title': labels.get('title', 'STOP A 0.00')}
        self.leds = {}
        super().__init__(display, start, CHRONO_ZERO_MAX_LIFE, LED_RED if devil else LED_LIME,
                         self.labels['title'] + (' - DEVIL' if devil else ''))

    def build(self):
        content = self.content
        self.caption_rect = pygame.Rect(content.x, content.y, content.width, self.label_height)
        bar_h = max(int(content.height * 0.11), 6)
        self.led_gap = max(int(content.width / 160), 2)
        self.led_w = int((content.width - (BAR_LEDS - 1) * self.led_gap) / BAR_LEDS)
        self.bar_x = content.x + int((content.width - BAR_LEDS * self.led_w - (BAR_LEDS - 1) * self.led_gap) / 2)
        self.bar_y = content.bottom - bar_h
        self.digits_rect = pygame.Rect(content.x, self.caption_rect.bottom + int(self.pad / 2), content.width,
                                       self.bar_y - self.caption_rect.bottom - self.pad)
        radius = max(int(bar_h / 4), 1)
        for color in (LED_LIME, LED_AMBER, LED_RED):
            self.leds[color] = fast(rounded_panel(self.led_w, bar_h, radius, color, mix(color, LED_WHITE, 0.4), 1))
            self.leds[('off', color)] = fast(rounded_panel(self.led_w, bar_h, radius, mix(LED_SCREEN, color, 0.16)))
        for color in (LED_LIME, LED_AMBER):
            self.prime('00.000', '0123456789.', color, self.digits_rect)
        self.prime('00.000', '-.', LED_RED, self.digits_rect)
        height = self.led_layout('00.000', self.digits_rect)[0]
        for char in '-.':
            led_glyph(char, self.cell_width(char, height), height, LED_RED_DIM, False)

    def led_color(self, index):
        """
        Colour of a bar led : the left of the bar (close to 0) turns red
        """
        if index < BAR_LEDS * 0.2:
            return LED_RED
        if index < BAR_LEDS * 0.45:
            return LED_AMBER
        return LED_LIME

    def draw_console(self, elapsed):
        hidden = elapsed >= self.hide_after
        remaining = max(CHRONO_ZERO_DURATION - elapsed, 0)
        self.label(self.labels['hidden'] if hidden else self.labels['time'], LED_RED if hidden else LED_MUTED,
                   self.caption_rect, align='Left')
        if self.goal:
            self.label(f"{self.labels['goal']} <= {self.goal:.3f} s", LED_LIME, self.caption_rect, align='Right')
        if hidden:
            bright = int(elapsed * 2) % 2 == 0
            self.led_text('--.---', LED_RED if bright else LED_RED_DIM, self.digits_rect, glow=bright)
        else:
            color = LED_LIME if elapsed < self.hide_after * 0.6 else LED_AMBER
            self.led_text(f"{remaining:06.3f}", color, self.digits_rect)
        if hidden:
            phase = (elapsed * 0.8) % 2.0
            head = (BAR_LEDS - 1) * (phase if phase <= 1.0 else 2.0 - phase)
            lit = [index for index in range(BAR_LEDS) if abs(index - head) < 1.5]
        else:
            lit = range(0, int(BAR_LEDS * remaining / CHRONO_ZERO_DURATION + 0.999))
        goal_leds = int(BAR_LEDS * self.goal / CHRONO_ZERO_DURATION + 0.999) if self.goal and not hidden else 0
        for index in range(BAR_LEDS):
            color = LED_RED if hidden else self.led_color(index)
            image = self.leds[color] if index in lit else self.leds[('off', color)]
            pos_x = self.bar_x + index * (self.led_w + self.led_gap)
            self.display.blit(image, (pos_x, self.bar_y))
            if index < goal_leds:
                pygame.draw.rect(self.display.screen, LED_LIME, (pos_x, self.bar_y - 4, self.led_w, 2))

    def draw_classic(self, elapsed):
        display = self.display
        margin = int(self.height / 12)
        bar_height = int(self.height / 10)
        if elapsed < self.hide_after:
            remaining = CHRONO_ZERO_DURATION - elapsed
            text = f"{remaining:06.3f}"
            color = display.colorset['game-title2']
            bar_width = int((self.width - 2 * margin) * remaining / CHRONO_ZERO_DURATION)
            display.blit_rect(self.pos_x + margin, self.pos_y + self.height - margin - bar_height,
                              bar_width, bar_height, display.colorset['game-green'], Alpha=255)
        else:
            text = "??.???"
            color = display.colorset['game-red']
        display.blit_text(text, self.pos_x, self.pos_y, self.width, self.height - bar_height - margin, color=color)

##############
# Arcade game screen : top strip with tags, rule, prediction, one card per player
##############
ARCADE_PLAYER_COLORS = [(52, 211, 153), (244, 114, 182), (96, 165, 250), (167, 139, 250),
                        (251, 146, 60), (45, 212, 191), (163, 230, 53), (232, 121, 249)]
ARCADE_MINI_GAME = (94, 234, 212)   # Mini-game tag (red in devil mode)
LED_CHARS = set(SEGMENTS) | {'.'}


def console_font(display):
    """
    Labels font of the LED consoles and of the arcade screen
    """
    return display.defaultfontpath


@lru_cache(maxsize=64)
def tag_surface(text, color, height, font, max_width=0):
    """
    Light pill with dark text (cached)
    """
    image = label_font(font, height * 0.62).render(text, True, LED_SCREEN)
    if max_width and image.get_width() > max_width - height:
        image = pygame.transform.smoothscale(image, (max_width - height, image.get_height()))
    width = image.get_width() + height
    plate = rounded_mask(vertical_gradient(width, height, mix(color, LED_WHITE, 0.45), color), int(height / 2))
    plate.blit(image, (int((width - image.get_width()) / 2), int((height - image.get_height()) / 2)))
    return fast(plate)


@lru_cache(maxsize=128)
def dark_tag_surface(text, color, height, font, max_width=0):
    """
    Dark pill with a coloured rim and coloured text (cached)
    """
    image = label_font(font, height * 0.6).render(text, True, color)
    if max_width and image.get_width() > max_width - height:
        image = pygame.transform.smoothscale(image, (max_width - height, image.get_height()))
    width = image.get_width() + height
    plate = rounded_panel(width, height, int(height / 2), LED_SCREEN, mix(LED_SCREEN, color, 0.6), 2)
    plate.blit(image, (int((width - image.get_width()) / 2), int((height - image.get_height()) / 2)))
    return fast(plate)


@lru_cache(maxsize=32)
def card_surface(width, height, color, active):
    """
    Player card : steel (gold when active) frame, dark screen, header in the player colour (cached)
    """
    radius = max(int(height * 0.07), 4)
    bezel = max(int(height * 0.024), 3)
    rim = LED_AMBER if active else STEEL_LIGHT
    card = rounded_mask(vertical_gradient(width, height, mix(rim, LED_WHITE, 0.3), mix(rim, STEEL_DARK, 0.55)), radius)
    inner = vertical_gradient(width - 2 * bezel, height - 2 * bezel, mix(LED_SCREEN, color, 0.12), LED_SCREEN)
    card.blit(rounded_mask(inner, radius - bezel), (bezel, bezel))
    head_h = int(height * 0.26)
    head = rounded_mask(vertical_gradient(width - 2 * bezel, head_h, mix(color, LED_WHITE, 0.4), color), radius - bezel)
    pygame.draw.rect(head, color + (255,), (0, head_h - radius, width, radius))
    card.blit(head, (bezel, bezel))
    return fast(card)


def led_layout(text, rect):
    """
    Fixed-width cells of a 7 segment text fitting in rect.
    """
    height = rect.height
    while True:
        gap = int(height * 0.08)
        widths = [int(height * (0.24 if char == '.' else LED_RATIO)) for char in text]
        total = sum(widths) + gap * (len(text) - 1)
        if total <= rect.width or height < 10:
            break
        height = int(height * rect.width / total)
    cells = []
    pos_x = 0
    for char, width in zip(text, widths):
        cells.append((char, pos_x + int(width / 2), width))
        pos_x += width + gap
    return height, cells, total


class ArcadeScreen:
    """
    Draw the Fiesta game screen : tags on the top, rule, prediction, one card per player on the bottom
    """
    def __init__(self, display):
        self.display = display
        # (from the smaller side : the same sizes on a portrait screen as in landscape)
        self.scale = min(display.res_x, display.res_y) / 1080
        self.portrait = display.res_y > display.res_x
        self.font = console_font(display)

    def size(self, value):
        """
        Size designed for a 1080 pixels high screen
        """
        return max(int(value * self.scale), 1)

    def text(self, words, height, color, pos_x, center_y, align='Left'):
        """
        Text from the console font, vertically centered on center_y
        """
        image = label_font(self.font, height).render(str(words), True, color)
        if align == 'Right':
            pos_x -= image.get_width()
        elif align == 'Center':
            pos_x -= int(image.get_width() / 2)
        self.display.blit(image, (pos_x, center_y - int(image.get_height() / 2)))
        return image.get_width()

    def led(self, words, color, rect):
        """
        7 segment text right-aligned in rect
        """
        height, cells, total = led_layout(words, rect)
        left = rect.right - total
        for char, center_x, width in cells:
            image = led_glyph(char, width, height, color, True)
            self.display.blit(image, (left + center_x - int(image.get_width() / 2),
                                      rect.centery - int(image.get_height() / 2)))

    def blit_tag(self, surface, pos_x, pos_y, align='Left'):
        """
        Blit a pill, return its width
        """
        if align == 'Right':
            pos_x -= surface.get_width()
        elif align == 'Center':
            pos_x -= int(surface.get_width() / 2)
        self.display.blit(surface, (pos_x, pos_y))
        return surface.get_width()

    def top(self, round_text, mini_game, devil, options, game_type, rule, prediction=None, room=None):
        """
        Top strip : round and mini-game on the left, options on the right, rule and optional prediction below
        """
        display = self.display
        height, pos_y, margin = self.size(54), self.size(20), self.size(28)
        # (the buttons on the screen at both ends of the strip : what they leave)
        left, right = room or (margin, display.res_x - margin)
        pos_x = left
        pos_x += self.blit_tag(tag_surface(round_text, LED_AMBER, height, self.font), pos_x, pos_y) + self.size(14)
        self.blit_tag(tag_surface(mini_game, LED_RED if devil else ARCADE_MINI_GAME, height, self.font,
                                  (right if self.portrait and room else int(display.res_x / 2)) - pos_x), pos_x, pos_y)
        if self.portrait:
            right = display.res_x - margin
        # A portrait screen : the options on a line of their own, under the round (no room beside it)
        options_y, shift = (pos_y + self.size(4), 0) if not self.portrait else (pos_y + height + self.size(14), self.size(64))
        for words, color in options:
            right -= self.blit_tag(dark_tag_surface(words, color, self.size(46), self.font), right,
                                   options_y, align='Right') + self.size(12)
        if game_type:
            self.text(game_type, self.size(24), display.colorset['game-type'], int(display.res_x / 2),
                      self.size(92) + shift, align='Center')
        if rule:
            self.blit_tag(dark_tag_surface(rule, LED_WHITE, self.size(108), self.font, display.res_x - 2 * margin),
                          int(display.res_x / 2), self.size(116) + shift, align='Center')
        if prediction:
            pred_text, pred_color = prediction
            self.blit_tag(dark_tag_surface(pred_text, pred_color, self.size(64), self.font, display.res_x - 2 * margin),
                          int(display.res_x / 2), self.size(236) + shift, align='Center')
    def cards(self, cards, active_label):
        """
        One card per player, on 1 row (up to 4 players) or 2 rows
        """
        display = self.display
        rows = 1 if len(cards) <= 4 else 2
        if self.portrait and len(cards) > 2:
            # A portrait screen : two cards in a row at most (four were too narrow for what they hold)
            rows = (len(cards) + 1) // 2
        per_row = int((len(cards) + rows - 1) / rows)
        gap, margin = self.size(24), self.size(40)
        card_w = min(self.size(440), int((display.res_x - 2 * margin - (per_row - 1) * gap) / per_row))
        card_h = self.size(250) if rows == 1 else self.size(200)
        row_gap = self.size(16)
        for index, card in enumerate(cards):
            row, column = divmod(index, per_row)
            in_row = min(per_row, len(cards) - row * per_row)
            left = int((display.res_x - in_row * card_w - (in_row - 1) * gap) / 2)
            pos_x = left + column * (card_w + gap)
            pos_y = display.res_y - self.size(22) - (rows - row) * card_h - (rows - row - 1) * row_gap
            if card['active'] and rows == 1:
                pos_y -= self.size(22)
                self.blit_tag(tag_surface(active_label, LED_AMBER, self.size(40), self.font),
                              pos_x + int(card_w / 2), pos_y - self.size(44), align='Center')
            self.card(card, pos_x, pos_y, card_w, card_h)

    def card(self, card, pos_x, pos_y, width, height):
        """
        One player card
        """
        color = card['color']
        bezel = max(int(height * 0.024), 3)
        head_h = int(height * 0.26)
        self.display.blit(card_surface(width, height, color, card['active']), (pos_x, pos_y))
        head_y = pos_y + bezel + int(head_h / 2)
        name_w = width - 2 * bezel - int(height * 0.1)
        if card['devil']:
            tag = tag_surface(tr_display(self.display, 'Fiesta-devil-tag', 'DIABLE'), LED_RED, int(head_h * 0.55), self.font)
            name_w -= tag.get_width() + int(height * 0.05)
            self.blit_tag(tag, pos_x + width - bezel - int(height * 0.05), head_y - int(tag.get_height() / 2),
                          align='Right')
        name = label_font(self.font, head_h * 0.62).render(card['name'], True, mix(color, (0, 0, 0), 0.78))
        if name.get_width() > name_w:
            name = pygame.transform.smoothscale(name, (name_w, name.get_height()))
        self.display.blit(name, (pos_x + bezel + int(height * 0.07), head_y - int(name.get_height() / 2)))
        body = pygame.Rect(pos_x + int(height * 0.08), pos_y + bezel + head_h + int(height * 0.04),
                           width - int(height * 0.16), int(height * 0.36))
        score_color = LED_AMBER if card['active'] else mix(LED_AMBER, LED_SCREEN, 0.25)
        if set(card['score']) <= LED_CHARS:
            self.led(f"{card['score']:>3}", score_color, body)
        else:
            self.text(card['score'], int(body.height * 0.8), score_color, body.right, body.centery, align='Right')
        if card['target']:
            self.text(card['target'], int(height * 0.1), LED_MUTED, body.x, body.y + int(height * 0.06))
        pill_h = int(height * 0.16)
        foot_y = pos_y + height - bezel - int(height * 0.06) - pill_h
        dart_x = pos_x + bezel + int(height * 0.056)
        for dart in card['darts']:
            dart_x += self.blit_tag(dark_tag_surface(dart, LED_MUTED if dart == '-' else LED_LIME, pill_h, self.font),
                                    dart_x, foot_y) + int(height * 0.032)
        self.text(card['drinks'], int(height * 0.136), card['footer_color'],
                  pos_x + width - bezel - int(height * 0.064), foot_y + int(pill_h / 2), align='Right')


def tr_display(display, key, default):
    """
    A text of the game translated (default : the key is not translated)
    """
    text = display.lang.translate(key)
    return default if text == key else text


def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return 1 <= nb_players <= 8, VERSION, 8


def to_bool(value):
    """
    Options may be received as bool or as string
    """
    if isinstance(value, bool):
        return value
    return str(value).lower() in ('true', '1', 'yes', 'on')


class CPlayerExtended(cplayer.Player):
    """
    Extended Player class
    """
    def __init__(self, ident, nb_columns, interior=False):
        super().__init__(ident, nb_columns, interior)
        self.won_rounds = 0
        self.lost_rounds = 0
        self.devil_count = 0
        # State of the current manche (stored on player to survive backups)
        self.fi_round = 0
        self.fi_score = 0
        self.fi_failed = False
        self.fi_chain = 1
        self.fi_seq_idx = 0
        self.fi_seq_done = set()
        self.fi_last_dart_pts = None
        self.fi_digits = []
        self.fi_launches = []
        self.fi_chrono = None
        self.fi_display = ''
        self.fi_777_base = 0
        self.fi_blind_cs = 0
        self.fi_blind_penalized = False
        for game_record in GAME_RECORDS:
            self.stats[game_record] = '0'


class Game(cgame.Game):
    """
    Fiesta game class
    """
    # Drawn (or chosen by the players) once for each round, turn or dart : the same after Retour
    KEPT_BY_RETOUR = ('programme', 'programme_used', 'chosen', 'seed', 'rng', 'round_params', 'turn_params', 'dart_params',
                      'speed_centers')

    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        self.logo = LOGO
        self.headers = HEADERS
        self.game_records = GAME_RECORDS
        self.hit_banner = True
        self.ribbon_messages = True
        self.modern_table = True
        self.nb_darts = NB_DARTS
        self.options = options
        self.nb_players = nb_players
        self.max_round = int(options['max_round'])
        self.devil = to_bool(options['devil'])
        self.devil_chance = int(options['devil_chance'])
        self.include_challenge = to_bool(options.get('include_challenge', True))
        self.three_darts_only = to_bool(options.get('three_darts_only', True))
        self.penalty_mode = to_bool(options.get('penalty_mode', False))
        online = getattr(self.display, 'game_type', None) == 'online'
        self.timing_games = to_bool(options['timing_games']) and not online
        self.choose_game = to_bool(options.get('choose_game', False)) and not online
        self.drink_mode = to_bool(options.get('drink_mode', False))
        self.solo = nb_players == 1
        self.chosen = []
        self.recap_shown = set()

        self.seed = random.randint(1, 999999999)
        self.rng = random.Random(self.seed)

        self.programme = None
        self.programme_used = False    # A round of it counted : another one for the next set
        self.round_params = {}
        self.turn_params = {}
        self.dart_params = {}
        self.resolved = []
        self.current_launch = 1
        self.chrono_pending = False
        self.overlay = None
        self.speed_centers = {}
        self.speed_zone_shown = []
        self.bomb_blink_until = 0.0
        self.bomb_leds_cleared = False
        self.tick = False
        self.last_pre_dart = None
        self.click_zones = None
        self.current_round = 1
        self.dart_time = None
        self.winner = -1

    ##############
    # Helpers
    ##############
    def tr(self, key, default):
        """
        Translate with a fallback when the key is missing from the locale
        """
        text = self.display.lang.translate(key)
        return default if text == key else text

    def available_games(self):
        """
        Return mini-games allowed by current options
        """
        return [
            key for key, value in MINI_GAMES.items()
            if (self.timing_games or not value.get('timing', False))
            and (self.include_challenge or not value.get('challenge', False))
            and (not self.three_darts_only or value.get('darts', 3) >= 3)
        ]

    def mini_game(self, actual_round):
        """
        Return mini-game id of a round
        """
        return self.programme[min(actual_round, len(self.programme)) - 1]

    def is_devil(self, player, actual_round):
        """
        Is devil mode active for this player on this round ?
        """
        return self.turn_params.get((actual_round, player.ident), {}).get('devil', False)

    @staticmethod
    def number(hit):
        """
        Return the number of a hit ('T20' -> 20, 'SB' -> 'B')
        """
        if hit[1:] == 'B':
            return 'B'
        return int(hit[1:])

    @staticmethod
    def hit_points(hit):
        """
        Numeric score of a hit ('T20' -> 60, 'SB' -> 50, 'DB' -> 100)
        """
        if hit == 'SB':
            return 50
        if hit == 'DB':
            return 100
        mult = {'S': 1, 'D': 2, 'T': 3}.get(hit[:1], 0)
        try:
            num = int(hit[1:])
        except ValueError:
            return 0
        return mult * num

    @staticmethod
    def is_single(hit):
        """
        Single but not bull
        """
        return hit[:1] == 'S' and hit != 'SB'

    @staticmethod
    def is_bull(hit):
        """
        Bull or double bull
        """
        return hit in ('SB', 'DB')

    def start_overlay(self, overlay, keep_time=False, player=None):
        """
        Start an animation
        """
        self.overlay = overlay
        if player is not None:
            player.fi_chrono = time.monotonic()
            overlay.start_time = player.fi_chrono
        if not keep_time:
            self.time = ANIMATION_TICK
        self.overlay.frame()

    def stop_overlay(self):
        """
        Stop the current animation
        """
        self.overlay = None
        self.time = 0

    @staticmethod
    def elapsed(player):
        """
        Time since the beginning of the player's chrono (0 if not started)
        """
        if player.fi_chrono is None:
            return 0
        return time.monotonic() - player.fi_chrono

    def speed_zone(self, actual_round, player, elapsed):
        """
        Zone éclair : zone (adjacent numbers) displayed after 'elapsed' seconds
        """
        devil = self.is_devil(player, actual_round)
        period = SPEED_ZONE_PERIOD_DEVIL if devil else SPEED_ZONE_PERIOD
        step = int(elapsed / period)
        centers = self.speed_centers.setdefault((actual_round, player.ident), [])
        while len(centers) <= step:
            center = self.rng.randint(0, 19)
            while centers and min((center - centers[-1]) % 20, (centers[-1] - center) % 20) < SPEED_ZONE_SIZE:
                center = self.rng.randint(0, 19)
            centers.append(center)
        first = centers[step] - SPEED_ZONE_SIZE // 2
        return [self.target_order[(first + index) % 20] for index in range(SPEED_ZONE_SIZE)]

    def update_speed_zone(self, actual_round, player):
        """
        Zone éclair : light the current zone and schedule next move
        """
        elapsed = self.elapsed(player)
        zone = self.speed_zone(actual_round, player, elapsed)
        if zone != self.speed_zone_shown:
            self.speed_zone_shown = zone
            self.rpi.set_target_leds('|'.join(self.leds(zone, 'green')))
        period = SPEED_ZONE_PERIOD_DEVIL if self.is_devil(player, actual_round) else SPEED_ZONE_PERIOD
        self.time = max(20, int((period - elapsed % period) * 1000) + 20)

    def update_bomb_leds(self, actual_round):
        """
        Défi Bombe : fait clignoter les LED des bombes pendant 2 secondes puis les éteint
        """
        if self.mini_game(actual_round) != 'CHALLENGE_BOMBE':
            return
        now = time.monotonic()
        if now < self.bomb_blink_until:
            self.time = ANIMATION_TICK
            return
        if not self.bomb_leds_cleared:
            self.bomb_leds_cleared = True
            self.rpi.set_target_leds('')
            self.rpi.set_target_leds_blink('')
        self.time = 0

    def draw_overlay(self):
        """
        Draw a frame of the current animation (stop it when it is over)
        """
        if self.overlay is not None and not self.overlay.frame():
            self.stop_overlay()

    def freeze_digit(self, player, actual_round, digit):
        """
        Machine à sous : record the digit stopped by a dart (or 0 for a missed dart)
        """
        index = len(player.fi_digits)
        if index > 2:
            return
        player.fi_digits.append(digit)
        if isinstance(self.overlay, DigitsRoller):
            self.overlay.freeze(index, digit)
        player.fi_score = sum(value * 10 ** position for position, value in enumerate(player.fi_digits))
        player.fi_display = f"{player.fi_score:03d}"

    def record_blind_dart_cs(self, player, delta_cs):
        """
        Defi chrono aveugle : cumule une flechette (en centiemes) et met a jour le score/affichage
        """
        player.fi_blind_cs += delta_cs
        if delta_cs >= BLIND_MISS_PENALTY_CS:
            player.fi_blind_penalized = True
        if player.fi_blind_penalized:
            player.fi_score = WORST_SCORE - player.fi_blind_cs
        else:
            player.fi_score = -player.fi_blind_cs
        player.fi_display = f"{player.fi_blind_cs / 1000:.3f}"

    def send_dmd(self, player, actual_round):
        """
        DMD after a dart of a timing game, sent by the game itself
        """
        try:
            mini_game = self.mini_game(actual_round)
            if mini_game == 'MACHINE_A_SOUS':
                digits = ['X'] * (3 - len(player.fi_digits)) + [str(digit) for digit in reversed(player.fi_digits)]
                self.dmd.send_text(' - '.join(digits))
            elif player.fi_display in ('', '-'):
                self.dmd.send_text('-')
            else:
                self.dmd.send_text(f"{player.fi_display} s")
        except Exception as exception: # pylint: disable=broad-except
            self.logs.log("ERROR", f"Fiesta : unable to send to DMD : {exception}")

    def display_segment(self):
        """
        No hit message over the timing games displays
        """
        if self.programme is not None and self.mini_game(self.current_round) in SILENT_HIT_GAMES:
            return False
        return self.show_segment

    def display_dmd(self):
        """
        The timing games send their own DMD text (see send_dmd)
        """
        if self.programme is not None and self.mini_game(self.current_round) in SILENT_HIT_GAMES:
            return False
        return self.show_dmd

    def build_programme(self):
        """
        Draw the mini-games of the whole game
        """
        pool = self.available_games()
        self.programme = self.rng.sample(pool, min(self.max_round, len(pool)))
        while len(self.programme) < self.max_round:
            self.programme.append(self.rng.choice(pool))
        self.round_params = {}
        self.turn_params = {}
        self.dart_params = {}
        self.speed_centers = {}
        self.chosen = []
        self.programme_used = False
        self.logs.log("DEBUG", f"Fiesta programme : {self.programme}")

    def start_players(self, players):
        """
        The players and the rounds counted as at the beginning of a game
        """
        self.resolved = []
        self.recap_shown = set()
        self.winner = -1
        for player in players:
            player.score = 0
            player.won_rounds = 0
            player.lost_rounds = 0
            player.devil_count = 0
            player.reset_rounds(self.max_round)
            player.columns[6] = ('', 'txt')

    def solo_goal(self, actual_round):
        """
        Solo : minimum score of the manche (None if not relevant)
        """
        if not self.solo:
            return None
        mini_game = self.mini_game(actual_round)
        if MINI_GAMES[mini_game]['mode'] != 'low':
            return None
        if mini_game == 'COUNT_UP_NUMERO':
            return 2 * self.get_round_params(actual_round)['target']
        return SOLO_GOALS.get(mini_game)

    def solo_goal_text(self, actual_round):
        """
        Solo goal as displayed ('>=60', '<=0.50s', '<=1.20s')
        """
        goal = self.solo_goal(actual_round)
        if goal is None:
            return ''
        mini_game = self.mini_game(actual_round)
        if mini_game == 'CHALLENGE_CHRONO_AVEUGLE':
            return f"<={goal / 1000:.3f}s"
        if mini_game in ('CHRONO_ZERO', 'CHALLENGE_1_CHRONO'):
            return f"<={-goal / 1000:.3f}s"
        return f">={goal}"

    def prediction_text(self, players, actual_round, actual_player):
        """
        Build a live prediction/target indicator (text, color) for games requiring a score/threshold
        """
        if actual_player < 0 or actual_player >= len(players):
            return None
        player = players[actual_player]
        mini_game = self.mini_game(actual_round)
        devil = self.is_devil(player, actual_round)
        params = self.get_round_params(actual_round)

        if mini_game == 'CHALLENGE_777':
            target_777 = params.get('target_777', 777)
            if player.fi_failed:
                return (self.phrase("PRÉDICTION 777 : BUST (>{max})", max=target_777), LED_RED)
            base = player.fi_777_base or params.get('start_777', 710)
            current_total = base + player.fi_score
            remaining = max(0, target_777 - current_total)
            return (self.phrase("PRÉDICTION 777 : Total {n}/{max} — Max +{left} pts", n=current_total, max=target_777, left=remaining),
                    LED_RED if remaining == 0 else LED_CYAN)

        if mini_game == 'CHALLENGE_CIBLE_SCORE':
            min_s = params['devil_min'] if devil else params['min_s']
            max_s = params['devil_max'] if devil else params['max_s']
            cur = player.fi_score
            if cur > max_s:
                return (self.phrase("PRÉDICTION : Score {n} > {max} (hors zone)", n=cur, max=max_s), LED_RED)
            need_min = max(0, min_s - cur)
            need_max = max(0, max_s - cur)
            if cur >= min_s:
                return (self.phrase("PRÉDICTION : Score {n} dans [{min}..{max}] — Marge max +{left} pts", n=cur, min=min_s, max=max_s, left=need_max),
                        LED_LIME)
            return (self.phrase("PRÉDICTION : Score {n} — Viser +{low} à +{high} pts", n=cur, low=need_min, high=need_max), LED_AMBER)

        if mini_game == 'CHALLENGE_LIMITE':
            limit_val = params['limit_devil'] if devil else params['limit_val']
            cur = player.fi_score
            if params['limit_mode'] == 'UNDER':
                diff = (limit_val + 1) - cur
                if diff <= 0:
                    return (self.phrase("PRÉDICTION : {n} > {max} (objectif atteint !)", n=cur, max=limit_val), LED_LIME)
                return (self.phrase("PRÉDICTION : {n} / > {max} — Manque +{left} pts", n=cur, max=limit_val, left=diff), LED_AMBER)
            margin = limit_val - cur
            if margin <= 0:
                return (self.phrase("PRÉDICTION : {n} >= {max} (limite dépassée)", n=cur, max=limit_val), LED_RED)
            return (self.phrase("PRÉDICTION : {n} / < {max} — Marge max +{left} pts", n=cur, max=limit_val, left=margin - 1), LED_CYAN)

        if mini_game == 'PLUS_OU_MOINS':
            target_val = params['devil_target'] if devil else params['target']
            cur = player.fi_score
            if params.get('condition') == 'HIGH':
                diff = (target_val + 1) - cur
                if diff <= 0:
                    return (self.phrase("PRÉDICTION : {n} > {max} (objectif atteint !)", n=cur, max=target_val), LED_LIME)
                return (self.phrase("PRÉDICTION : {n} / > {max} — Manque +{left} pts", n=cur, max=target_val, left=diff), LED_AMBER)
            margin = target_val - cur
            if margin <= 0 or player.fi_failed:
                return (self.phrase("PRÉDICTION : {n} >= {max} (limite dépassée)", n=cur, max=target_val), LED_RED)
            return (self.phrase("PRÉDICTION : {n} / < {max} — Marge max +{left} pts", n=cur, max=target_val, left=margin - 1), LED_CYAN)

        if mini_game == 'CHALLENGE_SUP_INF':
            direction = params.get('direction', 'SUP')
            sign = '>' if direction == 'SUP' else '<'
            if player.fi_last_dart_pts is None:
                return (self.phrase("PRÉDICTION ESCALIER : 1re flèche libre, puis {sign} précédente", sign=sign), LED_CYAN)
            return (self.phrase("PRÉDICTION ESCALIER : dernière = {n} — Viser {sign} {n}", n=player.fi_last_dart_pts, sign=sign),
                    LED_AMBER)

        if mini_game == 'CHALLENGE_SUITE':
            suite = params.get('suite', [])
            if devil:
                nxt = suite[min(player.fi_seq_idx, len(suite) - 1)] if suite else '-'
                return (self.phrase("PRÉDICTION SUITE : {n}/{max} — Prochain : {next}", n=player.fi_seq_idx, max=len(suite), next=nxt), LED_AMBER)
            rem = [str(n) for n in suite if n not in player.fi_seq_done]
            if not rem:
                return (self.phrase("PRÉDICTION SUITE : suite complète !"), LED_LIME)
            return (self.phrase("PRÉDICTION SUITE : reste {list}", list=' - '.join(rem)), LED_CYAN)

        if mini_game == 'CHALLENGE_VOISINS':
            voisin = params.get('voisin', [])
            rem = [str(n) for n in voisin if n not in player.fi_seq_done]
            if not rem:
                return (self.phrase("PRÉDICTION VOISINS : les 3 voisins touchés !"), LED_LIME)
            return (self.phrase("PRÉDICTION VOISINS : reste {list}", list=' - '.join(rem)), LED_CYAN)

        return None

    def round_score_label(self, player, finished_round):
        """
        Format a player's score on the finished manche for the recap table
        """
        mini_game = self.mini_game(finished_round)
        if player.fi_round != finished_round:
            return '-'
        if player.fi_failed and mini_game == 'CHALLENGE_777':
            return 'BUST (0 pt)'
        if player.fi_display:
            if mini_game in ('CHRONO_ZERO', 'CHALLENGE_CHRONO_AVEUGLE', 'CHALLENGE_1_CHRONO') \
                    and player.fi_display not in ('-',):
                return f"{player.fi_display} s"
            return str(player.fi_display)
        if mini_game in ('CHRONO_ZERO', 'CHALLENGE_1_CHRONO'):
            if player.fi_score <= WORST_SCORE - 50000:
                return '-'
            return f"{abs(player.fi_score) / 1000:.3f} s"
        if mini_game == 'CHALLENGE_CHRONO_AVEUGLE':
            if player.fi_score <= WORST_SCORE - 50000:
                return '-'
            return f"{player.fi_blind_cs / 1000:.3f} s"
        return f"{player.fi_score} pts"

    def show_round_recap(self, players, finished_round):
        """
        Display a summary table between manches showing manche score and total score
        """
        if finished_round in self.recap_shown or self.programme is None:
            return
        if getattr(self.display, 'game_type', None) == 'online':
            return
        self.recap_shown.add(finished_round)

        display = self.display
        box_w = min(int(max(display.res_x, display.res_y) * 0.78), int(display.res_x * 0.94))
        box_h = int(min(display.res_x, display.res_y) * 0.72)
        box_x = int((display.res_x - box_w) / 2)
        box_y = int((display.res_y - box_h) / 2)
        pad = max(int(box_h * 0.03), 12)
        title_h = int(box_h * 0.10)
        sub_h = int(box_h * 0.06)
        hdr_h = int(box_h * 0.07)
        foot_h = int(box_h * 0.06)

        if self.penalty_mode:
            sorted_players = sorted(players, key=lambda p: (p.score, p.lost_rounds, p.ident))
        else:
            sorted_players = sorted(players, key=lambda p: (-p.score, -p.won_rounds, p.ident))
        nb_rows = max(len(sorted_players), 1)
        table_top = box_y + pad + title_h + sub_h + int(pad * 0.6)
        table_h = box_h - (table_top - box_y) - foot_h - int(pad * 1.4)
        row_h = max(int((table_h - hdr_h) / nb_rows), 28)

        col_rank_w = int(box_w * 0.10)
        col_name_w = int(box_w * 0.34)
        col_round_w = int(box_w * 0.30)
        col_total_w = box_w - 2 * pad - col_rank_w - col_name_w - col_round_w

        x_rank = box_x + pad
        x_name = x_rank + col_rank_w
        x_round = x_name + col_name_w
        x_total = x_round + col_round_w

        game_title = self.mini_game_name(finished_round)
        deadline = time.monotonic() + RECAP_TIMEOUT

        while time.monotonic() < deadline:
            display.blit_rect(box_x, box_y, box_w, box_h, (12, 16, 26), border=4, Alpha=245)
            display.blit_text(
                self.tr('Fiesta-recap-title', 'RÉCAPITULATIF MANCHE {round} / {max}').format(
                    round=finished_round, max=self.max_round),
                box_x + pad, box_y + pad, box_w - 2 * pad, title_h, color=LED_AMBER)
            display.blit_text(
                f"{game_title}  -  {self.tr('Fiesta-next-round', 'Prochaine manche : {next}').format(next=finished_round + 1)}",
                box_x + pad, box_y + pad + title_h, box_w - 2 * pad, sub_h, color=ARCADE_MINI_GAME)

            display.blit_rect(box_x + pad, table_top, box_w - 2 * pad, hdr_h, (28, 36, 54), border=1, Alpha=255)
            display.blit_text('#', x_rank, table_top, col_rank_w, hdr_h, color=LED_MUTED)
            display.blit_text(self.tr('Fiesta-col-player', 'JOUEUR'), x_name, table_top, col_name_w, hdr_h, color=LED_MUTED)
            display.blit_text(self.tr('Fiesta-col-round-score', 'SCORE MANCHE'), x_round, table_top, col_round_w, hdr_h, color=LED_LIME)
            display.blit_text(self.tr('Fiesta-col-real-score', 'SCORE RÉEL'), x_total, table_top, col_total_w, hdr_h, color=LED_AMBER)

            for idx, p in enumerate(sorted_players):
                ry = table_top + hdr_h + idx * row_h
                row_bg = (22, 28, 42) if idx % 2 == 0 else (17, 22, 34)
                display.blit_rect(box_x + pad, ry, box_w - 2 * pad, row_h - 2, row_bg, border=1, Alpha=255)

                pts_col = p.columns[6][0] if isinstance(p.columns[6], tuple) and p.columns[6][0] else '0'
                round_txt = f"{self.round_score_label(p, finished_round)} ({pts_col})"
                devil_suffix = f" [{self.tr('Fiesta-devil-tag', 'DIABLE')}]" if self.is_devil(p, finished_round) else ''

                if self.penalty_mode:
                    round_color = LED_RED if pts_col.startswith('+') else LED_LIME
                else:
                    round_color = LED_LIME if pts_col.startswith('+') else LED_MUTED

                display.blit_text(f"{idx + 1}", x_rank, ry, col_rank_w, row_h - 2, color=LED_AMBER if idx == 0 else LED_WHITE)
                display.blit_text(f"{p.name}{devil_suffix}", x_name, ry, col_name_w, row_h - 2,
                                  color=LED_RED if devil_suffix else LED_WHITE)
                display.blit_text(round_txt, x_round, ry, col_round_w, row_h - 2, color=round_color)
                display.blit_text(f"{p.score} pts", x_total, ry, col_total_w, row_h - 2, color=LED_AMBER)

            display.blit_text(
                self.tr('Fiesta-recap-continue', 'Appuyez sur un bouton ou lancez une fléchette pour continuer'),
                box_x + pad, box_y + box_h - foot_h - int(pad * 0.5), box_w - 2 * pad, foot_h, color=LED_MUTED)
            display.update_screen()

            pygame.event.pump()
            for event in pygame.event.get():
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.leave_game()
                    return
            try:
                key = self.rpi.listen_inputs([], ['enter', 'PLAYERBUTTON', 'GAMEBUTTON'], timeout=0.08, context='game')
            except TypeError:
                key = self.rpi.listen_inputs([], ['enter', 'PLAYERBUTTON', 'GAMEBUTTON'], context='game')
            if key is not None:
                if key in ('GAMEBUTTON', 'BTN_GAMEBUTTON', 'BTN_BACK', 'BTN_CANCEL', 'escape'):
                    self.leave_game()
                return

    def choice_labels(self):
        """
        Labels of the choice menu : available mini-games + random
        """
        allowed = self.available_games()
        labels = []
        for index, key in enumerate(allowed):
            name = self.tr(f'Fiesta-name-{key}', MINI_GAMES[key]['name']).replace('{target}', 'X')
            labels.append((key, f"{index + 1}. {name}"))
        labels.append((None, f"Bull. {self.tr('Fiesta-random', 'HASARD')}"))
        return labels

    def draw_choice_menu(self, actual_round, labels, allowed, selected):
        """
        Draw the mini-game choice menu in a centered window, return click zones
        """
        display = self.display
        if actual_round == 1:
            display.display_background()
        box_w = min(int(max(display.res_x, display.res_y) * CHOICE_WIDTH), int(display.res_x * 0.94))
        box_h = int(min(display.res_x, display.res_y) * CHOICE_HEIGHT)
        box_x = int((display.res_x - box_w) / 2)
        box_y = int((display.res_y - box_h) / 2)
        padding = int(box_h / 45)
        title_h = int(box_h * 0.08)
        help_h = int(box_h * 0.05)
        back_h = int(box_h * 0.08)
        text_color = display.colorset['game-title2']
        display.blit_rect(box_x, box_y, box_w, box_h, (15, 15, 15), border=4, Alpha=240)
        display.blit_text(self.tr('Fiesta-choose-title', 'Manche {round}/{max} : choisissez le mini-jeu').format(
            round=actual_round, max=self.max_round), box_x, box_y + padding, box_w, title_h, color=text_color)
        display.blit_text(self.tr('Fiesta-choose-help', 'Lancez une fléchette sur le numéro du jeu (Bull = hasard)'),
                          box_x, box_y + padding + title_h, box_w, help_h, color=text_color)

        rows = -(-len(labels) // CHOICE_COLUMNS)
        grid_y = box_y + 2 * padding + title_h + help_h
        grid_h = box_h - (grid_y - box_y) - back_h - 2 * padding
        cell_w = int((box_w - 2 * padding) / CHOICE_COLUMNS)
        cell_h = int(grid_h / rows)
        zones = {}
        for index, (key, label) in enumerate(labels):
            pos_x = box_x + padding + (index % CHOICE_COLUMNS) * cell_w
            pos_y = grid_y + (index // CHOICE_COLUMNS) * cell_h
            background = (0, 110, 0) if index + 1 == selected else (40, 40, 40)
            display.blit_rect(pos_x + 2, pos_y + 2, cell_w - 4, cell_h - 4, background, border=2, Alpha=255)
            enabled = key is None or key in allowed
            display.blit_text(label, pos_x + 2, pos_y + 2, cell_w - 4, cell_h - 4,
                              color=text_color if enabled else (110, 110, 110))
            zones[str(index + 1)] = (pos_x, pos_y, cell_w, cell_h)

        back_w = int(box_w / 3)
        back_x = box_x + int((box_w - back_w) / 2)
        back_y = box_y + box_h - back_h - padding
        background = (130, 0, 0) if selected == len(labels) + 1 else (40, 40, 40)
        display.blit_rect(back_x, back_y, back_w, back_h, background, border=2, Alpha=255)
        display.blit_text(self.tr('Fiesta-back', 'Retour'), back_x, back_y, back_w, back_h, color=text_color)
        zones['back'] = (back_x, back_y, back_w, back_h)

        display.update_screen()
        return zones

    def choose_mini_game(self, actual_round):
        """
        Let the players choose the mini-game of the manche.
        """
        labels = self.choice_labels()
        allowed = self.available_games()
        back = len(labels) + 1
        selected = 1
        while True:
            zones = self.draw_choice_menu(actual_round, labels, allowed, selected)
            key = self.rpi.listen_inputs(['arrows'],
                                         ['enter', 'single-click', 'PLAYERBUTTON', 'GAMEBUTTON', 'resize', 'TOGGLEFULLSCREEN'],
                                         context='game')
            choice = False
            by_dart = False
            if isinstance(key, tuple):
                clicked = self.display.is_clicked(zones, key)
                if clicked == 'back':
                    return CHOICE_BACK
                if clicked:
                    selected = int(clicked)
                    choice = labels[selected - 1][0]
            elif isinstance(key, str):
                hit = key.upper()
                if key in ('GAMEBUTTON', 'BTN_GAMEBUTTON', 'BTN_BACK', 'BTN_CANCEL', 'escape'):
                    return CHOICE_BACK
                if hit in ('SB', 'DB'):
                    choice, by_dart = None, True
                elif len(hit) > 1 and hit[0] in 'SDT' and hit[1:].isdigit() and 1 <= int(hit[1:]) <= 20:
                    idx = int(hit[1:]) - 1
                    if idx < len(labels) - 1:
                        choice, by_dart = labels[idx][0], True
                elif key in ('enter', 'PLAYERBUTTON', 'BTN_VALIDATE', 'BTN_NEXTPLAYER'):
                    if selected == back:
                        return CHOICE_BACK
                    choice = labels[selected - 1][0]
                elif key in ('left', 'BTN_LEFT'):
                    selected = (selected - 2) % back + 1
                elif key in ('right', 'BTN_RIGHT'):
                    selected = selected % back + 1
                elif key in ('up', 'BTN_UP'):
                    if selected == back:
                        selected = len(labels)
                    else:
                        selected = back if selected <= CHOICE_COLUMNS else selected - CHOICE_COLUMNS
                elif key in ('down', 'BTN_DOWN'):
                    if selected == back:
                        selected = 1
                    else:
                        selected = back if selected + CHOICE_COLUMNS > len(labels) else selected + CHOICE_COLUMNS
            if choice is False:
                continue
            if choice is None:
                choice = self.rng.choice(allowed)
            elif choice not in allowed:
                self.display.play_sound('plouf')
                continue
            self.display.play_sound('next_player')
            if by_dart:
                self.display.press_player(self.tr('Fiesta-remove-dart', 'Retirez la fléchette et appuyez sur Joueur suivant'))
                # (the screen touched too, with the buttons on the screen)
                touch = self.display.is_true(self.display.config.get_value('SectionGlobals', 'onscreenbuttons'))
                while True:
                    key = self.rpi.listen_inputs([], ['enter', 'PLAYERBUTTON'] + (['single-click'] if touch else []), context='game')
                    if key in ('enter', 'PLAYERBUTTON', 'BTN_VALIDATE', 'BTN_NEXTPLAYER') or isinstance(key, tuple):
                        break
            self.logs.log("DEBUG", f"Fiesta : round {actual_round} chosen mini-game {choice}")
            return choice

    def leave_game(self):
        """
        Back button of the choice menu : interrupt the game like the Game button does
        """
        self.logs.log("DEBUG", "Fiesta : game left from the mini-game choice menu")
        try:
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, unicode='', mod=0))
        except Exception as exception: # pylint: disable=broad-except
            self.logs.log("ERROR", f"Fiesta : unable to leave the game : {exception}")

    def get_round_params(self, actual_round):
        """
        Random values shared by all players of a manche (garantit l'equite des seuils)
        """
        if actual_round not in self.round_params:
            mini_game = self.mini_game(actual_round)
            params = {}
            if mini_game in ('CHASSE_DOUBLES', 'CHASSE_TRIPLES'):
                params['targets'] = self.rng.sample(range(1, 21), 3)
            elif mini_game in ('COUNT_UP_NUMERO', 'COUP_UNIQUE'):
                params['target'] = self.rng.randint(1, 20)
            elif mini_game == 'COUNT_UP_VERT_ROUGE':
                params['plus'] = self.rng.sample(range(1, 21), 10)
            elif mini_game == 'PLUS_OU_MOINS':
                params['condition'] = self.rng.choice(['HIGH', 'LOW'])
                if params['condition'] == 'HIGH':
                    val = self.rng.randrange(40, 90, 5)      ### reduction mini, maxi, pas  ==>90, 150, 5
                    params['target'] = val
                    params['devil_target'] = val + 20       ### devil augmente de 20
                else:
                    val = self.rng.randint(30, 45)       ####  augmentation mini, maxi    ==> 18, 32
                    params['target'] = val
                    params['devil_target'] = max(20, val - 10)     ### diminue de 3 avec unminimum de 20 points a faire 
            elif mini_game == 'CHALLENGE_SUITE':
                params['suite'] = list(self.rng.choice(CHALLENGE_SUITES))
            elif mini_game == 'CHALLENGE_VOISINS':
                params['voisin'] = list(self.rng.choice(CHALLENGE_VOISINS))
            elif mini_game == 'CHALLENGE_MULTIPLE':
                params['mult'] = self.rng.randint(3, 6)
            elif mini_game == 'CHALLENGE_PARITE':
                params['parity_type'] = self.rng.choice(['EVEN', 'ODD'])
            elif mini_game == 'CHALLENGE_COULEUR':
                params['color_code'] = self.rng.choice(['WHITE', 'BLUE'])
            elif mini_game == 'CHALLENGE_BOMBE':
                params['bomb_nums'] = self.rng.sample(range(1, 21), 10)
            elif mini_game in ('CHALLENGE_ANIMAL', 'CHALLENGE_1_ANIMAL'):
                params['animal'] = self.rng.randint(1, 20)
            elif mini_game == 'CHALLENGE_777':
                params['target_777'] = 777
                params['approach_min'] = 710
                params['approach_max'] = 745
                params['start_777'] = self.rng.randint(params['approach_min'], params['approach_max'])
            elif mini_game == 'CHALLENGE_SUP_INF':
                params['direction'] = self.rng.choice(['SUP', 'INF'])
            elif mini_game == 'CHALLENGE_LIMITE':
                params['limit_mode'] = self.rng.choice(['UNDER', 'LOWER'])
                if params['limit_mode'] == 'UNDER':
                    val = self.rng.randint(40, 80)
                    params['limit_val'] = val
                    params['limit_devil'] = val + 15
                else:
                    val = self.rng.randint(18, 35)
                    params['limit_val'] = val
                    params['limit_devil'] = max(10, val - 8)
            elif mini_game == 'CHALLENGE_CIBLE_SCORE':
                min_s = self.rng.randint(40, 60)
                max_s = self.rng.randint(65, 100)
                params['min_s'] = min_s
                params['max_s'] = max_s
                params['devil_min'] = min_s + 10
                params['devil_max'] = max(min_s + 15, max_s - 10)
            self.round_params[actual_round] = params
        return self.round_params[actual_round]

    def get_turn_params(self, actual_round, player):
        """
        Random values for a player's turn
        """
        key = (actual_round, player.ident)
        if key not in self.turn_params:
            params = {'devil': self.devil and self.rng.randint(1, 100) <= self.devil_chance}
            self.turn_params[key] = params
        return self.turn_params[key]

    def get_dart_params(self, actual_round, player, player_launch):
        """
        Random values for a single dart
        """
        key = (actual_round, player.ident, player_launch)
        if key not in self.dart_params:
            mini_game = self.mini_game(actual_round)
            devil = self.is_devil(player, actual_round)
            params = {}
            if mini_game == 'COUNT_UP_CHANCE':
                pool = [-1, 0, 1, 2, 3, 5] if devil else [0, 1, 1, 2, 2, 3, 5]
                params['mult'] = self.rng.choice(pool)
            elif mini_game == 'CIBLE_BALADEUSE':
                params['target'] = self.rng.randint(1, 20)
            elif mini_game == 'ZONE_ROUGE':
                if player_launch == 1:
                    size = OUT_START_DEVIL if devil else OUT_START
                    params['out'] = self.rng.sample(range(1, 21), size)
                else:
                    previous = self.get_dart_params(actual_round, player, player_launch - 1)['out']
                    free = [num for num in range(1, 21) if num not in previous]
                    grow = OUT_GROW_DEVIL if devil else OUT_GROW
                    params['out'] = previous + self.rng.sample(free, min(grow, len(free) - 1))
            elif mini_game == 'CARROUSEL':
                numbers = self.rng.sample(range(1, 21), 5)
                params['gold'] = numbers[:2]
                params['blue'] = numbers[2:]
            self.dart_params[key] = params
        return self.dart_params[key]

    def rule_text(self, players, actual_round, actual_player, player_launch):
        """
        Return (title, rule) for current dart
        """
        mini_game = self.mini_game(actual_round)
        player = players[actual_player]
        devil = self.is_devil(player, actual_round)
        values = {}
        values.update(self.get_round_params(actual_round))
        values.update(self.get_turn_params(actual_round, player))
        values.update(self.get_dart_params(actual_round, player, player_launch))
        if devil and mini_game in ('CHASSE_DOUBLES', 'CHASSE_TRIPLES'):
            values['targets'] = values['targets'][:1]
        if 'out' in values:
            values['count'] = len(values['out'])
        if 'suite' in values:
            values['suite_label'] = ' - '.join(str(num) for num in values['suite'])
            next_idx = min(player.fi_seq_idx, len(values['suite']) - 1)
            values['next_num'] = values['suite'][next_idx]
        if 'voisin' in values:
            values['voisin_label'] = ' - '.join(str(num) for num in values['voisin'])
        if 'parity_type' in values:
            values['parity'] = self.tr('Fiesta-even', 'PAIRS') if values['parity_type'] == 'EVEN' \
                else self.tr('Fiesta-odd', 'IMPAIRS')
        if 'color_code' in values:
            values['color_name'] = self.tr('Fiesta-white', 'BLANCHE') if values['color_code'] == 'WHITE' \
                else self.tr('Fiesta-blue', 'BLEUE')
        if 'direction' in values:
            if values['direction'] == 'SUP':
                values['sup_inf_sign'] = '>'
                values['sup_inf_label'] = self.tr('Fiesta-higher-than', 'supérieure à')
            else:
                values['sup_inf_sign'] = '<'
                values['sup_inf_label'] = self.tr('Fiesta-lower-than', 'inférieure à')
        if 'limit_mode' in values:
            values['limit_sign'] = '>' if values['limit_mode'] == 'UNDER' else '<'
        if mini_game == 'COUNT_UP_BOULE_NEIGE':
            values['mult'] = player.fi_chain
        if mini_game == 'PLUS_OU_MOINS':
            values['sign'] = self.tr('Fiesta-more-than', 'plus de') if values['condition'] == 'HIGH' \
                else self.tr('Fiesta-less-than', 'moins de')
        if mini_game == 'CHALLENGE_777':
            values['start_777'] = player.fi_777_base or values.get('start_777', 710)
        for key in ('targets', 'gold', 'blue', 'out'):
            if key in values:
                values[key] = ' '.join(str(num) for num in values[key])
        if 'out' in values:
            values['targets'] = values['out']

        title = self.tr(f'Fiesta-name-{mini_game}', MINI_GAMES[mini_game]['name'])
        if devil:
            rule = self.tr(f'Fiesta-devil-{mini_game}', MINI_GAMES[mini_game]['devil'])
        else:
            rule = self.tr(f'Fiesta-rule-{mini_game}', MINI_GAMES[mini_game]['rule'])
        try:
            title = title.format(**values)
            rule = rule.format(**values)
        except (KeyError, IndexError, ValueError):
            pass
        if self.solo_goal(actual_round) is not None:
            rule = f"{rule} ({self.tr('Fiesta-goal', 'objectif')} {self.solo_goal_text(actual_round)})"
        if devil:
            title = f"{self.tr('Fiesta-devil-tag', 'DIABLE')} - {title}"
        if actual_round >= self.max_round:
            title = f"{title} - {self.tr('Fiesta-last-round', 'DERNIÈRE MANCHE x2')}"
        return title, rule

    def leds(self, numbers, color, mults='SDT'):
        """
        Build leds list for numbers ('B' for bull)
        """
        result = []
        for num in numbers:
            if num == 'B':
                result += [f'SB#{color}', f'DB#{color}']
            else:
                result += [f'{mult}{num}#{color}' for mult in mults]
        return result

    def leds_by_points(self, color, predicate):
        """
        Build LEDs list for all board hits (S/D/T 1..20 + SB/DB) matching predicate(hit, points)
        """
        result = []
        for num in range(1, 21):
            for mult in ('S', 'D', 'T'):
                hit = f'{mult}{num}'
                if predicate(hit, self.hit_points(hit)):
                    result.append(f'{hit}#{color}')
        for hit in ('SB', 'DB'):
            if predicate(hit, self.hit_points(hit)):
                result.append(f'{hit}#{color}')
        return result

    def set_leds(self, players, actual_round, actual_player, player_launch):
        """
        Light the target according to the mini-game and its rule
        """
        mini_game = self.mini_game(actual_round)
        player = players[actual_player]
        devil = self.is_devil(player, actual_round)
        round_params = self.get_round_params(actual_round)
        dart_params = self.get_dart_params(actual_round, player, player_launch)
        leds = []
        blink = []

        if mini_game == 'PLEIN_CENTRE':
            leds = ['DB#green'] if devil else self.leds(['B'], 'green')
        elif mini_game in ('CHASSE_DOUBLES', 'CHASSE_TRIPLES'):
            targets = round_params['targets'][:1] if devil else round_params['targets']
            seg = 'D' if mini_game == 'CHASSE_DOUBLES' else 'T'
            leds = self.leds(targets, 'red' if devil else 'green', seg)
        elif mini_game == 'COUNT_UP_SANS_BULL':
            blink = self.leds(['B'], 'red')
        elif mini_game in ('COUNT_UP_CENTRE', 'COUNT_UP_UNE_FLECHE_CENTRE', 'CHALLENGE_1_BULL'):
            leds = ['DB#green'] if (devil and mini_game == 'CHALLENGE_1_BULL') else self.leds(['B'], 'green')
        elif mini_game == 'COUNT_UP_NUMERO':
            leds = self.leds([round_params['target']], 'green', 'DT' if devil else 'SDT')
        elif mini_game == 'COUP_UNIQUE':
            blink = self.leds([round_params['target']], 'green', 'DT' if devil else 'SDT')
        elif mini_game == 'COUNT_UP_VERT_ROUGE':
            leds = self.leds(round_params['plus'], 'green') \
                + self.leds([num for num in range(1, 21) if num not in round_params['plus']], 'red')
        elif mini_game == 'CIBLE_BALADEUSE':
            blink = self.leds([dart_params['target']], 'gold', 'DT' if devil else 'SDT')
        elif mini_game == 'ZONE_ROUGE':
            leds = self.leds(dart_params['out'], 'red')
        elif mini_game == 'CARROUSEL':
            leds = self.leds(dart_params['gold'], 'gold') + self.leds(dart_params['blue'], 'blue')
        elif mini_game == 'ZONE_ECLAIR':
            self.speed_zone_shown = self.speed_zone(actual_round, player, self.elapsed(player))
            leds = self.leds(self.speed_zone_shown, 'green')
        elif mini_game in ('COUNT_UP', 'COUNT_UP_UNE_FLECHE'):
            leds = self.leds_by_points('green', lambda hit, pts: not (devil and self.is_single(hit)))
        elif mini_game == 'COUNT_UP_CHANCE':
            mult = dart_params.get('mult', 1)
            color = 'red' if mult < 0 else ('amber' if mult == 0 else 'green')
            leds = self.leds(range(1, 21), color) + self.leds(['B'], color)
        elif mini_game == 'COUNT_UP_BOULE_NEIGE':
            leds = self.leds(range(1, 21), 'green') + self.leds(['B'], 'green')
            blink = self.leds(range(1, 21), 'gold', 'DT') + self.leds(['B'], 'gold')
        elif mini_game == 'PLUS_OU_MOINS':
            target_val = round_params['devil_target'] if devil else round_params['target']
            if round_params.get('condition') == 'LOW':
                remaining = max(0, target_val - player.fi_score)
                leds = self.leds_by_points('green', lambda hit, pts: pts < remaining)
                blink = self.leds_by_points('red', lambda hit, pts: pts >= remaining)
            else:
                leds = self.leds(range(1, 21), 'green') + self.leds(['B'], 'green')
        elif mini_game == 'CHALLENGE_SUITE':
            suite = round_params['suite']
            if devil:
                next_num = suite[min(player.fi_seq_idx, len(suite) - 1)]
                leds = self.leds([next_num], 'green')
            else:
                remaining = [n for n in suite if n not in player.fi_seq_done]
                leds = self.leds(remaining if remaining else suite, 'green')
        elif mini_game == 'CHALLENGE_VOISINS':
            voisin = round_params['voisin']
            remaining = [n for n in voisin if n not in player.fi_seq_done]
            leds = self.leds(remaining if remaining else voisin, 'cyan')
        elif mini_game == 'CHALLENGE_MULTIPLE':
            mult_val = round_params['mult']
            valid_mults = CHALLENGE_MULTIPLES.get(mult_val, [])
            leds = self.leds_by_points(
                'green',
                lambda hit, pts: pts in valid_mults
                and (not devil or hit[:1] in ('D', 'T') or self.is_bull(hit))
            )
        elif mini_game == 'CHALLENGE_PARITE':
            is_even = round_params['parity_type'] == 'EVEN'
            nums = [n for n in range(1, 21) if (n % 2 == 0) == is_even]
            leds = self.leds(nums, 'green')
            if devil:
                blink = self.leds(['B'], 'red')
        elif mini_game == 'CHALLENGE_COULEUR':
            color_hits = CHALLENGE_WHITE_HITS if round_params['color_code'] == 'WHITE' else CHALLENGE_BLUE_HITS
            led_color = 'white' if round_params['color_code'] == 'WHITE' else 'blue'
            if devil:
                leds = [f'{h}#{led_color}' for h in color_hits if h[0] in ('D', 'T')]
            else:
                leds = [f'{h}#{led_color}' for h in color_hits]
        elif mini_game == 'CHALLENGE_BOMBE':
            if time.monotonic() < self.bomb_blink_until:
                blink = self.leds(round_params['bomb_nums'], 'red') + self.leds(['B'], 'red')
            else:
                leds = []
                blink = []
        elif mini_game in ('CHALLENGE_ANIMAL', 'CHALLENGE_1_ANIMAL'):
            animal_num = round_params['animal']
            leds = self.leds([animal_num], 'gold', 'DT' if devil else 'SDT')
        elif mini_game == 'CHALLENGE_777':
            if player.fi_failed:
                leds = []
            else:
                target_777 = round_params['target_777']
                current_total = player.fi_777_base + player.fi_score
                max_pts = max(0, target_777 - current_total)
                leds = self.leds_by_points('green', lambda hit, pts: pts <= max_pts)
                if devil:
                    blink = self.leds_by_points('red', lambda hit, pts: pts > max_pts)
        elif mini_game == 'CHALLENGE_SUP_INF':
            last_pts = player.fi_last_dart_pts
            if last_pts is None:
                leds = self.leds(range(1, 21), 'green') + self.leds(['B'], 'green')
            elif round_params.get('direction') == 'SUP':
                leds = self.leds_by_points('green', lambda hit, pts: pts > last_pts)
                if devil:
                    blink = self.leds_by_points('red', lambda hit, pts: pts <= last_pts)
            else:
                leds = self.leds_by_points('green', lambda hit, pts: pts < last_pts)
                if devil:
                    blink = self.leds_by_points('red', lambda hit, pts: pts >= last_pts)
        elif mini_game in ('CHALLENGE_FORTUNE_BASE', 'CHALLENGE_FORTUNE'):
            leds = self.leds(range(1, 21), 'gold') + self.leds(['B'], 'gold')
        elif mini_game == 'CHALLENGE_LIMITE':
            limit_val = round_params['limit_devil'] if devil else round_params['limit_val']
            if round_params['limit_mode'] == 'UNDER':
                needed = max(0, limit_val + 1 - player.fi_score)
                leds = self.leds_by_points('green', lambda hit, pts: pts >= needed)
            else:
                remaining = max(0, limit_val - player.fi_score)
                leds = self.leds_by_points('green', lambda hit, pts: pts < remaining)
                blink = self.leds_by_points('red', lambda hit, pts: pts >= remaining)
        elif mini_game == 'CHALLENGE_CIBLE_SCORE':
            min_s = round_params['devil_min'] if devil else round_params['min_s']
            max_s = round_params['devil_max'] if devil else round_params['max_s']
            leds = self.leds_by_points('green', lambda hit, pts: min_s <= player.fi_score + pts <= max_s)
            blink = self.leds_by_points('red', lambda hit, pts: player.fi_score + pts > max_s)
        elif mini_game == 'CHALLENGE_1_FLECHE':
            if devil:
                leds = self.leds(range(1, 21), 'green', 'S')
            else:
                leds = self.leds(range(1, 21), 'green') + self.leds(['B'], 'green')
        elif mini_game == 'CHALLENGE_1_TRIPLE':
            leds = ['T20#green'] if devil else self.leds(range(1, 21), 'green', 'T')
        elif mini_game == 'CHALLENGE_1_DOUBLE':
            leds = ['D20#green'] if devil else self.leds(range(1, 21), 'green', 'D')
        elif mini_game == 'CHALLENGE_1_SIMPLE':
            leds = ['S20#green'] if devil else self.leds(range(1, 21), 'green', 'S')

        self.rpi.set_target_leds('|'.join(leds))
        self.rpi.set_target_leds_blink('|'.join(blink))

    def col_display(self, player):
        """
        Display manche score in column 4
        """
        if player.fi_display != '':
            player.columns[4] = (player.fi_display, 'str')
        else:
            player.columns[4] = (player.fi_score, 'int')

    ##############
    # Scoring
    ##############
    def score_dart(self, hit, player, actual_round, player_launch):
        """
        Compute a dart. Return (value displayed, good hit, end of turn)
        """
        mini_game = self.mini_game(actual_round)
        devil = self.is_devil(player, actual_round)
        round_params = self.get_round_params(actual_round)
        dart_params = self.get_dart_params(actual_round, player, player_launch)
        points = self.hit_points(hit)
        mult, _ = self.split_key(hit, multiplier=True)
        number = self.number(hit)
        value = 0
        end_turn = False

        if mini_game == 'PLEIN_CENTRE':
            if hit == 'DB':
                value = 2
            elif hit == 'SB' and not devil:
                value = 1
            player.fi_score += value

        elif mini_game in ('CHASSE_DOUBLES', 'CHASSE_TRIPLES'):
            seg = 'D' if mini_game == 'CHASSE_DOUBLES' else 'T'
            targets = round_params['targets'][:1] if devil else round_params['targets']
            if hit[:1] == seg and number in targets:
                value = 1
            player.fi_score += value

        elif mini_game == 'COUNT_UP_SANS_BULL':
            if self.is_bull(hit):
                player.fi_score = 0
                end_turn = devil
                self.col_display(player)
                return 'BULL', False, end_turn
            value = points
            player.fi_score += value

        elif mini_game == 'COUNT_UP':
            value = 0 if devil and self.is_single(hit) else points
            player.fi_score += value

        elif mini_game == 'COUNT_UP_CENTRE':
            if self.is_bull(hit):
                value = CENTER_POINTS[hit]
            elif not devil:
                value = CENTER_POINTS[hit[:1]]
            player.fi_score += value

        elif mini_game == 'COUNT_UP_NUMERO':
            if number == round_params['target'] and not (devil and self.is_single(hit)):
                value = points
            player.fi_score += value

        elif mini_game == 'COUNT_UP_CHANCE':
            value = points * dart_params['mult']
            player.fi_score += value

        elif mini_game == 'COUNT_UP_BOULE_NEIGE':
            value = points * player.fi_chain
            player.fi_score += value
            if hit[:1] in ('D', 'T') or self.is_bull(hit):
                player.fi_chain *= 2
            elif devil:
                player.fi_chain = 1

        elif mini_game == 'COUNT_UP_VERT_ROUGE':
            if number == 'B' or number in round_params['plus']:
                value = points
            else:
                value = -points * (2 if devil else 1)
            player.fi_score += value

        elif mini_game == 'PLUS_OU_MOINS':
            target_val = round_params['devil_target'] if devil else round_params['target']
            value = points
            player.fi_score += value
            if round_params['condition'] == 'LOW' and player.fi_score >= target_val:
                player.fi_failed = True
                end_turn = True

        elif mini_game == 'CIBLE_BALADEUSE':
            if number == dart_params['target'] and not (devil and mult == 1):
                value = mult
            player.fi_score += value

        elif mini_game == 'ZONE_ROUGE':
            if number in dart_params['out']:
                player.fi_failed = True
                player.fi_display = 'OUT'
                self.col_display(player)
                return 'OUT', False, True
            value = points
            player.fi_score += value

        elif mini_game == 'CARROUSEL':
            if number in dart_params['gold']:
                factor = 4
            elif number in dart_params['blue']:
                factor = 2
            else:
                factor = 0 if devil else 1
            value = points * factor
            player.fi_score += value

        elif mini_game == 'MACHINE_A_SOUS':
            if isinstance(self.overlay, DigitsRoller) and self.overlay.last_elapsed is not None:
                value = rolling_digit(self.overlay.last_elapsed, len(player.fi_digits), devil)
            elif player.fi_chrono is None:
                value = 0
            else:
                value = rolling_digit(self.dart_time - player.fi_chrono, len(player.fi_digits), devil)
            self.freeze_digit(player, actual_round, value)
            self.col_display(player)
            return value, True, False

        elif mini_game == 'CHALLENGE_CHRONO_AVEUGLE':
            if player.fi_chrono is None:
                delta_cs = BLIND_MISS_PENALTY_CS
                good = False
                disp = f"{delta_cs / 1000:.3f}"
            else:
                remaining = CHRONO_ZERO_DURATION - (self.dart_time - player.fi_chrono)
                if remaining >= 0:
                    delta_cs = int(round(remaining * 1000))
                    good = True
                    disp = f"{delta_cs / 1000:.3f}"
                else:
                    delta_cs = BLIND_MISS_PENALTY_CS
                    good = False
                    disp = f"{delta_cs / 1000:.3f}"
            self.record_blind_dart_cs(player, delta_cs)
            self.col_display(player)
            return disp, good, False

        elif mini_game in ('CHRONO_ZERO', 'CHALLENGE_1_CHRONO'):
            if player.fi_chrono is None:
                player.fi_score = WORST_SCORE - BLIND_MISS_PENALTY_CS
                player.fi_display = f"{BLIND_MISS_PENALTY_CS / 1000:.3f}"
                good = False
            else:
                remaining = CHRONO_ZERO_DURATION - (self.dart_time - player.fi_chrono)
                if remaining >= 0:
                    player.fi_score = -int(round(remaining * 1000))
                    player.fi_display = f"{remaining:.3f}"
                    good = True
                else:
                    player.fi_score = WORST_SCORE - BLIND_MISS_PENALTY_CS
                    player.fi_display = f"{BLIND_MISS_PENALTY_CS / 1000:.3f}"
                    good = False
            self.col_display(player)
            return player.fi_display, good, True

        elif mini_game == 'ZONE_ECLAIR':
            if number in self.speed_zone_shown:
                value = 1
            player.fi_score += value

        elif mini_game == 'COUP_UNIQUE':
            if number == round_params['target'] and not (devil and mult == 1):
                value = 1
                player.fi_score = 1

        elif mini_game == 'CHALLENGE_SUITE':
            suite = round_params['suite']
            if devil:
                expected = suite[min(player.fi_seq_idx, len(suite) - 1)]
                if number == expected:
                    value = 1
                    player.fi_score += 1
                    player.fi_seq_idx += 1
            else:
                if isinstance(number, int) and number in suite and number not in player.fi_seq_done:
                    value = 1
                    player.fi_score += 1
                    player.fi_seq_done.add(number)

        elif mini_game == 'CHALLENGE_VOISINS':
            voisin = round_params['voisin']
            if isinstance(number, int) and number in voisin and number not in player.fi_seq_done:
                value = 1
                player.fi_score += 1
                player.fi_seq_done.add(number)
            if devil and player_launch == self.nb_darts and len(player.fi_seq_done) < 3:
                player.fi_score = 0

        elif mini_game == 'CHALLENGE_MULTIPLE':
            mult_val = round_params['mult']
            valid_mults = CHALLENGE_MULTIPLES.get(mult_val, [])
            is_valid = points in valid_mults and (not devil or hit[:1] in ('D', 'T') or self.is_bull(hit))
            value = 1 if is_valid else 0
            player.fi_score += value

        elif mini_game == 'CHALLENGE_PARITE':
            is_even_target = round_params['parity_type'] == 'EVEN'
            if devil and self.is_bull(hit):
                value = 0
            elif isinstance(number, int) and ((number % 2 == 0) == is_even_target):
                value = points
                player.fi_score += value

        elif mini_game == 'CHALLENGE_COULEUR':
            color_hits = CHALLENGE_WHITE_HITS if round_params['color_code'] == 'WHITE' else CHALLENGE_BLUE_HITS
            if hit in color_hits and (not devil or hit[:1] in ('D', 'T')):
                value = points
                player.fi_score += value

        elif mini_game == 'CHALLENGE_BOMBE':
            if number in round_params['bomb_nums'] or self.is_bull(hit):
                if devil:
                    player.fi_score = 0
                    end_turn = True
                self.col_display(player)
                return 'BOMBE', False, end_turn
            value = 1
            player.fi_score += 1

        elif mini_game in ('CHALLENGE_ANIMAL', 'CHALLENGE_1_ANIMAL'):
            if number == round_params['animal'] and (not devil or hit[:1] in ('D', 'T')):
                value = 1
            else:
                value = 0
            player.fi_score += value

        elif mini_game == 'CHALLENGE_777':
            target_777 = round_params['target_777']
            if player.fi_failed:
                player.fi_score = 0
                self.col_display(player)
                return 0, False, devil
            projected_total = player.fi_777_base + player.fi_score + points
            if projected_total > target_777:
                player.fi_score = 0
                player.fi_failed = True
                player.fi_display = f"BUST>{target_777}"
                self.col_display(player)
                return 'BUST', False, True
            value = points
            player.fi_score += value
            player.fi_display = f"{player.fi_777_base + player.fi_score}/{target_777}"

        elif mini_game == 'CHALLENGE_SUP_INF':
            direction = round_params['direction']
            if player.fi_last_dart_pts is None:
                ok = True
            elif direction == 'SUP':
                ok = points > player.fi_last_dart_pts
            else:
                ok = points < player.fi_last_dart_pts
            player.fi_last_dart_pts = points
            if ok:
                value = 1
                player.fi_score += 1
            elif devil:
                player.fi_score = 0

        elif mini_game in ('CHALLENGE_FORTUNE_BASE', 'CHALLENGE_FORTUNE'):
            factors = {1: 1, 2: 2, 3: 3} if mini_game == 'CHALLENGE_FORTUNE_BASE' else {1: 5, 2: 10, 3: 15}
            factor = factors.get(player_launch, 1)
            if points == 0:
                value = 0
                if devil:
                    player.fi_score = 0
            else:
                value = points * factor
                player.fi_score += value

        elif mini_game == 'CHALLENGE_LIMITE':
            value = points
            player.fi_score += value

        elif mini_game == 'CHALLENGE_CIBLE_SCORE':
            value = points
            player.fi_score += value

        elif mini_game == 'CHALLENGE_1_FLECHE':
            if devil:
                value = points * 2 if self.is_single(hit) else 0
            else:
                value = points
            player.fi_score = value

        elif mini_game == 'CHALLENGE_1_BULL':
            if hit == 'DB':
                value = 100
            elif hit == 'SB' and not devil:
                value = 50
            else:
                value = 0
            player.fi_score = value

        elif mini_game == 'CHALLENGE_1_TRIPLE':
            if hit[:1] == 'T' and (not devil or hit == 'T20'):
                value = points
            else:
                value = 0
            player.fi_score = value

        elif mini_game == 'CHALLENGE_1_DOUBLE':
            if hit[:1] == 'D' and (not devil or hit == 'D20'):
                value = points
            else:
                value = 0
            player.fi_score = value

        elif mini_game == 'CHALLENGE_1_SIMPLE':
            if self.is_single(hit) and (not devil or hit == 'S20'):
                value = points
            else:
                value = 0
            player.fi_score = value

        self.col_display(player)
        return value, value > 0, end_turn

    def apply_miss(self, player, actual_round, player_launch):
        """
        Effects of a missed (or not thrown) dart
        """
        if player_launch in player.fi_launches or player.fi_round != actual_round:
            return
        player.fi_launches.append(player_launch)
        player.columns[player_launch - 1] = ('MISS', 'str')
        mini_game = self.mini_game(actual_round)
        if mini_game == 'ZONE_ROUGE':
            player.fi_failed = True
            player.fi_display = 'OUT'
        elif mini_game == 'PLUS_OU_MOINS' \
                and self.get_round_params(actual_round)['condition'] == 'LOW':
            player.fi_failed = True
        elif mini_game == 'COUNT_UP_BOULE_NEIGE':
            player.fi_chain = 1
        elif mini_game == 'MACHINE_A_SOUS':
            self.freeze_digit(player, actual_round, 0)
        elif mini_game == 'CHALLENGE_CHRONO_AVEUGLE':
            self.record_blind_dart_cs(player, BLIND_MISS_PENALTY_CS)
        elif mini_game in ('CHALLENGE_FORTUNE', 'CHALLENGE_FORTUNE_BASE') and self.is_devil(player, actual_round):
            player.fi_score = 0
        elif mini_game == 'CHALLENGE_SUP_INF' and self.is_devil(player, actual_round):
            player.fi_score = 0
            player.fi_last_dart_pts = 0
        elif mini_game == 'CHALLENGE_VOISINS' and self.is_devil(player, actual_round) \
                and player_launch >= self.nb_darts and len(player.fi_seq_done) < 3:
            player.fi_score = 0
        self.col_display(player)

    def player_failed(self, player, actual_round):
        """
        For 'fail' mini-games : did the player fail ?
        """
        if player.fi_round != actual_round:
            return True
        mini_game = self.mini_game(actual_round)
        round_params = self.get_round_params(actual_round)
        devil = self.is_devil(player, actual_round)
        if mini_game == 'ZONE_ROUGE':
            return player.fi_failed
        if mini_game == 'PLUS_OU_MOINS':
            target_val = round_params['devil_target'] if devil else round_params['target']
            if player.fi_failed:
                return True
            if round_params['condition'] == 'HIGH':
                return player.fi_score <= target_val
            return player.fi_score >= target_val
        if mini_game == 'COUP_UNIQUE':
            return player.fi_score < 1
        if mini_game == 'CHALLENGE_LIMITE':
            limit_val = round_params['limit_devil'] if devil else round_params['limit_val']
            if round_params['limit_mode'] == 'UNDER':
                return not (player.fi_score > limit_val)
            return not (player.fi_score < limit_val)
        if mini_game == 'CHALLENGE_CIBLE_SCORE':
            min_s = round_params['devil_min'] if devil else round_params['min_s']
            max_s = round_params['devil_max'] if devil else round_params['max_s']
            return not (min_s <= player.fi_score <= max_s)
        return False

    def solo_succeeded(self, player, actual_round):
        """
        Solo : did the player achieve the manche goal ?
        """
        mini_game = self.mini_game(actual_round)
        if MINI_GAMES[mini_game]['mode'] == 'fail':
            return not self.player_failed(player, actual_round)
        goal = self.solo_goal(actual_round)
        if player.fi_round != actual_round or goal is None:
            return False
        if mini_game == 'CHALLENGE_777':
            return not player.fi_failed and player.fi_score >= goal
        if mini_game == 'CHALLENGE_CHRONO_AVEUGLE':
            return not player.fi_blind_penalized and player.fi_blind_cs <= goal * 1000
        return player.fi_score >= goal

    def end_of_turn(self, players, actual_round, actual_player):
        """
        Player's turn is over.
        """
        player = players[actual_player]
        if self.mini_game(actual_round) == 'MACHINE_A_SOUS' and self.overlay is not None:
            self.stop_overlay()
            self.display.message([player.fi_display], 2000, 'game-green', 'middle', 'huge')
        if isinstance(self.overlay, SpeedOverlay):
            self.stop_overlay()

        if actual_round >= self.max_round and actual_player == len(players) - 1:
            self.resolve_round(players, actual_round)
            return 3 if self.winner not in (None, -1) else 2
        return 1

    def compute_round_base_points(self, players, actual_round):
        """
        Compute base points (+2 / +1 / 0) for each player on a manche using dense ranking
        with ties taking the points of their rank. In 'low' mode, players who did not play
        or scored 0 on a count/points game get 0 points, while negative scores (like
        Chrono Aveugle, Chrono Zero, 1 Fleche Chrono or Vert/Rouge) remain ranked.
        For 'fail' games, only non-failed players are ranked among themselves and failed
        players receive 0.
        """
        mini_game = self.mini_game(actual_round)
        is_fail_mode = MINI_GAMES[mini_game]['mode'] == 'fail'
        base_points = {player.ident: 0 for player in players}

        if self.solo:
            for player in players:
                if self.solo_succeeded(player, actual_round):
                    base_points[player.ident] = SOLO_WIN_POINTS
            return base_points

        if is_fail_mode:
            eligible = [player for player in players if not self.player_failed(player, actual_round)]
        else:
            eligible = []
            for player in players:
                if player.fi_round != actual_round:
                    continue
                if mini_game == 'CHALLENGE_777' and player.fi_failed:
                    continue
                if mini_game in ('CHALLENGE_CHRONO_AVEUGLE', 'CHRONO_ZERO', 'CHALLENGE_1_CHRONO'):
                    if player.fi_score <= WORST_SCORE:
                        continue
                elif mini_game == 'COUNT_UP_VERT_ROUGE':
                    if player.fi_score == 0:
                        continue
                else:
                    if player.fi_score <= 0:
                        continue
                eligible.append(player)

        if not eligible:
            return base_points

        score_map = {player.ident: player.fi_score for player in eligible}
        distinct_scores = sorted(set(score_map.values()), reverse=True)
        score_to_pts = {
            score: RANK_POINTS.get(rank_idx, 0)
            for rank_idx, score in enumerate(distinct_scores)
        }
        for player in eligible:
            base_points[player.ident] = score_to_pts[score_map[player.ident]]
        return base_points

    def find_penalty_losers(self, players, actual_round):
        """
        Penalty mode (Fiesta0.py logic) : determine the losers who receive penalty points
        """
        mini_game = self.mini_game(actual_round)
        if MINI_GAMES[mini_game]['mode'] == 'fail':
            return [player for player in players if self.player_failed(player, actual_round)]
        if self.solo:
            return [player for player in players if not self.solo_succeeded(player, actual_round)]
        scores = {}
        for player in players:
            if player.fi_round != actual_round:
                scores[player.ident] = WORST_SCORE
            elif mini_game == 'CHALLENGE_777' and player.fi_failed:
                scores[player.ident] = WORST_SCORE
            else:
                scores[player.ident] = player.fi_score
        lowest = min(scores.values())
        return [player for player in players if scores[player.ident] == lowest]

    def resolve_round(self, players, actual_round):
        """
        Resolve manche points (positive +2/+1/0 or Fiesta0 penalty mode) only once per manche
        """
        if actual_round in self.resolved or self.programme is None:
            return
        self.resolved.append(actual_round)
        self.programme_used = True
        mini_game = self.mini_game(actual_round)
        messages = [self.mini_game_name(actual_round)]

        if self.penalty_mode:
            losers = self.find_penalty_losers(players, actual_round)
            loser_ids = {player.ident for player in losers}
            for player in players:
                devil = self.is_devil(player, actual_round)
                if devil:
                    player.devil_count += 1
                if player.ident in loser_ids:
                    penalty = PENALTY
                    if actual_round >= self.max_round:
                        penalty *= LAST_ROUND_MULT
                    if devil:
                        penalty *= DEVIL_PENALTY_MULT
                    player.score += penalty
                    player.lost_rounds += 1
                    player.columns[6] = (f'+{penalty}', 'str', 'game-red')
                    messages.append(
                        self.tr('Fiesta-plus-drink' if self.drink_mode else 'Fiesta-plus-penalty',
                                '{name} : +{points} à boire' if self.drink_mode else '{name} : pénalité +{points}')
                        .replace('{name}', player.name).replace('{points}', str(penalty))
                    )
                else:
                    player.won_rounds += 1
                    player.columns[6] = ('0', 'str')
            if not losers:
                messages.append(
                    self.tr('Fiesta-nobody-drinks', 'Personne ne boit !') if self.drink_mode
                    else self.tr('Fiesta-nobody-penalty', 'Aucune pénalité !')
                )
            sound = 'whatamess' if losers else 'next_player'
        else:
            base_points = self.compute_round_base_points(players, actual_round)
            awarded_any = False
            for player in players:
                devil = self.is_devil(player, actual_round)
                if devil:
                    player.devil_count += 1
                pts = base_points.get(player.ident, 0)
                if pts > 0 and actual_round >= self.max_round:
                    pts *= LAST_ROUND_MULT
                if pts > 0:
                    awarded_any = True
                    player.score += pts
                    player.won_rounds += 1
                    player.columns[6] = (f'+{pts}', 'str', 'game-green')
                    messages.append(self.tr('Fiesta-plus-points', '{name} : +{points} pts')
                                    .replace('{name}', player.name).replace('{points}', str(pts)))
                else:
                    player.columns[6] = ('0', 'str')
            if not awarded_any:
                messages.append(self.tr('Fiesta-no-points', 'Aucun point marqué !'))
            sound = 'next_player' if awarded_any else 'whatamess'

        self.logs.log("DEBUG", f"Fiesta round {actual_round} ({mini_game}) : {' / '.join(messages)}")
        self.refresh_stats(players, actual_round)
        if actual_round >= self.max_round:
            self.winner = self.find_winner(players)
        self.display.play_sound(sound)
        try:
            self.dmd.send_text(' / '.join(messages[1:]))
        except Exception as exception: # pylint: disable=broad-except
            self.logs.log("ERROR", f"Fiesta : unable to send to DMD : {exception}")
        self.display.message(messages, 3500, None, 'middle', None)

    def mini_game_name(self, actual_round):
        """
        Name of the mini-game of a manche ('COUNT-UP DU 20')
        """
        mini_game = self.mini_game(actual_round)
        params = self.get_round_params(actual_round)
        fmt = {
            'target': str(params.get('target', '')),
            'suite_label': ' - '.join(str(n) for n in params.get('suite', [])),
            'voisin_label': ' - '.join(str(n) for n in params.get('voisin', [])),
            'mult': str(params.get('mult', '')),
            'parity': self.tr('Fiesta-even', 'PAIRS') if params.get('parity_type') == 'EVEN'
            else self.tr('Fiesta-odd', 'IMPAIRS'),
            'color_name': self.tr('Fiesta-white', 'BLANCHE') if params.get('color_code') == 'WHITE'
            else self.tr('Fiesta-blue', 'BLEUE'),
            'animal': str(params.get('animal', '')),
            'target_777': str(params.get('target_777', '')),
            'sup_inf_sign': '>' if params.get('direction') == 'SUP' else '<',
            'limit_sign': '>' if params.get('limit_mode') == 'UNDER' else '<',
            'limit_val': str(params.get('limit_val', '')),
            'min_s': str(params.get('min_s', '')),
            'max_s': str(params.get('max_s', '')),
        }
        name = self.tr(f'Fiesta-name-{mini_game}', MINI_GAMES[mini_game]['name'])
        try:
            return name.format(**fmt)
        except (KeyError, IndexError, ValueError):
            return name

    def dmd_turn_text(self, players, actual_round, actual_player):
        """
        DMD before the first dart of a player : player and mini-game ('Joueur - CHRONO ZÉRO')
        """
        name = players[actual_player].name
        if self.programme is None:
            return name
        try:
            return f"{name} - {self.mini_game_name(actual_round)}"
        except Exception as exception: # pylint: disable=broad-except
            self.logs.log("ERROR", f"Fiesta : unable to build the DMD text : {exception}")
            return name

    def find_winner(self, players):
        """
        Highest points wins (or fewest penalty points in penalty_mode)
        """
        if self.penalty_mode:
            ranking = sorted(players, key=lambda player: (player.score, player.lost_rounds))
            if len(ranking) > 1 and (ranking[0].score, ranking[0].lost_rounds) \
                    == (ranking[1].score, ranking[1].lost_rounds):
                return None
            return ranking[0].ident

        ranking = sorted(players, key=lambda player: (-player.score, -player.won_rounds))
        if len(ranking) > 1 and (ranking[0].score, ranking[0].won_rounds) \
                == (ranking[1].score, ranking[1].won_rounds):
            return None
        return ranking[0].ident

    ##############
    # Game methods
    ##############
    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        """
        Before each throw - update screen, display score, etc...
        """
        self.infos = ''
        # (Retour at the first dart of the game : the same programme, the players started again)
        if self.programme is None or (actual_round == 1 and actual_player == 0 and player_launch == 1):
            if self.programme is None or self.programme_used:
                self.build_programme()
            if self.resolved or not hasattr(players[0], 'rounds'):
                self.start_players(players)

        # A tick of the chrono : the LED of the target changed here (zone moved, bombs switched off),
        # where the game compares them before and after to send them to the target (sent later, in
        # refresh_game_screen, they were not : the zone stayed lit where it began, issue 35)
        if self.overlay is not None and self.last_pre_dart == (actual_round, actual_player, player_launch):
            self.tick = True
            if isinstance(self.overlay, SpeedOverlay):
                self.update_speed_zone(actual_round, players[actual_player])
            self.update_bomb_leds(actual_round)
            return 0
        if self.mini_game(actual_round) == 'CHALLENGE_BOMBE' \
                and self.last_pre_dart == (actual_round, actual_player, player_launch):
            self.tick = True
            self.update_bomb_leds(actual_round)
            return 0

        if actual_round > 1:
            self.resolve_round(players, actual_round - 1)
            if actual_player == 0 and player_launch == 1:
                self.show_round_recap(players, actual_round - 1)

        if self.choose_game and actual_player == 0 and player_launch == 1 \
                and actual_round not in self.chosen:
            choice = self.choose_mini_game(actual_round)
            if choice == CHOICE_BACK:
                self.leave_game()
                return 0
            self.programme[actual_round - 1] = choice
            self.chosen.append(actual_round)
            self.round_params.pop(actual_round, None)

        self.last_pre_dart = (actual_round, actual_player, player_launch)
        player = players[actual_player]
        mini_game = self.mini_game(actual_round)
        self.nb_darts = MINI_GAMES[mini_game]['darts']
        self.current_launch = player_launch
        self.current_round = actual_round

        if player_launch == 1:
            self.stop_overlay()
            player.reset_darts()
            self.save_turn(players)
            player.fi_round = actual_round
            player.fi_score = WORST_SCORE if mini_game in ('CHRONO_ZERO', 'CHALLENGE_CHRONO_AVEUGLE',
                                                             'CHALLENGE_1_CHRONO') else 0
            player.fi_failed = False
            player.fi_chain = 1
            player.fi_seq_idx = 0
            player.fi_seq_done = set()
            player.fi_last_dart_pts = None
            player.fi_digits = []
            player.fi_launches = []
            player.fi_chrono = None
            player.fi_display = ''
            player.fi_777_base = 0
            player.fi_blind_cs = 0
            player.fi_blind_penalized = False
            for column in range(0, 5):
                player.columns[column] = ('', 'txt')

            turn_params = self.get_turn_params(actual_round, player)
            round_params = self.get_round_params(actual_round)

            if mini_game == 'CHALLENGE_777':
                start_val = round_params.get('start_777', round_params['approach_min'])
                player.fi_777_base = max(player.score, start_val)
                player.fi_display = f"{player.fi_777_base}/{round_params['target_777']}"
                self.col_display(player)

            if mini_game == 'CHALLENGE_BOMBE':
                self.bomb_blink_until = time.monotonic() + BOMB_LED_BLINK_DURATION
                self.bomb_leds_cleared = False
                self.time = ANIMATION_TICK

            if turn_params['devil']:
                player.columns[5] = (self.tr('Fiesta-devil-tag', 'DIABLE'), 'str', 'game-red')
            else:
                player.columns[5] = ('', 'txt')
            if mini_game in ('CHALLENGE_ANIMAL', 'CHALLENGE_1_ANIMAL'):
                player.columns[3] = (round_params['animal'], 'int')
            elif mini_game == 'CHALLENGE_777':
                player.columns[3] = (round_params['target_777'], 'int')
            elif self.solo_goal(actual_round) is not None:
                player.columns[3] = (self.solo_goal_text(actual_round), 'str')
            elif mini_game in ('COUNT_UP_NUMERO', 'COUP_UNIQUE'):
                player.columns[3] = (round_params['target'], 'int')

            if turn_params['devil']:
                self.display.play_sound('penality')
                self.display.message([self.tr('Fiesta-devil-mode', 'MODE DIABLE !'), player.name],
                                     2000, 'game-red', 'middle', 'big')

        if MINI_GAMES[mini_game].get('timing', False):
            if mini_game == 'CHALLENGE_CHRONO_AVEUGLE' or player_launch == 1:
                self.chrono_pending = True

        self.set_leds(players, actual_round, actual_player, player_launch)
        self.logs.log("DEBUG", f"Fiesta : round {actual_round} {mini_game} / player {actual_player} / dart {player_launch}")
        return 0

    def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        """
        After each dart
        """
        self.dart_time = time.monotonic()
        self.last_pre_dart = None
        if isinstance(self.overlay, Countdown):
            self.stop_overlay()
        handler = self.init_handler()
        player = players[actual_player]

        if player_launch in player.fi_launches:
            return handler
        player.fi_launches.append(player_launch)
        # Time for a memory (photo or video of the webcam) ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)

        value, good, end_turn = self.score_dart(hit, player, actual_round, player_launch)

        mini_game = self.mini_game(actual_round)
        devil = self.is_devil(player, actual_round)
        round_params = self.get_round_params(actual_round)

        if mini_game == 'CHALLENGE_777' and not player.fi_failed:
            target_777 = round_params.get('target_777', 777)
            if player.fi_777_base + player.fi_score >= target_777:
                end_turn = True
        elif mini_game == 'CHALLENGE_CIBLE_SCORE':
            max_s = round_params['devil_max'] if devil else round_params['max_s']
            if player.fi_score > max_s:
                player.fi_failed = True
                end_turn = True
        elif mini_game == 'CHALLENGE_LIMITE':
            limit_val = round_params['limit_devil'] if devil else round_params['limit_val']
            if round_params.get('limit_mode') == 'LOWER' and player.fi_score >= limit_val:
                player.fi_failed = True
                end_turn = True

        if mini_game == 'CHALLENGE_CHRONO_AVEUGLE' and player.fi_chrono is not None:
            if good:
                self.display.message([f"{value} s"], 1500, 'game-green', 'middle', 'big')
            else:
                overtime = CHRONO_ZERO_DURATION - (self.dart_time - player.fi_chrono)
                self.display.message([self.phrase('{time} : pénalité de 2 s', time=f'{overtime:.3f}')], 1500, 'game-red', 'middle', 'big')
        elif mini_game in ('CHRONO_ZERO', 'CHALLENGE_1_CHRONO') \
                and player.fi_chrono is not None:
            if good:
                self.display.message([f"{player.fi_display} s"], 2000, 'game-green', 'middle', 'big')
            else:
                overtime = CHRONO_ZERO_DURATION - (self.dart_time - player.fi_chrono)
                self.display.message([self.tr('Fiesta-too-late', 'TROP TARD !'),
                                      self.phrase('{time} : pénalité de 2 s', time=f'{overtime:.3f}')],
                                     2000, 'game-red', 'middle', 'big')

        if isinstance(value, int):
            player.columns[player_launch - 1] = (value, 'int')
            player.add_dart(actual_round, player_launch, hit, score=value)
            player.points += value
        else:
            player.columns[player_launch - 1] = (value, 'str')
            player.add_dart(actual_round, player_launch, hit)

        handler['sound'] = hit if good else 'plouf'
        if mini_game in SILENT_HIT_GAMES:
            handler['sound'] = SILENT_HIT_SOUND if good else 'plouf'
            self.send_dmd(player, actual_round)

        if end_turn or player_launch >= self.nb_darts:
            for launch in range(player_launch + 1, self.nb_darts + 1):
                self.apply_miss(player, actual_round, launch)
            return_code = self.end_of_turn(players, actual_round, actual_player)
            if return_code in (2, 3) or end_turn:
                handler['return_code'] = return_code
        else:
            self.set_leds(players, actual_round, actual_player, min(player_launch + 1, self.nb_darts))

        self.refresh_stats(players, actual_round)
        return handler
        
    def post_round_check(self, players, actual_round, actual_player):
        """
        All players have played the manche
        """
        handler = self.init_handler()
        self.resolve_round(players, actual_round)
        if actual_round >= self.max_round:
            if self.winner is None:
                handler['return_code'] = None
            elif self.winner != -1:
                handler['return_code'] = self.winner
            else:
                handler['return_code'] = -1
            return handler
        handler['return_code'] = -2
        return handler

    def tied_players(self, players):
        """
        A tie at the end : highest points (or fewest penalty points in penalty_mode), then manches
        """
        if self.penalty_mode:
            best = min((player.score, player.lost_rounds) for player in players)
            return [player.name for player in players if (player.score, player.lost_rounds) == best]
        best = max((player.score, player.won_rounds) for player in players)
        return [player.name for player in players if (player.score, player.won_rounds) == best]

    def early_player_button(self, players, actual_player, actual_round):
        """
        Player button pushed before last dart : remaining darts are missed
        """
        self.last_pre_dart = None
        if isinstance(self.overlay, Countdown):
            self.stop_overlay()
        player = players[actual_player]
        for launch in range(self.current_launch, self.nb_darts + 1):
            self.apply_miss(player, actual_round, launch)
        return self.end_of_turn(players, actual_round, actual_player)

    def miss_button(self, players, actual_player, actual_round, player_launch):
        """
        Missed dart
        """
        self.last_pre_dart = None
        if isinstance(self.overlay, Countdown):
            self.stop_overlay()
        player = players[actual_player]
        already_done = player_launch in player.fi_launches
        self.apply_miss(player, actual_round, player_launch)
        player.darts_thrown += 1
        if player_launch >= self.nb_darts and not already_done:
            return_code = self.end_of_turn(players, actual_round, actual_player)
            if return_code in (2, 3):
                return return_code
        return 0

    def refresh_game_screen(self, players, actual_round, max_round, rem_darts, nb_darts, logo, headers, actual_player,
                            TxtOnLogo=False, Wait=False, OnScreenButtons=None, showScores=True, end_of_game=False,
                            endOfSet=None, Set=None, MaxSet=None):
        """
        Standard screen + current mini-game rules under the title
        """
        self.display.ribbon_messages = True
        if self.tick:
            self.tick = False
            if isinstance(self.overlay, SpeedOverlay):
                self.update_speed_zone(actual_round, players[actual_player])
            self.update_bomb_leds(actual_round)
            self.draw_overlay()
            return self.click_zones

        result = None
        arcade = self.programme is not None and not end_of_game and endOfSet is None
        if arcade:
            try:
                result = self.arcade_screen(players, actual_round, logo, actual_player, OnScreenButtons)
                if Wait:
                    pygame.time.wait(Wait)
            except Exception as exception: # pylint: disable=broad-except
                self.logs.log("ERROR", f"Fiesta : arcade screen unavailable : {exception}")
                arcade = False
        if not arcade:
            result = self.classic_screen(players, actual_round, max_round, rem_darts, nb_darts, logo, headers,
                                         actual_player, TxtOnLogo, Wait, OnScreenButtons, showScores,
                                         end_of_game, endOfSet, Set, MaxSet)
        self.update_bomb_leds(actual_round)
        self.start_animations(players, actual_round, actual_player, rem_darts, end_of_game, endOfSet)
        self.click_zones = result
        return result

    def arcade_screen(self, players, actual_round, logo, actual_player, onscreen_buttons):
        """
        Game screen : tags on the top, rule, prediction, one LED card per player (see ArcadeScreen)
        """
        display = self.display
        display.define_constants(len(players))
        display.reset_background()
        background = display.game_background_file(logo)
        if background is not None:
            display.display_background(image=background)
        else:
            display.display_background()
        if display.colorset['game-bg'] is not None:
            display.blit_rect(0, 0, display.res_x, display.res_y, display.colorset['game-bg'])
        if display.game_type == 'online' and display.t_event is not None:
            display.create_thread(rect_array=[(int(display.res_x / 2 - 110), display.margin + int(display.res_y / 5),
                                             int(display.res_y / 36), int(display.res_y / 36))])

        player = players[actual_player]
        mini_game = self.mini_game(actual_round)
        devil = self.is_devil(player, actual_round)
        title, rule = self.rule_text(players, actual_round, actual_player, self.current_launch)
        prediction = self.prediction_text(players, actual_round, actual_player)
        options = []
        if self.penalty_mode:
            options.append((self.tr('Fiesta-penalty-tag', 'PÉNALITÉS'), LED_RED))
        if self.devil:
            options.append((f"{self.tr('Fiesta-devil-tag', 'DIABLE')} {self.devil_chance} %", LED_RED))
        if self.timing_games:
            options.append((self.tr('Fiesta-timing-tag', 'CHRONO'), LED_CYAN))
        if self.include_challenge:
            options.append((self.tr('Fiesta-challenge-tag', 'CHALLENGE'), LED_LIME))
        if not self.three_darts_only:
            options.append((self.tr('Fiesta-1dart-tag', '1 FLÈCHE'), LED_AMBER))
        if self.choose_game:
            options.append((self.tr('Fiesta-choice-tag', 'CHOIX DES MINI-JEUX'), LED_MUTED))
        game_type = self.phrase(f"{display.game_type} game") if display.colorset.get('game-type') is not None else ''
        screen = ArcadeScreen(display)
        touch = onscreen_buttons is True or display.is_true(display.config.get_value('SectionGlobals', 'onscreenbuttons'))
        room = display.touch_bar() if touch else None
        screen.top(f"{self.tr('Fiesta-round', 'Manche').upper()} {actual_round} / {self.max_round}", title, devil,
                   options, game_type, rule, prediction=prediction, room=room)

        nb_darts = MINI_GAMES[mini_game]['darts']
        cards = []
        for index, other in enumerate(players):
            this_round = other.fi_round == actual_round
            darts = []
            for launch in range(nb_darts):
                value = other.columns[launch][0] if this_round else ''
                darts.append(str(value) if value not in ('', None) else '-')
            score = other.columns[4][0] if this_round else ''
            target = other.columns[3][0] if this_round else ''
            if self.penalty_mode:
                footer_label = self.tr('Fiesta-card-drink' if self.drink_mode else 'Fiesta-card-penalty',
                                       'À BOIRE {points}' if self.drink_mode else 'PÉNALITÉS {points}')
                footer_color = LED_RED if other.score > 0 else LED_MUTED
            else:
                footer_label = self.tr('Fiesta-card-drink' if self.drink_mode else 'Fiesta-card-points',
                                       'CONSO {points}' if self.drink_mode else 'POINTS {points}')
                footer_color = LED_LIME if other.score > 0 else LED_MUTED
            cards.append({'name': other.name, 'color': ARCADE_PLAYER_COLORS[index % len(ARCADE_PLAYER_COLORS)],
                          'active': index == actual_player, 'devil': self.is_devil(other, actual_round),
                          'score': str(score) if score not in ('', None) else '',
                          'target': f"{self.tr('Fiesta-target', 'CIBLE')} {target}" if target not in ('', None) else '',
                          'darts': darts, 'drinks': footer_label.replace('{points}', str(other.score)),
                          'footer_color': footer_color})
        screen.cards(cards, self.tr('Fiesta-your-turn', 'À TOI'))

        click = [display.touch_band] if touch else None
        display.save_background()
        display.update_screen()
        return click

    def classic_screen(self, players, actual_round, max_round, rem_darts, nb_darts, logo, headers, actual_player,
                       TxtOnLogo, Wait, OnScreenButtons, showScores, end_of_game, endOfSet, Set, MaxSet):
        """
        Standard screen + current mini-game rules under the title (end of game, or if the arcade screen fails)
        """
        result = self.display.refresh_game_screen(players, actual_round, max_round, rem_darts,
                                                  nb_darts, logo, headers, actual_player, TxtOnLogo, Wait, OnScreenButtons,
                                                  showScores, end_of_game, endOfSet, Set, MaxSet)

        if self.programme is not None and not end_of_game and endOfSet is None:
            try:
                title, rule = self.rule_text(players, actual_round, actual_player, self.current_launch)
                display = self.display
                pos_x = int(display.res_x / 2 - display.res_x / 6)
                width = int(display.res_x / 3)
                pos_y = display.margin + int(display.res_y / 5) + int(display.res_y / 36)
                height = int(display.res_y / 16)
                color = display.colorset['game-red'] if self.is_devil(players[actual_player], actual_round) \
                    else display.colorset['game-title2']
                display.blit_text(title, pos_x, pos_y, width, height, color=color)
                display.blit_text(rule, pos_x, pos_y + height, width, int(height * 0.8),
                                  color=display.colorset['game-title2'])
                display.update_screen()
            except Exception as exception: # pylint: disable=broad-except
                self.logs.log("ERROR", f"Fiesta : unable to display rules : {exception}")
        return result

    def start_animations(self, players, actual_round, actual_player, rem_darts, end_of_game, endOfSet):
        """
        Start the chrono and the LED console of timing games once the screen is displayed,
        or draw the running animation over the refreshed screen
        """
        if self.chrono_pending and rem_darts > 0:
            self.chrono_pending = False
            players[actual_player].fi_chrono = time.monotonic()
            mini_game = self.mini_game(actual_round)
            if mini_game in ('CHRONO_ZERO', 'CHALLENGE_CHRONO_AVEUGLE', 'CHALLENGE_1_CHRONO'):
                hide_after = CHRONO_ZERO_HIDE_DEVIL if self.is_devil(players[actual_player], actual_round) \
                    else CHRONO_ZERO_HIDE
                goal = None
                if self.solo and SOLO_GOALS.get(mini_game):
                    goal = SOLO_GOALS[mini_game] / 1000 if mini_game == 'CHALLENGE_CHRONO_AVEUGLE' \
                        else -SOLO_GOALS[mini_game] / 1000
                if mini_game == 'CHALLENGE_CHRONO_AVEUGLE':
                    title_lbl = self.tr('Fiesta-blind-timer', 'CHRONO AVEUGLE')
                elif mini_game == 'CHALLENGE_1_CHRONO':
                    title_lbl = self.tr('Fiesta-1dart-timer', '1 FLÈCHE CHRONO')
                else:
                    title_lbl = self.tr('Fiesta-stop-at', 'STOP À 0.00')
                self.start_overlay(Countdown(self.display, players[actual_player].fi_chrono, hide_after, goal=goal,
                                             labels={'time': self.tr('Fiesta-time-left', 'TEMPS RESTANT'),
                                                     'hidden': self.tr('Fiesta-timer-hidden', 'CHRONO MASQUÉ'),
                                                     'goal': self.tr('Fiesta-goal', 'objectif').upper(),
                                                     'title': title_lbl},
                                             devil=self.is_devil(players[actual_player], actual_round)),
                                   player=players[actual_player])
            elif mini_game == 'MACHINE_A_SOUS':
                self.start_overlay(DigitsRoller(self.display, players[actual_player].fi_chrono,
                                                self.is_devil(players[actual_player], actual_round)),
                                   player=players[actual_player])
            elif mini_game == 'ZONE_ECLAIR':
                self.update_speed_zone(actual_round, players[actual_player])
                self.start_overlay(SpeedOverlay(self.display, players[actual_player].fi_chrono,
                                                lambda: self.speed_zone_shown), keep_time=True)
        elif not end_of_game and endOfSet is None:
            if isinstance(self.overlay, SpeedOverlay):
                self.update_speed_zone(actual_round, players[actual_player])
            self.draw_overlay()

    def get_random(self, players, actual_round, actual_player, player_launch):
        """
        Network game : the master sends its seed
        """
        return self.seed

    def set_random(self, players, actual_round, actual_player, player_launch, data):
        """
        Network game : slaves use the master's seed (before the programme is drawn)
        """
        if data is not None and self.programme is None and data != self.seed:
            self.seed = data
            self.rng = random.Random(self.seed)

    def next_set_order(self, players, new_order=None):
        """
        Highest points plays first (or fewest penalty points in penalty_mode)
        """
        if new_order is not None:
            players.sort(key=lambda x: new_order.index(x.name))
        elif self.penalty_mode:
            players.sort(key=lambda player: player.score)
        else:
            players.sort(key=lambda player: -player.score)

    def refresh_stats(self, players, actual_round):
        """
        Method to refresh players' stats
        """
        for player in players:
            player.stats['Points'] = player.score
            player.stats['Won Rounds'] = player.won_rounds
            player.stats['Devil Modes'] = player.devil_count
