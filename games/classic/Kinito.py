# -*- coding: utf-8 -*-
'''
Game by LB, idea by Manouk : Kinito
'''

import random
from copy import deepcopy# For backupTurn

from include import cplayer
from include import cgame

LOGO = 'Kinito.png'
HEADERS = ['Min', 'Total', 'K\'to', '', 'D1', 'D2', 'D3']
OPTIONS = {'theme': 'default', 'display': 'modern', 'max_round': 10, 'winscore': 221, 'kinito': 21, 'master': False, 'colorised': False}
NB_DARTS = 3
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Points Per Round' : 'DESC'}
VERSION = '1.00'

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players >= 1 and nb_players <= 12, VERSION, 12
    
class CPlayerExtended(cplayer.Player):
    '''
    Extended player class
    '''
    def __init__(self, ident, nb_columns, interior=False):
        super().__init__(ident, nb_columns, interior)
        self.min_score = None
        # Read the CJoueur class parameters, and add here yours if needed
        self.kinito = False
        # Total points
        self.points = 0
        # Score to hit when Kinito occur
        self.kinito_score = ""
        # Init Player Records to zero
        for record in GAME_RECORDS:
            self.stats[record] = '0'

class Game(cgame.Game):
    '''
    Kinito game class
    '''
    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        # Nb players
        self.nb_players = nb_players
        # records is the dictionnary of stats (see above)
        self.game_records = GAME_RECORDS
        # Set config string to integer
        self.nb_darts = 3
        self.headers = HEADERS
        self.logo = LOGO
        self.options = options
        #  Get the maxiumum round number
        self.max_round = int(options['max_round'])
        if options['master']:
            self.master = True
        else:
            self.master = False
        self.winscore = int(options['winscore'])
        self.kinito = int(options['kinito'])
        # For rpi
        self.rpi = rpi
        self.game_is_ok_for_color = options['colorised']
        
        self.infos = ''
        self.winner = None
        self.high_score = 0
        self.player_score = 0

    def pnj_score(self, players, actual_player, computerLevel, player_launch):
        '''
        IA réaliste pour Kinito : gère le respect des contraintes, 
        la tentative de Kinito si le PNJ est à la traîne, et la division des scores adverses.
        '''
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende : [Taux de miss pur (miss_rate, %), Taux de glissement/déviation sur la matrice (slip_rate, %)]
        # - Plus fort / précis : Diminuer le miss_rate et le slip_rate.
        # - Plus humain / brouillon : Augmenter le miss_rate et le slip_rate.
        # =========================================================================
        geo_neighbors = {
            1: [20, 18, 4], 2: [17, 15, 10], 3: [19, 17, 2], 4: [18, 13, 1], 
            5: [20, 12, 9], 6: [10, 13, 15], 7: [19, 16, 8], 8: [16, 11, 7], 
            9: [14, 12, 5], 10: [15, 6, 2], 11: [14, 8, 16], 12: [9, 5, 20], 
            13: [6, 4, 11], 14: [9, 11, 16], 15: [10, 2, 6], 16: [7, 8, 11], 
            17: [2, 3, 15], 18: [4, 1, 20], 19: [7, 3, 2], 20: [1, 5, 12]
        }

        levels = [
                 [45, 80],  # 1 : Noob 
                 [30, 70],  # 2 : Débutant
                 [18, 60],  # 3 : Intermédiaire 
                 [6, 25],   # 4 : Pro 
                 [2, 8]     # 5 : Expert 
                ]

        lvl_idx = max(0, min(computerLevel - 1, len(levels) - 1))
        miss_rate = levels[lvl_idx][0]
        slip_rate = levels[lvl_idx][1]

        # 1. Test du MISS pur
        if random.randrange(100) < miss_rate:
            players[actual_player].columns[player_launch + 3] = ('MISS', 'str')
            self.display.play_sound('miss')
            players[actual_player].darts_thrown += 1
            return 'MISSDART'

        current_player_obj = players[actual_player]
        possible_hits = []

        # Cas A : Le PNJ a déjà ouvert son Kinito -> il vise les scores des adversaires (le leader en priorité)
        if current_player_obj.kinito:
            valid_targets = []
            for player in players:
                if player.kinito_score != 'K\'to' and player.ident != actual_player and player.kinito_score != "":
                    valid_targets.append(player)
            
            if valid_targets:
                valid_targets.sort(key=lambda p: p.score, reverse=True)
                target_adversary = valid_targets[0]
                possible_hits.extend(self.get_possibilitirs(target_adversary.kinito_score, True))
            else:
                for player in players:
                    if player.kinito_score != 'K\'to' and player.ident != actual_player and player.kinito_score != "":
                        possible_hits.extend(self.get_possibilitirs(player.kinito_score, True))

        # Cas B : Le PNJ n'a pas ouvert son Kinito, mais il est à la traîne (ex: J1 à 10 points face à des adversaires à 140/170)
        else:
            # On cherche si le meilleur adversaire a un score nettement supérieur (ex: > 50 points d'écart)
            max_adversary_score = max([p.score for p in players if p.ident != actual_player], default=0)
            
            if max_adversary_score - current_player_obj.score > 50 and player_launch < 3:
                # Tentative de tenter le Kinito (valeur 21 ou T7 / S21 selon la configuration, ici le score 21)
                # On récupère les possibilités pour faire exactement le score du Kinito (21)
                possible_hits = self.get_possibilitirs(self.kinito, True)

            # Si le PNJ ne tente pas le Kinito ou qu'il n'y a pas de possibilité, il joue sa contrainte classique de score minimum
            if not possible_hits:
                min_target = current_player_obj.min_score if current_player_obj.min_score is not None else 1
                possible_hits = self.get_possibilitirs(min_target, False)

        # Si aucune cible valide n'est trouvée, repli par défaut sur un simple 20
        if not possible_hits:
            hit_str = 'S20'
        else:
            hit_str = random.choice(possible_hits)

        # Extraction du multiplicateur et du numéro cible pour simuler le glissement
        mult = hit_str[0]
        try:
            target_num_val = int(hit_str[1:])
        except ValueError:
            target_num_val = 25

        # 2. Simulation de la déviation / glissement de la matrice physique
        if random.randrange(100) < slip_rate:
            if mult in ['D', 'T']:
                mult = 'S'
            elif isinstance(target_num_val, int) and target_num_val != 25 and target_num_val in geo_neighbors:
                target_num_val = random.choice(geo_neighbors[target_num_val])
            
            if target_num_val == 25:
                hit_str = 'SB'
            else:
                hit_str = f'{mult}{target_num_val}'

        return hit_str




    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        '''
        Actions done before each dart throw - for example, check if the player is allowed to play
        '''
        return_code = 0
        self.infos = ""

        if player_launch == 1:
            players[actual_player].reset_darts()
            for player in players:
                player.modern_halved = False
            players[actual_player].columns[4] = ('', 'str')
            players[actual_player].columns[5] = ('', 'str')
            players[actual_player].columns[6] = ('', 'str')

        if player_launch == 1 and actual_player == 0 and actual_round == 1:
            for player in players:
                player.columns[0] = (0, 'int', 'game-green')
                player.reset_rounds(self.max_round)
        # Init first player score to do (first player of first round random)
        if actual_round == 1 and actual_player == 0 and player_launch == 1 \
                and not self.random_from_net:
            players[actual_player].min_score = random.randint(1, 20)
        if players[actual_player].min_score is None:
            players[actual_player].min_score = 0
        self.infos += "You have to reach at least score {players[actual_player].min_score}{self.lf}"
        

        # Reset Per round total and kinito status
        players[actual_player].columns[0] = (players[actual_player].min_score, 'int', None)
        if player_launch == 1:
            # Backup Turn save
            self.save_turn(players)
            players[actual_player].columns[1] = (0, 'int', None)
            # Update Screen for new challenger
            for player in players:
                player.kinito = False
                player.kinito_score = ''
                player.columns[2] = ('', 'str', 'game-green')

        # Put kinito_score in table
        for player in players:
            if player.kinito_score == 'K\'to':
                player.columns[2] = (player.kinito_score, 'str', 'game-red')
            else:
                player.columns[2] = (player.kinito_score, 'int', 'game-red')

        self.player_score = players[actual_player].score
        if players[actual_player].kinito:
            possibilities = []
            for player in players:
                if player.kinito_score != 'K\'to' and player.ident != actual_player:
                    possibilities.extend(self.get_possibilitirs(player.kinito_score, True))

            if len(possibilities)> 0:
                self.rpi.set_target_leds('|'.join([f'{key}#{self.colors[0]}' \
                        for key in possibilities]))
            else:
                self.rpi.set_target_leds('')

        else:
            possibilities = self.get_possibilitirs(players[actual_player].min_score, False)
            if len(possibilities)> 0:
                self.rpi.set_target_leds('|'.join([f'{key}#{self.colors[0]}' \
                        for key in possibilities]))
            else:
                self.rpi.set_target_leds('')

        # Check winner ? dans pre_dart_check, pas utile
#        self.check_winner(players, actual_player, player_launch)
#        if self.winner is not None:
#            return 3

        self.logs.debug(self.infos)
        return return_code

    def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        '''
        Function run after each dart throw - for example, add points to player
        '''

        players[actual_player].add_dart(actual_round, player_launch, hit, hit_value=0)

        self.infos = ""
        handler = self.init_handler()
        # Who is next player ?
        if actual_player == self.nb_players - 1:
            nextplayer = 0
        else:
            nextplayer = actual_player + 1
        # Basic Score check
        if self.score_map[hit] >= players[actual_player].min_score and \
                (player_launch == self.nb_darts or hit != "T7") and \
                not players[actual_player].kinito:
            self.infos += f"Good. You reached {self.score_map[hit]} score{self.lf}"
            players[actual_player].min_score = self.score_map[hit]
            players[actual_player].increment_column(self.score_map[hit], 1)
            players[actual_player].score += self.score_map[hit]
            players[actual_player].points += self.score_map[hit]
            handler['show'] = (players[actual_player].darts, hit, True)
            handler['sound'] = hit
            players[actual_player].columns[player_launch +3] = (f'{hit}', 'str')

        # bad bluff (score is under the min score)
        if self.score_map[hit] < players[actual_player].min_score and \
                (hit != "T7" or player_launch == self.nb_darts) and \
                not players[actual_player].kinito:
            self.infos += "What a mess. You reached {self.score_map[hit]}{self.lf}"
            players[actual_player].score -= players[actual_player].get_col_value(1)
            players[actual_player].points -= players[actual_player].get_col_value(1)
            handler['return_code'] = 1 # next player
            handler['sound'] = 'whatamess'
            players[actual_player].columns[player_launch +3] = (f'{hit}', 'str')

        # Kinito Open
        if self.score_map[hit] == self.kinito \
                and int(player_launch) < int(self.nb_darts):
            players[actual_player].score += self.score_map[hit]
            players[actual_player].points += self.score_map[hit]
            self.infos += "Kinito ! You reached special score ! ({self.score_map[hit]}){self.lf}"
            #self.display.DisplayBlinkCentered("Kinito !")
            handler['message'] = 'Kinito !'
            handler['sound'] = 'kinito'
            players[actual_player].kinito = True
            players[actual_player].kinito_score = 'K\'to'
            if self.random_from_net is False:
                self.kinito_score(players)
           #players[actual_player].columns[player_launch +3] = (f'{hit}', 'str')    

        # If Kinito played
        if players[actual_player].kinito:
            for player in players:
                if self.score_map[hit] == player.kinito_score and player.ident != actual_player:
                    players[actual_player].score += self.score_map[hit]
                    players[actual_player].points += self.score_map[hit]
                    player.score = int(player.score / 2)
                    # (display « Moderne » : his card shakes)
                    player.modern_halved = True
                    self.infos += f"You hit the Kinito score of player {player.ident} !{self.lf}"
            players[actual_player].columns[player_launch +3] = (f'{hit}', 'str')
            
        # Put score / 2 to min score to next player
        if len(players) > 1:
            self.infos += "Hit : {}".format(hit)
            players[nextplayer].min_score = int(self.score_map[hit] / 2)
        else:
            players[actual_player].min_score = self.score_map[hit]

        # Player get over Winscore with master option
        if players[actual_player].score > self.winscore and self.master:
            players[actual_player].score = 2 * self.winscore - players[actual_player].score
            players[actual_player].points += self.score_map[hit]
            handler['sound'] = 'toohigh'
            handler['message'] = 'Too high !'
            handler['return_code'] = 1

        # Populate screen table
        players[actual_player].columns[0] = (players[actual_player].min_score, 'int')
        for player in players:
            if player.kinito_score == 'K\'to':
                player.columns[2] = (player.kinito_score, 'str', 'game-red')
            else:
                player.columns[2] = (player.kinito_score, 'int', 'game-red')

        # You may want to count how many touches
        # Simple = 1 touch, Double = 2 touches, Triple = 3 touches
        players[actual_player].increment_hits(hit)

        # You may want to count darts played
        players[actual_player].darts_thrown += 1
        
        # It is recommanded to update stats every dart thrown
        self.refresh_stats(players, actual_round)

        # Check last round
        if actual_round >= self.max_round and actual_player == self.nb_players - 1 \
                and (player_launch == self.nb_darts or handler['return_code'] == 1):
            self.infos += f"Last round reached ({actual_round}){self.lf}"
            handler['return_code'] = 2
        # Check winner
#        self.check_winner(players, actual_player, player_launch)
        self.winner = self.check_winner(players, True)
        if self.winner is not None:
            handler['return_code'] = 3

        elif handler['return_code'] == 2:
            self.winner = self.best_score_player(players)
            if self.winner is not None:
                handler['return_code'] = 3

        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)

        self.logs.debug(self.infos)
        return handler

    def best_score_player(self, players):
        '''
        The last round reached : the player with the best score wins (the first of them if tied)
        '''
        winner = None
        self.high_score = -1
        for player in players:
            print(f"Scores : {player.ident} = {player.score}")
            if (player.score > self.high_score):
                self.high_score = player.score
                winner = player.ident
                print(f"High Score : {winner} = {self.high_score}")
        return winner

    def post_round_check(self, players, actual_round, actual_player):
        '''
        After the last player's turn : the end of the game at the last round, as after its last dart
        (post_dart_check). Also here and not only after a dart : a last dart missed (MISS button, the
        piezo, a robot) or Joueur suivant ended no game, the game went on to a round more and
        stopped on it (IndexError). Nothing counted here : called again after the last dart, the
        same winner
        '''
        if actual_round < self.max_round:
            return -2
        self.winner = self.check_winner(players, True)
        if self.winner is None:
            self.winner = self.best_score_player(players)
        return -1 if self.winner is None else self.winner

#    def check_winner(self, players, actual_player, player_launch):
#        '''
#        Function to check winner
#        '''
#        self.winner = None
#        # Check winner if no master option
#        if players[actual_player].score >= self.winscore and not self.master:
#            self.winner = players[actual_player].ident
#        elif players[actual_player].score == self.winscore and self.master:
#            self.winner = players[actual_player].ident

    def save_turn(self, players):
        '''
        Function used to backup turn - you don't needs to modify it (for the moment)
        '''
        #Create Backup Properies Array
        try:
            self.previous = deepcopy(self.backup_player)
        except: # pylint: disable=bare-except
            self.infos += "No previous turn to backup.\n"
        self.backup_player = deepcopy(players)
        self.infos += "Score Backup.\n"

    def get_possibilitirs(self, target_score, kinito=False):
        '''
        Get possibilities in ordre to light leds
        '''    
        possibilities = []
        for multiplier in ['S', 'D', 'T']:
            if multiplier == 'S':
                mult = 1
            elif multiplier == 'D':
                mult = 2
            else:
                mult=3

            for i in range(1, 22):
                if i == 21:
                    if multiplier == 'T':
                        continue
                    i = 25

                if not kinito and i * mult >= target_score:
                    if (not self.master) or (i * mult <= self.winscore - self.player_score):
                        if i == 25:
                            i = 'B'
                        possibilities.append(f'{multiplier}{i}')

                if kinito and i * mult == target_score:
                    if (not self.master) or (i * mult == self.winscore - self.player_score):
                        if i == 25:
                            i = 'B'
                        possibilities.append(f'{multiplier}{i}')

        return possibilities

    def kinito_score(self, players):
        '''
        Function to attribute a kinito score to everyone
        '''
        for player in players:
            if not player.kinito:
                done = False
                while not done:
                    kinitoscore = random.choice(list(self.score_map.values()))
                    # If NOT master, player's kinito score is less than General Kinito score
                    if kinitoscore < self.kinito:
                        player.kinito_score = kinitoscore
                        done = True

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Display « Moderne » : the score to reach at least (and the segments which do), or once the
        Kinito open a face for each player he can halve (the segments of his Kinito score) ; the
        card of the player halved shakes
        '''
        lang = self.display.lang
        for index, (entry, player) in enumerate(zip(data['players'], players)):
            entry['zapped'] = bool(getattr(player, 'modern_halved', False))
            # (the cards of the others show two of them : his Kinito first, what halves him)
            if index != actual_player:
                kinito = [item for item in entry.get('info') or [] if item[0] == lang.translate("modern-col-K'to")]
                entry['info'] = kinito + [item for item in entry.get('info') or [] if item not in kinito]
        if end_of_game:
            return
        current = players[actual_player]
        if current.kinito:
            self.modern_entry_faces(data, players, actual_player,
                                    {player.ident: self.get_possibilitirs(player.kinito_score, True) for player in players
                                     if isinstance(player.kinito_score, int)},
                                    lang.translate('modern-kinito-who'))
            if data['zaps']:
                data['aim'] = []
        elif current.min_score:
            # (the segments only when they are few : the hardest came first)
            aim = data.get('aim') or []
            data['boards'] = [{'title': lang.translate('modern-at-least').replace('{n}', str(current.min_score)),
                               'items': aim if len(aim) <= 3 else [], 'color': (255, 200, 0)}]

    def early_player_button(self, players, actual_player, actual_round):
        '''
        Fonction pneu
        '''
        # If master option and early player button pushed, return to original score
        # and refresh screen
        if self.master:
            players[actual_player].score -= players[actual_player].columns[1][0]
        # At the last round : its end (the best score wins) in post_round_check, after the darts
        # not thrown (miss_button)
        return 1

    def refresh_stats(self, players, actual_round):
        '''
        Method to frefresh player.stat - Adapt to the stats you want.
        They represent mathematical formulas used to calculate stats. Refreshed after every launch
        '''
        for player in players:
            player.stats['Points Per Round'] = player.show_ppr()

    def get_random(self, players, actual_round, actual_player, player_launch):
        '''
        Returns and Random things, to send to clients in case of a network game
        '''
        # Send initial random score value
        ret = {'PLAYERKINITO': None, 'KINITOSCORE': None, 'MINSCORE': None}
        if actual_round == 1 and actual_player == 0 and player_launch == 1:
            ret['MINSCORE'] = players[0].min_score

        # Check if Kinito is open and if true, send random values to other players
        kinito_open = False
        for player in players:
            if player.kinito:
                kinito_open = True

        if kinito_open:
            # By ident (a list in the order of the places was read by ident : once the order changed, between
            # the sets, each player got the score of another)
            scores = {str(player.ident): player.kinito_score for player in players}
            opened = next((player.ident for player in players if player.kinito), None)
            ret = {'PLAYERKINITO': opened, 'KINITOSCORES': scores, 'MINSCORE': ret['MINSCORE']}

        return ret

    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        print('miss')
        #players[actual_player].columns[6] = (self.moyenne, 'int')
        players[actual_player].columns[player_launch+3] = ('MISS', 'str')
        self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
        check = False
        hit = 'MISS'
        if not check :
            self.infos += f"What a mess. You reached {self.score_map.get(hit, 0)}{self.lf}"
            players[actual_player].score -= players[actual_player].get_col_value(1)
            players[actual_player].points -= players[actual_player].get_col_value(1)
            players[actual_player].columns[player_launch +3] = (f'{hit}', 'str')
            
    def set_random(self, players, actual_round, actual_player, player_launch, data):
        '''
        Set Random things, while received by master in case of a network game
        '''
        kinito_open = False
        for player in players:
            if player.kinito:
                kinito_open = True
                self.logs.debug("KINITO is open ! We wait for random score via network :)")
        if kinito_open and 'KINITOSCORES' in data:
            scores = data['KINITOSCORES']
            for place, player in enumerate(players):
                if player.kinito is False:
                    # (by ident ; a list from a borne of before : in the order of its places)
                    value = scores.get(str(player.ident)) if isinstance(scores, dict) else scores[place]
                    player.kinito_score = int(value)
                else:
                    player.kinito_score = 'K\'to'
        if actual_round == 1 and actual_player == 0 and player_launch == 1 and data.get('MINSCORE') is not None:
            players[0].min_score = int(data['MINSCORE'])
        self.random_from_net = True

    def next_set_order(self, players):
        """
        The next set : the loser of this one starts (the worst score first)
        """
        self.loser_first(players)
