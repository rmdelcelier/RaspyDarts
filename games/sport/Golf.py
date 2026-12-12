# -*- coding: utf-8 -*-
"""
game by LaDite : Golf
"""
#######

# Versions
# 1.00

import time
import random
from include import cplayer
from include import cgame
#
#
VERSION = '1.00'
LOGO = 'Golf.png' # Background image
HEADERS = ['*', 'D1', 'D2', 'D3', '', 'MRQ', 'PAR'] # Columns headers - Must be a string
OPTIONS = {'theme': 'default', 'display': 'modern', 'nine_holes': False, 'bulls': True, 'master': False}
NB_DARTS = 3
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Score': 'DESC', 'Par': 'DESC'}

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players <= 12, VERSION, 12
 
class CPlayerExtended(cplayer.Player):
    """
    Extend the basic player
    """
    def __init__(self, ident, nb_columns, interior=False):
        super().__init__(ident, nb_columns, interior)
        # Init Player Records to zero
        for record in GAME_RECORDS:
            self.stats[record] = '0'

        self.contrat_done = False
        # The strokes of each hole played ({hole: strokes}) : the score card of the display « Moderne »
        self.card = {}

class Game(cgame.Game):
    """
    GOLF class game
    """
    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        # The lowest score is the best (the ranks of the display « Moderne »)
        self.modern_low = True
        # Its own screen in the display « Moderne » (include/cmoderngames.py, layout_golf)
        self.modern_own = True
        self.logo = LOGO
        self.headers = HEADERS
        self.nb_darts = NB_DARTS # Total darts the player has to play
        self.options = options
        self.game_records = GAME_RECORDS
        # For rpi
        self.rpi = rpi

        self.winner = None
        self.infos = ''

        if options['nine_holes']:
            self.max_round = 9
        else:
            self.max_round = 18

        if options['master']:
            self.master = True
            self.bulls = True
        else:
            self.master = False
            self.bulls = options['bulls']

    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        """
        Actions done before each dart throw - for example, check if the player is allowed to play
        """
        return_code = 0
        self.infos += ""
        self.rpi.set_target_leds('')
        
        # Stockage du tour actuel pour l'IA
        self.current_round = actual_round

        # Init
        if player_launch == 1:
            players[actual_player].contrat_done = False # First Dart, reset contract to NOT DONE.

            self.save_turn(players)

            # Clear table for current player
            for i in range(1, 4):
                players[actual_player].columns[i] = ('', 'txt', 'game-grey')
### Vide la colonne MARQUE en debut de tour
            players[actual_player].columns[5] = ('', 'txt', 'game-grey')

        leds = []
        tour = actual_round
        #Allume les leds correspondant au chiffre a jouer SELON la variable TOUR
        if actual_round == tour:
            self.rpi.set_target_leds('')
            text = str(tour)
            leds = f'S{tour}#{self.colors[0]}|D{tour}#{self.colors[0]}|T{tour}#{self.colors[0]}'
            if self.bulls:
                leds += f'|SB#{self.colors[0]}|DB#{self.colors[0]}'

        if player_launch == 1:
            for player in players:
                player.columns[0] = (text, 'txt', 'game-text')

        self.rpi.set_target_leds(leds)
        return return_code

    def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        """
        Is the contract done ?
        """
        
        handler = self.init_handler()

        self.infos = ""
        if player_launch == 1:
            players[actual_player].contrat_done = False

        multiplier, value = self.split_key(hit)
        score = self.score_map.get(hit)
        hits = hit

        if multiplier == 'D':
            led_color = self.colors[0]
        elif multiplier == 'T':
            led_color = self.colors[1]
        else:
            led_color = self.colors[2]

        # affiche le chiffre a viser dans la colonne JOUEUR
        players[actual_player].columns[player_launch] = (str(hit), 'txt', f'game-{led_color}')
        # (its darts, shown by the display « Moderne » : the game does not record them, add_dart)
        # (by hole, kept by the player : a volley missed entirely shows no dart of the previous one,
        # a dart taken back by Retour, which restores the players, is no longer shown)
        volley = players[actual_player].__dict__.setdefault('modern_darts', {}).setdefault(
            actual_round, [None] * self.nb_darts)
        if player_launch <= len(volley):
            volley[player_launch - 1] = hit
        play_sound = True
        players[actual_player].contrat_done = False

        # Default
        hit_type = 'double_bogey'
        points = 5

        if value == str(actual_round) and not hits in ['SB', 'DB']:
            if multiplier == 'D':
                hit_type = 'eagle'
                points = 1
            elif multiplier == 'T':
                hit_type = 'birdie'
                points = 2
            else:
                hit_type = 'bogey'
                points = 4

        elif hits in ['SB', 'DB']:
            if hits == 'DB' and (self.bulls or self.master):
                hit_type = 'condor'
                points = -1
            elif hits == 'SB' and self.bulls and not self.master:
                hit_type = 'albatros'
                points = 0
            else:
                hit_type = 'double_bogey'
                points = 5

        handler['dmd'] = 'Golf-' + hit_type
        handler['video'] = 'golf/' + hit_type
        players[actual_player].marque = points
        players[actual_player].columns[5] = [players[actual_player].marque, 'int']
        players[actual_player].contrat_done = True
        play_sound = False

        # You may want to count darts played
        players[actual_player].darts_thrown += 1

        # It is recommanded to update stats every dart thrown
        self.refresh_stats(players, actual_round)

        # The last dart : the stroke of the hole counted, then (the last hole of the last player)
        # the winner, with this stroke (it was looked for before, and the stroke never counted)
        if player_launch == self.nb_darts:
            self.finish_hole(players[actual_player], actual_round)
            end = self.end_of_course(players, actual_round, actual_player)
            if end is not None:
                return end

        handler['take_shot'] = self.time_to_take_shot_or_video(hit_type)
        return handler

    def finish_hole(self, player, actual_round):
        ''' The strokes of the hole (those of his last dart, player.marque) added to his score '''
        player.score += player.marque
        player.card[actual_round] = player.marque
        player.par = player.score - (actual_round * 3)
        player.columns[6] = [player.par, 'int']

    def end_of_course(self, players, actual_round, actual_player):
        '''
        After the last hole of the last player : 3 (the winner in self.winner), 2 (a tie), else None
        '''
        if actual_round < self.max_round or actual_player != len(players) - 1:
            return None
        self.winner = self.check_winner(players)
        if self.winner is not None:
            self.infos += f"Current winner is Player {self.winner}{self.lf}"
            return 3
        self.infos += f"Last round reached ({actual_round}){self.lf}"
        return 2

    def check_winner(self, players):
        """
        Method to check WHO is the winnner
        """
        deuce = False
        best_score = 1000
        best_player = None
        for player in players:
            if player.score < best_score:
                best_score = player.score
                deuce = False 
                best_player = player.ident
            elif player.score == best_score:
                deuce = True
                best_player = None
        if deuce:
            self.infos += f"There is a score deuce ! Two people have {best_score}.{self.lf}"
            self.infos += f"No winner!{self.lf}"
            return None
        return best_player

    def early_player_button(self, players, actual_player, actual_round):
        """
        Function launched when the player put player button before having launched all his darts
        """
        self.infos = "Pneu (or early player buttton) function\n"
        self.logs.debug(f'actual_round={actual_round} / max_round={self.max_round} / contrat_done={players[actual_player].contrat_done}')

        done = players[actual_player].contrat_done
        if not done:
            # (no dart in the target : a double bogey)
            self.logs.debug('contrat non reussi - appui sur next player (section early player button)')
            players[actual_player].marque = 5
            players[actual_player].columns[5] = [players[actual_player].marque, 'int']
        else:
            self.logs.debug('contrat reussi - 1 ou 2 fleches jouees')
        self.finish_hole(players[actual_player], actual_round)
        # (the last hole of the last player : the end, even without a dart in the target)
        end = self.end_of_course(players, actual_round, actual_player)
        if end is not None:
            return end
        if not done:
            return 4

        self.display.message([self.display.lang.translate('Golf-save')], 1000, None, 'middle', 'big')
        self.logs.debug(self.infos)
        return 4

    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        players[actual_player].columns[player_launch] = ('MISS', 'str')
        self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
        players[actual_player].marque = 5
        players[actual_player].columns[5] = [players[actual_player].marque, 'int']
        # The last dart missed : the hole counted (a double bogey), it was not, and the end looked for
        if player_launch == self.nb_darts:
            self.finish_hole(players[actual_player], actual_round)
            return self.end_of_course(players, actual_round, actual_player)
        return None

    def pnj_score(self, players, actual_player, computer_level, player_launch):
        """
        Intelligence Artificielle (PNJ) pour le jeu Golf :
        - Vise le trou actuel (1 à 18).
        - Gère la stratégie de conservation ou d'amélioration des tirs précédents (Single, Double, Triple, Bull).
        - Intègre une gestion des ratés avec déviation sur les chiffres voisins physiques de la cible.
        """
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende du format par niveau [miss_chance, p_single, p_double] :
        #   * miss_chance : Probabilité de rater la cible et de dévier vers un voisin physique (%)
        #   * p_single    : Probabilité d'obtenir un Simple (S) (%)
        #   * p_double    : Probabilité d'obtenir un Double (D) (%)
        #   * Triple résiduel : Le reste (100 - p_single - p_double) est attribué au Triple (T)
        # - Paramètres stratégiques :
        #   * improve_chances  : Probabilité de tenter d'améliorer un Triple [10%, 30%, 50%, 70%] selon le niveau
        #   * bull_risk_chances: Probabilité de prendre un risque sur le Bull après un mauvais coup [10%, 25%, 50%, 70%, 85%]
        # - Ajustement : Pour renforcer l'IA, réduis miss_chance et augmente p_double ou la part des Triples.
        # =========================================================================

        current_player = players[actual_player]
        actual_round = getattr(self, 'current_round', 1)

        if actual_round > 18:
            target_number = 20
        else:
            target_number = actual_round

        # Tableau des niveaux : [Taux d'échec / Miss, % Single, % Double]
        levels = [
            [70, 60, 20],  # Niveau 1 : Noob (70% raté, 60% single, 20% double, 20% triple)
            [55, 55, 25],  # Niveau 2 : Débutant (55% raté, 55% single, 25% double, 20% triple)
            [40, 50, 30],  # Niveau 3 : Intermédiaire (40% raté, 50% single, 30% double, 20% triple)
            [20, 45, 35],  # Niveau 4 : Pro (20% raté, 45% single, 35% double, 20% triple)
            [10, 35, 40]   # Niveau 5 : Expert (10% raté, 35% single, 40% double, 25% triple)
        ]
        
        try:
            comp_lvl = int(computer_level)
        except (ValueError, TypeError):
            comp_lvl = 3

        lvl_idx = max(0, min(comp_lvl - 1, len(levels) - 1))
        miss_chance = levels[lvl_idx][0]
        p_single = levels[lvl_idx][1]
        p_double = levels[lvl_idx][2]

        # ----------------------------------------------------
        # 1. GESTION DES TIRS PRÉCÉDENTS (Garder ou Améliorer)
        # ----------------------------------------------------
        if player_launch > 1:
            best_shot = None
            best_rank = 99 # 0 = DB, 1 = SB, 2 = Double (D), 3 = Triple (T)
            
            for i in range(1, player_launch):
                prev_shot = current_player.columns[i][0]
                if not prev_shot or prev_shot == 'MISS':
                    continue
                
                mult, val = self.split_key(prev_shot)
                rank = 99
                
                if prev_shot == 'DB':
                    rank = 0
                elif prev_shot == 'SB':
                    rank = 1
                elif val == str(target_number):
                    if mult == 'D':
                        rank = 2
                    elif mult == 'T':
                        rank = 3
                    elif mult == 'S':
                        rank = 4

                if rank < best_rank:
                    best_rank = rank
                    best_shot = prev_shot

            # Si c'est un DB, SB ou un Double (D), on le garde obligatoirement à 100% jusqu'à la fin du tour
            if best_shot and best_rank <= 2:
                if hasattr(self, 'display') and self.display:
                    self.display.message([self.phrase("Je garde ce tir : {hit}", hit=best_shot)], 1500, None, 'middle', 'big')
                return best_shot
            
            # Si c'est un Triple (T), il peut choisir de le garder ou de tenter de faire mieux
            if best_shot and best_rank == 3:
                improve_chances = {1: 0, 2: 10, 3: 30, 4: 50, 5: 70}
                if random.randrange(100) < improve_chances.get(comp_lvl, 20):
                    if hasattr(self, 'display') and self.display:
                        self.display.message([f"Je tente de faire mieux !"], 1500, None, 'middle', 'big')
                else:
                    if hasattr(self, 'display') and self.display:
                        self.display.message([self.phrase("Je garde ce tir : {hit}", hit=best_shot)], 1500, None, 'middle', 'big')
                    return best_shot

        # ----------------------------------------------------
        # 2. PRISE DE RISQUE SUR LE BULL (Si mauvais coup précédent)
        # ----------------------------------------------------
        try_bull = False
        if player_launch > 1:
            prev_shot = current_player.columns[player_launch - 1][0]
            if prev_shot and prev_shot != 'MISS':
                _, val = self.split_key(prev_shot)
                if val != str(target_number) and prev_shot not in ['SB', 'DB']:
                    if getattr(self, 'bulls', False) or getattr(self, 'master', False):
                        bull_risk_chances = {1: 10, 2: 25, 3: 50, 4: 70, 5: 85}
                        if random.randrange(100) < bull_risk_chances.get(comp_lvl, 30):
                            try_bull = True

        if try_bull:
            if hasattr(self, 'display') and self.display:
                self.display.message([f"Le PNJ prend un risque et tente le Bull !"], 1500, None, 'middle', 'big')
            bull_miss_chances = [90, 80, 70, 50, 30]
            b_miss = bull_miss_chances[lvl_idx]

            if getattr(self, 'master', False):
                if random.randrange(100) < min(100, b_miss + 15):
                    return 'SB'
                return 'DB'
            else:
                if random.randrange(100) < b_miss:
                    return f"S{random.randint(1, 20)}"
                db_chance = comp_lvl * 10
                return 'DB' if random.randrange(100) < db_chance else 'SB'

        # ----------------------------------------------------
        # 3. TEST DE RATÉ (MISS) : Touche un CHIFFRE VOISIN physique
        # ----------------------------------------------------
        if random.randrange(100) < miss_chance:
            dartboard_order = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
            if target_number in dartboard_order:
                idx = dartboard_order.index(target_number)
                left_neighbor = dartboard_order[(idx - 1) % len(dartboard_order)]
                right_neighbor = dartboard_order[(idx + 1) % len(dartboard_order)]
                miss_target = random.choice([left_neighbor, right_neighbor])
            else:
                miss_target = random.randint(1, 20)
            return f"S{miss_target}"

        # ----------------------------------------------------
        # 4. TIR NORMAL SUR LE TROU EN COURS
        # ----------------------------------------------------
        rand_val = random.randrange(100)
        if rand_val < p_single:
            multi = 'S'
        elif rand_val < p_single + p_double:
            multi = 'D'
        else:
            multi = 'T'

        return f"{multi}{target_number}"

    # ------------------------------------------------------------------ display « Moderne »
    STROKE_NAMES = {-1: 'condor', 0: 'albatros', 1: 'eagle', 2: 'birdie', 4: 'bogey', 5: 'double_bogey'}

    def modern_stroke_name(self, points):
        key = self.STROKE_NAMES.get(points)
        return self.display.lang.translate(f'modern-golf-{key}') if key else ''

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Its own screen (layout_golf) : the hole and what each segment gives, the stroke of the volley
        (the last dart counts), the score card of each player, the records of the borne
        '''
        lang = self.display.lang
        hole = max(1, min(int(actual_round), self.max_round))
        values = [(f'D{hole}', f"{self.modern_stroke_name(1)} 1", 1), (f'T{hole}', f"{self.modern_stroke_name(2)} 2", 2),
                  (f'S{hole}', f"{self.modern_stroke_name(4)} 4", 4)]
        if self.master:
            values.append(('DB', f"{self.modern_stroke_name(-1)} -1", -1))
        elif self.bulls:
            values.append(('Bull', f"{self.modern_stroke_name(0)} 0 / {self.modern_stroke_name(-1).lower()} -1", 0))
        values.append((lang.translate('modern-golf-elsewhere'), f"{self.modern_stroke_name(5)} 5", 5))
        for entry, player in zip(data['players'], players):
            entry['card'] = {number: strokes for number, strokes in player.card.items() if number <= self.max_round}
            entry['total'] = sum(entry['card'].values())
            entry['to_par'] = entry['total'] - 3 * len(entry['card'])
        # (the ranking by the score to par : a player who has not played the hole yet is not ahead)
        pars = [entry['to_par'] for entry in data['players']]
        for entry in data['players']:
            entry['rank'] = 1 + sum(1 for par in pars if par < entry['to_par'])
        current = players[actual_player]
        darts = getattr(current, 'modern_darts', {}).get(actual_round, [None] * self.nb_darts)
        data['players'][actual_player]['darts'] = self.modern_with_misses(current, actual_round, list(darts[:3]))
        thrown = [dart for dart in data['players'][actual_player].get('darts') or [] if dart]
        shot = None
        if thrown and not end_of_game and actual_round not in current.card:
            points = getattr(current, 'marque', None)
            if points is not None:
                shot = f'{self.modern_stroke_name(points)} {points}'
        # (a stroke made, darts left : what each choice does ; Joueur suivant keeps it)
        keep = lang.translate('modern-golf-keep') if shot is not None and len(thrown) < self.nb_darts else None
        data.update({'layout': 'golf',
                     'golf': {'hole': hole, 'holes': self.max_round, 'par': 3, 'values': values, 'shot': shot, 'keep': keep,
                              'hole_text': lang.translate('modern-golf-hole').replace('{n}', str(hole)),
                              'par_text': lang.translate('modern-golf-par').replace('{n}', '3'),
                              'par_text_short': lang.translate('modern-golf-par').replace('{n}', '3'),
                              'names': {points: self.modern_stroke_name(points) for points in self.STROKE_NAMES}},
                     'round': lang.translate('modern-golf-round').replace('{n}', str(hole)).replace('{max}', str(self.max_round)),
                     'hall': self.modern_hall(current.name, {'Score': 'ASC', 'Par': 'ASC'}),
                     'hall_title': lang.translate('modern-hall-holes').replace('{n}', str(self.max_round))})

    def display_segment(self):
       """
       Set if a message is shown to indicate the segment hitted !
       """
       return False
