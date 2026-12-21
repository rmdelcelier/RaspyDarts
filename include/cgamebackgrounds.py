"""
Modifier les écrans > Thème > Fond des jeux : the background of the games in this theme.

For all the games (images/background_games of the theme) or for one game (images/background_<game>,
the name the game already looks for, from its logo) : an image chosen in the explorer, copied in
the folder of images of the theme (so it goes with the theme : export, RaspyHub), or removed (the
background found as before : the one of the game, else the one of the theme). The order of the
search : Screen.game_background_file.
"""

import os
import re
import shutil

import pygame
from include import cshapes

from include import cdirectplay
from include import cexplorer
from include import cpaths

LOGO = re.compile(r'''^LOGO\s*=\s*['"]([^'"]*)['"]''', re.MULTILINE)
ALL = 'all'
# The games and their backgrounds (read once : the games installed do not change)
GAMES = []


def images_dir(screen):
    theme_dir = getattr(screen.file_class, 'theme_dir', None)
    return os.path.join(theme_dir, 'images') if theme_dir else None


def extensions(screen):
    return list(screen.file_class.config.dirs.get('images', (None, ['png', 'jpg', 'gif']))[1])


def games(screen):
    '''
    The games with a background of their own : [(name of the background, text)] ; the games sharing
    a logo (Cricket, Scram Cricket) on one line
    '''
    if GAMES:
        return GAMES[0]
    found = {}
    for category, name in cdirectplay.games():
        try:
            with open(os.path.join(cpaths.ROOT_DIR, 'games', category, f'{name}.py'), encoding='utf-8') as file:
                match = LOGO.search(file.read())
        except OSError:
            continue
        if match is None or not match.group(1).strip():
            continue
        background = screen.game_background_name(os.path.basename(match.group(1)))
        found.setdefault(background, []).append(name.replace('_', ' '))
    GAMES.append(sorted(((background, ' / '.join(names)) for background, names in found.items()), key=lambda item: item[1].lower()))
    return GAMES[0]


def theme_entries(screen, name):
    '''
    What the theme has under this name : its images (name.png, name.jpg...) and its folder of images
    '''
    folder = images_dir(screen)
    if folder is None:
        return []
    entries = [os.path.join(folder, f'{name}.{extension}') for extension in extensions(screen)]
    entries.append(os.path.join(folder, name))
    return [entry for entry in entries if os.path.isfile(entry) or os.path.isdir(entry)]


def state_text(screen):
    ''' The line of Modifier les écrans : the theme ; all the games ; n games '''
    translate = screen.lang.translate
    every = bool(theme_entries(screen, screen.GAMES_BACKGROUND))
    count = sum(1 for background, _text in games(screen) if theme_entries(screen, background))
    parts = []
    if every:
        parts.append(translate('game-backgrounds-all'))
    if count:
        parts.append(translate('game-backgrounds-count').replace('{n}', str(count)))
    return ' + '.join(parts) if parts else translate('editor-background-theme')


def forget(screen, paths):
    ''' The pictures kept by the screen for these files (a new image under the same name) '''
    screen.tinted_backgrounds = {}
    cache = getattr(screen, 'imagecache', None)
    if isinstance(cache, dict):
        for key in [key for key in cache if any(str(key).startswith(path) for path in paths)]:
            del cache[key]
    remembered = getattr(screen.file_class, 'remembered', None)
    if isinstance(remembered, dict):
        remembered.clear()
    # (the images of a folder, taken one after the other at random)
    stacks = getattr(screen.file_class, 'files', None)
    if isinstance(stacks, dict):
        for key in [key for key in stacks if str(key).startswith('background_')]:
            del stacks[key]


def put_aside(screen, name):
    '''
    What the theme had under this name : kept aside out of the theme (~/.raspydarts/backups/fonds-des-jeux/
    <theme>, the last one of each : neither exported nor found by the game) ; the paths it had
    '''
    theme = os.path.basename(str(getattr(screen.file_class, 'theme_dir', '') or 'theme'))
    aside_dir = os.path.join(cpaths.user_dir(), 'backups', 'fonds-des-jeux', theme)
    paths = []
    for entry in theme_entries(screen, name):
        os.makedirs(aside_dir, exist_ok=True)
        aside = os.path.join(aside_dir, os.path.basename(entry))
        if os.path.isdir(aside):
            shutil.rmtree(aside)
        elif os.path.isfile(aside):
            os.remove(aside)
        shutil.move(entry, aside)
        paths.append(entry)
    return paths


def set_image(screen, name, path):
    ''' This image as the background of this name in the theme (copied) ; True : done '''
    folder = images_dir(screen)
    extension = os.path.splitext(path)[1].lower().lstrip('.')
    if folder is None or extension not in extensions(screen):
        return False
    try:
        os.makedirs(folder, exist_ok=True)
        target = os.path.join(folder, f'{name}.{extension}')
        temporary = f'{target}.tmp'
        shutil.copyfile(path, temporary)
        paths = put_aside(screen, name)
        os.replace(temporary, target)
        forget(screen, paths + [target])
        screen.logs.info(f"Fond des jeux : {target} written")
        return True
    except OSError as error:
        screen.logs.error(f"Fond des jeux : {name} not written ({error})")
        return False


def remove(screen, name):
    try:
        forget(screen, put_aside(screen, name))
        screen.logs.info(f"Fond des jeux : {name} removed from the theme")
        return True
    except OSError as error:
        screen.logs.error(f"Fond des jeux : {name} not removed ({error})")
        return False


def shown_background(screen, name):
    ''' The image a game of this background shows now (None : the background of the theme) '''
    if name == ALL:
        entries = theme_entries(screen, screen.GAMES_BACKGROUND)
        return next((entry for entry in entries if os.path.isfile(entry)), None)
    return screen.game_background_file(name[len('background_'):] + '.png')


def preview(screen, box):
    ''' preview(value) for the list of the games : the background it shows, in the box ; its rect '''
    pictures = {}

    def draw(value):
        if value in (None, 'escape'):
            return box
        if value not in pictures:
            path = shown_background(screen, value)
            if path is None:
                path = screen.file_class.get_full_filename('background', 'images')
            try:
                picture = pygame.image.load(path).convert() if path and os.path.isfile(path) else None
            except (pygame.error, OSError):
                picture = None
            pictures[value] = pygame.transform.smoothscale(picture, box.size) if picture is not None else None
        pygame.draw.rect(screen.screen, (20, 20, 20), box)
        if pictures[value] is not None:
            screen.screen.blit(pictures[value], box.topleft)
        cshapes.rect(screen.screen, (200, 200, 200), box, 3, border_radius=6)
        return box
    return draw


def menu(screen, keys):    # pylint: disable=unused-argument
    '''
    The games (all of them first), the background of one chosen : an image, or the one by default
    '''
    translate = screen.lang.translate
    width, height = screen.res['x'], screen.res['y']
    box = pygame.Rect(int(width * 9.6 / 16), int(height * 3.4 / 16), int(width * 5.6 / 16), int(width * 5.6 / 16 * 9 / 16))
    navigate = ALL
    while True:
        listed = games(screen)
        mark = ' *'
        values = [[ALL, translate('game-backgrounds-all') + (mark if theme_entries(screen, screen.GAMES_BACKGROUND) else '')]]
        values += [[background, text + (mark if theme_entries(screen, background) else '')] for background, text in listed]
        values.append(['escape', translate('back')])
        screen.display_background()
        screen.menu_header(translate('game-backgrounds'))
        screen.update_screen()
        chosen = screen.dropdown(width * 1 / 16, 3 * screen.res_y_16, values, navigate=navigate,
                                 width=int(width * 7.5 / 16), preview=preview(screen, box))
        if chosen in (None, 'escape'):
            return
        navigate = chosen
        name = screen.GAMES_BACKGROUND if chosen == ALL else chosen
        title = dict(values).get(chosen, '').rstrip(' *')
        actions = [['image', translate('editor-background-image')]]
        if theme_entries(screen, name):
            actions.append(['default', translate('game-backgrounds-default')])
        actions.append(['escape', translate('back')])
        action = screen.dropdown(width * 6 / 16, 3 * screen.res_y_16, actions)
        if action == 'image':
            current = shown_background(screen, chosen)
            path = cexplorer.explore(screen, f"{translate('game-backgrounds')} : {title}", current, ())
            if path and os.path.isfile(str(path)) and not set_image(screen, name, path):
                screen.message([translate('editor-not-saved')], 2500, 'menu-ko', 'middle', 'big')
        elif action == 'default':
            remove(screen, name)
