"""
Online games of the account of the borne : « Ma fiche » (its figures) and « Mes parties » (the games
played, the last ones first). Read from the server of the online games, which keeps them without any
name (docs : page « Vos données » of the server)
"""
import json
import queue
import ssl
import threading
import time
import urllib.error
import urllib.request

import pygame
from include import cshapes

from include import cbganim
from include import caccount
from include.cchat import draw_button, draw_line, shortcuts
from include.cscreen import ENTER_KEYS, ESCAPE_KEYS, UP_KEYS, DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS

ARROWS = UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS


def fetch(session, path):
    """
    An answer of the server, or the key of the text which says why there is none
    """
    request = urllib.request.Request(caccount.BASE + '/joueurs-parties/' + path, headers={
        'Accept': 'application/json', 'Cookie': caccount.COOKIE + '=' + session['token']})
    try:
        with urllib.request.urlopen(request, timeout=12, context=ssl.create_default_context()) as response:
            data = json.loads(response.read(262144).decode('utf-8'))
        return data if isinstance(data, dict) else 'online-games-unavailable'
    except urllib.error.HTTPError as error:
        return 'online-account-required' if error.code == 401 else 'online-games-unavailable'
    except (OSError, ValueError):
        return 'online-games-unavailable'


def number(value):
    ''' A figure, without its decimals when it has none ; None : a dash '''
    if value is None:
        return '-'
    return f'{value:g}' if isinstance(value, (int, float)) else str(value)


def game_name(name):
    ''' The name of a game, from the one of its file '''
    return str(name or '?').replace('_', ' ')


class Card:
    """
    The two pages : the tabs at the top, the page, « Retour »
    """
    def __init__(self, display, session):
        self.display = display
        self.translate = display.lang.translate
        self.session = session
        self.colors = display.colorset
        self.width, self.height = display.res['x'], display.res['y']
        self.tall = self.height > self.width
        self.page = 'card'
        self.card = None                # The figures ; a text : why there is none
        self.games = None               # The games read so far ; a text : why there is none
        self.more = None                # What to ask for the next ones
        self.first = 0                  # First game shown
        self.answers = queue.Queue()
        self.loading = set()
        self.buttons = shortcuts(display, 'online_games')
        self.load('card', 'fiche')
        self.load('games', 'liste')

    def load(self, what, path):
        ''' Asked in the background, the answer taken by the screen (take) '''
        if what in self.loading:
            return
        self.loading.add(what)
        threading.Thread(target=lambda: self.answers.put((what, fetch(self.session, path))), daemon=True).start()

    def take(self):
        ''' The answers which came. True : the screen changes '''
        changed = False
        while not self.answers.empty():
            what, data = self.answers.get()
            self.loading.discard(what)
            changed = True
            if what == 'card':
                self.card = data
            elif isinstance(data, str):
                # (the games already read stay)
                self.games, self.more = self.games or data, None
            elif not data.get('keep', True):
                self.games = 'online-games-refused'
            else:
                before = self.games if isinstance(self.games, list) else []
                self.games, self.more = before + (data.get('games') or []), data.get('next')
        return changed

    # ------------------------------------------------------------------ places
    def area(self, x, y, width, height):
        return pygame.Rect(int(self.width * x), int(self.height * y), int(self.width * width), int(self.height * height))

    def panel(self, rect, color='menu-header'):
        self.display.new_blit_rect2(rect, self.colors[color], corners='All', border_radius=int(self.height * .012), alpha=255)

    def line(self, text, rect, color='menu-text', align='Left', size=None):
        draw_line(self.display, text, rect, self.colors[color], size=size, align=align)

    # ------------------------------------------------------------------ pages
    def tiles(self):
        ''' The figures at the top : (text, value) '''
        card = self.card
        x01, cricket = card.get('x01') or {}, card.get('cricket') or {}
        games = card.get('games') or 0
        won = number(card.get('won'))
        if games:
            won += f"  ({round(100 * card.get('won', 0) / games)} %)"
        return [('online-games-played', number(games)), ('online-games-won', won),
                ('online-games-average', number(x01.get('average'))), ('online-games-180', number(x01.get('ton80'))),
                ('online-games-volley', number(x01.get('best_volley'))), ('online-games-checkout', number(x01.get('best_checkout'))),
                ('online-games-mpr', number(cricket.get('mpr')))]

    def draw_card(self):
        tiles = self.tiles()
        columns = 2 if self.tall else len(tiles)
        # (on its side : the first one as wide as the screen, the others two by two)
        for index, (text, value) in enumerate(tiles):
            if self.tall:
                rect = self.area(.04, .20, .92, .065) if index == 0 else \
                    self.area(.04 + (index - 1) % 2 * .465, .273 + (index - 1) // 2 * .073, .455, .065)
            else:
                step = .92 / columns
                rect = self.area(.04 + index * step, .20, step - .008, .16)
            self.panel(rect)
            inside = rect.inflate(-int(rect.width * .08), -int(rect.height * .12))
            top = int(inside.height * .36)
            self.line(self.translate(text), pygame.Rect(inside.x, inside.y, inside.width, top), align='Center')
            self.line(value, pygame.Rect(inside.x, inside.y + top, inside.width, inside.height - top), 'menu-text-white', 'Center')
        games = [(game_name(row['game']), number(row['games']), number(row['won']), number(row.get('best_score')))
                 for row in self.card.get('by_game') or []]
        others = [(row.get('name') or self.translate('online-games-other'), number(row['games']), number(row['won']), number(row['lost']))
                  for row in self.card.get('opponents') or []]
        left, right = (self.area(.04, .50, .92, .18), self.area(.04, .69, .92, .18)) if self.tall else \
            (self.area(.04, .375, .452, .495), self.area(.508, .375, .452, .495))
        self.table(left, 'online-games-favorites', ('online-games-played', 'online-games-won', 'online-games-best'), games)
        self.table(right, 'online-games-opponents', ('online-games-played', 'online-games-won', 'online-games-lost'), others)

    def table(self, rect, title, heads, rows):
        ''' A list : its title, the names of its three columns of figures, its rows '''
        self.panel(rect)
        lines = 5 if self.tall else 8
        height = rect.height // (lines + 1)
        inside = rect.inflate(-int(rect.width * .05), 0)
        wide = int(inside.width * .17)

        def row(index, texts, color, numbers):
            y = rect.y + index * height + (rect.height - height * (lines + 1)) // 2
            self.line(texts[0], pygame.Rect(inside.x, y, inside.width - 3 * wide - 8, height), color, size=height * .62)
            for place, text in enumerate(texts[1:]):
                self.line(text, pygame.Rect(inside.right - (3 - place) * wide + 4, y, wide - 8, height), numbers, 'Center', size=height * .62)
        row(0, [self.translate(text) for text in (title,) + heads], 'menu-text-white', 'menu-text')
        for index, texts in enumerate(rows[:lines], 1):
            row(index, texts, 'menu-text', 'menu-text-white')

    def game_texts(self, game):
        ''' A game of the list : date, game, opponents, score, result, colour of the result '''
        players = game.get('players') or []
        me = next((player for player in players if player.get('me')), {})
        others = [player for player in players if not player.get('me')]
        names = ', '.join(player.get('name') or self.translate('online-games-other') for player in others)
        field = 'sets' if (game.get('sets') or 1) > 1 else 'score'
        score = '{} - {}'.format(number(me.get(field)), ' / '.join(number(player.get(field)) for player in others))
        result = game.get('result') if game.get('result') in ('won', 'lost', 'tied') else 'tied'
        color = {'won': 'menu-ok', 'lost': 'menu-ko', 'tied': 'menu-inactive'}[result]
        text = self.translate('online-result-' + result)
        if not game.get('confirmed', True):
            text, color = self.translate('online-games-not-counted'), 'menu-inactive'
        return (time.strftime('%d/%m/%Y  %H:%M', time.localtime(game.get('ended') or 0)), game_name(game.get('game')),
                names, score, text, color)

    def rows_shown(self):
        return 9 if self.tall else 10

    def draw_games(self):
        ''' The games, one line each (two on a screen on its side) '''
        count = self.rows_shown()
        step = .67 / count
        for index, game in enumerate(self.games[self.first:self.first + count]):
            rect = self.area(.04, .20 + index * step, .92, step - .007)
            self.panel(rect)
            date, name, others, score, result, color = self.game_texts(game)
            inside = rect.inflate(-int(rect.width * .03), 0)

            def cell(x, width, text, ink='menu-text', align='Left', row=0):
                ''' A text of this line : its place in the line, from 0 to 1 '''
                height = inside.height // 2 if self.tall else inside.height
                self.line(text, pygame.Rect(inside.x + int(inside.width * x), inside.y + row * height, int(inside.width * width), height),
                          ink, align, size=height * (.62 if self.tall else .5))
            badge = pygame.Rect(inside.x + int(inside.width * (.78 if self.tall else .86)), rect.y + int(rect.height * (.12 if self.tall else .15)),
                                int(inside.width * (.22 if self.tall else .14)), int(rect.height * (.4 if self.tall else .7)))
            self.panel(badge, color)
            self.line(result, badge.inflate(-int(badge.width * .1), 0), 'menu-text-black', 'Center', size=badge.height * .6)
            if self.tall:
                cell(0, .76, name, 'menu-text-white')
                cell(0, .30, date, row=1)
                cell(.32, .44, others, row=1)
                cell(.76, .24, score, 'menu-text-white', 'Center', row=1)
            else:
                cell(0, .17, date)
                cell(.18, .20, name, 'menu-text-white')
                cell(.39, .29, others)
                cell(.69, .16, score, 'menu-text-white', 'Center')

    def draw(self, zones, chosen):
        display = self.display
        display.display_background()
        user = self.session.get('user') or {}
        display.blit_text2('online-games-title', self.area(.045, .02, .60 if not self.tall else .9, .09 if not self.tall else .07), self.colors['menu-text-white'], align='Left')
        self.line(self.translate('online-account-name').format(name=user.get('username', '?')),
                  self.area(.68, .04, .28, .05) if not self.tall else self.area(.045, .095, .9, .025), align='Left')
        zones.clear()
        for index, name in enumerate(('card', 'list')):
            zones[name] = self.area(.04 + index * .235, .115, .225, .065) if not self.tall else self.area(.04 + index * .465, .13, .455, .05)
        zones['back'] = self.area(.40, .905, .20, .065) if not self.tall else self.area(.30, .905, .40, .05)
        for name, rect in zones.items():
            shown = {'card': 'card', 'list': 'games'}.get(name) == self.page
            color = 'menu-selected' if chosen == name else 'menu-ok' if shown else 'menu-buttons'
            draw_button(display, rect, self.buttons.get(name, (None, 'back')), 'online_games', self.colors[color])
            if shown and chosen == name:
                display.blit_border(rect, self.colors['menu-ok'], max(3, int(self.height * .005)), corners='All',
                                    border_radius=int(rect.height * .15), alpha=255)
        data = self.card if self.page == 'card' else self.games
        text = data if isinstance(data, str) else 'Loading' if data is None else None
        if text is None and self.page == 'card' and not data.get('keep', True):
            text = 'online-games-refused'
        elif text is None and not (data.get('games') if self.page == 'card' else data):
            text = 'online-games-none'
        if text is not None:
            self.line(self.translate(text), self.area(.06, .45, .88, .06), 'menu-text-white', 'Center')
        elif self.page == 'card':
            self.draw_card()
        else:
            self.draw_games()
            # The games over and under the ones shown : arrows, clicked too
            total = len(self.games)
            for name, x, shown in (('before', .64, self.first > 0), ('after', .70, self.first + self.rows_shown() < total or self.more)):
                if shown:
                    zones[name] = rect = self.area(x, .905, .05, .065) if not self.tall else self.area(.75 + (x - .64) * 2, .905, .09, .05)
                    display.new_blit_rect2(rect, self.colors['menu-selected' if chosen == name else 'menu-buttons'], corners='All',
                                           border_radius=int(rect.height * .15), alpha=255)
                    size, side = rect.height // 4, 1 if name == 'after' else -1
                    cshapes.polygon(display.screen, self.colors['menu-text-black'], [
                        (rect.centerx - size, rect.centery - side * size // 2), (rect.centerx + size, rect.centery - side * size // 2),
                        (rect.centerx, rect.centery + side * size // 2)])
        display.update_screen()

    def scroll(self, way):
        ''' The games before or after the ones shown ; the next ones asked when they are near '''
        if not isinstance(self.games, list):
            return
        count = self.rows_shown()
        self.first = max(0, min(self.first + way * count, (len(self.games) - 1) // count * count))
        if self.more and self.first + 2 * count > len(self.games):
            self.load('games', f'liste?avant={self.more}')

    @cbganim.moving
    def run(self):
        display = self.display
        keys = {button[0]: name for name, button in self.buttons.items() if button[0]}
        zones, chosen, redraw = {}, 'card', True
        while True:
            if self.take():
                redraw = True
            if redraw:
                self.draw(zones, chosen)
                if chosen not in zones:
                    # (the last games, or the first ones again : the other arrow)
                    chosen = {'after': 'before', 'before': 'after'}.get(chosen)
                    chosen = chosen if chosen in zones else 'list'
                    continue
                redraw = False
            key = display.rpi.listen_inputs(['arrows', 'fx', 'alpha'], ['enter', 'escape', 'space', 'single-click'], timeout=200)
            if not key:
                continue
            clicked = display.is_clicked(zones, key)
            if clicked:
                chosen = key = clicked
            elif key in keys:
                key = keys[key]
            if key == display.REVEAL_KEY:
                display.reveal_shortcuts()
                redraw = True
                continue
            if key in ENTER_KEYS:
                key = chosen
            if key in ESCAPE_KEYS or key == 'back':
                return
            if key in ('card', 'list'):
                self.page, chosen = 'card' if key == 'card' else 'games', key
            elif key in ('before', 'after'):
                self.scroll(1 if key == 'after' else -1)
            elif key in ARROWS:
                chosen = display.spatial_step(list(zones.items()), chosen, key)
            else:
                continue
            redraw = True
