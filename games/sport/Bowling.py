########## reste a faire
# SUPPRIMER STRIKE/SPARE APRES LE CALCUL
# condition calcul
# condition pour denier tour en cas de strike (+ 1 coup supplementaire)
# modifier condition STRIKE (player.strike envoie next_player 1 - pas bon)
# modifier condition STRIKE (donne 20 points qd on le fait la 1ere fois a la pplace de le faire le tour d apres)


# -*- coding: utf-8 -*-
# Game by ... LaDite
########

# Versions
# 1.00

import random
from include import cplayer
from include import cgame
#

############
# Game Variables
############
VERSION = '1.00'
OPTIONS = {'theme': 'default', 'display': 'modern', 'max_round': 10, 'master': False}
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Points Per Round': 'DESC', 'Points Per Dart': 'DESC'}
NB_DARTS = 3  # Total darts the player has to play
LOGO = 'Bowling.png'
HEADERS = ['PIST', '1', '2', '', 'Rnd', 'SPAR', 'STRK'] # Columns headers - Must be a string

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players <= 12, VERSION, 12
    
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

        #self.columns[6] = '1'
        self.character = 0
        # Each frame played ({frame: {'lane', 'balls', 'total'}}) : the score sheet of the display « Moderne »
        self.frames = {}


class Game(cgame.Game):
    """
    bowling game class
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

        self.master = options['master']

        if self.master :
            self.simple = 4
            self.double = 7
        else:
            self.simple = 5
            self.double = 9

        self.winner = None
        self.video_player = video_player

### declaration variable
        self.leds = True
        self.next = 0
        #self.score_temp = 0
        self.fleche1 = 0
        self.fleche2 = 0
        self.fleche3 = 0
        self.fleche4 = 0
        self.multiplie = 1
        self.fleche_jouee = 0
        self.bonus = 0

        #self.var = False

        self.headers[6] = "STRK"
        self.headers[5] = "SPAR"
        self.message = 'Bowling-choix'
        self.video = 0
        # Its own screen in the display « Moderne » (include/cmoderngames.py, layout_bowling)
        self.modern_own = True


    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        """
        Actions done before each dart throw - for example, check if the player is allowed to play
        """
        return_code = 0
        
        handler = self.init_handler()

        if self.leds :
            for player in players :
                hitsS = [f'S{number}#{self.colors[0]}' for number in range(1,21)]
                hitsD = [f'D{number}#{self.colors[0]}' for number in range(1,21)]
                hitsT = [f'T{number}#{self.colors[0]}' for number in range(1,21)]

                player.targets = hitsS + hitsD + hitsT

                self.leds = False

        # Set score at startup
        if actual_round == 1 and player_launch == 1 and actual_player == 0:
            try:
                self.check_handicap(players)
            except Exception as exception: # pylint: disable=broad-except
                self.logs.error(f"Handicap failed : {exception}")

            for player in players:
                # Init score
                player.score = 0
                player.choix = True
                player.ajouer = 1
                player.targets_ajouer = ''
                player.spare = False
                player.strike = False
                player.poststrike = False
                player.bonus = False
                player.double = 0
                player.triple = 0

        ### TEST POUR AFFICHER LA CASE BONUS TOUR 10
        if actual_round == self.max_round :
            self.headers[3] = '3'
        else:
            self.headers[3] = ''

        # Each new player
        if player_launch == 1:
            players[actual_player].reset_darts()

            ### test pour early
            self.fleche_jouee = player_launch

            players[actual_player].choix = True

            players[actual_player].round_points = 0
            players[actual_player].pre_play_score = players[actual_player].score

            self.fleche1 = 0
            self.fleche2 = 0
            self.fleche3 = 0
            self.fleche4 = 0

            self.message = 'Bowling-choix'
            self.display.message([self.display.lang.translate(self.message)], 500, None, 'middle', 'big')
            handler['message'] = self.message

            #Reset display Table
            players[actual_player].columns = []

            # Clean all next boxes
            for i in range(0,7):
                players[actual_player].columns.append(['', 'int'])

            if actual_round == 1 and actual_player == 0:
                for player in players:
                    player.reset_rounds(self.max_round)

        if players[actual_player].poststrike :
            players[actual_player].strike = True
            #self.var = False

        if players[actual_player].poststrike :
            players[actual_player].columns[6] = ['bowling_strike', 'image']
            players[actual_player].columns[5] = ['bowling_nospare', 'image']
            players[actual_player].poststrike = False
            self.next = 1

        if not players[actual_player].bonus :
            self.nb_darts = 3

        # Clean next boxes
        for i in range(player_launch - 1,self.nb_darts):
            players[actual_player].columns[i] = ('', 'int')

### SIMPLE VERIFICATION - A EFFACER
        print('')
        print('PRE DART')
        print('PHASE CHIFFRE A JOUER')
        print('player.choix doit etre false')
        print(players[actual_player].choix)
        print('player.ajouer doit etre different de 0')
        print(players[actual_player].ajouer)
        print('player.target_ajouer est ')
        print(players[actual_player].targets_ajouer)
        print('spare est en ')
        print(players[actual_player].spare)
        print('strike est en ')
        print(players[actual_player].strike)
        print('fleche2 = ')
        print(self.fleche2)
        print('fleche3 = ')
        print(self.fleche3)
        print('multiple = ')
        print(self.multiplie)
        print('')
        print('')
        print('bonus est en ')
        print(players[actual_player].bonus)
        ### test pour voir contenu de self.double
        print ('players[actual_player].double - pre dart')
        print(players[actual_player].double)
        print('tour en cours')
        print(actual_round)

        if players[actual_player].choix :
            print('CHOISI UNE PISTE')
            self.rpi.set_target_leds('|'.join(players[actual_player].targets))
        else:
            print('PISTE CHOISIE')
            print('target a jouer')
            print(players[actual_player].targets_ajouer)
            self.rpi.set_target_leds(players[actual_player].targets_ajouer)

### AFFICHE STRIKE OU SPARE OU RIEN
        if players[actual_player].spare :
            players[actual_player].columns[5] = ['bowling/bowling-check', 'image']
            #players[actual_player].columns[6] = ['bowling/bowling_nostrike', 'image']
            #self.multiplie = 2
        elif players[actual_player].strike :
            players[actual_player].columns[6] = ['bowling/bowling-check', 'image']
            #players[actual_player].columns[5] = ['bowling/bowling_nospare', 'image']
            players[actual_player].spare = False
            #self.multiplie = 2
        #else:
            #players[actual_player].columns[6] = ['bowling_nostrike', 'image']
            #players[actual_player].columns[5] = ['bowling_nospare', 'image']
            #self.multiplie = 1

### TEST SUR STRIKE CONSECUTIF
        if players[actual_player].double in (2,3):##and actual_round != self.max_round:
            self.bonus = 10
        elif actual_round == self.max_round:
            self.bonus = 10
        else:
            self.bonus = 0

        if players[actual_player].double > 3 :
            players[actual_player].double = 0
            print(' ligne 238 - bonus double = 0')
            print (players[actual_player].double)

        # Print debug output
        self.logs.debug(self.infos)
        handler['return_code'] = return_code
        return handler
        #return return_code

    def pnj_score(self, players, actual_player, computer_level, player_launch):
        """
        Intelligence Artificielle (PNJ) pour le jeu Bowling :
        - Gère la 1ère fléchette pour le choix de la piste parmi les cibles disponibles.
        - Mémorise la piste choisie et y concentre les tirs pour les fléchettes suivantes.
        - Gère les 5 niveaux de difficulté avec les taux d'erreur, simple, double et triple.
        """
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende du format par niveau : [miss_chance, simple_chance, double_chance, triple_chance]
        #   * miss_chance   : Probabilité de rater (retourne 'MISSDART') (%)
        #   * simple_chance : Probabilité d'obtenir un Simple (S) (%)
        #   * double_chance : Probabilité d'obtenir un Double (D) (%)
        #   * triple_chance : Probabilité résiduelle pour obtenir un Triple (T) (%)
        # - Ajustement : Pour renforcer l'IA, réduis miss_chance et augmente les multiplicateurs.
        # =========================================================================

        # Niveaux de difficulté : [miss_chance, simple_chance, double_chance, triple_chance]
        levels = [
            [50, 40,  8,  2],  # Niveau 1 (Noob) : 50% miss, 40% simple, 8% double, 2% triple
            [35, 50, 10,  5],  # Niveau 2 (Débutant) : 35% miss, 50% simple, 10% double, 5% triple
            [15, 60, 15, 10],  # Niveau 3 (Intermédiaire) : 15% miss, 60% simple, 15% double, 10% triple
            [ 5, 65, 20, 10],  # Niveau 4 (Pro) : 5% miss, 65% simple, 20% double, 10% triple
            [ 0, 70, 20, 10]   # Niveau 5 (Expert) : 0% miss, 70% simple, 20% double, 10% triple
        ]
        
        try:
            comp_lvl = int(computer_level)
        except (ValueError, TypeError):
            comp_lvl = 3

        lvl_idx = max(0, min(comp_lvl - 1, len(levels) - 1))
        miss_chance = levels[lvl_idx][0]
        p_simple = levels[lvl_idx][1]
        p_double = levels[lvl_idx][2]
        # Le reste est attribué au triple

        current_player = players[actual_player]

        # FLÉCHETTE 1 : Choix de la piste
        if player_launch == 1 or getattr(current_player, 'choix', True):
            # Si le PNJ rate sa sélection de piste (miss)
            if random.randrange(100) < miss_chance:
                current_player.darts_thrown += 1
                return 'MISSDART'
            
            # Récupère les pistes disponibles dans les cibles du joueur
            available_tracks = []
            for t in current_player.targets:
                if t.startswith('S'):
                    # Extrait le numéro après le 'S' et avant le '#'
                    track_num = t.split('#')[0][1:]
                    if track_num not in available_tracks:
                        available_tracks.append(track_num)
            
            if available_tracks:
                chosen_track = random.choice(available_tracks)
                # Sauvegarde la piste choisie pour que le PNJ s'y tienne aux fléchettes 2 et 3
                current_player.pnj_track = chosen_track
                return f'S{chosen_track}'
            else:
                return 'S20'

        # FLÉCHETTE 2, 3 (ou 4 pour le tour 10) : Tir sur la piste choisie
        target_track = getattr(current_player, 'pnj_track', '20')

        # Gestion du raté sur la piste
        if random.randrange(100) < miss_chance:
            current_player.darts_thrown += 1
            return 'MISSDART'

        # Choix du multiplicateur selon les probabilités du niveau
        rand_val = random.randrange(100)
        if rand_val < p_simple:
            multi = 'S'
        elif rand_val < p_simple + p_double:
            multi = 'D'
        else:
            multi = 'T'

        return f'{multi}{target_track}'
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
        # The darts of the volley, for the display « Moderne » (the game does not record them : add_dart
        # stays out, its statistics unchanged)
        if player_launch == 1:
            players[actual_player].modern_hits = []
        players[actual_player].modern_hits = (getattr(players[actual_player], 'modern_hits', []) + [hit])[:4]
         
        ### test pour early
        self.fleche_jouee = player_launch

        # Play DMD animation
        if super().play_show(players[actual_player].darts, hit, play_special=False):
            self.display.sound_for_touch(hit)

### CHOIX DE LA PISTE
        if f'{hit}#green' in players[actual_player].targets and players[actual_player].choix and player_launch == 1:
            try :
                while True :
                    players[actual_player].targets.remove(f'S{hit[1:]}#green')
                    players[actual_player].targets.remove(f'D{hit[1:]}#green')
                    players[actual_player].targets.remove(f'T{hit[1:]}#green')

                    print('LA PISTE A ETE SELECTIONNEE')
                    print(players[actual_player].targets_ajouer)

                    players[actual_player].targets_ajouer = f'S{hit[1:]}#green|D{hit[1:]}#green|T{hit[1:]}#green'

                    players[actual_player].choix = False
            except:
                    print('pas trouve le segment - PASS')

                    pass

            ### ON MET 0 AU SCORE CAR C EST LE TIR DU CHOIX DE LA PISTE
            print('score a 0 car fleche1 (choix de la piste)')
            score = 0
            self.fleche1 = 0
            #self.display.play_sound('bowling-choix')
            handler['sound'] = 'bowling-choix'
            players[actual_player].choix = False

        ### si ne touche pas la cible
        elif players[actual_player].choix == False :
            score = 0
        else:
            score = 0
            self.fleche1 = 0

            #self.display.play_sound('bowling-miss')
            handler['sound'] = 'bowling-miss'
            self.message = 'Bowling-miss'
            #self.display.message([self.display.lang.translate(self.message)], 500, None, 'middle', 'big')
            handler['message'] = self.message
            self.next = 1

# ~ ### PHASE CHIIFRRE A JOUER
        if players[actual_player].ajouer != 0 and not players[actual_player].choix :
### TOUCHE LE SEGMENT CHOISI
                if f'{hit}#green' in players[actual_player].targets_ajouer :

                        print('')
                        print('postdart')
                        print('player.strike')
                        print (players[actual_player].strike)
                        print('player_launch')
                        print(player_launch)
                        print('')
### FLECHE 2
                        if player_launch == 2 :
                                print('')
                                print ('FLECHE 2')
                                print('')

                                if (hit[:1]) == 'S' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        self.fleche2 = self.simple  ##4
                                        print('')
                                        print('score fleche 2')
                                        print(self.fleche2)
                                        print('')
                                        #self.display.play_sound('bowling-4quilles')
                                        handler['sound'] = 'bowling-4quilles'
                                        #players[actual_player].double = 0

                                elif (hit[:1]) == 'D' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        self.fleche2 = self.double  ##7
                                        print('')
                                        print('score fleche 2')
                                        print(self.fleche2)
                                        print('')
                                        #self.display.play_sound('bowling-7quilles')
                                        handler['sound'] = 'bowling-7quilles'
                                        #players[actual_player].double = 0

                                elif (hit[:1]) == 'T' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        ###
                                        if players[actual_player].spare :
                                                self.fleche2 = 10 * 2
                                                ### passe strike en true
                                                players[actual_player].poststrike = True
                                                players[actual_player].spare = False
                                                print('')
                                                print('score fleche 2')
                                                print(self.fleche2)
                                                print('')
                                                #self.display.play_sound('bowling-strike')
                                                handler['sound'] = 'bowling-strike'
                                                #self.dmd.send_text("STRIKE", sens=None, iteration=None)
                                                handler['dmd'] = 'STRIKE'
                                        else:
                                                self.fleche2 = 10
                                                ### passe strike en true
                                                players[actual_player].poststrike = True
                                                players[actual_player].spare = False
                                                print('')
                                                print('score fleche 2')
                                                print(self.fleche2)
                                                print('')
                                                #self.display.play_sound('bowling-strike')
                                                handler['sound'] = 'bowling-strike'
                                                #self.dmd.send_text("STRIKE", sens=None, iteration=None)
                                                handler['dmd'] = 'STRIKE'

                                        #players[actual_player].double += 1
                                        #print(' ligne 395 - bonus double +1 (car triple voir si pas doublon avec playerlaunch 2 = 10')
                                        #print (players[actual_player].double)

#### FLECHE 3
                        if player_launch == 3 :
                                print('')
                                print ('FLECHE 3')
                                print('')

                                if (hit[:1]) == 'S' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        self.fleche3 = self.simple ###4
                                        print('')
                                        print('score fleche 3')
                                        print(self.fleche3)
                                        print('')
                                        #self.display.play_sound('bowling-4quilles')
                                        handler['sound'] = 'bowling-4quilles'
                                        #players[actual_player].double = 0

                                elif (hit[:1]) == 'D' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        self.fleche3 = self.double ###7
                                        print('')
                                        print('score fleche 3')
                                        print(self.fleche3)
                                        print('')
                                        #self.display.play_sound('bowling-7quilles')
                                        handler['sound'] = 'bowling-7quilles'
                                        #players[actual_player].double = 0

                                elif (hit[:1]) == 'T' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        self.fleche3 = 10
                                        print('')
                                        print('score fleche 3')
                                        print(self.fleche3)
                                        print('')
                                        #self.display.play_sound('bowling-spare')
                                        handler['sound'] = 'bowlingspare'
                                        #self.dmd.send_text("SPARE", sens=None, iteration=None)
                                        handler['dmd'] = 'SPARE'
                                        #players[actual_player].double += 1

### CALCUL DU SCORE
                        if player_launch == 1 :
                                score_temporaire = 0

                        if player_launch == 2 :
                                if not players[actual_player].spare and not players[actual_player].strike :
                                        score_temporaire = self.fleche2

                                elif players[actual_player].spare and not players[actual_player].strike :
                                        score_temporaire = (self.fleche2 * 2)

                                elif players[actual_player].strike and not players[actual_player].spare :
                                        score_temporaire = (self.fleche2 * 2)
                                ### si on ne touche pas
                                else:
                                        score_temporaire = 0

                        if player_launch == 3 :
                                if not players[actual_player].spare and not players[actual_player].strike :
                                        score_temporaire = self.fleche3
                                        print('playerlaunch = 3 et player_strike = false')
                                        if (self.fleche2 + self.fleche3) > 10 :
                                                ttt = 10 - self.fleche2
                                                score_temporaire = ttt
                                                self.fleche3 = ttt
                                                print('fleche 3 = ttt soit 6 pour le test')

                                elif players[actual_player].spare and not players[actual_player].strike :
                                        score_temporaire = self.fleche3
                                        print('playerlaunch = 3 et player_spare = true - strike = false')
                                        if (self.fleche2 + self.fleche3) > 10 :
                                                ttt = 10 - self.fleche2
                                                score_temporaire = ttt
                                                self.fleche3 = ttt
                                                #if players[actual_player].double == 2 :
                                                #        self.message = 'Bowling-double-strike'
                                                #        self.display.message([self.display.lang.translate(self.message)], 500, None, 'middle', 'big')

                                        if self.fleche2 == 10 and self.fleche3 == 10 :
                                                score_temporaire = self.fleche3 * 2
                                                #if players[actual_player].double == 2 :
                                                #        self.message = 'Bowling-double-strike'
                                                #        self.display.message([self.display.lang.translate(self.message)], 500, None, 'middle', 'big')

                                elif players[actual_player].strike and not players[actual_player].spare :
                                        print('playerlaunch = 3 et player_strike = true')
                                        score_temporaire = (self.fleche3 * 2)
                                        if (self.fleche2 + self.fleche3) > 10 and (self.fleche2 + self.fleche3) < 20:
                                                ttt = 10 - self.fleche2
                                                score_temporaire = ttt * 2
                                                self.fleche3 = ttt
                                                #if players[actual_player].double == 2 :
                                                #        self.message = 'Bowling-double-strike'
                                                #        self.display.message([self.display.lang.translate(self.message)], 500, None, 'middle', 'big')

                                ### si on touche pas
                                else:
                                        print('print pas de points en fleche 3 car pas condition ')
                                        score_temporaire = 0

                          ### test sur bonus
                        if player_launch == 4 and players[actual_player].bonus :
                                print('')
                                print ('FLECHE 4')
                                print('')
                                if (hit[:1]) == 'S' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        self.fleche4 = self.simple ###* 2 ###4 * 2
                                        print('')
                                        print('score fleche 4')
                                        print(self.fleche4)
                                        print('')
                                        #self.display.play_sound('bowling-4quilles')
                                        handler['sound'] = 'bowling-4quilles'
                                        score_temporaire = self.fleche4 * 2
                                        players[actual_player].bonus = False
                                        players[actual_player].strike = False
                                        players[actual_player].spare = False

                                elif (hit[:1]) == 'D' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        self.fleche4 = self.double ###* 2  ###7 * 2
                                        print('')
                                        print('score fleche 4')
                                        print(self.fleche4)
                                        print('')
                                        #self.display.play_sound('bowling-7quilles')
                                        handler['sound'] = 'bowling-7quilles'
                                        score_temporaire = self.fleche4 * 2
                                        players[actual_player].bonus = False
                                        players[actual_player].strike = False
                                        players[actual_player].spare = False

                                elif (hit[:1]) == 'T' in players[actual_player].targets_ajouer and not players[actual_player].choix:
                                        self.fleche4 = 10 ###* 2
                                        print('')
                                        print('score fleche 4')
                                        print(self.fleche4)
                                        print('')
                                        #self.display.play_sound('bowling-spare')
                                        handler['sound'] = 'bowling-spare'
                                        score_temporaire = self.fleche4 * 2
                                        players[actual_player].bonus = False
                                        players[actual_player].strike = False
                                        players[actual_player].spare = False

                        else:

                                self.next = 1

### TEST SUR AJOUT BONUS STRIKE CONS
                        if players[actual_player].double >= 2 :
                                #if players[actual_player].double == 2 :
                                #        self.message = 'Bowling-double-strike'
                                #        self.display.message([self.display.lang.translate(self.message)], 500, None, 'middle', 'big')
                                #elif players[actual_player].double == 3 :
                                #        self.message = 'Bowling-triple-strike'
                                #        self.display.message([self.display.lang.translate(self.message)], 500, None, 'middle', 'big')
                                score = score_temporaire ###+ self.bonus
                                print ('a enlever la condition')

                        else:
                                score = score_temporaire

                        ### pour determiner si on passe au joueur suivant
                        self.next = 0

                #### SI NE TOUCHE PAS LE SEGMENT
                else:
                        print('')
                        print('score = 0 car pas touche ce qu on demander - else')
                        print ('segment touche - ELSE')
                        print (hit+'#green')
                        ### si on rate, on remet player.double = 0
                        players[actual_player].double = 0
                        score = 0


                #### test sur round 10
                if actual_round == self.max_round :
                    if self.fleche2 + self.fleche3 == 20:
                        print('4 fleches double strike')
                        self.nb_darts = 4
                        players[actual_player].bonus = True
                    elif self.fleche2 + self.fleche3 == 10:
                        print('4 fleches spare')
                        self.nb_darts = 4
                        players[actual_player].bonus = True
                    else:
                        print('3 fleches')
                        self.nb_darts = 3
                        players[actual_player].bonus = False

        ### pour determiner si on passe au joueur suivant selon ce qu on a touche
        return_code = self.next

        ###  supprimer pour retirer le bug 4 fleches (ne sert pas apparemment)
        '''
        if player_launch == 1 and not players[actual_player].choix:
            players[actual_player].add_dart(actual_round, player_launch, hit[1::], hit_value=0)
        elif score == 0:
            players[actual_player].add_dart(actual_round, player_launch, '', hit_value=0)
        elif players[actual_player].spare:
            players[actual_player].add_dart(actual_round, player_launch, '/', hit_value=0)
        elif players[actual_player].strike:
            players[actual_player].add_dart(actual_round, player_launch, 'X', hit_value=0)
        '''

        if player_launch == 1 :
            if hit[1:] == 'B':
                players[actual_player].columns[0] = (hit[1:], 'txt')
                self.modern_frame(players[actual_player], actual_round, player_launch)
                return 1
            else:
                players[actual_player].columns[0] = (hit[1:], 'int')

### determine si spare ouu strike ou rien
        if player_launch == 2 :
            if self.fleche2 == 10 :
                players[actual_player].double += 1

        if player_launch == 3 :
            if self.fleche2 + self.fleche3 == 10 :
                players[actual_player].spare = True
                #self.dmd.send_text("SPARE", sens=None, iteration=None)
                handler['dmd'] = 'SPARE'

        if player_launch == 3 :
            if self.fleche2 + self.fleche3 == 20 and not players[actual_player].spare :
                players[actual_player].poststrike = True
                #self.dmd.send_text("STRIKE", sens=None, iteration=None)
                handler['dmd'] = 'STRIKE'
                players[actual_player].double += 1

        if player_launch == 3 :
            if self.fleche2 + self.fleche3 < 10 :
                players[actual_player].spare = False
                players[actual_player].poststrike = False
                players[actual_player].double = 0

        if players[actual_player].strike and not players[actual_player].bonus and player_launch == 3 :
                if players[actual_player].double == 2 or players[actual_player].double == 3 :

                        if actual_round != self.max_round:
                                self.bonus = 10
                        elif actual_round == self.max_round:
                                self.bonus = 10
                        else:
                                self.bonus = 0

                        if players[actual_player].double == 0 :
                                self.message = 'A effacer double= 0'
                                #self.display.message([self.display.lang.translate(self.message)], 1000, None, 'middle', 'big')
                                handler['message'] = self.message
                                score += self.bonus

                        if players[actual_player].double == 2 :
                                self.message = 'Bowling-double-strike'
                                if self.bonus == 10 :
                                        #self.display.message([self.display.lang.translate(self.message)], 1000, None, 'middle', 'big')
                                        handler['message'] = self.message
                                score += self.bonus

                        if players[actual_player].double == 3 :
                                self.message = 'Bowling-triple-strike'
                                if self.bonus == 10 :
                                        #self.display.message([self.display.lang.translate(self.message)], 1000, None, 'middle', 'big')
                                        handler['message'] = self.message
                                score += self.bonus


                        print('ligne 580 - bonus double =')
                        print(players[actual_player].double)
                        if players[actual_player].double > 3 :
                                players[actual_player].double = 0

                players[actual_player].score += score
                players[actual_player].round_points += score
                players[actual_player].points += score
                players[actual_player].strike = False

        ### test round 10
        elif players[actual_player].strike and players[actual_player].bonus and player_launch == 3 :
                if players[actual_player].double == 2 or players[actual_player].double == 3 :

                        if actual_round != self.max_round:
                                self.bonus = 10
                        elif actual_round == self.max_round:
                                self.bonus = 10
                        else:
                                self.bonus = 0

                        if players[actual_player].double == 0 :
                                self.message = 'A effacer double= 0'
                                #self.display.message([self.display.lang.translate(self.message)], 1000, None, 'middle', 'big')
                                handler['message'] = self.message
                                score += self.bonus

                        if players[actual_player].double == 2 :
                                self.message = 'Bowling-double-strike'
                                if self.bonus == 10 :
                                        #self.display.message([self.display.lang.translate(self.message)], 1000, None, 'middle', 'big')
                                        handler['message'] = self.message
                                score += self.bonus

                        if players[actual_player].double == 3 :
                                self.message = 'Bowling-triple-strike'
                                if self.bonus == 10 :
                                        #self.display.message([self.display.lang.translate(self.message)], 1000, None, 'middle', 'big')
                                        handler['message'] = self.message
                                score += self.bonus

                        print('ligne 592 - bonus double =')
                        print(players[actual_player].double)
                        if players[actual_player].double > 3 :
                            players[actual_player].double = 0
                players[actual_player].score += score
                players[actual_player].round_points += score
                players[actual_player].points += score


        else:
                if players[actual_player].double == 2 or players[actual_player].double == 3 :

                        if actual_round != self.max_round and player_launch > 1:
                            self.bonus = 10
                        elif actual_round == self.max_round :
                            self.bonus = 10
                        else:
                            self.bonus = 0

                        if players[actual_player].double == 0 :
                                self.message = 'A effacer double= 0'
                                #self.display.message([self.display.lang.translate(self.message)], 500, None, 'middle', 'big')
                                handler['message'] = self.message
                                score += self.bonus

                        if players[actual_player].double == 2 :
                                self.message = 'Bowling-double-strike'
                                if self.bonus == 10 :
                                        #self.display.message([self.display.lang.translate(self.message)], 1000, None, 'middle', 'big')
                                        handler['message'] = self.message
                                score += self.bonus

                        if players[actual_player].double == 3 :
                                self.message = 'Bowling-triple-strike'
                                if self.bonus == 10 :
                                        #self.display.message([self.display.lang.translate(self.message)], 1000, None, 'middle', 'big')
                                        handler['message'] = self.message
                                score += self.bonus

                        print('ligne 604 - bonus double =')
                        print(players[actual_player].double)
                        if players[actual_player].double > 3 :
                                players[actual_player].double = 0

                players[actual_player].score += score
                players[actual_player].round_points += score
                players[actual_player].points += score

        # Store total for the round in column 6 (start from 0)
        players[actual_player].columns[4] = (players[actual_player].round_points, 'int')
        # Calculate average and display in column 7

        # Record total dart thrown, total hits (S=1, D=2, T=3) and refresh players stats
        players[actual_player].darts_thrown += 1
        players[actual_player].increment_hits(hit)
        self.refresh_stats(players, actual_round)

## AFFICHE STRIKE OU SPARE OU RIEN
        if players[actual_player].spare:
            players[actual_player].columns[5] = ['bowling_spare', 'image']
            players[actual_player].columns[6] = ['bowling_nostrike', 'image']

        elif players[actual_player].strike:
            players[actual_player].columns[6] = ['bowling_strike', 'image']
            players[actual_player].columns[5] = ['bowling_nospare', 'image']
            players[actual_player].spare = False
        else:
            players[actual_player].columns[6] = ['bowling_nostrike', 'image']
            players[actual_player].columns[5] = ['bowling_nospare', 'image']

        if players[actual_player].poststrike:
            players[actual_player].columns[6] = ['bowling_strike', 'image']
            players[actual_player].columns[5] = ['bowling_nospare', 'image']
            #passe ou non au joueur suivant selon si on est au 10eme tour
            if actual_round == self.max_round:
                self.next = 0
            else:
                self.next = 1

        #### TEST A EFFACER
        print('')
        print('fleche2')
        print(self.fleche2)
        print('fleche3')
        print(self.fleche3)
        print('calcul de fleche 2 + fleche3 avant affichage image ')
        a = self.fleche2 + self.fleche3
        print(a)
        print('')
        ### test pour voir contenu de self.double
        print ('players[actual_player].double - post dart')
        print(players[actual_player].double)
        print('tour en cours')
        print(actual_round)

        # Affiche ce qui a ete touche avec la fleche2 dans la colonne 2
        if self.fleche2 >= 1 and self.fleche2 <= 9:
                players[actual_player].columns[1] = [f'bowling/bowling-{self.fleche2}', 'image']

        elif self.fleche2 == 10 :
                players[actual_player].columns[1] = ['bowling/bowling-strike', 'image']
                players[actual_player].columns[6] = ['bowling_strike', 'image']

        elif self.fleche2 == 0 :
                players[actual_player].columns[1] = ['bowling/bowling-0', 'image']
                #self.display.play_sound('bowling-miss')
                handler['sound'] = 'bowling-miss'

        # Affiche ce qui a ete touche avec la fleche3 dans la colonne 3
        if self.fleche3 >= 1 and self.fleche3 <= 9:
                players[actual_player].columns[2] = [f'bowling/bowling-{self.fleche3}', 'image']

        if self.fleche3 == 10:
            if actual_round == self.max_round: ###and not players[actual_player].bonus and not players[actual_player].strike :
                players[actual_player].columns[2] = ['bowling/bowling-strike', 'image']
            else:
                players[actual_player].columns[2] = ['bowling/bowling-spare', 'image']

        if self.fleche2 + self.fleche3 == 10:
            if self.fleche3 != 0 :
                players[actual_player].columns[2] = ['bowling/bowling-spare', 'image']
            else:
                players[actual_player].columns[2] = ['', 'txt']

        if self.fleche3 == 0:
            if self.fleche2 == 10:
                players[actual_player].columns[1] = ['bowling/bowling-strike', 'image']
            elif self.fleche2 == 20:
                players[actual_player].columns[1] = ['bowling/bowling-strike', 'image']
                players[actual_player].columns[2] = ['', 'txt']
            else:
                players[actual_player].columns[2] = ['bowling/bowling-0', 'image']
                #self.display.play_sound('bowling-miss')
                handler['sound'] = 'bowling-miss'

        if players[actual_player].spare :
                players[actual_player].columns[2] = ['bowling/bowling-spare', 'image']

        ###  test bonus - tour 10
        # Affiche ce qui a ete touche avec la fleche2 dans la colonne 4
        if self.fleche4 >= 1 and self.fleche4 <= 9:
                players[actual_player].columns[3] = [f'bowling/bowling-{self.fleche4}', 'image']

        if self.fleche4 == 10 :
                print('ligne 750')
                players[actual_player].columns[3] = ['bowling/bowling-strike', 'image']

        if self.fleche4 == 0 and actual_round == self.max_round and player_launch > 3 :
                players[actual_player].columns[3] = ['bowling/bowling-0', 'image']
                #self.display.play_sound('bowling-miss')
                handler['sound'] = 'bowling-miss'

        elif self.fleche4 == 0 and actual_round != self.max_round and player_launch != 4 :
                players[actual_player].columns[3] = ['', 'txt']

### pour determiner si on passe au joueur suivant selon ce qu on a touche
        return_code = self.next
        self.modern_frame(players[actual_player], actual_round, player_launch)

        # Check for end of game (no more rounds to play)
        if player_launch == self.nb_darts and actual_round >= self.max_round \
                and actual_player == len(players) - 1:
            winner = self.best_score(players)
            if winner >= 0:
                self.winner = winner
                return_code = 3
            else:
                # No winner : last round reached
                return_code = 2
                
        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)
        handler['return_code'] = return_code
        return handler

        #return return_code

    # ------------------------------------------------------------------ display « Moderne »
    def modern_frame(self, player, actual_round, player_launch):
        '''
        The frame as it stands after a dart : its lane (None : not chosen), the pins of each ball
        thrown, the score of the player
        '''
        lane = None
        if not player.choix:
            try:
                lane = int(player.columns[0][0])
            except (TypeError, ValueError, IndexError):
                lane = None
        balls = [self.fleche2, self.fleche3, self.fleche4][:max(0, min(3, player_launch - 1))] if lane is not None else []
        player.frames[actual_round] = {'lane': lane, 'balls': balls, 'total': player.score}

    @staticmethod
    def modern_balls(balls):
        ''' The marks of a frame : X a strike, / a spare, - nothing knocked down '''
        marks = []
        for index, pins in enumerate(balls):
            if pins >= 10:
                marks.append('X')
            elif index == 1 and balls[0] < 10 and balls[0] + pins >= 10:
                marks.append('/')
            else:
                marks.append(str(pins) if pins else '-')
        return marks

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Its own screen (layout_bowling) : the lane and the pins of the frame, what each ring knocks
        down, the lanes left, the score sheet of each player (10 frames shown, the first ones summed
        up beyond), the records of the borne
        '''
        lang = self.display.lang
        player = players[actual_player]
        for entry, someone in zip(data['players'], players):
            frames = {}
            for number, frame in getattr(someone, 'frames', {}).items():
                marks = self.modern_balls(frame['balls'])
                label = 'strike' if marks[:1] == ['X'] else 'spare' if marks[1:2] == ['/'] else ''
                frames[number] = {'marks': marks, 'total': frame['total'], 'label': lang.translate(f'modern-bowling-{label}') if label else ''}
            entry['frames'] = frames
        frame = getattr(player, 'frames', {}).get(actual_round) if not end_of_game else None
        # (his darts of this volley : none yet at the start of his turn, the frame of this number is then
        # that of an earlier turn of nobody)
        thrown = list(getattr(player, 'modern_hits', []))[:self.nb_darts] if frame is not None else []
        data['players'][actual_player]['darts'] = thrown + [None] * max(0, 3 - len(thrown))
        lane, balls = None, []
        if frame is not None and thrown:
            lane, balls = frame['lane'], frame['balls']
        down = min(10, sum(balls[:2])) if balls and balls[0] < 10 else (10 if balls else 0)
        simple, double = self.simple, self.double
        # (« S = 5 » : what a simple knocks down ; « S5 » read as the segment to aim at)
        if lane is None:
            sign, items = lang.translate('modern-bowling-choose'), []
        elif not balls:
            sign = lang.translate('modern-bowling-first')
            items = [(f'S = {simple}', (30, 110, 230)), (f'D = {double}', (0, 160, 70)), ('T = X', (255, 200, 0))]
        elif len(balls) == 1 and balls[0] < 10:
            left = 10 - balls[0]
            sign = lang.translate('modern-bowling-spare-left').replace('{n}', str(left))
            items = [(f'S = {min(simple, left)}', (30, 110, 230)), (f'D = {min(double, left)}', (0, 160, 70)), ('T = /', (255, 200, 0))]
        else:
            sign = lang.translate('modern-bowling-bonus')
            items = [(f'S = {simple}', (30, 110, 230)), (f'D = {double}', (0, 160, 70)), ('T = X', (255, 200, 0))]
        # (the bonus ball of the last frame : a fourth dart)
        if self.nb_darts > 3:
            data['players'][actual_player]['darts'] = thrown + [None] * max(0, self.nb_darts - len(thrown))
        targets = getattr(player, 'targets', None)
        free = [number for number in range(1, 21) if targets is None or f'S{number}#green' in targets]
        data.update({'layout': 'bowling',
                     'bowling': {'frame': max(1, min(int(actual_round), self.max_round)), 'frames': self.max_round, 'lane': lane,
                                 'down': down, 'sign': sign, 'items': items, 'free': free,
                                 'pins_text': lang.translate('modern-bowling-pins').replace('{n}', str(down)) if lane is not None
                                 else '' if end_of_game else lang.translate('modern-bowling-choose-short')},
                     'round': lang.translate('modern-bowling-round').replace('{n}', str(actual_round)).replace('{max}', str(self.max_round)),
                     'hall': self.modern_hall(player.name),
                     'hall_title': lang.translate('modern-hall')})

    def early_player_button(self, players, actual_player, actual_round):
        ### a faire
        #print('early - player_launch = ')
        #print(player_launch)
        print('early - self.fleche_jouee = ')
        print(self.fleche_jouee)

        if self.fleche_jouee in (0, 1):
            players[actual_player].columns[1] = ['bowling/bowling-0', 'image']
        if self.fleche_jouee in (0, 1, 2):
            players[actual_player].columns[2] = ['bowling/bowling-0', 'image']
            self.display.play_sound('bowling-miss')

        self.display.message([self.display.lang.translate('Bowling-miss')], 1000, None, 'middle', 'big')
        return 1
        
    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        players[actual_player].columns[player_launch+1] = ('MISS', 'str')
        self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
        # Display « Moderne » : the miss in its place among the darts of the volley, and the ball that
        # knocked nothing down (« - ») on the score sheet ; neither was shown
        player = players[actual_player]
        if player_launch == 1:
            player.modern_hits = []
        player.modern_hits = (getattr(player, 'modern_hits', []) + ['MISS'])[:4]
        if player_launch in (2, 3, 4):
            setattr(self, f'fleche{player_launch}', 0)
        self.modern_frame(player, actual_round, player_launch)

    def post_round_check(self, players, actual_round, actual_player):
        """
        Post round checks
        When PLAYER BUTTON is pressed on last round of last player
        """

        if actual_round >= self.max_round and actual_player == len(players) - 1:
            # Last round, last player
            return self.best_score(players)
        return -2

    def get_winner(self, players):
        """
        Sudden death option :
        After each round, the winner is the last alive player
        """
        nb_winner = 0
        for i in range(0, len(players)):
            if players[i].alive:
                winner = i
                nb_winner += 1

        if nb_winner == 1:
            return winner
        return None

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
