# -*- coding: utf-8 -*-
"""
Game by ... Olivier Lu !
"""
# Versions
# 1.00

from include import cplayer
from include import cgame
import random

VERSION = '1.00'
LOGO = 'Football.png'
HEADERS = ['1', '2', '3', 'Drib', '', '', 'Ball']
OPTIONS = {'theme': 'default', 'display': 'classic', 'max_round': 100, 'master': False, 'goals': 3, 'defense': False}
NB_DARTS = 3
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Score Per Round': 'DESC', 'Dribbles': 'DESC'}

def check_players_allowed(nb_players):
    """
    Only 2 players
    """
    return nb_players == 2, VERSION, 2

class CPlayerExtended(cplayer.Player):
    """
    Extend the basic player
    """
    def __init__(self, ident, nb_columns, interior=False):
        super().__init__(ident, nb_columns, interior)
        # Read the CJoueur class parameters, and add here yours if needed
        self.ball = False # Does the player has got the ball ?
        self.dribbles = 0 # How many time the players get the ball
        # Init Player Records to zero
        for record in GAME_RECORDS:
            self.stats[record]='0'

class Game(cgame.Game):
    """
    Football game class
    """
    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        # GameRecords is the dictionnary of stats (see above)
        self.game_records = GAME_RECORDS
        # Import game settings
        self.logo = LOGO
        self.headers = HEADERS
        self.nb_darts = NB_DARTS
        self.options = options
        #  Get the maxiumum round number
        self.max_round = int(options['max_round'])
        self.master = options['master']
        self.defense = options['defense']
        self.goals = int(options['goals'])
        # For rpi
        self.rpi = rpi

        self.winner = None
        self.infos = ''
        self.translate = self.display.lang.translate
        self.show_hit = True

    def pnj_score(self, players, actual_player, computer_level, player_launch):
        """
        Intelligence Artificielle (PNJ) pour le jeu Football :
        - Situation 1 (Sans le ballon) : Le PNJ vise le Bull (SB / DB) avec des chances d'échec spécifiques par niveau.
        - Situation 2 (Avec le ballon) : Le PNJ vise un segment aléatoire (1 à 20) avec gestion des ratés (voisins géographiques) et multiplicateurs équilibrés.
        """
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Niveaux généraux (miss_chance) : Probabilité de rater la cible visée et de dévier vers un voisin (%) [50, 40, 30, 10, 0]
        # - Proportions de multiplicateurs [p_simple, p_double] :
        #   * p_simple : Probabilité d'obtenir un Simple (S) (%)
        #   * p_double : Probabilité d'obtenir un Double (D) (%)
        #   * Triple résiduel : Le reste (100 - p_simple - p_double) est attribué au Triple (T), valeur égale au Double.
        # - Situations spécifiques :
        #   * bull_miss_chances : Probabilité de rater le tir sur le Bull lorsque le PNJ n'a pas le ballon [90, 80, 70, 50, 30]
        # - Ajustement : Pour renforcer l'IA, réduis miss_chance et augmente les pourcentages de réussite.
        # =========================================================================

        current_player = players[actual_player]

        # Matrice géographique des voisins sur une cible de fléchettes standard
        geo_neighbors = {
            1: [20, 18, 4], 2: [17, 15, 10], 3: [19, 17, 2], 4: [18, 13, 1], 
            5: [20, 12, 9], 6: [10, 13, 15], 7: [19, 16, 8], 8: [16, 11, 7], 
            9: [14, 12, 5], 10: [15, 6, 2], 11: [14, 8, 16], 12: [9, 5, 20], 
            13: [6, 4, 11], 14: [9, 11, 16], 15: [10, 2, 6], 16: [7, 8, 11], 
            17: [2, 3, 15], 18: [4, 1, 20], 19: [7, 3, 2], 20: [1, 5, 12]
        }

        try:
            comp_lvl = int(computer_level)
        except (ValueError, TypeError):
            comp_lvl = 3

        # Niveaux de difficulté généraux : [miss_chance]
        levels = [50, 40, 30, 10, 0]  # Du niveau 1 au niveau 5
        lvl_idx = max(0, min(comp_lvl - 1, len(levels) - 1))
        miss_chance = levels[lvl_idx]

        # Tableaux des proportions : [p_simple, p_double] 
        # Le reste (100 - p_simple - p_double) va au Triple, ce qui donne la même valeur que le Double.
        hit_probabilities = {
            0: [80, 10],  # Niveau 1 : Noob (80% S, 10% D, 10% T)
            1: [70, 15],  # Niveau 2 : Débutant (70% S, 15% D, 15% T)
            2: [60, 20],  # Niveau 3 : Intermédiaire (60% S, 20% D, 20% T)
            3: [50, 25],  # Niveau 4 : Pro (50% S, 25% D, 25% T)
            4: [40, 30]   # Niveau 5 : Expert (40% S, 30% D, 30% T)
        }
        p_simple = hit_probabilities[lvl_idx][0]
        p_double = hit_probabilities[lvl_idx][1]

        # ----------------------------------------------------
        # SITUATION 1 : Le PNJ n'a PAS le ballon -> Il vise le Bull
        # ----------------------------------------------------
        if not current_player.ball:
            bull_miss_chances = [90, 80, 70, 50, 30]
            bull_miss = bull_miss_chances[lvl_idx]

            if getattr(self, 'master', False):
                db_miss = min(100, bull_miss + 15)
                current_player.darts_thrown += 1
                if random.randrange(100) < db_miss:
                    return 'SB' if random.randrange(100) < 40 else f"S{random.randint(1, 20)}"
                return 'DB'
            else:
                if random.randrange(100) < bull_miss:
                    current_player.darts_thrown += 1
                    return f"S{random.randint(1, 20)}"
                
                db_chance = comp_lvl * 5
                return 'DB' if random.randrange(100) < db_chance else 'SB'

        # ----------------------------------------------------
        # SITUATION 2 : Le PNJ A LE BALLON -> Il vise un segment de 1 à 20
        # ----------------------------------------------------
        else:
            target_chosen = random.choice(list(range(1, 21)))

            # Gestion du raté (Miss) avec la matrice des voisins
            if random.randrange(100) < miss_chance:
                current_player.darts_thrown += 1
                if target_chosen in geo_neighbors:
                    target_chosen = random.choice(geo_neighbors[target_chosen])
                else:
                    target_chosen = random.randint(1, 20)
                return f"S{target_chosen}"

            # Jet normal avec D et T strictement égaux
            rand_val = random.randrange(100)
            if rand_val < p_simple:
                multi = 'S'
            elif rand_val < p_simple + p_double:
                multi = 'D'
            else:
                multi = 'T'

            return f"{multi}{target_chosen}"


    def pre_dart_check(self,  players, actual_round, actual_player, player_launch):
        """
        Actions done before each dart throw - for example, check if the player is allowed to play
        """

        handler = self.init_handler()
        self.show_hit = True
        return_code = 0
        # infos Can be used to create a per-player debug output
        self.infos += f"###### Player {actual_player} ######{self.lf}"
        # You will probably save the turn to be used in case of backup turn (each first launch) :
        if player_launch == 1:
            self.display.play_sound('whistle')
            #handler['sound'] = 'whistle'
            self.video_player.play_video(self.display.file_class.get_full_filename('football/arbitre', 'videos'))
            #handler['video'] = 'football/arbitre'
            # Clean actual_players' columns
            i = 0
            for column in players[actual_player].columns:
                players[actual_player].columns[i] = ['', 'txt']
                i += 1
        # Draw the balloon if a player has got the ball
        for player in players:
            if player.ball:
                self.infos += f"Player {player.name} has got the ball !{self.lf}"
                player.columns[6] = ['balloon','image']
            player.columns[3] = [player.dribbles, 'int']
        # Backuping scores
        self.save_turn(players)
        # Send debug output to log system. Use DEBUG or WARNING or ERROR or FATAL
        self.logs.debug(self.infos)

        if players[actual_player].ball :
            doubles = [f'D{number}#{self.colors[0]}' for number in range(1,21)]
            triples = [f'T{number}#{self.colors[0]}' for number in range(1,21)]
            self.rpi.set_target_leds('|'.join(doubles + triples))
        elif self.master:
            self.rpi.set_target_leds(f'DB#{self.colors[0]}'.format(self.colors[0]))
        else :
            self.rpi.set_target_leds(f'SB#{self.colors[0]}|DB#{self.colors[0]}')

        #return return_code
        handler['return_code'] = return_code
        return handler

    def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        """
        Function run after each dart throw - for example, add points to player
        """
        
        handler = self.init_handler()
        

        return_code = 0
        if ((hit[1:] == 'B' and not self.master) or (hit == 'DB' and self.master)) \
                and not players[actual_player].ball:
            self.video_player.play_video(self.display.file_class.get_full_filename('football/defense', 'videos'))
            #handler['video'] = 'football/defense'
            # Remove balloon to other players
            for player in players:
                player.ball = False
                player.columns[6] = ['', 'txt']
            # Give the ballon to actual player (drible)
            self.infos += f"Player {players[actual_player].name} get the ball !{self.lf}"
            #self.display.play_sound('youllneverwalkalone')
            handler['sound'] = 'youllneverwalkalone'
            players[actual_player].ball = True
            players[actual_player].dribbles += 1
            players[actual_player].columns[6] = ['balloon', 'image']
            players[actual_player].columns[3] = [players[actual_player].dribbles, 'int']
            
        # Else if the balloon holder score
        elif players[actual_player].ball and (hit[:1]== 'D' or hit[:1]== 'T'):
            self.show_hit = False
            scored = True
            if self.defense:
                #self.dmd.send_text("Défense")
                handler['dmd'] = 'Défense'
                opponent = players[(actual_player + 1) % len(players)].name

                self.display.message([
                    f"{opponent} : {self.translate('Football-defend')}",
                    f"{self.translate('Football-def2')} {hit} {self.translate('Football-def3')}"
                    ], 2000, None, 'middle', 'big')

                self.rpi.event.publish('blink', f"{hit}#{self.colors[0]}")

                # Opponent has to stop attack
                dart_stroke = self.rpi.listen_inputs([],
                     ['PLAYERBUTTON', 'GAMEBUTTON', 'BACKUPBUTTON',
                      'TOGGLEFULLSCREEN', 'resize', 'JOKER', 'CHEAT', 'double-click', 'MISSDART',
                      'VOLUME-UP', 'VOLUME-DOWN', 'enter', 'single-click', 'escape', 'space', 'special'],
                      context='game')

                self.infos += f'{opponent} stroke {hit}{self.lf}'
                if dart_stroke == hit:
                    if not self.video_player.play_video(self.display.file_class.get_full_filename('football/gardien', 'videos')):
                        handler['message'] = 'Football-stopped'
                        #self.display.message([f"{self.translate('Football-stopped')}"], 2000, None, 'middle', 'big')
                        
                        
                    self.infos += f"Player {opponent} stopped the goal !"
                    scored = False
                    #self.display.play_sound('football/supporters')
                    handler['sound'] = 'supporter'
                    players[actual_player].ball = False
                    players[actual_player].columns[6] = ['', 'image']
                    players[(actual_player + 1) % len(players)].ball = True

            if scored:
                #self.dmd.send_text("Goal", sens='flip')
                handler['dmd'] = 'Goal'

                if not self.video_player.play_video(self.display.file_class.get_full_filename('football/goal', 'videos')):
					
                    #self.display.play_sound('goal')
                    handler['sound'] = 'goal'
                    #self.display.message([f"Gooooooaaaaaaaal !!!"], 2000, None, 'middle', 'big')
                    handler['message'] = 'Goooooooaaaallllll !!!'
                self.infos += f"Player {players[actual_player].name} scored !"
                players[actual_player].score += 1

        # Display hit history
        players[actual_player].columns[player_launch - 1] = [hit, 'txt']

        # You may want to count how many touches
        # Simple = 1 touch, Double = 2 touches, Triple = 3 touches
        players[actual_player].increment_hits(hit)

        # You may want to count darts played
        players[actual_player].darts_thrown += 1

        # It is recommanded to update stats every dart thrown
        self.refresh_stats(players, actual_round)

        # If the actual player wins
        if int(players[actual_player].score) == self.goals:
            self.winner = players[actual_player].ident
            #self.video_player.play_video(self.display.file_class.get_full_filename('football/victory', 'videos'))
            handler['video'] = 'football/victoire'
            return_code = 3
            
        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)
        handler['return_code'] = return_code
        return handler
        
        # Return code to main
        #return return_code

    def refresh_stats(self, players, actual_round):
        """
        Method to frefresh player.stat - Adapt to the stats you want.
        They represent mathematical formulas used to calculate stats. Refreshed after every launch
        """
        for player in players:
            player.stats['Score Per Round'] = player.score_per_round(actual_round)
            player.stats['Dribbles'] = player.dribbles
    
    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Display « Moderne » : the race to the goals to score, the ball on the card of the one who has
        it, his dribbles ; his darts from the table (the game keeps no volleys)
        '''
        lang = self.display.lang
        self.modern_race_to(data, [player.score for player in players], self.goals,
                            marks=[(goal, goal) for goal in range(1, self.goals)])
        for entry, player in zip(data['players'], players):
            # (the ball : its picture, as on the classic display, and its name)
            entry['info'] = ([('', lang.translate('modern-ball'), 'balloon')] if player.ball else []) \
                + [(lang.translate('Dribbles'), player.dribbles)]
        data['players'][actual_player]['darts'] = [str(column[0]) if column[0] not in ('', None) else None
                                                   for column in players[actual_player].columns[:3]]
        data['hide'].append('volleys')

    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        players[actual_player].columns[player_launch-1] = ('MISS', 'str')
        self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
        
    def display_segment(self):
        """
        Display or not the hit segment
        """
        return self.show_hit

