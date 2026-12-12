#show_message -*- coding: utf-8 -*-
# Original Game : Robin Drink by David !
# Modified Game : Robin Strip by LaDite

######
from include import cplayer
from include import cgame
from include import crobin
import random
import subprocess
import pygame
from addons import Colors

# Dictionnay of options - Text format only
OPTIONS = {'theme': 'default', 'display': 'modern', 'max_round': 5, 'mode_random': True, 'mix': False, 'chaos': False}
# The display : Classique or Moderne (its own screen : include/crobin.py, layout_robin)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
# background image - relative to images folder - Name it like the game itself
LOGO = 'Robin_Strip.png' # background image
# Columns headers - Better as a string
HEADERS = [ "#","PTS" ] # Columns headers - Must be a string
# How many darts per player and per round ? Yes ! this is a feature :)
NB_DARTS = 2 # How many darts per player and per round
# Dictionary of stats and display order (For example : Points Per Darts and avg are displayed in ascending order)
GAME_RECORDS = {'Points Per Round':'DESC'}
VERSION = '1.00'
  
#### **** Modification du nb de segment par joueurs, faire des tests pour voir ce qui est le mieux
#### **** Le reste des segments sont neutres, les adversaires remettent un veteemnt
NbSegmentsForOpponents = 2  # nombre de segments pour faire boire un adversaire en le designant avec la deuxieme flechette
NbSegmentsForRandom = 5     # nombre de segments pour faire boire un adversaire aléatoire
NbSegmentsForPlayer = 7     # nombre de segments pour faire le joueur courant

segmentsForTarget = [
([12,5],'red','R'),
([18,4],'green','G'),
([8,11],'blue','B'),
([10,15],'brown','M'),
([3,19],'yellow','Y'),
([14,9],'purple','P'),
([13,6],'orange','O'),
([7,16],'deeppink','D'),
([17,2],'silver','S'),
([20,1],'tan','T')
]


def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players >= 1 and nb_players <= 10, VERSION, 10

#Extend the basic player
class CPlayerExtended(cplayer.Player):
    def __init__(self, ident, nb_columns, interior=False):
        super().__init__(ident, nb_columns, interior)

        # Init Player Records to zero
        for record in GAME_RECORDS:
            self.stats[record] = '0'

# Class of the real game
class Game(crobin.RobinModern, cgame.Game):
   # (the display « Moderne » : its texts and sounds, its pictures)
   ROBIN_PREFIX = 'robin_strip'
   ROBIN_IMAGES = 'robin_strip'
   ROBIN_BACK = 'bg_robin_strip_back'

   def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
      super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
      # For rpi
      self.rpi = rpi
      self.logo = LOGO
      self.headers = HEADERS
      self.nb_darts = NB_DARTS
      self.nb_players = nb_players
      self.options = options
      # game_records is the dictionnary of stats (see above)
      self.game_records = GAME_RECORDS

      # Create locale instance
      self.max_round = int(options['max_round'])
      self.random = options['mode_random']
      if options['chaos']:
          self.time = 3000
      self.currentMulti = 1

      # tailles des elements
      self.space = self.display.res['y'] / 20
      self.bh = self.display.res['y'] / 10
      self.targetH = self.display.res['y'] - self.bh * 2 - self.space * 2
      self.bw = (self.display.res['x'] - self.targetH) / 2 - self.space * 2

      # position des box des joueurs (x,y)
      self.pos = [
      (0, self.display.res['y']/5),
      (self.display.res['x']-self.bw-self.space, self.display.res['y']/5),
      (0,self.display.res['y']*3/5),
      (self.display.res['x']-self.bw-self.space,self.display.res['y']*3/5),
      (self.display.res['x'] / 2 - self.bw/2 ,self.display.res['y']-self.bh),
      (0,self.display.res['y']*2/5),
      (self.display.res['x']-self.bw-self.space,self.display.res['y']*2/5),
      (0,self.display.res['y']*4/5),
      (self.display.res['x']-self.bw-self.space,self.display.res['y']*4/5),
      (self.display.res['x'] / 2 - self.bw/2 ,0)
      ]

      if nb_players < 5:
          segmentsForTarget[0] = ([5,12,9,14],segmentsForTarget[0][1],segmentsForTarget[0][2])
          segmentsForTarget[1] = ([1,18,4,13],segmentsForTarget[1][1],segmentsForTarget[1][2])
          segmentsForTarget[2] = ([8,16,7,19],segmentsForTarget[2][1],segmentsForTarget[2][2])
          segmentsForTarget[3] = ([10,15,2,17],segmentsForTarget[3][1],segmentsForTarget[3][2])
      elif nb_players < 7:
          segmentsForTarget[0] = ([9,5,12],segmentsForTarget[0][1],segmentsForTarget[0][2])
          segmentsForTarget[1] = ([1,18,4],segmentsForTarget[1][1],segmentsForTarget[1][2])
          segmentsForTarget[2] = ([7,16,19],segmentsForTarget[2][1],segmentsForTarget[2][2])
          segmentsForTarget[3] = ([6,10,15],segmentsForTarget[3][1],segmentsForTarget[3][2])
          segmentsForTarget[4] = ([3,17,2],segmentsForTarget[4][1],segmentsForTarget[4][2])
          segmentsForTarget[5] = ([14,11,8],segmentsForTarget[5][1],segmentsForTarget[5][2])

      # gestion de l'affichage du segment
      self.show_hit = True
      self.firstStart = True

      ### pour contrer la double penalite
      self.missdarts = True
      # Moderne by default (its own screen, the fewest drinks the best) ; the display saved by the player is kept
      self.display_mode = options.get('display', 'modern')
      self.modern = None
      self.modern_own = True
      self.modern_low = True

   # Actions done before each dart throw - for example, check if the player is allowed to play
   def pre_dart_check(self,players,actual_round,actual_player,player_launch):
        return_code = 0

        handler = self.init_handler()
        
        self.player_launch = player_launch

        self.display.specialbg = 'bg_robin_strip.jpg'

        # Set score at startup
        if actual_round == 1 and player_launch == 1 and actual_player == 0 and self.firstStart:
            try:
                LST = self.check_handicap(players)
            except Exception as e:
                self.logs.error("Handicap failed : {}".format(e))
            for player in players:
                # Init score
                player.score = 0

            #change background
            self.display.display_background('bg_robin_strip')

            self.firstStart = False

        # Each new player
        if player_launch == 1:
            players[actual_player].round_points = 0
            self.save_turn(players)
            players[actual_player].pre_play_score = players[actual_player].score # Backup current score

            #Reset display Table
            players[actual_player].columns = []
            # Clean all next boxes
            for _ in range(0, 2):
                players[actual_player].columns.append(['','int'])

            # The zones of the first dart (option « Mélange » : the simples, doubles and triples each on its own)
            segments = self.robin_draw_first(actual_player, (NbSegmentsForOpponents, NbSegmentsForRandom, NbSegmentsForPlayer))

            self.nb_darts = 2
            
        #show opponents choosing targets
        if player_launch == 2 :
            # mode random : the zones of the players drawn again
            if self.random:
                self.robin_draw_targets(players)
            segments = self.robin_target_leds(players)

        # show segments led
        segmentsAsStr = "|".join("{}#{}".format(*s) for s in segments.items()) #convertion du dict segments en string
        self.rpi.set_target_leds(segmentsAsStr)

        #return return_code
        handler['return_code'] = return_code
        return handler


   # Function launched when the  put player button before having launched all his darts
   def early_player_button(self,players,actual_player,actual_round):
        print('self.missdarts')
        print(self.missdarts)
        if not self.missdarts : 
            players[actual_player].score+=1
            self.show_message('player',players[actual_player],1)
        else :
            print('ne compte pas de penalite car deja mise avec missdarts')
            self.missdarts = False
        
        # Jump to next player by default
        return_code=1
        
        return return_code
        
   def miss_button(self, players, actual_player, actual_round, player_launch):
        """
        EMPTY
        """
        self.robin_dart(actual_player, actual_round, 'MISS')
        self.display.play_sound('miss')
        print('player-launch')
        print(player_launch)       
        return_code=1
        
        if player_launch == 1 :
          self.nb_darts = 1
          players[actual_player].score+=1
          self.show_message('player',players[actual_player],1)
          self.missdarts = True
        
        '''
        if player_launch == 2 :
          self.show_message('pass',players[actual_player],multi)
          print('lance 2 ')
          #return_code = 4
        '''
        #pass
        
   def post_dart_check(self,hit,players,actual_round,actual_player,player_launch):
        self.robin_dart(actual_player, actual_round, hit)
        # (the part hit blinks on the screen, before the message)
        self.robin_blink(hit)

        handler = self.init_handler()
        return_code = 0
        self.show_hit = False

        self.display.sound_for_touch(hit) # Touched !

        # Record total dart thrown, total hits (S=1, D=2, T=3) and refresh players stats
        players[actual_player].darts_thrown += 1


##### **** Pour eviter de retirer trop de vetement en une fois, mettre le multiplicateur (multi) a 1 pour DOUBLE et TRIPLE

        # test multiplicateur
        multi = 1
        if hit[:1] == 'D' :
            multi = 1
        if hit[:1] == 'T' :
            multi = 1

        # test DB : all opponents drink
        if hit[1:] == 'B' :
            for p in players:
                if p.ident != actual_player :
                    p.score+=multi
            self.show_message('all',players[actual_player],multi)
            return_code = 4

        elif player_launch == 1 :
            self.currentMulti = multi


##### **** Pour afficher les messages (showmessage), les modifs se font dans LOCALE

            # an opponent have to drink
            if self.robin_in(hit, self.segmentsOpponents) :
                self.show_message('targetOpponent',players[actual_player],multi,delay = 3000)

            # a random opponent have to drink
            elif self.robin_in(hit, self.segmentsRamdom) :
                op = self.random_opponent(players,actual_player)
                players[op].score+=multi
                self.show_message('opponent',players[op],multi)
                return_code = 4

            # the player have to drink
            elif self.robin_in(hit, self.segmentsPlayer) :
                players[actual_player].score+=multi

                self.show_message('player',players[actual_player],multi)
                return_code = 4

            # pass, no penalty
            else :
                self.show_message('pass',players[actual_player],multi)
                return_code = 4
        else :
            if multi > self.currentMulti :
                self.currentMulti = multi

            # choosing opponent dart
            opponentHitted = False
            for i,p in enumerate(players) :
                if self.robin_in(hit, segmentsForTarget[i][0]) :
                    p.score+=self.currentMulti
                    opponentHitted = True
                    self.show_message('opponent',p,self.currentMulti)

            if not opponentHitted :
                self.show_message('pass',players[actual_player],self.currentMulti)
                return_code = 4

        # Check for end of game (no more rounds to play)
        if (player_launch == self.nb_darts or return_code==4)and actual_round >= self.max_round and actual_player == len(players)-1:
          self.winner = self.robin_winner(players)
          return_code = 3

        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)
        handler['return_code'] = return_code
        return handler

        #return return_code

   def robin_winner(self, players):
        ''' The one with the fewest points (the first of them if tied) '''
        bestscoreid = -1
        bestscore = 10000
        for player in players:
           if player.score < bestscore:
              bestscore = player.score
              bestscoreid = player.ident
        return bestscoreid

   def post_round_check(self, players, actual_round, actual_player):
        '''
        End of the last round : the last turn ended by a miss or Joueur suivant (post_dart_check not
        run) ; the default ends it only after one more round (actual_round > max_round)
        '''
        if actual_round >= self.max_round and actual_player == len(players) - 1:
            self.winner = self.robin_winner(players)
            return self.winner
        return -2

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
      self.display.display_background('bg_robin_strip_back')

      if not end_of_game:
          rect = (self.display.res['x'] / 2 - self.targetH/2 ,self.display.res['y'] / 2 - self.targetH / 2, self.targetH, self.targetH)
          self.display.display_image(self.display.file_class.get_full_filename('robin_strip/robin_strip_target', 'images'),rect[0], rect[1], rect[2], rect[3], True, False, False)

          if self.player_launch == 1:
              for s in self.segmentsOpponents:
                self.display.display_image(self.display.file_class.get_full_filename(f'robin_strip/G{s}', 'images'), rect[0], rect[1], rect[2], rect[3], True, False, False)
              for s in self.segmentsRamdom:
                self.display.display_image(self.display.file_class.get_full_filename(f'robin_strip/B{s}', 'images'), rect[0], rect[1], rect[2], rect[3], True, False, False)
              for s in self.segmentsPlayer:
                self.display.display_image(self.display.file_class.get_full_filename(f'robin_strip/R{s}', 'images'), rect[0], rect[1], rect[2], rect[3], True, False, False)
          else:
              for player in players:
                for s in segmentsForTarget[player.ident][0]:
                   self.display.display_image(self.display.file_class.get_full_filename(f'robin_strip/{segmentsForTarget[player.ident][2]}{s}', 'images'),rect[0], rect[1], rect[2], rect[3], True, False, False)

          for player in players :
            selected = (1 if player.ident == actual_player else 0)
            self.show_player_name(player, Colors.Colors.get(segmentsForTarget[player.ident][1], 'black'), selected)

          self.display.update_screen()
      else :
          ClickZones = self.display.end_of_game_menu(logo, stat_button=False)
          return ClickZones

      return [ClickZones]

   def random_opponent(self, players, actual_player) :
      """
      Show the selection of a random player
      """

      handler = self.init_handler()

      # list to random without actual player
      pls = []
      for j in range(0,len(players)) :
        if j != actual_player :
          pls.append((players[j], j))

      o = random.randint(0, len(pls) - 1)

      self.robin_sound('robin_strip_random')
      # The display « Moderne » : the light on the panels beside the target
      if self.robin_roulette(players, actual_player, pls[o][1]):
          return pls[o][1]

      nb = 24 + random.randint(1, len(self.target_order))
      # (the light stops on the one chosen)
      nb += (o - (nb - 2)) % len(pls)
      seg = 1
      p = 0
      for i in range(0, nb - 1):
          self.show_player_name(pls[p][0], (0, 0, 0), 2)

          rect = ((self.display.res['x'] - self.targetH) / 2, (self.display.res['y'] - self.targetH) / 2, self.targetH, self.targetH)

          self.display.display_image(self.display.file_class.get_full_filename('robin_strip/robin_strip_target', 'images'), rect[0], rect[1], rect[2], rect[3], True, False, False)
          self.display.display_image(self.display.file_class.get_full_filename(f'robin_strip/R{self.target_order[seg % 20]}', 'images'), rect[0], rect[1], rect[2], rect[3], True, False, False)

          self.display.update_screen(rect=(rect[0], rect[1], rect[2], rect[3]))
          self.show_player_name(pls[p][0], (0, 0, 0), 0)

          seg = seg + 1
          p = (p + 1) % len(pls)
          
      # (the index of the player : the one in the list without the player who plays was given)
      return pls[o][1]

   def show_player_name(self, player, color, selected) :
       """
       Show player name
       """

       self.display.display_image(self.display.file_class.get_full_filename(f'robin_strip/robin_player_sel{selected}', 'images'),self.pos[player.ident][0], self.pos[player.ident][1], self.bw, self.bh, True, False, False)
       self.display.blit_text(f"{player.name}  : {player.score}", self.pos[player.ident][0], self.pos[player.ident][1], self.bw, self.bh, color=color)
       self.display.update_screen(rect=(self.pos[player.ident][0], self.pos[player.ident][1], self.bw, self.bh))

   def show_message(self, typeMessage, player, multi, delay=4000, refreshbackground=True) :
      """
      Show message on screen
      """

      handler = self.init_handler()

      if refreshbackground and not self.robin_veil():
          self.display.display_background('bg_robin_strip_back')

      message = self.phrase('rien a dire...')
      numImg = random.randint(1, 6)

      if typeMessage == 'opponent' :
          message = self.display.lang.translate('robin_strip-opponent')
          #self.display.play_sound('robin_strip_opponent')
          handler['sound'] = 'robin_strip_opponent'
      if typeMessage == 'targetOpponent' :
          message = self.display.lang.translate('robin_strip-targetOpponent')
          #self.display.play_sound('robin_strip_targeted')
          handler['sound'] = 'robin_strip_targeted'
      elif typeMessage == 'player' :
          message = self.display.lang.translate('robin_strip-player')
          #self.display.play_sound('robin_strip_player')
          handler['sound'] = 'robin_strip_player'
      elif typeMessage == 'all' :
          message = self.display.lang.translate('robin_strip-all')
          #self.display.play_sound('robin_strip_bull')
          handler['sound'] = 'robin_strip_bull'
          numImg = 0
      elif typeMessage == 'pass' :
          message = self.display.lang.translate('robin_strip-pass')
          #self.display.play_sound('robin_strip_pass')
          handler['sound'] = 'robin_strip_pass'

      self.robin_sound(handler['sound'])
      glasses = f"{multi} {self.display.lang.translate('robin_strip-glasses') if multi>1 else self.display.lang.translate('robin_strip-glass')}"
      message = message.replace('#drink#',glasses).replace("#PlayerName#",player.name)

      x = self.display.res['x'] / 6
      y = self.display.res['y'] / 5 * 2
      w = self.display.res['x'] * 2 / 3
      h = self.display.res['y'] / 5
      self.display.display_image(self.display.file_class.get_full_filename('robin_strip/robin_strip_box', 'images'), x, y - h / 3, w, h + h * 2 / 3, True, False, False)

      self.display.display_image(self.display.file_class.get_full_filename(f'robin_strip/robin_strip_img_{numImg}', 'images'), x - h / 3, y + h / 2, h, h * 2, True, False, False)

      # (the text inside the frame of the box : on a narrow screen (portrait), its width sizes the text,
      # which went from one edge of the box to the other)
      pad = w * 0.07
      self.display.blit_text(message.split("\n")[0], x + pad, y, w - 2 * pad, h / 2, color=(0, 0, 0))
      self.display.blit_text(message.split("\n")[1], x + pad, y + h / 2, w - 2 * pad, h / 2, color=(30, 0, 0))

      self.display.update_screen()

      pygame.time.wait(delay)
      
      return handler

