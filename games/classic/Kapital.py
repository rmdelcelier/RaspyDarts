# -*- coding: utf-8 -*-
'''
game by diego aimabouer : Kapital
'''
#######
import time
import random
from include import cplayer
from include import cgame

LOGO = 'Kapital.png' # Background image
HEADERS = ['!', 'D1', 'D2', 'D3', '', '', ''] # Columns headers - Must be a string
OPTIONS = {'theme': 'default', 'display': 'modern'} # Dictionnay of options in string format
NB_DARTS = 3
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Score': 'DESC'}

#1 = White
#2 = Red
#3 = Blue
COLORS = {
            'SB' : 3, 'DB': 2,

            's20': 3, 'S20': 3, 'D20': 1, 'T20': 1,
            's18': 3, 'S18': 3, 'D18': 1, 'T18': 1,
            's14': 3, 'S14': 3, 'D14': 1, 'T14': 1,
            's13': 3, 'S13': 3, 'D13': 1, 'T13': 1,
            's12': 3, 'S12': 3, 'D12': 1, 'T12': 1,
            's10': 3, 'S10': 3, 'D10': 1, 'T10': 1,
            's8': 3, 'S8' : 3, 'D8' : 1, 'T8' : 1,
            's7': 3, 'S7' : 3, 'D7' : 1, 'T7' : 1,
            's3': 3, 'S3' : 3, 'D3' : 1, 'T3' : 1,
            's2': 3, 'S2' : 3, 'D2' : 1, 'T2' : 1,

            's19': 1, 'S19': 1, 'D19': 2, 'T19': 2,
            's17': 1, 'S17': 1, 'D17': 2, 'T17': 2,
            's16': 1, 'S16': 1, 'D16': 2, 'T16': 2,
            's15': 1, 'S15': 1, 'D15': 2, 'T15': 2,
            's11': 1, 'S11': 1, 'D11': 2, 'T11': 2,
            's9': 1, 'S9' : 1, 'D9' : 2, 'T9' : 2,
            's6': 1, 'S6' : 1, 'D6' : 2, 'T6' : 2,
            's5': 1, 'S5' : 1, 'D5' : 2, 'T5' : 2,
            's4': 1, 'S4' : 1, 'D4' : 2, 'T4' : 2,
            's1': 1, 'S1' : 1, 'D1' : 2, 'T1' : 2
            }

TARGETS = ['20', '1', '18', '4', '13', '6', '10', '15', '2', '17', '3', \
        '19', '7', '16', '8', '11', '14', '9', '12', '5']

# Three numbers next to each other on the target (Kkot), three which follow each other (Suite)
KKOT_TRIOS = [{TARGETS[index - 2], TARGETS[index - 1], TARGETS[index]} for index in range(len(TARGETS))]
SUITE_TRIOS = [{str(number), str(number + 1), str(number + 2)} for number in range(1, 19)]

VERSION = '1.01'

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players >= 1 and nb_players <= 12, VERSION, 12
    
class CPlayerExtended(cplayer.Player):
    '''
    Extend the basic player
    '''
    def __init__(self, ident, nb_columns, interior=False):
        super().__init__(ident, nb_columns, interior)
        # Init Player Records to zero
        for record in GAME_RECORDS:
            self.stats[record] = '0'

        self.contrat_done = False

class Game(cgame.Game):
    '''
    Kapital class game
    '''
    # (the 57 out of reach after a Raté : the next player, see raspydarts.py)
    miss_ends_turn = True

    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        self.logo = LOGO
        self.headers = HEADERS
        self.nb_darts = NB_DARTS # Total darts the player has to play
        self.options = options
        self.game_records = GAME_RECORDS
        # For rpi
        self.rpi = rpi

        self.winner = None
        self.infos = ''
        self.jackpot = 0
        # The numbers of this volley ('B' : the bull, None : missed), the numbers which can still make the
        # three of the Suite or of the Kkot, the Kapital already halved in this volley
        self.volley = []
        self.possibilities = None
        self.halved = False
        self.contract_colors = []
        self.max_round = 15

    def pnj_score(self, players, actual_player, computerLevel, player_launch):
        '''
        IA réaliste pour Kapital avec gestion intelligente du tour 57 et de la matrice.
        '''
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende : [Taux de miss pur (%), Taux de glissement/déviation sur la matrice (%)]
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
            # (its box, its sound, its dart counted : by miss_button)
            return 'MISSDART'

        actual_round = getattr(self, 'actual_round', 1)
        target_num = 20
        mult = 'S'

        # 2. Détermination de l'intention selon le tour
        if actual_round in [2, 4, 6, 8, 10, 12, 14]: # Chiffres simples
            targets_map = {2: 20, 4: 19, 6: 18, 8: 17, 10: 16, 12: 15, 14: 14}
            target_num = targets_map.get(actual_round, 20)
            mult = random.choices(['S', 'D', 'T'], weights=[80, 15, 5], k=1)[0]
            
        elif actual_round == 1: # K de départ
            target_num = random.choice([20, 19, 18, 15])
            mult = random.choices(['T', 'D', 'S'], weights=[30, 30, 40], k=1)[0]
            
        elif actual_round == 3: # TRIPLES
            target_num = random.choice([20, 19, 18, 17, 16])
            mult = 'T'
            
        elif actual_round == 5: # DOUBLES
            target_num = random.randint(1, 20)
            mult = 'D'
            
        elif actual_round == 7: # KOLR
            target_num = random.randint(1, 20)
            mult = 'S'
            
        elif actual_round == 9: # 57 : Logique intelligente basée sur le score restant
            if player_launch == 1:
                mult = 'T'
                target_num = 19
            else:
                rem = 57 - players[actual_player].score_contrat
                possible_launch = self.search_possible_launch(rem, player_launch)
                if possible_launch:
                    chosen = random.choice(list(possible_launch))
                    if chosen in ('SB', 'DB'):
                        return chosen
                    if isinstance(chosen, str) and chosen.startswith(('S', 'D', 'T')):
                        mult = chosen[0]
                        target_num = int(chosen[1:])
                    else:
                        mult = 'S'
                        try:
                            target_num = int(chosen)
                        except ValueError:
                            target_num = 6
                else:
                    mult = 'S'
                    target_num = 6
                    
        elif actual_round == 11: # SUITE
            target_num = random.randint(5, 16)
            mult = 'S'
            
        elif actual_round == 13: # KKOT
            if getattr(self, 'possibilities', None):
                target_num = random.choice(list(self.possibilities))
            else:
                target_num = random.randint(1, 20)
            mult = 'S'
            
        elif actual_round == 15: # Bull
            return random.choices(['SB', 'DB', 'MISSDART'], weights=[50, 20, 30], k=1)[0]

        # 3. Simulation de la déviation réaliste sur la matrice
        if random.randrange(100) < slip_rate:
            if mult in ['D', 'T']:
                if random.randrange(100) < 60:
                    mult = 'S'
                else:
                    mult = 'S'
                    if target_num in geo_neighbors:
                        target_num = random.choice(geo_neighbors[target_num])
            else:
                if target_num in geo_neighbors:
                    target_num = random.choice(geo_neighbors[target_num])
                mult = 'S'

        return f'{mult}{target_num}'


    def halve(self, player):
        '''
        The contract missed : the Kapital divided by 2, once a volley (the darts left when the turn ends
        before the third one come here as missed darts)
        '''
        if not self.halved:
            self.halved = True
            player.set_score(int(player.score / 2))

    def next_numbers(self, trios):
        '''
        The numbers with which the three asked are still possible after the darts of this volley (the bull
        is a joker), in any order ; none once a dart is missed, or a number is out or thrown twice
        '''
        numbers = [number for number in self.volley if number != 'B']
        if None in numbers or len(set(numbers)) < len(numbers):
            return []
        found = set()
        for trio in trios:
            if trio.issuperset(numbers):
                found |= trio.difference(numbers)
        return sorted(found, key=int)

    def three_done(self, trios):
        '''
        Are the three darts of this volley the three numbers asked (the bull : a joker) ?
        '''
        numbers = [number for number in self.volley if number != 'B']
        return len(self.volley) == 3 and None not in numbers and len(set(numbers)) == len(numbers) \
            and any(trio.issuperset(numbers) for trio in trios)

    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        '''
        Actions done before each dart throw - for example, check if the player is allowed to play
        '''
        self.actual_round = actual_round
        return_code = 0
        self.infos += ""
        self.rpi.set_target_leds('')
        text = ''
        
        # The colors of the darts of this volley (None : missed), those thrown again after « Retour » forgotten
        del self.contract_colors[player_launch - 1:]
        del self.volley[player_launch - 1:]

        # Init
        if player_launch == 1:
            self.possibilities = None
            self.halved = False
            players[actual_player].contrat_done = False
            self.jackpot = 0
            self.save_turn(players)
            players[actual_player].score_contrat = 0
            players[actual_player].reset_darts()
            # Clear table for current player
            for i in range(1, 4):
                players[actual_player].columns[i] = ('', 'txt', 'game-grey')
            if actual_round == 1:
                players[actual_player].reset_rounds(self.max_round)

        leds = ''
        # Display du contrat
        if actual_round == 1:
            text = 'K'
        elif actual_round == 2:
            text = '20'
            leds = f'S20#{self.colors[0]}|D20#{self.colors[0]}|T20#{self.colors[0]}'

        elif actual_round == 3:
            text = 'Trpl'
            leds = '|'.join(f'T{number}#{self.colors[0]}' for number in range(1, 21))

        elif actual_round == 4:
            text = '19'
            leds = f'S19#{self.colors[0]}|D19#{self.colors[0]}|T19#{self.colors[0]}'

        elif actual_round == 5:
            text = 'Dble'
            leds = '|'.join(f'D{number}#{self.colors[0]}' for number in range(1, 21))

        elif actual_round == 6:
            text = '18'
            leds = f'S18#{self.colors[0]}|D18#{self.colors[0]}|T18#{self.colors[0]}'

        elif actual_round == 7:
            text = 'Kolr'
            segments = []

            if player_launch > 1:
                for segment, color in COLORS.items():
                    if color not in self.contract_colors:
                        segments.append(segment)
                leds = '|'.join([f'{segment}#{self.colors[0]}' for segment in segments])

        elif actual_round == 8:
            leds = f'S17#{self.colors[0]}|D17#{self.colors[0]}|T17#{self.colors[0]}'
            text = '17'

        elif actual_round == 9:
            text = '57'
            if player_launch == 1:
                leds = f'T19#{self.colors[0]}'
            else:
                possible_launch = self.search_possible_launch(57 - players[actual_player].score_contrat, player_launch)

                # (none : the turn is already over, see post_dart_check and miss_button)
                if possible_launch is not None:
                    leds = '|'.join([f'{key}#{self.colors[0]}' for key in possible_launch] \
                            + [f'SB#{self.colors[0]}'])

        elif actual_round == 10:
            leds = f'S16#{self.colors[0]}|D16#{self.colors[0]}|T16#{self.colors[0]}'
            text = '16'

        elif actual_round == 11:
            text = 'Suite'
            if player_launch > 1:
                self.possibilities = self.next_numbers(SUITE_TRIOS)
                if self.possibilities:
                    leds = '|'.join([f'{mult}{num}#{self.colors[0]}' for mult in ['S', 'D', 'T'] \
                        for num in self.possibilities] + [f'SB#{self.colors[0]}', f'DB#{self.colors[0]}'])

        elif actual_round == 12:
            leds = f'S15#{self.colors[0]}|D15#{self.colors[0]}|T15#{self.colors[0]}'
            text = '15'

        elif actual_round == 13:
            text = 'Kkot'
            if player_launch > 1:
                self.possibilities = self.next_numbers(KKOT_TRIOS)
                if self.possibilities:
                    leds = '|'.join([f'{mult}{num}#{self.colors[0]}' for mult in ['S', 'D', 'T'] \
                        for num in self.possibilities] + ['SB#green|DB#green'])

        elif actual_round == 14:
            leds = f'S14#{self.colors[0]}|D14#{self.colors[0]}|T14#{self.colors[0]}'
            text = '14'

        elif actual_round == 15:
            leds = f'SB#{self.colors[0]}|DB#{self.colors[0]}'
            text = 'B'

        if player_launch == 1:
            for player in players:
                player.columns[0] = (text, 'txt', 'game-text')

        self.rpi.set_target_leds(leds)
        return return_code


    def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        '''
        Is the contract done ?
        '''

        handler = self.init_handler()
        dart_valid = False

        self.infos = ""
        if player_launch == 1:
            self.jackpot = 0

        multiplier, value = self.split_key(hit)
        score = self.score_map.get(hit)

        if multiplier == 'D':
            led_color = self.colors[0]
        elif multiplier == 'T':
            led_color = self.colors[1]
        else:
            led_color = self.colors[2]

        players[actual_player].columns[player_launch] = (str(hit), 'txt', f'game-{led_color}')
        play_sound = True
        if player_launch == 1:
            players[actual_player].contrat_done = False

        # Round 1 : Max points
        if actual_round == 1:
            players[actual_player].contrat_done = True
            dart_valid = True
            play_sound = False

        # Round 2 : 20
        elif actual_round == 2 and value == '20':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 3 : Triple
        elif actual_round == 3 and multiplier == 'T':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 4 : 19
        elif actual_round == 4 and value == '19':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 5 : double
        elif actual_round == 5 and multiplier == 'D':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 6 : 18
        elif actual_round == 6 and value == '18':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 7 : Color
        elif actual_round == 7:
            players[actual_player].score_contrat += self.score_map.get(hit)
            play_sound = False
            self.contract_colors.append(COLORS[hit])
            if len(self.contract_colors) == 2 and player_launch == 2:
                if self.contract_colors[0] != self.contract_colors[1]:
                    handler['sound'] = 'kapitalpressure'
            elif len(self.contract_colors) == 3:
                if None not in self.contract_colors and self.contract_colors[0] not in \
                        (0, self.contract_colors[1], self.contract_colors[2]) \
                    and self.contract_colors[2] != self.contract_colors[1]:
                    self.infos += "Hehe ! Good Job !\n"
                    players[actual_player].contrat_done = True
                    handler['sound'] = 'kapitalhardcontrat'
                    players[actual_player].add_score(players[actual_player].score_contrat)
                    
        # Round 8 : 17
        elif actual_round == 8 and value == '17':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 9 : 57
        elif actual_round == 9:
            play_sound = False
            players[actual_player].score_contrat += self.score_map.get(hit)
            if players[actual_player].score_contrat == 57:
                players[actual_player].contrat_done = True
                handler['return_code'] = 1
                handler['sound'] = 'kapitalhardcontrat'
                players[actual_player].add_score(players[actual_player].score_contrat)
            elif player_launch < 3 and self.search_possible_launch(57 - players[actual_player].score_contrat, \
                    player_launch + 1) is None:
                # Out of reach : the turn over, the contract missed (the Kapital was not halved)
                handler['return_code'] = 1
                handler['sound'] = 'kapitaldivision'
                self.halve(players[actual_player])

        # Round 10 : 16
        elif actual_round == 10 and value == '16':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 11 : Suite
        elif actual_round == 11:
            play_sound = False
            players[actual_player].score_contrat += self.score_map.get(hit)
            self.volley.append(value)
            possible = self.next_numbers(SUITE_TRIOS)

            if player_launch == 3:
                if self.three_done(SUITE_TRIOS):
                    players[actual_player].contrat_done = True
                    handler['sound'] = 'kapitalhardcontrat'
                    self.infos += "Suite done !\n"
                    players[actual_player].add_score(players[actual_player].score_contrat)
                else:
                    self.infos += "Looser !\n"
            elif player_launch == 2 and possible:
                handler['sound'] = 'kapitalpressure'
            elif player_launch == 2 and None not in self.volley:
                # Broken at the second dart : the turn over, the contract missed (the Kapital was not halved)
                handler['sound'] = 'kapitaldivision'
                handler['return_code'] = 1
                self.halve(players[actual_player])

        # Round 12 : 15
        elif actual_round == 12 and value == '15':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 13 : Kot Kot
        elif actual_round == 13:
            play_sound = False
            players[actual_player].score_contrat += self.score_map.get(hit)
            self.volley.append(value)
            self.infos += f"Votre cote-cote en est ici : {self.volley}\n"
            self.infos += f"Il vous rapporte actuellement {players[actual_player].score_contrat} points\n"

            if player_launch == 3 and self.three_done(KKOT_TRIOS):
                players[actual_player].contrat_done = True

            if players[actual_player].contrat_done:
                handler['sound'] = 'kapitalhardcontrat'
                self.infos += "Kotkot réussi !!! Good Job mate !\n"
                players[actual_player].add_score(players[actual_player].score_contrat)
            elif player_launch == 3:
                self.infos += "Looser.\n"

        # Round 14 : 14
        elif actual_round == 14 and value == '14':
            players[actual_player].contrat_done = True
            dart_valid = True

        # Round 15 : Bull
        elif actual_round == 15 and value == 'B':
            play_sound = False
            players[actual_player].contrat_done = True
            dart_valid = True
            handler['sound'] = 'kapitalhardcontrat'

        if player_launch == 3 and not players[actual_player].contrat_done:
            handler['sound'] = 'kapitaldivision'
            self.halve(players[actual_player])

        players[actual_player].increment_hits(hit)
        players[actual_player].darts_thrown += 1

        self.refresh_stats(players, actual_round)

        if players[actual_player].contrat_done and dart_valid:
            self.jackpot += 1
            self.infos += f"Bien joué Calhagan ! {self.jackpot} touches !\n"
            score = self.score_map.get(hit)
            players[actual_player].add_dart(actual_round, player_launch, hit, score=score, check=False, hit_value=0)
            players[actual_player].score_contrat += score
            players[actual_player].add_score(score)

            if play_sound:
                if self.jackpot == 3:
                    handler['sound'] = 'kapital3goodhits'
                else:
                    handler['sound'] = 'kapitalcontratok'
        else:
            players[actual_player].add_dart(actual_round, player_launch, hit, score=0, check=False, hit_value=0)
            handler['sound'] = hit

        if actual_round == 15 and player_launch == 3:
            self.winner = self.check_winner(players)
            if actual_player == self.nb_players - 1 and player_launch == int(self.nb_darts):
                self.infos += f"Last round reached ({actual_round})\n"
                handler['return_code'] = 2
                if self.winner is not None:
                    handler['return_code'] = 3

        handler['take_shot'] = self.time_to_take_shot_or_video(hit)
        self.logs.debug(self.infos)
        return handler

    def early_player_button(self, players, actual_player, actual_round):
        '''
        Function launched when the player put player button before having launched all his darts
        '''
        # The darts left are missed (miss_button), then the end of the last round is seen by
        # post_round_check (the winner was looked for here, before the Kapital of this player was halved)
        self.infos = "Pneu (or early player buttton) function\n"
        self.logs.debug(self.infos)
        return 1

    def post_round_check(self, players, actual_round, actual_player):
        '''
        After the last player's turn : the end of the game at the last round. Also here and not only
        after a dart : a last dart missed (MISS button, the piezo, a robot) ended no game, the game went
        on to a round more and stopped on it (IndexError)
        '''
        if actual_round < self.max_round:
            return -2
        self.winner = self.check_winner(players)
        return -1 if self.winner is None else self.winner

    def search_possible_launch(self, score, player_launch):
        '''
        Is there a combination to win ?
        '''
        for hit, key in self.score_map.items():
            if score == key:
                return [hit.upper()]

        if player_launch == 2:
            for hit, key in self.score_map.items():
                if score > key:
                    rest = score - key
                    for hit2, key2 in self.score_map.items():
                        if rest == key2:
                            return [hit2.upper(), hit.upper()]

        return None

    # The contracts, round by round (display « Moderne »)
    MODERN_CONTRACTS = ('K', '20', 'Trpl', '19', 'Dble', '18', 'Kolr', '17', '57', '16', 'Suite', '15', 'Kkot', '14', 'B')

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Display « Moderne » : the contract of the round and what it asks ; a volley which missed it :
        the score halved (« /2 »), else what it brought
        '''
        lang = self.display.lang
        self.modern_volley_start(players, actual_player, actual_round)
        # (the contract : on the billboard, not in a pill)
        for entry in data['players']:
            entry['info'] = []
        if 'gauge' in data:
            data.update({'gauge_start': self.MODERN_CONTRACTS[0], 'gauge_end': self.MODERN_CONTRACTS[-1]})
        if end_of_game:
            return
        contract = self.MODERN_CONTRACTS[max(1, min(actual_round, len(self.MODERN_CONTRACTS))) - 1]
        if contract.isdigit() and contract != '57':
            text = lang.translate('modern-kapital-number').replace('{n}', contract)
        else:
            text = lang.translate(f'modern-kapital-{contract}')
        # (the number of the contract at the top right, in place of the round : the billboard says
        # only what it asks, a long title shrank there)
        data['round'] = (lang.translate('modern-contract-round').replace('{n}', str(actual_round))
                         .replace('{max}', str(len(self.MODERN_CONTRACTS))))
        # (any score, any triple, any double, any colour, or many segments : nothing to list)
        aim = data.get('aim') or []
        items = [] if contract in ('K', 'Trpl', 'Dble', 'Kolr') or len(aim) > 3 else aim
        data['boards'] = [{'title': text[:1].upper() + text[1:], 'items': items, 'color': (255, 200, 0)}]
        data['aim'] = []

    def modern_round_total(self, player, number):
        ''' A volley which missed the contract : the score halved ; else what it brought '''
        delta = getattr(self, 'modern_deltas', {}).get((player.ident, number))
        if delta is not None and delta < 0:
            return ('/2', (230, 60, 60))
        return super().modern_round_total(player, number)

    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        if actual_round == 7:
            self.contract_colors.append(None)
        self.volley.append(None)
        player = players[actual_player]
        player.columns[player_launch] = ('MISS', 'str')
        self.display.play_sound('miss')
        player.darts_thrown += 1
        # The 57 out of reach : the turn over, as after a dart on the target
        out_of_reach = actual_round == 9 and player_launch < 3 \
            and self.search_possible_launch(57 - player.score_contrat, player_launch + 1) is None
        if not player.contrat_done and not self.halved and (player_launch == 3 or out_of_reach):
            self.display.play_sound('kapitaldivision')
            self.halve(player)
            return 1
        return 0

    def next_set_order(self, players):
        """
        The next set : the loser of this one starts (the worst score first)
        """
        self.loser_first(players)
