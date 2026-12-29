'''
The journey of a game (Qui joue ?, Type de jeu, Choix du jeu, Options du jeu) : what its screens share.

- the column of the steps on the left (a band at the top on a screen taller than wide) : the steps done
  with what was chosen and a tick, the current one standing out, those to come outlined ; a step filled
  by a favorite has a star. A step done whose screen was shown goes back to it when touched ;
- the decor behind everything : the image of the game (else its logo enlarged), blurred, under a veil of
  the colours of the theme (light or dark) ; or the background of the theme, or nothing (Modifier les
  écrans, menu journey of the files) ;
- the buttons, the glow of what is chosen.

Everything costly is drawn once and kept (DRAWN) : the blur and the veil are made on an image four
times smaller (a Pi 3 took 390 ms to lay a veil on a whole screen, 175 ms like this), then the screens
only copy what is kept and draw what changes.
'''
import concurrent.futures
import contextlib
import math
import random
import time

import pygame

from include import cchoice, cmemory, cshapes
from include.cchoice import font, fitted, mix, light, visible

# ----------------------------------------------------------------------------------------- kept drawings
# The backgrounds of the screens and the parts drawn, kept from one opening to the next : {key : surface}
DRAWN = {}
DRAWN_MAX = cmemory.limit(96, 32) * 1024 * 1024    # bytes kept at most (a full screen : 8 MB in 1080p ; a Pi 3 has 330 MB free)
# Their kinds forgotten last (a background or a decor : 150 to 450 ms to draw again on a Pi 3, a card 50)
LASTING = ('games', 'options', 'journey', 'type-panel')
# The screens a player comes back to (Qui joue ?, Type de jeu) : forgotten after all the others (one of
# each, 16 MB : the 274 ms of the return to the players screen gone)
RETURNS = (('journey', 'players'), ('journey', 'type'))
# What stops the drawings made while waiting : a key pressed, a click, a touch, a button (not the key
# released of the last key)
PRESSED = [pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN, pygame.JOYBUTTONDOWN, pygame.JOYHATMOTION, pygame.QUIT]


def size_of(image):
    return image.get_width() * image.get_height() * image.get_bytesize()


def rank(key):
    ''' The order in which the drawings are forgotten (the lowest first, the oldest first for a same rank) '''
    if key[:2] in RETURNS:
        return 2
    return 1 if key[0] in LASTING else 0


def keep(key, surface):
    ''' A surface drawn kept in DRAWN, within DRAWN_MAX : the ones used the longest ago forgotten first '''
    DRAWN.pop(key, None)
    if key[:2] in RETURNS:
        # (only the last one of a kind kept : the ones of other players, other types would stay before all)
        for kept in [kept for kept in DRAWN if kept[:2] == key[:2]]:
            del DRAWN[kept]
    total = sum(size_of(image) for image in DRAWN.values()) + size_of(surface)
    for kept in sorted(DRAWN, key=rank):
        if total <= DRAWN_MAX:
            break
        total -= size_of(DRAWN.pop(kept))
    DRAWN[key] = surface
    return surface


def forget():
    '''
    All that is kept drawn here forgotten (110 MB with the logos, the panels and the tiles on a screen in
    1080p : too much during a game on a Raspberry of 512 MB, see Screen.forget_menus) : drawn again when
    it is shown
    '''
    from include import cparcoursjeu, cparcourstype    # pylint: disable=import-outside-toplevel
    for store in (DRAWN, IMAGES, MEDIUM, GLOWS, SMALL, VEILS, PENDING, cparcoursjeu.TILES, cparcourstype.BIG):
        store.clear()


def recall(key):
    ''' A surface kept in DRAWN (None : not there), marked as the last used '''
    surface = DRAWN.pop(key, None)
    if surface is not None:
        DRAWN[key] = surface
    return surface


def took(screen, what, started):
    ''' The time a drawing took, in the log (the screens are measured on the borne) '''
    screen.logs.debug(f"Journey : {what} drawn in {int((time.perf_counter() - started) * 1000)} ms")


def pressed(screen):
    '''
    Something is waiting (a key, a click, a button of the cabinet or of a pad) : the drawings made in
    advance stop. Only the keyboard was looked at : a button waited up to 1.4 s on a Pi 3, the screen
    showing what was chosen before it (Continuer validated after a press on right : it opened Manches)
    '''
    return bool(pygame.event.peek(PRESSED)) or screen.rpi.button_waiting()


# ----------------------------------------------------------------------------------------- settings
# The menus of the journey drawn so (layout of the menus categories, games and options of the files)
LAYOUT = 'journey'
# The decor : the image of the game, the background of the theme, nothing
DECORS = ('game', 'theme', 'image', 'none')


def menu_of(screen, name):
    try:
        return screen.menus().menu(name) or {}
    except Exception:    # pylint: disable=broad-except
        return {}


def used(screen, name):
    ''' The screen name (categories, games, options) drawn as the journey '''
    return str(menu_of(screen, name).get('layout') or '') == LAYOUT


# What the editor of the journey changes while it runs (include/cparcoursediteur.py) : the screens draw
# themselves from it instead of the files. 'journey' : the shared settings ; a screen name : its own part
EDITING = {}
# The screens of the journey (the name of their menu) : each has its part (journey: in its menu)
SCREENS = ('players', 'categories', 'games', 'options')


def shared(screen):
    '''
    The settings shared by the 4 screens (menu journey of the files) : column, decor, image, veil (their
    colours : in the Colorset, chosen_colours)
    '''
    if isinstance(EDITING.get('journey'), dict):
        return EDITING['journey']
    return menu_of(screen, 'journey')


def settings(screen):
    '''
    What was chosen for the journey (menu journey of the files, Modifier les écrans) : the column of the
    steps shown, the decor (image : the one chosen, image), the strength of the veil (veil, in %)
    '''
    menu = shared(screen)
    decor = str(menu.get('decor') or 'game')
    try:
        veil = max(0, min(200, int(menu.get('veil', 100))))
    except (TypeError, ValueError):
        veil = 100
    return {'column': menu.get('column', True) is not False, 'decor': decor if decor in DECORS else 'game',
            'image': str(menu.get('image') or ''), 'veil': veil}


def part(screen, name):
    '''
    What the theme says of a screen of the journey (journey: in its menu) : places (places_portrait) of its
    elements, in parts of the screen ; hidden : those taken off ; buttons : the look of its buttons
    '''
    if isinstance(EDITING.get(name), dict):
        return EDITING[name]
    return saved_part(menu_of(screen, name), name)


def saved_part(menu, name):
    '''
    The part of a screen in its menu. Qui joue ? : what was taken off the screen of always (Mélanger, Mode...)
    stays off as long as nothing else was chosen for the journey
    '''
    given = menu.get('journey')
    given = given if isinstance(given, dict) else {}
    if name == 'players' and 'hidden' not in given and isinstance(menu.get('hidden'), (list, tuple)):
        given = {**given, 'hidden': list(menu['hidden'])}
    return given


def part_key(screen, name):
    ''' What of the part changes the drawings (in the keys of the drawings kept) '''
    return repr(part(screen, name))


def placed(screen, given, defaults):
    '''
    The places of the elements : those of the part given (places, or places_portrait on a screen taller
    than wide), else those of always (defaults {name : rect})
    '''
    width, height = screen.screen.get_size()
    chosen = given.get('places_portrait' if height > width else 'places') if isinstance(given, dict) else None
    out = {name: pygame.Rect(rect) for name, rect in defaults.items()}
    for name, place in (chosen or {}).items() if isinstance(chosen, dict) else ():
        if name in out and isinstance(place, dict):
            try:
                out[name] = pygame.Rect(int(float(place['x']) * width), int(float(place['y']) * height),
                                        max(8, int(float(place['width']) * width)), max(8, int(float(place['height']) * height)))
            except (KeyError, TypeError, ValueError):
                continue
    return out


def is_hidden(given, name):
    ''' An element taken off the screen (hidden of the part) '''
    hidden = given.get('hidden') if isinstance(given, dict) else None
    return isinstance(hidden, (list, tuple, set)) and name in hidden


def picture_file(screen, name):
    '''
    The file of an image written in the files : a name of the images of the game or of the theme
    (type_classic), or a path chosen in the editor (images/journey/...)
    '''
    name = str(name or '')
    if not name:
        return None
    if '/' in name or name.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')):
        try:
            return screen.menu_painter().image_path(name)
        except Exception:    # pylint: disable=broad-except
            return None
    return image_file(screen, name)


def logo_file(screen, logo):
    ''' The file of the logo of a button : a name of logos_menu (menu_classic), or a path chosen '''
    logo = str(logo or '')
    if not logo:
        return None
    if '/' in logo or logo.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')):
        return picture_file(screen, logo)
    return image_file(screen, f'logos_menu/{logo}')


# ----------------------------------------------------------------------------------------- colours
RED = (226, 35, 45)
GREEN = (60, 180, 100)
GOLD = (245, 170, 20)
WHITE = (245, 245, 247)
INK = (20, 20, 24)
# The colours which can be chosen (Modifier les écrans : colours of journey in the files), and the
# transparencies (in %, 0 : wholly see-through)
COLOURS = ('accent', 'title', 'text', 'muted', 'veil', 'column', 'done', 'todo', 'tile', 'tile-selected',
           'tile-text-selected', 'glass', 'button', 'button-text', 'favorite', 'ok', 'ko')
ALPHAS = ('column-alpha', 'glass-alpha')


def colour_value(value):
    ''' A colour of the files (#RRGGBB, [r, g, b]) as (r, g, b), None : not one '''
    try:
        if isinstance(value, str) and value.startswith('#') and len(value) == 7:
            return tuple(int(value[index:index + 2], 16) for index in (1, 3, 5))
        if isinstance(value, (list, tuple)) and len(value) >= 3:
            return tuple(max(0, min(255, int(part))) for part in value[:3])
    except (TypeError, ValueError):
        pass
    return None


def tag_of(key):
    ''' The tag of the Colorset of a colour of the journey (Personnaliser le thème > Parcours) '''
    return f'journey-{key}'


def chosen_colours(screen):
    '''
    The colours chosen in the Colorset (Personnaliser le thème > Parcours, or Colorset.cfg of the theme :
    journey-accent...) {key : (r, g, b)} and the transparencies (journey-column-alpha... in %) {key : 0-255} ;
    none (Auto) : made from the colours of the theme
    '''
    colorset = getattr(screen, 'colorset', None) or {}
    colours = {key: colour_value(colorset.get(tag_of(key))) for key in COLOURS}
    if clear_tiles(screen):
        # (no colour of its own : the one of always where a tile needs one)
        colours['tile'] = None
    alphas = {}
    for key in ALPHAS:
        try:
            alphas[key] = int(round(max(0, min(100, int(colorset[tag_of(key)]))) * 2.55))
        except (KeyError, TypeError, ValueError):
            continue
    return {key: value for key, value in colours.items() if value is not None}, alphas


def clear_tiles(screen):
    '''
    The games of the row without a tile under them (journey-tile Transparente : logos with a frame of
    their own), larger
    '''
    tile = (getattr(screen, 'colorset', None) or {}).get(tag_of('tile'))
    return isinstance(tile, (list, tuple)) and len(tile) == 4 and tile[3] == 0


def accent_of(screen):
    ''' The colour of what is chosen : the one of the theme if it is bright, else a red '''
    colour = screen.colorset.get('menu-selected')
    if visible(colour) and max(colour[:3]) - min(colour[:3]) >= 90:
        return tuple(colour[:3])
    return RED


def palette(screen):
    '''
    The colours of the journey : dark or light as the tiles of the theme (Personnaliser le thème), its
    colour of what is chosen ; those chosen in Modifier les écrans over them (a voile chosen : dark or light
    as it). The see-through ones given solid, mixed with the veil they are drawn over (a box with alpha
    costs much on a Pi 3)
    '''
    given, alphas = chosen_colours(screen)
    look = cchoice.colours(screen)
    dark = not light(given['veil']) if 'veil' in given else not light(look['card'])
    accent = given.get('accent') or accent_of(screen)
    favorite = screen.colorset.get('menu-favorite')
    favorite = given.get('favorite') or (tuple(favorite[:3]) if visible(favorite) else GOLD)
    if dark:
        veil, text, muted, column = (8, 10, 14), WHITE, (200, 202, 212), (16, 18, 24)
    else:
        veil, text, muted, column = (244, 245, 248), (22, 24, 32), (90, 94, 106), (255, 255, 255)
    # (what follows the colours chosen : made from them ; without them, as always)
    shades = 'column' in given or 'muted' in given
    veil, text = given.get('veil', veil), given.get('text', text)
    muted, column = given.get('muted', muted), given.get('column', column)
    if dark:
        own = {'veil-min': 120, 'veil-max': 235, 'column-alpha': 215,
               'done': mix(column, (255, 255, 255), 0.09), 'todo': mix(column, (255, 255, 255), 0.2),
               'todo-text': mix(column, muted, 0.55) if shades else (120, 124, 136),
               'brand': mix(column, muted, 0.5) if shades else (110, 114, 126),
               'tile': mix(veil, (255, 255, 255), 0.12), 'tile-selected': (250, 250, 252), 'tile-text-selected': INK,
               'glass': mix(veil, (36, 38, 50), 0.5) if 'veil' in given else (20, 22, 30), 'glass-alpha': 160,
               'glass-line': mix(veil, (255, 255, 255), 0.22),
               'button': mix(veil, (255, 255, 255), 0.16), 'button-text': text}
    else:
        own = {'veil-min': 150, 'veil-max': 240, 'column-alpha': 225,
               'done': mix(column, (24, 26, 34), 0.055), 'todo': mix(column, (24, 26, 34), 0.18),
               'todo-text': mix(column, muted, 0.6) if shades else (150, 154, 166),
               'brand': mix(column, muted, 0.6) if shades else (150, 154, 166),
               'tile': mix(veil, (255, 255, 255), 0.78), 'tile-selected': (22, 24, 32), 'tile-text-selected': WHITE,
               'glass': (255, 255, 255), 'glass-alpha': 190, 'glass-line': (255, 255, 255),
               'button': mix(veil, (24, 26, 34), 0.1), 'button-text': text}
    # The strength of the veil (Modifier les écrans : 0 to 200 %)
    strength = settings(screen)['veil'] / 100
    own['veil-min'] = max(0, min(255, int(own['veil-min'] * strength)))
    own['veil-max'] = max(0, min(255, int(own['veil-max'] * strength)))
    own['veil-bottom'] = max(0, min(255, int(200 * strength)))
    own.update({'dark': dark, 'veil': veil, 'text': text, 'muted': muted, 'column': column, 'accent': accent,
                'favorite': favorite, 'ok': GREEN, 'ko': (190, 60, 60)})
    own.update({key: value for key, value in given.items() if key not in ('veil', 'text', 'muted', 'column', 'accent', 'favorite')})
    own.update(alphas)
    own.setdefault('title', own['text'])
    accent_text = cchoice.readable(WHITE, accent)
    # (« ÉTAPE 1 » : a softer shade of the text of the step, dark too on a light accent)
    own.update({'accent-text': accent_text, 'step-sub': mix(accent, (255, 255, 255) if accent_text == WHITE else accent_text, 0.72)})
    own['tile-clear'] = clear_tiles(screen)
    own['key'] = (own['tile-clear'], dark, accent, favorite, repr(sorted(given.items())), repr(sorted(alphas.items())), strength)
    return own


# ----------------------------------------------------------------------------------------- places
# The size of the column of the steps (its width, the height of the band standing), on a screen of 1920 x 1080 :
# the one of always, the smallest, the biggest (chosen in Modifier les écrans : column_size, column_size_portrait)
COLUMN_SIZES = {False: (300, 200, 600), True: (190, 170, 400)}


def column_size_key(portrait):
    return 'column_size_portrait' if portrait else 'column_size'


def column_size(screen, portrait):
    ''' The size of the column of the steps chosen (that of always if none) '''
    usual, smallest, biggest = COLUMN_SIZES[bool(portrait)]
    try:
        return max(smallest, min(biggest, int(shared(screen).get(column_size_key(portrait), usual))))
    except (TypeError, ValueError):
        return usual


class Places:
    '''
    The places of the journey for this screen : those of a screen of 1920 x 1080 (1080 x 1920 standing),
    grown or shrunk with it. column : the column (the band) of the steps, None when hidden ; left : where
    the contents start ; top : under the band
    '''

    def __init__(self, screen, column=True):
        width, height = screen.screen.get_size()
        self.width, self.height = width, height
        self.portrait = height > width
        self.unit = min(width, height) / 1080
        size = column_size(screen, self.portrait) if column else 0
        if column:
            self.column = pygame.Rect(0, 0, width, self.px(size)) if self.portrait else pygame.Rect(0, 0, self.px(size), height)
        else:
            self.column = None
        if self.portrait:
            self.left = self.px(50)
            self.right = width - self.px(50)
            self.top = self.column.bottom if self.column else 0
            self.buttons_y = height - self.px(110)
            self.button_h = self.px(84)
        else:
            self.left = (self.column.right if self.column else 0) + self.px(70)
            self.right = width - self.px(60)
            self.top = 0
            self.buttons_y = height - self.px(120)
            self.button_h = self.px(80)
        self.key = (width, height, bool(column), size)

    def px(self, value):
        return int(round(value * self.unit))

    def rect(self, x, y, width, height):
        return pygame.Rect(self.px(x), self.px(y), self.px(width), self.px(height))

    def back(self, width=240):
        ''' Retour, bottom left '''
        if self.portrait:
            return pygame.Rect(self.left, self.buttons_y, self.px(400), self.button_h)
        return pygame.Rect(self.left, self.buttons_y, self.px(width), self.button_h)

    def primary(self):
        ''' The main button, bottom right (Continuer, Choisir ce jeu, Lancer la partie) '''
        if self.portrait:
            return pygame.Rect(self.left + self.px(430), self.buttons_y, self.right - self.left - self.px(430), self.button_h)
        return pygame.Rect(self.right - self.px(380), self.buttons_y, self.px(380), self.button_h)


# ----------------------------------------------------------------------------------------- images
IMAGES = {}
IMAGES_MAX = 120


def remembered(store, key, make, most):
    ''' A drawing kept in a small store of its own (the oldest forgotten) '''
    value = store.pop(key, store)
    if value is not store:
        store[key] = value
        return value
    value = make()
    store[key] = value
    while len(store) > most:
        store.pop(next(iter(store)))
    return value


MEDIUM = {}
MEDIUM_MAX = 48


def load(path):
    '''
    An image of the disk made smaller once and kept, 32 bits (smoothscale refuses the screens of 16 bits) :
    a logo (858 x 798, 40 ms to read on a Pi 3) its longest side 400 at most, a background (8 MB) its
    shortest side 540. None : not readable
    '''
    def make():
        try:
            picture = pygame.image.load(path)
        except (pygame.error, OSError, TypeError, ValueError):
            return None
        if picture.get_bitsize() not in (24, 32):
            picture = picture.convert_alpha()
        width, height = picture.get_size()
        share = min(1, 540 / max(1, min(width, height))) if width * height > 1200 * 700 else min(1, 400 / max(1, width, height))
        if share < 1:
            picture = pygame.transform.smoothscale(picture, (max(1, int(width * share)), max(1, int(height * share))))
        return picture
    if not path:
        return None
    return remembered(MEDIUM, path, make, MEDIUM_MAX)


def small_cover(path, size, share=16):
    ''' An image filling size (a quarter of its place), blurred : kept (0.5 MB for a screen in 1080p) '''
    def make():
        picture = load(path) if path else None
        if picture is None:
            return None
        return blur(cover(picture, size), share)
    return remembered(SMALL, ('cover', path, size, share), make, 32)


def scaled(path, width, height=None):
    ''' An image at this size, smooth (kept) '''
    height = height or width

    def make():
        picture = load(path)
        if picture is None:
            return None
        if picture.get_flags() & pygame.SRCALPHA:
            return pygame.transform.smoothscale(picture, (max(1, width), max(1, height))).convert_alpha()
        return pygame.transform.smoothscale(picture, (max(1, width), max(1, height))).convert()
    return remembered(IMAGES, ('scaled', path, width, height), make, IMAGES_MAX)


def fitted_image(path, side):
    ''' An image within a square, its proportions kept (a logo) '''
    picture = load(path)
    if picture is None:
        return None
    width, height = picture.get_size()
    share = side / max(1, max(width, height))
    return scaled(path, max(1, int(width * share)), max(1, int(height * share)))


def round_image(path, diameter):
    ''' An image cut as a disc (an avatar) '''
    def make():
        picture = load(path)
        if picture is None:
            return None
        image = pygame.transform.smoothscale(picture.convert_alpha(), (diameter, diameter))
        mask = pygame.Surface((diameter, diameter), pygame.SRCALPHA, 32)
        cshapes.circle(mask, (255, 255, 255, 255), (diameter // 2, diameter // 2), diameter // 2)
        image.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        return image
    return remembered(IMAGES, ('round', path, diameter), make, IMAGES_MAX)


def greyed(path, side):
    ''' A logo grey and pale (a game which cannot be played with these players) '''
    def make():
        picture = fitted_image(path, side)
        if picture is None:
            return None
        try:
            grey = pygame.transform.grayscale(picture)
        except AttributeError:
            grey = picture.copy()
        grey.fill((255, 255, 255, 90), special_flags=pygame.BLEND_RGBA_MULT)
        return grey
    return remembered(IMAGES, ('grey', path, side), make, IMAGES_MAX)


def cover(picture, size):
    ''' The image filling size, cut (not stretched) : 32 bits '''
    width, height = picture.get_size()
    share = max(size[0] / max(1, width), size[1] / max(1, height))
    big = pygame.transform.smoothscale(picture, (max(size[0], int(math.ceil(width * share))), max(size[1], int(math.ceil(height * share)))))
    out = pygame.Surface(size, 0, 32)
    out.blit(big, ((size[0] - big.get_width()) // 2, (size[1] - big.get_height()) // 2))
    return out


def blur(surface, share=32):
    ''' Halved then enlarged (smooth, without blocks) : as blurred as an image share times smaller '''
    width, height = surface.get_size()
    sizes = []
    current = (width, height)
    small = surface
    while current[0] > max(4, width // share * 2):
        current = (max(1, current[0] // 2), max(1, current[1] // 2))
        sizes.append(current)
        small = pygame.transform.smoothscale(small, current)
    for size in reversed([(width, height)] + sizes[:-1]):
        small = pygame.transform.smoothscale(small, size)
    return small


GLOWS = {}
# (the noise of the glows : the same each time, the rounding of the light dithered)
GLOW_NOISE = [random.Random(7).random() for _ in range(4096)]


def glow(screen, rect, colour, dark, spread=26, strength=110, radius=24):
    '''
    A glow around rect (what is chosen) : light added on a dark screen, a shadow on a light one. Made
    once for each size (blurred), then added in a few ms
    '''
    rect = pygame.Rect(rect)
    pad = max(2, int(spread * 1.5))

    def make():
        # The shape drawn at its real size, in the middle of the glow (nothing shifted), then reduced and
        # enlarged by whole steps (the same scale on both axes) : a blur that follows the shape and fades out
        # before the edge of the image (no visible box around it)
        width, height = rect.width + 2 * pad, rect.height + 2 * pad
        step = max(2, pad // 4)
        multiple = 2 * step
        full = (-(-width // multiple) * multiple, -(-height // multiple) * multiple)
        base = pygame.Surface(full, 0, 32)
        base.fill((0, 0, 0))
        # (drawn a little up and to the left : the reductions of pygame come back a little down and to the right)
        lift = step // 2
        pygame.draw.rect(base, (255, 255, 255), pygame.Rect(pad - lift, pad - lift, rect.width, rect.height), border_radius=max(0, radius))
        small = pygame.transform.smoothscale(base, (full[0] // step, full[1] // step))
        small = pygame.transform.smoothscale(small, (small.get_width() // 2, small.get_height() // 2))
        small = pygame.transform.smoothscale(small, (full[0] // step, full[1] // step))
        blurred = pygame.transform.smoothscale(small, full)
        if not cshapes.active():
            # (Bords lisses off : the light in one step, without the finer rounding below : a few ms)
            blurred.fill(tuple(int(value * strength / 255) for value in (colour[:3] if dark else (70, 70, 70))), special_flags=pygame.BLEND_RGB_MULT)
            return blurred.subsurface((0, 0, width, height)).copy().convert()
        # The light of each point : its share of the blur (falling softly to nothing, not cut), times the
        # colour, a little noise added before the rounding : no stripes where the light is faint (a dark
        # screen shows the least step), and nothing at the very edge
        share = strength / 255
        shade = [value * share for value in (colour[:3] if dark else (70, 70, 70))]
        raw = pygame.image.tobytes(blurred, 'RGB') if hasattr(pygame.image, 'tobytes') else pygame.image.tostring(blurred, 'RGB')
        curve = [(level / 255) ** 1.6 for level in range(256)]
        noise = GLOW_NOISE
        out = bytearray(len(raw))
        for index, level in enumerate(raw[0::3]):
            if level:
                light, grain = curve[level], noise[index & 4095]
                out[3 * index] = min(255, int(shade[0] * light + grain))
                out[3 * index + 1] = min(255, int(shade[1] * light + grain))
                out[3 * index + 2] = min(255, int(shade[2] * light + grain))
        made = pygame.image.frombytes(bytes(out), full, 'RGB') if hasattr(pygame.image, 'frombytes') else pygame.image.fromstring(bytes(out), full, 'RGB')
        return made.subsurface((0, 0, width, height)).copy().convert()
    surface = remembered(GLOWS, (rect.size, tuple(colour[:3]), dark, pad, strength, radius), make, 24)
    screen.screen.blit(surface, (rect.x - pad, rect.y - pad), special_flags=pygame.BLEND_RGB_ADD if dark else pygame.BLEND_RGB_SUB)


# ----------------------------------------------------------------------------------------- the decor
SMALL = {}


def source_of(screen, game=None, decor=None, on=None):
    '''
    What the decor shows : ('image', file), ('logo', file), ('theme', file or colour), ('none', None),
    ('video', colour left where it is seen) : the animated background of the screen on (its menu) going on.
    The image of the game (Modifier les écrans > Fond des jeux, else its own), else its logo enlarged
    '''
    chosen = settings(screen)
    decor = decor or chosen['decor']
    if decor == 'none':
        return ('none', None)
    if decor == 'image':
        # The image chosen in Modifier les écrans (else the background of the theme)
        path = picture_file(screen, chosen['image'])
        if path and str(path).lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')):
            return ('image', path)
    if decor == 'game' and game:
        name = game.replace(' ', '_')
        try:
            path = screen.game_background_file(name)
        except Exception:    # pylint: disable=broad-except
            path = None
        if path and str(path).lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')):
            return ('image', path)
        logo = image_file(screen, f'logos_menu/{name}')
        if logo:
            return ('logo', logo)
    animated = getattr(screen, 'bganim', None)
    seen = animated.video_under(on) if on and animated is not None else None
    if seen is not None:
        return ('video', seen)
    if screen.colorset.get('bg-global'):
        return ('theme', tuple(screen.colorset['bg-global'])[:3])
    return ('theme', screen.background)


def small_picture(screen, source, size, colours):
    ''' The image of the decor at a quarter of the screen, blurred (kept : 0.5 MB in 1080p) '''
    def make():
        kind, value = source
        base = pygame.Surface(size, 0, 32)
        base.fill(colours['veil'])
        if kind == 'theme' and isinstance(value, tuple):
            base.fill(value)
            return base
        if kind == 'logo':
            picture = load(value) if value else None
            if picture is None:
                return base
            # The logo enlarged, on the right (at the bottom when standing), cut by the edges
            unit = min(size) / 270
            width = int(1300 / 4 * unit)
            height = int(width * picture.get_height() / max(1, picture.get_width()))
            big = pygame.transform.smoothscale(picture, (width, height))
            if size[1] > size[0]:
                base.blit(big, (int(-110 / 4 * unit), int(300 / 4 * unit)))
            else:
                base.blit(big, (size[0] - int(1120 / 4 * unit), int(-150 / 4 * unit)))
            return blur(base, 16)
        return small_cover(value, size) or base
    return remembered(SMALL, (source, size, colours['veil']), make, 32)


VEILS = {}


def veil_of(colours, places, size, panels):
    '''
    The veil of the decor (heavier on the side of the texts, the column, the see-through panels) : the same
    for every game, made once (its lines cost 20 to 40 ms on a Pi 3)
    '''
    def make():
        veil = pygame.Surface(size, pygame.SRCALPHA, 32)
        low, high = colours['veil-min'], colours['veil-max']
        base = colours['veil']
        if places.portrait:
            for y in range(size[1]):
                share = y / size[1]
                alpha = int(high - (high - low) * min(1, max(0, 1 - abs(share - 0.45) * 2)))
                pygame.draw.line(veil, base + (alpha,), (0, y), (size[0], y))
        else:
            start = (places.column.right if places.column else 0) / 4
            for x in range(size[0]):
                share = max(0, 1 - (x - start) / (size[0] * 0.7))
                pygame.draw.line(veil, base + (int(low + (high - low) * min(1, share)),), (x, 0), (x, size[1]))
            # (the bottom heavier : the tiles and the buttons over it ; made apart then laid over : a line drawn
            # replaces the alpha under it, it would take away the veil at the top of the bottom)
            bottom = int(size[1] * 0.352)
            heavier = pygame.Surface((size[0], bottom), pygame.SRCALPHA, 32)
            for y in range(bottom):
                pygame.draw.line(heavier, base + (int(colours['veil-bottom'] * y / bottom),), (0, y), (size[0], y))
            veil.blit(heavier, (0, size[1] - bottom))
        if places.column:
            pygame.draw.rect(veil, colours['column'] + (colours['column-alpha'],),
                             (0, 0, max(1, places.column.width // 4), max(1, places.column.height // 4)))
        for rect in panels:
            # A see-through panel : the decor is blurred already, its tint is enough (made small too ; its edge
            # drawn whole after)
            rect = pygame.Rect(rect)
            pygame.draw.rect(veil, colours['glass'] + (colours['glass-alpha'],),
                             (rect.x // 4, rect.y // 4, max(1, rect.width // 4), max(1, rect.height // 4)),
                             border_radius=max(1, places.px(30) // 4))
        return veil
    return remembered(VEILS, (size, colours['key'], places.key, tuple(tuple(pygame.Rect(rect)) for rect in panels)), make, 8)


def decor_work(screen, source, colours, places, panels=()):
    '''
    The decor of a screen of the journey, whole : the image blurred, the veil, the column of the steps under
    its boxes, see-through panels (panels : rects). Made in pieces (a generator : a key can come between
    them, see advance) ; its result : the surface. Not kept : the screens keep what they draw over it
    '''
    width, height = places.width, places.height
    if source[0] == 'video':
        # Its colour where the video is seen (darkened by itself), the column and the panels plain
        surface = pygame.Surface((width, height), 0, screen.screen)
        surface.fill(source[1])
        if places.column:
            pygame.draw.rect(surface, mix(source[1], colours['column'], colours['column-alpha'] / 255),
                             (0, 0, places.column.width, places.column.height))
        for rect in panels:
            radius = places.px(30)
            cshapes.rect(surface, mix(source[1], colours['glass'], colours['glass-alpha'] / 255), rect, border_radius=radius)
            cshapes.rect(surface, colours['glass-line'], rect, max(1, places.px(2)), border_radius=radius)
        yield
        return surface
    size = (max(16, width // 4), max(16, height // 4))
    if source[0] == 'none':
        small = pygame.Surface(size, 0, 32)
        small.fill(colours['veil'])
    else:
        if source[0] in ('image', 'logo') and source[1] not in MEDIUM:
            load(source[1])
            yield
        known = (source, size, colours['veil']) in SMALL
        small = small_picture(screen, source, size, colours)
        if not known:
            yield
        small = small.copy()
    small.blit(veil_of(colours, places, size, panels), (0, 0))
    yield
    # Enlarged twice smooth, then twice as it is : 45 ms on a Pi 3 instead of 81 (it is blurred : the same) ;
    # not made like the screen (33 ms) : it is copied on it at once
    half = pygame.transform.smoothscale(small, (max(1, width // 2), max(1, height // 2)))
    surface = pygame.transform.scale(half, (width, height))
    for rect in panels:
        cshapes.rect(surface, colours['glass-line'], rect, max(1, places.px(2)), border_radius=places.px(30))
    return surface


def decor(screen, source, colours, places, panels=()):
    ''' The decor made at once (see decor_work) '''
    started = time.perf_counter()
    surface = finished(decor_work(screen, source, colours, places, panels))
    took(screen, f'decor {source[0]}', started)
    return surface


# ----------------------------------------------------------------------------------------- work in pieces
# What the screens make while waiting is cut in pieces (generators : 20 to 80 ms each on a Pi 3), a key
# looked for between them : a key pressed while a screen of 250 ms was made in one go waited for its end.
# What was begun is taken up again where it was : {key : [surface it is drawn on, generator]}
PENDING = {}
PENDING_MAX = 4
# A piece longer than this (s) in the log : a key pressed meanwhile waited that long
LONG_PIECE = 0.08


# The images read and enlarged by a thread of their own (pygame lets the other threads go on while it
# reads a file or enlarges : 175 ms for an image of the panels of Type de jeu on a Pi 3) : the screens
# keep answering the keys meanwhile. {key : future}
WORKER = concurrent.futures.ThreadPoolExecutor(max_workers=1)
ASIDE = {}


def aside(key, make):
    '''
    What make() gives, made by the thread (a generator : its result, waiting a piece at a time). make must
    not convert for the screen (the main thread does it)
    '''
    job = ASIDE.get(key)
    if job is None:
        job = ASIDE[key] = WORKER.submit(make)
    while not job.done():
        yield
        job_wait(job)
    ASIDE.pop(key, None)
    try:
        return job.result()
    except Exception:    # pylint: disable=broad-except
        return None


def job_wait(job):
    ''' A short wait for the thread (a key looked for every 10 ms) '''
    try:
        job.result(timeout=0.01)
    except concurrent.futures.TimeoutError:
        pass
    except Exception:    # pylint: disable=broad-except
        pass


def finished(work):
    ''' A generator run to its end : what it returns '''
    try:
        while True:
            next(work)
    except StopIteration as done:
        return done.value


def made(screen, key, start):
    '''
    The drawing of key : the one kept, else made now on the screen (what was begun while waiting finished
    on its own surface, then copied). start() : the generator drawing it on screen.screen ; it returns the
    surface to keep, None : the whole screen
    '''
    surface = recall(key)
    if surface is not None:
        return surface
    job = PENDING.pop(key, None)
    if job is None:
        job = [hidden(screen), None]
    with drawing_on(screen, job[0]):
        result = finished(job[1] if job[1] is not None else start())
    return keep(key, result if result is not None else job[0])


def animate(screen):
    ''' The animated background goes on while screens are prepared (4 s of work : it stood still) '''
    animated = getattr(screen, 'bganim', None)
    if animated is not None:
        animated.tick()


def advance(screen, key, start):
    '''
    A drawing made while waiting, piece by piece on a surface of its own, kept when ended. False : stopped
    by a key (taken up again at the next call), True : made
    '''
    if key in DRAWN:
        return True
    if pressed(screen):
        return False
    job = PENDING.pop(key, None)
    if job is None:
        job = [hidden(screen), None]
    # (the last one begun : the last forgotten)
    PENDING[key] = job
    while len(PENDING) > PENDING_MAX:
        PENDING.pop(next(iter(PENDING)))
    with drawing_on(screen, job[0]):
        if job[1] is None:
            job[1] = start()
        try:
            while True:
                started = time.perf_counter()
                next(job[1])
                spent = time.perf_counter() - started
                animate(screen)
                if spent > LONG_PIECE:
                    screen.logs.debug(f"Journey : a piece of {key[:2]} took {int(spent * 1000)} ms")
                if pressed(screen):
                    return False
        except StopIteration as done:
            result = done.value
    PENDING.pop(key, None)
    keep(key, result if result is not None else job[0])
    return True


def warm_start(screen):
    '''
    While the main menu waits (after its logos) : the decor of Qui joue ? and Type de jeu made in advance,
    one step at each call (its image read, 400 ms on a Pi 3 ; then made small and blurred). True : nothing
    more to do (950 ms at the first Qui joue ? instead of 250 without it)
    '''
    if not used(screen, 'games'):
        return True
    if pressed(screen):
        return False
    source = source_of(screen, None, {'none': 'none', 'image': 'image'}.get(settings(screen)['decor'], 'theme'))
    kind, value = source
    if kind not in ('theme', 'image') or isinstance(value, tuple) or not value:
        return True
    if value not in MEDIUM:
        started = time.perf_counter()
        found = load(value) is not None
        took(screen, 'decor image read in advance', started)
        return not found
    if MEDIUM[value] is None:
        return True
    places = Places(screen, settings(screen)['column'])
    started = time.perf_counter()
    small_picture(screen, source, (max(16, places.width // 4), max(16, places.height // 4)), palette(screen))
    took(screen, 'decor made in advance', started)
    return True

# A key held : repeated after this delay, at this interval (ms), on the screens of the journey
REPEAT = (350, 70)


@contextlib.contextmanager
def repeating():
    ''' The keys held repeated while a screen of the journey runs (← → held : the games go by) '''
    pygame.key.set_repeat(*REPEAT)
    try:
        yield
    finally:
        pygame.key.set_repeat()


@contextlib.contextmanager
def drawing_on(screen, surface):
    ''' The drawings of the screen made on surface for a while (a tile, a screen made in advance) '''
    shown = screen.screen
    screen.screen = surface
    try:
        yield surface
    finally:
        screen.screen = shown


def hidden(screen):
    ''' A surface as the screen, not shown : the screens to come drawn on it '''
    return pygame.Surface(screen.screen.get_size(), 0, screen.screen)


FILES = {}


def new_visit():
    '''
    A new game being set up (Qui joue ? opened) : the logos which are chosen at random in their folder
    (logos_menu/fun : fun_1, fun_2...) drawn again, the same ones then kept until the game
    '''
    for key in [key for key in FILES if str(key[0]).startswith('logos_menu/')]:
        del FILES[key]


def image_file(screen, name):
    '''
    The file of an image of the game or of the theme (logos_menu/Castle...) : the same all along (a folder
    of images gives one at random each time : the screens drawn in advance would not be those shown)
    '''
    key = (name, getattr(screen.file_class, 'theme_dir', None))
    if key not in FILES:
        try:
            FILES[key] = screen.file_class.get_full_filename(name, 'images')
        except Exception:    # pylint: disable=broad-except
            FILES[key] = None
    return FILES[key]


def context(screen):
    ''' What the main loop gave to prepare the screens to come (favorites, players, category, preferred games) '''
    given = getattr(screen, 'journey_context', None)
    return given if isinstance(given, dict) else {}


# ----------------------------------------------------------------------------------------- the steps
STEP_KEYS = ('step-players', 'step-type', 'step-game', 'step-options')
# The menu of the main loop of each step (a step touched : back to it)
STEP_MENUS = ('players', 'gamecategory', 'gamelist', 'gameoptions')
_AVATARS = []


def journey(screen):
    '''
    What was chosen in the journey under way : the players, the category, the game, the screens shown
    (only those are gone back to)
    '''
    state = getattr(screen, 'journey', None)
    if not isinstance(state, dict):
        state = {'players': [], 'category': None, 'game': None, 'shown': set()}
        screen.journey = state
    return state


def reached(screen, step, value=None, key=None):
    ''' A step done on its screen : what was chosen (key : players, category, game) '''
    state = journey(screen)
    state['shown'].add(step)
    if key is not None:
        state[key] = value


def step_ids(screen):
    ''' The steps of the column, in their order : an online game being created has its room after its players '''
    ids = list(range(len(STEP_KEYS)))
    return [0, 'room'] + ids[1:] if getattr(screen, 'room_creation', False) else ids


def jump(screen):
    '''
    The menu of the main loop to go back to, when a step was touched in the column (once), None : the
    usual way back
    '''
    step = getattr(screen, 'journey_jump', None)
    screen.journey_jump = None
    if step == 'room':
        return 'room'
    return STEP_MENUS[step] if isinstance(step, int) and 0 <= step < len(STEP_MENUS) else None


def avatar_of(screen, name):
    if not _AVATARS:
        from include import cavatars    # pylint: disable=import-outside-toplevel
        _AVATARS.append(cavatars.Avatars(screen.logs))
    try:
        return _AVATARS[0].of(name)
    except Exception:    # pylint: disable=broad-except
        return None


def category_look(screen, category):
    ''' (text, logo file) of a category as its card of Type de jeu shows it '''
    try:
        menus = screen.menus()
        for button in menus.buttons('categories'):
            result = menus.result(button)
            if result == category or (category == 'favoris' and result in ('favorites', 'favoris')):
                return screen.lang.translate(screen.button_text(button)), logo_file(screen, button.get('logo'))
    except Exception:    # pylint: disable=broad-except
        pass
    return str(category or ''), None


def game_look(screen, game):
    name = str(game).replace(' ', '_')
    key = f'{name}-name'
    text = screen.lang.translate(key)
    return (str(game).replace('_', ' ') if text == key else text), image_file(screen, f'logos_menu/{name}')


def enough_players(screen, limits, players):
    '''
    A game whose limits are (lowest, highest, by pairs) can be played by this number of players. While
    a room of an online game is created, the others are still to come : one of its sizes is enough
    '''
    low, high, pairs = int(limits[0]), int(limits[1]), bool(limits[2])
    sizes = range(max(2, players + 1), (getattr(screen, 'room_size', None) or 12) + 1) if getattr(screen, 'room_creation', False) \
        else (players,)
    return any(low <= size <= high and not (pairs and size % 2) for size in sizes)


def steps(screen, current, players=None, favorite=False, category=None, game=None):
    '''
    The 4 steps (5 for an online game being created, see step_ids) for the screen of the step current (0 to 3, 'room') : [(label, value, icons, state)] ; state :
    done, current, todo, favorite (the options of a favorite : no screen). category, game : those of the
    screen to come (prepared while waiting), else those chosen
    '''
    translate = screen.lang.translate
    state = journey(screen)
    names = list(state.get('players') or [])
    count = len(names) or int(players or 0)
    out = []
    ids = step_ids(screen)
    for index in ids:
        label = translate('step-room' if index == 'room' else STEP_KEYS[index])
        if index == current:
            out.append((label, '', [], 'current'))
            continue
        if ids.index(index) > ids.index(current):
            if index == 3 and favorite:
                out.append((label, translate('journey-from-favorite'), [], 'favorite'))
            else:
                out.append((label, '', [], 'todo'))
            continue
        value, icons = '', []
        if index == 0:
            value = translate('journey-player-one' if count == 1 else 'journey-players').replace('{count}', str(count))
            icons = [avatar_of(screen, name) for name in names[:3]]
            icons = [icon for icon in icons if icon]
        elif index == 'room':
            value = str(state.get('room') or '')
        elif index == 1:
            value, logo = category_look(screen, category or state.get('category'))
            icons = [logo] if logo else []
        elif index == 2:
            value, logo = game_look(screen, game or state.get('game') or '')
            icons = [logo] if logo else []
        out.append((label, value, icons, 'done'))
    return out


def draw_steps(screen, colours, places, entries):
    '''
    The column (the band) of the steps. The rects of the steps done whose screen was shown {step : rect}
    (touched : back to it)
    '''
    if places.column is None:
        return {}
    px = places.px
    shown = journey(screen)['shown']
    target = screen.screen
    touch = {}
    ids = step_ids(screen)
    ids = ids if len(ids) == len(entries) else list(range(len(entries)))
    step_text = screen.lang.translate('journey-step')
    if places.portrait:
        brand = font(screen, px(22)).render('RASPYDARTS', True, colours['brand'])
        target.blit(brand, (px(24), px(16)))
        width = (places.width - px(24) * 2 - px(12) * (len(entries) - 1)) // len(entries)
        for index, (label, value, icons, state) in enumerate(entries):
            x, y = px(24) + index * (width + px(12)), px(52)
            rect = pygame.Rect(x, y, width, max(px(56), places.column.height - px(72)))
            step_card(screen, colours, places, rect, index, label, value, icons, state, step_text, small=True)
            if state == 'done' and ids[index] in shown:
                touch[ids[index]] = rect
        return touch
    brand = font(screen, px(26)).render('RASPYDARTS', True, colours['brand'])
    target.blit(brand, (px(36), px(34)))
    y = px(90)
    for index, (label, value, icons, state) in enumerate(entries):
        height = px(72) if state == 'todo' else px(104)
        rect = pygame.Rect(px(20), y, max(px(100), places.column.width - px(40)), height)
        step_card(screen, colours, places, rect, index, label, value, icons, state, step_text)
        if state == 'done' and ids[index] in shown:
            touch[ids[index]] = rect
        y += height + px(12)
    return touch


def step_card(screen, colours, places, rect, index, label, value, icons, state, step_text, small=False):
    ''' One step of the column '''
    px = places.px
    target = screen.screen
    pad = px(16) if small else px(18)
    radius = px(16) if small else px(18)
    if state == 'current':
        glow(screen, rect, colours['accent'], colours['dark'], spread=px(20), strength=90, radius=radius)
        cshapes.rect(target, colours['accent'], rect, border_radius=radius)
        head = font(screen, px(18) if small else px(20)).render(step_text.replace('{number}', str(index + 1)).upper(), True,
                                                              colours['step-sub'])
        target.blit(head, (rect.x + pad, rect.y + px(12) if small else rect.y + px(14)))
        name = fitted(screen, label, px(34) if small else px(42), rect.width - 2 * pad, colours['accent-text'])
        target.blit(name, name.get_rect(midleft=(rect.x + pad, rect.y + (px(74) if small else px(66)))))
        return
    if state == 'todo':
        cshapes.rect(target, colours['todo'], rect, max(1, px(2)), border_radius=radius)
        name = fitted(screen, label, px(30) if small else px(32), rect.width - 2 * pad, colours['todo-text'])
        target.blit(name, name.get_rect(midleft=(rect.x + pad, rect.centery)))
        return
    # Done (or filled by a favorite) : its name small, its icons, what was chosen
    cshapes.rect(target, colours['done'], rect, border_radius=radius)
    head = font(screen, px(18) if small else px(20)).render(label.upper(), True, colours['muted'])
    target.blit(head, (rect.x + pad, rect.y + (px(12) if small else px(14))))
    middle = rect.y + (px(76) if small else px(68))
    radius_icon = px(17) if small else px(20)
    step = px(20) if small else px(26)
    x = rect.x + pad + radius_icon - px(6)
    for icon in icons[:3]:
        disc = round_image(icon, 2 * radius_icon) if icon else None
        if disc is not None:
            cshapes.circle(target, colours['done'], (x, middle), radius_icon + max(1, px(2)))
            target.blit(disc, (x - radius_icon, middle - radius_icon))
        x += step
    left = x - step + radius_icon + px(8) if icons else rect.x + pad
    text = fitted(screen, value, px(28) if small else px(34), rect.right - px(10) - left, colours['text'])
    target.blit(text, text.get_rect(midleft=(left, middle)))
    corner = (rect.right - px(22), rect.y + px(22))
    if state == 'favorite':
        star(screen, corner, px(12), colours['favorite'])
    else:
        cchoice.tick(screen, corner, px(18) if small else px(20), colours['ok'])


# ----------------------------------------------------------------------------------------- drawn shapes
def star(screen, centre, radius, colour):
    ''' A star (★) drawn : the fonts of the themes rarely have it '''
    points = []
    for index in range(10):
        angle = math.pi / 2 + index * math.pi / 5
        length = radius if index % 2 == 0 else radius * 0.42
        points.append((centre[0] + length * math.cos(angle), centre[1] - length * math.sin(angle)))
    cshapes.polygon(screen.screen, tuple(colour)[:3], points)


def save_icon(screen, centre, size, colour):
    ''' A floppy disk (Enregistrer) '''
    x, y = centre
    body = pygame.Rect(0, 0, size, int(size * 1.05))
    body.center = (x, y)
    cshapes.rect(screen.screen, colour, body, max(2, size // 8), border_radius=max(1, size // 6))
    pygame.draw.rect(screen.screen, colour, (body.x + size // 4, body.y, size // 2, int(size * 0.36)))


def chevron(screen, centre, size, colour, direction=1, width=3):
    x, y = centre
    half = size / 2
    points = [(x - half / 2 * direction, y - half), (x + half / 2 * direction, y), (x - half / 2 * direction, y + half)]
    thick = max(2, int(width))
    for start, end in zip(points, points[1:]):
        cshapes.line(screen.screen, colour, start, end, thick)
    # (the elbow : the two segments leave a notch, filled by a disc as thick as they are)
    cshapes.circle(screen.screen, colour, (round(points[1][0]), round(points[1][1])), max(2, thick // 2))


def pill(screen, rect, colour, text, text_colour, size):
    ''' A rounded label (a count, +N...) '''
    rect = pygame.Rect(rect)
    cshapes.rect(screen.screen, colour, rect, border_radius=rect.height // 2)
    label = fitted(screen, text, size, rect.width - rect.height // 2, text_colour)
    screen.screen.blit(label, label.get_rect(center=rect.center))
    return rect


def button(screen, colours, places, rect, text, primary=False, focus=False, icon=None):
    '''
    A button of the bottom : a pill, in the colour of what is chosen when it is. The main one (Continuer...) :
    its border in that colour the rest of the time (filled all the time, it looked chosen when it was not)
    '''
    rect = pygame.Rect(rect)
    radius = rect.height // 2
    target = screen.screen
    if focus:
        glow(screen, rect, colours['accent'], colours['dark'], spread=places.px(24), strength=100, radius=radius)
        background, colour = colours['accent'], colours['accent-text']
    else:
        background, colour = colours['button'], colours['button-text']
    cshapes.rect(target, background, rect, border_radius=radius)
    if primary and not focus:
        cshapes.rect(target, colours['accent'], rect, max(2, places.px(4)), border_radius=radius)
    if focus:
        ring = places.px(5)
        cshapes.rect(target, colours['text'], rect.inflate(2 * ring, 2 * ring), max(2, places.px(3)), border_radius=radius + ring)
    room = rect.width - rect.height // 2 - (places.px(46) if icon else 0)
    label = fitted(screen, text, places.px(36), room, colour)
    shift = places.px(18) if icon else 0
    x = rect.centerx + shift - label.get_width() // 2
    target.blit(label, (x, rect.centery - label.get_height() // 2))
    if icon == 'star':
        star(screen, (x - places.px(28), rect.centery), places.px(15), colours['favorite'])
    elif icon == 'save':
        save_icon(screen, (x - places.px(30), rect.centery), places.px(24), colour)
    return rect


def title_place(places, y, size=96):
    ''' The place of the question of the screen where it is drawn without one of its own '''
    height = int(math.ceil(places.px(size) * 1.25)) + 1
    return pygame.Rect(places.left, places.px(y), places.right - places.left, height)


def title(screen, colours, places, text, rect, size=96):
    '''
    The question of the screen (Qui joue ?) in rect, its letters as high as size (smaller in a rect lower
    than them) : its surface (kept)
    '''
    rect = pygame.Rect(rect)
    size = min(places.px(size), max(8, int(rect.height / 1.25)))

    def make():
        return fitted(screen, text, size, rect.width, colours['title'])
    surface = remembered(IMAGES, ('title', text, tuple(rect), size, colours['title'], screen.defaultfontpath), make, IMAGES_MAX)
    screen.screen.blit(surface, rect.topleft)
    return surface


def look_button(screen, colours, places, rect, text, given, place, menu, primary=False, focus=False, icon=None):
    '''
    A button of the bottom with the name and the look chosen for it in Modifier les écrans (buttons of
    the part given : its shape, colours, images, icon, drawn as the buttons of the menus), else a pill
    '''
    looks = given.get('buttons') if isinstance(given, dict) else None
    drawn, text = cchoice.own_look(screen, looks, place, menu_of(screen, menu), rect, text, focus)
    if drawn is not None:
        return drawn
    return button(screen, colours, places, rect, text, primary=primary, focus=focus, icon=icon)
