# -*- coding: utf-8 -*-
# Game by ... David !
########
import subprocess
import random
from include import cplayer
from include import cgame
#

############
# Game Variables
############
OPTIONS = {'display': 'modern', 'theme': 'default', 'max_round': 20, 'master': True, 'reverse': True}
# The display : Classique or Moderne (its own screen : layout_pursuit of include/cmoderngames.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
# Dictionary of stats and display order (For example : Points Per Darts and avg are displayed in ascending order)
GAME_RECORDS = {'Segment Per Round': 'ASC', 'Nb turns to win': 'DESC'}
# How many darts per player and per round ? Yes ! this is a feature :)
NB_DARTS = 3  # Total darts the player has to play
# background image - relative to images folder - Name it like the game itself
LOGO = 'Pursuit.png'
# Columns headers - Better as a string
HEADERS = ['D1', 'D2', 'D3', '', '', '', 'SPR' ] # Columns headers - Must be a string
VERSION = '1.00'

# couleur des joueurs
Colors = ["green","red","blue","orange"]
# sequences for the race order
ringSequence = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5, 20]
ringSequenceCCW = [20, 5, 12, 9, 14, 11, 8, 16, 7, 19, 3, 17, 2, 15, 10, 6, 13, 4, 18, 1, 20]
positions = [ # (posX,posY)
    (300,950), #1
    (757,308),
    (1250,449),
    (300,538),
    (1006,978),
    (235,156),
    (1497,117),
    (1696,402),
    (1588,952),
    (447,95), #10
    (1702,593),
    (1288,979),
    (296,336),
    (1749,783),
    (659,143),
    (1723,183),
    (957,483),
    (177,723),
    (1371,252),
    (681,978) #20
    ]

VERSION = '1.00'

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players >= 2 and nb_players <= 4, VERSION, 4


############
# Extend the basic player
############
class CPlayerExtended(cplayer.Player):
    def __init__(self, ident, config):
        super().__init__(ident, config)
        # Extend the basic players property with your own here
        self.color = 'orange'
        self.kart = 'w'
        self.trueScore = 0
        # Init Player Records to zero
        for record in GAME_RECORDS:
            self.stats[record] = '0'


############
# Extend the common Game class
############
class Game(cgame.Game):

    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)

        ##############
        # VAR
        ##############
        # Dictionary of options in STRING format.
        # You can use any numeric value or 'True' or 'False', but in string format.
        # Don't put more than 10 options per game or you will experience display issues
        self.options = options
        # Dictionary of stats and display order (For example : Points Per Darts and avg are displayed in descending
        # order)
        self.game_records = GAME_RECORDS
        # How many darts per player and per round ? Yes ! this is a feature :)
        self.nb_darts = NB_DARTS  # Total darts the player has to play
        # background image - relative to images folder - Name it like the game itself
        self.logo = 'pursuit_cw.png'
        # Columns headers - Better as a string
        self.headers = HEADERS
        # self.score_map.update({'SB':50})
        #  Get the maximum round number
        self.max_round = int(options['max_round'])
        # Mode master : have to finish exactly on the concurrent case
        # (given as a text by the command line : 'True' was not True, the options did nothing)
        self.master = str(options.get('master', True)) == 'True'
        #set mode reverse when bull hited
        self.reverse = str(options.get('reverse', True)) == 'True'
        # Moderne by default (its own screen) ; the display saved by the player is kept
        self.display_mode = options.get('display', 'modern')
        self.modern = None
        self.modern_own = True
        # For rpi
        self.rpi = rpi
        #current Schema order
        self.sequence = ringSequence

        self.loosePosition = 0

        # scale of Karts img 231 * 145 for a fullHd res
        self.scaleX = self.display.res['x'] * 231 / 1920
        self.scaleY = self.display.res['y'] * 145 / 1080

    # Actions done before each dart throw - for example, check if the player is allowed to play
    def pre_dart_check(self,players,actual_round,actual_player,player_launch):
        handler = self.init_handler()
        
        return_code = 0

        # gestion de l'affichage du segment
        self.show_hit = True

        # Set score at startup
        if actual_round == 1 and player_launch == 1 and actual_player == 0:
            try:
                LST = self.check_handicap(players)
            except Exception as e:
                self.logs.error("Handicap failed : {}".format(e))
            for Player in players:
                # Init score
                Player.score = 0
                Player.trueScore = 0
            self.ended = False

            if not self.intro_done:
                self.display.play_sound('pursuit_intro')
                #self.video_player.play_video(self.display.file_class.get_full_filename('pursuit/pursuit_intro', 'videos'))
                handler['video'] = 'pursuit/pursuit_intro'
                
                self.intro_done = True

            # nombre de départ du premier joueur choisi au hasard
            value = random.randint(1,20)
            step = 10
            if len(players) == 3 :
                step = 7
                self.display.line_height = self.display.line_height * 2 / 3
            elif len(players) > 3:
                step = 5
            else :
                step = 10
            karts = self.pursuit_karts(players) if self.display_mode == 'modern' else None
            for i, player in enumerate(players):
                player.score = value
                if karts is not None:
                    # (the display « Moderne » keeps his colour : the kart nearest to it is his)
                    player.kart = karts[i]
                else:
                    player.color = Colors[i]
                    player.kart = 'w' if player.color == 'orange' else player.color[0]
                for j in range(0, step):
                    value = self.sequence[self.sequence.index(value) + 1]

            #change background
            self.display.display_background('pursuit_back')

        # Each new player
        if player_launch == 1:

            players[actual_player].round_points = 0
            self.save_turn(players)
            players[actual_player].pre_play_score = players[actual_player].score # Backup current score

            #Reset display Table
            players[actual_player].columns = []
            # Clean all next boxes
            for i in range(0, 7):
                players[actual_player].columns.append(['', 'str'])

        if players[actual_player].score > 0:
            # Display stats
            if actual_round == 1 and player_launch == 1:
                #players[actual_player].columns[5] = (0.0,'int')
                players[actual_player].columns[6] = (0.0, 'int')
            else:
                #players[actual_player].columns[5] = (players[actual_player].show_ppd(),'int')
                players[actual_player].columns[6] = (players[actual_player].show_ppr(), 'int')

            # Clean next boxes
            for index in range(player_launch - 1, self.nb_darts):
                players[actual_player].columns[index] = ('', 'str')

            # Display target color of player
            segments = {}
            for player in players :
                if player.score>0 :
                    led = self.pursuit_led(player)
                    segments[f'S{player.score}'] = led
                    segments[f'D{player.score}'] = led
                    segments[f'T{player.score}'] = led
                    #segments['T'+str(self.sequence[self.sequence.index(p.score)+1])]=str(p.color)

            segmentsAsStr = "|".join("{}#{}".format(*s) for s in segments.items()) #convertion du dict segments en string
            self.rpi.set_target_leds(segmentsAsStr)
        else:
            # this player is game over
            return_code  = 4

        # Print debug output
        self.logs.debug(self.infos)
        handler['return_code'] = return_code
        
        return handler
        #return return_code


    ###############
    # PNJ SCORE METHOD FOR PURSUIT
    ###############
    def pnj_score(self, players, actual_player, level, player_launch):
        """
        Intelligence Artificielle (PNJ) pour le jeu Pursuit :
        - Option REVERSE : Vise le Bull dès qu'un adversaire est à moins de 3-4 cases derrière,
          avec un taux de réussite/raté dépendant strictement du niveau.
        - Utilise la matrice physique de la cible pour les voisins des segments (1-20).
        - Option MASTER : Adapte les multiplicateurs (S, D, T) aux capacités de chaque niveau.
        """
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende des niveaux : [p_exact, p_neighbor, p_miss]
        #   * p_exact    : Probabilité de toucher exactement la cible visée (%)
        #   * p_neighbor : Probabilité de dévier vers un secteur voisin physique (%)
        #   * p_miss     : Probabilité de rater complètement (retourne 'MISS') (%)
        # - Ajustement : Pour renforcer l'IA, augmente p_exact et réduis p_miss.
        # =========================================================================

        levels = [
            [20, 40, 40],  # Niveau 1 (Noob)
            [35, 45, 20],  # Niveau 2 (Débutant)
            [55, 35, 10],  # Niveau 3 (Intermédiaire)
            [75, 20,  5],  # Niveau 4 (Pro)
            [90, 10,  0]   # Niveau 5 (Expert)
        ]
        
        try:
            comp_lvl = int(level)
        except (ValueError, TypeError):
            comp_lvl = 3

        lvl_idx = max(0, min(comp_lvl - 1, len(levels) - 1))
        p_exact = levels[lvl_idx][0]
        p_neighbor = levels[lvl_idx][1]

        player = players[actual_player]
        current_score = player.score

        if current_score <= 0:
            return 'MISS'

        # 1. OPTION REVERSE : Viser le Bull si un adversaire est à moins de 3-4 cases derrière
        if self.reverse:
            try:
                curr_idx = self.sequence.index(current_score)
                is_close_pursuit = False
                # Vérifie un écart de 1 à 4 cases derrière
                for step in range(1, 5):
                    behind_idx = (curr_idx - step) % 20
                    behind_seg = self.sequence[behind_idx]
                    for other_p in players:
                        if other_p != player and other_p.score == behind_seg:
                            is_close_pursuit = True
                            break
                    if is_close_pursuit:
                        break
                
                if is_close_pursuit:
                    # L'IA tente le Bull avec le risque de rater selon son niveau
                    roll_bull = random.randint(1, 100)
                    if roll_bull <= p_exact:
                        # Succès précis (DB pour les niveaux experts, SB ou DB pour les autres)
                        return 'DB' if comp_lvl >= 4 else random.choice(['SB', 'DB'])
                    elif roll_bull <= p_exact + p_neighbor:
                        # Raté maîtrisé : touche le Single Bull (SB)
                        return 'SB'
                    else:
                        # Raté total (Miss)
                        return 'MISS'
            except Exception:
                pass

        best_target = current_score
        target_mult = 'S'
        
        # 2. Option MASTER / Gestion des adversaires devant (D/T adaptés au niveau humain)
        try:
            curr_idx = self.sequence.index(current_score)
            next_segments = []
            for step in range(1, 4):
                idx = (curr_idx + step) % 20
                next_segments.append(self.sequence[idx])

            required_mult = 'S'
            found_opponent_distance = 0
            for i, seg in enumerate(next_segments):
                for other_p in players:
                    if other_p != player and other_p.score == seg:
                        found_opponent_distance = i + 1
                        if found_opponent_distance == 1:
                            required_mult = 'S'
                        elif found_opponent_distance == 2:
                            required_mult = 'D'
                        elif found_opponent_distance == 3:
                            required_mult = 'T'
                        break
                if found_opponent_distance > 0:
                    break

            if found_opponent_distance > 1:
                success_chances = {
                    1: {2: 0, 3: 0},
                    2: {2: 15, 3: 0},
                    3: {2: 40, 3: 20},
                    4: {2: 70, 3: 50},
                    5: {2: 90, 3: 75}
                }
                chance = success_chances.get(comp_lvl, {2: 30, 3: 15}).get(found_opponent_distance, 0)
                if random.randint(1, 100) <= chance:
                    target_mult = required_mult
                else:
                    target_mult = 'S'
            else:
                if comp_lvl >= 4 and random.randint(1, 100) <= (comp_lvl * 4):
                    target_mult = 'D'
                else:
                    target_mult = 'S'
        except Exception:
            target_mult = 'S'

        # 3. Vraie matrice de voisinage physique de la cible de fléchettes (1-20)
        dartboard_neighbors = {
            20: [1, 5],   1: [20, 18], 18: [1, 4],   4: [18, 13], 13: [4, 6],
            6: [13, 10], 10: [6, 15],  15: [10, 2],  2: [15, 17], 17: [2, 3],
            3: [17, 19], 19: [3, 7],   7: [19, 16], 16: [7, 8],   8: [16, 11],
            11: [8, 14], 14: [11, 9],  9: [14, 12], 12: [9, 5],   5: [12, 20]
        }

        # 4. Application du tir normal (Exact, Voisin, Miss)
        roll = random.randint(1, 100)
        final_target = best_target

        if roll <= p_exact:
            final_target = best_target
        elif roll <= p_exact + p_neighbor:
            if best_target in dartboard_neighbors:
                neighbors = dartboard_neighbors[best_target]
                final_target = random.choice(neighbors)
            else:
                return 'MISS'
        else:
            return 'MISS'

        return f"{target_mult}{final_target}"



    ###############
    # Function run after each dart throw - for example, add points to player
    def post_dart_check(self,hit,players,actual_round,actual_player,player_launch):
        return_code = 0
        
        handler = self.init_handler()

        self.display.sound_for_touch(hit) # Touched !

        # Record total dart thrown, total hits (S=1, D=2, T=3) and refresh players stats
        players[actual_player].darts_thrown += 1
        players[actual_player].increment_hits(hit)

        # stock the segment hitted
        players[actual_player].columns[player_launch-1] = (hit[1:],'int')

        # test DB to change orientation
        if hit[1:] == 'B' :
            print('bull touche')
            if self.reverse == True :
                self.show_hit = False
                
                self.display.play_sound('pursuit_reverse')
                print('logo changement de sens')
                if self.sequence == ringSequenceCCW:
                    self.sequence=ringSequence
                    self.logo = 'pursuit_cw.png'
                    #self.video_player.play_video(self.display.file_class.get_full_filename('pursuit/pursuit_cw', 'videos'))
                    handler['video'] = 'pursuit/pursuit_cw'
                    
                else:
                    self.sequence=ringSequenceCCW
                    self.logo = 'pursuit_ccw.png'
                    #self.video_player.play_video(self.display.file_class.get_full_filename('pursuit/pursuit_ccw', 'videos'))
                    handler['video'] = 'pursuit/pursuit_ccw'
                    
                # Change segment to hit for keep Kart position on the track (for all players)
                for p in players:
                    if p.score>0:
                        p.score = self.sequence[self.sequence.index(p.score)+1]
                        p.score = self.sequence[self.sequence.index(p.score)+1]
        else :
            # increment segment if the player hit his segment (score)
            segment=int(hit[1:])
            if players[actual_player].score == segment:
                self.show_hit = False
                # forward to the next segment to hit !
                segmentPass = [self.sequence[self.sequence.index(segment)+1]]
                players[actual_player].score = self.sequence[self.sequence.index(segment)+1]
                if hit[:1] == 'D' or hit[:1] == 'T'  :
                    players[actual_player].score = self.sequence[self.sequence.index(players[actual_player].score)+1]
                    segmentPass.append(players[actual_player].score)
                if hit[:1] == 'T'  :
                    players[actual_player].score = self.sequence[self.sequence.index(players[actual_player].score)+1]
                    segmentPass.append(players[actual_player].score)

                # for the stat 'Nb segment hitted per round'
                players[actual_player].points += 1

                # Refresh stats
                players[actual_player].columns[6] = (players[actual_player].show_ppr(),'int')
                self.refresh_stats(players,actual_round)

                # check if a player pass an opponent
                forward=True
                for i,p in enumerate(players):
                    if i!= actual_player and p.score in segmentPass :
                        killed = False
                        if self.master == True :
                            if p.score == segmentPass[0] and hit[:1] == 'S' :
                                killed = True
                            elif len(segmentPass)>1 and p.score == segmentPass[1] and hit[:1] == 'D' :
                                killed = True
                            elif len(segmentPass)>2 and p.score == segmentPass[2] and hit[:1] == 'T' :
                                killed = True
                        else :
                            killed = True

                        if killed:
                            self.display.play_sound('pursuit_pass')
                            #self.video_player.play_video(self.display.file_class.get_full_filename('pursuit/pursuit_pass', 'videos'))
                            handler['video'] = 'pursuit/pursuit_pass'
                            
                            forward=False
                            p.score=0 # game over for this player
                            p.trueScore = self.loosePosition
                            self.loosePosition +=1

                # play video for forward
                if forward:
                    self.display.play_sound('pursuit_forward')
                    #self.video_player.play_video(self.display.file_class.get_full_filename('pursuit/pursuit_move', 'videos'))
                    handler['video'] = 'pursuit/pursuit_move'
                    

                # Check for end of game (only one player is in game)
                NbPlayerInGame=0
                for i,p in enumerate(players):
                    if p.score>0:
                        NbPlayerInGame+=1

                if NbPlayerInGame==1:
                    players[actual_player].trueScore = self.loosePosition
                    for player in players:
                        player.score = player.trueScore
                    self.winner =  players[actual_player].ident
                    self.ended = True
                    return_code = 3
                    self.display.play_sound('pursuit_win')
                    #self.video_player.play_video(self.display.file_class.get_full_filename('pursuit/pursuit_win', 'videos'))
                    handler['video'] = 'pursuit/pursuit_win'

        # The last dart of the game (no more rounds to play) : its end at once, his segment hit or not
        # (else after the darts taken out, post_round_check)
        if return_code != 3 and player_launch == self.nb_darts and actual_round >= self.max_round and actual_player == len(players)-1:
            self.end_of_game(players)
            return_code = 2

        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)
        handler['return_code'] = return_code
        
        return handler

        #return return_code
        
    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        print('miss')
        #players[actual_player].columns[6] = (self.moyenne, 'int')
        players[actual_player].columns[player_launch-1] = ('MISS', 'str')
        self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
    
    def early_player_button(self,players,actual_player,actual_round):
        # Jump to next player by default
        return_code=1

        # (the darts not thrown : counted by the main loop, as missed ; nb_dartsHitInTurn, from
        # Tower, did not exist here : AttributeError, the game stopped, issue #18)

        # Refresh stats
        players[actual_player].columns[6] = (players[actual_player].show_ppr(), 'int')
        self.refresh_stats(players,actual_round)

        # (the end of the game at the last round : post_round_check, called after the darts not thrown)
        return return_code

    def post_round_check(self, players, actual_round, actual_player):
        '''
        After the last player's turn (or his turn passed, he is out) : the end of the game at the last
        round. Also here and not only after a dart : a last dart missed (MISS button, the piezo), a
        last player out or a dart outside his segment ended no game, the game went on to a round more
        '''
        if getattr(self, 'ended', False):
            # (already ended by a dart : the last player out of the race, or the last dart)
            return self.winner if self.winner is not None and self.winner >= 0 else -1
        if actual_round < self.max_round:
            return -2
        self.end_of_game(players)
        return -1

    def end_of_game(self, players):
        ''' The last round played : no winner, the players ranked by their order of elimination, once '''
        if getattr(self, 'ended', False):
            return
        self.ended = True
        self.winner = -1
        for player in players:
            if player.trueScore <=0 :
                player.trueScore = self.loosePosition
            player.score = player.trueScore


    ###############
    # Set if a message is shown to indicate the segment hitted !
    #
    def display_segment(self):
       return self.show_hit

    ###############
    # Method to refresh player.stat - Adapt to the stats you want.
    # They represent mathematical formulas used to calculate stats. Refreshed after every launch
    ###############
    def refresh_stats(self, players, actual_round):
        for player in players:
            player.stats['Segment Per Round'] = player.show_ppr()
            player.stats['Nb turns to win'] = actual_round

    ###############
    # Refresh In-game screen
    #
    def refresh_game_screen(self, Players, actual_round, max_round, RemDarts, nb_darts, logo, headers, actual_player,TxtOnLogo=False, Wait=False, OnScreenButtons=None, showScores=True, end_of_game=False, endOfSet=None, Set=None, MaxSet=None):
        if self.display_mode == 'modern':
            try:
                return self.refresh_game_screen_modern(Players, actual_round, max_round, actual_player, logo, OnScreenButtons, end_of_game, Set, MaxSet)
            except Exception:    # pylint: disable=broad-except
                # An error in the display « Moderne » : the game goes on in the classic display
                self.modern_fallback()
        ClickZones={}

        # Clear
        self.display.screen.fill((0,0,0))
        # background image
        self.display.display_background('pursuit_back')

        # Game Logo
        self.display_logo(logo)

        # Show players Karts
        for p in Players :
            if p.score>0 :
                if self.sequence == ringSequence :
                    segment = ringSequenceCCW[ringSequenceCCW.index(p.score)+1]
                else :
                    segment = ringSequence[ringSequence.index(p.score)+1]
                self.logs.debug('segment show {} for score {}'.format(segment,p.score))
                pos=positions[segment-1] # position sur la case d'avant pour faciliter le visuel
                x=pos[0]*self.display.res['x']/1920-self.scaleX/2
                y=pos[1]*self.display.res['y']/1080-self.scaleY/2
                self.display.display_image(self.display.file_class.get_full_filename(f'pursuit_k{p.kart}_{self.get_direction(segment)}', 'images'),x, y, self.scaleX, self.scaleY, True)

        #sho< players names
        self.display_player_name(self.display,self.display.res['x']/2-self.display.pn_size, self.display.res['y']/2+self.display.line_height/2, actual_player, Players[0])
        if len(Players)>1 :
            self.display_player_name(self.display,self.display.res['x']/2, self.display.res['y']/2+self.display.line_height/2, actual_player, Players[1])
        if len(Players)>2 :
            self.display_player_name(self.display,self.display.res['x']/2-self.display.pn_size, self.display.res['y']/2+self.display.line_height*3/2, actual_player, Players[2])
        if len(Players)>3 :
            self.display_player_name(self.display,self.display.res['x']/2, self.display.res['y']/2+self.display.line_height*3/2, actual_player, Players[3])

        if end_of_game:
            ClickZones = self.display.end_of_game_menu(logo, stat_button=False)
            return ClickZones

        self.display.update_screen()

        return [ClickZones]

    ################
    # define the direction of kart by the orientation and position of this
    #
    def get_direction(self,segment) :
        direction = 'l'
        if self.sequence == ringSequence :
            if segment in [18,4,13,6,10,15,2,17,3,19,7,16] :
                direction = 'r' # right orientation of the Kart
        else :
            if segment in [18,1,20,5,12,9,14,13,4] :
                direction = 'r' # right orientation of the Kart
        return direction

    # Display name of the player if given, Player X otherwise
    #
    def display_player_name(self, display, pos_x, pos_y, actual_player, player):
        playername = player.name
        if playername is None:
            playername = f'Player {player.ident}'

        if player.color == 'orange':
            txtcolor = (255, 255, 0) #orange
        elif player.color == 'blue':
            txtcolor = (0, 0, 255) #blue
        elif player.color == 'red':
            txtcolor = (255, 0, 0) # red
        else:
            txtcolor = (0, 255, 0) # green
        #  Player name size depends of player name number of char (dynamic size)
        scaled = self.display.scale_text(playername, self.display.pn_size - 2 * self.display.margin, self.display.line_height)
        font = self.display.get_font(scaled[0])

        #display rect
        background_color = (150,150,150,100)
        if player.ident == actual_player :
            background_color = (245, 245, 245)
        self.display.blit_rect(pos_x, pos_y, self.display.pn_size - self.display.margin, self.display.line_height - self.display.margin, background_color)

        # Render the text. "True" means anti-aliased text.
        playername_x = pos_x + self.display.margin * 2 + scaled[1]
        playername_y = pos_y + scaled[2]
        text = font.render(playername, True, txtcolor)
        self.display.screen.blit(text, [playername_x, playername_y])

    #
    # Display an image on the middle top of the screen
    #
    def display_logo(self, logoimage=False):
        # Local Constants

        pos_x = self.display.res['x'] / 2 + self.display.pn_size
        pos_y = self.display.res['y'] / 2 + self.display.line_height / 2
        width = self.display.box_width * (int(self.display.config.get_value('SectionGlobals', 'nbcol')) + 1) - self.display.margin
        height = self.display.box_height - self.display.line_height - self.display.top_space - self.display.margin
        # Display LOGO
        self.display.display_image(self.display.file_class.get_full_filename(logoimage, 'images'), pos_x, pos_y, width, height, False, False)

    # ------------------------------------------------------------------ display « Moderne »
    KARTS = {'b': (40, 80, 190), 'g': (70, 200, 40), 'r': (220, 40, 70), 'w': (230, 210, 40)}

    def pursuit_karts(self, players):
        ''' The kart of each player : the one whose colour is nearest to his, each kart given once '''
        def far(color, kart):
            try:
                return sum((int(a) - b) ** 2 for a, b in zip(tuple(color)[:3], self.KARTS[kart]))
            except (TypeError, ValueError):
                return 0
        pairs = sorted((far(player.color, kart), index, kart) for index, player in enumerate(players) for kart in self.KARTS)
        given, used = {}, set()
        for _, index, kart in pairs:
            if index not in given and kart not in used:
                given[index] = kart
                used.add(kart)
        return [given.get(index, 'w') for index in range(len(players))]

    def pursuit_led(self, player):
        ''' His colour on the leds : his colour (the display « Moderne ») or its name '''
        if self.display_mode == 'modern':
            try:
                return '({},{},{})'.format(*[int(c) for c in tuple(player.color)[:3]])
            except (TypeError, ValueError):
                pass
        return str(player.color)

    def pursuit_spot(self, target):
        ''' Where his kart stands : on the case before the number he must hit, and its way (l, r) '''
        if self.sequence == ringSequence:
            segment = ringSequenceCCW[ringSequenceCCW.index(target) + 1]
        else:
            segment = ringSequence[ringSequence.index(target) + 1]
        return positions[segment - 1], self.get_direction(segment)

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Its own screen (layout_pursuit) : the track and the karts, the number each one must hit ringed
        in his colour, the one each chases and how far
        '''
        lang = self.display.lang
        image = lambda name: self.display.file_class.get_full_filename(name, 'images')
        order = self.sequence[:-1]
        alive = [index for index, player in enumerate(players) if player.score > 0 and not end_of_game]
        for index, (entry, player) in enumerate(zip(data['players'], players)):
            on = index in alive
            entry.update({'alive': on, 'target': player.score if on else None})
            kart = getattr(player, 'kart', 'w')
            if on and player.score in order:
                spot, way = self.pursuit_spot(player.score)
                entry.update({'spot': spot, 'ring': positions[player.score - 1],
                              'kart': image(f'pursuit_k{kart}_{way}')})
            else:
                entry.update({'spot': None, 'ring': None, 'kart': image(f'pursuit_k{kart}_r')})
        # (the one he chases : the nearest ahead on the race ; the one behind him : the nearest behind)
        current = players[actual_player]
        if actual_player in alive and current.score in order and len(alive) > 1:
            mine = order.index(current.score)
            gaps = sorted(((order.index(players[i].score) - mine) % len(order), i) for i in alive if i != actual_player)
            ahead_gap, ahead = gaps[0]
            behind_gap, behind = gaps[-1]
            data['players'][actual_player]['chase'] = [
                lang.translate('modern-pursuit-chase').replace('{name}', players[ahead].name).replace('{n}', str(ahead_gap)),
                lang.translate('modern-pursuit-behind').replace('{name}', players[behind].name).replace('{n}', str(len(order) - behind_gap))]
        display = self.display
        if not (display.in_theme_images(display.game_background_name(self.logo)) or display.in_theme_images(display.GAMES_BACKGROUND)):
            data['background'] = image('pursuit_back')
        legend = [lang.translate('modern-pursuit-move'),
                  lang.translate('modern-pursuit-catch-master' if self.master else 'modern-pursuit-catch'),
                  lang.translate('modern-pursuit-last')]
        if self.reverse:
            legend.insert(2, lang.translate('modern-pursuit-bull'))
        data.update({'layout': 'pursuit',
                     'pursuit': {'track': image('pursuit_back'), 'way': image('pursuit_cw' if self.sequence == ringSequence else 'pursuit_ccw'),
                                 'aim_label': lang.translate('modern-pursuit-aim'),
                                 'out_label': lang.translate('modern-pursuit-out'),
                                 'title': lang.translate('modern-pursuit-title'), 'legend': legend}})
