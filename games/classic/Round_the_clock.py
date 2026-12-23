# -*- coding: utf-8 -*-
'''
Game by LB
'''

import random
from include import cplayer
from include import cgame

#
LOGO = 'Round_the_clock.png' # Background image - relative to images folder
HEADERS = ['Hour', 'D1', 'D2', 'D3', '-', '-', '-'] # Columns headers - Must be a string
OPTIONS = {'theme': 'default', 'display': 'modern', 'max_round': 7, 'Double': False, 'Triple': False, 'Bull': False, 'Numbers': False, 'Jump': False, 'Time': 0} # Dictionnay of options
NB_DARTS = 3
# The display : Classique or Moderne (include/cmodern.py)
OPTION_CHOICES = {'display': cgame.DISPLAY_CHOICES}
GAME_RECORDS = {'Score':'DESC', 'Reached Score':'DESC', 'Hits':'DESC'}
VERSION = '1.00'

def check_players_allowed(nb_players):
    """
    Check if number of players is ok according to options
    """
    return nb_players >= 1 and nb_players <= 12, VERSION, 12
    
class CPlayerExtended(cplayer.Player):
    '''
    Extended Player class
    '''
    def __init__(self, ident, nb_columns, interior=False):
        super().__init__(ident, nb_columns, interior)
        #The score the player has to hit
        self.actual_hit = 1
        self.next = 0
        self.targets_list = []
        self.goals = []
        # Init Player Records to zero
        for game_record in GAME_RECORDS:
            self.stats[game_record] = '0'

class Game(cgame.Game):
    '''
    Round the clock game class
    '''
    def __init__(self, display, game, nb_players, options, config, logs, rpi, dmd, video_player):
        super().__init__(display, game, nb_players, options, config, logs, rpi, dmd, video_player)
        self.logo = LOGO
        self.headers = HEADERS
        self.game_records = GAME_RECORDS
        self.nb_darts = NB_DARTS
        self.options = options
        self.nb_players = nb_players
        #  Get the maxiumum round number
        # For rpi
        self.rpi = rpi
        self.dmd = dmd

        self.max_round = int(options['max_round'])
        self.double = options['Double']
        self.triple = options['Triple']
        self.bull = options['Bull']
        self.order = options['Numbers']
        self.jump = options['Jump']
        self.time = int(options['Time'])

        self.m_list = []
        # The game over (winner chosen) : once
        self.ended = False

    def post_dart_check(self, hit, players, actual_round, actual_player, player_launch):
        '''
        After eah row : valid launch ? winner ? ...
        '''

        play_hit = False

        handler = self.init_handler()
        score = 0
        self.infos = ''

        if hit in self.targets_list:
            check = True
            self.infos += f"Player {actual_player}, your score was {players[actual_player].score}{self.lf}"
            players[actual_player].increment_hits(hit)
            score = self.score_map.get(hit)
            players[actual_player].score += score

            # Delete from goals ; a double jumps one more, a triple two more (Time : the next goal may be
            # at the end of the list, the one after is then the first)
            jumps = 1
            if self.jump:
                jumps += 1 if hit.startswith('D') else 2 if hit.startswith('T') else 0
                play_hit = jumps > 1
            goals = players[actual_player].goals
            for _ in range(jumps):
                if not goals:
                    break
                if players[actual_player].next >= len(goals):
                    players[actual_player].next = 0
                del goals[players[actual_player].next]

            if self.jump and handler['return_code'] == 0:
                self.infos += f'hit={hit}{self.lf}'
                self.infos += f'self.jump={players[actual_player].next}{self.lf}'
            if len(players[actual_player].goals) == 0:
                self.winner = players[actual_player].ident
                # (the game over : not chosen again by the score in post_round_check)
                self.ended = True
                handler['return_code'] = 3
            else:
                handler['sound'] = hit
            players[actual_player].columns[player_launch] = ('check-mark', 'image')

        else:
            check = False
            handler['sound'] = 'plouf'
            handler['return_code'] = 0
            players[actual_player].columns[player_launch] = ('cross-mark', 'image')

        players[actual_player].add_dart(actual_round, player_launch, hit, check=check, score=score, hit_value=0)

        if play_hit:
            handler['show'] = (players[actual_player].darts, hit, True)
            handler['sound'] = hit

        # Last round : the end at once at the last dart (else after the darts taken out, post_round_check)
        if actual_round >= self.max_round and actual_player == self.nb_players - 1 \
                and player_launch == int(self.nb_darts) and handler['return_code'] == 0:
            self.infos += rf"\n/!\ Last round reached ({actual_round})\n"
            if self.end_of_game(players) != -1:
                self.infos += 'Here is a winner'
                handler['return_code'] = 3
            else:
                self.infos += 'No winner'
                handler['return_code'] = 2

        # Update Score, darts count and Max score possible
        players[actual_player].columns[0] = (f'{players[actual_player].actual_hit}', 'str')

        # You may want to count darts played
        players[actual_player].darts_thrown += 1

        # It is recommanded to update stats every dart thrown
        self.refresh_stats(players, actual_round)

        self.logs.debug(self.infos)

        # Time for shot or video ?
        handler['take_shot'] = self.time_to_take_shot_or_video(hit)

        return handler


    def pre_dart_check(self, players, actual_round, actual_player, player_launch):
        '''
        Before each throw - update screen, display score, etc...
        '''
        self.infos = ''

        # First round, first player, first dart
        if player_launch == 1 and actual_round == 1 and actual_player == 0:
            self.ended = False
            for player in players:
                if self.order:
                    player.goals = [str(num) for num in range(1,21)]
                else:
                    player.goals = [target for target in self.target_order]
                if self.bull:
                    player.goals.append('B')
                player.columns[0] = (f'{player.goals[0]}', 'str')
                player.reset_rounds(self.max_round)

        if self.time > 0:
            players[actual_player].next += 1

        if players[actual_player].next >= len(players[actual_player].goals):
            players[actual_player].next = 0

        if player_launch == 1:
            players[actual_player].reset_darts()
            if actual_player == 0:
                # clean checks from previous round
                for player in players:
                    for dart in range(0, NB_DARTS):
                        player.columns[dart + 1] = (None, 'image')

        # Update Score
        players[actual_player].columns[0] = (f'{players[actual_player].goals[players[actual_player].next]}', 'str')

        #if self.time > 0 or self.jump:
        players[actual_player].actual_hit = players[actual_player].goals[players[actual_player].next]
        #else:
        #    players[actual_player].actual_hit = players[actual_player].goals[0]

        self.m_list = []
        if self.double or self.triple:
            if self.double:
                self.m_list.append('D')
            if self.triple:
                self.m_list.append('T')
        else:
            self.m_list.extend(['s', 'S', 'D', 'T'])

        self.targets_list = [f'{mult}{players[actual_player].goals[players[actual_player].next]}' for mult in self.m_list]

        # Return S20#green|D20#red|T20#blue
        self.rpi.set_target_leds('|'.join([f'{target}#{self.colors[0]}' for target in self.targets_list]))

        # For further code cleaning
        return None
        #return (self.targets_list, None, None)

    def pnj_score(self, players, actual_player, computer_level, player_launch):
        '''
        Compute PNJ Score according to compuer level

                       |           Rates           |
           Level       | Pneu  | Touch | Dbl | Tpl | Ngh |
          -------------+-------+-------+-----+-----+-----+
           2 : Noob    |   15  |  25%  | 12% | 16% | 50% |
           3 : Inter   |    1  |  55%  | 30% | 40% | 80% |
           4 : Pro     |    0  |  99%  | 30% | 98% | 99% |
        '''

        levels = [
            [25, 15, 12, 16, 50],
            [15, 25, 12, 16, 50],
            [ 1, 55, 30, 40, 80],
            [ 0, 99, 30, 98, 99],
            [ 0, 99, 30, 98, 99]
        ]

        if random.randint(0, 100) < levels[computer_level - 1][0]:
            return 'MISSDART'

        if random.randint(0, 100) < levels[computer_level - 1][1]:
            segment = players[actual_player].actual_hit
        elif random.randint(0, 100) < levels[computer_level - 1][4] \
                and str(players[actual_player].actual_hit) in self.neighbors:
            # (the Bull has no neighbours : a number at random, below)
            segment = self.neighbors[str(players[actual_player].actual_hit)][random.randint(0, 1)]
        else:
            segment = random.randint(1, 20)

        mult = random.randrange(100)
        if segment != 'B':
            if mult < levels[computer_level - 1][3]:
                score = f'T{segment}'
            elif mult < levels[computer_level - 1][2]:
                score = f'D{segment}'
            else:
                score = f'S{segment}'
        elif mult < levels[computer_level - 1][3]:
            score = 'DB'
        else:
            score = 'SB'

        return score


    def check_winner(self, players):
        '''
        Last round : who is the winner ?
        '''
        deuce = False
        best_score = -1
        best_player = -1
        for player in players:
            if player.score > best_score:
                best_score = player.score
                deuce = False #necessary to reset deuce if there is a deuce with a higher score !
                best_player = player.ident
            elif player.score == best_score:
                deuce = True
                best_player = -1
        if deuce:
            self.infos += rf"/!\ There is a score deuce ! Two people have {best_score}\n"
            # The one who went the furthest : the fewest numbers left (actual_hit is a text, '7' or 'B',
            # not to be compared with a number nor between them)
            fewest_left = None
            best_player = -1
            for player in players:
                if player.score == best_score:
                    left = len(player.goals)
                    if fewest_left is None or left < fewest_left:
                        best_player = player.ident
                        fewest_left = left
                    elif left == fewest_left:
                        self.infos += rf"/!\ There is also a hit deuce ! Two people have {player.actual_hit}\n"
                        best_player = -1
        return best_player


    def early_player_button(self, players, actual_player, actual_round):
        '''
        Pushed Player Early
        '''
        # (the end of the game at the last round : post_round_check)
        return 1

    def post_round_check(self, players, actual_round, actual_player):
        '''
        After the last player's turn : the end of the game at the last round. Also here and not only
        after a dart : a last dart missed (MISS button, the piezo, a robot) ended no game, the game went
        on to a round more (the default post_round_check ends after max_round)
        '''
        if actual_round < self.max_round:
            return -2
        return self.end_of_game(players)

    def end_of_game(self, players):
        ''' The winner (the best score, then the fewest numbers left ; tied : -1), chosen once '''
        if not self.ended:
            self.ended = True
            self.winner = self.check_winner(players)
        return self.winner

    def miss_button(self, players, actual_player, actual_round, player_launch):
        '''
        Miss button
        '''
        print('miss')
        #players[actual_player].columns[6] = (self.moyenne, 'int')
        players[actual_player].columns[player_launch] = ('MISS', 'str')
        self.display.play_sound('miss')
        players[actual_player].darts_thrown += 1
        # play penality sound
        self.display.play_sound('penality')

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Display « Moderne » : the number to aim at as the big value (the score in a pill), the race
        along the numbers in their order (the numbers done), ranked as the winner is (score, then numbers)
        '''
        lang = self.display.lang
        order = [str(number) for number in range(1, 21)] if self.order else [str(target) for target in self.target_order]
        if self.bull:
            order.append('B')
        total = len(order)
        done = [total - len(player.goals) if player.goals else (total if player.ident == self.winner else 0) for player in players]
        self.modern_race_to(data, done, total, marks=[(order[index], index) for index in range(5, total, 5)],
                            start_label=order[0], end_label=order[-1])
        # (ranked as the winner is : the score, then the numbers done)
        keys = [(player.score, count) for player, count in zip(players, done)]
        for entry, player, count, key in zip(data['players'], players, done, keys):
            entry['big'] = entry['small'] = player.actual_hit
            entry['rank'] = 1 + sum(1 for other in keys if other > key)
            entry['info'] = [(lang.translate('Score'), player.score)]
        data['players'][actual_player]['big_note'] = lang.translate('modern-to-aim')
        data['falling_red'] = False

    def refresh_stats(self, players, actual_round):
        '''
        Method to refresh players' stats
        '''
        for player in players:
            player.stats['Score'] = player.score
            player.stats['Reached Score'] = player.actual_hit
            player.stats['Hits'] = player.get_total_hit()

    def next_set_order(self, players):
        """
        The next set : the loser of this one starts (the worst score first)
        """
        self.loser_first(players)
