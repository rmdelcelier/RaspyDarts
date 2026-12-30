"""
Generic game class
"""
from copy import deepcopy  # For backupTurn
import collections
import math
import os
import random
import sys
import time
### TROPHEES
from include import cplayer
from include import ctrophies

# The option « Affichage » of the games drawn by the common screen (their OPTION_CHOICES) : the classic
# table, or the display « Moderne » (include/cmodern.py, Game.modern_data)
DISPLAY_CHOICES = [('classic', 'ho_one-display-classic'), ('modern', 'ho_one-display-modern')]
# The option « Sens » of Cricket, Mickey and Scram Cricket : the numbers in rows (vertical) or in
# columns (horizontal)
SENS_CHOICES = [('vertical', 'modern-sens-vertical'), ('horizontal', 'modern-sens-horizontal')]
# A number of rounds from which it is only a safety limit (the game ends otherwise) : not shown
MODERN_ROUND_LIMIT = 99
# The columns of the classic display the display « Moderne » shows already (darts, round, averages)
MODERN_SHOWN_COLUMNS = ('D1', 'D2', 'D3', 'RND', 'ROUND', 'PPD', 'PPR')

# What Retour does not put back with what the game keeps (Game.game_state) : the backups themselves, the
# options, what the display « Moderne » measured at the beginning of each turn, the intro already played
NOT_IN_STATE = ('backups', 'stat_backups', 'state_backups', 'turn_backups', 'backup_key', 'backup_reached',
                'backup', 'previous_backup', 'options', 'modern_turn_starts', 'intro_done')

# This class is used for common methods and var shared by games - All games have a inherited version of this class

class Game:
    """
    Generic game class
    """
    # The average on the screen of the end of the game : the MPR (games counting marks), else the points a dart
    END_MPR = False
    # What this game keeps after Retour, besides NOT_IN_STATE (drawn or chosen once for the round)
    KEPT_BY_RETOUR = ()

    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player, free_launch=False, game_is_ok_for_color = True):   
        self.logs = logs
        self.options = options
        self.game = game
        self.free_launch = free_launch
        self.game_is_ok_for_color = game_is_ok_for_color  
        self.nb_players = nb_players
        self.config = config
        self.display = display
        self.infos = ""
        self.game_records = []
        self.time = 0
        self.nbcol = int(self.config.get_value('SectionGlobals', 'nbcol'))
        self.random_from_net = False
        # Init and Override default scores if relevant
        self.score_map = deepcopy(self.config.default_score_map)
        # For Raspberry
        self.rpi = rpi
        # For Raspberry DMD
        self.dmd = dmd
        # For Raspberry Video Player
        self.video_player = video_player
        self.play_video = False
        self.max_round = 10
        self.nb_darts = 3
        # The display « Moderne » (option display of the game ; classic without it)
        self.display_mode = str(options.get('display', 'classic')) if isinstance(options, dict) else 'classic'
        self.modern = None
        self.modern_usual = {}

        ctrophies.init_trophy_display(self.display)

        self.neighbors = {'1': ['20', '18', '4', '5', 'B'],
                '2': ['17', '15', '3', '10', 'B'],
                '3': ['17', '19', '7', '2', 'B'],
                '4': ['13', '18', '1', '6', 'B'],
                '5': ['20', '12', '1', '9', 'B'],
                '6': ['10', '13', '4', '15', 'B'],
                '7': ['16', '19', '3', '8', 'B'],
                '8': ['11', '16', '7', '14', 'B'],
                '9': ['12', '14', '5', '11', 'B'],
                '10': ['12', '14', '5', '11', 'B'],
                '11': ['14', '8', '9', '16', 'B'],
                '12': ['5', '9', '20', '14', 'B'],
                '13': ['17', '19', '2',  '7', 'B'],
                '14': ['11', '9', '12', '8', 'B'],
                '15': ['2', '10', '6', '17', 'B'],
                '16': ['7', '8', '19', '11', 'B'],
                '17': ['2', '3', '15', '19', 'B'],
                '18': ['1', '4', '13', '20', 'B'],
                '19': ['3', '7', '16', '17', 'B'],
                '20': ['1', '5', '12', '18', 'B']
                }

        self.target_order = [1, 18, 4, 13, 6, 10, 15, 2,
                             17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5, 20]
        self.colors = ['green', 'red', 'blue', 'gold', 'silver']

        # Backups
        self.backups = []
        # The statistics as they were with each backup (Retour puts them back : ctrophies.snapshot)
        self.stat_backups = []
        # What the game itself keeps, as it was with each backup (game_state)
        self.state_backups = []
        # The backups of the last turn played, {(round, player): backups} (backup_turn), then the turn
        # being played and the darts it reached
        self.turn_backups = {}
        self.backup_key, self.backup_reached = None, 0

        self.show_segment = True
        self.show_dmd = True
        self.infos = ''
        self.winner = -1
        self.lf = '\n'
        self.intro_done = False

    def phrase(self, text, /, **values):
        '''
        A text of the game in the language of the borne (the text of the code is the key of the
        translations, shown as it is without one), its values put in their places : {name}, {n}...
        '''
        translated = self.display.lang.translate(text)
        return translated.format(**values) if values else translated

    def init_handler(self, return_code=0):

        # Examples
        #   To play show : handler['show'] = (players[actual_player].darts, hit, True)
        #   To play a video : handler['video'] = 'SB'
        #   To play a sound : handler['sound'] = hit

        return {'return_code': return_code, 'message': None, 'show': None,
                'video': None, 'sound': None, 'light': None, 'strobe': None,
                'dmd': None, 'speech': None, 'speech_speed': None, 'announcement': None, 'event': None, 'take_shot': None}

    def play_intro(self):
        """
        Play intro : video or sound
        """
        self.logs.debug(f"Try to play intros/intro_{self.game}")
        video = self.display.file_class.get_full_filename(
            f"intros/intro_{self.game}", 'videos')

        sound = self.display.file_class.get_full_filename(
                f"{self.game}_intro", 'sounds')

        # (its screen drawn once the video is seen : not before it ; its sound with it)
        played_video = self.play_start_video(video)
        return self.display.play_sound(sound, family='start'), played_video

    def play_intro_only_video(self):
        """
        Play intro : video
        """
        self.logs.debug(f"Try to play ONLY intros/intro_{self.game}")
        video = self.display.file_class.get_full_filename(
            f"intros/intro_{self.game}", 'videos')

        return self.play_start_video(video)

    def play_start_video(self, video):
        """
        The video of the start of a game, its sound at the volume of its own family of sounds (start_video,
        not the sound of the intro, start) ; False : none wanted (option game_intro_video)
        """
        # (read as it is kept : get_value gives the default for a False just saved in the settings)
        if str(self.display.config.config['SectionGlobals'].get('game_intro_video', True)) == 'False':
            return False
        volume = self.video_player.volume
        # (in millibels : 0 is the full volume, -6000 muted ; from the volume of the game, not from the
        # one of the other videos)
        base = getattr(self.video_player, 'base_volume', volume)
        share = self.display.sound_share('start_video')
        self.video_player.volume = max(-6000, base + round(2000 * math.log10(share))) if share and base > -6000 else -6000
        try:
            played = self.video_player.play_video(video, until_shown=2)
        finally:
            self.video_player.volume = volume
        if played:
            # Its last picture put under it while it plays (raspydarts.py, the wait for its end) : seen
            # at its end until the screen of the game (not the options)
            self.display.game_intro_started(video)
        return played

    def get_score_from_hit(self, hit, sb_value=25, db_value=50):
        """
        Return score from hit
        """
        try:
            if hit == 'SB':
                return sb_value
            if hit == 'DB':
                return db_value

            mult = 1
            if hit[0:1] == 'D':
                mult = 2
            elif hit[0:1] == 'T':
                mult = 3
            return mult * int(hit[1::])
        except:
            return 0

    def split_key(self, hit, multiplier=False):
        """
        Split S1 into S and 1 or 1 and 1 is multiplier is true
        """
        if hit is None:
            return None, None

        if multiplier:
            mult = 1
            if hit[0:1] == 'D':
                mult = 2
            elif hit[0:1] == 'T':
                mult = 3
            return mult, hit[1:]
        return hit[0:1], hit[1:]

    def display_dmd(self):
        """
        Return true if segment should be displayed on DMD
        """
        return self.show_dmd

    def dmd_turn_text(self, players, actual_round, actual_player):
        """
        Text sent to the DMD before the first dart of a player : its name (a game can add to it)
        """
        return players[actual_player].name

    def display_segment(self):
        """
        Return true if segment should be displayed on screen
        """
        return self.show_segment

    def play_show(self, darts, hit, play_special=False):
        """
        Show standard video animation on Raspydarts Video Player
        Return False is show is played else True
        """
        return self.video_player.play_show(darts, hit, play_special)

    def post_pre_dart_check(self, players, actual_round, actual_player, player_launch):
        """
        Special for Simon game
        """
        return 0

    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        """
        Function ran before each dart throw

        Return codes are:
          0 - Jump to next dart
          1 - Jump to next player immediatly
          2 - Game is over
          3 - There is a winner (self.winner must hold winner id)
          4 - The player is not allowed to play (jump to next player)
         Send debug output to log system. Use DEBUG or WARNING or ERROR or FATAL
        """
        self.infos = ''
        return_code = 0
        # infos Can be used to create a per-player debug output
        self.infos += f"### Player {actual_player + 1}: {players[actual_player].name} ###{self.lf}"
        # You will probably save the turn to be used in case of backup turn (every first dart):
        if player_launch == 1:
            players[actual_player].reset_darts()
            self.save_turn(players)
        #####
        # Write your code here.
        #####
        self.logs.debug(self.infos)
        return return_code

        ###############

    def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        """
        Function run after each dart throw
        for example, add points to player
        Check return codes.
        0 : Next dart
        1 : Next player
        2 : Game over (last round reached)
        3 : Winner
        """
        return_code = 0
        ####
        # Main game code will be here
        ####
        players[actual_player].add_dart(player_launch, actual_round, hit)

        # You may want to keep current score (which is displayed in the last column)
        players[actual_player].add_score(self.score_map.get(hit))

        # You may want to keep the "Total Points" (Global amount of grabbed points,
        # follow the player all game long)
        players[actual_player].points += self.score_map.get(hit)

        # You may want to display score on screen
        players[actual_player].columns[player_launch -
                                       1] = [self.score_map.get(hit), 'txt']

        # You may want to count how many touches
        # Simple = 1 touch, Double = 2 touches, Triple = 3 touches
        players[actual_player].increment_hits(hit)

        # You may want to count darts played
        players[actual_player].darts_thrown += 1

        # You may want to play sound if the hit is valid
        self.display.sound_for_touch(hit)

        # It is recommended to update stats every dart thrown
        self.refresh_stats(players, actual_round)

        # Return codes are:
        #  1 - Jump to next player immediately
        #  2 - Game is over
        #  3 - There is a winner (self.winner must hold winner id)
        #  4 - The player is not allowed to play (jump to next player)
        # Return code to main loop
        return return_code

    def post_round_check(self, players, actual_round, actual_player):
        """
        post round check
        Return id of winner, None if none
        -2 : No winner, one more round (Baseball)
        -1 : No winner
        >= 0 : Id of winner
        """
        if actual_round > self.max_round:
            return -1
        else:
            return -2

    def game_stats(self, players, actual_round, scores=None):
        """
        Common Game Stats Handling - Construct stats stable and return it to be displayed
        """
        # New Score method (Sqlite DB)
        if scores is not None:
            data = {}
            for record in self.game_records:
                for player in players:
                    # Keep game name
                    data['game_name'] = self.game
                    # Construct options data
                    data['game_options'] = ""
                    for opts in self.options:
                        data['game_options'] += f'{opts}={self.options[opts]}|'
                    # Game stats must be initated at top of this file
                    data['score_name'] = record
                    # This stat is calculated like this
                    data['score'] = str(player.stats[record])
                    # Playername is obviously consigned
                    data['player_name'] = player.name
                    # Add data to Sqlite DB
                    try:
                        scores.add_score(data)
                    except:  # pylint: disable=bare-except
                        self.logs.error("Error inserting data into local database")
                        return False
        return True

    def get_player_name(self, players, ident):
        """
        Get players's info by ident
        """
        
        # --- AJOUT POUR ENNEMI GAGNE - code "return -1" dans check_winner du jeu ---
        if ident == -1:
            return "Ennemi"
            
        for player in players:
            if player.ident == ident:
                return player.name
        return ''

    def get_darts_thrown(self, players, ident):
        """
        Get player's darts thrown by ident : the count of the main loop (count_dart, once a dart
        thrown or declared missed) ; darts_thrown, counted by add_dart, increment_hits and the games
        too, gave 2 or 3 a dart
        """
        for player in players:
            if player.ident == ident:
                return player.stat_darts
        return None

    def game_state(self):
        """
        What the game itself keeps from a dart to the next (numbers drawn, target of the turn, scores of
        a grid, its own draws...) : its attributes made of plain data and of players, put back with the
        players by Retour
        """
        def plain(value):
            if value is None or isinstance(value, (int, float, str, bytes, cplayer.Player, random.Random)):
                return True
            if isinstance(value, dict):
                return all(plain(key) and plain(one) for key, one in value.items())
            return isinstance(value, (list, tuple, set, frozenset, collections.deque)) and all(plain(one) for one in value)
        return {name: value for name, value in self.__dict__.items()
                if name not in NOT_IN_STATE and name not in self.KEPT_BY_RETOUR and plain(value)}

    def backup_round(self, players, actual_round):
        """
        Backup /restore: In case of BACK or CANCEL button pushed
                BACK   : Cancel the last dart thrown
                CANCEL : Back to first dart
        """
        # (the statistics as they are too : put back with the players, include/ctrophies.py)
        try:
            statistics = ctrophies.snapshot()
        except Exception as error:    # pylint: disable=broad-except
            self.logs.error(f"Statistics : not kept for Retour ({error})")
            statistics = None
        # (copied together : the players the game keeps too stay those of the list)
        saved, state = deepcopy((players, self.game_state()))
        state = (state, set(self.__dict__))
        for kept, value in ((self.backups, saved), (self.stat_backups, statistics), (self.state_backups, state)):
            if len(kept) < actual_round:
                kept.append(value)
            else:
                kept[actual_round - 1] = value

    def backup_turn(self, turn, launch):
        """
        Called before backup_round at each dart, turn = (round, player) : a new turn keeps the backups of
        the one before (as many as the darts it reached : a bust, Joueur suivant before the last dart),
        before its darts write over them ; Retour at the first dart goes back into it (back_to_turn)
        """
        if turn != self.backup_key:
            if turn == (1, 0):
                # (a new set : nothing to go back to)
                self.turn_backups = {}
            elif self.backup_key is not None and self.backup_reached > 0:
                # (0 : a turn passed, the one before it stays the one to go back to)
                reached = self.backup_reached
                self.turn_backups = {self.backup_key: (self.backups[:reached], self.stat_backups[:reached],
                                                       self.state_backups[:reached])}
            self.backup_key, self.backup_reached = turn, 0
            # (a new turn : what the display « Moderne » measured at its beginning, measured again)
            starts = getattr(self, 'modern_turn_starts', None)
            if starts:
                for kept in [kept for kept in starts if kept[1] == turn]:
                    del starts[kept]
        self.backup_reached = max(self.backup_reached, launch)

    def pass_dart(self, launch):
        """
        The player may not throw this dart (pre_dart_check : 4 ; out of the game, a turn to pass) : Retour
        never goes back to it, but to the dart really thrown before
        """
        self.backup_reached = launch - 1

    def modern_turn_start(self, kind, key, make):
        '''
        What the display « Moderne » measured at the first drawing of a turn (the scores, the marks :
        what its volley brought), kept for each turn : a Retour back into the turn before finds it
        again. Forgotten when a turn really begins (backup_turn : the sets begin at the same turn)
        '''
        starts = self.__dict__.setdefault('modern_turn_starts', {})
        if (kind, key) not in starts:
            starts[(kind, key)] = make()
            # (the last turns only)
            for old in list(starts)[:-8]:
                del starts[old]
        return starts[(kind, key)]

    def back_to_turn(self):
        """
        Retour at the first dart : the backups of the last turn played (backup_turn) put back, so that
        its darts can be taken back one by one, or all of it (Annuler). (round, player, dart to throw
        again) ; None : not kept
        """
        if not self.turn_backups:
            return None
        turn, kept = next(iter(self.turn_backups.items()))
        self.backups, self.stat_backups, self.state_backups = (list(one) for one in kept)
        self.backup_key, self.backup_reached = turn, len(self.backups)
        self.turn_backups = {}
        return (*turn, self.backup_reached)

    def restore_round(self, roundtorestore):
        """
        The players, what the game keeps (game_state) and the statistics as before this dart of the
        turn ; the players are given back (None : not kept)
        """
        index = roundtorestore - 1
        if not 0 <= index < len(self.backups):
            return None
        try:
            ctrophies.restore(self.stat_backups[index])
        except Exception as error:    # pylint: disable=broad-except
            self.logs.error(f"Statistics : not put back by Retour ({error})")
        # (copies : the same dart can be taken back again)
        state, names = self.state_backups[index]
        players, state = deepcopy((self.backups[index], state))
        # (made since : not there at that dart)
        for name in self.game_state():
            if name not in names:
                delattr(self, name)
        self.__dict__.update(state)
        return players

    def save_turn(self, players):
        """
        Backup player properties to use with BackupTurn
        """
        # Create Backup Properies Array
        try:
            self.previous_backup = deepcopy(self.backup)
        except:  # pylint: disable=bare-except
            self.logs.debug("Probably first player of first round. Nothing to backup.")
            self.previous_backup = deepcopy(players)
        self.backup = deepcopy(players)
        self.logs.debug("Backuped score in case of BackUpTurn request.")

    def early_player_button(self, players, actual_player, actual_round):
        """
        Run when player push PLAYERBUTTON before last dart
        return code :
            1. Next player
            2. Last round reach
            3. Winner is
        """
        return_code = 1
        # players[actual_player].darts_thrown += self.nb_darts - actual_round + 1
        self.display.message([self.display.lang.translate(
            'Missed !')], 1000, None, 'middle', 'big')
        self.logs.debug("You pushed player button and default action will occur.")
        if actual_round == int(self.max_round) and actual_player == self.nb_players - 1:
            self.logs.debug("At last round, default action is to return game over.")
            self.logs.debug("If it's not what you expect, raise a bug please.")
            # If its a early_player_button just at the last round - return GameOver
            return 2
        return return_code

    def miss_button(self, players, actual_player, actual_round, player_launch):
        """
        MISSED BUTTON
        """
        return_code = 0
        self.logs.debug("You missed the dart (or pressed the missbutton) and \
                default action will occur.")
        # Return same code than early_player_button and perform the same actions
        if player_launch == int(self.nb_darts):
            self.logs.debug("Running the early_player_button method because it is last dart.")
            return_code = self.early_player_button(
                players, actual_player, actual_round)
            self.logs.debug(f"Which return {return_code}")
        # Or just increment dart thrown
        else:
            players[actual_player].darts_thrown += 1
        # And return value
        return return_code

    def get_random(self, players, actual_round, actual_player, player_launch):
        """
        Returns Random things, to send to clients in case of a network game
        If there is no random values in your game, leave it like this
        """
        return None  # Means that there is no random

    def set_random(self, players, actual_round, actual_player, player_launch, data):
        """
        Set Random things, while received by master in case of a network game
        If there is no random values in your game, leave it like this
        """

    def next_set_order(self, players, new_order=None):
        """
        Define next set order
        """
        if new_order is not None:
            players.sort(key=lambda x: new_order.index(x.name))
        elif hasattr(self, 'get_score'):
            players.sort(key=self.get_score, reverse=True)
        # (else the order kept : a game whose players have places of their own, Morpion, Othello...
        # The classic games : loser_first)

    def loser_first(self, players, score=None, low=None):
        """
        The next set : the players from the worst to the best of the set just played (its scores, before
        new_set), the loser starts : the players out first, then the worst score (score : what counts,
        player.score by default ; low : the lowest is the best, modern_low_wins by default). Equal ones keep
        their order. In teams (display.teaming : the player i with the player i + n/2, mate) the teams
        are ordered by the total of their two players, each pair kept at its places
        """
        score = score or (lambda player: player.score)
        low = self.modern_low_wins() if low is None else low
        def worst(group):
            total = sum(score(player) for player in group)
            return (all(getattr(player, 'alive', True) for player in group), -total if low else total)
        half = len(players) // 2
        if getattr(self.display, 'teaming', False) is True and len(players) >= 4 and len(players) % 2 == 0:
            teams = sorted(zip(players[:half], players[half:]), key=worst)
            players[:] = [team[0] for team in teams] + [team[1] for team in teams]
        else:
            players.sort(key=lambda player: worst((player,)))

    @staticmethod
    def player_of(players, ident):
        """ The player of an ident (the winner) : his place in the list changes between the sets """
        return next((player for player in players if player.ident == ident), None)

    def next_game_order(self, players):
        """
        Define the next game players order, depending of previous games' scores
        This function reorder players for the next match, based for exemple on final scores
        of previous game
        """
        scores = {}
        # Create a dict with player and his score
        for player in players:
            scores[player.name] = player.score
        # Order this dict depending of the score
        new_order = collections.OrderedDict(
            sorted(scores.items(), key=lambda t: t[1]))

        return list(new_order.keys())

    def check_handicap(self, players):
        """
        Check for handicap and record appropriate marks for player
        """

    def refresh_scores(self, players, actual_player, refresh=True):
        self.refresh_scores(players, actual_player, refresh=True)

    def refresh_stats(self, players, actual_round):
        """
        Method to frefresh player.stat - Adapt to the stats you want.
        They represent mathematical formulas used to calculate stats. Refreshed after every launch
        """
        for player in players:
            try:
                player.stats['Score'] = player.score
            except:  # pylint: disable=bare-except
                self.logs.debug("No Score statistic for player")

    def pnj_score(self, players, actual_player, level, player_launch):
        """
        Compute pnj score
        """

        value = random.randint(1, 20)
        multi = ''.join(random.choice('SDT') for _ in range(1))
        bull = random.randint(0, 100)
        if 85 < bull <= 95:
            return 'SB'
        if bull > 95:
            return 'DB'
        return f'{multi}{value}'

    def check_players_allowed(self, nb_players):
        """
        Check if number of players is ok according to options
        """
        return True

    def refresh_game_screen(self, players, actual_round, max_round, rem_darts, nb_darts, logo, headers, actual_player, TxtOnLogo=False, Wait=False, OnScreenButtons=None, showScores=True, end_of_game=False, endOfSet=None, Set=None, MaxSet=None):
        """
        Refresh In-game screen
        """
        if self.display_mode == 'modern':
            try:
                return self.refresh_game_screen_modern(players, actual_round, max_round, actual_player, logo, OnScreenButtons,
                                                       end_of_game, Set, MaxSet, Wait)
            except Exception:    # pylint: disable=broad-except
                self.modern_fallback()
        # do not show the table scores
        return self.display.refresh_game_screen(players, actual_round, max_round, rem_darts,
                                                nb_darts, logo, headers, actual_player, TxtOnLogo, Wait, OnScreenButtons,
                                                showScores, end_of_game, endOfSet, Set, MaxSet)

    # ------------------------------------------------------------------ display « Moderne »
    def modern_fallback(self):
        '''
        An error in the display « Moderne » : the game goes on in the classic display (it stopped
        RaspyDarts), its animations stopped
        '''
        import traceback    # pylint: disable=import-outside-toplevel
        self.logs.error(f"Moderne : error, the game goes on in the classic display\n{traceback.format_exc()}")
        self.display_mode = 'classic'
        self.display.idle_hook = None
        self.display.modern_press = None
        self.display.modern_memory_busy = None
        try:
            from include import ccamera    # pylint: disable=import-outside-toplevel
            ccamera.MEMORY_SINK = ccamera.MEMORY_NOTICE = None
        except ImportError:
            pass
        # A portrait screen : the classic display in the band 16:9 (include/cband.py)
        from include import cband    # pylint: disable=import-outside-toplevel
        if cband.enter(self.display):
            self.display.define_constants(self.nb_players)

    def modern_board(self):
        if self.modern is None:
            if getattr(self, 'modern_own', False):
                # A game with its own screen (Cricket, Golf, Bowling...) : include/cmoderngames.py
                from include import cmoderngames    # pylint: disable=import-outside-toplevel
                self.modern = cmoderngames.GameBoard(self.display)
            else:
                from include import cmodern    # pylint: disable=import-outside-toplevel
                self.modern = cmodern.ModernBoard(self.display)
        return self.modern

    # The options which do not change what a record is worth (the look of the game)
    HALL_IGNORED = ('theme', 'display', 'sens', 'colorised')

    def modern_hall_rows(self):
        '''
        The scores kept on the borne for this game with the same options (scores.db, the records of
        the end of the game) : [(record, score, player, game id)], read once a game
        '''
        cached = getattr(self, 'modern_hall_cache', None)
        if cached is not None:
            return cached
        rows = []
        try:
            import sqlite3    # pylint: disable=import-outside-toplevel
            from include import cpaths    # pylint: disable=import-outside-toplevel
            path = os.path.join(cpaths.user_dir(), 'scores.db')
            wanted = {key: str(value) for key, value in (self.options or {}).items() if key not in self.HALL_IGNORED}
            if os.path.exists(path):
                connection = sqlite3.connect(f'file:{path}?mode=ro', uri=True, timeout=1)
                try:
                    found = connection.execute(
                        'SELECT games.gameoptions, scores.scorename, scores.score, scores.playername, games.id '
                        'FROM scores JOIN games ON scores.game_id = games.id WHERE games.gamename = ?',
                        (self.game.replace(' ', '_'),)).fetchall()
                finally:
                    connection.close()
                for options, record, score, player, game_id in found:
                    pairs = dict(part.split('=', 1) for part in str(options or '').split('|') if '=' in part)
                    if {key: value for key, value in pairs.items() if key not in self.HALL_IGNORED} == wanted:
                        try:
                            rows.append((record, float(score), player, game_id))
                        except (TypeError, ValueError):
                            continue
        except Exception as error:    # pylint: disable=broad-except
            self.logs.debug(f"Moderne : records of the borne not read ({error})")
        self.modern_hall_cache = rows
        return rows

    def modern_hall_value(self, value):
        return str(int(value)) if float(value).is_integer() else self.modern_number(value)

    def modern_hall(self, player_name, order=None):
        '''
        The records of the borne for this game (the room left of the screens « Moderne » of their own) :
        the best of each record (its player), the best of the one who plays, his games ; [(label,
        value)]. order : {record: 'ASC' or 'DESC'} instead of the GAME_RECORDS of the game
        '''
        lang = self.display.lang
        records = getattr(sys.modules.get(type(self).__module__), 'GAME_RECORDS', None) or self.game_records or {}
        order = dict(records, **(order or {}))
        rows = self.modern_hall_rows()
        if not rows:
            return [(lang.translate('modern-hall-none'), '')]
        lines = []
        for record in list(order)[:3]:
            scores = [row for row in rows if row[0] == record]
            if not scores:
                continue
            pick = min if str(order[record]).upper() == 'ASC' else max
            best = pick(scores, key=lambda row: row[1])
            lines.append((lang.translate(record), f'{self.modern_hall_value(best[1])}  {best[2]}'))
        first = next((record for record in order if any(row[0] == record for row in rows)), None)
        mine = [row for row in rows if row[2] == player_name]
        if first is not None and mine:
            pick = min if str(order[first]).upper() == 'ASC' else max
            best = pick([row for row in mine if row[0] == first] or [(first, 0.0, player_name, 0)], key=lambda row: row[1])
            lines.append((lang.translate('modern-hall-yours').replace('{record}', lang.translate(first)), self.modern_hall_value(best[1])))
        lines.append((lang.translate('modern-hall-games'), str(len({row[3] for row in mine}))))
        return lines

    def modern_draw(self, players, actual_round, max_round, actual_player, logo, on_screen_buttons, end_of_game, set_number, max_set):
        '''
        The screen « Moderne » drawn from modern_data, with the buttons on the screen if asked
        (ModernBoard.touch_buttons). Gives their zones {key : rect}, None without them
        '''
        board = self.modern_board()
        started = time.perf_counter()
        data = self.modern_data(players, actual_round, max_round, actual_player, logo, end_of_game, set_number, max_set)
        self.logs.debug(f"Moderne : data in {int((time.perf_counter() - started) * 1000)} ms")
        # The buttons on the screen : in the bar at the top, the band « Retirez les fléchettes » one of them
        wanted = on_screen_buttons is True or self.display.is_true(self.config.get_value('SectionGlobals', 'onscreenbuttons'))
        data['touch'] = bool(wanted and not end_of_game)
        board.draw(data)
        return board.touch_zones if data['touch'] else None

    def refresh_game_screen_modern(self, players, actual_round, max_round, actual_player, logo, on_screen_buttons, end_of_game, set_number, max_set, wait=False):
        '''
        The display « Moderne » of the games drawn by the common screen (as it : the zones of the
        buttons, or the menu of the end of the game). Its animations done while the darts are read
        '''
        click = self.modern_draw(players, actual_round, max_round, actual_player, logo, on_screen_buttons, end_of_game, set_number, max_set)
        if end_of_game:
            return self.display.end_of_game_menu(logo)
        if wait:
            import pygame    # pylint: disable=import-outside-toplevel
            pygame.time.wait(wait)
        return [click] if click else None

    def modern_prepare(self, players):
        '''
        At the start of the game (before its video) : the display « Moderne » made ready, the avatars
        of the players prepared in another thread
        '''
        if self.display_mode != 'modern':
            return
        from include import cavatars    # pylint: disable=import-outside-toplevel
        avatars = cavatars.Avatars()
        self.modern_board().preload([{'name': player.name, 'avatar': avatars.of(player.name)} for player in players],
                                    teams=self.modern_teams_wanted(players))

    def modern_teams_wanted(self, players):
        ''' The display « Moderne » in teams (the 01 in league) '''
        return False

    def modern_live(self, player):
        '''
        The webcam shown for this player : an online game ; a player of another borne : its webcam, if it
        gives it
        '''
        if self.display.game_type == 'online' and player.name in (self.display.remote_players or ()):
            # (given by his borne : include/cmedias.py)
            return self.display.medias.showing(player.name)
        # (of this borne : only while it is given to the others, « LIVE » means what they see)
        return self.display.game_type == 'online' and self.display.online_webcam() and self.display.medias.giving() and self.modern_webcam()

    def modern_webcam(self):
        '''
        The webcam shown instead of the avatar : connected and recording (a fresh picture)
        '''
        try:
            from include import ccamera    # pylint: disable=import-outside-toplevel
            return ccamera.RECORDER.last_picture() is not None
        except Exception:    # pylint: disable=broad-except
            return False

    def modern_number(self, value):
        separator = self.display.lang.translate('modern-decimal')
        return f"{float(value):.1f}".replace('.', separator if separator != 'modern-decimal' else '.')

    def modern_volley(self, darts):
        return sum(self.score_map.get(dart, 0) for dart in darts if dart)

    def modern_round_total(self, player, number):
        '''
        The points of a volley : what it changed in his score, seen by the display (penalties,
        bonuses, score halved included ; modern_volley_start) ; else those the game gave (add_dart
        with a score), else the value of its darts. A game whose score is not made of the points of
        the volleys (the points of the match of Pingpong) : modern_volley_by_score = False
        '''
        if getattr(self, 'modern_volley_by_score', True):
            delta = getattr(self, 'modern_deltas', {}).get((player.ident, number))
            if isinstance(delta, (int, float)):
                return int(delta) if float(delta).is_integer() else round(delta, 1)
        try:
            row = player.scores[number - 1]
            # (the game counted this volley : its darts given with their score, even 0)
            if row[3] or any(dart is not None for dart in row[:3]):
                return row[3]
        except (AttributeError, IndexError, TypeError):
            pass
        try:
            return self.modern_volley([dart for dart in player.rounds[number - 1][:3] if dart])
        except (AttributeError, IndexError, TypeError):
            return 0

    def modern_goal(self):
        '''
        The score to reach (the race and the gauge go to it) ; None : no goal (the gauge follows the rounds)
        '''
        try:
            goal = int(self.options.get('winscore'))
        except (TypeError, ValueError, AttributeError):
            return None
        return goal if goal > 0 else None

    def end_columns(self, player):
        '''
        The three figures of a player on the screen of the end of the game (include/cendscreen.py) :
        (label, value), the last one the big one. By default : his points a dart (his marks a volley, the MPR,
        where the game counts marks : END_MPR), his darts, his score
        '''
        lang = self.display.lang
        try:
            average = self.modern_number(player.show_mpr() if self.END_MPR else player.show_ppd())
        except Exception:    # pylint: disable=broad-except
            average = '0'
        return [(lang.translate('modern-mpr' if self.END_MPR else 'end-ppd'), average),
                (lang.translate('end-darts'), str(player.stat_darts)),
                (lang.translate('end-points'), str(player.score))]

    def end_ranking(self, players, winners):
        '''
        The players in their order on the screen of the end of the game ; None : the winners first,
        then by score (the lowest first where it wins)
        '''
        return None

    def end_ranking_closest(self, players, winners):
        '''
        The order of end_ranking where the score goes down to 0 ('01) : the winners, the most sets, the score left
        the closest to 0, the fewest darts, the best points a dart
        '''
        def key(player):
            score = player.score if isinstance(player.score, (int, float)) else 0
            try:
                average = float(player.show_ppd())
            except Exception:    # pylint: disable=broad-except
                average = 0.0
            return (player not in winners, -(getattr(player, 'sets', 0) or 0), abs(score), player.stat_darts, -average)
        return sorted(players, key=key)

    def end_ranking_marks(self, players, winners):
        '''
        The order of end_ranking for the Cricket family : the winners, the most sets, the best score (the
        lowest where it wins : cut throat), then the most marks (player.columns). In teams (display.teaming :
        the player i with the player i + n/2) the teams are ordered by their total, mates side by side
        '''
        low = self.modern_low_wins()

        def marks(player):
            return sum(column[0] for column in getattr(player, 'columns', []) if isinstance(column[0], (int, float)))

        def key(group):
            total = sum(player.score for player in group if isinstance(player.score, (int, float)))
            return (not any(player in winners for player in group),
                    -max(getattr(player, 'sets', 0) or 0 for player in group),
                    total if low else -total, -sum(marks(player) for player in group))
        half = len(players) // 2
        if getattr(self.display, 'teaming', False) is True and len(players) >= 4 and len(players) % 2 == 0:
            teams = sorted(zip(players[:half], players[half:]), key=key)
            return [player for team in teams for player in team]
        return sorted(players, key=lambda player: key((player,)))

    def modern_low_wins(self):
        ''' The lowest score is the best (Low Score, Golf) '''
        return bool(getattr(self, 'modern_low', False))

    def modern_hits(self, player):
        '''
        The segments he hit (their count), and the number he hit most (its text, its count / all)
        '''
        lang = self.display.lang
        hits = {hit: values[0] for hit, values in (player.all_darts or {}).items()
                if isinstance(values, (list, tuple)) and values and values[0]}
        by_number = {}
        for hit, count in hits.items():
            if len(hit) > 1 and hit[0] in 'SDT' and hit[1:].isdigit():
                by_number[int(hit[1:])] = by_number.get(int(hit[1:]), 0) + count
        best_number = None
        if by_number:
            number, count = max(by_number.items(), key=lambda item: item[1])
            best_number = (lang.translate('modern-on').replace('{n}', str(number)), f'{count} / {sum(hits.values())}')
        return hits, best_number

    def modern_options(self, set_number, max_set, skip=(), first=()):
        '''
        The pills of the options of the game, at the top (those set : their name, or « name : value »)
        '''
        lang = self.display.lang
        options = list(first)
        for option, value in (self.options or {}).items():
            # (an option given as text : the command line, a favorite)
            if isinstance(value, str) and value.lower() in ('true', 'false'):
                value = value.lower() == 'true'
            # (an option off : False, empty or 0, as the classic screen leaves them out)
            if option in ('theme', 'display', 'colorised', 'max_round') + tuple(skip) + tuple(self.modern_hidden_options()) or value is False \
                    or value in (None, '', '0') or (value == 0 and value is not True):
                continue
            label = self.display.translate_option(self.game, option)
            if value is not True:
                try:
                    value = self.display.option_value_text(self.game, option, value)
                except Exception:    # pylint: disable=broad-except
                    pass
            options.append(label if value is True else f'{label} : {value}')
        if max_set and int(max_set) > 1:
            options.append(lang.translate('modern-set').replace('{n}', str(set_number)).replace('{max}', str(max_set)))
        if self.display.game_type == 'online':
            options.append(lang.translate('modern-online'))
        return options

    def modern_hidden_options(self):
        ''' The options not shown in the pills of the display « Moderne » (the way of the screen) '''
        return ('sens',)

    def modern_title(self):
        ''' The name of the game, at the top in the middle (as in the menus) '''
        key = f"{self.game.replace(' ', '_')}-name"
        name = self.display.lang.translate(key)
        return self.game.replace('_', ' ') if name == key else name

    def modern_records(self):
        ''' The statistics of the game (its GAME_RECORDS) '''
        records = getattr(sys.modules.get(type(self).__module__), 'GAME_RECORDS', None)
        return list(records or self.game_records or [])

    def modern_stats(self, player):
        '''
        His statistics in the corner : those of the game (GAME_RECORDS, as the end of the game shows
        them), then his darts ; (label, value, gold)
        '''
        lang = self.display.lang
        stats = []
        for record in self.modern_records():
            value = (player.stats or {}).get(record)
            if value is None:
                continue
            if isinstance(value, float):
                value = self.modern_number(value)
            stats.append((lang.translate(record), str(value), False))
        return stats[:3] + [(lang.translate('modern-darts'), str(player.stat_darts), False)]

    def modern_info(self, player):
        '''
        His informations of the game : the columns of the classic display which the display « Moderne »
        does not show already (darts, round, averages) ; [(label, value)] (a game may add (label, value,
        image) : include/cmodern.py draws the picture in the pill)
        '''
        headers = getattr(self, 'headers', None) or getattr(sys.modules.get(type(self).__module__), 'HEADERS', None) or []
        info = []
        for header, column in zip(headers, getattr(player, 'columns', None) or []):
            label = str(header).strip()
            if label.upper() in MODERN_SHOWN_COLUMNS or label in ('', '-', '--'):
                continue
            try:
                value, kind = column[0], column[1]
            except (TypeError, IndexError):
                continue
            # (a picture : the check marks of each dart, the treasures... already shown otherwise ; a
            # game gives the one which matters itself, (label, value, image) : the ball of Football)
            # (a column which shows its own header : the K'to of Kinito, not open yet)
            if kind == 'image' or value in (None, '') or str(value).strip() == label:
                continue
            translated = self.display.lang.translate(f'modern-col-{label}')
            # ('*' : the hole of Golf, the inning of Baseball : the value alone)
            label = '' if label == '*' else translated if translated != f'modern-col-{label}' else label
            info.append((label, value))
        return info

    def modern_aim(self, summary=False):
        '''
        The segments the game lit on the target (to aim at) : [(text, colour, blinking)], a number for
        its single, double and triple lit together, B for the two bulls ; those which blink first (what
        to aim at now : the reds or the colour in Snooker, the others lit fixed only show the rest)
        '''
        import pygame    # pylint: disable=import-outside-toplevel
        groups = {}
        parts = [(part, False) for part in str(getattr(self.rpi, 'target_leds', '') or '').split('|')]
        parts += [(part, True) for part in str(getattr(self.rpi, 'target_leds_blink', '') or '').split('|')]
        for part, blinking in parts:
            segment, _, color = part.partition('#')
            segment = segment.strip(' $*').upper()
            if not segment or segment == 'MISS':
                continue
            number = 'B' if segment in ('SB', 'DB', 'B') else segment[1:] if segment[0] in 'SDTE' else segment
            ring = segment[0] if segment not in ('B',) else 'S'
            # (« green », or « green#green » : Dragon writes its colour twice)
            color = color.split('#')[0]
            try:
                rgb = tuple(pygame.Color(color.strip().split(',')[0]))[:3] if color.strip() else (255, 200, 0)
            except (ValueError, TypeError):
                rgb = (255, 200, 0)
            group = groups.setdefault((number, blinking), {'rings': [], 'color': rgb})
            if ring not in group['rings']:
                group['rings'].append(ring)
        aim = []
        for (number, blinking), group in groups.items():
            rings = group['rings']
            if number == 'B':
                text = 'B' if len(rings) > 1 else ('DB' if rings == ['D'] else 'SB')
            elif len(rings) == 1 and rings[0] in 'DT':
                text = f'{rings[0]}{number}'
            elif len(rings) == 2:
                # (two rings of a number : both said, « 5 » alone was read as its single)
                text = '/'.join(ring for ring in 'SDT' if ring in rings) + str(number)
            else:
                text = number
            aim.append((text, group['color'], blinking))
        aim.sort(key=lambda item: not item[2])
        if not summary:
            return aim
        # The 20 numbers lit alike (the doubles and triples of Football, the triples of Practice...) :
        # said in words, not « 1 2 +18 »
        rings_of = {}
        for (number, blinking), group in groups.items():
            if number.isdigit():
                rings_of.setdefault((''.join(ring for ring in 'SDT' if ring in group['rings']), blinking, group['color']), set()).add(int(number))
        for (rings, blinking, color), numbers in rings_of.items():
            if numbers >= set(range(1, 21)):
                keys = {'S': 'modern-aim-all-singles', 'D': 'modern-aim-all-doubles', 'T': 'modern-aim-all-triples',
                        'DT': 'modern-aim-all-dt', 'SD': 'modern-aim-all-sd', 'ST': 'modern-aim-all-st', 'SDT': 'modern-aim-all'}
                rest = [item for item in aim if not (item[2] == blinking and item[1] == color and item[0].lstrip('SDT/').isdigit()
                                                      and int(item[0].lstrip('SDT/')) in numbers)]
                return aim, (self.display.lang.translate(keys.get(rings, 'modern-aim-all')), color, rest)
        return aim, None

    def modern_data(self, players, actual_round, max_round, actual_player, logo, end_of_game, set_number, max_set):
        '''
        What the display « Moderne » shows (see include/cmodern.py). By default : the score as the big
        value, the race and the gauge to the score to reach (option winscore), else the gauge along the
        rounds and no race ; his volleys, the statistics of the game, the segments he hit. A game gives
        its own (the 01)
        '''
        from include import cavatars    # pylint: disable=import-outside-toplevel
        lang = self.display.lang
        avatars = cavatars.Avatars()
        low = self.modern_low_wins()
        goal = self.modern_goal()
        scores = [player.score for player in players]
        entries = []
        for player in players:
            better = sum(1 for score in scores if (score < player.score if low else score > player.score))
            entries.append({'name': player.name, 'color': player.color, 'avatar': avatars.of(player.name),
                            'score': player.score, 'big': player.score, 'rank': 1 + better,
                            'race': max(0.0, min(1.0, player.score / goal)) if goal else 0.0,
                            'info': self.modern_info(player)})
        player = players[actual_player]
        current = entries[actual_player]
        darts = list(player.darts[:3]) if getattr(player, 'darts', None) else [None, None, None]
        seen = getattr(player, 'volley_seen', None)
        if not any(darts) and seen is not None and seen[0] == actual_round:
            # (a game which does not record its darts in player.darts : those the main loop saw)
            darts = [seen[1].get(launch) for launch in (1, 2, 3)]
        current['darts'] = self.modern_with_misses(player, actual_round, darts)
        # (the scores at the beginning of the volley : what each volley brought, modern_round_total)
        self.modern_volley_start(players, actual_player, actual_round)
        online = self.display.game_type == 'online'
        current['webcam'] = self.modern_live(player)
        # (asked again by the board : a webcam which comes or is cut during the turn)
        live = (lambda: bool(self.modern_live(player))) if self.display.game_type == 'online' else None
        # His volleys : the last ones, the one being played highlighted
        short = lang.translate('modern-round-short')
        volleys = []
        rounds = getattr(player, 'rounds', None) or []
        for number in range(max(1, actual_round - 5), actual_round + 1):
            if number - 1 >= len(rounds):
                break
            darts = [dart for dart in self.modern_with_misses(player, number, list(rounds[number - 1][:3])) if dart]
            if number == actual_round and not darts:
                continue
            volleys.append((f'{short}{number}', '  '.join(darts), self.modern_round_total(player, number), number == actual_round))
        hits, best_number = self.modern_hits(player)
        aim, whole = ([], None) if end_of_game else self.modern_aim(summary=True)
        data = {'players': entries, 'current': actual_player, 'teams': None, 'end': end_of_game, 'online': online,
                'options': self.modern_options(set_number, max_set), 'background': self.display.game_background_file(logo),
                'title': self.modern_title(), 'live': live,
                'volleys': volleys, 'stats': self.modern_stats(player), 'usual': None, 'hits': hits, 'best_number': best_number,
                'zaps': [], 'hide': [], 'aim': aim,
                # (a score which falls is a loss, its burst red ; not where the lowest wins)
                'falling_red': not low, 'low': low,
                # The effects of the darts instead of the band of the segment (include/cmodern.py)
                'hit_fx': self.modern_hit_fx()}
        try:
            max_round = int(max_round)
        except (TypeError, ValueError):
            max_round = 0
        # 99 rounds or more : only a safety limit (Killer, Football, Pingpong, Scram Cricket, Tennis),
        # not shown
        if max_round >= MODERN_ROUND_LIMIT:
            max_round = 0
        if max_round > 0:
            data['round'] = lang.translate('modern-round').replace('{n}', str(actual_round)).replace('{max}', str(max_round))
        if goal:
            # (scores under 0 : the race starts from the lowest, all were stuck at its start : Bulls)
            numbers = [score for score in scores if isinstance(score, (int, float))]
            self.modern_race_to(data, scores, goal, start=int(min([0] + numbers)))
        else:
            # No goal : the race is a ranking (from the lowest score to the best, the best at the end),
            # the gauge along the rounds
            self.modern_ranking(data, scores, low)
            if max_round > 0:
                data.update({'gauge': (actual_round - 1 + len([dart for dart in current['darts'] if dart]) / max(1, self.nb_darts)) / max_round,
                             'gauge_start': f'{short}1', 'gauge_end': f'{short}{max_round}'})
            else:
                data['hide'].append('gauge')
        self.modern_extra(data, players, actual_round, actual_player, end_of_game)
        if whole is not None and data.get('aim') is aim and not data.get('boards'):
            # (the whole target lit alike, the game showing nothing of its own : « À viser : doubles ou
            # triples », the others lit after it)
            text, _, rest = whole
            data['boards'] = [{'title': f"{lang.translate('modern-aim')} : {text}", 'items': rest[:3], 'color': (255, 200, 0)}]
            data['aim'] = []
        return data

    def modern_pause(self, milliseconds):
        '''
        A pause of the game (its result shown a moment) : in the display « Moderne », its animations go
        on meanwhile (the effects of the last dart) ; else a plain wait
        '''
        import pygame    # pylint: disable=import-outside-toplevel
        hook = getattr(self.display, 'idle_hook', None)
        if self.display_mode != 'modern' or hook is None:
            pygame.time.wait(milliseconds)
            return
        end = time.monotonic() + milliseconds / 1000
        while time.monotonic() < end:
            try:
                hook()
            except Exception:    # pylint: disable=broad-except
                pygame.time.wait(max(0, int((end - time.monotonic()) * 1000)))
                return
            pygame.event.pump()
            pygame.time.wait(15)

    def modern_hit_fx(self):
        '''
        The effects of the darts of the display « Moderne » (the box of the dart which pops, the
        values which fly away) : with the option « print_dartstroke » (the band of the segment hit
        of the classic display), in all the games (a game which hides the band, its board showing the
        hit, has them too : Horse)
        '''
        try:
            return bool(self.config.get_value('SectionGlobals', 'print_dartstroke'))
        except Exception:    # pylint: disable=broad-except
            return True

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        What a game changes in the data of the display « Moderne » (modern_data) : its big value, its
        faces of the billboard (data['boards']), the race to its goal (modern_race_to)... ; nothing by default
        '''

    def modern_race_to(self, data, values, goal, start=0, marks=None, start_label=None, end_label=None):
        '''
        The race and the gauge from start to goal : values, one a player in the order of
        data['players'] ; marks [(label, value)] (by default round steps of the goal)
        '''
        span = (goal - start) or 1
        for entry, value in zip(data['players'], values):
            try:
                entry['race'] = max(0.0, min(1.0, (float(value) - start) / span))
            except (TypeError, ValueError):
                entry['race'] = 0.0
        if marks is None:
            size = abs(goal - start)
            step = 10 ** max(0, len(str(size)) - 1)
            if size // step < 3:
                step //= 2 if step >= 2 else 1
            marks = [(mark, mark) for mark in range(start + step, goal, step)] if step else []
        current = data['players'][data['current']]
        data.update({'gauge': current['race'], 'gauge_start': str(start) if start_label is None else start_label,
                     'gauge_end': str(goal) if end_label is None else end_label,
                     'race_start': str(start) if start_label is None else start_label,
                     'race_marks': [(label, (value - start) / span) for label, value in marks]})
        data['hide'] = [part for part in data['hide'] if part not in ('race', 'gauge')]
        # (a goal : the chequered flag at the end, not the best score of a ranking)
        data.pop('race_end', None)

    def modern_ranking(self, data, values, low=False):
        '''
        A game without a goal : its race shows the ranking, the best at the end of it (no flag : his
        score written there), from the lowest score (or 0) ; low : the lowest score is the best
        '''
        numbers = []
        for value in values:
            try:
                numbers.append(float(value))
            except (TypeError, ValueError):
                numbers.append(0.0)
        top, bottom = max(numbers + [0.0]), min(numbers + [0.0])
        span = (top - bottom) or 1.0
        for entry, number in zip(data['players'], numbers):
            entry['race'] = (top - number) / span if low else (number - bottom) / span
        size = int(round(top - bottom))
        step = 10 ** max(0, len(str(size)) - 1) if size > 0 else 0
        if step and size // step < 3:
            step //= 2 if step >= 2 else 1
        marks = list(range(int(bottom) // step * step + step, int(top), step)) if step else []
        def label(number):
            return str(int(number)) if float(number).is_integer() else self.modern_number(number)
        data.update({'race_start': label(top if low else bottom), 'race_end': label(bottom if low else top),
                     'race_marks': [(mark, ((top - mark) if low else (mark - bottom)) / span) for mark in marks]})
        data['hide'] = [part for part in data['hide'] if part != 'race']

    def modern_record_miss(self, player, actual_round, launch):
        '''
        A dart missed (the button Raté, the pneu, the darts left at Joueur suivant), which most games
        do not record (add_dart) : shown « MISS » by the display « Moderne » in its place ; with the
        count of his darts then (a dart taken back by Retour : no longer shown)
        '''
        if getattr(self, 'display_mode', None) != 'modern':
            return
        misses = self.__dict__.setdefault('modern_misses', {})
        misses.setdefault((player.ident, actual_round), {})[launch] = getattr(player, 'stat_darts', 0)

    def modern_with_misses(self, player, number, darts):
        ''' His darts of a volley, the missed ones not recorded by the game as « MISS » (modern_record_miss) '''
        marks = getattr(self, 'modern_misses', {}).get((player.ident, number))
        if not marks:
            return darts
        count = getattr(player, 'stat_darts', 0)
        return ['MISS' if dart is None and index + 1 in marks and count >= marks[index + 1] else dart
                for index, dart in enumerate(darts)]

    def modern_victims(self, data, players, actual_player, actual_round, gifts=False):
        '''
        The players who lost points in the volley of the one who plays (Sabotage, the thefts of
        Treasure) : their cards shake, « −N » in a pill ; from their scores at its beginning. gifts :
        those who won some (the points given by Color) : « +N », still
        '''
        self.modern_volley_start(players, actual_player, actual_round)
        for index, (entry, player) in enumerate(zip(data['players'], players)):
            lost = self.modern_volley_scores.get(player.ident, player.score) - player.score
            if index == actual_player or not isinstance(lost, (int, float)) or lost == 0 or (lost < 0 and not gifts):
                continue
            shown = self.modern_number(abs(lost)) if isinstance(lost, float) and not lost.is_integer() else int(abs(lost))
            if lost > 0:
                # (what he lost : robbed again in the volley, his card shakes again)
                entry['zapped'] = lost
            entry['info'] = [('', f'-{shown}' if lost > 0 else f'+{shown}')] + list(entry.get('info') or [])

    def modern_volley_start(self, players, actual_player, actual_round):
        '''
        The scores at the beginning of the volley being played (kept at its first drawing), and what
        the volley brought to the one who plays (self.modern_deltas[(ident, round)] : the score
        halved of Kapital and Bermuda Triangle)
        '''
        key = (actual_round, actual_player)
        self.modern_volley_key = key
        self.modern_volley_scores = self.modern_turn_start('volley', key, lambda: {player.ident: player.score for player in players})
        player = players[actual_player]
        deltas = self.__dict__.setdefault('modern_deltas', {})
        try:
            deltas[(player.ident, actual_round)] = player.score - self.modern_volley_scores.get(player.ident, player.score)
        except TypeError:
            pass
        return self.modern_volley_scores

    def modern_sens(self):
        ''' The option Sens (SENS_CHOICES) : vertical or horizontal '''
        return 'horizontal' if str((self.options or {}).get('sens', 'vertical')) == 'horizontal' else 'vertical'

    def modern_cricket(self, data, players, actual_round, actual_player, end_of_game, columns):
        '''
        The screen « Moderne » of Cricket and Mickey (layout_cricket) : the marks of each player on
        each number (columns : their labels, as the classic screen orders them), the numbers closed
        by everybody, where he scores (or what he has to close), what his volley brought, the MPR
        '''
        lang = self.display.lang
        count = len(columns)
        player = players[actual_player]

        def marks_of(someone):
            values = []
            for index in range(count):
                try:
                    values.append(max(0, min(3, int(someone.get_col_value(index)))))
                except (TypeError, ValueError, IndexError):
                    values.append(0)
            return values
        for entry, someone in zip(data['players'], players):
            entry['marks'] = marks_of(someone)
            entry['mpr'] = self.modern_number(someone.show_mpr())
        solo = len(players) == 1
        states = [self.get_column_state(actual_player, players, index) for index in range(count)]
        dead = [index for index, state in enumerate(states) if state == 4] if not solo else []
        mine = data['players'][actual_player]['marks']
        scoring = not solo and not getattr(self, 'noscore', False)
        mate = self.mate(actual_player, len(players)) if getattr(self, 'teaming', False) else -1
        # Where he scores : his numbers closed which an opponent has still open (cut throat : the
        # points go to them) ; else what he has to close (the enculette : the next number only)
        scorable = [index for index in range(count) if scoring and mine[index] == 3 and index not in dead]
        if getattr(self, 'enculette', False):
            target = self.get_enculette_current_target_index(player)
            to_close = [target] if mine[target] < 3 else []
        else:
            to_close = [index for index in range(count) if mine[index] < 3 and index not in dead]
        if scorable:
            title = lang.translate('modern-cricket-give' if getattr(self, 'cutthroat', False) else 'modern-cricket-score-on')
            shown = scorable
        else:
            title, shown = lang.translate('modern-cricket-to-close'), to_close
        # What his volley brought : points (cut throat : given), or his marks
        key = (actual_round, actual_player)
        start = self.modern_turn_start('cricket', key, lambda: {'marks': sum(mine), 'scores': [someone.score for someone in players]})
        if scoring and getattr(self, 'cutthroat', False):
            gained = sum(someone.score - before for index, (someone, before) in enumerate(zip(players, start['scores']))
                         if index not in (actual_player, mate))
            turn = (lang.translate('modern-cricket-turn-given'), f'+{int(gained)}' if gained else '0')
        elif scoring:
            gained = player.score - start['scores'][actual_player]
            turn = (lang.translate('modern-cricket-turn'), f'+{int(gained)}' if gained else '0')
        else:
            marked = sum(mine) - start['marks']
            turn = (lang.translate('modern-cricket-turn-marks'), f'+{marked}' if marked else '0')
        teams = None
        if mate >= 0:
            half = len(players) // 2
            teams = [index if index < half else index - half for index in range(len(players))]
        data.update({'layout': 'cricket',
                     'cricket': {'columns': [str(label) for label in columns], 'dead': dead, 'sens': self.modern_sens(),
                                 'sign': title, 'sign_items': [str(columns[index]) for index in shown], 'turn': turn,
                                 'left': [(lang.translate('modern-cricket-closed') if value == 3 else
                                           lang.translate('modern-cricket-left').replace('{n}', str(3 - value))) for value in mine],
                                 'teams': teams, 'team_label': lang.translate('modern-team')},
                     'hall': self.modern_hall(player.name, {'GiveOut': 'ASC'}), 'hall_title': lang.translate('modern-hall')})
        if getattr(self, 'cutthroat', False):
            # (the lowest score wins)
            low = [someone.score for someone in players]
            for entry, someone in zip(data['players'], players):
                entry['rank'] = 1 + sum(1 for score in low if score < someone.score)

    def modern_round_only(self, data, actual_round):
        ''' « Tour N » without a last round (sudden death...) '''
        data['round'] = self.display.lang.translate('modern-round-only').replace('{n}', str(actual_round))

    def modern_entry_faces(self, data, players, actual_player, faces, title):
        '''
        A face of the billboard for each other player, with the segments which reach him (321 Zlip,
        Kinito) : faces {ident : segments} ; in the zap faces of the 01 (his card, his score)
        '''
        zaps = []
        for index, player in enumerate(players):
            hits = faces.get(player.ident) if index != actual_player else None
            if hits:
                entry = data['players'][index]
                zaps.append({'name': entry['name'], 'color': entry['color'], 'avatar': entry['avatar'],
                             'score': entry['score'], 'hits': list(hits)[:3], 'title': title})
        data['zaps'] = zaps

    def play_video(self, video):
        """
        Play video
        """
        return self.video_player.play_video(video)

    def SendTextToDmd(self, text, sens=None, iteration=None):
        """
        Send text to dmd
        """
        self.dmd.send_text(text, sens, iteration)

    def get_hit_unit(self, hit):
        """
        Return hit unit (1 for simple, 2 for double, and 3 for triple)
        """
        if hit[:1] in ('s', 'S'):
            return 1
        if hit[:1] == 'D':
            return 2
        if hit[:1] == 'T':
            return 3
        return 0

    def check_winner(self, players, high=True):
        '''
        Method to check WHO is the winnner
        '''
        deuce = False #égalité
        master = False #utilisé pour les jeux qui disent score = winscore
        print(f"check_winner self.options : {self.options}")
        if 'master' in self.options: # master , true or false , le score doit etre egale pour gagner
            if self.options['master']:
                master = True
            self.logs.debug(f"check_winner master is in self.options with value = {master}")

        if 'winscore' in self.options: # score minimal pour gagner
            best_score = int(self.options['winscore'])
            self.logs.debug(f"check_winner winscore is in self.options with value = {best_score}")
            if not master:
                best_score -= 1
        elif 'startingat' in self.options:
            best_score = int(self.options['startingat'])
            self.logs.debug(f"check_winner startingat is in self.options with value = {best_score}")
        elif high:
            best_score = 0
        else:
            best_score = 999999
        best_player = None
        for player in players:
            if not master :
                if (not high and player.score < best_score) or (high and player.score > best_score): # le plus gros/petit score gagne
                    best_score = player.score
                    deuce = False #necessary to reset deuce if there is a deuce with a higher score !
                    best_player = player.ident
                elif player.score == best_score:
                    deuce = True
                    best_player = None
            else: # master = True
                if player.score == best_score:
                    best_player = player.ident
                    deuce = False
                    break
# best_count not exist                
#        self.logs.debug(\
#                f"Best score : {best_score} / Count={best_count} / Player = {best_player}")
        if deuce:
            self.infos += f"There is a score deuce ! Two people have {best_score}.{self.lf}"
            self.infos += f"No winner!{self.lf}"
            return None
        return best_player
    
    def time_to_take_shot_or_video(self, hit):
        '''
        Method for indicate if you take shot or video
        True : action
        None : Nothing
        '''
        
        if hit in str(self.config.get_value('Camera', 'events')).split(','):
            return True
        else:
            return None
