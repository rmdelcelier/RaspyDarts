#!/usr/bin/env python
"""
Result of an online game, given to the server of the games when it is finished : who won, and the
figures of each player. The server compares the results of the bornes (the same game was played on
each of them) before it counts the game in the statistics of the accounts.
"""

# Games from 501, 321... down (or up) to the exact score : 01 average, best volley, 180
X01 = ('Ho_One', 'Chti_501', '321_Zlip')
# Games whose winning volley brings the score to zero (the checkout)
CHECKOUT = ('Ho_One', 'Chti_501')
# Games counted in marks
CRICKET = ('Cricket', 'Scram_Cricket', 'Mickey')


def family(game_name):
    """
    Figures which mean something for this game
    """
    return 'x01' if game_name in X01 else 'cricket' if game_name in CRICKET else 'other'


def winners_of(players, winner, nb_sets):
    """
    The players who won, from the winner as the main loop has it (the ident of a player, names
    separated by commas for a tie, None : nobody)
    """
    if nb_sets and int(nb_sets) > 1:
        best = max(player.sets for player in players)
        return [player for player in players if player.sets == best]
    if isinstance(winner, str) and ',' in winner:
        names = [name.strip() for name in winner.split(',')]
        return [player for player in players if player.name in names]
    if isinstance(winner, int) and winner >= 0:
        return [player for player in players if player.ident == winner]
    return []


class OnlineResult:
    """
    The figures of the players, added at the end of each set (the players are emptied for the next)
    """

    def __init__(self, game_name, teaming=False):
        self.game_name = game_name
        self.family = family(game_name)
        self.teaming = teaming
        self.low = False        # The lowest score is the best
        self.rows = {}

    def add_set(self, game, players, winner):
        """
        The end of a set, before the figures of the players are emptied
        """
        low = self.low = bool(game.modern_low_wins()) if hasattr(game, 'modern_low_wins') else False
        for player in players:
            row = self.rows.setdefault(player.name, {
                'name': player.name, 'score': None, 'darts': 0, 'points': 0, 'marks': 0,
                'ton80': 0, 'best_volley': 0, 'checkout': 0, 'win_darts': 0})
            darts = int(player.stat_darts)
            score = player.score if isinstance(player.score, (int, float)) else None
            if score is not None:
                score = int(score)
                last = row['score']
                row['score'] = score if last is None else min(last, score) if low else max(last, score)
            row['darts'] += darts
            if self.family == 'cricket':
                row['marks'] += int(player.hits)
            if self.family != 'x01':
                continue
            row['points'] += int(player.points)
            volleys = player.volley_points()
            row['ton80'] += volleys.count(180)
            row['best_volley'] = max([row['best_volley']] + volleys)
            if isinstance(winner, int) and winner == player.ident:
                row['win_darts'] = min(row['win_darts'] or darts, darts)
                if self.game_name in CHECKOUT and score == 0 and volleys:
                    row['checkout'] = max(row['checkout'], volleys[-1])

    def make(self, players, winner, nb_sets):
        """
        The result, as it is sent
        """
        won = {player.ident for player in winners_of(players, winner, nb_sets)}
        count = len(players)
        teams = count // 2 if self.teaming and count >= 4 and count % 2 == 0 else 0
        if teams:
            # (the teammate of a player : half of the players further)
            won = {player.ident for player in players if player.ident % teams in {ident % teams for ident in won}}
        rows = []
        for player in players:
            row = dict(self.rows.get(player.name) or {'name': player.name})
            row.update(won=player.ident in won, sets=int(player.sets), team=player.ident % teams if teams else None)
            rows.append(row)
        return {'family': self.family, 'low': self.low, 'sets': int(nb_sets or 1), 'players': rows}
