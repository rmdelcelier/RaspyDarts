# -*- coding: utf-8 -*-
# Game by ... LaDite
########
import random
from include import cplayer
from include import cgame
#

############
# Game Variables
############
VERSION = '1.00'
OPTIONS = {'display': 'modern', 'set': 2, 'cote': False}
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Points Per Round': 'DESC', 'Points Per Dart': 'DESC'}
NB_DARTS = 7  # Total darts the player has to play
LOGO = 'Tennis.png'
HEADERS = ['Zone', 'Pts', '1', '2', '3', '4', '5'] # Columns headers - Must be a string

SCORES = {0: 0, 1: 15, 2: 30, 3: 40, 4:40}

def check_players_allowed(nb_players):
   """
   Return the player number max for a game.
   """
   return nb_players in (2, 4), VERSION, 4

class CPlayerExtended(cplayer.Player):
    '''
    Exetended player class
    '''
    def __init__(self, ident, config):
        super(CPlayerExtended, self).__init__(ident, config)
        # Extend the basic players property with your own here
        # Init Player Records to zero
        for record in GAME_RECORDS:
            self.stats[record] = '0'
        self.character = 0


class Game(cgame.Game):
    '''
    tennis game class
    '''
    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        self.game_records = GAME_RECORDS
        self.nb_darts = NB_DARTS
        self.logo = LOGO
        self.headers = HEADERS
        self.options = options
        self.game_is_ok_for_color = False
        self.free_launch = False

        self.nb_players = nb_players

        self.nb_set = int(options['set'])

        #  Get the maximum round number
        self.max_round = 99   ###int(options['max_round'])

        self.cote = not(options['cote'])

        self.winner = None

        self.leds = True
        self.next = 0

        self.nb_set = min(3, max(1, self.nb_set))
        self.nb_game = 1

        self.set = (self.nb_set * 2) - 1

        self.points_j1 = 0
        self.points_j2 = 0
        self.pointsTB_j1 = 0
        self.pointsTB_j2 = 0
        self.flecheTB_jouee = 0

        self.game_j1 = 0
        self.game_j2 = 0

        self.sets_j1 = 0
        self.sets_j2 = 0

        self.tiebreak = False
        self.calcul = True

        ### pour test early car compte 2x
        self.early = False

        ### Colonne qui affiche le score du set (pour player.columns)
        self.set_column = 2

        self.num_set = 1
        #test
        self.my_hits = []
        self.swap = 0

        if self.nb_players == 4:
            self.display.teaming = True
        else:
            self.display.teaming = False

        # Vitesse de pronociation 80 - 150
        # = Arbitre aléatoire ?
        self.speed = random.randint(90, 120)
        # Its own screen in the display « Moderne » (include/cmoderngames.py, layout_tennis)
        self.modern_own = True

    def init_leds(self, players, actual_player, actual_round, hit=None):
        '''
        Compute leds coloration depending on round and "hit"
        '''

        self.hits_bull = ['SB', 'DB']
        self.leds_bull = ['SB#white|DB#white']

        if self.cote:
            # Haut
            # ----
            # Bas
            hits_j1 = [8, 16, 7, 19, 17, 2, 15, 10] #bas 
            hits_j2 = [14, 9, 12, 5, 1, 18, 4, 13] #haut
            net = [11, 6] # horizontale
            out = [20, 3] #verticale 
        else:
            # Gauche | Droite
            hits_j1 = [5, 12, 9, 14, 8, 16, 7, 19] #gauche
            hits_j2 = [1, 18, 4, 13, 10, 15, 2, 17] #droite
            net = [20, 3] #verticale
            out = [11, 6] #horizontale

        # Pour fixer le segment à toucher
        if hit is not None:
            hits_j1 = [hit]
            hits_j2 = []
        else :
            hits_j1 = [f'{mult}{hit}' for hit in hits_j1 for mult in ['S', 'D', 'T']]
            hits_j2 = [f'{mult}{hit}' for hit in hits_j2 for mult in ['S', 'D', 'T']]

        ### Le terrain change a chaque jeu impair
        if actual_player in [0,2]:
            if self.swap == 0:
                #swap == 0
                if hit is None:
                    self.hits = hits_j1
                    self.hits_inv = hits_j2
                    self.my_hits = hits_j1
                else:
                    self.hits = [f'{mult}{hit}' for mult in ['S', 'D', 'T']]
                    self.hits_inv = []
                    self.my_hits = [hit]
                cote = "terrain 1"
                leds_j1 = [f'{hit}#{self.colors[0]}' for hit in self.hits]
                leds_j2 = [f'{hit}#{self.colors[2]}' for hit in self.hits_inv]
            else:
                #swap == 2
                if hit is None:
                    self.hits = hits_j2
                    self.hits_inv = hits_j1
                    self.my_hits = hits_j2
                else:
                    self.hits_inv = []
                    self.hits = [f'{mult}{hit}' for mult in ['S', 'D', 'T']]
                    self.my_hits = [hit]
                cote = "terrain 2"
                leds_j1 = [f'{hit}#{self.colors[2]}' for hit in self.hits_inv]
                leds_j2 = [f'{hit}#{self.colors[0]}' for hit in self.hits]
        else: #joueur 1 et 3
            if self.swap == 1:
                #swap == 1
                if hit is None:
                    self.hits = hits_j2
                    self.hits_inv = hits_j1
                    self.my_hits = hits_j2
                else:
                    self.hits = [f'{mult}{hit}' for mult in ['S', 'D', 'T']]
                    self.hits_inv = []
                    self.my_hits = [hit]
                cote = "terrain 1"
                leds_j1 = [f'{hit}#{self.colors[2]}' for hit in self.hits]
                leds_j2 = [f'{hit}#{self.colors[0]}' for hit in self.hits_inv]
            else:
                #swap == 3
                if hit is None:
                    self.hits = hits_j1
                    self.hits_inv = hits_j2
                    self.my_hits = hits_j1
                else:
                    self.hits_inv = []
                    self.hits = [f'{mult}{hit}' for mult in ['S', 'D', 'T']]
                    self.my_hits = [hit]
                cote = "terrain 2"
                leds_j1 = [f'{hit}#{self.colors[0]}' for hit in self.hits_inv]
                leds_j2 = [f'{hit}#{self.colors[2]}' for hit in self.hits]
            

        #### out et net
        self.hits_net = [f'{mult}{number}' for mult in ['S', 'D', 'T'] for number in net]
        self.hits_out = [f'{mult}{number}' for mult in ['S', 'D', 'T'] for number in out]

        self.leds_net = [f'{hit}#{(160,160,160)}' for hit in self.hits_net]
        self.leds_out = [f'{hit}#red' for hit in self.hits_out]

        ####
        self.logs.debug(f"game={self.nb_game} cote={cote} self.my_hits = {self.my_hits}")
        self.logs.debug(f"return {leds_j1 + leds_j2 + self.leds_bull + self.leds_out}")

        return leds_j1 + leds_j2 + self.leds_bull + self.leds_out + self.leds_net

    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        '''
        Actions done before each dart throw - for example, check if the player is allowed to play
        '''
        return_code = 0
        self.early = False
        self.free_launch = False #compte les flechettes
        #### AJOUT - recupere lID du joueur actif pour dire les score (15 ou 0-15)
        self.p_ident = players[actual_player].ident
        
        # Set score at startup
        if actual_round == 1 and player_launch == 1 and actual_player == 0:
            # Init oolumns
            for player in players:
                player.reset_rounds(self.max_round)
                for c in range(0, 7):
                    player.columns[c] = ['' , 'txt']

            try:
                self.check_handicap(players)
            except Exception as exception: # pylint: disable=broad-except
                self.logs.error(f"Handicap failed : {exception}")

            for player in players:
                # Init score
                player.points = 0
                player.targets = ''
            self.display.speech(self.phrase('{name} au service', name=players[actual_player].name), speed=self.speed)

        # Each new player
        if player_launch == 1:
            # Nouveau jeu
            if not self.tiebreak:
                for player in players:
                    player.columns[1] = [0 , 'int']
                self.pointsTB_j1 = 0
                self.pointsTB_j2 = 0

            players[actual_player].reset_darts()
            ### test pour early
            self.fleche_jouee = player_launch
            players[actual_player].round_points = 0
            players[actual_player].pre_play_score = players[actual_player].score

            self.points_j1 = 0
            self.points_j2 = 0
            self.calcul = False
            ### pour test early car compte 2x
            self.early = False

            #DMD
            self.dmd.send_text(self.phrase('{name} au service', name=players[actual_player].name))

            # Init leds
            players[actual_player].targets = self.init_leds(players, actual_player, actual_round)

        self.rpi.set_target_leds('|'.join(players[actual_player].targets))

        # gestion fleche
        self.nb_darts = 4

        #self.calcul_points(players)
        self.update_columns(players)

        # Print debug output
        self.logs.debug(self.infos)
        return return_code

    def mate_name(self, players, player_id):
        if len(players) == 2:
            return players[player_id].name
        else:
            return f'Equipe {player_id + 1}'

    def calcul_points(self, players, actual_player):

        '''
        Mise à jour des points
        '''

        message = ''
        announcement = ''

        if not self.tiebreak:
            # Maximum 5 points
            self.points_j1 = min(6, self.points_j1)
            self.points_j2 = min(6, self.points_j2)

            if self.points_j1 == 4 and self.points_j2 < 3: # J1 = jeu et J2 < 40
                # Jeu gagné pour J1
                self.points_j1 = 5
            elif self.points_j2 == 4 and self.points_j1 < 3: # J2 = jeu et j1 < 40
                # Jeu gagné pour J2
                self.points_j2 = 5

            if self.points_j1 == self.points_j2 and self.points_j1 in (0, 4):
                if self.points_j1 == 4:
                    # Egalié, on remet à 40-40
                    self.points_j1 = 3
                    self.points_j2 = 3

                score = SCORES[self.points_j1]
                for player in players:
                    player.columns[1] = [score, 'int']

            if self.points_j1 in (1, 2, 3):
                for player in players:
                    if player.ident in (0, 2):
                        player.columns[1] = [SCORES[self.points_j1], 'int']

            if self.points_j2 in (1, 2, 3):
                for player in players:
                    if player.ident in (1, 3):
                        player.columns[1] = [SCORES[self.points_j2], 'int']

            ### ADV
            if (self.points_j1 == 4 and self.points_j2 == 3) or (self.points_j1 == 5 and self.points_j2 == 4):
                if self.points_j1 == 5:
                    self.points_j1 -= 1
                    self.points_j2 -= 1
                for player in players:
                    if player.ident == 0 or player.ident == 2:
                        player.columns[1] = ['ADV' , 'txt']
                    elif player.ident in (1, 3):
                        player.columns[1] = [SCORES[self.points_j2], 'int']

            elif (self.points_j2 == 4 and self.points_j1 == 3) or (self.points_j2 == 5 and self.points_j1 == 4):
                if self.points_j2 == 5:
                    self.points_j1 -= 1
                    self.points_j2 -= 1
                for player in players:
                    if player.ident == 1 or player.ident == 3:
                        player.columns[1] = ['ADV' , 'txt']
                    elif player.ident in (0, 2):
                        player.columns[1] = [SCORES[self.points_j1], 'int']
        else:
            '''
            Tie break
            '''
            for player in players:
                if player.ident in (0, 2):
                    player.columns[1] = [self.pointsTB_j1 , 'int']
                else:
                    player.columns[1] = [self.pointsTB_j2 , 'int']

                self.dmd.send_text(f'{self.pointsTB_j1} - {self.pointsTB_j2}')

        '''
        Mise à jour des jeux
        '''

        next_game = False
        next_set = False

        if self.points_j1 >= 5 or (self.pointsTB_j1 > self.pointsTB_j2 + 1 and self.pointsTB_j1 >= 7):
            # J1 gagne le set
            self.game_j1 += 1
            next_game = True
            message = self.phrase('Jeu {name}', name=self.mate_name(players, 0))

        elif self.points_j2 >= 5 or (self.pointsTB_j2 > self.pointsTB_j1 + 1 and self.pointsTB_j2 >= 7):
            # J2 gagne le set
            self.game_j2 += 1
            next_game = True
            message = self.phrase('Jeu {name}', name=self.mate_name(players, 1))

        if self.game_j1 == self.game_j2 == 6 and not self.tiebreak:
            self.tiebreak = True
            self.dmd.send_text(self.phrase("TIEBREAK"))
            for player in players:
                player.columns[0] = ('', 'str')
            announcement = self.phrase('{name} au service', name=self.next_player(players, actual_player))
            return 1, self.phrase('TIEBREAK'), announcement
#            return 'TIEBREAK', announcement

        self.update_columns(players)

        if next_game:
            announcement = self.phrase('{name} au service', name=self.next_player(players, actual_player))
            self.nb_game += 1
            # Raz points
            self.points_j1 = 0
            self.points_j2 = 0
            self.pointsTB_j1 = 0
            self.pointsTB_j2 = 0
            self.tiebreak = False
            self.update_columns(players)
            self.swap += 1
            if self.swap == 4:
                self.swap = 0
            for player in players:
                player.columns[0] = ('', 'str')
            
            '''
            Mise à jour des sets
            '''
            if (self.game_j1 >= 6 and self.game_j1 > self.game_j2 + 1) or self.game_j1 == 7:
                next_set = True
                message = self.phrase('Manche {name}', name=self.mate_name(players, 0))
                players[0].score += 1
                if len(players) == 4:
                    players[2].score += 1
                self.sets_j1 += 1

            elif (self.game_j2 >= 6 and self.game_j2 > self.game_j1 + 1) or self.game_j2 == 7:
                next_set = True
                players[1].score += 1
                message = self.phrase('Manche {name}', name=self.mate_name(players, 1))
                if len(players) == 4:
                    players[3].score += 1
                self.sets_j2 += 1

            if players[0].score >= self.nb_set:
                message = self.phrase('Jeu, Set et Match {name}', name=players[0].name)
                self.display.speech(message, speed=self.speed)
                self.winner = 0
                self.logs.debug(message)
                return 3, None, None
            
            elif players[1].score >= self.nb_set:
                message = self.phrase('Jeu, Set et Match {name}', name=players[1].name)
                self.display.speech(message, speed=self.speed)
                self.winner = 1
                self.logs.debug(message)
                return 3, None, None
            # Joueur suivant
            #self.display.speech(message, speed=self.speed)
            if next_set:
                self.set_column += 1
                self.game_j1 = 0
                self.game_j2 = 0

            return 1, message, announcement
        elif self.tiebreak:
            if self.pointsTB_j1 == self.pointsTB_j2 == 0:
                # Ne pas prononcer le 0-0 au début du tiebreak
                return None, None, None
            ### AJOUT condition pour dire le scoreTB suivant le joueur actif (15-0 ou 0-15)
            if self.p_ident == 0 or self.p_ident == 2 :
                message = f'{self.pointsTB_j1} - {self.pointsTB_j2}'
            else :
                message = f'{self.pointsTB_j2} - {self.pointsTB_j1}'
        elif self.points_j1 != self.points_j2:
            if self.points_j1 == 4:
                message = self.phrase('Avantage {name}', name=self.mate_name(players, 0))
            elif self.points_j2 == 4:
                message = self.phrase('Avantage {name}', name=self.mate_name(players, 1))
            elif self.points_j1 in (0, 1, 2, 3) and self.points_j2 in (0, 1, 2, 3):
                ### AJOUT condition pour dire le score suivant le joueur actif (15-0 ou 0-15)
                if self.p_ident == 0 or self.p_ident == 2 :
                    message = f'{SCORES[self.points_j1]} - {SCORES[self.points_j2]}'
                else :
                    message = f'{SCORES[self.points_j2]} - {SCORES[self.points_j1]}'
            else:
                message = f'{self.pointsTB_j1} - {self.pointsTB_j2}'
        elif self.points_j1 in (1, 2, 3):
            # Egalite
            message = f'{SCORES[self.points_j1]} A'
        else:
            message = None

        #self.display.speech(message, speed=self.speed)
        return 0, message, announcement

    def next_player(self, players, actual_player):

        return players[(actual_player + 1) % len(players)].name

    def pnj_score(self, players, actual_player, computer_level, player_launch):
        """
        Intelligence Artificielle (PNJ) pour le jeu Tennis :
        - Sélectionne un chiffre cible dans le camp/côté du terrain du joueur.
        - Applique un taux de râté selon le niveau et gère les fautes (voisin, filet, out).
        """
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende du format par niveau [miss_chance, p_single, p_double] :
        #   * miss_chance : Probabilité globale de commettre une erreur/raté (%)
        #   * p_single    : Probabilité d'obtenir un Simple (S) en cas de tir réussi (%)
        #   * p_double    : Probabilité d'obtenir un Double (D) (%)
        #   * Triple résiduel : Le reste (100 - p_single - p_double) est attribué au Triple (T)
        # - Ajustement : Pour renforcer l'IA, réduis la miss_chance et augmente les multiplicateurs.
        # =========================================================================

        # Détermination des zones et des fautes (net/out) selon le paramètre 'cote'
        if self.cote:
            hits_j1 = [8, 16, 7, 19, 17, 2, 15, 10]
            hits_j2 = [14, 9, 12, 5, 1, 18, 4, 13]
            net = [11, 6]
            out = [20, 3]
        else:
            hits_j1 = [5, 12, 9, 14, 8, 16, 7, 19]
            hits_j2 = [1, 18, 4, 13, 10, 15, 2, 17]
            net = [20, 3]
            out = [11, 6]

        # Attribution du terrain selon le joueur et le swap en cours
        if actual_player in [0, 2]:
            allowed_hits = hits_j1 if self.swap in [0, 3] else hits_j2
        else:
            allowed_hits = hits_j2 if self.swap in [0, 3] else hits_j1

        # Niveaux de difficulté : [miss_chance, p_single, p_double]
        levels = [
            [60, 70, 10],  # 1 : Noob (60% de raté)
            [45, 60, 15],  # 2 : Débutant (45% de raté)
            [30, 50, 25],  # 3 : Intermédiaire (30% de raté)
            [15, 40, 30],  # 4 : Pro (15% de raté)
            [ 5, 30, 35]   # 5 : Expert (5% de raté)
        ]
        
        try:
            comp_lvl = int(computer_level)
        except (ValueError, TypeError):
            comp_lvl = 3

        lvl_idx = max(0, min(comp_lvl - 1, len(levels) - 1))
        miss_chance = levels[lvl_idx][0]
        p_single = levels[lvl_idx][1]
        p_double = levels[lvl_idx][2]

        # Choix d'un chiffre cible dans le terrain du joueur
        target_number = random.choice(allowed_hits)

        # ----------------------------------------------------
        # GESTION DU RATÉ (MISS) : Voisin, Net ou Out
        # ----------------------------------------------------
        if random.randrange(100) < miss_chance:
            miss_type = random.choice(['neighbor', 'net', 'out'])
            multi = random.choice(['S', 'S', 'S', 'D'])  # Majoritairement des simples sur les fautes
            
            if miss_type == 'net':
                miss_target = random.choice(net)
                return f"{multi}{miss_target}"
            elif miss_type == 'out':
                miss_target = random.choice(out)
                return f"{multi}{miss_target}"
            else:
                # Voisin géographique sur la cible standard
                geo_neighbors = {
                    1: [20, 18, 4], 2: [17, 15, 10], 3: [19, 17, 2], 4: [18, 13, 1], 
                    5: [20, 12, 9], 6: [10, 13, 15], 7: [19, 16, 8], 8: [16, 11, 7], 
                    9: [14, 12, 5], 10: [15, 6, 2], 11: [14, 8, 16], 12: [9, 5, 20], 
                    13: [6, 4, 11], 14: [9, 11, 16], 15: [10, 2, 6], 16: [7, 8, 11], 
                    17: [2, 3, 15], 18: [4, 1, 20], 19: [7, 3, 2], 20: [1, 5, 12]
                }
                if target_number in geo_neighbors:
                    miss_target = random.choice(geo_neighbors[target_number])
                else:
                    miss_target = random.choice(allowed_hits)
                return f"{multi}{miss_target}"

        # ----------------------------------------------------
        # TIR NORMAL RÉUSSI SUR LE TERRAIN
        # ----------------------------------------------------
        rand_val = random.randrange(100)
        if rand_val < p_single:
            multi = 'S'
        elif rand_val < p_single + p_double:
            multi = 'D'
        else:
            multi = 'T'

        return f"{multi}{target_number}"

    def best_score(self, players):
        '''
        Find the winner
        Only one player with best score
        '''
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
        '''
        Function run after each dart throw - for example, add points to player
        '''
        
        handler = self.init_handler()
        handler['speech_speed'] = self.speed

        ### test pour early
        self.fleche_jouee = player_launch
        return_code = 0 #par default même joueur

        ### retire le bandeau de ce qu on a touche
        self.show_segment = False

        ###DMD
        if player_launch == 4 or player_launch == 7:
            self.dmd.send_text(self.phrase("Nouvelle Balle"))
            
        #### AJOUT - affiche HIT
        pointsTB = 1
        if hit == 'SB' :
            points123 = 1
            points135 = 1
        elif hit == 'DB' :
            points123 = 2
            points135 = 2
        elif hit[0:1] == 'S':
            points123 = 1
            points135 = 1
        elif hit[0:1] == 'D':
            points123 = 2
            points135 = 5
        elif hit[0:1] == 'T':
            points123 = 3
            points135 = 3
        ### AJOUT  ==> ne compte pas les points si on touche SB/DB, pas compris pourquoi
        else:
            points123 = 0
            points135 = 0
            pointsTB = 0

        if players[actual_player].ident in (0, 2):
            color = 'green'
            team = 1
        else:
            color = 'blue'
            team = 2

        self.logs.debug(f"hit is {hit} / points123 = {points123} / points135 = {points135}")
        self.logs.debug(f"color is {color} / team = {team}")

        #### DMD - TOUCHE LE SEGMENT WHITE / RED
        if hit in self.hits_bull + self.hits_net:
            self.dmd.send_text(self.phrase("Faute"))
            self.display.speech(self.phrase('Feaute'), speed=self.speed)

        elif hit in self.hits_out:
            self.dmd.send_text(self.phrase("BALLE OUT"))
            self.display.speech(self.phrase('out'), speed=self.speed)

        
        if f'{hit}#{color}' in players[actual_player].targets and player_launch == 1:
            # 1ère fléchette : je joueur touche le bon segment
            # On fixe le bon segment
            players[actual_player].targets = self.init_leds(players, actual_player, actual_round, hit[1:])

            if self.tiebreak:
                if players[actual_player].ident in (0, 2):
                    self.pointsTB_j1 += 1
                else:
                    self.pointsTB_j2 += 1
                self.flecheTB_jouee += 1
            elif players[actual_player].ident in (0, 2):
                self.points_j1 += points135
            else:
                # Equipe 2, bon segment touche
                self.points_j2 += points135

            #self.display.play_sound('tennis_hit')
            players[actual_player].columns[0] = (hit[1:], 'int')

        elif player_launch == 1:
            # 1ère fléchette : je joueur ne touche pas le bon segment
            # On lui affecte un segment de son terrain au hasard

            hits = self.my_hits
            alea = random.choice(hits)
            players[actual_player].targets = self.init_leds(players, actual_player, actual_round, alea[1:])
            players[actual_player].columns[0] = (alea[1:], 'int')

            if self.tiebreak:
                if players[actual_player].ident in (0, 2):
                    self.pointsTB_j2 += 1
                else:
                    self.pointsTB_j1 += 1
                self.flecheTB_jouee += 1
            elif players[actual_player].ident in (0, 2):
                self.points_j2 += points135
            else:
                self.points_j1 += points135

            #self.display.play_sound('tennis_miss')

        else:
            # Fléchettes suivantes, le joueur touche le bon segment
            if f'{hit}#{color}' in players[actual_player].targets:
                if self.tiebreak:
                    if players[actual_player].ident in (0, 2):
                        self.pointsTB_j1 += 1
                    else:
                        self.pointsTB_j2 += 1
                    self.flecheTB_jouee += 1
                elif players[actual_player].ident in (0, 2):
                    self.points_j1 += points123
                else:
                    self.points_j2 += points123

                self.free_launch = True # ne decompte pas la flechette

                players[actual_player].targets = self.init_leds(players, actual_player, actual_round, hit[1:])
                players[actual_player].columns[0] = (hit[1:], 'int')

            else:
                # Fléchettes suivantes, le joueur ne touche pas le segement demandé
                self.free_launch = True # ne decompte pas la flechette

                players[actual_player].targets = self.init_leds(players, actual_player, actual_round)
                alea = random.choice(self.my_hits)
                players[actual_player].targets = self.init_leds(players, actual_player, actual_round, alea[1:])
                players[actual_player].columns[0] = (alea[1:], 'int')
                
                if players[actual_player].ident in (0, 2):
                    if self.tiebreak:
                        self.pointsTB_j2 += 1
                        self.flecheTB_jouee += 1
                    else:
                        self.points_j2 += points123
                elif self.tiebreak:
                    ### Forcement equipe 2
                    self.pointsTB_j1 += 1
                    self.flecheTB_jouee += 1
                else:
                    self.points_j1 += points123

        '''
        Calcul des points, mise à jour affichage, identification du gagnant
        '''
        return_code, message, announcement = self.calcul_points(players, actual_player)

        handler['return_code'] = return_code
        handler['speech'] = message
        handler['message'] = message
        handler['dmd'] = message
        handler['announcement'] = announcement

        if return_code == 0 and self.tiebreak and self.flecheTB_jouee % 2 == 1:
            # Tiebreak, le joueur 1 lance 1 flechette puis c'est au joueur 2 d'en lancer 2
            handler['return_code'] = 1

        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)

        return handler

    def update_columns(self, players):

        SETS = {
                1: (['1', '', '', '', ''], [0]),
                3: (['1', '2', '3', '', ''], [0, 2, 4]),
                5: (['1', '2', '3', '4', '5'], [0, 2, 4, 6, 8])
                }
        infos = SETS[self.set]
        for h in (0, 1, 2, 3, 4):
            self.headers[2 + h] = infos[0][h]

        for player in players:
            c = 2
            if player.ident in (0, 2):
                player.columns[self.set_column] = [self.game_j1, 'int']
            else:
                player.columns[self.set_column] = [self.game_j2, 'int']

    def check_winner(self, players):

        win_score = [(1, 1), (3, 2), (5,3)]

        for player in players:
            if (self.set, player.score) in win_score:
                return player.ident
        return None

    # ------------------------------------------------------------------ display « Moderne »
    def modern_camps(self, actual_player):
        ''' The numbers of the camp of the player who serves, those of the other camp, the net, the out '''
        if self.cote:
            first, second, net, out = [8, 16, 7, 19, 17, 2, 15, 10], [14, 9, 12, 5, 1, 18, 4, 13], [11, 6], [20, 3]
        else:
            first, second, net, out = [5, 12, 9, 14, 8, 16, 7, 19], [1, 18, 4, 13, 10, 15, 2, 17], [20, 3], [11, 6]
        # (as init_leds : the camps change at each game)
        mine = (actual_player in (0, 2) and self.swap == 0) or (actual_player not in (0, 2) and self.swap != 1)
        return (first, second, net, out) if mine else (second, first, net, out)

    def modern_points(self):
        ''' The points of the game of each side : 0, 15, 30, 40, AV (the tie break : its points) '''
        if self.tiebreak:
            return str(self.pointsTB_j1), str(self.pointsTB_j2)
        first, second = self.points_j1, self.points_j2
        advantage = self.display.lang.translate('modern-tennis-advantage')
        if first == 4 and second == 3:
            return advantage, '40'
        if second == 4 and first == 3:
            return '40', advantage
        return str(SCORES.get(min(first, 3), 0)), str(SCORES.get(min(second, 3), 0))

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Its own screen (layout_tennis) : the board of the score (the sides, the server, the games of
        each set, the points of the game), the court on the target (the camps, the net, the out, the
        number to send the ball back to), the player who serves
        '''
        lang = self.display.lang
        sides = [[index for index in range(len(players)) if index % 2 == side] for side in (0, 1)]
        sets = []
        for number in range(self.set):
            column = 2 + number
            values = []
            for side in (0, 1):
                try:
                    value = players[side].columns[column][0]
                except (IndexError, TypeError):
                    value = ''
                values.append('' if value in (None, '') or column > self.set_column else str(value))
            sets.append(values)
        points = self.modern_points()
        mine, other, net, out = self.modern_camps(actual_player)
        my_side = actual_player % 2
        thrown = [dart for dart in data['players'][actual_player].get('darts') or [] if dart]
        target = None
        if thrown and not end_of_game:
            try:
                target = int(players[actual_player].columns[0][0])
            except (TypeError, ValueError, IndexError):
                target = None
        status = []
        if self.tiebreak:
            status.append(lang.translate('modern-tennis-tiebreak'))
        elif (points[my_side] == '40' and points[1 - my_side] in ('0', '15', '30')) or points[my_side] == lang.translate('modern-tennis-advantage'):
            status.append(lang.translate('modern-tennis-game-point'))
        data.update({'layout': 'tennis',
                     'tennis': {'sides': sides, 'sets': sets, 'set_now': self.set_column - 2, 'points': list(points),
                                'server_side': my_side, 'mine': mine, 'other': other, 'net': net, 'out': out, 'target': target,
                                'status': status,
                                'names': [' / '.join(players[index].name for index in side) for side in sides]},
                     'round': lang.translate('modern-tennis-set').replace('{n}', str(self.set_column - 1)),
                     'hall': self.modern_hall(players[actual_player].name), 'hall_title': lang.translate('modern-hall')})

    def early_player_button(self, players, actual_player, actual_round):
        '''
        Next player : Le joueur adverse gagne le set
        '''

        if not self.early:
            if actual_player in (0, 2):
                if self.tiebreak:
                    self.pointsTB_j2 = max(self.pointsTB_j1 + 2, 7)
                else:
                    self.points_j2 = 4
            else:
                if self.tiebreak:
                    self.pointsTB_j1 = max(self.pointsTB_j2 + 2, 7)
                else:
                    self.points_j1 = 4

            return_code, message, announcement = self.calcul_points(players, actual_player)

            self.display.message([message], 0, None, 'middle', 'big')
            self.display.speech(message, speed=self.speed)
            self.dmd.send_text(message)

            self.early = True
            return return_code


    def post_round_check(self, players, actual_round, actual_player):
        '''
        Post round checks
        When PLAYER BUTTON is pressed on last round of last player
        '''

        if actual_round >= self.max_round and actual_player == len(players) - 1:
            # Last round, last player
            return self.best_score(players)
        return -2

    def get_score(self, player):
        '''
        Return score of player
        '''
        return player.score

    def next_set_order(self, players):
        '''
        Sort players for next set
        '''
        players.sort(key=self.get_score)

    def refresh_stats(self, players, actual_round):
        '''
        refresh players' stats
        '''
        for player in players:
            player.stats['Points Per Round'] = player.show_ppr()
            player.stats['Points Per Dart'] = player.show_ppd()

    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        A dart out of the target : a fault, as a dart out of the segment asked (worth a single) : the
        point to the other side, a new segment drawn at random. (It used points135, not defined
        here : the button stopped on an error ; and it gave the point to the one who missed.)
        '''
        self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
        if player_launch > 1:
            self.free_launch = True # ne decompte pas la flechette
        alea = random.choice(self.my_hits)
        players[actual_player].targets = self.init_leds(players, actual_player, actual_round, alea[1:])
        players[actual_player].columns[0] = (alea[1:], 'int')
        first_side = players[actual_player].ident in (0, 2)
        if self.tiebreak:
            if first_side:
                self.pointsTB_j2 += 1
            else:
                self.pointsTB_j1 += 1
            self.flecheTB_jouee += 1
        elif first_side:
            self.points_j2 += 1
        else:
            self.points_j1 += 1
        return_code, message, _announcement = self.calcul_points(players, actual_player)
        if message:
            self.display.message([message], 1500, None, 'middle', 'big')
        if return_code == 0 and self.tiebreak and self.flecheTB_jouee % 2 == 1:
            # Tiebreak, as post_dart_check : one dart then the other side
            return_code = 1
        return return_code
