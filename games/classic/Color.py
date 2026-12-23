# -*- coding: utf-8 -*-
# Game by ... laDite!
########
import random
from include import cplayer
from include import cgame
#

############
# Game Variables
############
OPTIONS = {'theme': 'default', 'display': 'modern', 'max_round': 10, 'winscore': 300, 'simple50': False, 'points': False, 'points_advs': False, 'penalite': False}
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Points Per Round': 'DESC', 'Points Per Dart': 'DESC'}
NB_DARTS = 3  # Total darts the player has to play
LOGO = 'Color.png'
HEADERS = ['D1', 'D2', 'D3', '', '', '', ''] # Columns headers - Must be a string
VERSION = '1.00'

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players >= 1 and nb_players <= 12, VERSION, 12
    
class CPlayerExtended(cplayer.Player):
    """
    Exetended player class
    """
    def __init__(self, ident, config):
        super(CPlayerExtended, self).__init__(ident, config)
        # Extend the basic players property with your own here
        # Init Player Records to zero
        for record in GAME_RECORDS:
            self.stats[record] = '0'

class Game(cgame.Game):
    """
    Color game class
    """
    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        self.game_records = GAME_RECORDS
        self.nb_darts = NB_DARTS
        self.logo = LOGO
        self.headers = HEADERS
        self.options = options
        #  Get the maximum round number
        self.max_round = int(options['max_round'])
        self.simple = options['simple50']
        
        self.points_advs = options['points_advs']
        self.penalite = options['penalite']
        self.points = options['points']

        if self.simple:
            self.score_map.update({'SB': 50})
        else:
            self.score_map.update({'SB': 25})

        self.winner = None
        self.winscore = int(options['winscore'])
        self.video_player = video_player
        self.targets = ''
        self.leds = True
        #  Penality points for a missing dart
        self.penality = 20
  
    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        """
        Actions done before each dart throw - for example, check if the player is allowed to play
        """
        return_code = 0
        
        if player_launch == 1:
            players[actual_player].reset_darts()
   
        # The colors swapped at each round : the odd rounds alike, past the 9th too (11, 13... had
        # those of the even rounds)
        if actual_round % 2 == 1:
                Sbull = [f'SB#green']
                Dbull = [f'DB#green']
                hits_blancS = [20,18,13,10,2,3,7,8,14,12]
                hits_blancDT = [1,4,6,15,17,19,16,11,9,5]
                hits_bleuS = [1,4,6,15,17,19,16,11,9,5]
                hits_bleuDT = [20,18,13,10,2,3,7,8,14,12]
                        
                hits_j1S = [f'S{hit}#green' for hit in hits_blancS]
                hits_j1DT = [f'{mult}{hit}#green' for hit in hits_blancDT for mult in ['D', 'T']]
                
                hits_j2S = [f'S{hit}#red' for hit in hits_bleuS]
                hits_j2DT = [f'{mult}{hit}#red' for hit in hits_bleuDT for mult in ['D', 'T']]
            
                led = hits_j1S + hits_j1DT + hits_j2S + hits_j2DT + Sbull + Dbull

                self.targets = led
        else:
                Sbull = [f'SB#green']
                Dbull = [f'DB#green']
                hits_blancS = [20,18,13,10,2,3,7,8,14,12]
                hits_blancDT = [1,4,6,15,17,19,16,11,9,5]
                hits_bleuS = [1,4,6,15,17,19,16,11,9,5]
                hits_bleuDT = [20,18,13,10,2,3,7,8,14,12]
                        
                hits_j1S = [f'S{hit}#red' for hit in hits_blancS]
                hits_j1DT = [f'{mult}{hit}#red' for hit in hits_blancDT for mult in ['D', 'T']]
                
                hits_j2S = [f'S{hit}#green' for hit in hits_bleuS]
                hits_j2DT = [f'{mult}{hit}#green' for hit in hits_bleuDT for mult in ['D', 'T']]
            
                led = hits_j1S + hits_j1DT + hits_j2S + hits_j2DT + Sbull + Dbull
                self.targets = led
                
        # Set score at startup
        if actual_round == 1 and player_launch == 1 and actual_player == 0:
            try:
                self.check_handicap(players)
            except Exception as exception: # pylint: disable=broad-except
                self.logs.error(f"Handicap failed : {exception}")

            for player in players:
                # Init score
                player.score = 0

        # Each new player
        if player_launch == 1:
            players[actual_player].round_points = 0
            players[actual_player].pre_play_score = players[actual_player].score

            #for player in players :
            #        player.columns = []
                    # clean all box
            #        for i in range(0,7):
            #                player.columns.append(['', 'int'])
            
            # Clean all next boxes
            # (the 7 boxes made once : added at each volley, they piled up)
            while len(players[actual_player].columns) < 7:
                players[actual_player].columns.append(['', 'int'])
            
            if actual_round == 1 and actual_player == 0:
                for player in players:
                    player.reset_rounds(self.max_round)
 
        # Clean next boxes
        for i in range(player_launch - 1,self.nb_darts):
            players[actual_player].columns[i] = ('', 'int')
        
        # Print debug output
        self.logs.debug(self.infos)
        
        self.rpi.set_target_leds('|'.join(self.targets))
        
        return return_code

    def pnj_score(self, players, actual_player, level, player_launch):
        """
        pnj score with full levels configuration for Color game
        """
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende : [Taux d'échec / MISS (%), Taux de réussite/précision de la cible (%), 
        #              Taux Triple (%), Taux Double (%), Taux Bull (%), 
        #              Taux Voisins 1 (%), Taux Voisins 2 (%)]
        # - Plus fort / précis : Diminuer le MISS, augmenter la précision et les taux de réussite/triples.
        # - Plus humain / brouillon : Augmenter le MISS, baisser la précision générale.
        # =========================================================================
        levels = [
                 [70, 10, 1, 2, 10, 45, 60],  # 1 : Noob (70% échec)
                 [45, 25, 5, 8, 25, 58, 72],  # 2 : Débutant (45% échec)
                 [25, 45, 12, 12, 65, 70, 80], # 3 : Intermédiaire (25% échec)
                 [10, 70, 25, 16, 80, 85, 95], # 4 : Pro (10% échec)
                 [2, 85, 55, 32, 95, 96, 100]  # 5 : Expert (2% échec)
                ]

        # Sécuriser l'index du niveau (entre 1 et 5)
        lvl_idx = max(0, min(len(levels) - 1, level - 1))
        
        tire_rate      = levels[lvl_idx][0]
        level_rate     = levels[lvl_idx][1]
        triple_rate    = levels[lvl_idx][2]
        double_rate    = levels[lvl_idx][3]
        bull_rate      = levels[lvl_idx][4]
        neighbor1_rate = levels[lvl_idx][5]
        neighbor2_rate = levels[lvl_idx][6]

        # 1. Test du taux d'échec / raté pur (MISS)
        if random.randint(1, 100) <= tire_rate:
            return 'MISSDART'

        # Extraire toutes les cibles vertes actuellement actives dans self.targets
        green_targets = []
        if self.targets:
            for target in self.targets:
                if '#green' in target:
                    clean_target = target.split('#')[0]
                    green_targets.append(clean_target)

        # Si aucune cible verte n'est disponible, on génère un tir standard
        if not green_targets:
            letters = 'SDT'
            value = random.randint(1, 20)
            multi = ''.join(random.choice(letters) for _ in range(1))
            return f'{multi}{value}'

        # 2. Le PNJ choisit une cible verte de référence parmi les valides
        chosen_target = random.choice(green_targets)

        # Si le PNJ rate sa précision (basé sur level_rate), il dévie
        if random.randint(1, 100) > level_rate:
            # Simulation d'un tir dévié ou aléatoire parmi les types disponibles
            letters = 'SDT'
            value = random.randint(1, 20)
            multi = ''.join(random.choice(letters) for _ in range(1))
            return f'{multi}{value}'

        # 3. Si sa précision touche la cible, on affine selon le multiplicateur (simple, double, triple, bull)
        # On extrait la valeur numérique et le type initial de la cible choisie
        if 'SB' in chosen_target or 'DB' in chosen_target:
            return chosen_target

        mult_type = chosen_target[0] # S, D ou T
        try:
            val_num = int(chosen_target[1:])
        except ValueError:
            return chosen_target

        rand_mult = random.randint(1, 100)
        if rand_mult <= triple_rate:
            return f'T{val_num}'
        elif rand_mult <= triple_rate + double_rate:
            return f'D{val_num}'
        else:
            return f'S{val_num}'



    def best_score(self, players):
        """
        Find the winner
        Only one player with best score
        """
        best_player = None
        best_score = None
        best_count = 0
        for player in players:
            if best_score is None or player.score > best_score:
                best_score = player.score
                best_player = player.ident
                best_count = 1
                self.logs.debug(\
                        f"Best found : {best_score} / Count={best_count} / player = {best_player}")
            elif player.score == best_score:
                best_count += 1

        self.logs.debug(\
                f"Best score : {best_score} / Count={best_count} / Player = {best_player}")

        if best_count == 1:
            return best_player
        return -1

    def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        """
        Function run after each dart throw - for example, add points to player
        """
        
        handler = self.init_handler()
        
        #self.display.sound_for_touch(hit)
        handler['sound'] = hit
        score = 0
        return_code = 0
        
        multi = 1
        if hit[:1] == 'D':
            multi = 2
        if hit[:1] == 'T':
            multi = 3
          
        if (hit+'#green') in self.targets :
                if self.points :
                        score = 10 * multi
                else :
                        score = self.score_map[hit] 
        else :
                if self.points_advs and not self.penalite :
                        # points pour l advs
                        for player in players :
                                if player.ident != players[actual_player].ident : 
                                        if self.points :
                                                player.score += 10 * multi
                                                player.columns[player_launch - 1] = (10 * multi, 'int')
                                        else :
                                                player.score += self.score_map[hit] 
                                                player.columns[player_launch - 1] = (self.score_map[hit], 'int' )
                                        score = 0
                                        
                elif self.penalite and not self.points_advs :
                        #perte de points (penalite)
                        if self.points :
                                score -= 10 * multi 
                        else :
                                score -= self.score_map[hit]
                                
                elif self.penalite and self.points_advs :
                        #points pourl advs
                        for player in players :
                                if player.ident != players[actual_player].ident : 
                                        if self.points :
                                                player.score += 10 * multi
                                                player.columns[player_launch - 1] = (10 * multi, 'int')
                                        else :
                                                player.score += self.score_map[hit] 
                                                player.columns[player_launch - 1] = (self.score_map[hit], 'int' )

                        # perte de points (penalite)
                        if self.points :
                                score -= 10 * multi 
                        else :
                                score -= self.score_map[hit]
                else :
                        score=0

        handler['return_code'] = 0
        
        players[actual_player].add_dart(actual_round, player_launch, hit, score=score, hit_value=0)

        players[actual_player].score += score
        players[actual_player].round_points += score
        players[actual_player].points += score

        # Store what he played in the table
        players[actual_player].columns[player_launch - 1] = (score, 'int')

        # Record total dart thrown, total hits (S=1, D=2, T=3) and refresh players stats
        players[actual_player].darts_thrown += 1
        players[actual_player].increment_hits(hit)
        self.refresh_stats(players, actual_round)
        
        # Check last round (the winner of the last round : post_round_check)
        if actual_round >= self.max_round and actual_player == self.nb_players - 1 \
                and player_launch == self.nb_darts:
            self.infos += f"Last round reached ({actual_round}){self.lf}"

        # The score to reach (winscore) : the game is won at once (the code was computed but not
        # given back, the game went on to the last round)
        self.winner = self.check_winner(players)
        if self.winner is not None:
            handler['return_code'] = 3

        self.logs.debug(self.infos)

        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)
        
        return handler

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Display « Moderne » : the green segments to hit (the target is lit green and red : too many
        to be listed) ; the points his red darts gave the others (option), « +N » on their cards
        '''
        self.modern_victims(data, players, actual_player, actual_round, gifts=True)
        if end_of_game:
            return
        data['boards'] = [{'title': self.display.lang.translate('modern-color-green'), 'items': [], 'color': (40, 210, 90)}]
        data['aim'] = []

    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        handler = self.init_handler()
        players[actual_player].score -= self.penality
        players[actual_player].columns[player_launch-1] = ('MISS', 'str')
        handler['sound'] = 'treasure_crane_jaune'
        #self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
        #self.refresh_stats(players, actual_round)
        
        if player_launch == 1:
                penality = 60
        elif player_launch == 2:
                penality = 40
        elif player_launch == 3:
                penality = 20
                

        if penality > 0:
            # add penality points
            #players[actual_player].score -= penality
            players[actual_player].round_points -= penality # Keep total for this round
            #players[actual_player].points -= penality #for ppd,ppr
                    
            # play penality sound
            handler['sound'] = 'penality'
            #self.display.play_sound('penality')

            # anim leds for the penality
            #Event.Publish('penalty')
        self.display.message([self.display.lang.translate('Color-miss')], 1000, None, 'middle', 'big')
        # The main loop waits for a return code (as cgame.miss_button)
        return handler['return_code']
            

    def early_player_button(self, players, actual_player, actual_round):
        '''
        Function launched when the  put player button before having launched all his darts
        '''
        # Jump to next player by default
        return_code = 1
        '''
        #penalite de 20 points par fleche MISS
        if player_launch == 1:
                penality = 60
        elif player_launch == 2:
                penality = 40
        elif player_launch == 3:
                penality = 20
                

        if penality > 0:
            # add penality points
            players[actual_player].score -= penality
            players[actual_player].round_points -= penality # Keep total for this round
            #players[actual_player].points -= penality #for ppd,ppr
                    
            # play penality sound
            self.display.play_sound('penality')

            # anim leds for the penality
            #Event.Publish('penalty')
        '''

    def post_round_check(self, players, actual_round, actual_player):
        """
        Post round checks
        When PLAYER BUTTON is pressed on last round of last player
        """

        if actual_round >= self.max_round and actual_player == len(players) - 1:
            # Last round, last player
            return self.best_score(players)
        return -2
    
    def get_score(self, player):
        """
        Return score of player
        """
        return player.score

    def next_set_order(self, players):
        """
        Sort players for next set
        """
        players.sort(key=self.get_score)

    def refresh_stats(self, players, actual_round):
        """
        refresh players' stats
        """
        for player in players:
            player.stats['Points Per Round'] = player.show_ppr()
            player.stats['Points Per Dart'] = player.show_ppd()

    def display_segment(self):
       """
       Set if a message is shown to indicate the segment hitted !
       """
       return False
