"""
Editor of the screens of menus on the borne (Paramètres > Modifier les écrans) : the buttons
of a menu moved, resized by their handles, added or deleted, their shortcut changed, with the
keyboard (a key held down repeats), the buttons of the borne, the darts (keys of the
navigation, docs/menu/menus.md section 9), the mouse or a finger (a button or its handles
dragged).

The screen is frozen when it opens : each button keeps the place it has on the screen (free
placement, section 7.5), so moving one never moves the others. Saved in the menus of the
theme (themes/<theme>/menu/menus.yaml), the previous file kept as menus.yaml.bak
"""

import copy
import os
import re
import shutil
import time

import pygame
from include import cshapes
from include import ccarousel

from include import cexplorer
from include import cmenus
from include import cpaths
from include import cmenustyle

try:
    import yaml
except ImportError:
    yaml = None

# Menus the editor changes (name of the menu, text of the list of the screens)
SCREENS = (('main', 'editor-screen-main'), ('miscellaneous', 'editor-screen-miscellaneous'),
           ('settings', 'editor-screen-settings'), ('players', 'editor-screen-players'),
           ('categories', 'editor-screen-categories'), ('games', 'editor-screen-games'),
           ('options', 'editor-screen-options'))
# Steps of a move or a resize, in parts of the screen (0 : one pixel ; + and - change it)
STEPS = (0, 0.0025, 0.005, 0.01, 0.02, 0.05)
FIRST_STEP = 3
# Handles of a button : (part of the width, part of the height) of the handle on its rect
HANDLES = ((0, 0), (0.5, 0), (1, 0), (1, 0.5), (1, 1), (0.5, 1), (0, 1), (0, 0.5))
# Frame of the button moved or resized, and its handle moved
MOVING = (255, 200, 0)
# Smallest button, in parts of the screen
SMALLEST = 0.02
# Keys added by the game to the buttons it shows (not written in the file)
RUNTIME_KEYS = ('logo_image', 'game_logo', 'unavailable', 'place_free', 'look_of')
# Keys of the automatic layouts : a button placed freely does not use them
LAYOUT_KEYS = ('span', 'cell', 'zone', 'space_before', 'space_left')
# A key held down : repeated after this delay, at this interval (ms)
REPEAT = (350, 60)
# Keys which can be a shortcut of a button (not c : the secret key showing them)
SHORTCUT_KEYS = re.compile(r'^(F([1-9]|1[0-2])|[abd-z0-9])$')
# A drag drawn again at most every (s) : a drawing takes 50 to 90 ms on a Pi 3
DRAG_FRAME = 0.04
# Snapping : an edge or a centre caught by those of the other buttons, the edges and the middle
# of the screen, this near (part of the screen) ; the lines it is caught by drawn in this colour
SNAP = 0.01
GUIDE = (0, 200, 255)
# Shapes a button can be given (over the one of its style)
SHAPES = ('rectangle', 'rounded', 'pill')
# The version (V4.6) of the menus which show it : an element placed as the buttons, kept in
# show_version of the menu (not in its buttons)
VERSION_ID = '__version__'
# The band of the title of the menu (« Raspydarts » on the main screen) : an element placed as
# the buttons, renamed or deleted, kept in title of the menu (false : no title)
TITLE_ID = '__title__'
# The wheel of a menu shown as a carousel (include/ccarousel.py) : an element placed and resized as
# the buttons, kept in area and carousel of the menu ; its cards are in Editor.cards
WHEEL_ID = '__carousel__'
# Sizes offered for a card of the wheel, in percent of the wheel
CARD_SIZES = tuple(range(20, 101, 5))
# The states of a button which can have an image of their own (normal : its background ;
# pressed : seen for a moment when it is chosen ; disabled : greyed, when it can not be used)
STATES = ('normal', 'selected', 'pressed', 'disabled')
# States whose colour can be chosen
COLOR_STATES = ('normal', 'selected')
# Buttons arranged in a zone : the spaces between them (parts of the screen), the zone drawn
GAPS = (0, 0.005, 0.01, 0.02, 0.03, 0.05)
FIRST_GAP = 2
MOST_CELLS = 12
ZONE = (255, 200, 0, 50)


def plain(text):
    '''
    A text without capitals nor accents (a search)
    '''
    import unicodedata    # pylint: disable=import-outside-toplevel
    return ''.join(char for char in unicodedata.normalize('NFD', str(text).lower()) if unicodedata.category(char) != 'Mn')


class Editor:
    '''
    The editor of one menu, drawn and driven by the Screen of the game
    '''

    def __init__(self, screen, name, keys):
        self.screen = screen
        self.name = name
        self.keys = keys
        self.menus = screen.menus()
        self.menu = self.menus.menu(name)
        self.resolution = self.menus.data.get('resolution')
        self.size = screen.screen.get_size()
        self.units = cmenustyle.Units(self.size, self.resolution)
        self.removed = []
        # The buttons deleted which stay hidden instead (Redémarrer RaspyDarts : its shortcut F11)
        self.hidden_again = set()
        self.changed = False
        self.step = FIRST_STEP
        self.mode = 'select'
        self.handle = 4
        self.menu_rect = pygame.Rect(0, 0, 0, 0)
        self.snap = True
        self.dragging = False
        # The zone where buttons are arranged (mode zone), and the last choices of the arrangement
        self.zone = None
        self.arrangement = {'columns': None, 'rows': None, 'gap': GAPS[FIRST_GAP], 'inside': False}
        # The buttons shown in the menu (not those at the bottom), with their place on the screen
        shown = [button for button in self.menus.buttons(name)
                 if button.get('visible', True) is not False and not button.get('footer')]
        self.items = []
        # Paramétrage matériel has tabs : the tiles of each one (self.tabs), those of the tab
        # shown (self.tab) in self.items with what is on every tab
        self.tabs = None
        self.tabs_look = copy.deepcopy(screen.tabs_look())
        self.tabs_before = copy.deepcopy(self.tabs_look)
        if name == 'settings':
            self.load_tabs(shown)
        else:
            rects = cmenustyle.layout(self.menu, shown, self.size, self.resolution)[0]
            for index, button in enumerate(shown, 1):
                if index in rects:
                    self.items.append({'button': self.clean(button), 'rect': pygame.Rect(rects[index])})
        # The buttons at the bottom (Retour, Vérifier les mises à jour...) : placed and changed as the
        # others ; written with a place only once moved (their place of always kept until then)
        for button in self.menus.buttons(name):
            if button.get('visible', True) is not False and button.get('footer') in screen.FOOTERS:
                rect = screen.menu_footer_rect(button)
                self.items.append({'button': self.clean(button), 'rect': rect, 'footer': True, 'start': pygame.Rect(rect)})
        # The informations of the band at the top (full version, model, addresses) : placed, deleted,
        # added as the version
        for info_name, info_place in screen.menu_info(self.menu):
            rect = screen.info_rect(info_name, info_place)
            self.items.append({'button': {'id': f'info-{info_name}', 'info': info_name}, 'rect': rect,
                               'start': pygame.Rect(rect), 'placed': info_place is not None})
        self.version_shown = self.menu.get('show_version') or False
        if self.version_shown:
            self.items.append({'button': {'id': VERSION_ID, 'version': True},
                               'rect': screen.menu_version_rect(self.version_shown)})
        # The band of the title, as the screen shows it
        self.title_value = copy.deepcopy(self.menu.get('title'))
        self.title_shown = screen.menu_text_look(name, 'title')[0] is not None
        if self.title_shown:
            self.title_rect = screen.menu_title_rect(name)
            self.items.append({'button': {'id': TITLE_ID, 'title': True, 'text': self.title_text_value(self.title_value)},
                               'rect': pygame.Rect(self.title_rect)})
        # The wheel of a carousel : its cards out of the elements of the screen
        self.cards = []
        self.wheel_drawn = None
        self.carousel = None
        if ccarousel.wanted(name, self.menu):
            self.carousel = copy.deepcopy(ccarousel.block_of(self.menu))
            self.take_cards(ccarousel.area_of(self.menu, self.units))
            for item in self.cards:
                item['unplaced'] = not isinstance(item['button'].get('place'), dict)
            fixed = [item for item in self.items if self.can_turn(item) and not item['button'].get('place')]
            rects = ccarousel.fixed_rects(screen, [item['button'] for item in fixed])
            for number, item in enumerate(fixed):
                item['rect'] = rects[number]
            if not isinstance(self.menu.get('area'), dict):
                wheel = self.items[0]
                wheel['rect'] = ccarousel.clear_area(wheel['rect'], [item['rect'] for item in self.staying()])
        self.selected = 1
        # Its background : the one of the files (None : the one of the theme), and the one
        # given back by Back while they are browsed
        self.backdrop = self.menu.get('background')

    # ------------------------------------------------------------------ tabs
    def load_tabs(self, buttons):
        '''
        The tabs and the tiles of each one, at the places the game gives them. An item of a tile
        keeps the button of the file : its place of before the tabs stays in it
        '''
        originals = {self.menus.button_id(button): button for button in buttons}
        self.tabs = []
        self.tab = getattr(self.screen, 'setup_tab', 0)
        for number in range(len(cmenus.SETTINGS_TABS)):
            shown = cmenus.settings_tab(buttons, number, self.resolution)
            rects = cmenustyle.layout(self.menu, shown, self.size, self.resolution)[0]
            tiles = []
            for index, button in enumerate(shown, 1):
                ident = self.menus.button_id(button)
                if ident not in originals or index not in rects:
                    continue
                item = {'button': self.clean(originals[ident]), 'rect': pygame.Rect(rects[index])}
                if ident in cmenus.SETTINGS_ALWAYS:
                    item['shared'] = True
                    if number == 0:
                        self.items.append(item)
                else:
                    item.update(tile=True, start=pygame.Rect(rects[index]))
                    tiles.append(item)
            self.tabs.append(tiles)
        shown = cmenus.settings_tab(buttons, self.tab, self.resolution)
        rects = cmenustyle.layout(self.menu, shown, self.size, self.resolution)[0]
        heads = [{'button': button, 'rect': pygame.Rect(rects[index]), 'head': True}
                 for index, button in enumerate(shown, 1) if button.get('action') == 'tab']
        self.items = heads + self.tabs[self.tab] + self.items
        self.mark_tab()

    def mark_tab(self):
        '''
        The head of the tab shown in its colour
        '''
        for item in self.items:
            if item.get('head'):
                if item['button']['tab'] == self.tab:
                    item['button'].update({key: dict(value) for key, value in cmenus.TAB_SHOWN.items()})
                else:
                    item['button'].pop('background', None)
                    item['button'].pop('border', None)

    def show_tab(self, number):
        '''
        Another tab : its tiles in the place of those of the tab before (kept, as they are)
        '''
        self.tabs[self.tab] = [item for item in self.items if item.get('tile')]
        others = [item for item in self.items if not item.get('tile')]
        heads = [item for item in others if item.get('head')]
        self.tab = number
        self.items = heads + self.tabs[number] + [item for item in others if not item.get('head')]
        self.selected = number + 1
        self.mark_tab()

    def all_items(self):
        '''
        The elements of the screen, those of the tabs not shown too (heads of the tabs apart)
        '''
        items = [item for item in self.items if not item.get('head')]
        if self.tabs is not None:
            items += [item for number, tiles in enumerate(self.tabs) if number != self.tab for item in tiles]
        return items + self.cards

    # ------------------------------------------------------------------ carousel
    @staticmethod
    def can_turn(item):
        ''' An element which can be a card of the wheel : a button, not at the bottom, nor a panel '''
        button = item['button']
        return not item.get('footer') and button.get('action') != 'online_players' and \
            not any(button.get(key) for key in ('version', 'info', 'title', 'wheel'))

    def take_cards(self, area):
        ''' The buttons of the wheel taken off the screen, the wheel put there (in area) '''
        taken = [item for item in self.items if self.can_turn(item) and ccarousel.in_wheel(item['button'])]
        self.cards += taken
        self.sort_cards()
        self.items = [item for item in self.items if not any(item is one for one in taken)]
        self.items.insert(0, {'button': {'id': WHEEL_ID, 'wheel': True}, 'rect': pygame.Rect(area)})

    def staying(self):
        ''' The buttons out of the wheel '''
        return [item for item in self.items if item.get('footer') or self.can_turn(item)]

    def lay_row(self, item=None):
        '''
        The buttons out of the wheel which had no place of their own (a menu in list) : in a row at the
        bottom, until they are moved. item : one more
        '''
        if item is not None:
            item['before'] = item['row'] = pygame.Rect(item['rect'])
        lying = [one for one in self.items if 'row' in one and one['rect'] == one['row']]
        others = [one['rect'] for one in self.staying() if not any(one is low for low in lying)]
        for one, rect in zip(lying, ccarousel.row(self.size, len(lying), others)):
            one['rect'], one['row'] = pygame.Rect(rect), pygame.Rect(rect)

    def sort_cards(self):
        ''' The cards in the order of the wheel : the one of the buttons of the file, those added after them '''
        order = [self.menus.button_id(button) for button in self.menu.get('buttons') or [] if isinstance(button, dict)]
        self.cards.sort(key=lambda item: order.index(self.menus.button_id(item['button']))
                        if self.menus.button_id(item['button']) in order else len(order))

    def wheel_menu(self):
        ''' The menu as it will be saved, for the drawing of its wheel '''
        return {**self.menu, 'layout': 'carousel', 'carousel': self.carousel}

    def draw_wheel(self, item):
        ''' The wheel in its box ; while it is resized : the outline of its cards only (its pictures are slow) '''
        buttons = [self.screen.favorite_button(card['button']) if self.name == 'main' else card['button'] for card in self.cards]
        rect = item['rect']
        if not buttons:
            return
        key = (repr(buttons), repr(self.carousel), rect.size)
        if self.wheel_drawn is None or self.wheel_drawn[0] != key:
            wheel = ccarousel.Wheel(self.screen, self.wheel_menu(), buttons, rect)
            if self.dragging:
                for card in wheel.outlines():
                    pygame.draw.rect(self.screen.screen, MOVING, card, 3)
                return
            self.wheel_drawn = (key, wheel)
        wheel = self.wheel_drawn[1]
        wheel.area = pygame.Rect(rect)
        wheel.draw(0)

    def set_carousel(self, choice):
        '''
        The menu as buttons at their places ('buttons'), or as a carousel ('horizontal', 'vertical') :
        the wheel takes the place of the buttons put in it ; the small ones (less than a third of the
        largest) stay where they are
        '''
        if choice == 'buttons':
            if self.carousel is None:
                return
            self.items = [item for item in self.items if not item['button'].get('wheel')] + self.cards
            missing = [item for item in self.cards if item.get('unplaced')]
            rects = cmenustyle.layout({'layout': 'list'}, [{'id': str(number)} for number in range(len(missing))], self.size, self.resolution)[0]
            for number, item in enumerate(missing, 1):
                item['rect'] = pygame.Rect(rects[number])
                item['unplaced'] = False
            for item in self.items:
                # (those of the row at the bottom : back where they were, unless they were moved)
                if 'row' in item and item['rect'] == item.pop('row'):
                    item['rect'] = pygame.Rect(item['before'])
            self.cards, self.carousel = [], None
        elif self.carousel is None:
            turning = [item for item in self.items if self.can_turn(item) and ccarousel.in_wheel(item['button'])]
            largest = max([item['rect'].width * item['rect'].height for item in turning] or [0])
            for item in turning:
                if item['rect'].width * item['rect'].height < largest / 3 and not isinstance(item['button'].get('carousel'), bool):
                    item['button']['carousel'] = False
            self.carousel = {'orientation': choice}
            taken = [item['rect'] for item in turning if ccarousel.in_wheel(item['button'])]
            area = taken[0].unionall(taken[1:]) if taken else pygame.Rect(0, 0, 0, 0)
            self.take_cards(area)
            for item in self.staying():
                if not item.get('footer') and not isinstance(item['button'].get('place'), dict):
                    self.lay_row(item)
            usual = ccarousel.area_of({**self.wheel_menu(), 'area': None}, self.units)
            # (a column of buttons is too narrow for a wheel which turns from left to right)
            if area.width < 0.6 * usual.width or area.height < (0.6 if choice == 'vertical' else 0.45) * usual.height:
                self.items[0]['rect'] = ccarousel.clear_area(usual, [item['rect'] for item in self.staying()])
        else:
            self.carousel['orientation'] = choice
            for key in ('width', 'height'):
                self.carousel.pop(key, None)
        self.selected = 1
        self.changed = True

    def layout_choice(self):
        ''' How the menu is shown, for the menu of the editor '''
        return 'buttons' if self.carousel is None else 'vertical' if ccarousel.is_vertical(self.wheel_menu()) else 'horizontal'

    def choose_layout(self):
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16,
                                      [[one, self.translate(f'carousel-{one}')] for one in ('buttons', 'horizontal', 'vertical')],
                                      navigate=self.layout_choice())
        if chosen not in (None, False, 'escape') and chosen != self.layout_choice():
            self.set_carousel(chosen)

    def wheel_actions(self, item):
        ''' The wheel chosen : moved, resized ; its way round, the size of its cards, its buttons '''
        choice = None
        while True:
            width, height = ccarousel.card_part(self.wheel_menu(), self.size)
            if 'width' not in self.carousel and self.wheel_drawn is not None and self.wheel_drawn[0][1] == repr(self.carousel):
                # (wider by itself for cards made of long images : see Wheel.widen)
                width = self.wheel_drawn[1].card[0] / max(1, item['rect'].width)
            items = [{'id': 'move', 'action': 'move', 'text': 'editor-move'},
                     {'id': 'resize', 'action': 'resize', 'text': 'editor-resize'},
                     {'id': 'buttons', 'action': 'buttons', 'text': 'carousel-choose', 'value': str(len(self.cards))},
                     {'id': 'layout', 'action': 'layout', 'text': 'carousel-layout', 'value': f'carousel-{self.layout_choice()}'},
                     {'id': 'width', 'action': 'width', 'text': 'carousel-card-width', 'value': f'{round(width * 100)} %'},
                     {'id': 'height', 'action': 'height', 'text': 'carousel-card-height', 'value': f'{round(height * 100)} %'},
                     {'id': 'side_size', 'action': 'side_size', 'text': 'carousel-side-size',
                      'value': f"{round(ccarousel.part(self.carousel.get('side_size'), ccarousel.SIDE_SIZE, 0.2, 1.0) * 100)} %"},
                     {'id': 'animation', 'action': 'animation', 'text': 'carousel-animation',
                      'value': self.carousel.get('animation') is not False},
                     {'id': 'dots', 'action': 'dots', 'text': 'carousel-dots', 'value': self.carousel.get('dots') is True}]
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back], title=self.translate('carousel'),
                                          initial=choice).get('id')
            if choice in ('move', 'resize'):
                self.mode, self.handle = choice, 4
                return
            if choice == 'back':
                return
            if choice == 'buttons':
                self.wheel_buttons()
            elif choice == 'layout':
                self.choose_layout()
                if self.carousel is None:
                    return
            elif choice == 'animation':
                self.carousel['animation'] = self.carousel.get('animation') is False
                self.changed = True
            elif choice == 'dots':
                self.carousel['dots'] = self.carousel.get('dots') is not True
                self.changed = True
            else:
                now = {'width': width, 'height': height}.get(choice, ccarousel.part(self.carousel.get('side_size'), ccarousel.SIDE_SIZE, 0.2, 1.0))
                near = min(CARD_SIZES, key=lambda size: abs(size - now * 100))
                chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16,
                                              [[str(size), f'{size} %'] for size in CARD_SIZES], navigate=str(near))
                if chosen not in (None, False, 'escape'):
                    self.carousel[choice] = int(chosen) / 100
                    self.changed = True

    def wheel_buttons(self):
        '''
        Every button of the menu, in the wheel or not : one chosen goes in or out ; those of the wheel
        first, in its order
        '''
        initial = None
        while True:
            entries = self.cards + [item for item in self.items if self.can_turn(item)]
            items = [{'id': self.menus.button_id(item['button']), 'action': 'turn', 'text': self.button_name(item['button']),
                      'value': any(item is card for card in self.cards)} for item in entries]
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back], title=self.translate('carousel-choose'),
                                          initial=initial, columns=2 if len(items) > 8 else None).get('id')
            if choice == 'back':
                return
            self.turn_button(next(item for item in entries if self.menus.button_id(item['button']) == choice))
            initial = choice

    def turn_button(self, item):
        ''' A button put in the wheel, or taken out of it : at the place it had, else in the row at the bottom '''
        inside = any(item is card for card in self.cards)
        if inside and len(self.cards) == 1:
            # (a wheel without a card is no menu)
            self.screen.message([self.translate('carousel-last')], 2500, None, 'middle', 'big')
            return
        item['button']['carousel'] = not inside
        if inside:
            self.cards = [card for card in self.cards if card is not item]
            self.items.append(item)
            wheel = next(one['rect'] for one in self.items if one['button'].get('wheel'))
            if item.pop('unplaced', None) or (not isinstance(item['button'].get('place'), dict) and item['rect'].colliderect(wheel)):
                self.lay_row(item)
        else:
            chosen = self.items[self.selected - 1] if 1 <= self.selected <= len(self.items) else None
            self.items = [one for one in self.items if one is not item]
            if 'row' in item and item['rect'] == item.pop('row'):
                item['rect'] = pygame.Rect(item['before'])
            self.cards.append(item)
            self.sort_cards()
            self.selected = next((number for number, one in enumerate(self.items, 1) if one is chosen), 1)
        self.changed = True

    @staticmethod
    def clean(button):
        '''
        A copy of a button without what the game added to it while showing it
        '''
        button = copy.deepcopy(button)
        for key in RUNTIME_KEYS:
            button.pop(key, None)
        return button

    def translate(self, key):
        return self.screen.lang.translate(key)

    def title_text_value(self, value):
        '''
        The text of a title of the files : a text, a text per language, or a block with its look
        '''
        if isinstance(value, dict) and value and not set(value) <= self.screen.LANGUAGES:
            return value.get('text')
        return value

    def title_look(self):
        '''
        The look of the title of the files (its block without its text and its place)
        '''
        value = self.title_value
        if isinstance(value, dict) and value and not set(value) <= self.screen.LANGUAGES:
            return {key: item for key, item in value.items() if key not in ('text', 'place')}
        return {}

    def title_text(self, button):
        '''
        The title as the screen shows it (the text of the language of the borne, translated)
        '''
        text = button.get('text')
        if isinstance(text, dict):
            language = str(self.screen.config.get_value('SectionGlobals', 'locale', False) or 'en')[:2]
            text = text.get(language) or text.get('en') or next(iter(text.values()), '')
        return self.translate(str(text or ''))

    def button_name(self, button):
        if button.get('version'):
            return self.translate('editor-version')
        if button.get('wheel'):
            return self.translate('carousel')
        if button.get('info'):
            return self.translate(f"editor-info-{button['info']}")
        if button.get('title'):
            return self.translate('editor-title-band')
        # A favorite : the name of its game, as on the screen
        return self.screen.lang.translate(self.screen.button_text(self.screen.favorite_button(button)))

    # ------------------------------------------------------------------ drawing
    def background(self):
        '''
        The background of the menu (its own image, or the one of the theme) and its title
        '''
        screen = self.screen
        block = self.backdrop
        # On black : a background with transparency let the screen before show through
        screen.screen.fill((0, 0, 0))
        if isinstance(block, dict) and isinstance(block.get('animated'), dict):
            # An animated background : seen still here
            from include import cbgchooser    # pylint: disable=import-outside-toplevel
            still = cbgchooser.still_of(screen, block['animated'], self.size)
            if still is not None:
                screen.screen.blit(still, (0, 0))
            else:
                screen.display_background()
        elif block is not None:
            block = cmenustyle.merge({'fit': 'cover'}, block) if isinstance(block, dict) else block
            screen.screen.blit(screen.menu_painter().background(block, self.size), (0, 0))
        else:
            screen.display_background()
        # Its subtitle (its title : an element of the editor, drawn with the buttons)
        subtitle = screen.menu_text_look(self.name, 'subtitle')[0]
        if subtitle:
            screen.styled_title(self.name, None, subtitle)

    def step_text(self):
        step = STEPS[self.step]
        return '1 px' if step == 0 else f"{step * 100:g} %"

    def step_pixels(self, axis):
        step = STEPS[self.step]
        return 1 if step == 0 else max(1, int(round(step * self.size[0 if axis == 'x' else 1])))

    def help_text(self):
        key = {'move': 'editor-help-move', 'resize': 'editor-help-resize', 'zone': 'editor-help-zone'}.get(
            self.mode, 'editor-help-select')
        return f"{self.translate(dict(SCREENS)[self.name])} · {self.translate(key).replace('{step}', self.step_text())}"

    def help_bar(self):
        '''
        The keys of the moment, in a thin band at the bottom (the title of the menu stays
        visible at the top), and the button Menu (adding, saving, leaving : also Back)
        '''
        screen = self.screen
        height = max(24, int(self.size[1] / 28))
        band = pygame.Surface((self.size[0], height), pygame.SRCALPHA)
        band.fill((0, 0, 0, 190))
        screen.screen.blit(band, (0, self.size[1] - height))
        font = screen.font(screen.defaultfontpath, int(height * 0.7))
        self.menu_rect = pygame.Rect(self.size[0] - int(self.size[0] / 9), self.size[1] - height + 2,
                                     int(self.size[0] / 9) - 4, height - 4)
        text = font.render(self.help_text(), True, (255, 255, 255))
        room = self.menu_rect.x - 16
        if text.get_width() > room:
            text = pygame.transform.smoothscale(text, (room, text.get_height()))
        screen.screen.blit(text, (8, self.size[1] - height + (height - text.get_height()) // 2))
        cshapes.rect(screen.screen, MOVING, self.menu_rect, border_radius=height // 3)
        label = font.render(self.translate('editor-menu-button'), True, (0, 0, 0))
        screen.screen.blit(label, label.get_rect(center=self.menu_rect.center))

    def handle_rects(self, rect):
        '''
        The squares of the handles of a rect (the one moved bigger while it is resized)
        '''
        side = max(12, int(self.size[1] / 50))
        squares = []
        for number, (part_x, part_y) in enumerate(HANDLES):
            bigger = self.mode in ('resize', 'zone') and number == self.handle
            square = pygame.Rect(0, 0, side * 2 if bigger else side, side * 2 if bigger else side)
            square.center = (rect.x + int(rect.width * part_x), rect.y + int(rect.height * part_y))
            squares.append(square)
        return squares

    def draw(self, update=True):
        '''
        The whole screen of the editor : the menu, its buttons at their place (the one chosen
        last, over the others, framed, with its handles), the bar of the keys. update : sent to
        the screen (not when something is drawn over it)
        '''
        screen = self.screen
        started = time.perf_counter()
        painter = screen.menu_painter()
        self.background()
        shortcuts = screen.chosen_shortcuts(cmenustyle.merge(
            {'show': screen.colorset.get('main-sub-menu-shortcuts') is not None, 'format': '{key}',
             'position': 'top_left' if self.menu.get('layout') == 'tiles' else 'left'},
            self.menu.get('shortcuts') or {}))
        for index in sorted(range(1, len(self.items) + 1), key=lambda number: (number == self.selected and
                                                                                    not self.items[number - 1]['button'].get('wheel'))):
            item = self.items[index - 1]
            button = item['button']
            if button.get('wheel'):
                self.draw_wheel(item)
                continue
            if button.get('version'):
                # The version, as the menu shows it, filling its box
                screen.draw_version(item['rect'], self.version_shown or True)
                continue
            if button.get('info'):
                # An information of the band at the top, in its box
                screen.draw_info_item(button['info'], item['rect'])
                continue
            if button.get('title'):
                # The band of the title : untouched, as the screen shows it ; else as it will be saved
                look = None if self.title_untouched(item) else                     self.saved_title_look(self.title_look() if self.title_shown else {})
                screen.draw_menu_title(self.name, item['rect'], self.title_text(button), look=look)
                continue
            if button.get('action') == 'online_players':
                # The panel of the players online as it will be shown, at its size
                screen.online_players_panel(item['rect'], index == self.selected)
                continue
            if item.get('head'):
                # A tab at the top : as the page shows it
                self.draw_head(item, index == self.selected)
                continue
            if item.get('footer'):
                # A button at the bottom : as the menu shows it
                state = getattr(self, 'forced_state', None) if index == self.selected else None
                screen.draw_menu_footer(self.menu, button, index == self.selected, rect=item['rect'], state=state)
                continue
            shown = screen.favorite_button(button) if self.name == 'main' else button
            style = screen.button_style(self.menu, shown)
            state = 'selected' if index == self.selected else ('disabled' if shown.get('unavailable') else 'normal')
            if index == self.selected and getattr(self, 'forced_state', None):
                # Its colour being chosen : drawn in this state
                state = self.forced_state
            text = '' if screen.logo_alone(self.menu, shown) else screen.lang.translate(screen.button_text(shown))
            painter.draw_button(screen.screen, item['rect'], style, text, screen.button_icon(shown), state, self.units,
                                shortcut=screen.button_label(shown, self.menu) if shortcuts.get('show') else None,
                                shortcuts=shortcuts)
        if self.mode == 'zone':
            # The zone where the buttons will be arranged, over them, with its handles
            veil = pygame.Surface(self.zone.size, pygame.SRCALPHA)
            veil.fill(ZONE)
            screen.screen.blit(veil, self.zone.topleft)
            pygame.draw.rect(screen.screen, MOVING, self.zone, 4)
            self.draw_handles(self.zone)
        elif 1 <= self.selected <= len(self.items):
            rect = self.items[self.selected - 1]['rect']
            if self.items[self.selected - 1].get('head'):
                rect = screen.tab_head(rect)
            # The button chosen framed : green, gold while it is moved or resized
            color = screen.colorset['menu-ok'] if self.mode == 'select' else MOVING
            pygame.draw.rect(screen.screen, color, rect.inflate(8, 8), 3 if self.mode == 'select' else 5)
            if self.mode != 'move' and not self.items[self.selected - 1].get('head'):
                self.draw_handles(rect)
        self.draw_guides()
        self.help_bar()
        if update:
            screen.update_screen()
        screen.logs.debug(f"Menu editor : drawn in {(time.perf_counter() - started) * 1000:.0f} ms")

    def draw_head(self, item, chosen):
        '''
        A tab at the top with the look being edited (its colour being chosen : in this state), the line
        under the one shown
        '''
        screen = self.screen
        heads = [(screen.button_text(other['button']), screen.tab_head(other['rect'])) for other in self.items if other.get('head')]
        rect = screen.tab_head(item['rect'])
        state = getattr(self, 'forced_state', None) if chosen else None
        screen.draw_tab(rect, chosen if state is None else state == 'selected', screen.button_text(item['button']),
                        screen.tabs_divider(heads), look=self.tabs_look)
        if item['button']['tab'] == self.tab:
            pygame.draw.rect(screen.screen, screen.tab_line_color(self.tabs_look), screen.tab_underline(rect))

    def draw_handles(self, rect):
        '''
        The handles of a rect (dragged with the mouse or a finger) ; the one moved by the
        arrows : bigger, gold
        '''
        for number, square in enumerate(self.handle_rects(rect)):
            current = self.mode in ('resize', 'zone') and number == self.handle
            pygame.draw.rect(self.screen.screen, MOVING if current else (255, 255, 255), square)
            pygame.draw.rect(self.screen.screen, (0, 0, 0), square, 2)

    def draw_guides(self):
        '''
        While a button or the zone is moved or resized : the lines its edges and its centre
        are on (those of the other buttons, of the screen), across the screen
        '''
        rect = self.active_rect()
        if not self.snap or rect is None:
            return
        for axis in ('x', 'y'):
            lines = self.lines(axis)
            for value in self.edges(rect, axis):
                if value in lines:
                    start, end = ((value, 0), (value, self.size[1])) if axis == 'x' else ((0, value), (self.size[0], value))
                    pygame.draw.line(self.screen.screen, GUIDE, start, end, 2)

    # ------------------------------------------------------------------ snapping
    def active_rect(self):
        '''
        The rect moved or resized : the zone, or the button chosen ; None if none is
        '''
        if self.mode == 'zone':
            return self.zone
        if (self.mode in ('move', 'resize') or self.dragging) and 1 <= self.selected <= len(self.items):
            return self.items[self.selected - 1]['rect']
        return None

    @staticmethod
    def edges(rect, axis):
        return (rect.left, rect.centerx, rect.right) if axis == 'x' else (rect.top, rect.centery, rect.bottom)

    def lines(self, axis):
        '''
        Lines a button or the zone is caught by along an axis : the edges and the centres of
        the other buttons (all of them for the zone), the edges and the middle of the screen
        '''
        size = self.size[0 if axis == 'x' else 1]
        lines = {0, size // 2, size}
        for index, item in enumerate(self.items, 1):
            if self.mode == 'zone' or index != self.selected:
                lines.update(self.edges(item['rect'], axis))
        return lines

    def caught(self, values, axis):
        '''
        The shift which brings the nearest of these positions on a line, if one is near enough
        (0 : none)
        '''
        if not self.snap:
            return 0
        reach = SNAP * self.size[0 if axis == 'x' else 1]
        shifts = [line - value for line in self.lines(axis) for value in values if abs(line - value) <= reach]
        return min(shifts, key=abs) if shifts else 0

    def on_the_way(self, values, delta, axis):
        '''
        A move by the arrows : stopped on the first line one of these positions meets (the
        next press goes past it : the step of one pixel stays possible)
        '''
        if not self.snap or delta == 0:
            return delta
        shifts = [line - value for line in self.lines(axis) for value in values
                  if 0 < (line - value) * (1 if delta > 0 else -1) < abs(delta)]
        return min(shifts, key=abs) if shifts else delta

    def snapped(self, rect, handle=None):
        '''
        A rect dragged with the mouse or a finger, caught by the lines near it : moved
        (handle None) or the edges of its handle moved
        '''
        if handle is None:
            return self.clamp(rect.move(self.caught(self.edges(rect, 'x'), 'x'), self.caught(self.edges(rect, 'y'), 'y')))
        part_x, part_y = HANDLES[handle]
        delta_x = self.caught([rect.left if part_x == 0 else rect.right], 'x') if part_x in (0, 1) else 0
        delta_y = self.caught([rect.top if part_y == 0 else rect.bottom], 'y') if part_y in (0, 1) else 0
        return self.stretched(rect, handle, delta_x, delta_y)

    def rects(self):
        '''
        Places of the buttons, which can be chosen
        '''
        return {index: tuple(item['rect']) for index, item in enumerate(self.items, 1)}

    # ------------------------------------------------------------------ keys
    def key_in(self, key, direction):
        return key in set(self.menus.keys(direction)) or (direction == 'validate' and key in self.keys['enter']) or \
            (direction == 'back' and key in self.keys['escape'])

    def direction_of(self, key):
        for direction in ('up', 'down', 'left', 'right'):
            if self.key_in(key, direction):
                return direction
        return None

    def listen(self):
        return self.screen.rpi.listen_inputs(['arrows', 'fx', 'alpha', 'math', 'num'],
                                             ['escape', 'PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON', 'single-click',
                                              'enter', 'space'],
                                             events=[(self.screen.wait_event_time, 'EVENT', 'wait')])

    def run(self):
        '''
        The editor until it is saved or given up : True if the menu was saved. A key held down
        repeats while it runs
        '''
        pygame.key.set_repeat(*REPEAT)
        try:
            return self.loop()
        finally:
            pygame.key.set_repeat()
            # Keys repeated while the screen was saved (the keyboard not read : the key seemed
            # held) : 8 Enter in 0.7 s opened again Modifier les écrans and an editor
            pygame.event.clear((pygame.KEYDOWN, pygame.KEYUP))

    def loop(self):
        while True:
            self.draw()
            # While it was drawn (up to 1 s with a new background) the release of a key was not
            # read : pygame went on repeating it, and one press went through several backgrounds
            # or validated what came next. Reading the events here sees the release, and the
            # presses piled up are dropped
            pygame.event.clear(pygame.KEYDOWN)
            key = self.listen()
            if isinstance(key, tuple):
                choice = self.clicked(key)
                if choice is not None:
                    key = choice
                else:
                    continue
            if self.mode == 'move':
                self.moving(key)
                continue
            if self.mode == 'resize':
                self.resizing(key)
                continue
            if self.mode == 'zone':
                if self.zoning(key):
                    self.arrange_menu()
                continue
            direction = self.direction_of(key)
            if direction is not None:
                self.selected = self.screen.move_selection(self.rects(), self.selected, direction)
                continue
            if self.key_in(key, 'back') or key == 'menu':
                # The screen is all the menu's : adding, saving and leaving are behind Back
                choice = self.editor_menu()
                if choice == 'switch':
                    # Another presentation : its editor (include/cparcoursreglages.py)
                    return None
                if choice == 'save' and self.save():
                    return True
                if choice == 'quit' and self.give_up():
                    return False
                if choice == 'add':
                    self.add()
                if choice == 'background':
                    self.choose_backdrop()
                if choice == 'arrange' and self.items:
                    # The zone : first the one of all the buttons, then changed by the user
                    self.zone = self.items[0]['rect'].unionall([item['rect'] for item in self.items[1:]])
                    self.mode, self.handle = 'zone', 0
                continue
            if self.key_in(key, 'validate') and 1 <= self.selected <= len(self.items):
                self.button_actions()

    # ------------------------------------------------------------------ mouse and finger
    def clicked(self, position):
        '''
        A click (or a touch) : the button Menu ('menu') ; a handle of the button chosen or a
        button dragged ; a button chosen ; the button already chosen clicked without moving it :
        its actions ('enter'). None : done here
        '''
        if self.menu_rect.collidepoint(position):
            if self.mode != 'zone':
                self.mode = 'select'
            return 'menu'
        if self.mode == 'zone':
            # The zone : by a handle, or dragged whole
            for number, square in enumerate(self.handle_rects(self.zone)):
                if square.inflate(10, 10).collidepoint(position):
                    self.handle = number
                    self.drag(position, number)
                    return None
            if self.zone.collidepoint(position):
                self.drag(position, None)
            return None
        if (1 <= self.selected <= len(self.items) and self.mode != 'move'
                and not self.items[self.selected - 1].get('head')):
            for number, square in enumerate(self.handle_rects(self.items[self.selected - 1]['rect'])):
                if square.inflate(10, 10).collidepoint(position):
                    self.drag(position, number)
                    return None
        # The button on top first : the chosen one is drawn over the others, then the last ones
        # over those before them
        # (the wheel under all the others)
        order = sorted(range(1, len(self.items) + 1), key=lambda number: (not self.items[number - 1]['button'].get('wheel'),
                                                                         number == self.selected, number), reverse=True)
        index = next((number for number in order if self.items[number - 1]['rect'].collidepoint(position)), None)
        self.screen.logs.debug(f"Menu editor : click at {position}, button {index}")
        if index is None:
            return None
        already = index == self.selected
        self.selected = index
        self.mode = 'select'
        if self.items[index - 1].get('head'):
            return 'enter'
        if not self.drag(position, None) and already:
            return 'enter'
        return None

    def pointer_events(self):
        '''
        Positions of the pointer since the last call, and whether it was released : the mouse,
        or a finger (the clicks SDL makes from the touches are left aside)
        '''
        width, height = self.size
        positions, released = [], False
        events = pygame.event.get((pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP, pygame.FINGERMOTION, pygame.FINGERUP))
        # The finger read here : said to the reading of the inputs (the pointer stays hidden)
        self.screen.finger_seen(events)
        for event in events:
            if event.type in (pygame.FINGERMOTION, pygame.FINGERUP):
                positions.append((int(event.x * width), int(event.y * height)))
                released = released or event.type == pygame.FINGERUP
            elif not getattr(event, 'touch', False):
                positions.append(event.pos)
                released = released or event.type == pygame.MOUSEBUTTONUP
        return positions, released

    def drag(self, start, handle):
        '''
        The button chosen (or the zone) dragged (handle None) or resized by a handle, until the
        mouse button or the finger is released, caught by the lines near it : True if it moved
        '''
        zone = self.mode == 'zone'
        item = None if zone else self.items[self.selected - 1]
        before = pygame.Rect(self.zone if zone else item['rect'])
        touch = getattr(self.screen.rpi, 'last_input_touch', False)
        moved, drawn = False, 0
        self.dragging = True
        try:
            while True:
                positions, released = self.pointer_events()
                if positions:
                    delta_x, delta_y = positions[-1][0] - start[0], positions[-1][1] - start[1]
                    if moved or abs(delta_x) > 3 or abs(delta_y) > 3:
                        moved = True
                        if handle is None:
                            rect = self.snapped(self.clamp(before.move(delta_x, delta_y)))
                        else:
                            rect = self.snapped(self.stretched(before, handle, delta_x, delta_y), handle)
                        if zone:
                            self.zone = rect
                        else:
                            item['rect'] = rect
                            self.changed = True
                if released or (not touch and not pygame.mouse.get_pressed()[0]):
                    break
                if moved and time.perf_counter() - drawn > DRAG_FRAME:
                    self.draw()
                    drawn = time.perf_counter()
                pygame.time.wait(10)
        finally:
            self.dragging = False
        return moved

    # ------------------------------------------------------------------ actions
    def editor_menu(self):
        '''
        Back in the editor : a button added, the screen saved, or left without saving, the
        buttons arranged in a zone, the snapping on or off (back : the editor again)
        '''
        # The likely choice selected : save after changes, else leave (Add first : two times down
        # left without saving)
        from include import cparcoursreglages    # pylint: disable=import-outside-toplevel
        initial = 'save' if self.changed or getattr(self, 'presentation_changed', False) else 'quit'
        while True:
            items = [{'id': 'add', 'action': 'add', 'text': 'editor-add-title', 'shortcut': 'F1'},
                     {'id': 'save', 'action': 'save', 'text': 'editor-save-quit', 'shortcut': 'F2'},
                     {'id': 'quit', 'action': 'quit', 'text': 'editor-quit', 'shortcut': 'F3'},
                     {'id': 'arrange', 'action': 'arrange', 'text': 'editor-arrange', 'shortcut': 'F4'},
                     {'id': 'snap', 'action': 'snap', 'text': 'editor-snap', 'value': self.snap, 'shortcut': 'F5'},
                     {'id': 'background', 'action': 'background', 'shortcut': 'F6', 'text': 'editor-background',
                      'value': self.backdrop_name(self.backdrop)}]
            # Type de jeu as logos : the presentation of the choice of a game (include/cparcoursreglages.py)
            presentation = cparcoursreglages.presentation_item(self)
            if presentation is not None:
                items.append(dict(presentation, shortcut='F7'))
            if self.name in ccarousel.MENUS:
                items.append({'id': 'layout', 'action': 'layout', 'text': 'carousel-layout', 'shortcut': 'F7',
                              'value': f'carousel-{self.layout_choice()}'})
            back = {'id': 'back', 'action': 'back', 'text': 'editor-continue', 'footer': 'left', 'shortcut': 'escape'}
            title = f"{self.translate('editor-title')} : {self.translate(dict(SCREENS)[self.name])}"
            choice = self.screen.run_menu('editor_menu', items + [back], items + [back], title=title,
                                          initial=initial).get('id')
            if choice == 'layout':
                self.choose_layout()
                initial = choice
                continue
            if choice == 'presentation':
                if cparcoursreglages.choose_presentation(self) == 'switch':
                    return 'switch'
                initial = choice
                continue
            if choice != 'snap':
                return choice
            self.snap = not self.snap
            initial = 'snap'

    # ------------------------------------------------------------------ background
    def backdrop_name(self, block):
        return background_text(self.screen, block)

    def image_file(self, path):
        '''
        The file of an image written in the menus (from the theme, ~/.raspydarts or the game)
        '''
        return self.screen.menu_painter().image_path(path) if path else None

    def choose_image(self, title, current, extra, kind):
        '''
        An image chosen in the explorer : its path as the menus write it (copied in
        ~/.raspydarts/images/<kind> if it is elsewhere), or the id of an extra choice ; None :
        nothing chosen
        '''
        chosen = cexplorer.explore(self.screen, title, self.image_file(current), extra)
        if chosen is None or chosen in [choice[0] for choice in extra]:
            return chosen
        return cexplorer.portable(self.screen, chosen, kind)

    def choose_backdrop(self):
        '''
        The background of the menu : the one of the theme, or an image chosen in the explorer
        (shown at once under the buttons ; saved with the screen)
        '''
        under = self.screen.screen.copy()
        block = choose_background(self.screen, self.keys, self.backdrop, self.translate('editor-background'))
        if block is False:
            return
        # (the list before taken off the screen : the next one is not drawn over it)
        self.screen.screen.blit(under, (0, 0))
        # For this screen, or for all the screens of the menus (the defaults of the menus of the theme)
        where = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16,
                                     [['this', self.translate('editor-background-this')],
                                      ['all', self.translate('editor-background-all')]], navigate='this')
        if where in (None, False, 'escape'):
            return
        if where == 'all':
            # The other screens with a background of their own : said first, they take this one
            menus = self.screen.menus().data.get('menus') or {}
            own = [self.translate(text) for name, text in SCREENS if name != self.name
                   and isinstance(menus.get(name), dict) and menus[name].get('background') is not None]
            if own and not self.screen.ask_yes_no(self.translate('screens-background-replace')
                                                  .replace('{screens}', ', '.join(own))):
                return
        self.backdrop_all = where == 'all'
        if block != self.backdrop or self.backdrop_all:
            self.backdrop = block
            self.changed = True

    def give_up(self):
        '''
        Leaving without saving : asked if something changed
        '''
        changed = self.changed or getattr(self, 'presentation_changed', False)
        return not changed or self.screen.ask_yes_no(self.translate('editor-discard'))

    def shortcut_text(self, button):
        keys = cmenus.as_list(button.get('shortcut'))
        if not keys or str(keys[0]).lower() == 'none':
            return self.translate('editor-shortcut-none')
        # The keys which are words : their name (Échap, Entrée, Espace)
        key = str(keys[0])
        return self.translate(f'editor-key-{key}') if key in ('escape', 'enter', 'space') else key

    def button_actions(self):
        '''
        The element chosen : moved, resized or deleted ; a button : its name, its shortcut, its
        shape, the image of its shortcut (its icon) and those of its states changed too. In two
        columns
        '''
        item = self.items[self.selected - 1]
        if item.get('head'):
            # A tab : shown ; the one shown already : the look of the tabs
            if item['button']['tab'] != self.tab:
                self.show_tab(item['button']['tab'])
            else:
                self.tabs_actions()
            return
        button = item['button']
        if button.get('wheel'):
            self.wheel_actions(item)
            return
        name = self.button_name(button)
        choice = None
        # The version and the panel of the players online : only placed ; the title : renamed too
        full = not button.get('version') and not button.get('title') and not button.get('info') \
            and button.get('action') != 'online_players'
        while True:
            items = [{'id': 'move', 'action': 'move', 'text': 'editor-move'},
                     {'id': 'resize', 'action': 'resize', 'text': 'editor-resize'}]
            if button.get('title'):
                items.append({'id': 'name', 'action': 'name', 'text': 'editor-title-text', 'value': self.title_text(button)})
            if full:
                items += [{'id': 'name', 'action': 'name', 'text': 'editor-name', 'value': self.button_name(button)},
                          {'id': 'shortcut', 'action': 'shortcut', 'text': 'editor-shortcut',
                           'value': self.shortcut_text(button)},
                          {'id': 'shape', 'action': 'shape', 'text': 'editor-shape', 'value': self.shape_text(button)},
                          {'id': 'shadow', 'action': 'shadow', 'text': 'editor-shadow', 'value': self.shadow_text(button)},
                          {'id': 'icon', 'action': 'icon', 'text': 'editor-icon', 'value': self.icon_text(button)}]
                items += [{'id': state, 'action': state, 'text': f'editor-image-{state}',
                           'value': self.state_image_text(button, state)} for state in STATES
                          # Greyed : only a favorite without its game (Favori N : vide)
                          if state != 'disabled' or str(button.get('action') or '').startswith('favorite:')]
                items += [{'id': f'color-{state}', 'action': f'color-{state}', 'text': f'editor-color-{state}',
                           'value': self.color_text(button, state)} for state in COLOR_STATES]
            if self.carousel is not None and self.can_turn(item):
                items.append({'id': 'turn', 'action': 'turn', 'text': 'carousel-in', 'value': False})
            if button.get('action') != 'back':
                # (Retour : always there)
                items.append({'id': 'delete', 'action': 'delete', 'text': 'editor-delete'})
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back],
                                          title=name or self.translate('editor-no-name'),
                                          initial=choice, columns=2 if full else None).get('id')
            if choice == 'turn':
                self.turn_button(item)
                return
            if choice == 'shortcut':
                self.shortcut(item)
                continue
            # The look of the button : then for this button only, or for all the buttons of the screen
            look = self.look_of(choice)
            if look is not None:
                before = copy.deepcopy(button)
                if choice == 'shape':
                    self.shape(item)
                elif choice == 'shadow':
                    self.shadow(item)
                elif choice == 'icon':
                    self.choose_icon(button)
                elif choice in STATES:
                    self.choose_state_image(button, choice)
                else:
                    self.choose_color(button, str(choice)[len('color-'):])
                if button != before:
                    self.offer_to_all(item, look)
                continue
            if choice == 'name' and button.get('title'):
                self.rename_title(button)
                continue
            if choice == 'name':
                self.rename(button)
                name = self.button_name(button)
                continue
            if choice in ('move', 'resize'):
                self.mode = choice
                self.handle = 4
            elif choice == 'delete' and self.screen.ask_yes_no(self.delete_question(button, name), default_no=True):
                ident = self.menus.button_id(button)
                if button.get('action') == 'restart':
                    # Redémarrer RaspyDarts : hidden again (its shortcut kept), not removed
                    self.hidden_again.add(ident)
                elif not item.get('new') and not button.get('version') and not button.get('title') and not button.get('info'):
                    self.removed.append(ident)
                del self.items[self.selected - 1]
                self.selected = max(1, min(self.selected, len(self.items)))
                self.changed = True
            return

    def tabs_actions(self):
        '''
        The look of the tabs at the top (the same for all the tabs of all the pages) : their shape, their
        shadow, the image and the colour of each state ; the one of always
        '''
        look = self.tabs_look
        choice = None
        while True:
            items = [{'id': 'shape', 'action': 'shape', 'text': 'editor-shape', 'value': self.shape_text(look)},
                     {'id': 'shadow', 'action': 'shadow', 'text': 'editor-shadow', 'value': self.shadow_text(look)}]
            for state in COLOR_STATES:
                items += [{'id': state, 'action': state, 'text': f'editor-image-{state}',
                           'value': self.state_image_text(look, state)},
                          {'id': f'color-{state}', 'action': f'color-{state}', 'text': f'editor-color-{state}',
                           'value': self.color_text(look, state)}]
            if look:
                items.append({'id': 'usual', 'action': 'usual', 'text': 'editor-tabs-usual'})
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back],
                                          title=self.translate('editor-tabs'),
                                          initial=choice if choice != 'usual' else None).get('id')
            if choice == 'usual':
                look.clear()
                self.changed = True
            elif choice == 'shape':
                self.shape({'button': look})
            elif choice == 'shadow':
                self.shadow({'button': look})
            elif choice in COLOR_STATES:
                self.choose_state_image(look, choice)
            elif str(choice).startswith('color-'):
                self.choose_color(look, str(choice)[len('color-'):])
            else:
                return

    def save_tabs(self, content):
        '''
        The look of the tabs written in the menus of the theme (none : the one of always)
        '''
        if self.tabs_look == self.tabs_before:
            return
        if self.tabs_look:
            content['tabs'] = copy.deepcopy(self.tabs_look)
        else:
            content.pop('tabs', None)

    @staticmethod
    def look_of(choice):
        '''
        What a line of the menu of a button changes in its look : 'shape', 'shadow', 'icon',
        ('image', state), ('color', state) ; None : not its look
        '''
        if choice in ('shape', 'shadow', 'icon'):
            return choice
        if choice in STATES:
            return ('image', choice)
        if str(choice).startswith('color-'):
            return ('color', str(choice)[len('color-'):])
        return None

    def look_items(self, button):
        '''
        The lines of the menu of a button which change its name and its look (the editors of the screens of the
        choice of a game) ; chosen : change_look
        '''
        items = [{'id': 'name', 'action': 'name', 'text': 'editor-name', 'value': self.button_name(button)},
                 {'id': 'shape', 'action': 'shape', 'text': 'editor-shape', 'value': self.shape_text(button)},
                 {'id': 'shadow', 'action': 'shadow', 'text': 'editor-shadow', 'value': self.shadow_text(button)},
                 {'id': 'icon', 'action': 'icon', 'text': 'editor-icon', 'value': self.icon_text(button)}]
        items += [{'id': state, 'action': state, 'text': f'editor-image-{state}',
                   'value': self.state_image_text(button, state)} for state in STATES if state != 'disabled']
        items += [{'id': f'color-{state}', 'action': f'color-{state}', 'text': f'editor-color-{state}',
                   'value': self.color_text(button, state)} for state in COLOR_STATES]
        return items

    def change_look(self, item, choice):
        ''' A line of look_items chosen : done (True), False : not one of them '''
        button = item['button']
        look = self.look_of(choice)
        if look is None and choice != 'name':
            return False
        before = copy.deepcopy(button)
        if choice == 'name':
            self.rename(button)
        elif choice == 'shape':
            self.shape(item)
        elif choice == 'shadow':
            self.shadow(item)
        elif choice == 'icon':
            self.choose_icon(button)
        elif choice in STATES:
            self.choose_state_image(button, choice)
        else:
            self.choose_color(button, str(choice)[len('color-'):])
        if button != before:
            self.changed = True
            if look is not None:
                self.offer_to_all(item, look)
        return True

    @staticmethod
    def editable(item):
        '''
        A button of the screen whose look is changed in the editor, those at the bottom too
        (Retour, Vérifier les mises à jour : drawn as the others once they have a look of their
        own) ; not the version, the title, the informations of the band, the panel of the players
        online
        '''
        button = item['button']
        return not button.get('version') and not button.get('title')             and not button.get('info') and button.get('action') != 'online_players'

    def offer_to_all(self, item, look):
        '''
        A look just changed on a button : for this button only, or the same on all the buttons of
        the screen (each of them gets it, what they have of their own for it replaced)
        '''
        others = [other for other in self.all_items() if other is not item and self.editable(other)]
        if not others:
            return
        # (the list or the explorer before taken off the screen : the question over the editor)
        self.draw(update=False)
        where = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16,
                                     [['this', self.translate('editor-apply-this')],
                                      ['all', self.translate('editor-apply-all')]], navigate='this')
        if where != 'all':
            return
        for other in others:
            self.copy_look(item['button'], other['button'], look)
        self.changed = True

    def copy_look(self, source, target, look):
        '''
        A look of a button given to another : its shape, its shadow, the image of its shortcut, the
        image or the colour of a state (the rest of the background of the other kept)
        '''
        if look in ('shape', 'shadow', 'icon'):
            if look in source:
                target[look] = copy.deepcopy(source[look])
            else:
                target.pop(look, None)
            return
        kind, state = look
        keys = ('image', 'fit') if kind == 'image' else ('color',)
        given = self.state_block(source, state)
        block = dict(self.state_block(target, state))
        for key in keys:
            if key in given:
                block[key] = copy.deepcopy(given[key])
            else:
                block.pop(key, None)
        if kind == 'color' and state == 'normal':
            # A colour written as color: on the button gives way to the one of its background
            target.pop('color', None)
        self.set_block(target, state, block)

    def delete_question(self, button, name):
        '''
        The question before deleting an element, as what it is : a button, or something shown (an
        information of the band at the top, the version, the band of the title, the panel of the
        players online)
        '''
        shown = button.get('version') or button.get('info') or button.get('title')             or button.get('action') == 'online_players'
        key = 'editor-delete-shown' if shown else 'editor-delete-button'
        return self.translate(key).replace('{name}', name or self.translate('editor-no-name'))

    def rename_title(self, button):
        '''
        The text of the title, typed : in the language of the borne (the others keep theirs) ;
        the same in every language : written once
        '''
        screen = self.screen
        before = self.title_text(button)
        typed = screen.input_value_item('string', before, 1, 60, text='editor-title-text')
        if typed in ('escape', False, None) or str(typed) == before:
            return
        typed = str(typed).strip()
        if not typed:
            return
        language = str(screen.config.get_value('SectionGlobals', 'locale', False) or 'en')[:2]
        text = button.get('text')
        # The other languages : the text they had (a key of translation stays one : translated
        # in each language)
        names = dict(text) if isinstance(text, dict) else {code: str(text or '') for code in screen.LANGUAGES}
        names[language] = typed
        button['text'] = typed if all(value == typed for value in names.values()) else names
        self.changed = True

    def title_untouched(self, item):
        '''
        The title as the files have it : neither moved, resized, renamed nor added again
        '''
        return (self.title_shown and not item.get('new') and item['rect'] == getattr(self, 'title_rect', None)
                and item['button'].get('text') == self.title_text_value(self.title_value))

    def saved_title_look(self, look):
        '''
        The look written for a title moved, resized or renamed : the one it had, else the look
        of the header of always (band of the colour of the theme, text as high as the band)
        '''
        if look:
            return dict(look)
        saved = {'size': 'auto'}
        if self.screen.colorset.get('menu-header') is not None:
            # With the transparency of the header of always (new_blit_rect2 : alpha of the screen)
            saved['background'] = {'color': 'menu-header',
                                   'opacity': round(int(getattr(self.screen, 'alpha', 255)) / 255, 3)}
        return saved

    def rename(self, button):
        '''
        The name of a button : typed, its name of origin, the name of another button of the
        menus, a translation found by a word (translated in every language), or none
        '''
        screen = self.screen
        translate = self.translate
        before = self.button_name(button)
        choices = [['type', translate('editor-name-type')], ['labels', translate('editor-name-labels')],
                   ['search', translate('editor-name-search')], ['none', translate('editor-name-none')]]
        origin = self.origin_text(button)
        if origin and translate(origin) != before:
            choices.insert(1, ['origin', f"{translate('editor-name-origin')} : {translate(origin)}"])
        how = screen.dropdown(screen.res['x'] * 5 / 16, 3 * screen.res_y_16, choices, navigate='type',
                              width=6 * screen.res_x_16)
        if how in ('escape', None, False):
            return
        if how == 'none':
            self.write_name(button, '')
            return
        if how == 'origin':
            self.write_key(button, origin)
            return
        if how in ('labels', 'search'):
            keys = self.menu_texts() if how == 'labels' else self.found_texts()
            if not keys:
                if how == 'search':
                    screen.message([translate('editor-name-nothing')], 2000, None, 'middle', 'big')
                return
            key = screen.dropdown(screen.res['x'] * 4 / 16, 2 * screen.res_y_16, [[key, translate(key)] for key in keys],
                                  width=8 * screen.res_x_16)
            if key not in ('escape', None, False):
                self.write_key(button, key)
            return
        typed = screen.input_value_item('string', before, 0, 40, text='editor-name')
        if typed in ('escape', False, None) or str(typed) == before:
            return
        self.write_name(button, str(typed).strip())

    def origin_text(self, button):
        '''
        The text the game gives to this button (menus/defaults.yaml), None : none
        '''
        ident = self.menus.button_id(button)
        return next((text for found, text in self.default_texts() if found == ident), None)

    def default_texts(self):
        '''
        The buttons of the menus of the game (menus/defaults.yaml) : (their name, their text)
        '''
        if getattr(self, 'defaults_texts', None) is None:
            found = []
            try:
                with open(cmenus.DEFAULTS_FILE, encoding='utf-8') as source:
                    data = yaml.load(source, Loader=cmenus.LOADER) if yaml is not None else {}
            except (OSError, ValueError) as error:
                self.screen.logs.warning(f"Menu editor : {error}")
                data = {}

            def walk(value):
                if isinstance(value, dict):
                    text = value.get('text')
                    if (value.get('id') or value.get('action')) and isinstance(text, str) and text:
                        found.append((str(value.get('id') or value.get('action')), text))
                    for item in value.values():
                        walk(item)
                elif isinstance(value, list):
                    for item in value:
                        walk(item)
            walk(data)
            self.defaults_texts = found
        return self.defaults_texts

    def menu_texts(self):
        '''
        The texts of the buttons of the menus of the game (translated), in the order of the alphabet
        '''
        keys = {text for _ident, text in self.default_texts() if self.translate(text) != text}
        return sorted(keys, key=lambda key: self.translate(key).lower())

    def found_texts(self):
        '''
        A word typed : the translations which have it (in the language of the borne, short ones,
        the shortest first)
        '''
        word = self.screen.input_value_item('string', '', 1, 30, text='editor-name-search')
        if word in ('escape', False, None) or not str(word).strip():
            return []
        wanted = plain(str(word).strip())
        catalog = getattr(getattr(self.screen.lang, 'translator', None), '_catalog', {}) or {}
        found = {}
        for key, value in catalog.items():
            if not isinstance(key, str) or not key or not isinstance(value, str):
                continue
            if len(value) > 40 or '{' in value or '%' in value or '\n' in value:
                continue
            if wanted in plain(value) or wanted in plain(key):
                # The same text under several keys : once
                found.setdefault(value, key)
        return sorted(found.values(), key=lambda key: (len(catalog[key]), catalog[key].lower()))[:60]

    def write_key(self, button, key):
        '''
        A key of translation as the name : translated in every language
        '''
        self.write_name(button, key, every=True)

    def write_name(self, button, typed, every=False):
        '''
        A name written : in the language of the borne (the others keep theirs), in every language
        (every, or none at all)
        '''
        screen = self.screen
        language = str(screen.config.get_value('SectionGlobals', 'locale', False) or 'en')[:2]
        text = button.get('text', self.menus.button_id(button))
        look = None
        if isinstance(text, dict) and not set(text) <= screen.LANGUAGES:
            # The look of the text (size, font...) : its text in 'text'
            look, text = text, text.get('text', self.menus.button_id(button))
        if isinstance(text, dict):
            names = dict(text)
        else:
            # The other languages : the name they had (a key of translation, translated)
            names = {code: text for code in screen.LANGUAGES}
        names[language] = typed
        default = {code: value for code, value in names.items() if code != language}
        if every:
            names = typed
        elif not typed:
            # No name : none in any language (only its icon, or nothing)
            names = ''
        elif all(value == names.get(language) for value in default.values()):
            # Every language has this name : written once
            names = typed
        if look is not None:
            look = dict(look)
            look['text'] = names
            button['text'] = look
        else:
            button['text'] = names
        self.changed = True

    def default_icon(self, button):
        '''
        The icon a button has without one of its own (the logo of its game, of the game of its
        favorite...), None : none
        '''
        bare = {key: value for key, value in button.items() if key not in ('icon',) + RUNTIME_KEYS}
        return self.screen.button_icon(self.screen.favorite_button(bare))

    def icon_text(self, button):
        icon = button.get('icon')
        path = icon.get('image') if isinstance(icon, dict) else icon
        if isinstance(path, str):
            # Its own ('' : none at all)
            return os.path.basename(path) if path else self.translate('editor-image-none')
        return self.translate('editor-image-default' if self.default_icon(button) else 'editor-image-none')

    @staticmethod
    def state_block(button, state):
        '''
        The background of a state of a button (normal : its own), as a block
        '''
        holder = button if state == 'normal' else button.get(state)
        block = holder.get('background') if isinstance(holder, dict) else None
        if isinstance(block, str):
            block = {'image': block} if '/' in block or block.lower().endswith(cexplorer.IMAGES) else {'color': block}
        return block if isinstance(block, dict) else {}

    def style_image(self, button, state):
        '''
        The image the style of the button gives to this state (the states take the one of the
        normal state when they have none), None : none
        '''
        if button is getattr(self, 'tabs_look', None):
            # The tabs at the top : no style of the menus ; the one chosen takes the image of the others
            return (self.state_block(button, 'normal').get('image') or None) if state != 'normal' else None
        own = ('background', 'selected', 'disabled', 'pressed', 'color')
        style = self.screen.button_style(self.menu, {key: value for key, value in button.items() if key not in own})
        blocks = [style.get('background')] + ([(style.get(state) or {}).get('background')] if state != 'normal' else [])
        image = None
        for block in blocks:
            if isinstance(block, str) and ('/' in block or block.lower().endswith(cexplorer.IMAGES)):
                image = block
            elif isinstance(block, dict) and 'image' in block:
                image = block.get('image')
        return image or None

    def state_image_text(self, button, state):
        block = self.state_block(button, state)
        if 'image' in block:
            # Its own ('' or none : none at all)
            return os.path.basename(str(block['image'])) if block['image'] else self.translate('editor-image-none')
        return self.translate('editor-image-style' if self.style_image(button, state) else 'editor-image-none')

    def choose_icon(self, button):
        '''
        The image of the shortcut of a button (its icon) : chosen in the explorer, none, or the
        one it has by default (if it has one)
        '''
        icon = button.get('icon')
        current = icon.get('image') if isinstance(icon, dict) else icon
        extra = [('none', self.translate('editor-image-none'))]
        if self.default_icon(button):
            extra.insert(0, ('default', self.translate('editor-image-default'), self.image_file(self.default_icon(button))))
        chosen = self.choose_image(self.translate('editor-icon'), current or None, extra, 'buttons')
        if chosen is None:
            return
        if chosen == 'default':
            if isinstance(icon, dict):
                icon.pop('image', None)
            else:
                button.pop('icon', None)
        else:
            path = '' if chosen == 'none' else chosen
            if isinstance(icon, dict):
                icon['image'] = path
            elif path or self.default_icon(button):
                button['icon'] = path
            else:
                button.pop('icon', None)
        self.changed = True

    def choose_state_image(self, button, state):
        '''
        The image of a state of a button (normal, selected, disabled) : chosen in the explorer
        (it fills the button), none, or the one of its style (if it gives one)
        '''
        block = dict(self.state_block(button, state))
        style = self.style_image(button, state)
        extra = [('none', self.translate('editor-image-none'))]
        if style:
            extra.insert(0, ('style', self.translate('editor-image-style'), self.image_file(style)))
        chosen = self.choose_image(self.translate(f'editor-image-{state}'), block.get('image') or None, extra, 'buttons')
        if chosen is None:
            return
        if chosen == 'style' or (chosen == 'none' and not style):
            block.pop('image', None)
            block.pop('fit', None)
        elif chosen == 'none':
            # The image of the style hidden
            block['image'] = ''
            block.pop('fit', None)
        else:
            block['image'] = chosen
            block.setdefault('fit', 'stretch')
        self.set_block(button, state, block)
        self.changed = True

    @staticmethod
    def set_block(button, state, block):
        '''
        The background of a state of a button written (none : the one of its style)
        '''
        holder = button if state == 'normal' else dict(button.get(state) or {})
        if block:
            holder['background'] = block
        else:
            holder.pop('background', None)
        if state != 'normal':
            if holder:
                button[state] = holder
            else:
                button.pop(state, None)

    def color_text(self, button, state):
        '''
        The colour of a state of a button : its own (#RRGGBB), Transparente, or the one of its style
        '''
        color = self.state_block(button, state).get('color')
        if color is None:
            return self.translate('editor-image-style')
        if str(color).strip().lower() == 'transparent':
            return self.translate('editor-color-transparent')
        rgb = self.screen.menu_painter().color(color, None)
        return '#{:02X}{:02X}{:02X}'.format(*rgb[:3]) if rgb else str(color)

    def choose_color(self, button, state):
        '''
        The colour of a state of a button (normal, selected) : in the palette of Personnaliser le
        thème (gone through with the wheel of a knob too), Transparente (its image or its text
        alone), Celle du style ; the button drawn with the colour gone to, the palette beside it
        '''
        from include import cthemeeditor    # pylint: disable=import-outside-toplevel
        screen = self.screen
        original = copy.deepcopy(button)
        block = dict(self.state_block(button, state))
        color = block.get('color')
        if color is None:
            current = 'style'
        elif str(color).strip().lower() == 'transparent':
            current = 'transparent'
        else:
            current = screen.menu_painter().color(color, None)

        def apply(value):
            changed = dict(block)
            if value == 'style':
                changed.pop('color', None)
            elif value == 'transparent':
                changed['color'] = 'transparent'
            else:
                changed['color'] = '#{:02X}{:02X}{:02X}'.format(*value[:3])
            self.set_block(button, state, changed)

        def restore():
            button.clear()
            button.update(copy.deepcopy(original))

        def hover(value):
            if value in ('fine', 'back'):
                restore()
            else:
                apply(value)

        def label(name):
            return self.translate({'fine': 'theme-fine', 'back': 'theme-back', 'style': 'editor-image-style'}.get(
                name, f'editor-color-{name}'))
        # The palette on the side where the button is not ; the button drawn in this state
        width, height = screen.screen.get_size()
        rect = self.items[self.selected - 1]['rect']
        left = width * 7.5 / 16 if rect.centerx < width / 2 else width * 0.5 / 16
        panel = pygame.Rect(int(left), int(height * 2.2 / 16), int(width * 8 / 16), int(height * 11 / 16))
        if button is getattr(self, 'tabs_look', None):
            # Under the tabs, all of them seen
            panel.top = max(panel.top, max(item['rect'].y + screen.tab_height() for item in self.items if item.get('head')) + height // 60)
        self.forced_state = state
        try:
            chosen = cthemeeditor.pick_color(screen, self.keys, self.translate(f'editor-color-{state}'), current,
                                             ('fine', 'transparent', 'style'), label, panel=panel, hover=hover,
                                             redraw=lambda: self.draw(update=False))
        finally:
            self.forced_state = None
        restore()
        if chosen == 'back':
            return
        apply(chosen)
        if button != original:
            self.changed = True

    @staticmethod
    def shape_text(button):
        '''
        The shape of a button : its own, or the one of its style
        '''
        return f"editor-shape-{button['shape']}" if button.get('shape') in SHAPES else 'editor-shape-style'

    def shape(self, item):
        '''
        The shape of a button : rectangle, rounded corners, round ends (a square button : a
        circle), or the one of its style (the others of the screen)
        '''
        button = item['button']
        values = [('style', 'editor-shape-style')] + [(shape, f'editor-shape-{shape}') for shape in SHAPES]
        current = button.get('shape') if button.get('shape') in SHAPES else 'style'
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16, values, navigate=current)
        if chosen in ('escape', current):
            return
        if chosen == 'style':
            button.pop('shape', None)
        else:
            button['shape'] = chosen
        self.changed = True

    @staticmethod
    def shadow_text(button):
        '''
        The shadow of a button : its own (with, without), or the one of its style
        '''
        if 'shadow' not in button:
            return 'editor-shape-style'
        return 'editor-shadow-yes' if button['shadow'] else 'editor-shadow-no'

    def shadow(self, item):
        '''
        The shadow of a button (shadow: true / false on the button, as the configurator of the
        site writes it), or the one of its style (the others of the screen)
        '''
        button = item['button']
        values = [('style', 'editor-shape-style'), ('yes', 'editor-shadow-yes'), ('no', 'editor-shadow-no')]
        current = 'style' if 'shadow' not in button else ('yes' if button['shadow'] else 'no')
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16, values, navigate=current)
        if chosen in ('escape', current):
            return
        if chosen == 'style':
            button.pop('shadow', None)
        else:
            button['shadow'] = chosen == 'yes'
        self.changed = True

    def shortcut(self, item):
        '''
        The shortcut of a button : changed (the key pressed ; taken from another button of
        the screen if wanted) or removed
        '''
        button = item['button']
        has = self.shortcut_text(button) != self.translate('editor-shortcut-none')
        items = [{'id': 'change', 'action': 'change', 'text': 'editor-shortcut-change', 'shortcut': 'F1'}]
        if has:
            items.append({'id': 'remove', 'action': 'remove', 'text': 'editor-shortcut-remove', 'shortcut': 'F2'})
        back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
        title = f"{self.button_name(button)} · {self.translate('editor-shortcut')} : {self.shortcut_text(button)}"
        choice = self.screen.run_menu('editor_button', items + [back], items + [back], title=title).get('id')
        if choice == 'remove':
            # Written empty : a button without the key shortcut takes the one of the game again
            # (cmenus.Menus.inherit_shortcuts)
            button['shortcut'] = []
            self.changed = True
            return
        if choice != 'change':
            return
        self.screen.display_background()
        self.screen.menu_header(self.button_name(button), self.translate('editor-shortcut-press'))
        self.screen.update_screen()
        while True:
            key = self.listen()
            if self.key_in(key, 'back'):
                return
            key = str(key)
            if SHORTCUT_KEYS.match(key):
                break
        # Another button of the screen with this key : it loses it if wanted
        for other in self.items:
            if other is not item and key in [str(value) for value in cmenus.as_list(other['button'].get('shortcut'))]:
                question = self.translate('editor-shortcut-taken').replace('{key}', key).replace(
                    '{button}', self.button_name(other['button']))
                if not self.screen.ask_yes_no(question):
                    return
                other['button']['shortcut'] = []
        button['shortcut'] = key
        self.changed = True

    def clamp(self, rect):
        '''
        A rect kept on the screen
        '''
        rect = pygame.Rect(rect)
        rect.width = min(rect.width, self.size[0])
        rect.height = min(rect.height, self.size[1])
        rect.x = max(0, min(rect.x, self.size[0] - rect.width))
        rect.y = max(0, min(rect.y, self.size[1] - rect.height))
        return rect

    def stretched(self, rect, handle, delta_x, delta_y):
        '''
        A rect whose handle moved : the edges it is on, kept on the screen and not too small
        '''
        part_x, part_y = HANDLES[handle]
        smallest_x, smallest_y = int(SMALLEST * self.size[0]), int(SMALLEST * self.size[1])
        left, top, right, bottom = rect.left, rect.top, rect.right, rect.bottom
        if part_x == 0:
            left = max(0, min(left + delta_x, right - smallest_x))
        elif part_x == 1:
            right = min(self.size[0], max(right + delta_x, left + smallest_x))
        if part_y == 0:
            top = max(0, min(top + delta_y, bottom - smallest_y))
        elif part_y == 1:
            bottom = min(self.size[1], max(bottom + delta_y, top + smallest_y))
        return pygame.Rect(left, top, right - left, bottom - top)

    def stepped(self, key):
        '''
        + and - : the step (one pixel to 5 % of the screen). True if the key was one of them
        '''
        if key in self.keys['plus']:
            self.step = min(len(STEPS) - 1, self.step + 1)
        elif key in self.keys['minus']:
            self.step = max(0, self.step - 1)
        else:
            return False
        return True

    def moving(self, key):
        '''
        Move of the button chosen : arrows (by the step), + and - (the step), validate or
        back (done)
        '''
        item = self.items[self.selected - 1]
        direction = self.direction_of(key)
        if direction is not None:
            step_x, step_y = self.step_pixels('x'), self.step_pixels('y')
            move_x, move_y = {'up': (0, -step_y), 'down': (0, step_y), 'left': (-step_x, 0), 'right': (step_x, 0)}[direction]
            rect = item['rect']
            item['rect'] = self.clamp(rect.move(self.on_the_way(self.edges(rect, 'x'), move_x, 'x'),
                                                self.on_the_way(self.edges(rect, 'y'), move_y, 'y')))
            self.changed = True
        elif self.stepped(key):
            pass
        elif self.key_in(key, 'validate') or self.key_in(key, 'back'):
            self.mode = 'select'

    def resizing(self, key):
        '''
        Resize of the button chosen by one of its handles : arrows (the handle, by the step),
        + and - (the step), validate (the next handle), back (done)
        '''
        item = self.items[self.selected - 1]
        direction = self.direction_of(key)
        if direction is not None:
            item['rect'] = self.handle_moved(item['rect'], direction)
            self.changed = True
        elif self.stepped(key):
            pass
        elif self.key_in(key, 'validate'):
            self.handle = (self.handle + 1) % len(HANDLES)
        elif self.key_in(key, 'back'):
            self.mode = 'select'

    def handle_moved(self, rect, direction):
        '''
        A rect whose handle is moved by an arrow (by the step, stopped on the lines met)
        '''
        part_x, part_y = HANDLES[self.handle]
        delta_x = {'left': -1, 'right': 1}.get(direction, 0) * self.step_pixels('x')
        delta_y = {'up': -1, 'down': 1}.get(direction, 0) * self.step_pixels('y')
        if part_x in (0, 1):
            delta_x = self.on_the_way([rect.left if part_x == 0 else rect.right], delta_x, 'x')
        if part_y in (0, 1):
            delta_y = self.on_the_way([rect.top if part_y == 0 else rect.bottom], delta_y, 'y')
        return self.stretched(rect, self.handle, delta_x, delta_y)

    # ------------------------------------------------------------------ arranging
    def zoning(self, key):
        '''
        The zone of the buttons to arrange : arrows (its handle, by the step), + and - (the
        step), validate (the next handle). True : done (back, or the button Menu)
        '''
        direction = self.direction_of(key)
        if direction is not None:
            self.zone = self.handle_moved(self.zone, direction)
        elif self.stepped(key):
            pass
        elif self.key_in(key, 'validate'):
            self.handle = (self.handle + 1) % len(HANDLES)
        elif self.key_in(key, 'back') or key == 'menu':
            return True
        return False

    @staticmethod
    def reading_order(items):
        '''
        Buttons in the order they are read (rows from the top, each from the left), and the
        most buttons in a row
        '''
        rows = []
        for item in sorted(items, key=lambda item: item['rect'].centery):
            first = rows[-1][0]['rect'] if rows else None
            if first is not None and item['rect'].centery - first.centery < first.height / 2:
                rows[-1].append(item)
            else:
                rows.append([item])
        ordered = [item for row in rows for item in sorted(row, key=lambda item: item['rect'].centerx)]
        return ordered, max((len(row) for row in rows), default=1)

    def arranged_items(self):
        '''
        The buttons to arrange : all of them, or those whose centre is in the zone
        '''
        # The version, the title and the wheel of a carousel stay where they are
        items = [item for item in self.items if not item['button'].get('version') and not item['button'].get('title') and not item['button'].get('wheel')
                 and not item.get('footer') and not item.get('head') and not item.get('shared')]
        if not self.arrangement['inside']:
            return items
        return [item for item in items if self.zone.collidepoint(item['rect'].center)]

    def arrange_menu(self):
        '''
        The buttons arranged in the zone : columns, rows, the space between them, which
        buttons ; the zone changed again ; back : the editor, nothing arranged
        '''
        translate = self.translate
        settings = self.arrangement
        initial = 'apply'
        choose = lambda values, current: self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16,
                                                              values, navigate=current)
        while True:
            chosen, widest = self.reading_order(self.arranged_items())
            count = max(1, len(chosen))
            if not settings['columns']:
                settings['columns'] = min(MOST_CELLS, widest)
            if not settings['rows']:
                settings['rows'] = min(MOST_CELLS, -(-count // settings['columns']))
            values = [('columns', 'editor-arrange-columns', str(settings['columns'])),
                      ('rows', 'editor-arrange-rows', str(settings['rows'])),
                      ('gap', 'editor-arrange-gap', f"{settings['gap'] * 100:g} %"),
                      ('inside', 'editor-arrange-buttons',
                       f"{translate('editor-arrange-inside' if settings['inside'] else 'editor-arrange-all')} ({len(chosen)})")]
            items = [{'id': ident, 'action': ident, 'text': text, 'value': value, 'shortcut': f'F{number}'}
                     for number, (ident, text, value) in enumerate(values, 1)]
            items += [{'id': 'apply', 'action': 'apply', 'text': 'editor-arrange-apply', 'shortcut': 'F5'},
                      {'id': 'zone', 'action': 'zone', 'text': 'editor-arrange-zone', 'shortcut': 'F6'}]
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_arrange', items + [back], items + [back],
                                          title=translate('editor-arrange'), initial=initial).get('id')
            initial = choice
            numbers = [(str(number), str(number)) for number in range(1, MOST_CELLS + 1)]
            if choice in ('columns', 'rows'):
                value = choose(numbers, str(settings[choice]))
                if value != 'escape':
                    settings[choice] = int(value)
                    if choice == 'columns':
                        settings['rows'] = None
            elif choice == 'gap':
                value = choose([(str(gap), f'{gap * 100:g} %') for gap in GAPS], str(settings['gap']))
                if value != 'escape':
                    settings['gap'] = float(value)
            elif choice == 'inside':
                settings['inside'] = not settings['inside']
                settings['columns'] = settings['rows'] = None
            elif choice == 'zone':
                return
            elif choice == 'apply':
                if self.arrange(chosen):
                    self.mode, self.zone = 'select', None
                    return
            else:
                self.mode, self.zone = 'select', None
                return

    def arrange(self, chosen):
        '''
        The buttons put in the cells of the zone, in the order they are read, all of the
        same size : False (said) if they do not fit
        '''
        columns, rows = self.arrangement['columns'], self.arrangement['rows']
        if not chosen:
            self.screen.message([self.translate('editor-arrange-none')], 2500, 'menu-ko', 'middle', 'big')
            return False
        if columns * rows < len(chosen):
            text = self.translate('editor-arrange-too-few').replace('{buttons}', str(len(chosen))).replace(
                '{cells}', str(columns * rows))
            self.screen.message([text], 3000, 'menu-ko', 'middle', 'big')
            return False
        gap_x, gap_y = int(self.arrangement['gap'] * self.size[0]), int(self.arrangement['gap'] * self.size[1])
        width = (self.zone.width - gap_x * (columns - 1)) // columns
        height = (self.zone.height - gap_y * (rows - 1)) // rows
        if width < SMALLEST * self.size[0] or height < SMALLEST * self.size[1]:
            self.screen.message([self.translate('editor-arrange-too-small')], 3000, 'menu-ko', 'middle', 'big')
            return False
        for number, item in enumerate(chosen):
            row, column = divmod(number, columns)
            item['rect'] = pygame.Rect(self.zone.x + column * (width + gap_x), self.zone.y + row * (height + gap_y),
                                       width, height)
        self.changed = True
        return True

    # ------------------------------------------------------------------ adding
    def addable(self):
        '''
        Buttons which can be added : those of the game for this menu which are not shown,
        and for the main menu the favorites, the categories and the games
        '''
        present = {self.menus.button_id(item['button']) for item in self.all_items()}
        choices = []
        defaults = cmenus.Menus(self.screen.logs, None, None).menu(self.name).get('buttons') or []
        for button in defaults:
            ident = self.menus.button_id(button)
            if (ident not in present and not button.get('footer') and button.get('visible', True) is not False
                    and self.on_tab(ident)):
                choices.append((self.button_name(button), self.clean(button)))
        if self.name == 'main':
            actions = {str(item['button'].get('action')) for item in self.items}
            for slot, favorite in self.screen.favorites().numbered():
                if f'favorite:{slot}' not in actions:
                    text = f"{self.translate('favorite')} {slot[3:]} : {favorite['game'].replace('_', ' ')}"
                    choices.append((text, {'id': slot, 'action': f'favorite:{slot}'}))
            # As in the screen of the categories : their logo, their name
            for category, logo in (('classic', 'menu_classic'), ('fun', 'menu_fun'), ('sport', 'menu_sport'),
                                   ('favorites', 'menu_favoris')):
                if f'category:{category}' not in actions:
                    text = f'dmd-game-{category}'
                    choices.append((f"{self.translate('editor-category')} : {self.translate(text)}",
                                    {'id': f'category-{category}', 'action': f'category:{category}',
                                     'text': text, 'logo': logo}))
            choices.append((self.translate('editor-add-game'), 'game'))
            # Redémarrer RaspyDarts : the button of the game hidden on this screen (its shortcut
            # kept), shown once added ; never there in a fresh installation
            if 'restart' not in actions:
                hidden = next((button for button in self.menu.get('buttons') or [] if isinstance(button, dict)
                               and button.get('action') == 'restart'), None)
                restart = self.clean(hidden) if hidden is not None else {'id': 'restart', 'action': 'restart'}
                restart.pop('visible', None)
                restart['text'] = 'restart-raspydarts'
                choices.append((self.translate('restart-raspydarts'), restart))
            # The version, deleted before
            if not any(item['button'].get('version') for item in self.items):
                choices.append((self.translate('editor-version'), {'id': VERSION_ID, 'version': True}))
            # The panel of the players online (include/cscreen.py online_players_panel)
            if 'online_players' not in actions:
                choices.append((self.translate('online-players-panel'),
                                {'id': 'online-players', 'action': 'online_players', 'text': 'online-players-panel'}))
        # The informations of the band at the top, deleted before (or never there)
        present_info = {item['button'].get('info') for item in self.items}
        for info_name in self.screen.INFO_NAMES:
            if info_name not in present_info:
                choices.append((self.translate(f'editor-info-{info_name}'), {'id': f'info-{info_name}', 'info': info_name}))
        # The band of the title, deleted before (or never there) : with the title of always
        if not any(item['button'].get('title') for item in self.items):
            text = cmenus.Menus(self.screen.logs, None, None).menu(self.name).get('title') or 'game-type-menu'
            choices.append((self.translate('editor-title-band'),
                            {'id': TITLE_ID, 'title': True, 'text': self.title_text_value(text)}))
        return choices

    def on_tab(self, ident):
        '''
        A button which can be shown on the tab of the editor (no tabs : all)
        '''
        if self.tabs is None or ident in cmenus.SETTINGS_ALWAYS:
            return True
        named = [name for _, names in cmenus.SETTINGS_TABS for name in names]
        return ident in cmenus.SETTINGS_TABS[self.tab][1] or (self.tab == 0 and ident not in named)

    def choose_game(self):
        '''
        A game chosen by its category then its name (in columns), None : back
        '''
        back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
        categories = [{'id': category, 'action': category, 'text': text, 'shortcut': f'F{number}'}
                      for number, (category, text) in enumerate((('classic', 'Classics'), ('fun', 'Fun'), ('sport', 'Sports')), 1)]
        while True:
            category = self.screen.run_menu('editor_add', categories + [back], categories + [back],
                                            title=self.translate('editor-add-game')).get('id')
            if category == 'back':
                return None
            games = sorted(self.screen.get_games_list(category))
            items = [{'id': f'game{number}', 'action': 'game', 'text': game} for number, game in enumerate(games)]
            choice = self.screen.run_menu('editor_games', items + [back], items + [back],
                                          title=self.translate('editor-add-game')).get('id')
            if choice != 'back':
                return games[int(choice[4:])]

    def add(self):
        '''
        A button added in the middle of the screen, as big as the others (then to be placed)
        '''
        choices = self.addable()
        back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
        items = [{'id': f'add{number}', 'action': 'add', 'text': text} for number, (text, _) in enumerate(choices)]
        for number, item in enumerate(items[:9], 1):
            item['shortcut'] = f'F{number}'
        choice = self.screen.run_menu('editor_add', items + [back], items + [back],
                                      title=self.translate('editor-add-title')).get('id')
        if choice == 'back':
            return
        button = choices[int(choice[3:])][1]
        if button == 'game':
            game = self.choose_game()
            if game is None:
                return
            name = game.replace(' ', '_')
            button = {'id': f'game-{name}', 'action': f'game:{name}', 'text': game}
        # An id not used in this menu
        ident, number = self.menus.button_id(button), 2
        used = {self.menus.button_id(item['button']) for item in self.all_items()}
        while self.menus.button_id(button) in used:
            button['id'] = f"{ident}-{number}"
            number += 1
        # Its shortcut already taken by a button of the screen (the theme moved them : the coin
        # acceptor came with F7, the one of Test de la cible) : none, one can be given after
        # (one without shortcut : nothing to compare, other buttons may have none either)
        if button.get('shortcut') and button.get('shortcut') in {item['button'].get('shortcut') for item in self.all_items()}:
            button = dict(button)
            button['shortcut'] = []
        # (with tabs : as big as the tiles, not as the heads of the tabs)
        like = [item for item in self.all_items() if item.get('tile')] if self.tabs is not None else self.items
        widths = sorted(item['rect'].width for item in like) or [int(self.size[0] / 4)]
        heights = sorted(item['rect'].height for item in like) or [int(self.size[1] / 10)]
        rect = pygame.Rect(0, 0, widths[len(widths) // 2], heights[len(heights) // 2])
        if button.get('version'):
            # The version : the size it has by default
            rect = self.screen.menu_version_rect(True)
        if button.get('info'):
            # An information : the size it has by default
            rect = self.screen.info_rect(button['info'])
        if button.get('title'):
            # The title : back at the top, as the header of always
            rect = pygame.Rect(0, int(self.size[1] / 30), self.size[0], int(self.size[1] / 15))
        else:
            rect.center = (self.size[0] // 2, self.size[1] // 2)
        item = {'button': button, 'rect': rect, 'new': True}
        if self.carousel is not None and self.can_turn(item) and ccarousel.in_wheel(button):
            # A menu shown as a carousel : the new button is one of its cards
            item['unplaced'] = True
            self.cards.append(item)
            self.removed = [one for one in self.removed if one != ident]
            self.hidden_again.discard(ident)
            self.changed = True
            return
        if self.tabs is not None and ident not in cmenus.SETTINGS_ALWAYS and not any(
                button.get(key) for key in ('version', 'info', 'title')):
            item['tile'] = True
        self.items.append(item)
        if ident in self.removed:
            self.removed.remove(ident)
        self.hidden_again.discard(ident)
        self.selected = len(self.items)
        self.changed = True

    # ------------------------------------------------------------------ saving
    def place_of(self, rect):
        '''
        Free placement of a rect, in the units of the file (section 4)
        '''
        reference = self.units.reference
        values = {}
        for key, value, axis in (('x', rect.x, 'x'), ('y', rect.y, 'y'), ('width', rect.width, 'x'), ('height', rect.height, 'y')):
            size = self.size[0] if axis == 'x' else self.size[1]
            if reference is None:
                values[key] = round(value / size, 4)
            else:
                values[key] = int(round(value * (reference[0] if axis == 'x' else reference[1]) / size))
        return values

    def file_path(self):
        theme_dir = getattr(self.screen.file_class, 'theme_dir', None)
        return os.path.join(theme_dir, cmenus.THEME_FILE) if theme_dir else None

    def save(self):
        '''
        The menu written in the menus of the theme : its whole list of buttons (the hidden
        ones and those at the bottom kept), each button shown placed where it is
        '''
        path = self.file_path()
        try:
            if yaml is None or path is None:
                raise RuntimeError('no PyYAML or no theme')
            content = {}
            if os.path.isfile(path):
                with open(path, encoding='utf-8') as file:
                    content = yaml.safe_load(file) or {}
            self.save_tabs(content)
            menus = content.setdefault('menus', {})
            menu = menus.get(self.name) if isinstance(menus.get(self.name), dict) else {}
            menus[self.name] = menu
            placed = {self.menus.button_id(item['button']): item for item in self.all_items()}
            # The informations of the band at the top : in info (their names ; a place once moved)
            infos = [item for item in self.items if item['button'].get('info')]
            for item in infos:
                placed.pop(self.menus.button_id(item['button']), None)
            if infos or self.menu.get('info') is not None:
                entries = []
                for item in infos:
                    if item.get('new') or item.get('placed') or item['rect'] != item.get('start'):
                        entries.append({'name': item['button']['info'], 'place': self.place_of(item['rect'])})
                    else:
                        entries.append(item['button']['info'])
                menu['info'] = entries
            # The version : in show_version (its colour and font kept), not in the buttons
            version = placed.pop(VERSION_ID, None)
            if version is not None:
                look = dict(self.version_shown) if isinstance(self.version_shown, dict) else {}
                look.update(self.place_of(version['rect']))
                menu['show_version'] = look
            elif self.version_shown:
                menu['show_version'] = False
            # The title : untouched, as it was ; moved, resized, renamed or added : with its place
            # (and the look of the header of always if it had none) ; deleted : false
            title = placed.pop(TITLE_ID, None)
            if title is not None:
                if not self.title_untouched(title):
                    look = self.saved_title_look(self.title_look() if self.title_shown else {})
                    look['text'] = title['button'].get('text')
                    look['place'] = self.place_of(title['rect'])
                    menu['title'] = look
            elif self.title_shown:
                menu['title'] = False
            # The wheel : its place, its settings ; its cards keep the place they had as buttons
            wheel = placed.pop(WHEEL_ID, None)
            if wheel is not None:
                place = self.place_of(wheel['rect'])
                menu.update(layout='carousel', carousel=self.carousel, area=place)
            elif ccarousel.wanted(self.name, self.menu):
                menu.update(layout='list')
                menu.pop('area', None)
            buttons = []
            for button in self.menu.get('buttons') or []:
                if not isinstance(button, dict):
                    continue
                ident = self.menus.button_id(button)
                if ident in self.removed:
                    continue
                button = self.clean(button)
                if ident in self.hidden_again and ident not in placed:
                    # Deleted from the screen, kept hidden (its shortcut still works)
                    button['visible'] = False
                    for key in ('place', 'text') + LAYOUT_KEYS:
                        button.pop(key, None)
                if ident in placed:
                    item = placed.pop(ident)
                    button = dict(item['button'])
                    for key in LAYOUT_KEYS:
                        button.pop(key, None)
                    if item.get('tile'):
                        # On its tab : written once moved, its place of before the tabs kept
                        if item.get('new') or item['rect'] != item['start']:
                            button['tab_place'] = self.place_of(item['rect'])
                    elif item.get('unplaced'):
                        pass
                    elif not item.get('footer') or item['rect'] != item['start']:
                        button['place'] = self.place_of(item['rect'])
                buttons.append(button)
            # The buttons added : after the others, before those at the bottom
            at = next((index for index, button in enumerate(buttons) if button.get('footer')), len(buttons))
            for item in placed.values():
                button = dict(item['button'])
                if not item.get('unplaced'):
                    button['tab_place' if item.get('tile') else 'place'] = self.place_of(item['rect'])
                buttons.insert(at, button)
                at += 1
            menu['buttons'] = buttons
            menu.pop('button_changes', None)
            if getattr(self, 'backdrop_all', False):
                background_for_all(content, self.backdrop)
            elif self.backdrop != self.menu.get('background'):
                # Its background : its own image, or none (the one of the theme)
                if self.backdrop is None:
                    menu.pop('background', None)
                else:
                    menu['background'] = self.backdrop
            removed = [str(ident) for ident in cmenus.as_list(menu.get('removed'))]
            menu['removed'] = sorted(set(removed + self.removed)) if set(removed + self.removed) else None
            if menu['removed'] is None:
                menu.pop('removed')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if os.path.isfile(path):
                shutil.copyfile(path, f'{path}.bak')
            temporary = f'{path}.tmp'
            with open(temporary, 'w', encoding='utf-8') as file:
                yaml.safe_dump(content, file, allow_unicode=True, sort_keys=False, default_flow_style=False)
            os.replace(temporary, path)
            self.screen.logs.info(f"Menus : {self.name} saved by the editor in {path}")
        except Exception as error:    # pylint: disable=broad-except
            self.screen.logs.error(f"Menus : {self.name} not saved ({error})")
            self.screen.message([self.translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
            return False
        # The menus read again, their drawings forgotten
        self.screen.menus_read = None
        self.screen.menu_backgrounds.clear()
        self.screen.menu_composites.clear()
        self.screen.message([self.translate('editor-saved')], 1500, None, 'middle', 'big')
        return True


class TabsEditor(Editor):
    '''
    Paramétrage du jeu in Modifier les écrans : its tabs at the top, whose look is changed (its lines are
    the settings, not buttons placed) : the same look as the tabs of Paramétrage matériel and of the others
    '''

    def __init__(self, screen, keys):    # pylint: disable=super-init-not-called
        self.screen = screen
        self.name = 'customization'
        self.keys = keys
        self.menus = screen.menus()
        self.menu = {}
        self.size = screen.screen.get_size()
        self.changed = False
        self.mode = 'select'
        self.step = FIRST_STEP
        self.menu_rect = pygame.Rect(0, 0, 0, 0)
        self.selected, self.tab = 1, 0
        self.tabs_look = copy.deepcopy(screen.tabs_look())
        self.tabs_before = copy.deepcopy(self.tabs_look)
        self.items = [{'button': {'id': label, 'action': 'tab', 'text': label, 'tab': number}, 'rect': rect, 'head': True}
                      for number, (label, rect) in enumerate(screen.customization_heads())]

    def draw(self, update=True):
        screen = self.screen
        screen.screen.fill((0, 0, 0))
        screen.display_background()
        screen.menu_header('customization')
        for index, item in enumerate(self.items, 1):
            self.draw_head(item, index == self.selected)
        # The lines of the tab shown, as an example under the tabs (not changed here)
        screen.customization_example(self.tab)
        rect = screen.tab_head(self.items[self.selected - 1]['rect'])
        pygame.draw.rect(screen.screen, screen.colorset['menu-ok'], rect.inflate(8, 8), 3)
        self.help_bar()
        if update:
            screen.update_screen()

    def help_text(self):
        return f"{self.translate('customization')} · {self.translate('editor-help-tabs')}"

    def show_tab(self, number):
        self.tab = number
        self.selected = number + 1

    def clicked(self, position):
        if self.menu_rect.collidepoint(position):
            return 'menu'
        for index, item in enumerate(self.items, 1):
            if item['rect'].collidepoint(position):
                self.selected = index
                return 'enter'
        return None

    def editor_menu(self):
        items = [{'id': 'save', 'action': 'save', 'text': 'editor-save-quit', 'shortcut': 'F1'},
                 {'id': 'quit', 'action': 'quit', 'text': 'editor-quit', 'shortcut': 'F2'}]
        back = {'id': 'back', 'action': 'back', 'text': 'editor-continue', 'footer': 'left', 'shortcut': 'escape'}
        title = f"{self.translate('editor-title')} : {self.translate('customization')}"
        return self.screen.run_menu('editor_menu', items + [back], items + [back], title=title,
                                    initial='save' if self.changed else 'quit').get('id')

    def save(self):
        if not write_theme_menus(self.screen, self.save_tabs):
            return False
        self.screen.message([self.translate('editor-saved')], 1500, None, 'middle', 'big')
        return True


def background_for_all(content, block):
    '''
    A background for all the screens of the menus (the menus of a theme : content) : in their defaults
    (none : the one of the theme), those of the screens of Boutons et raccourcis left to follow it
    '''
    defaults = content.setdefault('defaults', {})
    if block is None:
        defaults.pop('background', None)
    else:
        defaults['background'] = block
    if not defaults:
        content.pop('defaults', None)
    menus = content.get('menus') or {}
    for name, _text in SCREENS:
        if isinstance(menus.get(name), dict):
            menus[name].pop('background', None)


# Modifier les écrans : its two panels (as Personnaliser le thème)
# A tuple : its items side by side on one line
# Fond animé, Vidéo d'introduction and Police : in Personnaliser le thème (its panel Général)
SCREENS_PANELS = (('edit-screens-panel-buttons', None), ('edit-screens-panel-theme',
                  ('theme', 'theme-colors', 'game-backgrounds', 'menu-music', ('theme-create', 'theme-delete'),
                   ('theme-export', 'theme-import'))))


def screens_entries():
    '''
    The lines of the two panels : the screens whose buttons are placed, then the theme (the
    items side by side one after the other)
    '''
    theme = []
    for item in SCREENS_PANELS[1][1]:
        theme += list(item) if isinstance(item, tuple) else [item]
    # Paramétrage du jeu before Paramétrage matériel : its tabs only (TabsEditor), no buttons placed
    screens = [name for name, _text in SCREENS]
    screens.insert(screens.index('settings'), 'customization')
    return [screens, theme]


def screens_menu(screen, keys):
    '''
    Paramètres > Modifier les écrans : two panels, Boutons et raccourcis (the screens whose
    buttons are placed, resized, added or deleted) and Thème (the theme and its colours, the
    animated background, the font, export and import of the theme) ; Back at the bottom. The
    arrows (the knob, the buttons) go from a line to the next, left and right from a panel to the
    other ; a line chosen, then this screen again with it selected
    '''
    # pylint: disable=import-outside-toplevel
    from include.cscreen import DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS
    panels = screens_entries()
    entries = panels[0] + panels[1] + ['back']
    selected = 0
    while True:
        zones = draw_screens_menu(screen, panels, selected)
        key = screen.rpi.listen_inputs(['arrows', 'fx'], ['escape', 'enter', 'space', 'single-click',
                                                          'PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON'])
        clicked = screen.is_clicked(zones, key)
        if clicked is not False and clicked is not None:
            selected, key = clicked, 'enter'
        if key in keys['escape']:
            return
        if key in UP_KEYS + DOWN_KEYS + LEFT_KEYS + RIGHT_KEYS:
            # The closest line in the direction, as drawn (the two panels, the buttons side by
            # side of the second one, Retour) ; right and left (the wheel of a knob) : in the
            # order of reading
            selected = screen.spatial_step(list(zones.items()), selected, key)
        elif key in keys['enter'] + ['space']:
            name = entries[selected]
            if name == 'back':
                return
            screens_choice(screen, keys, name)


def draw_screens_menu(screen, panels, selected):
    '''
    The two panels and Back : the zones to click (the index of each line)
    '''
    translate = screen.lang.translate
    width, height = screen.res['x'], screen.res['y']
    values, texts = look_values(screen)
    texts.update({name: translate(text) for name, text in SCREENS})
    texts['customization'] = translate('customization')
    screen.display_background()
    screen.menu_header(translate('edit-screens'))
    return draw_screens_panels(screen, panels, selected, values, texts, width, height)


def look_values(screen):
    '''
    The lines of the look of the theme with a value (theme, font, animated background, video of
    introduction) : ({name : its value}, {name : its text}), for Modifier les écrans and
    Personnaliser le thème
    '''
    translate = screen.lang.translate
    globals_ = screen.config.config['SectionGlobals']
    values = {'theme': str(screen.config.get_value('SectionGlobals', 'colorset', False, '') or ''),
              'font': os.path.splitext(str(globals_.get('font') or os.path.basename(screen.theme_font or '')))[0],
              'intro-video': translate(f'intro-video-{intro_state(screen)}')}
    texts = {'theme': translate('colorset'), 'theme-colors': translate('theme-customize'),
             'font': translate('font'),
             'theme-export': translate('theme-export'), 'theme-import': translate('theme-import'),
             'theme-create': translate('theme-create'), 'theme-delete': translate('theme-delete'),
             'intro-video': translate('intro-video'), 'game-backgrounds': translate('game-backgrounds'),
             'menu-music': translate('menu-music')}
    if getattr(screen, 'file_class', None) is not None:
        from include import cgamebackgrounds    # pylint: disable=import-outside-toplevel
        values['game-backgrounds'] = cgamebackgrounds.state_text(screen)
        from include import cmenumusic    # pylint: disable=import-outside-toplevel
        values['menu-music'] = cmenumusic.state_text(screen)
    return values, texts


def draw_screens_panels(screen, panels, selected, values, texts, width, height):
    '''
    The two panels of Modifier les écrans and Retour ; their zones
    '''
    translate = screen.lang.translate
    zones = {}
    index = 0
    colorset = screen.colorset
    for number, names in enumerate(panels):
        # The lines as drawn : the items side by side together
        lines = list(SCREENS_PANELS[1][1]) if number == 1 else names
        panel = pygame.Rect(int(width * (1 + number * 7.25) / 16), int(height * 2.4 / 16),
                            int(width * 6.75 / 16), int(height * 10.6 / 16))
        cshapes.rect(screen.screen, (30, 30, 30), panel, border_radius=18)
        cshapes.rect(screen.screen, (140, 140, 140), panel, 2, border_radius=18)
        title = pygame.Rect(panel.x, panel.y + int(height * 0.2 / 16), panel.width, int(height * 0.9 / 16))
        screen.blit_text(translate(SCREENS_PANELS[number][0]), title.x, title.y, title.width, title.height, (255, 200, 0))
        step = min((panel.bottom - title.bottom - int(height * 0.3 / 16)) / max(1, len(lines)), height * 1.6 / 16)
        for row, line in enumerate(lines):
            full = pygame.Rect(panel.x + int(width * 0.4 / 16), int(title.bottom + row * step + step * 0.12),
                               panel.width - int(width * 0.8 / 16), int(step * 0.76))
            items = list(line) if isinstance(line, tuple) else [line]
            gap = int(width * 0.2 / 16)
            part = (full.width - gap * (len(items) - 1)) // len(items)
            for column, name in enumerate(items):
                rect = pygame.Rect(full.x + column * (part + gap), full.y, part, full.height)
                chosen = index == selected
                if name in values:
                    # As the lines of always : its value in its box (left), its name (right)
                    value_item(screen, rect, texts[name], values[name], chosen)
                else:
                    screen.new_blit_rect2(rect, colorset['menu-selected'] if chosen else colorset['menu-buttons'],
                                          corners='All', border_radius=int(rect.height / 4))
                    color = colorset['menu-text-white'] if chosen else colorset['menu-text-black']
                    screen.blit_text(texts[name], rect.x, rect.y, rect.width, rect.height, color)
                zones[index] = tuple(rect)
                index += 1
    zones[index] = screen.display_button(index == selected, 'back', special='escape')
    screen.update_screen()
    return zones


def value_item(screen, rect, label, value, chosen, ratio=0.3):
    '''
    A line with a value drawn as those of always (Screen.menu_item) : the value in its box of
    the colour of the lists, the name beside it ; the colours of the selection when chosen.
    ratio : the part of the line for the value
    '''
    colorset = screen.colorset
    if chosen:
        box = (colorset['menu-selected'], '', colorset['menu-text-black'])
        shown = (colorset['menu-selected'], value, colorset['menu-text-white'])
        text = (colorset['menu-selected'], label, colorset['menu-text-black'])
        border_color, border_size = colorset['menu-border'], int(colorset['border-size'])
        padding = int(colorset['padding'])
    else:
        box = (colorset['menu-alternate'], '', colorset['menu-text-black'])
        shown = (colorset['menu-shortcut'], value, colorset['menu-text-black'])
        text = (screen.menu_color(colorset['menu-buttons']), label, colorset['menu-text-black'])
        border_color, border_size, padding = None, 0, 0
    screen.svt_item(box, shown, text, rect, padding, border_size, border_color, ratio=ratio)


def screens_choice(screen, keys, name):
    '''
    A line of Modifier les écrans chosen
    '''
    # pylint: disable=import-outside-toplevel
    globals_ = screen.config.config['SectionGlobals']
    if name == 'theme':
        chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, screen.theme_choices(),
                                 navigate=screen.config.get_value('SectionGlobals', 'colorset', False, ''))
        if chosen != 'escape':
            screen.apply_look(theme=chosen)
    elif name == 'theme-colors':
        # The colours of the theme on plates of the screens (include/cthemeeditor.py)
        from include import cthemeeditor
        cthemeeditor.ThemeEditor(screen, keys).run()
    elif name == 'font':
        chosen = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, screen.font_choices(),
                                 special='font', navigate=globals_.get('font') or os.path.basename(screen.theme_font or ''))
        if chosen != 'escape':
            screen.apply_look(font=chosen)
    elif name == 'intro-video':
        intro_video_menu(screen)
    elif name == 'game-backgrounds':
        # The backgrounds of the games in this theme (include/cgamebackgrounds.py)
        from include import cgamebackgrounds
        cgamebackgrounds.menu(screen, keys)
    elif name == 'menu-music':
        # What is heard in the menus with this theme (include/cmenumusic.py)
        from include import cmenumusic
        cmenumusic.menu(screen, keys)
    elif name in ('theme-export', 'theme-import'):
        from include import cthemefiles
        (cthemefiles.export_theme if name == 'theme-export' else cthemefiles.import_theme)(screen, keys)
    elif name in ('theme-create', 'theme-delete'):
        from include import cthemefiles
        (cthemefiles.create_theme if name == 'theme-create' else cthemefiles.delete_theme)(screen, keys)
    elif name == 'customization':
        TabsEditor(screen, keys).run()
    elif name == 'players':
        # Choix des joueurs : its elements and images (include/cplayerseditor.py) ; the journey of a game
        # used (Qui joue ?) : that screen or the one of always (favorites, bank) (include/cparcoursediteur.py)
        from include import cparcours, cparcoursediteur, cplayerseditor
        which = 'always'
        if cparcours.used(screen, 'games'):
            which = screen.dropdown(screen.res['x'] * 5 / 16, 3 * screen.res_y_16,
                                    [['journey', screen.lang.translate('journey-editor-screen-players')],
                                     ['always', screen.lang.translate('journey-editor-players-always')]],
                                    navigate='journey', width=6 * screen.res_x_16)
        if which == 'journey':
            cparcoursediteur.JourneyEditor(screen, 'players', keys).run()
        elif which == 'always':
            cplayerseditor.PlayersEditor(screen, 'players', keys).run()
    elif name in ('categories', 'games', 'options'):
        # Type de jeu, Choix du jeu, Options du jeu : the editor of their presentation (the journey, the
        # cards, the logos), another one chosen in its menu (include/cparcoursreglages.py)
        from include import cparcoursreglages
        cparcoursreglages.edit(screen, name, keys)
    else:
        Editor(screen, name, keys).run()


# In the videos of the theme : the video chosen (perso), none (none) ; without them, the one of the
# theme (its own if it has one, else the one of the game : scripts/Intro.sh)
PERSO_NAMES = ('intro-perso.mp4', 'intro-perso.mkv')
INTRO_NAMES = PERSO_NAMES + ('intro.none',)


def intro_dir(screen):
    '''
    The videos of the theme shown : its intro video there (scripts/Intro.sh)
    '''
    theme = str(screen.config.get_value('SectionGlobals', 'colorset', False, '') or screen.config.theme_name('clear'))
    return os.path.join(cpaths.user_dir(), 'themes', theme, 'videos')


def intro_state(screen):
    '''
    The intro video of the theme : one chosen (perso), none (none), or the one of the theme (theme)
    '''
    folder = intro_dir(screen)
    if os.path.isfile(os.path.join(folder, 'intro.none')):
        return 'none'
    if any(os.path.isfile(os.path.join(folder, name)) for name in PERSO_NAMES):
        return 'perso'
    return 'theme'


def intro_video_menu(screen):
    '''
    Modifier les écrans > Vidéo d'introduction (played when the borne starts, before the game) :
    a video chosen in the explorer (copied in the videos of the theme as intro-perso ; MP4 or MKV,
    another kind made MP4), the one of the theme (its own, never removed, else the one of the
    game), or none. Seen at the next start
    '''
    import shutil    # pylint: disable=import-outside-toplevel
    import subprocess    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    folder = intro_dir(screen)
    state = intro_state(screen)
    choices = [['choose', translate('intro-video-choose')]]
    if state == 'perso':
        choices.append(['perso', translate('intro-video-perso')])
    choices += [['theme', translate('intro-video-theme')], ['none', translate('intro-video-none')]]
    picked = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, choices, navigate=state,
                             width=5 * screen.res_x_16)
    if picked in ('escape', None, False) or picked == state:
        return

    def clear():
        for name in INTRO_NAMES:
            try:
                os.remove(os.path.join(folder, name))
            except OSError:
                pass
    if picked == 'theme':
        clear()
    elif picked == 'none':
        clear()
        os.makedirs(folder, exist_ok=True)
        open(os.path.join(folder, 'intro.none'), 'w', encoding='utf-8').close()
    elif picked == 'choose':
        chosen = cexplorer.explore(screen, translate('intro-video'), None, kinds=cexplorer.VIDEOS)
        if not chosen or not os.path.isfile(chosen):
            return
        extension = os.path.splitext(chosen)[1].lower()
        screen.message([translate('intro-video-copying')], 0, None, 'middle', 'big')
        try:
            os.makedirs(folder, exist_ok=True)
            if extension in ('.mp4', '.mkv'):
                target = os.path.join(folder, f'intro-perso{extension}')
                shutil.copyfile(chosen, target + '.tmp')
            else:
                # GIF, WebM, MOV... : made MP4 (H.264), as the player of the start reads it
                target = os.path.join(folder, 'intro-perso.mp4')
                subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', chosen, '-c:v', 'libx264',
                                '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
                                '-c:a', 'aac', '-f', 'mp4', target + '.tmp'], check=True, timeout=1800)
            clear()
            os.replace(target + '.tmp', target)
        except (OSError, subprocess.SubprocessError) as error:
            screen.logs.error(f"Intro video : {chosen} not kept ({error})")
            screen.message([translate('intro-video-failed')], 2500, screen.colorset['menu-ko'], 'middle', 'big')
            return
    screen.message([translate('intro-video-saved')], 2000, None, 'middle', 'big')


def rate_text(screen, rate, short=False):
    '''
    A rate of the animated background as said in its screen (short : in the box of its line)
    '''
    translate = screen.lang.translate
    if rate == 'still':
        return translate('animated-background-still')
    suffix = '-short' if short else ''
    if rate == 'auto':
        machine = screen.bganim.machine
        if machine['rate']:
            return translate(f'animated-background-auto{suffix}').replace('{rate}', str(machine['rate']))
        return translate(f'animated-background-auto-still{suffix}')
    return translate('animated-background-fps').replace('{rate}', str(rate))


def paragraph(screen, text, rect, color):
    '''
    A text in lines (cut between words) in a rectangle, as big as its lines fit
    '''
    words = str(text).split()
    for size in range(int(min(rect.height / 2.2, screen.res['y'] / 30)), 9, -2):
        font = screen.font(screen.defaultfontpath, size)
        lines, line = [], ''
        for word in words:
            attempt = f"{line} {word}".strip()
            if font.size(attempt)[0] <= rect.width or not line:
                line = attempt
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
        step = font.get_linesize()
        if step * len(lines) <= rect.height and all(font.size(item)[0] <= rect.width for item in lines):
            break
    top = rect.y + (rect.height - step * len(lines)) // 2
    for index, item in enumerate(lines):
        rendered = font.render(item, True, color)
        screen.screen.blit(rendered, (rect.centerx - rendered.get_width() // 2, top + index * step))


def animated_status(screen):
    '''
    How the animated background goes, said in a line (the preparation of the video...)
    '''
    translate = screen.lang.translate
    animated = screen.bganim
    state, done, total = animated.status()
    if state == 'preparing':
        return translate('animated-background-preparing').replace('{percent}', str(int(done * 100 / total) if total else 0))
    if state == 'ready':
        seconds = done / total if total else 0
        status = translate('animated-background-ready').replace('{frames}', str(done)).replace('{seconds}', f"{seconds:.0f}")
        if animated.length and animated.length > seconds + 1:
            status += ' ' + translate('animated-background-cut').replace('{seconds}', f"{seconds:.0f}")
        return status
    return translate(f'animated-background-state-{state}')


def background_text(screen, block):
    '''
    A background of the menus said in a few words : the theme, its image, the animated background
    and its kind
    '''
    translate = screen.lang.translate
    if block is None:
        return translate('editor-background-theme')
    if isinstance(block, dict) and isinstance(block.get('animated'), dict):
        animated = block['animated']
        kind = animated.get('type')
        if kind == 'video':
            return os.path.basename(str(animated.get('video') or ''))
        if kind in ('scene', 'scene-effect'):
            return translate(f"animated-scene-{animated.get('scene')}")
        if kind == 'effect':
            return translate(f"animated-effect-{animated.get('effect')}")
        return translate('animated-background-none')
    name = str(block.get('image') or block.get('color') or '') if isinstance(block, dict) else str(block)
    return name[7:] if name.startswith('images/') else os.path.basename(name)


def choose_background(screen, keys, current, title):
    '''
    A background chosen : the one of the theme, an image (the explorer), an animated background (its
    screen, include/cbgchooser.py). The block of the menus (None : the theme) ; False : nothing chosen
    '''
    from include import cbgchooser    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    animated = current.get('animated') if isinstance(current, dict) else None
    values = [['theme', translate('editor-background-theme')], ['image', translate('editor-background-image')],
              ['animated', translate('editor-background-animated')], ['escape', translate('back')]]
    kind = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, values,
                           navigate='animated' if animated else ('image' if current else 'theme'))
    if kind == 'theme':
        return None
    if kind == 'animated':
        chosen = cbgchooser.choose(screen, keys, animated)
        return False if chosen is None else {'animated': chosen}
    if kind == 'image':
        image = current.get('image') if isinstance(current, dict) else None
        painter = screen.menu_painter()
        chosen = cexplorer.explore(screen, title, painter.image_path(image) if image else None, ())
        if not chosen:
            return False
        path = cexplorer.portable(screen, chosen, 'menus')
        return False if path is None else {'image': path, 'fit': 'cover'}
    return False


def write_theme_menus(screen, change, quiet=False):
    '''
    The menus of the theme read, changed (change(content)), written (the file before kept as .bak),
    read again by the game. True : written
    '''
    theme_dir = getattr(screen.file_class, 'theme_dir', None)
    path = os.path.join(theme_dir, cmenus.THEME_FILE) if theme_dir else None
    try:
        if yaml is None or path is None:
            raise RuntimeError('no PyYAML or no theme')
        content = {}
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as file:
                content = yaml.safe_load(file) or {}
        change(content)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.isfile(path):
            shutil.copyfile(path, f'{path}.bak')
        temporary = f'{path}.tmp'
        with open(temporary, 'w', encoding='utf-8') as file:
            yaml.safe_dump(content, file, allow_unicode=True, sort_keys=False, default_flow_style=False)
        os.replace(temporary, path)
        screen.logs.info(f"Menus : {path} written")
    except Exception as error:    # pylint: disable=broad-except
        screen.logs.error(f"Menus : {path} not written ({error})")
        if not quiet:
            screen.message([screen.lang.translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
        return False
    screen.menus_read = None
    screen.menu_backgrounds.clear()
    screen.menu_composites.clear()
    return True
