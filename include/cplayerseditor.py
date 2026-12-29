"""
Modifier les écrans > Boutons et raccourcis > Choix des joueurs : the screen of the players
(include/cplayersscreen.py) drawn as it is, edited as the other screens of Boutons et raccourcis (the
editor of include/cmenueditor.py : the same keys, mouse, finger, handles, snapping, steps, menus) :
its elements moved and resized (Manches, Mode, the zone of the tiles, Retour, Mélanger, Continuer) and
its images changed (the button to take a player out, the tiles Ajouter un joueur and Ajouter un robot).

Saved in the menus of the theme (themes/<theme>/menu/menus.yaml, the file before kept as .bak) :
    menus:
      players:
        places: {tiles: {x: 0.15, y: 0.18, width: 0.75, height: 0.66}, ...}   (parts of the screen)
        images: {remove: images/players/croix.png, ...}                    (as the menus write them)
        hidden: [sets, mode, stats, shake]                                   (taken off the screen)
        buttons: {final: {shape: round, selected: {background: {color: ...}}}, ...}
                                     (Retour, Mélanger, Continuer : their name and look, as the
                                     buttons of the menus : shape, shadow, icon, images, colours)
        background: {image: ..., fit: cover}                                 (its own background)
Only what differs from the game is written ; the colours and the shapes of the tiles : Personnaliser le
thème > Tuiles des joueurs.
"""

import copy
import os
import shutil
import time

import pygame

from include import cmenueditor, cmenustyle
from include.cplayersscreen import ADD, IMAGES, PLACES, REMOVABLE, ROBOT, PlayersScreen

try:
    import yaml
except ImportError:
    yaml = None

# The names of the elements and of the images
NAMES = {'sets': 'sets', 'mode': 'mode', 'stats': 'players-stats', 'tiles': 'players-editor-tiles', 'back': 'back', 'shake': 'shake',
         'final': 'continue'}
IMAGE_NAMES = {'remove': 'players-editor-image-remove', 'add_player': 'players-editor-image-add-player',
               'add_robot': 'players-editor-image-add-robot'}
# The buttons at the bottom : a name and a look of their own (as the buttons of the menus)
FOOTER = ('back', 'shake', 'final')


class PlayersEditor(cmenueditor.Editor):
    '''
    The editor of the screen of the players : the editor of the menus with the elements of this screen
    as its buttons (its loop, keys, mouse, handles, snapping and steps kept)
    '''

    def __init__(self, screen, name='players', keys=None):    # pylint: disable=super-init-not-called
        # (the editor of a menu reads the buttons of a menu of the files : here, the elements of the screen)
        self.screen = screen
        self.name = name
        self.keys = keys
        self.menus = screen.menus()
        self.menu = self.menus.menu(name)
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
        self.view = PlayersScreen(screen)
        part = self.view.menu_part()
        self.images = dict(part.get('images') or {}) if isinstance(part.get('images'), dict) else {}
        self.defaults = self.view.default_places()
        places = self.view.places()
        self.hidden = self.view.hidden()
        looks = part.get('buttons') if isinstance(part.get('buttons'), dict) else {}
        self.items = [{'button': self.footer_button(place, looks), 'rect': pygame.Rect(places[place])} for place in PLACES
                      if place not in self.hidden]
        self.version_shown = False
        self.title_value = None
        self.title_shown = False
        self.selected = next(index for index, item in enumerate(self.items, 1) if item['button']['id'] == 'tiles')
        # Its background : its own, else the one of all the screens (defaults), else the theme
        self.backdrop = self.menu.get('background')
        self.backdrop_before = self.backdrop
        # Players shown : the favorites (three at most), else examples
        names = [player for player in str(screen.config.get_value('Favorites', 'firstnames') or '').split(',') if player.strip()][:3]
        self.players = names or [f"{self.translate('Player')} {number}" for number in (1, 2, 3)]

    def places(self):
        return {item['button']['id']: item['rect'] for item in self.items}

    @staticmethod
    def footer_button(place, looks=None):
        '''
        An element as a button of the editor : Retour, Mélanger, Continuer with their name and look
        saved
        '''
        button = {'id': place, 'text': NAMES[place]}
        look = (looks or {}).get(place)
        if place in FOOTER and isinstance(look, dict):
            button.update(copy.deepcopy(look))
            button['id'] = place
        return button

    def buttons(self):
        '''
        The buttons at the bottom as they are being edited {place : button}
        '''
        return {item['button']['id']: item['button'] for item in self.items if item['button']['id'] in FOOTER}

    def button_name(self, button):
        if button.get('id') in FOOTER:
            return self.screen.lang.translate(self.screen.look_text(button, NAMES[button['id']]))
        return self.translate(NAMES.get(button.get('id'), ''))

    @staticmethod
    def editable(item):
        # Only the buttons at the bottom get the look of another (not the tiles, Manches, Mode)
        return item['button'].get('id') in FOOTER

    def help_text(self):
        key = {'move': 'editor-help-move', 'resize': 'editor-help-resize'}.get(self.mode, 'editor-help-select')
        return f"{self.translate('editor-screen-players')} · {self.translate(key).replace('{step}', self.step_text())}"

    # ------------------------------------------------------------------ drawing
    def draw(self, update=True):
        '''
        The screen of the players as it will be, the element chosen framed (green, gold while it is
        moved or resized) with its handles, the guides of the snapping, the bar of the keys
        '''
        screen = self.screen
        started = time.perf_counter()
        items = list(range(1, len(self.players) + 1)) + [ADD, ROBOT]
        places = dict(self.defaults)
        places.update(self.places())
        self.view.draw_screen(self.players, {}, items, None, 1, False, 'game', False, places=places, images=self.images,
                              hidden=self.hidden, background=self.backdrop, buttons=self.buttons())
        if 1 <= self.selected <= len(self.items):
            rect = self.items[self.selected - 1]['rect']
            color = screen.colorset['menu-ok'] if self.mode == 'select' else cmenueditor.MOVING
            pygame.draw.rect(screen.screen, color, rect.inflate(8, 8), 3 if self.mode == 'select' else 5)
            if self.mode != 'move':
                self.draw_handles(rect)
        self.draw_guides()
        self.help_bar()
        if update:
            screen.update_screen()
        screen.logs.debug(f"Players editor : drawn in {(time.perf_counter() - started) * 1000:.0f} ms")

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
            if self.hidden:
                # Manches, Mode or Mélanger taken off : put back
                items.append({'id': 'putback', 'action': 'putback', 'text': 'players-editor-put-back'})
            items += [{'id': 'reset', 'action': 'reset', 'text': 'players-editor-reset-all'},
                      {'id': 'snap', 'action': 'snap', 'text': 'editor-snap', 'value': self.snap},
                      {'id': 'background', 'action': 'background', 'text': 'editor-background',
                       'value': self.backdrop_name(self.backdrop)}]
            for number, entry in enumerate(items, 1):
                entry['shortcut'] = f'F{number}'
            back = {'id': 'back', 'action': 'back', 'text': 'editor-continue', 'footer': 'left', 'shortcut': 'escape'}
            title = f"{self.translate('editor-title')} : {self.translate('editor-screen-players')}"
            choice = self.screen.run_menu('editor_menu', items + [back], items + [back], title=title,
                                          initial=initial).get('id')
            if choice == 'snap':
                self.snap = not self.snap
                initial = 'snap'
                continue
            if choice == 'reset':
                self.hidden = set()
                self.items = [{'button': self.footer_button(place), 'rect': pygame.Rect(self.defaults[place])}
                              for place in PLACES]
                self.selected = PLACES.index('tiles') + 1
                self.images = {}
                self.view.surfaces.clear()
                self.changed = True
                return None
            if choice == 'background':
                self.choose_backdrop()
                return None
            if choice == 'putback':
                self.put_back()
                return None
            return choice

    def button_actions(self):
        '''
        The element chosen : moved, resized, back to its place ; the zone of the tiles : its images too
        '''
        item = self.items[self.selected - 1]
        place = item['button']['id']
        choice = None
        while True:
            items = [{'id': 'move', 'action': 'move', 'text': 'editor-move'},
                     {'id': 'resize', 'action': 'resize', 'text': 'editor-resize'},
                     {'id': 'reset', 'action': 'reset', 'text': 'players-editor-reset-one'}]
            if place in REMOVABLE:
                items.append({'id': 'delete', 'action': 'delete', 'text': 'editor-delete'})
            if place == 'tiles':
                items += [{'id': f'image:{image}', 'action': f'image:{image}', 'text': IMAGE_NAMES[image],
                           'value': self.image_text(image)} for image in IMAGES]
            button = item['button']
            footer = place in FOOTER
            if footer:
                # Retour, Mélanger, Continuer : their name and look, as the buttons of the menus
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
            choice = self.screen.run_menu('editor_button', items + [back], items + [back],
                                          title=self.button_name(item['button']), initial=choice,
                                          columns=2 if footer else None).get('id')
            if str(choice).startswith('image:'):
                self.choose_players_image(str(choice)[len('image:'):])
                continue
            look = self.look_of(choice) if footer else None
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
            if footer and choice == 'name':
                before = copy.deepcopy(button)
                self.rename(button)
                if button != before:
                    self.changed = True
                continue
            if choice in ('move', 'resize'):
                self.mode = choice
                self.handle = 4
            elif choice == 'reset':
                item['rect'] = pygame.Rect(self.defaults[place])
                self.changed = True
            elif choice == 'delete' and self.screen.ask_yes_no(self.translate('editor-delete-button')
                                                               .replace('{name}', self.button_name(item['button'])),
                                                               default_no=True):
                self.hidden.add(place)
                del self.items[self.selected - 1]
                self.selected = max(1, min(self.selected, len(self.items)))
                self.changed = True
            return

    def put_back(self):
        '''
        Manches, Mode or Mélanger taken off : one put back where it was
        '''
        values = [[place, self.translate(NAMES[place])] for place in REMOVABLE if place in self.hidden]
        values.append(['escape', self.translate('back')])
        chosen = self.screen.dropdown(self.screen.res['x'] * 6 / 16, 3 * self.screen.res_y_16, values)
        if chosen in self.hidden:
            self.hidden.discard(chosen)
            self.items.append({'button': {'id': chosen, 'text': NAMES[chosen]}, 'rect': pygame.Rect(self.defaults[chosen])})
            self.selected = len(self.items)
            self.changed = True

    def image_text(self, image):
        path = self.images.get(image)
        if not path:
            return self.translate('editor-image-default')
        return os.path.basename(str(path))

    def choose_players_image(self, image):
        '''
        An image chosen in the explorer (copied in ~/.raspydarts/images/players if it is elsewhere), or
        the one of the game again
        '''
        extra = [('default', self.translate('editor-image-default'))]
        chosen = self.choose_image(self.translate(IMAGE_NAMES[image]), self.images.get(image), extra, 'players')
        if chosen is None:
            return
        if chosen == 'default':
            self.images.pop(image, None)
        else:
            self.images[image] = chosen
        self.view.surfaces.clear()
        self.changed = True

    # ------------------------------------------------------------------ saving
    def save(self):
        '''
        The places which differ from the game and the images chosen written in the menus of the theme.
        True : written
        '''
        screen = self.screen
        path = self.file_path()
        width, height = self.size
        places = {}
        from include import cmenueditor as editor    # pylint: disable=import-outside-toplevel
        for item in self.items:
            place, rect = item['button']['id'], item['rect']
            if rect != self.defaults[place]:
                places[place] = {'x': round(rect.x / width, 4), 'y': round(rect.y / height, 4),
                                 'width': round(rect.width / width, 4), 'height': round(rect.height / height, 4)}
        try:
            if yaml is None or path is None:
                raise RuntimeError('no PyYAML or no theme')
            content = {}
            if os.path.isfile(path):
                with open(path, encoding='utf-8') as file:
                    content = yaml.safe_load(file) or {}
            menus = content.setdefault('menus', {})
            menu = menus.get(self.name) if isinstance(menus.get(self.name), dict) else {}
            # Retour, Mélanger, Continuer : what they have of their own (a name other than theirs, a look)
            looks = {}
            for place, button in self.buttons().items():
                look = {key: copy.deepcopy(value) for key, value in button.items()
                        if key != 'id' and not (key == 'text' and value == NAMES[place])}
                if look:
                    looks[place] = look
            for key, value in (('places', places), ('images', self.images), ('hidden', sorted(self.hidden)),
                               ('buttons', looks)):
                if value:
                    menu[key] = value
                else:
                    menu.pop(key, None)
            if getattr(self, 'backdrop_all', False):
                editor.background_for_all(content, self.backdrop)
            elif self.backdrop != self.backdrop_before:
                if self.backdrop is None:
                    menu.pop('background', None)
                else:
                    menu['background'] = self.backdrop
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
            screen.logs.info(f"Menus : players saved by the editor in {path}")
        except Exception as error:    # pylint: disable=broad-except
            screen.logs.error(f"Menus : players not saved ({error})")
            screen.message([self.translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
            return False
        # The menus read again, their drawings forgotten
        screen.menus_read = None
        screen.menu_backgrounds.clear()
        screen.menu_composites.clear()
        screen.message([self.translate('editor-saved')], 1500, None, 'middle', 'big')
        return True

