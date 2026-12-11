# -*- coding: utf-8 -*-
# Game by David !
######
from include import cplayer
from include import cgame
import random

# Dictionnay of options - Text format only
OPTIONS = {'display': 'modern', 'theme': 'default', 'dragon_hard': False}
# The display : Classique or Moderne (its own screen : layout_tower of include/cmoderngames.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
# background image - relative to images folder - Name it like the game itself
LOGO = 'Tower.png' # background image
# Columns headers - Better as a string
HEADERS = [ "#", "PTS" ] # Columns headers - Must be a string
# How many darts per player and per round ? Yes ! this is a feature :)
NB_DARTS = 3 # How many darts per player and per round
# Dictionary of stats and display order (For example : Points Per Darts and avg are displayed in ascending order)
GAME_RECORDS = {'Points Per Round':'DESC'}
VERSION = '1.00'

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players >= 1 and nb_players <= 6, VERSION, 6

#Extend the basic player
class CPlayerExtended(cplayer.Player):
    def __init__(self, ident, nb_columns, interior=False):
      super().__init__(ident, nb_columns, interior)
      self.home = 0
      self.questFlowersDone = False
      self.questCrownDone = False
      self.questDragonDone = False
      self.flower_segment = 0
      self.dragonSegments = [0,0,0]
      self.crownfloor = 0
      self.flowersNbHit = 0
      # Init Player Records to zero
      for record in GAME_RECORDS:
         self.stats[record]='0'

# Class of the real game
class Game(cgame.Game):
   def __init__(self, display, game, nb_players, options, config, Logs, rpi, dmd, video_player):
      super().__init__(display, game, nb_players, options, config, Logs, rpi, dmd, video_player)
      # For rpi
      self.rpi = rpi
      self.logo = LOGO
      self.headers = HEADERS
      self.nb_darts = NB_DARTS
      self.nb_players = nb_players
      # GameRecords is the dictionnary of stats (see above)
      self.game_records = GAME_RECORDS

      self.options = options
      # (an option given as a text : 'True' / 'False')
      self.dragon_hard = str(options.get('dragon_hard', False)) == 'True'
      self.display_mode = options.get('display', 'modern')
      self.modern = None
      self.modern_own = True

      self.max_round = 100
      #  max floors
      self.floors = 12

      self.nb_dartsHitInTurn = 0

      # gestion de l'affichage du segment
      self.show_hit = True


###############
    # PNJ SCORE METHOD FOR TOWER (Sauvez votre princesse !) - Version Intégrale avec Voisins & Miss
    ###############
   def pnj_score(self, players, actual_player, level, player_launch):
        """
        Intelligence Artificielle (PNJ) pour le jeu Tower :
        - Stratégie complète (diadème, fleurs, dragon, ascension, bull tactique, gestion de la hauteur).
        - Gère les 5 niveaux de difficulté avec précision exacte, déviation sur un voisin physique et ratés (MISS).
        """
        # =========================================================================
        # GUIDE DE RÉGLAGE DES NIVEAUX DE DIFFICULTÉ :
        # - Légende des niveaux : [p_exact, p_neighbor, p_miss]
        #   * p_exact    : Probabilité de toucher exactement la cible visée (%)
        #   * p_neighbor : Probabilité de dévier vers un secteur voisin physique (%)
        #   * p_miss     : Probabilité de rater complètement (retourne 'MISS') (%)
        # - Ajustement : Pour renforcer l'IA, augmente p_exact et réduis p_miss.
        # =========================================================================

        # Table de précision par niveau : [ % Exact, % Voisin, % Miss ]
        levels = [
            [15, 45, 40],  # Niveau 1 (Noob)
            [30, 50, 20],  # Niveau 2 (Débutant)
            [45, 35, 15],  # Niveau 3 (Intermédiaire)
            [72, 23,  5],  # Niveau 4 (Pro)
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

        # 1. Gestion de la hauteur : trop haut pour le diadème -> forcer un raté (MISS) pour redescendre
        if not player.questCrownDone and player.score > player.crownfloor:
            intended_hit = 'MISS'
        else:
            # 2. Tactique Bull anti-adversaire (Niveaux 3 à 5)
            threats = [p for p in players if p.ident != actual_player and (p.score >= 8 or p.questFlowersDone or p.questDragonDone)]
            if threats and comp_lvl >= 3 and random.randint(1, 100) <= (comp_lvl * 10):
                intended_hit = 'DB' if any(p.questFlowersDone or p.questDragonDone for p in threats) else 'SB'
            else:
                # 3. Progression logique des quêtes
                if not player.questCrownDone:
                    if player.score == player.crownfloor:
                        intended_hit = f"D{player.home}"
                    else:
                        mult = 'S' if comp_lvl < 3 else random.choice(['S', 'D'])
                        intended_hit = f"{mult}{player.home}"
                elif not player.questFlowersDone:
                    mult = 'S' if comp_lvl < 3 else random.choice(['S', 'D'])
                    intended_hit = f"{mult}{player.flower_segment}"
                elif not player.questDragonDone:
                    target_val = player.dragonSegments[0] if player.dragonSegments else player.home
                    intended_hit = f"S{target_val}"
                else:  # Ascension finale vers le sommet (12)
                    mult = 'S' if player.score < 10 else random.choice(['S', 'D', 'T'])
                    intended_hit = f"{mult}{player.home}"

        # Si l'objectif visé est un MISS pur (ex: descente forcée de hauteur)
        if intended_hit == 'MISS':
            return 'MISS'

        # Extraction du multiplicateur et de la valeur de la cible intentionnelle
        mult = intended_hit[0] if intended_hit[:1] in ['S', 'D', 'T'] else 'S'
        try:
            val_str = intended_hit[1:] if mult in ['S', 'D', 'T'] else intended_hit
            if val_str in ['SB', 'DB', 'B']:
                base_val = val_str
            else:
                base_val = int(val_str)
        except ValueError:
            base_val = 20
            mult = 'S'

        # Gestion si la cible visée est un Bull (SB / DB)
        if base_val in ['SB', 'DB', 'B']:
            roll = random.randint(1, 100)
            if roll <= p_exact:
                return 'DB' if comp_lvl >= 4 and base_val == 'DB' else 'SB'
            elif roll <= p_exact + p_neighbor:
                return 'SB' if base_val == 'DB' else 'MISS'
            else:
                return 'MISS'

        # Matrice de voisinage physique de la cible de fléchettes (1-20)
        dartboard_neighbors = {
            20: [1, 5],   1: [20, 18], 18: [1, 4],   4: [18, 13], 13: [4, 6],
            6: [13, 10], 10: [6, 15],  15: [10, 2],  2: [15, 17], 17: [2, 3],
            3: [17, 19], 19: [3, 7],   7: [19, 16], 16: [7, 8],   8: [16, 11],
            11: [8, 14], 14: [11, 9],  9: [14, 12], 12: [9, 5],   5: [12, 20]
        }

        # Évaluation physique du tir selon la précision du niveau (Exact, Voisin, Miss)
        roll = random.randint(1, 100)

        if roll <= p_exact:
            # Succès exact de la cible voulue
            return f"{mult}{base_val}"
        elif roll <= p_exact + p_neighbor:
            # Raté de précision : la fléchette dévie sur un segment voisin physique
            neighbors = dartboard_neighbors.get(base_val, [1, 5])
            hit_val = random.choice(neighbors)
            
            # Si le PNJ visait un Double ou Triple et rate sa précision, la fléchette glisse en Simple
            if mult in ['D', 'T']:
                mult = 'S'
                
            return f"{mult}{hit_val}"
        else:
            # Raté total (Miss)
            return 'MISS'


   # Actions done before each dart throw - for example, check if the player is allowed to play
   def pre_dart_check(self,players,actual_round,actual_player,player_launch):
        return_code = 0

        # Set score at startup
        if actual_round == 1 and player_launch == 1 and actual_player == 0:
            try:
                LST = self.check_handicap(players)
            except Exception as e:
                self.logs.error("Handicap failed : {}".format(e))
            for player in players:
                # Init score
                player.score = 0

            #change background
            self.display.display_background('bg_tower')

            # Etage du diademe choisi au hasard en début de game
            for _,player in enumerate(players):
                player.crownfloor = random.randint(4, 10)
                player.home = random.randint(1, 20)

        # Each new player
        if player_launch == 1:
            players[actual_player].round_points = 0
            self.save_turn(players)
            players[actual_player].pre_play_score = players[actual_player].score # Backup current score

            #Reset display Table
            players[actual_player].columns = []
            # Clean all next boxes
            for _ in range(0, 2):
                players[actual_player].columns.append(['', 'int'])
            
            ## ajout - a chaque premier tour le chiffre du joueur change
            for _,player in enumerate(players):
                player.home = random.randint(1, 20)
           
            # set dragon and flower segments
            hits = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
            hits.pop(players[actual_player].home - 1)
            h = random.randint(0,len(hits) - 1)
            players[actual_player].flower_segment = hits[h]
            hits.pop(h)
            h = random.randint(0,len(hits) - 1)
            d1 = hits[h]
            hits.pop(h)
            h = random.randint(0,len(hits) - 1)
            d2 = hits[h]
            hits.pop(h)
            h = random.randint(0,len(hits) - 1)
            d3 = hits[h]
            if self.dragon_hard:
                players[actual_player].dragonSegments = [d1, d2, d3]
            else :
                players[actual_player].dragonSegments = [d1, d2]
            players[actual_player].flowersNbHit = 0

            self.nb_dartsHitInTurn = 0


        # Display target color of player
        segments = {}
        if players[actual_player].score < self.floors :
            # (the display « Moderne » : his number in his colour, as on the screen)
            home = self.led_color(players[actual_player]) if self.display_mode == 'modern' else 'green'
            segments[f'S{players[actual_player].home}'] = str(home)
            segments[f'D{players[actual_player].home}'] = str(home)
            segments[f'T{players[actual_player].home}'] = str(home)

        if not players[actual_player].questFlowersDone :
            segments[f'S{players[actual_player].flower_segment}'] = str('blue')
            segments[f'D{players[actual_player].flower_segment}'] = str('blue')
            segments[f'T{players[actual_player].flower_segment}'] = str('blue')

        if not players[actual_player].questDragonDone :
            for segment in players[actual_player].dragonSegments :
                segments[f'S{segment}'] = str('red')
                segments[f'D{segment}'] = str('red')
                segments[f'T{segment}'] = str('red')

        if players[actual_player].crownfloor == players[actual_player].score and not players[actual_player].questCrownDone :
            for index in range(1, 21) :
                segments[f'D{index}'] = str('purple')
                segments[f'T{index}'] = str('purple')

        leds = "|".join("{}#{}".format(*s) for s in segments.items()) #convertion du dict segments en string
        self.rpi.set_target_leds(leds)

        return return_code

   def early_player_button(self, players, actual_player, actual_round):
        """
        Function launched when the next player button before having launched all his darts
        """

        # darts_thrown for missing target
        players[actual_player].darts_thrown = self.nb_darts
        self.logs.debug("nb_dartsHitInTurn : {}/{}".format(self.nb_dartsHitInTurn, self.nb_darts))

        players[actual_player].score -= self.nb_darts - self.nb_dartsHitInTurn
        players[actual_player].score = max(0, players[actual_player].score)
        self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_down', 'videos'))

        return 4
   
   def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        print('miss')
        #players[actual_player].columns[6] = (self.moyenne, 'int')
        #players[actual_player].columns[player_launch-1] = ('MISS', 'str')
        self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
        # A dart out of the target (« pneu ») : one floor down (above the floor of the diadem : back to it)
        players[actual_player].score = max(0, players[actual_player].score - 1)
        # (counted as played : Joueur suivant takes one floor only for each dart not thrown)
        self.nb_dartsHitInTurn += 1

   def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        return_code = 0
        
        handler = self.init_handler()

        self.show_hit = False

        # Record total dart thrown, total hits (S=1, D=2, T=3) and refresh players stats
        players[actual_player].darts_thrown += 1
        self.nb_dartsHitInTurn+= 1

        # stock the segment hitted
        #players[actual_player].columns[player_launch-1] = (hit[1:],'int')

        # test multiplicateur
        multi = 1
        if hit[:1] == 'D' :
            multi = 2
        if hit[:1] == 'T' :
            multi = 3

        # check quest crown
        if multi > 1 and players[actual_player].score == players[actual_player].crownfloor and not players[actual_player].questCrownDone:
            players[actual_player].questCrownDone = True
            self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_crown', 'videos'))
        # opponent down
        elif hit == 'SB' :
            for i, player in enumerate(players):
                if i != actual_player :
                   player.score -= 1
                   if player.score < 0:
                      player.score = 0
            self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_down', 'videos'))

        # cancel opponent quest
        elif hit == 'DB' :
            for i, player in enumerate(players):
                if i != actual_player :
                    if player.questFlowersDone:
                        player.questFlowersDone = False
                    elif player.questDragonDone:
                        player.questDragonDone = False
                    else :
                        # no quest -> down floors
                        player.score -= 2
                        if player.score < 0:
                            player.score = 0
            self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_dbull', 'videos'))

        # check quest flowers
        elif players[actual_player].flower_segment == int(hit[1:]) and not players[actual_player].questFlowersDone:
            players[actual_player].flowersNbHit += multi
            if players[actual_player].flowersNbHit >= 2:
                players[actual_player].questFlowersDone = True
                self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_flowers2', 'videos'))
            else :
                self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_flowers1', 'videos'))

        # check quest dragon
        elif int(hit[1:]) in players[actual_player].dragonSegments and not players[actual_player].questDragonDone:
            players[actual_player].dragonSegments.remove(int(hit[1:]))
            if len(players[actual_player].dragonSegments) == 0 :
                players[actual_player].questDragonDone = True
                self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_dragon2', 'videos'))
            else :
                self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_dragon1', 'videos'))

        # check segment home
        elif players[actual_player].home == int(hit[1:]) and players[actual_player].score < self.floors:
            players[actual_player].score += multi
            if players[actual_player].score > self.floors:
                players[actual_player].score = self.floors
            self.video_player.play_video(self.display.file_class.get_full_filename('tower/tower_up', 'videos'))
        else:
            self.show_hit = True
            self.display.sound_for_touch(hit) # Touched !


        # test for a winner
        if  players[actual_player].score >= self.floors and players[actual_player].questCrownDone and players[actual_player].questDragonDone and players[actual_player].questFlowersDone :
            self.winner =  players[actual_player].ident
            return_code = 3

            # calcul the score for the reorder players on the next game
            for player in players:
                if player.questFlowersDone :
                    player.score += 100
                if player.questDragonDone :
                    player.score += 100
                if player.questCrownDone :
                    player.score +=100

        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)
        handler['return_code'] = return_code
        return handler
        
        #return return_code

   ###############
   # Method to frefresh player.stat - Adapt to the stats you want. They represent mathematical formulas used to calculate stats. Refreshed after every launch
   def refresh_stats(self, players, actual_round):
      for player in players:
         player.stats['Points Per Round'] = player.show_ppr()

   ###############
   # Set if a message is shown to indicate the segment hitted !
   #
   def display_segment(self):
      return self.show_hit

     ###############
   # Refresh In-game screen
   #
   def refresh_game_screen(self, players, actual_round, max_round, RemDarts, nb_darts, logo, headers, actual_player,TxtOnLogo=False, Wait=False, OnScreenButtons=None, showScores=True, end_of_game=False, endOfSet=None, Set=None, MaxSet=None):
      if self.display_mode == 'modern':
          try:
              return self.refresh_game_screen_modern(players, actual_round, max_round, actual_player, logo, OnScreenButtons, end_of_game, Set, MaxSet)
          except Exception:    # pylint: disable=broad-except
              # An error in the display « Moderne » : the game goes on in the classic display
              self.modern_fallback()
       # do not show the table scores
      ClickZones = {}

      # Clear
      self.display.screen.fill((0, 0, 0))
      # background image
      self.display.display_background('bg_tower')

      # show players pictures and state
      #scale img 507 * 1978
      boxW = self.display.res['x'] / (len(players) + 1)
      scaley = self.display.res['y'] * 3 / 4
      scalex = 507 * scaley / 1978
      x = boxW - scalex / 2

      txtH = 70 * self.display.res['y'] / 1080
      y = self.display.res['y'] - scaley - txtH

      for i,player in enumerate(players):
          # display quests dones for all players
          icow = txtH * 2 / 3
          self.display.blit_rect(x + scalex / 2, y + scaley - icow * 3 - 1, scalex / 2 + icow + 1, icow * 3 + 2, (20, 20, 20))

          self.display.display_image(self.display.file_class.get_full_filename('tower/flowers', 'images'), x + scalex, y + scaley - icow * 3, icow, icow, True, False, False)
          if player.questFlowersDone :
              self.display.display_image(self.display.file_class.get_full_filename('tower/quest_done', 'images'), x + scalex, y + scaley - icow * 3, icow, icow, True, False, False)

          self.display.display_image(self.display.file_class.get_full_filename('tower/dragon', 'images'), x + scalex, y + scaley - icow * 2, icow, icow, True, False, False)
          if player.questDragonDone :
              self.display.display_image(self.display.file_class.get_full_filename('tower/quest_done', 'images'), x + scalex, y + scaley - icow * 2, icow, icow, True, False, False)

          self.display.display_image(self.display.file_class.get_full_filename('tower/crown_1', 'images'), x + scalex, y + scaley - icow, icow, icow, True, False, False)
          if player.questCrownDone :
              self.display.display_image(self.display.file_class.get_full_filename('tower/quest_done', 'images'), x + scalex, y + scaley - icow, icow, icow, True, False, False)

          self.display.display_image(self.display.file_class.get_full_filename(f'tower/tower_{player.ident + 1}', 'images'), x, y, scalex, scaley, True, False, False)

          if i == actual_player :
              self.display.blit_text(player.name+' ('+str(player.score)+'/12)', x, y + scaley, scalex, txtH, color=(255, 255, 255))
              #show tower up segment (home)
              self.display.blit_text(str(players[actual_player].home), x + scalex / 2, y + scaley - txtH * 3 / 2, scalex / 3, txtH * 3 / 2, color=(255, 255, 255))
          else :
              self.display.blit_text(player.name+' ('+str(player.score)+'/12)', x, y + scaley, scalex, txtH, color=(150, 0, 0))

          #show the knights 137*192, step 109
          step = 105 * scaley / 1978
          ky = step * 2
          kw = 137 * ky / 192
          self.display.display_image(self.display.file_class.get_full_filename(f'tower/tower_knight{player.ident+1}', 'images'),x + scalex / 2 - kw, y + scaley - ky - player.score * step, kw, ky, True, False, False)
          self.display.display_image(self.display.file_class.get_full_filename('tower/tower_crown.png', 'images'), x + scalex / 2, y + scaley - kw / 6 - player.crownfloor * step, kw, kw / 3, True, False, False)

          x += boxW

      # show quests
      width = self.display.res['x'] / 3
      self.display.display_image(self.display.file_class.get_full_filename('tower/flowers', 'images'),0, 0, y, y, True, False, False)
      if players[actual_player].questFlowersDone:
          self.display.display_image(self.display.file_class.get_full_filename('tower/quest_done', 'images'),0, 0, y, y, True, False, False)
      else:
          if players[actual_player].flowersNbHit>0:
              self.display.blit_text(str(players[actual_player].flower_segment) ,y,0,y,y, color=(255,255,255))
          else:
              self.display.blit_text(f"{players[actual_player].flower_segment}/{players[actual_player].flower_segment}", y, 0, y, y, color=(255, 255, 255))

      self.display.display_image(self.display.file_class.get_full_filename('tower/dragon', 'images'),width, 0, y, y, True, False, False)
      if players[actual_player].questDragonDone:
          self.display.display_image(self.display.file_class.get_full_filename('tower/quest_done', 'images'),width, 0, y, y, True, False, False)
      else:
          self.display.blit_text('/'.join(str(x) for x in players[actual_player].dragonSegments), width + y, 0, width - y,y, color=(255 ,255 ,255))

      self.display.display_image(self.display.file_class.get_full_filename('tower/crown_1', 'images'), width * 3 - y * 2, 0, y, y, True, False, False)
      if players[actual_player].questCrownDone:
          self.display.display_image(self.display.file_class.get_full_filename('tower/quest_done', 'images'), width * 3 - y * 2, 0, y, y, True, False, False)
      else:
          self.display.blit_text(str(players[actual_player].crownfloor) ,width * 3 - y, 0, y, y, color=(255, 255, 255))

      if end_of_game:
          ClickZones = self.display.end_of_game_menu(logo, stat_button=False)

      self.display.update_screen()

      return [ClickZones]

   @staticmethod
   def led_color(player):
      ''' His colour for the leds of the target '''
      try:
         return '({},{},{})'.format(*[int(c) for c in tuple(player.color)[:3]])
      except (TypeError, ValueError):
         return 'white'

   def tower_floor(self, player):
      ''' His floor (the end of the game adds 100 points per quest done, to order the players) '''
      score = player.score
      if score > self.floors:
         score -= 100 * sum((player.questFlowersDone, player.questDragonDone, player.questCrownDone))
      return max(0, min(self.floors, score))

   def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
      '''
      Its own screen (layout_tower) : the tower of each player, his knight at his floor, his quests
      '''
      lang = self.display.lang
      image = lambda name: self.display.file_class.get_full_filename(f'tower/{name}', 'images')
      for entry, player in zip(data['players'], players):
         flowers = lang.translate('modern-tower-flowers').replace('{n}', str(player.flower_segment)).replace('{k}', str(min(2, player.flowersNbHit)))
         dragon = lang.translate('modern-tower-dragon').replace('{n}', ' · '.join(str(s) for s in player.dragonSegments))
         crown = lang.translate('modern-tower-crown').replace('{n}', str(player.crownfloor))
         done = {'flowers': player.questFlowersDone, 'dragon': player.questDragonDone, 'crown': player.questCrownDone}
         texts = {'flowers': flowers, 'dragon': dragon, 'crown': crown}
         entry.update({'home': player.home, 'floor': self.tower_floor(player), 'crownfloor': player.crownfloor, 'done': done,
                       'quests': [(key, lang.translate('modern-tower-done') if done[key] else texts[key]) for key in ('crown', 'flowers', 'dragon')],
                       'tower': image(f'tower_{player.ident % 6 + 1}'), 'knight': image(f'tower_knight{player.ident % 6 + 1}')})
         if not end_of_game:
            entry['score'] = self.tower_floor(player)
      display = self.display
      if not (display.in_theme_images(display.game_background_name(self.logo)) or display.in_theme_images(display.GAMES_BACKGROUND)):
         data['background'] = display.file_class.get_full_filename('bg_tower', 'images')
      data.update({'layout': 'tower',
                   'tower': {'floors': self.floors,
                             'title': lang.translate('modern-tower-title').replace('{n}', str(self.floors)),
                             'home_label': lang.translate('modern-tower-home'),
                             'floor_label': lang.translate('modern-tower-floor'),
                             'bulls': lang.translate('modern-tower-bulls'),
                             'icons': {'flowers': image('flowers'), 'dragon': image('dragon'), 'crown': image('crown_1'),
                                       'marker': image('tower_crown')}}})
