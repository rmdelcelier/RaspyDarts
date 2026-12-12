"""
Modifier les écrans > Fonds, boutons et raccourcis > Qui joue ?, Type de jeu, Choix du jeu, Options du jeu
presented as the journey (layout journey) : the screen drawn as it is, edited as the other screens (the editor of
include/cmenueditor.py : the same keys, mouse, finger, handles, snapping, steps) : its elements moved, resized,
taken off and put back (the column of the steps too : for the 4 screens) ; its buttons with their name and look (as
the buttons of the menus : shape, shadow, icon, images, colours) ; Type de jeu : its panels (image, logo, name,
description, order, shown or not) ; Qui joue ? : the images of its tiles. Behind Retour (or the button Menu), as
for the other screens : saving, leaving, putting back, the snapping, the background (Qui joue ? : its own ; the
others : the decor and the strength of its veil, for the 3 screens), the presentation (include/cparcoursreglages.py).
The colours of the journey : Personnaliser le thème > Parcours (the Colorset, include/cthemeeditor.py).

Saved in the menus of the theme (themes/<theme>/menu/menus.yaml, the file before kept as .bak), only what
differs from the game :
    menus:
      journey:                          (the 4 screens)
        column: false                   (the column of the steps taken off)
        decor: image                    (game, theme, image, none ; image : the one chosen in image)
        image: images/journey/salle.jpg
        veil: 60                        (strength of the veil, in %)
      games:                            (or players, categories, options)
        journey:
          places: {rule: {x: 0.2, y: 0.4, width: 0.7, height: 0.3}, ...}   (parts of the screen ;
                                        places_portrait : on a screen taller than wide)
          hidden: [rule]                (elements taken off the screen)
          buttons: {back: {shape: rounded, ...}, choose: {text: ...}}   (the name and the look of its buttons)
      categories:
        buttons: [...]                  (its panels : image, logo, text, description, visible ; their order)
      players:
        images: {...}, background: ...  (the images of the tiles and the background : as for the screen of
                                        always, include/cplayerseditor.py)
"""

import copy
import os
import shutil
import time

import pygame

from include import cmenueditor, cmenustyle, cparcours

try:
    import yaml
except ImportError:
    yaml = None

# For each screen : its elements (name : text), those which can be taken off, its buttons (a name and a
# look of their own)
SCREENS = {
    'players': {'title': 'journey-editor-screen-players',
                'elements': {'title': 'journey-editor-title', 'tiles': 'players-editor-tiles', 'sets': 'sets',
                             'mode': 'mode', 'back': 'back', 'shake': 'shake', 'final': 'continue',
                             'column': 'journey-setting-column'},
                'removable': ('title', 'sets', 'mode', 'shake', 'column'), 'buttons': ('back', 'shake', 'final'), 'first': 'tiles'},
    'categories': {'title': 'editor-screen-categories',
                   'elements': {'title': 'journey-editor-title', 'panels': 'journey-editor-panels', 'back': 'back',
                                'column': 'journey-setting-column'},
                   'removable': ('title', 'column'), 'buttons': ('back',), 'first': 'panels'},
    'games': {'title': 'editor-screen-games',
              'elements': {'head': 'journey-editor-game', 'rule': 'journey-editor-rule', 'row': 'journey-editor-row',
                           'back': 'back', 'choose': 'choose-game', 'column': 'journey-setting-column'},
              'removable': ('rule', 'column'), 'buttons': ('back', 'choose'), 'first': 'row'},
    'options': {'title': 'editor-screen-options',
                'elements': {'title': 'journey-editor-title', 'panel': 'choice-editor-options',
                             'card': 'choice-editor-option-card', 'back': 'back', 'keep': 'keep-settings',
                             'favorite': 'journey-favorite', 'launch': 'launch-game', 'column': 'journey-setting-column'},
                'removable': ('title', 'card', 'keep', 'favorite', 'column'), 'buttons': ('back', 'keep', 'favorite', 'launch'),
                'first': 'panel'},
}
# The column of the steps : an element shared by the 4 screens (only taken off and put back)
COLUMN = 'column'
# Strengths of the veil (%)
VEILS = (0, 25, 50, 75, 100, 125, 150, 200)
# The images of the tiles of Qui joue ? (as include/cplayerseditor.py)
PLAYERS_IMAGES = {'remove': 'players-editor-image-remove', 'add_player': 'players-editor-image-add-player',
                  'add_robot': 'players-editor-image-add-robot'}


def orientation(screen):
    return 'portrait' if screen.res_y > screen.res_x else 'landscape'


def defaults_file():
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'menus', 'defaults.yaml')


def game_default(menu, key):
    ''' A value the game gives (menus/defaults.yaml), None : none '''
    try:
        with open(defaults_file(), encoding='utf-8') as file:
            data = yaml.safe_load(file) or {}
        return ((data.get('menus') or {}).get(menu) or {}).get(key)
    except Exception:    # pylint: disable=broad-except
        return None


class JourneyEditor(cmenueditor.Editor):
    '''
    The editor of a screen of the journey : the editor of the menus with the elements of this screen as its
    buttons (its loop, keys, mouse, handles, snapping and steps kept)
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
        self.forced_state = None
        self.portrait = orientation(screen) == 'portrait'
        # What is being edited : the settings of the 4 screens, the part of this screen
        self.shared = copy.deepcopy(dict(self.menus.menu('journey') or {}))
        self.shared_before = copy.deepcopy(self.shared)
        self.part = copy.deepcopy(cparcours.saved_part(self.menu, name))
        self.hidden = {place for place in (self.part.get('hidden') or []) if place in self.spec['removable'] and place != COLUMN}
        if self.shared.get('column', True) is False:
            self.hidden.add(COLUMN)
        looks = self.part.get('buttons') if isinstance(self.part.get('buttons'), dict) else {}
        # Qui joue ? : the images of its tiles, its background (those of the screen of always)
        self.images = dict(self.menu.get('images') or {}) if isinstance(self.menu.get('images'), dict) else {}
        self.backdrop = self.menu.get('background')
        self.backdrop_before = self.backdrop
        # Type de jeu : its panels (the buttons of the menu, those at the bottom left aside)
        self.panels = [self.clean(button) for button in (self.menu.get('buttons') or []) if isinstance(button, dict)]
        self.panels_changed = False
        # Examples shown : the favorite players (three at most), else « Joueur 1 »...
        names = [player for player in str(screen.config.get_value('Favorites', 'firstnames') or '').split(',')
                 if player.strip()][:3]
        self.players = names or [f"{self.translate('Player')} {number}" for number in (1, 2, 3)]
        self.view = None
        self.defaults = self.default_places()
        places = cparcours.placed(screen, self.part, self.defaults)
        self.items = [{'button': self.element_button(place, looks), 'rect': pygame.Rect(places[place])}
                      for place in self.spec['elements'] if place not in self.hidden]
        self.selected = next((index for index, item in enumerate(self.items, 1) if item['button']['id'] == self.spec['first']), 1)

    # ------------------------------------------------------------------ the elements
    def element_button(self, place, looks=None):
        ''' An element as a button of the editor : a button of the screen with its name and its look saved '''
        button = {'id': place, 'text': self.spec['elements'][place]}
        look = (looks or {}).get(place)
        if place in self.spec['buttons'] and isinstance(look, dict):
            button.update(copy.deepcopy(look))
            button['id'] = place
        return button

    def make_view(self):
        ''' The screen drawn, at its places (the settings being edited : cparcours.EDITING) '''
        screen = self.screen
        if self.name == 'players':
            from include.cplayersscreen import PlayersScreen    # pylint: disable=import-outside-toplevel
            view = PlayersScreen(screen)
            view.journey = True
            return view
        if self.name == 'categories':
            from include.cparcourstype import TypeChoice    # pylint: disable=import-outside-toplevel
            buttons, everything = self.panel_buttons()
            view = TypeChoice(screen, buttons, everything)
            view.layout()
            return view
        if self.name == 'games':
            from include.cparcoursjeu import JourneyGameChoice    # pylint: disable=import-outside-toplevel
            games = list(screen.get_games_list('classic') or [])
            favorites = [str(entry.get('game', '')).replace('_', ' ') for entry in (screen.favorites().unnumbered() or [])
                         if isinstance(entry, dict)]
            view = JourneyGameChoice(screen, 'classic', games, favorites, len(self.players))
            view.selected_index = next((index for index, game in enumerate(games) if game == 'Cricket'), 0)
            view.layout()
            view.show(view.selected_index)
            return view
        from include.cparcoursoptions import JourneyOptionsChoice    # pylint: disable=import-outside-toplevel
        options = {}
        try:
            from games.classic import Cricket    # pylint: disable=import-outside-toplevel
            options = dict(Cricket.OPTIONS)
            saved = screen.config.config.get('game-Cricket') or {}
            options.update({key: value for key, value in dict(saved).items() if key in options})
        except Exception:    # pylint: disable=broad-except
            pass
        view = JourneyOptionsChoice(screen, options, 'Cricket', len(self.players))
        view.selected = 1 if len(options) > 1 else 0
        view.touch = {}
        view.layout()
        return view

    def current_view(self):
        '''
        The screen drawn, laid out again from what is being edited (made once ; Type de jeu : again, its
        panels may have changed)
        '''
        if self.view is None or self.name == 'categories':
            self.view = self.make_view()
        elif self.name != 'players':
            self.view.layout()
            if self.name == 'games':
                self.view.show(self.view.selected_index)
        return self.view

    def default_places(self):
        ''' The places of always of the elements, for the settings being edited (the column shown or not) '''
        with self.editing(rects=False):
            view = self.current_view()
            defaults = dict(view.journey_places() if self.name == 'players' else view.default_places())
            # (the column : where it is when shown, at the size being edited)
            defaults[COLUMN] = pygame.Rect(cparcours.Places(self.screen, True).column)
        return defaults

    def panel_buttons(self):
        ''' Type de jeu : the panels being edited (shown ones, all of them), with the number of their games '''
        screen = self.screen
        everything = []
        for button in self.panels:
            if button.get('footer') in screen.FOOTER_KINDS:
                everything.append(button)
                continue
            button = dict(button)
            try:
                result = str(self.menus.result(button) or '')
            except Exception:    # pylint: disable=broad-except
                result = ''
            if result in ('classic', 'fun', 'sport'):
                button['count'] = len(screen.get_games_list(result))
            elif result in ('favorites', 'favoris'):
                button['count'] = len(screen.favorites().unnumbered() or [])
            everything.append(button)
        return [button for button in everything if button.get('visible', True) is not False
                and button.get('footer') not in screen.FOOTER_KINDS], everything

    def places(self):
        return {item['button']['id']: item['rect'] for item in self.items}

    def buttons(self):
        ''' The buttons of the screen as they are being edited {place : look} '''
        looks = {}
        for item in self.items:
            place = item['button']['id']
            if place not in self.spec['buttons']:
                continue
            look = {key: copy.deepcopy(value) for key, value in item['button'].items()
                    if key != 'id' and not (key == 'text' and value == self.spec['elements'][place])}
            if look:
                looks[place] = look
        return looks

    def working_part(self, rects=True):
        ''' The part of the screen as it is being edited (its places exact while it is) '''
        given = {key: value for key, value in self.part.items() if key not in ('places', 'places_portrait', 'hidden', 'buttons')}
        if rects:
            given['places' if not self.portrait else 'places_portrait'] = self.place_parts()
        hidden = sorted(self.hidden - {COLUMN})
        if hidden or self.hidden_always():
            given['hidden'] = hidden
        looks = self.buttons()
        if looks:
            given['buttons'] = looks
        return given

    def hidden_always(self):
        ''' Elements taken off the screen of always (Qui joue ?) : « nothing hidden » is then written (cparcours.saved_part) '''
        return self.name == 'players' and bool(self.menu.get('hidden'))

    def place_parts(self):
        ''' The places which differ from those of always, in parts of the screen '''
        width, height = self.size
        moved = {}
        for item in self.items:
            place, rect = item['button']['id'], item['rect']
            if place != COLUMN and (place not in self.defaults or rect != self.defaults[place]):
                moved[place] = {'x': rect.x / width, 'y': rect.y / height, 'width': rect.width / width,
                                'height': rect.height / height}
        return moved

    def editing(self, rects=True):
        ''' The screens drawn from what is being edited while it lasts (a context) '''
        editor = self

        class Editing:
            def __enter__(self):
                self.before = dict(cparcours.EDITING)
                cparcours.EDITING.clear()
                cparcours.EDITING['journey'] = editor.shared
                cparcours.EDITING[editor.name] = editor.working_part(rects) if hasattr(editor, 'items') else editor.part
                # The steps of the column : those of a journey under way (examples)
                self.journey = getattr(editor.screen, 'journey', None)
                editor.screen.journey = {'players': list(editor.players), 'category': 'classic', 'game': 'Cricket',
                                         'shown': set()}
                return self

            def __exit__(self, *args):
                cparcours.EDITING.clear()
                cparcours.EDITING.update(self.before)
                if self.journey is None:
                    try:
                        del editor.screen.journey
                    except AttributeError:
                        pass
                else:
                    editor.screen.journey = self.journey
                return False
        return Editing()

    def button_name(self, button):
        place = button.get('id')
        if place in self.spec['buttons']:
            return self.screen.lang.translate(self.screen.button_text(button))
        if place in self.spec['elements']:
            return self.translate(self.spec['elements'][place])
        # A panel of Type de jeu
        return self.screen.lang.translate(self.screen.button_text(button))

    def editable(self, item):
        # Only the buttons get the look of another
        return item['button'].get('id') in self.spec['buttons']

    def help_text(self):
        key = {'move': 'editor-help-move', 'resize': 'editor-help-resize'}.get(self.mode, 'editor-help-select')
        text = f"{self.translate(self.spec['title'])} · {self.translate(key).replace('{step}', self.step_text())}"
        if self.portrait:
            text = f"{text} · {self.translate('choice-editor-portrait')}"
        return text

    # ------------------------------------------------------------------ drawing
    def draw(self, update=True):
        '''
        The screen as it will be, the element chosen framed (green, gold while it is moved or resized) with
        its handles, the names of the elements, the guides of the snapping, the bar of the keys
        '''
        screen = self.screen
        started = time.perf_counter()
        chosen = self.items[self.selected - 1]['button']['id'] if 1 <= self.selected <= len(self.items) else None
        # (a colour of a button being chosen : the button drawn as chosen)
        focus = chosen if self.forced_state == 'selected' else None
        with self.editing():
            view = self.current_view()
            if self.name == 'players':
                from include.cplayersscreen import ADD, ROBOT, BACK, SHAKE, FINAL    # pylint: disable=import-outside-toplevel
                places = dict(self.defaults)
                places.update(self.places())
                items = list(range(1, len(self.players) + 1)) + [ADD, ROBOT]
                view.draw_screen(self.players, {}, items, {'back': BACK, 'shake': SHAKE, 'final': FINAL}.get(focus), 1, False,
                                 'game', False, places=places, images=self.images, hidden=self.hidden,
                                 background=self.backdrop, buttons=self.buttons())
            elif self.name == 'categories':
                view.focus = 'back' if focus == 'back' else 'list'
                view.draw(update=False)
            elif self.name == 'games':
                view.focus = focus if focus in ('back', 'choose') else 'list'
                view.draw(view.selected_index, update=False)
            else:
                view.focus = focus if focus in self.spec['buttons'] else 'list'
                view.draw(update=False)
        if 1 <= self.selected <= len(self.items):
            rect = self.items[self.selected - 1]['rect']
            colour = screen.colorset['menu-ok'] if self.mode == 'select' else cmenueditor.MOVING
            pygame.draw.rect(screen.screen, colour, rect.inflate(8, 8), 3 if self.mode == 'select' else 5)
            if self.mode != 'move':
                self.draw_handles(rect)
        self.draw_guides()
        self.help_bar()
        if update:
            screen.update_screen()
        screen.logs.debug(f"Journey editor : drawn in {(time.perf_counter() - started) * 1000:.0f} ms")

    # ------------------------------------------------------------------ the menu of the editor
    def editor_menu(self):
        '''
        Retour (or the button Menu), as for the other screens : save, leave without saving, put back, everything
        back to its place, the snapping, the background (Qui joue ? : its own ; the others : the decor of the
        journey and its veil), the presentation of the choice of a game (back : the editor again)
        '''
        from include import cparcoursreglages    # pylint: disable=import-outside-toplevel
        translate = self.translate
        initial = 'save' if self.changed or getattr(self, 'presentation_changed', False) else 'quit'
        while True:
            items = [{'id': 'save', 'action': 'save', 'text': 'editor-save-quit'},
                     {'id': 'quit', 'action': 'quit', 'text': 'editor-quit'}]
            if self.hidden:
                items.append({'id': 'putback', 'action': 'putback', 'text': 'players-editor-put-back'})
            items += [{'id': 'reset', 'action': 'reset', 'text': 'choice-editor-reset-all'},
                      {'id': 'snap', 'action': 'snap', 'text': 'editor-snap', 'value': self.snap},
                      {'id': 'background', 'action': 'background', 'text': 'editor-background',
                       'value': self.backdrop_name(self.backdrop) if self.name == 'players'
                       else translate(f"journey-decor-{self.settings()['decor']}")}]
            presentation = cparcoursreglages.presentation_item(self)
            if presentation is not None:
                items.append(presentation)
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'editor-continue', 'footer': 'left', 'shortcut': 'escape'}
            title = f"{translate('editor-title')} : {translate(self.spec['title'])}"
            choice = self.screen.run_menu('editor_menu', items + [back], items + [back], title=title,
                                          initial=initial).get('id')
            initial = choice
            if choice == 'snap':
                self.snap = not self.snap
                continue
            if choice == 'background':
                if self.name == 'players':
                    self.choose_backdrop()
                else:
                    self.background_menu()
                continue
            if choice == 'presentation':
                if cparcoursreglages.choose_presentation(self) == 'switch':
                    return 'switch'
                continue
            if choice == 'reset':
                self.reset_all()
                return None
            if choice == 'putback':
                self.put_back()
                return None
            return choice

    def background_menu(self):
        '''
        The background of Type de jeu, Choix du jeu and Options du jeu : the decor (the image of the game, the
        background of the theme, an image chosen, none) and the strength of the veil over it, seen at once
        '''
        translate = self.translate
        initial = None
        while True:
            settings = self.settings()
            items = [{'id': 'decor', 'action': 'decor', 'text': 'journey-setting-decor', 'shortcut': 'F1',
                      'value': translate(f"journey-decor-{settings['decor']}")},
                     {'id': 'veil', 'action': 'veil', 'text': 'journey-editor-veil', 'shortcut': 'F2',
                      'value': f"{settings['veil']} %"}]
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back],
                                          title=translate('editor-background'), initial=initial).get('id')
            initial = choice
            if choice == 'decor':
                self.choose_decor()
            elif choice == 'veil':
                self.choose_veil()
            else:
                return

    def settings(self):
        with self.editing():
            return cparcours.settings(self.screen)

    def refresh_defaults(self):
        '''
        The places of always again (the column shown or hidden) : the elements left at theirs follow
        '''
        before = self.defaults
        self.defaults = self.default_places()
        for item in self.items:
            place = item['button']['id']
            if place in before and item['rect'] == before[place] and place in self.defaults:
                item['rect'] = pygame.Rect(self.defaults[place])

    def sync_column(self):
        '''
        The column of the steps taken off or put back : said for the 4 screens, the elements left at their
        places of always follow (the contents wider without it)
        '''
        if COLUMN in self.hidden:
            self.shared['column'] = False
        else:
            self.shared.pop('column', None)
        self.refresh_defaults()

    def reset_all(self):
        ''' The elements back to their places, put back, the buttons with their look of always '''
        self.hidden = set()
        for portrait in (False, True):
            self.shared.pop(cparcours.column_size_key(portrait), None)
        self.sync_column()
        self.items = [{'button': self.element_button(place), 'rect': pygame.Rect(self.defaults[place])}
                      for place in self.spec['elements']]
        self.selected = next((index for index, item in enumerate(self.items, 1) if item['button']['id'] == self.spec['first']), 1)
        self.changed = True

    def put_back(self):
        values = [[place, self.translate(self.spec['elements'][place])] for place in self.spec['removable'] if place in self.hidden]
        values.append(['escape', self.translate('back')])
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16, values)
        if chosen in self.hidden:
            self.hidden.discard(chosen)
            if chosen == COLUMN:
                self.sync_column()
            self.items.append({'button': self.element_button(chosen), 'rect': pygame.Rect(self.defaults[chosen])})
            self.selected = len(self.items)
            self.changed = True

    def arrow(self, direction):
        '''
        The element an arrow goes to, as drawn ; the column of the steps (beside all the rows, read with the
        first one only) : left from an element with none on its left (up from one with none above, standing)
        '''
        rects = self.rects()
        chosen = self.screen.move_selection(rects, self.selected, direction)
        column = next((index for index, item in enumerate(self.items, 1) if item['button']['id'] == COLUMN), None)
        if column is None or self.selected == column or direction != ('up' if self.portrait else 'left'):
            return chosen
        axis = 1 if self.portrait else 0
        if chosen is None or chosen == self.selected or rects[chosen][axis] >= rects[self.selected][axis]:
            return column
        return chosen

    def column_chosen(self):
        return self.mode != 'zone' and 1 <= self.selected <= len(self.items) and \
            self.items[self.selected - 1]['button']['id'] == COLUMN

    def drag(self, start, handle):
        '''
        The column of the steps stays on its side : only its handles change its size. Dragged whole : nothing
        moves, but it was a drag until the button is released (not a click : its menu opened under the mouse)
        '''
        if handle is not None or not self.column_chosen():
            return super().drag(start, handle)
        touch = getattr(self.screen.rpi, 'last_input_touch', False)
        moved = False
        while True:
            positions, released = self.pointer_events()
            if positions and (abs(positions[-1][0] - start[0]) > 3 or abs(positions[-1][1] - start[1]) > 3):
                moved = True
            if released or (not touch and not pygame.mouse.get_pressed()[0]):
                return moved
            pygame.time.wait(10)

    def stretched(self, rect, handle, delta_x, delta_y):
        '''
        The column of the steps : only its width (the height of the band standing) changes, kept between the
        smallest and the biggest ; the elements left at their places of always follow it
        '''
        if not self.column_chosen():
            return super().stretched(rect, handle, delta_x, delta_y)
        part_x, part_y = cmenueditor.HANDLES[handle]
        unit = cparcours.Places(self.screen, False).unit
        usual, smallest, biggest = cparcours.COLUMN_SIZES[self.portrait]
        # (its free side : the right one, the bottom one standing ; the other sides do nothing)
        if self.portrait:
            edge = rect.bottom + delta_y if part_y == 1 else rect.bottom
        else:
            edge = rect.right + delta_x if part_x == 1 else rect.right
        size = max(smallest, min(biggest, int(round(edge / unit))))
        self.set_column_size(None if size == usual else size)
        return pygame.Rect(self.defaults[COLUMN])

    def set_column_size(self, size):
        ''' The size of the column chosen (None : that of always), the places of always again '''
        key = cparcours.column_size_key(self.portrait)
        if self.shared.get(key) == size:
            return
        if size is None:
            self.shared.pop(key, None)
        else:
            self.shared[key] = size
        self.changed = True
        self.refresh_defaults()

    def choose_decor(self):
        ''' The decor : the image of the game, the background of the theme, an image chosen, none '''
        translate = self.translate
        current = self.settings()['decor']
        values = [[decor, translate(f'journey-decor-{decor}')] for decor in cparcours.DECORS]
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16, values, navigate=current)
        if chosen not in cparcours.DECORS:
            return
        if chosen == 'image':
            extra = [('back', translate('back'))]
            image = self.choose_image(translate('journey-editor-decor-image'), self.shared.get('image') or None, extra, 'journey')
            if image in (None, 'back'):
                return
            self.shared['image'] = image
        self.shared['decor'] = chosen
        self.changed = True

    def choose_veil(self):
        ''' The strength of the veil over the decor (0 : the decor as it is) '''
        current = self.settings()['veil']
        values = [[str(value), f'{value} %'] for value in VEILS]
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16, values, navigate=str(current))
        if chosen in [value for value, _ in values]:
            self.shared['veil'] = int(chosen)
            self.changed = True

    # ------------------------------------------------------------------ the menu of an element
    def button_actions(self):
        '''
        The element chosen : moved, resized, back to its place, taken off ; a button : its name and look ; the
        panels of Type de jeu ; the tiles of Qui joue ? : their images ; the column of the steps : taken off
        '''
        item = self.items[self.selected - 1]
        place = item['button']['id']
        button = item['button']
        is_button = place in self.spec['buttons']
        choice = None
        while True:
            items = [{'id': 'move', 'action': 'move', 'text': 'editor-move'}] if place != COLUMN else []
            items += [{'id': 'resize', 'action': 'resize', 'text': 'editor-resize'},
                      {'id': 'reset', 'action': 'reset', 'text': 'choice-editor-reset-one'}]
            if place in self.spec['removable']:
                items.append({'id': 'delete', 'action': 'delete', 'text': 'editor-delete'})
            if place == 'panels':
                items.append({'id': 'panels', 'action': 'panels', 'text': 'journey-editor-panels-edit'})
            if place == 'tiles' and self.name == 'players':
                items += [{'id': f'image:{image}', 'action': f'image:{image}', 'text': text,
                           'value': self.players_image_text(image)} for image, text in PLAYERS_IMAGES.items()]
            if is_button:
                items += [{'id': 'name', 'action': 'name', 'text': 'editor-name', 'value': self.button_name(button)},
                          {'id': 'shape', 'action': 'shape', 'text': 'editor-shape', 'value': self.shape_text(button)},
                          {'id': 'shadow', 'action': 'shadow', 'text': 'editor-shadow', 'value': self.shadow_text(button)},
                          {'id': 'icon', 'action': 'icon', 'text': 'editor-icon', 'value': self.icon_text(button)}]
                items += [{'id': state, 'action': state, 'text': f'editor-image-{state}',
                           'value': self.state_image_text(button, state)} for state in cmenueditor.STATES if state != 'disabled']
                items += [{'id': f'color-{state}', 'action': f'color-{state}', 'text': f'editor-color-{state}',
                           'value': self.color_text(button, state)} for state in cmenueditor.COLOR_STATES]
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back], title=self.button_name(button),
                                          initial=choice, columns=2 if len(items) > 6 else None).get('id')
            if str(choice).startswith('image:'):
                self.choose_players_image(str(choice)[len('image:'):])
                continue
            if choice == 'panels':
                self.panels_menu()
                continue
            look = self.look_of(choice) if is_button else None
            if look is not None:
                before = copy.deepcopy(button)
                if choice == 'shape':
                    self.shape(item)
                elif choice == 'shadow':
                    self.shadow(item)
                elif choice == 'icon':
                    self.choose_icon(button)
                elif choice in cmenueditor.STATES:
                    self.choose_state_image(button, choice)
                else:
                    self.choose_color(button, str(choice)[len('color-'):])
                if button != before:
                    self.changed = True
                    self.offer_to_all(item, look)
                continue
            if is_button and choice == 'name':
                before = copy.deepcopy(button)
                self.rename(button)
                if button != before:
                    self.changed = True
                continue
            if choice in ('move', 'resize'):
                self.mode = choice
                # (the column : by the handle of its free side, the bottom one standing, else the right one)
                self.handle = (5 if self.portrait else 3) if place == COLUMN else 4
            elif choice == 'reset':
                if place == COLUMN:
                    self.set_column_size(None)
                item['rect'] = pygame.Rect(self.defaults[place])
                self.changed = True
            elif choice == 'delete' and self.screen.ask_yes_no(self.translate('editor-delete-button')
                                                               .replace('{name}', self.button_name(button)), default_no=True):
                self.hidden.add(place)
                del self.items[self.selected - 1]
                self.selected = max(1, min(self.selected, len(self.items)))
                if place == COLUMN:
                    self.sync_column()
                self.changed = True
            return

    def default_icon(self, button):
        # (the buttons of the journey have no icon of their own)
        return None

    def players_image_text(self, image):
        path = self.images.get(image)
        return os.path.basename(str(path)) if path else self.translate('editor-image-default')

    def choose_players_image(self, image):
        ''' An image of the tiles of Qui joue ? chosen in the explorer, or the one of the game again '''
        extra = [('default', self.translate('editor-image-default'))]
        chosen = self.choose_image(self.translate(PLAYERS_IMAGES[image]), self.images.get(image), extra, 'players')
        if chosen is None:
            return
        if chosen == 'default':
            self.images.pop(image, None)
        else:
            self.images[image] = chosen
        self.changed = True

    # ------------------------------------------------------------------ the panels of Type de jeu
    def panels_menu(self):
        ''' The panels of Type de jeu : one chosen, its menu '''
        initial = None
        while True:
            items = []
            for index, button in enumerate(self.panels):
                if button.get('footer') in self.screen.FOOTER_KINDS:
                    continue
                shown = button.get('visible', True) is not False
                items.append({'id': f'panel:{index}', 'action': f'panel:{index}', 'text': self.button_name(button),
                              'value': self.translate('journey-editor-panel-shown' if shown else 'journey-editor-panel-hidden')})
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back],
                                          title=self.translate('journey-editor-panels'), initial=initial).get('id')
            if not str(choice).startswith('panel:'):
                return
            index = self.panel_actions(int(str(choice)[len('panel:'):]))
            initial = f'panel:{index}'

    def panel_actions(self, index):
        '''
        A panel : its image, its logo, its name, its description, shown or not, moved before or after the
        others. Its place in the list after
        '''
        translate = self.translate
        choice = None
        while True:
            button = self.panels[index]
            shown = button.get('visible', True) is not False
            items = [{'id': 'image', 'action': 'image', 'text': 'journey-editor-panel-image', 'value': self.panel_image_text(button)},
                     {'id': 'logo', 'action': 'logo', 'text': 'journey-editor-panel-logo', 'value': self.panel_logo_text(button)},
                     {'id': 'name', 'action': 'name', 'text': 'editor-name', 'value': self.button_name(button)},
                     {'id': 'description', 'action': 'description', 'text': 'journey-editor-panel-description',
                      'value': self.panel_description(button)},
                     {'id': 'shown', 'action': 'shown', 'text': 'journey-editor-panel-visible', 'value': shown},
                     {'id': 'earlier', 'action': 'earlier', 'text': 'journey-editor-panel-earlier'},
                     {'id': 'later', 'action': 'later', 'text': 'journey-editor-panel-later'}]
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'back', 'footer': 'left', 'shortcut': 'escape'}
            choice = self.screen.run_menu('editor_button', items + [back], items + [back], title=self.button_name(button),
                                          initial=choice).get('id')
            before = copy.deepcopy(self.panels)
            if choice == 'image':
                self.choose_panel_image(button, 'image', translate('journey-editor-panel-image'))
            elif choice == 'logo':
                self.choose_panel_image(button, 'logo', translate('journey-editor-panel-logo'))
            elif choice == 'name':
                self.rename(button)
            elif choice == 'description':
                self.write_description(button)
            elif choice == 'shown':
                if shown:
                    button['visible'] = False
                else:
                    button.pop('visible', None)
            elif choice in ('earlier', 'later'):
                index = self.move_panel(index, -1 if choice == 'earlier' else 1)
            else:
                return index
            if self.panels != before:
                self.panels_changed = True
                self.changed = True

    def move_panel(self, index, direction):
        ''' A panel before or after the next one (those at the bottom left where they are) '''
        order = [number for number, button in enumerate(self.panels) if button.get('footer') not in self.screen.FOOTER_KINDS]
        position = order.index(index)
        other = position + direction
        if not 0 <= other < len(order):
            return index
        there = order[other]
        self.panels[index], self.panels[there] = self.panels[there], self.panels[index]
        return there

    def panel_image_text(self, button):
        return os.path.basename(str(button['image'])) if button.get('image') else self.translate('editor-image-default')

    def panel_logo_text(self, button):
        return os.path.basename(str(button['logo'])) if button.get('logo') else self.translate('editor-image-none')

    def panel_description(self, button):
        description = button.get('description')
        if isinstance(description, dict):
            language = str(self.screen.config.get_value('SectionGlobals', 'locale', False) or 'en')[:2]
            description = description.get(language) or description.get('en') or next(iter(description.values()), '')
        return self.translate(str(description)) if description else ''

    def choose_panel_image(self, button, key, title):
        '''
        The image (or the logo) of a panel : chosen in the explorer, or the one the game gives (image : the
        one of its kind of games ; logo : the one of origin)
        '''
        original = self.original_panel(button)
        extra = [('default', self.translate('editor-image-default'))]
        chosen = self.choose_image(title, cparcours.picture_file(self.screen, button.get(key)) if key == 'image'
                                   else cparcours.logo_file(self.screen, button.get(key)), extra, 'journey')
        if chosen is None:
            return
        if chosen == 'default':
            if original.get(key):
                button[key] = original[key]
            else:
                button.pop(key, None)
        else:
            button[key] = chosen

    def original_panel(self, button):
        ''' The panel as the game gives it (menus/defaults.yaml), {} : not one of the game '''
        ident = self.menus.button_id(button)
        for found in game_default('categories', 'buttons') or []:
            if isinstance(found, dict) and self.menus.button_id(found) == ident:
                return found
        return {}

    def write_description(self, button):
        '''
        The description of a panel, typed : in the language of the borne (the others keep theirs) ; empty :
        the one of the game
        '''
        screen = self.screen
        before = self.panel_description(button)
        typed = screen.input_value_item('string', before, 0, 120, text='journey-editor-panel-description')
        if typed in ('escape', False, None) or str(typed) == before:
            return
        typed = str(typed).strip()
        if not typed:
            original = self.original_panel(button)
            if original.get('description'):
                button['description'] = original['description']
            else:
                button.pop('description', None)
            return
        language = str(screen.config.get_value('SectionGlobals', 'locale', False) or 'en')[:2]
        text = button.get('description')
        names = dict(text) if isinstance(text, dict) else {code: str(text or '') for code in screen.LANGUAGES}
        names[language] = typed
        button['description'] = typed if all(value == typed for value in names.values()) else names

    # ------------------------------------------------------------------ the loop
    def run(self):
        try:
            return super().run()
        finally:
            cparcours.EDITING.clear()
            # (the drawings made while it ran : not those of the screens)
            cparcours.DRAWN.clear()
            cparcours.PENDING.clear()

    def loop(self):
        ''' The loop of the editor ; Enregistrer et quitter or Quitter in the menu of an element too '''
        self.done = None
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
                self.selected = self.arrow(direction)
                continue
            if self.key_in(key, 'back') or key == 'menu':
                choice = self.editor_menu()
                if choice == 'switch':
                    # Another presentation : its editor (include/cparcoursreglages.py)
                    return None
                if choice == 'save' and self.save():
                    return True
                if choice == 'quit' and self.give_up():
                    return False
                continue
            if self.key_in(key, 'validate') and 1 <= self.selected <= len(self.items):
                self.button_actions()

    # ------------------------------------------------------------------ saving
    def save(self):
        '''
        What differs from the game written in the menus of the theme : the settings of the 4 screens, the
        part of this screen (for the orientation of the screen), its panels, its images and background.
        True : written
        '''
        screen = self.screen
        path = self.file_path()
        width, height = self.size
        moved = {}
        for item in self.items:
            place, rect = item['button']['id'], item['rect']
            if place != COLUMN and (place not in self.defaults or rect != self.defaults[place]):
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
            # The settings of the 4 screens : only those which differ from the game
            journey = menus.get('journey') if isinstance(menus.get('journey'), dict) else {}
            for key, always in (('column', True), ('decor', 'game'), ('image', None), ('veil', 100),
                                ('column_size', cparcours.COLUMN_SIZES[False][0]),
                                ('column_size_portrait', cparcours.COLUMN_SIZES[True][0])):
                value = self.shared.get(key)
                default = game_default('journey', key)
                default = always if default is None else default
                if value is None or value == default or value == {}:
                    journey.pop(key, None)
                else:
                    journey[key] = copy.deepcopy(value)
            if journey:
                menus['journey'] = journey
            else:
                menus.pop('journey', None)
            # The part of this screen
            menu = menus.get(self.name) if isinstance(menus.get(self.name), dict) else {}
            part = menu.get('journey') if isinstance(menu.get('journey'), dict) else {}
            for key, value in ((f'places{suffix}', moved), ('hidden', sorted(self.hidden - {COLUMN})), ('buttons', self.buttons())):
                if value or (key == 'hidden' and self.hidden_always()):
                    part[key] = value
                else:
                    part.pop(key, None)
            if part:
                menu['journey'] = part
            else:
                menu.pop('journey', None)
            if self.name == 'players':
                if self.images:
                    menu['images'] = self.images
                else:
                    menu.pop('images', None)
                if getattr(self, 'backdrop_all', False):
                    cmenueditor.background_for_all(content, self.backdrop)
                elif self.backdrop != self.backdrop_before:
                    if self.backdrop is None:
                        menu.pop('background', None)
                    else:
                        menu['background'] = self.backdrop
            if self.name == 'categories' and self.panels_changed:
                menu['buttons'] = self.panels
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
            screen.logs.info(f"Menus : journey {self.name} saved by the editor in {path}")
        except Exception as error:    # pylint: disable=broad-except
            screen.logs.error(f"Menus : journey {self.name} not saved ({error})")
            screen.message([self.translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
            return False
        screen.menus_read = None
        screen.menu_backgrounds.clear()
        screen.menu_composites.clear()
        screen.message([self.translate('editor-saved')], 1500, None, 'middle', 'big')
        return True
