"""
Modifier les écrans > Boutons et raccourcis > Type de jeu, Choix du jeu, Options du jeu : the screens of
the choice of a game (include/cchoice.py, include/cgamechoice.py, include/coptionschoice.py) drawn as
they are, edited as the screen of the players (the editor of include/cmenueditor.py : the same keys,
mouse, finger, handles, snapping, steps) : their elements moved and resized, and the menu of an element
(Entrée) with what belongs to it : games per row, the card of the game, columns of options, the
explanation of the option, the presentation of Type de jeu (cards or logos).

Saved in the menus of the theme (themes/<theme>/menu/menus.yaml, the file before kept as .bak), for the
orientation of the screen (a borne in portrait : the keys *_portrait) :
    menus:
      games:
        places: {list: {x: 0.04, y: 0.19, width: 0.56, height: 0.69}, ...}   (parts of the screen)
        columns: 5                 (games per row ; options : columns of options)
        details: false             (the card of the game, or the explanation of the option, hidden)
        hidden: [note]             (elements taken off the screen)
      categories:
        layout: cards              (or tiles : the row of logos of always)
Only what differs from the game is written ; the colours : Personnaliser le thème > Tuiles.
"""

import copy
import os
import shutil
import time

import pygame

from include import cchoice, cmenueditor, cmenustyle
from include.cgamechoice import COLUMNS as GAME_COLUMNS, GAME_PLACES, WIDE_LIST, GameChoice, places, setting
from include.coptionschoice import COLUMNS as OPTION_COLUMNS, OPTION_PLACES, WIDE as OPTION_WIDE, OptionsChoice

try:
    import yaml
except ImportError:
    yaml = None

# For each screen : its elements (name : text), those which can be taken off, the element which holds
# the settings of the list, the one which is the card (hidden by the setting details)
SCREENS = {
    'categories': {'title': 'editor-screen-categories', 'elements': {'cards': 'choice-editor-cards'},
                   'removable': (), 'list': 'cards', 'details': None},
    'games': {'title': 'editor-screen-games',
              'elements': {'list': 'choice-editor-games', 'details': 'choice-editor-game-card', 'note': 'choice-editor-note',
                           'back': 'back', 'choose': 'choose-game'},
              'removable': ('note',), 'list': 'list', 'details': 'details'},
    'options': {'title': 'editor-screen-options',
                'elements': {'title': 'choice-editor-game-title', 'list': 'choice-editor-options',
                             'details': 'choice-editor-option-card', 'back': 'back', 'keep': 'keep-settings',
                             'favorite': 'add-favorite', 'launch': 'launch-game'},
                'removable': ('title',), 'list': 'list', 'details': 'details'},
}
COLUMN_LIMITS = {'games': (1, 10), 'options': (1, 4)}


def orientation(screen):
    return 'portrait' if screen.res_y > screen.res_x else 'landscape'


class ChoiceEditor(cmenueditor.Editor):
    '''
    The editor of a screen of the choice of a game : the editor of the menus with the elements of this
    screen as its buttons (its loop, keys, mouse, handles, snapping and steps kept)
    '''

    def __init__(self, screen, name, keys=None):    # pylint: disable=super-init-not-called
        self.screen = screen
        self.name = name
        self.keys = keys
        self.spec = SCREENS[name]
        self.menus = screen.menus()
        self.menu = self.menus.menu(name) or {}
        self.resolution = self.menus.data.get('resolution')
        self.size = screen.screen.get_size()
        self.units = cmenustyle.Units(self.size, self.resolution)
        self.removed = []
        self.hidden_again = set()
        self.changed = False
        self.step = cmenueditor.FIRST_STEP
        self.mode = 'select'
        self.handle = 4
        self.menu_rect = pygame.Rect(0, 0, 0, 0)
        self.snap = True
        self.dragging = False
        self.zone = None
        self.arrangement = {'columns': None, 'rows': None, 'gap': cmenueditor.GAPS[cmenueditor.FIRST_GAP], 'inside': False}
        self.version_shown = False
        self.title_value = None
        self.title_shown = False
        self.kind = orientation(screen)
        self.portrait = self.kind == 'portrait'
        # The settings being edited, for this orientation
        self.settings = {
            'columns': setting(self.menu, 'columns', self.kind,
                               (GAME_COLUMNS if name == 'games' else OPTION_COLUMNS).get(self.kind)
                               if name != 'categories' else None),
            'details': bool(setting(self.menu, 'details', self.kind, True)),
            'layout': str(self.menu.get('layout') or 'cards'),
        }
        self.before = copy.deepcopy(self.settings)
        self.hidden = set(self.menu.get('hidden') or [])
        self.hidden_before = set(self.hidden)
        self.items = []
        self.build(self.current_places())
        self.selected = next((index for index, item in enumerate(self.items, 1) if item['button']['id'] == self.spec['list']), 1)
        self.view = self.make_view()

    # ------------------------------------------------------------------ the elements
    def default_places(self):
        ''' The places of always for the settings being edited (the card hidden : the list wider) '''
        screen = self.screen
        if self.name == 'categories':
            return {'cards': cchoice.cards_area(screen, {})}
        if self.name == 'games':
            return places(screen, {}, GAME_PLACES, WIDE_LIST, self.settings['details'])
        defaults = {self.kind: dict(OPTION_PLACES[self.kind])}
        if not self.settings['details']:
            defaults[self.kind].update(OPTION_WIDE[self.kind])
        return places(screen, {}, defaults)

    def current_places(self):
        ''' The places as the files give them (those of always under them) '''
        screen = self.screen
        if self.name == 'categories':
            return {'cards': cchoice.cards_area(screen, self.menu)}
        if self.name == 'games':
            return places(screen, self.menu, GAME_PLACES, WIDE_LIST, self.settings['details'])
        defaults = {self.kind: dict(OPTION_PLACES[self.kind])}
        if not self.settings['details']:
            defaults[self.kind].update(OPTION_WIDE[self.kind])
        return places(screen, self.menu, defaults)

    def shown_elements(self):
        details = self.spec['details']
        return [name for name in self.spec['elements'] if name not in self.hidden
                and not (name == details and not self.settings['details'])]

    def build(self, rects):
        self.items = [{'button': {'id': name, 'text': self.spec['elements'][name]}, 'rect': pygame.Rect(rects[name])}
                      for name in self.shown_elements() if name in rects]

    def places(self):
        return {item['button']['id']: item['rect'] for item in self.items}

    def button_name(self, button):
        return self.translate(self.spec['elements'].get(button.get('id'), ''))

    @staticmethod
    def editable(item):
        return False

    def help_text(self):
        key = {'move': 'editor-help-move', 'resize': 'editor-help-resize'}.get(self.mode, 'editor-help-select')
        text = f"{self.translate(self.spec['title'])} · {self.translate(key).replace('{step}', self.step_text())}"
        if self.portrait:
            text = f"{text} · {self.translate('choice-editor-portrait')}"
        return text

    # ------------------------------------------------------------------ drawing
    def working_menu(self):
        ''' The menu as it will be saved : the screens draw themselves from it '''
        menu = dict(self.menu)
        for key in ('columns', 'details'):
            menu.pop(f'{key}_portrait', None)
            menu[key] = self.settings[key]
        menu.pop('places', None)
        menu.pop('places_portrait', None)
        menu['hidden'] = sorted(self.hidden)
        menu['layout'] = self.settings['layout']
        return menu

    def make_view(self):
        screen = self.screen
        players = 3
        if self.name == 'games':
            games = list(screen.get_games_list('classic') or [])
            favorites = [entry for entry in (screen.favorites().unnumbered() or [])]
            favorite_games = [str(entry.get('game', '')).replace('_', ' ') for entry in favorites if isinstance(entry, dict)]
            view = GameChoice(screen, 'classic', games, favorite_games, players)
            view.selected_index = next((index for index, game in enumerate(games) if game == 'Cricket'), 0)
            return view
        if self.name == 'options':
            options = {}
            try:
                from games.classic import Cricket    # pylint: disable=import-outside-toplevel
                options = dict(Cricket.OPTIONS)
                saved = screen.config.config.get('game-Cricket') or {}
                options.update({key: value for key, value in dict(saved).items() if key in options})
            except Exception:    # pylint: disable=broad-except
                pass
            view = OptionsChoice(screen, options, 'Cricket', players)
            view.selected = 1 if len(options) > 1 else 0
            return view
        return None

    def draw_categories(self):
        ''' Type de jeu as it will be : the cards in their zone '''
        screen = self.screen
        screen.display_background()
        subtitle = screen.menu_text_look('categories', 'subtitle')[0] or 'game-cat-help'
        cchoice.header(screen, 'categories', None, screen.lang.translate(subtitle))
        buttons = [button for button in self.menus.buttons('categories')
                   if button.get('visible', True) is not False and button.get('footer') not in screen.FOOTER_KINDS]
        area = self.places().get('cards') or cchoice.cards_area(screen, {})
        for index, rect in enumerate(cchoice.cards_places(screen, len(buttons), area)):
            button = dict(buttons[index])
            try:
                result = str(self.menus.result(button) or '')
            except Exception:    # pylint: disable=broad-except
                result = ''
            if result in ('classic', 'fun', 'sport'):
                button['count'] = len(screen.get_games_list(result))
            screen.menu_card(rect, button, index == 0)

    def draw(self, update=True):
        screen = self.screen
        started = time.perf_counter()
        if self.name == 'categories':
            self.draw_categories()
        else:
            view = self.view
            view.menu = self.working_menu()
            view.forced = self.places()
            if self.name == 'games':
                view.layout()
                view.draw(view.selected_index, update=False)
            else:
                view.layout()
                view.focus = 'list'
                view.draw(update=False)
        if 1 <= self.selected <= len(self.items):
            rect = self.items[self.selected - 1]['rect']
            color = screen.colorset['menu-ok'] if self.mode == 'select' else cmenueditor.MOVING
            pygame.draw.rect(screen.screen, color, rect.inflate(8, 8), 3 if self.mode == 'select' else 5)
            if self.mode != 'move':
                self.draw_handles(rect)
        self.draw_labels()
        self.draw_guides()
        self.help_bar()
        if update:
            screen.update_screen()
        screen.logs.debug(f"Choice editor : drawn in {(time.perf_counter() - started) * 1000:.0f} ms")

    def draw_labels(self):
        ''' The name of each element in its top left corner (dashed frame : the element can be moved) '''
        screen = self.screen
        height = max(16, int(self.size[1] * 0.024))
        font = screen.font(screen.defaultfontpath, height)
        for index, item in enumerate(self.items, 1):
            rect = item['rect']
            if index != self.selected:
                dashed(screen.screen, rect.inflate(6, 6), (0, 190, 255))
            label = font.render(self.button_name(item['button']), True, (0, 0, 0))
            box = pygame.Rect(rect.x + 4, rect.y + 4, label.get_width() + height // 2, label.get_height())
            pygame.draw.rect(screen.screen, (0, 190, 255) if index != self.selected else cmenueditor.MOVING, box,
                             border_radius=height // 3)
            screen.screen.blit(label, (box.x + height // 4, box.y))

    # ------------------------------------------------------------------ menus
    def editor_menu(self):
        '''
        Back (or the button Menu) : save, leave without saving, everything back to its place, the
        snapping on or off (back : the editor again)
        '''
        initial = 'save' if self.changed else 'quit'
        while True:
            items = [{'id': 'save', 'action': 'save', 'text': 'editor-save-quit'},
                     {'id': 'quit', 'action': 'quit', 'text': 'editor-quit'}]
            if self.hidden & set(self.spec['removable']):
                items.append({'id': 'putback', 'action': 'putback', 'text': 'players-editor-put-back'})
            items += [{'id': 'reset', 'action': 'reset', 'text': 'choice-editor-reset-all'},
                      {'id': 'snap', 'action': 'snap', 'text': 'editor-snap', 'value': self.snap}]
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'editor-continue', 'footer': 'left', 'shortcut': 'escape'}
            title = f"{self.translate('editor-title')} : {self.translate(self.spec['title'])}"
            choice = self.screen.run_menu('editor_menu', items + [back], items + [back], title=title,
                                          initial=initial).get('id')
            if choice == 'snap':
                self.snap = not self.snap
                initial = 'snap'
                continue
            if choice == 'reset':
                self.reset_all()
                return None
            if choice == 'putback':
                self.put_back()
                return None
            return choice

    def reset_all(self):
        self.settings = {'columns': (GAME_COLUMNS if self.name == 'games' else OPTION_COLUMNS).get(self.kind)
                         if self.name != 'categories' else None, 'details': True, 'layout': 'cards'}
        self.hidden = set()
        self.defaults_before = self.default_places()
        self.build(self.defaults_before)
        self.selected = next((index for index, item in enumerate(self.items, 1) if item['button']['id'] == self.spec['list']), 1)
        self.changed = True

    def setting_items(self, place):
        ''' The settings shown in the menu of an element '''
        translate = self.translate
        items = []
        if place == self.spec['list'] and self.name in COLUMN_LIMITS:
            items.append({'id': 'columns', 'action': 'columns',
                          'text': 'choice-editor-columns-games' if self.name == 'games' else 'choice-editor-columns-options',
                          'value': str(self.settings['columns'])})
        if self.spec['details'] and place in (self.spec['list'], self.spec['details']):
            items.append({'id': 'details', 'action': 'details',
                          'text': 'choice-editor-show-game-card' if self.name == 'games' else 'choice-editor-show-option-card',
                          'value': self.settings['details']})
        if self.name == 'categories':
            items.append({'id': 'layout', 'action': 'layout', 'text': 'choice-editor-layout',
                          'value': translate('choice-editor-layout-cards' if self.settings['layout'] == 'cards'
                                             else 'choice-editor-layout-tiles')})
        return items

    def button_actions(self):
        '''
        The element chosen : its settings, moved, resized, back to its place, taken off
        '''
        item = self.items[self.selected - 1]
        place = item['button']['id']
        choice = None
        while True:
            items = self.setting_items(place)
            items += [{'id': 'move', 'action': 'move', 'text': 'editor-move'},
                      {'id': 'resize', 'action': 'resize', 'text': 'editor-resize'},
                      {'id': 'reset', 'action': 'reset', 'text': 'choice-editor-reset-one'}]
            if place in self.spec['removable']:
                items.append({'id': 'delete', 'action': 'delete', 'text': 'editor-delete'})
            items += [{'id': 'save', 'action': 'save', 'text': 'editor-save-quit'},
                      {'id': 'quit', 'action': 'quit', 'text': 'editor-quit'}]
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back],
                                          title=self.button_name(item['button']), initial=choice).get('id')
            if choice == 'columns':
                self.choose_columns()
                continue
            if choice == 'details':
                self.settings['details'] = not self.settings['details']
                self.relayout()
                if place == self.spec['details'] and not self.settings['details']:
                    return
                continue
            if choice == 'layout':
                self.settings['layout'] = 'tiles' if self.settings['layout'] == 'cards' else 'cards'
                self.changed = True
                continue
            if choice == 'save':
                if self.save():
                    self.done = True
                return
            if choice == 'quit':
                if self.give_up():
                    self.done = False
                return
            if choice in ('move', 'resize'):
                self.mode = choice
                self.handle = 4
            elif choice == 'reset':
                item['rect'] = pygame.Rect(self.default_places()[place])
                self.changed = True
            elif choice == 'delete' and self.screen.ask_yes_no(self.translate('editor-delete-button')
                                                               .replace('{name}', self.button_name(item['button'])),
                                                               default_no=True):
                self.hidden.add(place)
                del self.items[self.selected - 1]
                self.selected = max(1, min(self.selected, len(self.items)))
                self.changed = True
            return

    def relayout(self):
        '''
        The card shown or hidden : the list and the elements around it back to their places of always
        for this layout (those moved elsewhere kept)
        '''
        moved = {item['button']['id']: item['rect'] for item in self.items}
        before = self.defaults_before if hasattr(self, 'defaults_before') else None
        defaults = self.default_places()
        rects = dict(defaults)
        for name, rect in moved.items():
            if before is not None and before.get(name) != rect:
                rects[name] = rect
        current = self.items[self.selected - 1]['button']['id'] if self.items else None
        self.build(rects)
        self.selected = next((index for index, item in enumerate(self.items, 1) if item['button']['id'] == current),
                             next((index for index, item in enumerate(self.items, 1) if item['button']['id'] == self.spec['list']), 1))
        self.defaults_before = defaults
        self.changed = True

    def choose_columns(self):
        low, high = COLUMN_LIMITS[self.name]
        values = [[str(number), str(number)] for number in range(low, high + 1)]
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16, values,
                                      navigate=str(self.settings['columns']))
        if chosen not in (None, False, 'escape'):
            self.settings['columns'] = int(chosen)
            self.changed = True

    def put_back(self):
        values = [[place, self.translate(self.spec['elements'][place])] for place in self.spec['removable'] if place in self.hidden]
        values.append(['escape', self.translate('back')])
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16, values)
        if chosen in self.hidden:
            self.hidden.discard(chosen)
            self.items.append({'button': {'id': chosen, 'text': self.spec['elements'][chosen]},
                               'rect': pygame.Rect(self.default_places()[chosen])})
            self.selected = len(self.items)
            self.changed = True

    # ------------------------------------------------------------------ the loop
    def loop(self):
        ''' The loop of the editor ; Enregistrer et quitter or Quitter in the menu of an element too '''
        self.done = None
        self.defaults_before = self.default_places()
        while True:
            self.draw()
            pygame.event.clear(pygame.KEYDOWN)
            key = self.listen()
            if isinstance(key, tuple):
                choice = self.clicked(key)
                if choice is None:
                    continue
                key = choice
            if self.mode == 'move':
                self.moving(key)
                continue
            if self.mode == 'resize':
                self.resizing(key)
                continue
            direction = self.direction_of(key)
            if direction is not None:
                self.selected = self.screen.move_selection(self.rects(), self.selected, direction)
                continue
            if self.key_in(key, 'back') or key == 'menu':
                choice = self.editor_menu()
                if choice == 'save' and self.save():
                    return True
                if choice == 'quit' and self.give_up():
                    return False
                continue
            if self.key_in(key, 'validate') and 1 <= self.selected <= len(self.items):
                self.button_actions()
                if self.done is not None:
                    return self.done

    # ------------------------------------------------------------------ saving
    def save(self):
        '''
        The places which differ from the game and the settings written in the menus of the theme, for
        the orientation of the screen. True : written
        '''
        screen = self.screen
        path = self.file_path()
        width, height = self.size
        defaults = self.default_places()
        moved = {}
        for item in self.items:
            place, rect = item['button']['id'], item['rect']
            if place not in defaults or rect != defaults[place]:
                moved[place] = {'x': round(rect.x / width, 4), 'y': round(rect.y / height, 4),
                                'width': round(rect.width / width, 4), 'height': round(rect.height / height, 4)}
        suffix = '_portrait' if self.portrait else ''
        try:
            if yaml is None or path is None:
                raise RuntimeError('no PyYAML or no theme')
            content = {}
            if os.path.isfile(path):
                with open(path, encoding='utf-8') as file:
                    content = yaml.safe_load(file) or {}
            menus = content.setdefault('menus', {})
            menu = menus.get(self.name) if isinstance(menus.get(self.name), dict) else {}
            if moved:
                menu[f'places{suffix}'] = moved
            else:
                menu.pop(f'places{suffix}', None)
            # A setting : not written when it is the one the screen would take without it (in portrait :
            # the one of the landscape if there is one, else the one of always)
            if self.name in COLUMN_LIMITS:
                always = (GAME_COLUMNS if self.name == 'games' else OPTION_COLUMNS)[self.kind]
                under = menu.get('columns', always) if self.portrait else always
                menu.pop(f'columns{suffix}', None)
                if int(self.settings['columns']) != int(under):
                    menu[f'columns{suffix}'] = int(self.settings['columns'])
            if self.spec['details']:
                under = menu.get('details', True) is not False if self.portrait else True
                menu.pop(f'details{suffix}', None)
                if self.settings['details'] != under:
                    menu[f'details{suffix}'] = bool(self.settings['details'])
            if self.name == 'categories' and self.settings['layout'] != self.before['layout']:
                menu['layout'] = self.settings['layout']
            if self.hidden:
                menu['hidden'] = sorted(self.hidden)
            else:
                menu.pop('hidden', None)
            if menu:
                menus[self.name] = menu
            else:
                menus.pop(self.name, None)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if os.path.isfile(path):
                shutil.copyfile(path, f'{path}.bak')
            temporary = f'{path}.tmp'
            with open(temporary, 'w', encoding='utf-8') as file:
                yaml.safe_dump(content, file, allow_unicode=True, sort_keys=False, default_flow_style=False)
            os.replace(temporary, path)
            screen.logs.info(f"Menus : {self.name} saved by the editor in {path}")
        except Exception as error:    # pylint: disable=broad-except
            screen.logs.error(f"Menus : {self.name} not saved ({error})")
            screen.message([self.translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
            return False
        screen.menus_read = None
        screen.menu_backgrounds.clear()
        screen.menu_composites.clear()
        screen.message([self.translate('editor-saved')], 1500, None, 'middle', 'big')
        return True


def dashed(surface, rect, colour, dash=12, width=2):
    ''' A dashed frame (an element which can be moved) '''
    rect = pygame.Rect(rect)
    for x in range(rect.x, rect.right, dash * 2):
        pygame.draw.line(surface, colour, (x, rect.y), (min(x + dash, rect.right), rect.y), width)
        pygame.draw.line(surface, colour, (x, rect.bottom), (min(x + dash, rect.right), rect.bottom), width)
    for y in range(rect.y, rect.bottom, dash * 2):
        pygame.draw.line(surface, colour, (rect.x, y), (rect.x, min(y + dash, rect.bottom)), width)
        pygame.draw.line(surface, colour, (rect.right, y), (rect.right, min(y + dash, rect.bottom)), width)
