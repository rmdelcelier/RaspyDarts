########## reste a faire
#
# changer la couleur #brun de la bille de couleur 4 par une autre ==> pour l instant c est #orange mais pas terrible


# -*- coding: utf-8 -*-
# Game by ... LaDite
########
import random
from include import craspberry
from include import cplayer
from include import cgame
#

############
# Game Variables
############
VERSION = '1.00'
OPTIONS = {'theme': 'default', 'display': 'modern', 'max_round': 20, 'rouge': 6, 'table1': True, 'alea': True, 'colorised': False}
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Points Per Round': 'DESC', 'Points Per Dart': 'DESC'}
NB_DARTS = 99  # Total darts the player has to play
LOGO = 'Snooker.png'
HEADERS = ['D1', 'D2', 'D3', '', 'Rnd', 'PPD', 'PPR'] # Columns headers - Must be a string
COLORS = {'2': 'yellow', '3': 'green', '4': 'orange', '5': 'blue', '6': 'purple', '7': 'white'}

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players <= 6, VERSION, 6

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

        self.character = 0 #ne sert a rien  ici
        # The balls potted in the turn ([('red' or 'color' or 'bull', value)]) and his best break :
        # the display « Moderne »
        self.potted = []
        self.best_break = 0


class Game(cgame.Game):
    """
    snooker game class
    """
    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        self.game_records = GAME_RECORDS
#        self.nb_darts = NB_DARTS #nooooon
        
        self.logo = LOGO
        self.headers = HEADERS
        self.options = options
        #  Get the maximum round number
        self.max_round = int(options['max_round'])
        self.winner = None
        self.video_player = video_player
        self.game_is_ok_for_color = options['colorised']
        self.played_video = None
        

### declaration variable
        self.leds = True
        self.couleur = False
        self.next = 0
        self.rouge = int(options['rouge'])
        #nombre de bille rouge  + 6 couleurs + 1 = nombre total de bille pour fermer un tapis de snooker
        self.nb_darts = self.rouge + 7 # les billes de couleur sont remises tant qu'il y a des rouges 
        self.liste_triee = ['2']

        self.headers[6] = 'CLR'
        self.headers[5] = "--"
        self.options = options
        self.message = 'Snooker-billerouge'
        self.video = 0

        self.alea = options['alea']
        self.table1 = options['table1']
        self.show_segment = False
        self.show_dmd = False
        
        ### pour contrer la double penalite
        self.missdarts = True
        # Its own screen in the display « Moderne » (include/cmoderngames.py, layout_snooker)
        self.modern_own = True
        self.modern_reds = []
        self.modern_fouls = False

    def penalite(self, players, actual_player):
        self.logs.warning('ajout points aux advs car penalite (couelur) - boucle FOR')
        self.dmd.send_text(self.phrase("PENALITE"), sens=None, iteration=None)
        #handler['dmd'] = 'PENALITE'
        self.display.message([self.display.lang.translate('Snooker-penalite')], 1000, None, 'middle', 'big')
        for player in players:
            if player.ident != actual_player:
                player.score += 4
        self.next = 1

    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        """
        Actions done before each dart throw - for example, check if the player is allowed to play
        """
        return_code = 0
        
        handler = self.init_handler()

### INITIALISE LES LEDS (bille) POUR CHAQUE JOUEUR -- player.targets
        if self.leds:
                targets_rouge = []
                rouge = (21 - self.rouge) ##+ 1

                hits = [1, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
                for _ in range (0, (21 - rouge)):
                    rouge_alea = random.randint(0, len(hits) - 1)
                    targets_rouge.append(hits[rouge_alea])
                    hits.pop(rouge_alea)

                for player in players:

                        if self.alea:
                                ### SI  ROUGE EST ALEATOIRE
                                hitsS = [f'S{number}#{self.colors[1]}' for number in targets_rouge]
                                hitsD = [f'D{number}#{self.colors[1]}' for number in targets_rouge]
                                hitsT = [f'T{number}#{self.colors[1]}' for number in targets_rouge]

                                Sbull = [f'SB#{self.colors[1]}']
                                Dbull = [f'DB#{self.colors[1]}']

                                couleurs = [f'S2#yellow' , 'S3#green','S4#orange','S5#blue', 'S6#purple','S7#white','D2#yellow' , 'D3#green','D4#orange','D5#blue', 'D6#purple','D7#white','T2#yellow' , 'T3#green','T4#orange','T5#blue', 'T6#purple','T7#white']

                                player.targets = hitsS + hitsD + hitsT + couleurs ##+ Sbull + Dbull

                                player.targets_couleur = couleurs

                                player.targets_rouge = hitsS + hitsD + hitsT ##+ Sbull + Dbull

                        if not self.alea:
                                ### SI ROUGE N EST PAS ALEATOIRE
                                # The highest numbers that are not a colour (2 to 7) : with 14 reds,
                                # range(7, 21) also took the 7, the black ball
                                fixed = [1] + list(range(8, 21))
                                fixed = fixed[len(fixed) - min(self.rouge, len(fixed)):]
                                hitsS = [f'S{number}#{self.colors[1]}' for number in fixed]
                                hitsD = [f'D{number}#{self.colors[1]}' for number in fixed]
                                hitsT = [f'T{number}#{self.colors[1]}' for number in fixed]

                                couleurs = [f'S2#yellow' , 'S3#green','S4#orange','S5#blue', 'S6#purple','S7#white','D2#yellow' , 'D3#green','D4#orange','D5#blue', 'D6#purple','D7#white','T2#yellow' , 'T3#green','T4#orange','T5#blue', 'T6#purple','T7#white']

                                Sbull = [f'SB#{self.colors[1]}']
                                Dbull = [f'DB#{self.colors[1]}']

                                player.targets = hitsS + hitsD + hitsT + couleurs ##+ Sbull + Dbull

                                player.targets_couleur = couleurs

                                player.targets_rouge = hitsS + hitsD + hitsT ##+ Sbull + Dbull

                        ### INITIALISE LES VARIABLE UTILISEE SI ON JOUE SUR 1 TABLE (table1 = True)
                        self.TTT = player.targets
                        self.TTT_rouge = player.targets_rouge
                        self.TTT_couleur = player.targets_couleur

                        self.leds = False
                # The reds of the table at the start (the display « Moderne » shows those potted)
                self.modern_reds = sorted({int(target.split('#')[0][1:]) for target in self.TTT_rouge})

        if player_launch == 1:
            players[actual_player].reset_darts()
            #### Utilise 1 table pour tout le monde (table1 = true)
            if self.table1:
                players[actual_player].targets = self.TTT
                players[actual_player].targets_rouge = self.TTT_rouge
                players[actual_player].targets_couleur = self.TTT_couleur
                self.nb_darts = self.rouge + 7

        # Set score at startup
        if actual_round == 1 and player_launch == 1 and actual_player == 0:
            try:
                self.check_handicap(players)
            except Exception as exception: # pylint: disable=broad-except
                self.logs.error(f"Handicap failed : {exception}")

            for player in players:
                # Init score
                player.score = 0
### DECLARATION DES VARIABLE PHASE ET COULEUR POUR CHAQUE JOUEUR
                player.phase = 1
                player.couleur = False
                player.allcouleur = False
                player.test = False
                player.columns[6] = ['Snooker-rouge', 'image']
        # Each new player
        if player_launch == 1:

            players[actual_player].round_points = 0
            players[actual_player].pre_play_score = players[actual_player].score
            players[actual_player].potted = []
            self.modern_fouls = False

            #Reset display Table
            players[actual_player].columns = []

            # Clean all next boxes
            for i in range(0,7):
                players[actual_player].columns.append(['', 'int'])

            if actual_round == 1 and actual_player == 0:
                for player in players:
                    player.reset_rounds(self.max_round)

            ### ACTIVE LA PHASE 2 (qd il n y a plus de bille rouge a jouer)
            if players[actual_player].phase == 1 and len(players[actual_player].targets) == 18:
                    players[actual_player].phase = 2

            ### AFFICHE LA BONNE BILLE A JOUER
            if players[actual_player].phase == 1:
                    if not players[actual_player].couleur:
                            self.message = 'Snooker-billerouge'
                            players[actual_player].columns[6] = ['Snooker-rouge', 'image']
                    else:
                            self.message = 'Snooker-couleur'
                            players[actual_player].columns[6] = ['Snooker-couleur', 'image']

            ### ACTIVE ALLCOULEUR (qd il faut jouer la plus petite bille de couleur)
            if len(players[actual_player].targets) <= 18:
                    print('predart - force allcouleur et couleur a true')
                    players[actual_player].allcouleur = True
                    players[actual_player].couleur = True

                    ### TEST POUR QUE TOUT LES JOUEUR AIE COULEUR COMMUNE
                    if self.table1:
                        for player in players:
                            player.couleur = True

                    print(players[actual_player].allcouleur)
                    print(players[actual_player].couleur)
                    print ('la liste targets contient ==')
                    print(players[actual_player].targets)

            if players[actual_player].phase == 2:
                if not players[actual_player].allcouleur:
                    self.message = 'Snooker-couleur'
                    players[actual_player].columns[6] = ['Snooker-couleur', 'image']
                else:
                     if len(players[actual_player].targets) == 18 and players[actual_player].allcouleur:
                         players[actual_player].columns[6] = ['Snooker-jaune', 'image']
                         self.message = 'Snooker-jaune'
                     if len(players[actual_player].targets) == 15 and players[actual_player].allcouleur:
                         players[actual_player].columns[6] = ['Snooker-vert', 'image']
                         self.message = 'Snooker-vert'
                     if len(players[actual_player].targets) == 12 and players[actual_player].allcouleur:
                         players[actual_player].columns[6] = ['Snooker-brun', 'image']
                         self.message = 'Snooker-brun'
                     if len(players[actual_player].targets) == 9 and players[actual_player].allcouleur:
                         players[actual_player].columns[6] = ['Snooker-bleu', 'image']
                         self.message = 'Snooker-bleu'
                     if len(players[actual_player].targets) == 6 and players[actual_player].allcouleur:
                         players[actual_player].columns[6] = ['Snooker-rose', 'image']
                         self.message = 'Snooker-rose'
                     if len(players[actual_player].targets) == 3 and players[actual_player].allcouleur:
                         players[actual_player].columns[6] = ['Snooker-noir', 'image']
                         self.message = 'Snooker-noir'

        ### ACTIVE LA PHASE 2
        if players[actual_player].test:
            players[actual_player].phase = 2
            players[actual_player].couleur = True
            players[actual_player].allcouleur = True
            ### TEST POUR QUE TOUT LES JOUEUR AIE COULEUR COMMUNE
            if self.table1:
                for player in players:
                    player.phase = 2
                    player.couleur = True
                    player.allcouleur = True

            players[actual_player].columns[6] = ['Snooker-jaune', 'image']
            self.message = 'Snooker-jaune'
            players[actual_player].test = False

        ### CHECK SI PHASE 1 ou PHASE 2    ---  TESTER SANS CAR CA FAIT DOUBLON
        if len(players[actual_player].targets) == 18 and not players[actual_player].couleur:
            players[actual_player].phase = 2

        ### GESTION DES LEDS SELON CE QU ON DOIT JOUER
        if players[actual_player].couleur and not players[actual_player].allcouleur:
            ### couleur active, fait clignoter les leds couleurs
            self.rpi.set_target_leds ('')
            self.rpi.set_target_leds('|'.join(players[actual_player].targets_rouge))
            self.rpi.set_target_leds_blink ('')
            self.rpi.set_target_leds_blink('|'.join(players[actual_player].targets_couleur))
            #self.dmd.send_text("BILLE DE COULEUR", sens=None, iteration=None)
            handler['dmd'] = 'BILLE DE COULEUR'

        elif not players[actual_player].couleur:
            ### rouge active, fait clignoter les leds rouge
            self.rpi.set_target_leds ('')
            self.rpi.set_target_leds('|'.join(players[actual_player].targets_couleur))
            self.rpi.set_target_leds_blink ('')
            self.rpi.set_target_leds_blink('|'.join(players[actual_player].targets_rouge))
            #self.dmd.send_text("BILLE ROUGE", sens=None, iteration=None)
            handler['dmd'] = 'BILLE ROUGE'

        elif players[actual_player].couleur and players[actual_player].allcouleur:
                if self.message == 'Snooker-jaune':
                    self.rpi.set_target_leds ('')
                    leds = f'S3#green|D3#green|T3#green|S4#orange|D4#orange|T4#orange|S5#blue|D5#blue|T5#blue|S6#purple|D6#purple|T6#purple|S7#white|D7#white|T7#white'
                    self.rpi.set_target_leds(leds)
                    ### PLUS DE ROUGE, fait clignoter la plus petite bille de couleur (jaune)
                    self.rpi.set_target_leds_blink ('')
                    self.rpi.set_target_leds_blink('S2#yellow|D2#yellow|T2#yellow|SB#red|DB#red')
                    #self.dmd.send_text("BILLE JAUNE", sens=None, iteration=None)
                    handler['dmd'] = 'BILLE JAUNE'
                    

                elif self.message == 'Snooker-vert':
                    self.rpi.set_target_leds ('')
                    leds = f'S4#orange|D4#orange|T4#orange|S5#blue|D5#blue|T5#blue|S6#purple|D6#purple|T6#purple|S7#white|D7#white|T7#white'
                    self.rpi.set_target_leds(leds)
                    ### PLUS DE ROUGE, fait clignoter la plus petite bille de couleur (verte)
                    self.rpi.set_target_leds_blink ('')
                    self.rpi.set_target_leds_blink('S3#green|D3#green|T3#green|SB#red|DB#red')
                    #self.dmd.send_text("BILLE VERTE", sens=None, iteration=None)
                    handler['dmd'] = 'BILLE VERTE'

                elif self.message == 'Snooker-brun':
                    self.rpi.set_target_leds ('')
                    leds = f'S5#blue|D5#blue|T5#blue|S6#purple|D6#purple|T6#purple|S7#white|D7#white|T7#white'
                    self.rpi.set_target_leds(leds)
                    ### PLUS DE ROUGE, fait clignoter la plus petite bille de couleur (brune)
                    self.rpi.set_target_leds_blink ('')
                    self.rpi.set_target_leds_blink('S4#orange|D4#orange|T4#orange|SB#red|DB#red')
                    #self.dmd.send_text("BILLE BRUNE", sens=None, iteration=None)
                    handler['dmd'] = 'BILLE BRUNE'

                elif self.message == 'Snooker-bleu':
                    self.rpi.set_target_leds ('')
                    leds = f'S6#purple|D6#purple|T6#purple|S7#white|D7#white|T7#white'
                    self.rpi.set_target_leds(leds)
                    ### PLUS DE ROUGE, fait clignoter la plus petite bille de couleur (bleue)
                    self.rpi.set_target_leds_blink ('')
                    self.rpi.set_target_leds_blink('S5#blue|D5#blue|T5#blue|SB#red|DB#red')
                    #self.dmd.send_text("BILLE BLEUE", sens=None, iteration=None)
                    handler['dmd'] = 'BILLE BLEUE'

                elif self.message == 'Snooker-rose':
                    self.rpi.set_target_leds ('')
                    leds = f'S7#white|D7#white|T7#white'
                    self.rpi.set_target_leds(leds)
                    ### PLUS DE ROUGE, fait clignoter la plus petite bille de couleur (rose)
                    self.rpi.set_target_leds_blink ('')
                    self.rpi.set_target_leds_blink('S6#purple|D6#purple|T6#purple|SB#red|DB#red')
                    #self.dmd.send_text("BILLE ROSE", sens=None, iteration=None)
                    handler['dmd'] = 'BILLE ROSE'

                elif self.message == 'Snooker-noir':
                    self.rpi.set_target_leds ('')
                    ### PLUS DE ROUGE, fait clignoter la plus petite bille de couleur (noire)
                    self.rpi.set_target_leds_blink ('')
                    self.rpi.set_target_leds_blink('S7#white|D7#white|T7#white|SB#red|DB#red')
                    #self.dmd.send_text("BILLE NOIRE", sens=None, iteration=None)
                    handler['dmd'] = 'BILLE NOIRE'

        # Print debug output
        self.logs.debug(self.infos)
        handler['return_code'] = return_code
        return handler
        #return return_code

    def pnj_score(self, players, actual_player, computer_level, player_launch):
        """
        Intelligence Artificielle (PNJ) pour le jeu Snooker :
        - Phase 1 : Alterne entre les billes rouges et les billes de couleur disponibles.
        - Phase 2 : Vise la plus petite bille de couleur restante, avec option stratégique
          de viser le Bull (Break) si le PNJ est en retard au score.
        - Intègre la précision selon le niveau (1 à 5).
        """
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende du format par niveau [p_exact, p_neighbor, p_miss] :
        #   * p_exact    : Probabilité de toucher la cible exacte (%)
        #   * p_neighbor : Probabilité de toucher un secteur voisin géométrique (%)
        #   * p_miss     : Probabilité d'un raté complet / faute (chiffre aléatoire) (%)
        # - Paramètres stratégiques :
        #   * is_behind  : Option en Phase 2 pour tenter un break par le Bull si menacé au score.
        # - Ajustement : Pour renforcer l'IA, augmente p_exact et réduis le taux de raté.
        # =========================================================================

        player = players[actual_player]
        dartboard_order = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]

        # Niveaux de précision [Chance réussite exacte, Chance voisin/alternatif, Chance raté/faute]
        levels = [
            [20, 40, 40],  # Niveau 1 : Noob (20% exact, 40% voisin, 40% raté)
            [35, 45, 20],  # Niveau 2 : Débutant (35% exact, 45% voisin, 20% raté)
            [55, 35, 10],  # Niveau 3 : Intermédiaire (55% exact, 35% voisin, 10% raté)
            [75, 20,  5],  # Niveau 4 : Pro (75% exact, 20% voisin, 5% raté)
            [90, 10,  0]   # Niveau 5 : Expert (90% exact, 10% voisin, 0% raté)
        ]

        try:
            comp_lvl = int(computer_level)
        except (ValueError, TypeError):
            comp_lvl = 3

        lvl_idx = max(0, min(comp_lvl - 1, len(levels) - 1))
        p_exact = levels[lvl_idx][0]
        p_neighbor = levels[lvl_idx][1]

        # Vérifier si le PNJ est en retard pour tenter le break par le Bull (Phase 2 uniquement)
        is_behind = False
        if getattr(player, 'phase', 1) == 2:
            max_opponent_score = max([p.score for i, p in enumerate(players) if i != actual_player], default=0)
            if player.score < max_opponent_score and comp_lvl >= 3:
                is_behind = True

        # Tentative stratégique de Bull en Phase 2 si en retard (Break)
        if is_behind and random.randrange(100) < (15 + comp_lvl * 5):
            return random.choice(['SB', 'DB'])

        # Détermination de la cible selon la phase
        target_hit = None

        if player.phase == 1 and not player.couleur:
            # Doit jouer une rouge
            if player.targets_rouge:
                chosen_target = random.choice(player.targets_rouge)
                # Extrait le segment (ex: 'S15#red' -> 'S15' ou '15')
                val_part = chosen_target.split('#')[0]
                target_hit = val_part
        elif player.phase == 1 and player.couleur:
            # Doit jouer une couleur libre
            if player.targets_couleur:
                chosen_target = random.choice(player.targets_couleur)
                val_part = chosen_target.split('#')[0]
                target_hit = val_part
        elif player.phase == 2:
            # Phase 2 : Doit trouver la plus petite bille de couleur
            nouvelle_liste = []
            for val in player.targets:
                indexdiese = val.find('#')
                if indexdiese != -1:
                    nouvelle_liste.append(val[1:indexdiese])
            liste_doublon = list(set(nouvelle_liste))
            liste_triee = sorted(liste_doublon, key=lambda x: int(x) if x.isdigit() else 99)
            
            if liste_triee:
                smallest_color_val = liste_triee[0]
                # Choisit un secteur pour cette valeur (Simple, Double ou Triple)
                target_hit = random.choice([f'S{smallest_color_val}', f'D{smallest_color_val}', f'T{smallest_color_val}'])

        if not target_hit:
            # Fallback de secours si aucune cible claire
            return f"S{random.randint(1, 20)}"

        # Application de la précision du PNJ
        rand_val = random.randrange(100)
        multi = target_hit[0] # S, D ou T
        try:
            num = int(target_hit[1:])
        except ValueError:
            num = random.randint(1, 20)

        if rand_val < p_exact:
            # Touche exactement ce qu'il visait
            return target_hit
        elif rand_val < p_exact + p_neighbor:
            # Raté partiel : touche un chiffre voisin sur la cible
            if num in dartboard_order:
                idx = dartboard_order.index(num)
                neighbor_num = dartboard_order[(idx + random.choice([-1, 1])) % len(dartboard_order)]
            else:
                neighbor_num = random.randint(1, 20)
            return f"{multi}{neighbor_num}"
        else:
            # Raté complet / Faute (touche n'importe quoi d'autre ou hors cible)
            return f"S{random.randint(1, 20)}"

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

        ### retire le bandeau de ce qu on a touche
        self.show_segment = False

        # Play DMD animation
### PHASE 1 (joue bille rouge et couleur)
        if players[actual_player].phase == 1:
                if players[actual_player].couleur == False:
                        ### TOUCHE UNE BILLE ROUGE
                        if f'{hit}#red' in players[actual_player].targets:
                            try:
                                while True:
                                    players[actual_player].targets.remove('S'+hit[1:]+'#red')
                                    players[actual_player].targets_rouge.remove('S'+hit[1:]+'#red')
                                    players[actual_player].targets.remove('D'+hit[1:]+'#red')
                                    players[actual_player].targets_rouge.remove('D'+hit[1:]+'#red')
                                    players[actual_player].targets.remove('T'+hit[1:]+'#red')
                                    players[actual_player].targets_rouge.remove('T'+hit[1:]+'#red')
                            except:
                                pass

                            self.TTT = players[actual_player].targets
                            self.TTT_rouge = players[actual_player].targets_rouge
                            players[actual_player].columns[0] = [hit, 'str']
                            ### active la couleur
                            self.couleur = True
                            ### ajoute le score
                            score = 1
                            ### pour determiner si on passe au joueur suivant
                            self.next = 0

                            #joue video bille rouge
                            #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/rouge', 'videos'))
                            handler['video'] = 'snooker/rouge'

                        elif (hit+'#yellow') in players[actual_player].targets or (hit+'#green') in players[actual_player].targets or (hit+'#orange') in players[actual_player].targets or (hit+'#blue') in players[actual_player].targets or (hit+'#purple') in players[actual_player].targets or (hit+'#white') in players[actual_player].targets:

                            score = 0
                            players[actual_player].columns[0] = ['cross_mark', 'image']
                            self.penalite(players, actual_player)
                            
                        else:
                            ### NE TOUCHE PAS UNE BILLE ROUGE
                            players[actual_player].columns[0] = ['cross_mark', 'image']
                            print('dans else touche pas de bille rouge et couleur')
                            self.penalite(players, actual_player)

                            ### ajoute le score
                            score = 0

                            ### desactive la couleur
                            self.couleur = False
                            self.message = 'Snooker-billerouge'

                            ### pour determiner si on passe au joueur suivant
                            self.next = 1

                if players[actual_player].couleur == True:
                        ### TOUCHE UNE BILLE DE COULEUR
                        if (hit+'#yellow') in players[actual_player].targets or (hit+'#green') in players[actual_player].targets or (hit+'#orange') in players[actual_player].targets or (hit+'#blue') in players[actual_player].targets or (hit+'#purple') in players[actual_player].targets or (hit+'#white') in players[actual_player].targets:

                                score = int(hit[1:])
                                
                                players[actual_player].columns[0] = [hit, 'str']
                                
                                ### desactive/active la couleur
                                if len(players[actual_player].targets) == 18:
                                        self.couleur = True
                                else:
                                        self.couleur = False

                                ### pour determiner si on passe au joueur suivant
                                self.next = 0

                                ### pour activer le ALLCOULEUR apres avoir touche une couleur apres la derniere rouge
                                if players[actual_player].phase == 1 and len(players[actual_player].targets) == 18:
                                        players[actual_player].test = True
                                else:
                                        players[actual_player].test = False

                                #player_launch -= 1
                                #joue video bille couleur
                                if int(hit[1:]) == 2:
                                    #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/couleur/jaune', 'videos'))
                                    handler['video'] = 'snooker/rouge'
                                elif int(hit[1:]) == 3:
                                    #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/couleur/vert', 'videos'))
                                    handler['video'] = 'snooker/vert'
                                elif int(hit[1:]) == 4:
                                    #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/couleur/marron', 'videos'))
                                    handler['video'] = 'snooker/marron'
                                elif int(hit[1:]) == 5:
                                    #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/couleur/bleu', 'videos'))
                                    handler['video'] = 'snooker/bleu'
                                elif int(hit[1:]) == 6:
                                    #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/couleur/rose', 'videos'))
                                    handler['video'] = 'snooker/rose'
                                elif int(hit[1:]) == 7:
                                    #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/couleur/noir', 'videos'))
                                    handler['video'] = 'snooker/noir'

                        else:
                            players[actual_player].columns[0] = ['cross_mark', 'image']
                            ### NE TOUCHE PAS UNE BILLE DE COULEUR
                            self.penalite(players, actual_player)

                            ### ajoute le score
                            score = 0

                            ### desactive la couleur
                            self.couleur = False
                            print(self.couleur)

                            self.message = 'Snooker-billerouge'

                            ### pour determiner si on passe au joueur suivant
                            self.next = 1

                ### active ou non la couleur selon ce qu on a touche
                players[actual_player].couleur = self.couleur

### PHASE 2 (plus de bille rouge)
        if players[actual_player].phase == 2:
                players[actual_player].couleur = True

                ### TEST POUR QUE TOUT LES JOUEUR AIE COULEUR COMMUNE
                if self.table1:
                    for player in players:
                        player.couleur = True

                ### creation d une nouvelle liste sans les 'S-D-T et les couleurs #green, #yellow, ....
                nouvelle_liste = []
                for val in players[actual_player].targets:
                        indexdiese = val.find('#')
                        nouvelle_liste.append(val[1:indexdiese])

                ### retire les doublons de la liste
                liste_doublon = list(set(nouvelle_liste))
                print('')

                ### trie la liste du plus petit au plus grand
                liste_triee = sorted(liste_doublon)

                ### test pour recuperer la liste pour les leds
                self.liste_triee = liste_triee

                players[actual_player].allcouleur = True

                ### affiche la bonne bille a jouer
                if players[actual_player].phase == 2:
                    if not players[actual_player].allcouleur:
                        self.message = 'Snooker-couleur'
                        players[actual_player].columns[6] = ['Snooker-couleur', 'image']
                    else:
                         if len(players[actual_player].targets) == 18 and players[actual_player].allcouleur:
                             players[actual_player].columns[6] = ['Snooker-jaune', 'image']
                             self.message = 'Snooker-jaune'
                         if len(players[actual_player].targets) == 15 and players[actual_player].allcouleur:
                             players[actual_player].columns[6] = ['Snooker-vert', 'image']
                             self.message = 'Snooker-vert'
                         if len(players[actual_player].targets) == 12 and players[actual_player].allcouleur:
                             players[actual_player].columns[6] = ['Snooker-brun', 'image']
                             self.message = 'Snooker-brun'
                         if len(players[actual_player].targets) == 9 and players[actual_player].allcouleur:
                             players[actual_player].columns[6] = ['Snooker-bleu', 'image']
                             self.message = 'Snooker-bleu'
                         if len(players[actual_player].targets) == 6 and players[actual_player].allcouleur:
                             players[actual_player].columns[6] = ['Snooker-rose', 'image']
                             self.message = 'Snooker-rose'
                         if len(players[actual_player].targets) == 3 and players[actual_player].allcouleur:
                             players[actual_player].columns[6] = ['Snooker-noir', 'image']
                             self.message = 'Snooker-noir'

                ### TOUCHE LA PLUS PETITE BILLE DE COULEUR
                if hit[1:2] == liste_triee[0]:
                    color = COLORS[liste_triee[0]]
                    score = int(liste_triee[0])
                    self.video = score
                    
                    players[actual_player].columns[0] = [hit, 'str']
                    
                    try:
                        while True:
                            players[actual_player].targets.remove(f'S{hit[1:]}#{color}')
                            players[actual_player].targets.remove(f'D{hit[1:]}#{color}')
                            players[actual_player].targets.remove(f'T{hit[1:]}#{color}')

                            ### test pour supprimer les leds couleur clignotante
                            players[actual_player].targets_couleur.remove(f'S{hit[1:]}#{color}')
                            players[actual_player].targets_couleur.remove(f'D{hit[1:]}#{color}')
                            players[actual_player].targets_couleur.remove(f'T{hit[1:]}#{color}')
                    except:
                        pass
                    self.TTT = players[actual_player].targets
                    self.TTT_couleur = players[actual_player].targets_couleur

                    ### active la couleur
                    self.couleur = True

                    ### pour determiner si on passe au joueur suivant
                    self.next = 0

                    ### joue la video
                    if self.video == 2:
                        #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/jaune', 'videos'))
                        handler['video'] = 'snooker/jaune'                        
                    elif self.video == 3:
                        #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/vert', 'videos'))
                        handler['video'] = 'snooker/vert'
                    elif self.video == 4:
                        #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/marron', 'videos'))
                        handler['video'] = 'snooker/marron'
                    elif self.video == 5:
                        #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/bleu', 'videos'))
                        handler['video'] = 'snooker/bleu'
                    elif self.video == 6:
                        #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/rose', 'videos'))
                        handler['video'] = 'snooker/rose'
                    elif self.video == 7:
                        #self.played_video = self.video_player.play_video(self.display.file_class.get_full_filename('snooker/noir', 'videos'))
                        handler['video'] = 'snooker/noir'

                    self.video = 0

                elif hit in ('SB', 'DB'):
                    self.message = 'Snooker-break'
                    self.display.message([self.display.lang.translate('Snooker-break')], 1000, None, 'middle', 'big')
                    print('BREAK - ajout points aux advs car SB ou DB TOUCHE -  boucle FOR')
                    self.dmd.send_text("BREAK", sens=None, iteration=None)
                    players[actual_player].columns[0] = ['SNOOK', 'str']
                    score = 4

                else:
                    ### NE TOUCHE PAS LA BILLE DE COULEUR LA PLUS PETITE
                    score = 0
                    players[actual_player].columns[0] = ['cross_mark', 'image']
                    self.penalite(players, actual_player)
                    self.next = 1

                ### AFFICHE LA BONNE BILLE
                if players[actual_player].phase == 2:
                    if not players[actual_player].allcouleur:
                        self.message = 'Snooker-couleur'
                        players[actual_player].columns[6] = ['Snooker-couleur', 'image']
                    else:
                        if len(players[actual_player].targets) == 18 and players[actual_player].allcouleur:
                            players[actual_player].columns[6] = ['Snooker-jaune', 'image']
                            self.message = 'Snooker-jaune'
                        if len(players[actual_player].targets) == 15 and players[actual_player].allcouleur:
                            players[actual_player].columns[6] = ['Snooker-vert', 'image']
                            self.message = 'Snooker-vert'
                        if len(players[actual_player].targets) == 12 and players[actual_player].allcouleur:
                            players[actual_player].columns[6] = ['Snooker-brun', 'image']
                            self.message = 'Snooker-brun'
                        if len(players[actual_player].targets) == 9 and players[actual_player].allcouleur:
                            players[actual_player].columns[6] = ['Snooker-bleu', 'image']
                            self.message = 'Snooker-bleu'
                        if len(players[actual_player].targets) == 6 and players[actual_player].allcouleur:
                            players[actual_player].columns[6] = ['Snooker-rose', 'image']
                            self.message = 'Snooker-rose'
                        if len(players[actual_player].targets) == 3 and players[actual_player].allcouleur:
                            players[actual_player].columns[6] = ['Snooker-noir', 'image']
                            self.message = 'Snooker-noir'

                players[actual_player].couleur = self.couleur

        ### pour determiner si on passe au joueur suivant selon ce qu on a touche
        return_code = self.next

        ### AFFICHE SI ON DOIT JOUER UNE ROUGE OU UNE COULEUR DANS LA COLONNE 6  --- A VOIR SI IL FAUT MODIFIER OU SUPPRIMER
        if players[actual_player].couleur and not players[actual_player].allcouleur:
            players[actual_player].columns[6] = ['Snooker-couleur', 'image']
            self.message = 'Snooker-couleur'
        elif players[actual_player].allcouleur:
            print('')
            #self.message = 'Snooker-toute couleur'
            players[actual_player].couleur = True
            ### TEST POUR QUE TOUT LES JOUEUR AIE COULEUR COMMUNE
            if self.table1:
                for player in players:
                    player.couleur = True
                    player.allcouleur = True

        else:
            self.message = 'Snooker-billerouge'
            players[actual_player].columns[6] = ['Snooker-rouge', 'image']

        #players[actual_player].add_dart(actual_round, player_launch, hit, score=score)

        players[actual_player].score += score
        players[actual_player].round_points += score
        players[actual_player].points += score
        # The ball potted, the break (the display « Moderne »)
        if score > 0:
            kind = 'bull' if hit in ('SB', 'DB') else 'red' if score == 1 else 'color'
            players[actual_player].potted.append((kind, hit[1:] if kind == 'red' else score))
            players[actual_player].best_break = max(players[actual_player].best_break, players[actual_player].round_points)
        elif self.next == 1:
            self.modern_fouls = True

        # Store total for the round in column 6 (start from 0)
        players[actual_player].columns[4] = (players[actual_player].round_points, 'int')

        # Record total dart thrown, total hits (S=1, D=2, T=3) and refresh players stats
        players[actual_player].darts_thrown += 1
        players[actual_player].increment_hits(hit)
        self.refresh_stats(players, actual_round)

        # Check for end of game (no more rounds to play)
        if (self.next == 1 or player_launch == self.nb_darts) and actual_round >= self.max_round \
                and actual_player == len(players) - 1:
            winner = self.best_score(players)
            if self.played_video is not None:
                craspberry.wake_up(self.played_video)

            if winner >= 0:
                self.winner = winner
                return_code = 3
            else:
                # No winner : last round reached
                return_code = 2

        ### GAGNE SI JOUEUR N A PLUS DE CIBLE A TOUCHER --- NE MARCHE PAS SI J1 A TERMINER ET PAS J2 --- 'mettre or avec condition'
        if len(players[actual_player].targets) == 0:
            winner = self.best_score(players)
            
#supprimer car bug 
            #if self.played_video is not None:
            #    craspberry.wake_up(self.played_video)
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
    COLOR_NAMES = {2: 'yellow', 3: 'green', 4: 'brown', 5: 'blue', 6: 'pink', 7: 'black'}

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Its own screen (layout_snooker) : the table (the reds left, the colours), what to play, the
        players (or his score alone), his break (the balls of the turn), the best break, the foul
        '''
        lang = self.display.lang
        player = players[actual_player]

        def numbers(targets):
            return sorted({int(target.split('#')[0][1:]) for target in targets or [] if target.split('#')[0][1:].isdigit()})
        reds = numbers(getattr(player, 'targets_rouge', None))
        colors = numbers(getattr(player, 'targets_couleur', None))
        phase = getattr(player, 'phase', 1)
        if phase == 2 or getattr(player, 'allcouleur', False):
            nxt = colors[0] if colors else None
            name = lang.translate(f'modern-snooker-{self.COLOR_NAMES.get(nxt, "black")}')
            play = lang.translate('modern-snooker-play-color').replace('{color}', name).replace('{n}', str(nxt)) if nxt else ''
            playable, bull = ([nxt] if nxt else []), True
        elif getattr(player, 'couleur', False):
            play, playable, bull = lang.translate('modern-snooker-play-any-color'), list(colors), False
        else:
            play, playable, bull = lang.translate('modern-snooker-play-red'), ['red'], False
        best = max(players, key=lambda someone: getattr(someone, 'best_break', 0))
        best_break = getattr(best, 'best_break', 0)
        solo = len(players) == 1
        if best_break and not solo:
            note = lang.translate('modern-snooker-best-break').replace('{n}', str(best_break)).replace('{name}', best.name)
        else:
            note = lang.translate('modern-snooker-clear').replace('{n}', str(self.max_round))
        total = len(self.modern_reds) + 6
        potted = (len(self.modern_reds) - len(reds)) + (6 - len(colors) if phase == 2 else 0)
        data.update({'layout': 'snooker',
                     'snooker': {'reds_all': list(self.modern_reds), 'reds': reds, 'colors': colors, 'playable': playable, 'bull': bull,
                                 'play': play, 'left': lang.translate('modern-snooker-reds-left').replace('{n}', str(len(reds))),
                                 'break': player.round_points if not end_of_game else 0,
                                 'potted': list(getattr(player, 'potted', []))[-7:],
                                 'note': note,
                                 'foul': lang.translate('modern-snooker-foul-solo' if solo else 'modern-snooker-foul'),
                                 'fouled': self.modern_fouls,
                                 'stats': [(lang.translate('modern-snooker-potted'), f'{potted} / {total}'),
                                           (lang.translate('modern-snooker-own-best'), str(getattr(player, 'best_break', 0))),
                                           (lang.translate('modern-snooker-rounds-left'), str(max(0, self.max_round - int(actual_round))))]},
                     'round': lang.translate('modern-round').replace('{n}', str(actual_round)).replace('{max}', str(self.max_round)),
                     'hall': self.modern_hall(player.name), 'hall_title': lang.translate('modern-hall')})

    def early_player_button(self, players, actual_player, actual_round):
        #SI LE JOUEUR N A PAS NETTOYE LA TABLE ALORS PENALITE SI APPUI SUR NEXTPLAYER
        print('self.missdarts')
        print(self.missdarts)
        if not self.missdarts :
            self.penalite(players, actual_player)
        else :
            print('ne compte pas de penalite car deja mise avec missdarts')
            self.missdarts = False

    def post_round_check(self, players, actual_round, actual_player):
        """
        Post round checks
        When PLAYER BUTTON is pressed on last round of last player
        """

        if actual_round >= self.max_round and actual_player == len(players) - 1:
            # Last round, last player
            return self.best_score(players)
        return -2

    def find_deads(self, players):
        """
        Sudden death option:
        After each round, the lowest score (if alone) is killed
        """
        min_score = None
        nb_min = 0
        for i in range(0, len(players)):
            if not players[i].alive:
                continue

            if min_score is None:
                min_score = players[i].score
                dead = i
                nb_min = 1
            elif players[i].score == min_score:
                nb_min += 1
            elif players[i].score < min_score:
                min_score = players[i].score
                dead = i
                nb_min = 1

        if nb_min == 1:
            players[dead].lives -= 1
            players[dead].columns[3] = (players[dead].lives, 'int')
            if players[dead].lives < 1:
                return dead
            return None
        return None

    def get_winner(self, players):
        """
        Sudden death option:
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
            
    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        players[actual_player].columns[0] = ('MISS', 'str')
        self.display.play_sound('miss')
        self.penalite(players, actual_player)
        players[actual_player].couleur = False
        self.missdarts = True
        self.nb_darts = 1
        

