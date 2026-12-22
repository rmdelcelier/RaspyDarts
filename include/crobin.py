'''
The display « Moderne » of Robin Drink and Robin Strip (their own screen, layout_robin of
include/cmoderngames.py) : the target of the game with its zones in colour (first dart : the zone
which makes a chosen opponent drink, a random one, himself ; second dart : the zone of each player),
the players beside it in the colour of their zone, the one who plays in the column on the left. The
messages of the game (its box and its pictures) and the drawing of the random opponent are kept.
'''
import random
import sys

import pygame

from include import cmenustyle, cshapes

# The colours of the zones (those of the pictures of the classic screen : R5.png...)
ZONE_COLORS = {'R': (255, 0, 0), 'G': (0, 255, 0), 'B': (0, 0, 255), 'M': (128, 0, 0), 'Y': (255, 255, 0),
               'P': (187, 0, 173), 'O': (255, 153, 0), 'D': (247, 19, 142), 'S': (192, 192, 192), 'T': (210, 180, 140)}


# The first dart in the display « Moderne » : the colours of its zones (not those of the players : red,
# green and blue are the zones of the first three), the name for the leds of the target and the colour
# on the screen ; the zone which makes himself drink : his own colour
FIRST_CHOOSE = ('gold', (255, 200, 0))
FIRST_RANDOM = ('white', (240, 240, 240))
# The classic display : the colours of its pictures (G5.png, B5.png, R5.png)
CLASSIC_FIRST = (('green', ZONE_COLORS['G']), ('blue', ZONE_COLORS['B']), ('red', ZONE_COLORS['R']))
# The segments without zone (on the target and in the legend)
NOBODY = (66, 66, 76)


def robin_parts(key):
    ''' The parts of the target for a zone : 20 (the whole segment) or 'T20' (its triple alone) '''
    return [key] if isinstance(key, str) else [f'{part}{key}' for part in 'SDT']


class RobinModern:
    '''
    What Robin Drink and Robin Strip share in the display « Moderne » ; the game gives ROBIN_PREFIX
    (its texts and sounds : robin, robin_strip) and ROBIN_IMAGES (the folder of its pictures)
    '''
    ROBIN_PREFIX = 'robin'
    ROBIN_IMAGES = 'robin_drink'
    ROBIN_BACK = 'bg_robin_drink_back'

    def robin_targets(self):
        ''' The zones of the players (the segmentsForTarget of the game) '''
        return getattr(sys.modules[type(self).__module__], 'segmentsForTarget')

    def robin_mixed(self):
        '''
        The option « Mélange » : the simple, the double and the triple of a number drawn each on its own
        (the display « Moderne » alone : the pictures of the classic screen colour the whole segment)
        '''
        return bool(self.options.get('mix', False)) and self.display_mode == 'modern'

    def robin_pool(self):
        ''' What is drawn : the 20 numbers, or the 60 parts with the option « Mélange » '''
        if self.robin_mixed():
            return [f'{part}{number}' for number in range(1, 21) for part in 'SDT']
        return list(range(1, 21))

    @staticmethod
    def robin_in(hit, keys):
        ''' The dart hit (S20, T5...) in one of the zones keys (numbers, or parts with the option « Mélange ») '''
        try:
            number = int(hit[1:])
        except (TypeError, ValueError):
            return False
        return number in keys or hit in keys

    def robin_first_colors(self, actual_player):
        ''' The zones of the first dart : (name of the leds, colour) to choose, at random, himself '''
        if self.display_mode != 'modern':
            return CLASSIC_FIRST
        _, name, letter = self.robin_targets()[actual_player]
        return FIRST_CHOOSE, FIRST_RANDOM, (name, ZONE_COLORS.get(letter, (200, 200, 200)))

    def robin_draw_first(self, actual_player, counts):
        '''
        The zones of the first dart (counts : how many to choose, at random, himself ; three times as many
        with the option « Mélange ») ; the leds of the target {S20: colour}
        '''
        pool = self.robin_pool()
        random.shuffle(pool)
        factor = 3 if self.robin_mixed() else 1
        drawn = []
        for count in counts:
            drawn.append(pool[:count * factor])
            pool = pool[count * factor:]
        self.segmentsOpponents, self.segmentsRamdom, self.segmentsPlayer = drawn
        segments = {}
        for keys, (name, _) in zip(drawn, self.robin_first_colors(actual_player)):
            for key in keys:
                for part in robin_parts(key):
                    segments[part] = name
        return segments

    def robin_draw_targets(self, players):
        '''
        The zones of the players for the second dart (mode random) : 3 numbers each under 7 players, else
        2 ; three times as many parts with the option « Mélange »
        '''
        targets = self.robin_targets()
        pool = self.robin_pool()
        random.shuffle(pool)
        count = (3 if len(players) < 7 else 2) * (3 if self.robin_mixed() else 1)
        for player in players:
            old = targets[player.ident]
            targets[player.ident] = (pool[:count], old[1], old[2])
            pool = pool[count:]

    def robin_target_leds(self, players):
        ''' The leds of the target for the second dart : the zone of each player in his colour '''
        targets = self.robin_targets()
        segments = {}
        for player in players:
            keys, name, _ = targets[player.ident]
            for key in keys:
                for part in robin_parts(key):
                    segments[part] = name
        return segments

    def robin_word(self, count):
        ''' « 2 verres », « 1 vêtement » '''
        lang = self.display.lang
        return f"{count} {lang.translate(f'{self.ROBIN_PREFIX}-glasses' if count > 1 else f'{self.ROBIN_PREFIX}-glass')}"

    def modern_extra(self, data, players, actual_round, actual_player, end_of_game):
        '''
        Its own screen (layout_robin) : the zones of the target for the dart to throw, the zone of each
        player, what the one who plays has to do
        '''
        lang = self.display.lang
        targets = self.robin_targets()
        launch = getattr(self, 'player_launch', 1)
        zones = []
        first = self.robin_first_colors(actual_player)
        if launch == 1:
            for keys, (_, color) in zip((getattr(self, 'segmentsOpponents', []), getattr(self, 'segmentsRamdom', []),
                                         getattr(self, 'segmentsPlayer', [])), first):
                zones += [(key, color) for key in keys]
        else:
            for player in players:
                numbers, _, letter = targets[player.ident]
                zones += [(number, ZONE_COLORS.get(letter, (200, 200, 200))) for number in numbers]
        for entry, player in zip(data['players'], players):
            numbers, _, letter = targets[player.ident]
            entry['zone'] = ZONE_COLORS.get(letter, (200, 200, 200))
            entry['numbers'] = list(numbers)
        current = data['players'][actual_player]
        darts = list(getattr(self, 'modern_robin_darts', {}).get((actual_player, actual_round), []))
        current['darts'] = (darts + [None, None])[:2]
        # (the bull : the colours of the players)
        bull = [ZONE_COLORS.get(targets[player.ident][2], (200, 200, 200)) for player in players]
        legend = []
        if launch == 1:
            legend = [(first[0][1], lang.translate('modern-robin-choose')),
                      (first[1][1], lang.translate('modern-robin-random')),
                      (first[2][1], lang.translate('modern-robin-self')),
                      (NOBODY, lang.translate('modern-robin-nobody')),
                      (bull or [(255, 200, 0)], lang.translate('modern-robin-bull'))]
        multi = getattr(self, 'currentMulti', 1)
        # Its background (that of the classic screen), unless the theme gives one to the games
        display = self.display
        if not (display.in_theme_images(display.game_background_name(self.logo)) or display.in_theme_images(display.GAMES_BACKGROUND)):
            data['background'] = display.file_class.get_full_filename(self.ROBIN_BACK, 'images')
        data.update({'layout': 'robin', 'low': True, 'falling_red': False,
                     'robin': {'bull': bull, 'zones': zones, 'phase': 1 if launch == 1 else 2, 'legend': legend,
                               'title': lang.translate('modern-robin-first' if launch == 1 else 'modern-robin-second'),
                               'count_label': lang.translate(f'{self.ROBIN_PREFIX}-glasses'),
                               'multi': self.robin_word(multi) if launch != 1 and multi > 1 else None}})

    def robin_dart(self, actual_player, actual_round, hit):
        ''' A dart of the volley, for his darts in the display « Moderne » (the game keeps none) '''
        darts = self.__dict__.setdefault('modern_robin_darts', {}).setdefault((actual_player, actual_round), [])
        if len(darts) >= 2:
            darts.clear()
        darts.append(hit)

    def robin_blink(self, hit):
        '''
        The part of the target hit blinks on the screen (display « Moderne »), before the message of the
        game which hides the middle of the target : 3 times, 0.75 s
        '''
        board = getattr(self, 'modern', None)
        if self.display_mode != 'modern' or board is None or not hasattr(board, 'robin_flash'):
            return
        try:
            for _ in range(3):
                rect = board.robin_flash(hit)
                if rect is None:
                    return
                self.display.update_screen(rect_array=[rect])
                pygame.time.wait(140)
                board.robin_unflash(rect)
                self.display.update_screen(rect_array=[rect])
                pygame.time.wait(110)
        except Exception:    # pylint: disable=broad-except
            pass

    def robin_sound(self, name):
        ''' The sounds of the messages (they were given back in a handler nobody read : not heard) '''
        if not name:
            return
        try:
            self.display.play_sound(name)
        except Exception:    # pylint: disable=broad-except
            pass

    def robin_veil(self):
        '''
        Under a message of the game : the display « Moderne » darkened (its screen stays seen) ; the
        classic screen : its background
        '''
        if self.display_mode != 'modern':
            return False
        veil = pygame.Surface(self.display.screen.get_size(), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 150))
        self.display.screen.blit(veil, (0, 0))
        return True

    def robin_roulette(self, players, actual_player, chosen):
        '''
        The drawing of the random opponent : the light goes from one to the other and stops on the
        one chosen (the display « Moderne » : on the panels beside the target). True : shown here
        '''
        if self.display_mode != 'modern':
            return False
        board = getattr(self, 'modern', None)
        tiles = getattr(board, 'robin_tiles', None)
        others = [index for index in range(len(players)) if index != actual_player]
        if not tiles or chosen not in others:
            # (the panels not seen : the message says who drinks)
            pygame.time.wait(1200)
            return True
        # (some turns, then on to the one chosen)
        steps = len(others) * random.randint(2, 3) + others.index(chosen) + 1
        screen = self.display.screen
        previous = None
        gold = (255, 200, 0)
        for step in range(steps):
            index = others[step % len(others)]
            rect = tiles.get(players[index].name)
            if previous is not None:
                screen.blit(board.base, previous, previous)
            if rect is not None:
                frame = pygame.Surface(rect.size, pygame.SRCALPHA)
                corner = max(4, rect.height // 6)
                if cshapes.active():
                    # (a new transparent layer : the translucent box, then its frame, with smooth corners)
                    for part in (cmenustyle.smooth_box(rect.size, gold + (90,), corner), cmenustyle.smooth_box(rect.size, gold + (255,), corner, max(3, rect.height // 20))):
                        frame.blit(part, (0, 0), special_flags=pygame.BLEND_RGBA_MAX)
                else:
                    pygame.draw.rect(frame, gold + (90,), frame.get_rect(), border_radius=corner)
                    pygame.draw.rect(frame, gold, frame.get_rect(), max(3, rect.height // 20), border_radius=corner)
                screen.blit(frame, rect.topleft)
            self.display.update_screen(rect_array=[r for r in (previous, rect) if r is not None])
            previous = rect
            # (slower at the end)
            pygame.time.wait(40 + max(0, step - steps + 8) * 35)
        pygame.time.wait(600)
        return True
