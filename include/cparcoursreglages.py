'''
Modifier les écrans > Type de jeu, Choix du jeu, Options du jeu : their editor, opened at once as the one of the
other screens. Its menu (Retour) gives their presentation, one for the three screens : Parcours (the column of the
steps : include/cparcoursediteur.py), Cartes (include/cchoiceeditor.py), Logos (Type de jeu as a row of logos, the
two others as cards). Another presentation chosen : the editor of it at once, the screen drawn as it will be (what
was changed in the other one kept while the editor runs) ; written with the screen (Enregistrer et quitter),
forgotten by Quitter sans enregistrer.

Written in the menus of the theme (themes/<theme>/menu/menus.yaml, the file before kept as .bak) : the layout of
categories, games and options, only when it differs from the game.
'''
import os
import shutil

from include import cmenus, cparcours

try:
    import yaml
except ImportError:
    yaml = None

PRESENTATIONS = ('journey', 'cards', 'tiles')
SCREENS = ('categories', 'games', 'options')
# The layout of each screen for a presentation
LAYOUTS = {'journey': {'categories': 'journey', 'games': 'journey', 'options': 'journey'},
           'cards': {'categories': 'cards', 'games': 'cards', 'options': 'cards'},
           'tiles': {'categories': 'tiles', 'games': 'cards', 'options': 'cards'}}


def theme_file(screen):
    theme_dir = getattr(screen.file_class, 'theme_dir', None)
    return os.path.join(theme_dir, cmenus.THEME_FILE) if theme_dir else None


def default_of(name, key):
    ''' What the game gives without the theme (menus/defaults.yaml) '''
    try:
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'menus', 'defaults.yaml'),
                  encoding='utf-8') as file:
            data = yaml.safe_load(file) or {}
        return ((data.get('menus') or {}).get(name) or {}).get(key)
    except Exception:    # pylint: disable=broad-except
        return None


def presentation_of(screen, name):
    '''
    The presentation of the screen name as the files give it : journey, cards, tiles (Type de jeu as logos ;
    for the two others : cards with Type de jeu as logos)
    '''
    layout = str(cparcours.menu_of(screen, name).get('layout') or 'journey')
    if layout == 'journey':
        return 'journey'
    categories = str(cparcours.menu_of(screen, 'categories').get('layout') or '')
    return 'tiles' if (layout if name == 'categories' else categories) == 'tiles' else 'cards'


def write_presentation(screen, presentation):
    ''' The layouts of the three screens written (removed when they are those of the game). True : written '''
    path = theme_file(screen)
    try:
        if yaml is None or path is None:
            raise RuntimeError('no PyYAML or no theme')
        content = {}
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as file:
                content = yaml.safe_load(file) or {}
        menus = content.setdefault('menus', {})
        for name, layout in LAYOUTS[presentation].items():
            menu = menus.get(name) if isinstance(menus.get(name), dict) else {}
            if layout == (default_of(name, 'layout') or 'journey'):
                menu.pop('layout', None)
            else:
                menu['layout'] = layout
            if menu:
                menus[name] = menu
            else:
                menus.pop(name, None)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.isfile(path):
            shutil.copyfile(path, f'{path}.bak')
        temporary = f'{path}.tmp'
        with open(temporary, 'w', encoding='utf-8') as file:
            yaml.safe_dump(content, file, allow_unicode=True, sort_keys=False, default_flow_style=False)
        os.replace(temporary, path)
        screen.logs.info(f"Menus : presentation {presentation} of the choice of a game saved in {path}")
    except Exception as error:    # pylint: disable=broad-except
        screen.logs.error(f"Menus : presentation of the choice of a game not saved ({error})")
        screen.message([screen.lang.translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
        return False
    screen.menus_read = None
    screen.menu_backgrounds.clear()
    screen.menu_composites.clear()
    return True


def presentation_item(editor):
    ''' The line Présentation of the menu of the editor (None : an editor of another screen) '''
    chosen = getattr(editor, 'presentation', None)
    if chosen is None:
        return None
    return {'id': 'presentation', 'action': 'presentation', 'text': 'journey-setting-layout',
            'value': editor.translate(f'journey-layout-{chosen}')}


def choose_presentation(editor):
    '''
    The presentation chosen in a list : 'switch' (the editor gives way to the one of this presentation), None :
    the same one
    '''
    screen = editor.screen
    # (each one with what it is : the list as wide as the screen allows)
    values = [[name, screen.lang.translate(f'journey-layout-{name}-long')] for name in PRESENTATIONS]
    width = screen.res['x'] * 14 / 16
    chosen = screen.dropdown((screen.res['x'] - width) / 2, 3 * screen.res_y_16, values, navigate=editor.presentation,
                             width=width)
    if chosen in PRESENTATIONS and chosen != editor.presentation:
        editor.switch_to = chosen
        return 'switch'
    return None


def kind_of(name, presentation):
    ''' The editor of a presentation : journey, cards, tiles (Type de jeu as logos : the editor of the menus) '''
    if presentation == 'journey':
        return 'journey'
    return 'tiles' if presentation == 'tiles' and name == 'categories' else 'cards'


class TilesLayout:
    '''
    Type de jeu drawn as logos while its editor runs (the editor of the menus reads the layout in the menus read),
    whatever the files say ; as before after
    '''

    def __init__(self, screen):
        self.screen = screen
        self.menu = None
        self.before = None

    def __enter__(self):
        menus = self.screen.menus().data.setdefault('menus', {})
        if not isinstance(menus.get('categories'), dict):
            menus['categories'] = {}
        self.menu = menus['categories']
        self.before = self.menu.get('layout')
        self.menu['layout'] = 'tiles'
        return self

    def __exit__(self, *args):
        if self.before is None:
            self.menu.pop('layout', None)
        else:
            self.menu['layout'] = self.before
        return False


def make_editor(screen, name, kind, keys):
    ''' The editor of the screen name for this kind of editor '''
    if kind == 'journey':
        from include.cparcoursediteur import JourneyEditor    # pylint: disable=import-outside-toplevel
        return JourneyEditor(screen, name, keys)
    if kind == 'tiles':
        from include.cmenueditor import Editor    # pylint: disable=import-outside-toplevel
        with TilesLayout(screen):
            return Editor(screen, name, keys)
    from include.cchoiceeditor import ChoiceEditor    # pylint: disable=import-outside-toplevel
    return ChoiceEditor(screen, name, keys)


def edit(screen, name, keys):
    '''
    The editor of the screen name (categories, games, options), in the presentation of the files ; another
    presentation chosen in its menu : the editor of it (the one left kept with what was changed in it, found
    again if it is chosen again). Saved : the editors with changes and the presentation, if it changed
    '''
    start = presentation_of(screen, name)
    current = start
    editors = {}
    while True:
        kind = kind_of(name, current)
        editor = editors.get(kind)
        if editor is None:
            editor = make_editor(screen, name, kind, keys)
            editors[kind] = editor
        editor.presentation = current
        # (another presentation : Quitter asks, Enregistrer is offered first ; changed : what was changed in it)
        editor.presentation_changed = current != start
        editor.switch_to = None
        if kind == 'tiles':
            with TilesLayout(screen):
                result = editor.run()
        else:
            result = editor.run()
        if editor.switch_to:
            current = editor.switch_to
            continue
        if result is True:
            # The other editors : saved too if something was changed in them
            for other in editors.values():
                if other is not editor and other.changed:
                    other.save()
            if current != start:
                write_presentation(screen, current)
        return
