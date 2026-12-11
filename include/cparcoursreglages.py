'''
Modifier les écrans > Type de jeu, Choix du jeu, Options du jeu : the presentation of the screen (the
journey, the cards of before ; Type de jeu : the logos of always too), and for the journey its column of
the steps and its decor (they hold for its 4 screens, Qui joue ? included). The cards : their elements
placed as before (include/cchoiceeditor.py).

Written in the menus of the theme (themes/<theme>/menu/menus.yaml, the file before kept as .bak) : only
what differs from the game.
'''
import os
import shutil

from include import cmenus, cparcours

try:
    import yaml
except ImportError:
    yaml = None

LAYOUTS = {'categories': ('journey', 'cards', 'tiles'), 'games': ('journey', 'cards'), 'options': ('journey', 'cards')}
TITLES = {'categories': 'editor-screen-categories', 'games': 'editor-screen-games', 'options': 'editor-screen-options'}


def theme_file(screen):
    theme_dir = getattr(screen.file_class, 'theme_dir', None)
    return os.path.join(theme_dir, cmenus.THEME_FILE) if theme_dir else None


def write(screen, change):
    '''
    The menus of the theme changed by change(menus) (the dict of its menus). True : written
    '''
    path = theme_file(screen)
    try:
        if yaml is None or path is None:
            raise RuntimeError('no PyYAML or no theme')
        content = {}
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as file:
                content = yaml.safe_load(file) or {}
        menus = content.setdefault('menus', {})
        change(menus)
        for name in list(menus):
            if menus[name] == {}:
                menus.pop(name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.isfile(path):
            shutil.copyfile(path, f'{path}.bak')
        temporary = f'{path}.tmp'
        with open(temporary, 'w', encoding='utf-8') as file:
            yaml.safe_dump(content, file, allow_unicode=True, sort_keys=False, default_flow_style=False)
        os.replace(temporary, path)
        screen.logs.info(f"Menus : journey settings saved in {path}")
    except Exception as error:    # pylint: disable=broad-except
        screen.logs.error(f"Menus : journey settings not saved ({error})")
        screen.message([screen.lang.translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
        return False
    screen.menus_read = None
    screen.menu_backgrounds.clear()
    screen.menu_composites.clear()
    return True


def default_of(screen, name, key):
    ''' What the game gives without the theme (menus/defaults.yaml) '''
    try:
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'menus', 'defaults.yaml'),
                  encoding='utf-8') as file:
            data = yaml.safe_load(file) or {}
        return ((data.get('menus') or {}).get(name) or {}).get(key)
    except Exception:    # pylint: disable=broad-except
        return None


def set_value(screen, menu_name, key, value):
    ''' One setting written (removed when it is the one of the game) '''
    default = default_of(screen, menu_name, key)

    def change(menus):
        menu = menus.get(menu_name) if isinstance(menus.get(menu_name), dict) else {}
        if value == default:
            menu.pop(key, None)
        else:
            menu[key] = value
        menus[menu_name] = menu
    return write(screen, change)


def menu(screen, name, keys):
    '''
    The settings of the screen name (categories, games, options), until Retour
    '''
    translate = screen.lang.translate
    initial = None
    while True:
        layouts = LAYOUTS[name]
        layout = str(cparcours.menu_of(screen, name).get('layout') or layouts[0])
        layout = layout if layout in layouts else layouts[0]
        settings = cparcours.settings(screen)
        items = [{'id': 'layout', 'action': 'none', 'text': 'journey-setting-layout',
                  'value': translate(f'journey-layout-{layout}')}]
        if layout == 'journey':
            items += [{'id': 'column', 'action': 'none', 'text': 'journey-setting-column', 'value': settings['column']},
                      {'id': 'decor', 'action': 'none', 'text': 'journey-setting-decor',
                       'value': translate(f"journey-decor-{settings['decor']}")}]
        elif not (name == 'categories' and layout == 'tiles'):
            items.append({'id': 'elements', 'action': 'none', 'text': 'journey-setting-elements'})
        back = {'id': 'back', 'action': 'back', 'text': 'back', 'shortcut': 'escape', 'footer': 'left'}
        button = screen.menu_of_files('journey_settings', items + [back], items + [back], initial=initial,
                                      title=translate(TITLES[name]),
                                      subtitle=translate('journey-settings-sub') if layout == 'journey' else None)
        chosen = button.get('id')
        initial = chosen
        if chosen == 'back' or button.get('action') == 'back':
            return
        if chosen == 'layout':
            set_value(screen, name, 'layout', layouts[(layouts.index(layout) + 1) % len(layouts)])
        elif chosen == 'column':
            set_value(screen, 'journey', 'column', not settings['column'])
        elif chosen == 'decor':
            decors = cparcours.DECORS
            set_value(screen, 'journey', 'decor', decors[(decors.index(settings['decor']) + 1) % len(decors)])
        elif chosen == 'elements':
            from include import cchoiceeditor    # pylint: disable=import-outside-toplevel
            cchoiceeditor.ChoiceEditor(screen, name, keys).run()
