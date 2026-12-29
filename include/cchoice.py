'''
The screens of the choice of a game (Type de jeu, Choix du jeu, Options du jeu) : the bar of the
steps at the top, the line of help under it, the cards. Their colours : those of the tiles
(Personnaliser le thème > Tuiles, see include/cplayersscreen.py tile_look), so they follow the theme
and what was chosen on the borne
'''
import pygame

from include import cmenustyle, cshapes
from include.cplayersscreen import tile_look

# The steps of a local game, from the players to the game : texts of the language files
STEPS = ('step-players', 'step-type', 'step-game', 'step-options', 'step-play')
# The step of each screen (menu of the files) : the bar shows those before as done
STEP_OF_MENU = {'categories': 2, 'games': 3, 'options': 4}
# Height of the bar of the steps and of the line of help (fraction of the smaller side of the screen :
# the height in landscape, the width in portrait)
BAR_HEIGHT = 0.1
HELP_TOP = 0.122
HELP_HEIGHT = 0.052
# Green of a step done when the theme gives none
DONE_COLOUR = (40, 170, 90)


def visible(colour):
    ''' A colour drawn : not None, not transparent (Transparente : alpha 0) '''
    return colour is not None and not (len(colour) > 3 and colour[3] == 0)


def mix(first, second, share):
    ''' first, then second for share (0 to 1) '''
    return tuple(int(a + (b - a) * share) for a, b in zip(first[:3], second[:3]))


def light(colour):
    ''' A light colour (dark text over it) '''
    red, green, blue = colour[:3]
    return 0.299 * red + 0.587 * green + 0.114 * blue > 150


def distance(first, second):
    ''' How different two colours are '''
    return sum(abs(a - b) for a, b in zip(first[:3], second[:3]))


def readable(text, background):
    ''' The text colour, or black or white when it is too close to its background '''
    if visible(text) and distance(text, background) > 200:
        return tuple(text[:3])
    return (20, 20, 24) if light(background) else (245, 245, 247)


def colours(screen):
    '''
    The colours of the cards : those of the tiles (Auto : those of the menus), always solid (a
    transparent tile, as in some themes : the colour of the buttons, else a grey) so that they read
    over any background. muted : the text softened (a description), accent : the frame of the card
    chosen
    '''
    look = tile_look(screen.colorset)
    menu = screen.colorset
    text = look['tile-text'] if visible(look['tile-text']) else tuple(menu['menu-text-black'])
    card = next((tuple(colour[:3]) for colour in (look['tile-bg'], menu.get('menu-buttons')) if visible(colour)),
                (235, 235, 238) if not light(text) else (38, 38, 44))
    selected = next((tuple(colour[:3]) for colour in (look['tile-selected'], menu.get('menu-selected'))
                     if visible(colour) and distance(colour, card) > 60), mix(card, (0, 0, 0) if light(card) else (255, 255, 255), 0.3))
    text = readable(text, card)
    text_selected = readable(look['tile-text-selected'] or menu['menu-text-white'], selected)
    accent = next((tuple(colour[:3]) for colour in (look['tile-border'], menu.get('menu-border'), menu.get('menu-selected'))
                   if visible(colour) and distance(colour, selected) > 150), text_selected)
    done = menu.get('menu-ok') or DONE_COLOUR
    return {'card': card, 'selected': selected, 'text': text, 'text-selected': text_selected,
            'muted': mix(text, card, 0.3), 'muted-selected': mix(text_selected, selected, 0.25),
            'accent': accent, 'done': tuple(done)[:3], 'look': look}


def font(screen, size):
    ''' The font of the theme (or the one chosen on the borne), at this height in pixels '''
    return screen.font(screen.defaultfontpath, max(8, int(size)))


def fitted(screen, text, size, width, colour):
    ''' The text at this height, made smaller until it fits in width '''
    size = int(size)
    while True:
        surface = font(screen, size).render(str(text), True, colour[:3])
        if surface.get_width() <= width or size <= 10:
            return surface
        size = int(size * 0.92)


def wrapped(screen, text, size, width, colour, lines=3):
    '''
    The text cut into lines as wide as width, at most lines (the last one ended by « … ») : the
    surfaces of its lines
    '''
    used = font(screen, size)
    rows, row = [], ''
    for word in str(text).split():
        attempt = f'{row} {word}'.strip()
        if used.size(attempt)[0] <= width or not row:
            row = attempt
        else:
            rows.append(row)
            row = word
    if row:
        rows.append(row)
    if len(rows) > lines:
        rows = rows[:lines]
        last = rows[-1]
        while last and used.size(last + '…')[0] > width:
            last = last[:-1]
        rows[-1] = last.rstrip(' ,.;:') + '…'
    return [used.render(row, True, colour[:3]) for row in rows]


def rounded(screen, rect, colour, radius, alpha=255, width=0):
    ''' A rounded rectangle, filled or (width) its border only, maybe see-through '''
    if not visible(colour):
        return
    rect = pygame.Rect(rect)
    if alpha >= 255 or width:
        cshapes.rect(screen.screen, colour[:3], rect, width, border_radius=max(0, int(radius)))
        return
    layer = pygame.Surface(rect.size, pygame.SRCALPHA, 32)
    if cshapes.active() and int(radius) >= 3:
        # (a new transparent layer, drawn all over : the box with smooth corners)
        layer.blit(cmenustyle.smooth_box(rect.size, tuple(colour[:3]) + (int(alpha),), max(0, int(radius))), (0, 0), special_flags=pygame.BLEND_RGBA_MAX)
    else:
        pygame.draw.rect(layer, tuple(colour[:3]) + (int(alpha),), layer.get_rect(), border_radius=max(0, int(radius)))
    screen.screen.blit(layer, rect.topleft)


def own_look(screen, looks, place, menu, rect, text, focus, state=None):
    '''
    A button of the bottom with the name and the look chosen for it in Modifier les écrans (looks :
    {place : its shape, shadow, icon, images, colours, text}) drawn as the buttons of the menus.
    (its rect, None : no look of its own, to be drawn by the screen ; its text)
    '''
    look = looks.get(place) if isinstance(looks, dict) else None
    if not isinstance(look, dict):
        return None, text
    text = screen.lang.translate(screen.look_text(look, text))
    if not any(key not in ('id', 'text') for key in look):
        return None, text
    shown = {key: value for key, value in look.items() if key != 'id'}
    # (the look of its text kept : size, colour)
    given = look.get('text')
    styled = isinstance(given, dict) and not set(given) <= screen.LANGUAGES
    shown.update({'id': place, 'text': dict(given, text=text) if styled else text})
    return pygame.Rect(screen.draw_menu_footer(menu, shown, focus, rect=rect, state=state)), text


def tick(screen, centre, size, colour):
    ''' A tick (✓) drawn : the fonts of the themes rarely have it '''
    x, y = centre
    points = [(x - size * 0.45, y), (x - size * 0.12, y + size * 0.33), (x + size * 0.5, y - size * 0.35)]
    thick = max(2, int(size * 0.2))
    for start, end in zip(points, points[1:]):
        cshapes.line(screen.screen, colour[:3], start, end, thick)
    # (the elbow : the two segments leave a notch, filled by a disc as thick as they are)
    cshapes.circle(screen.screen, colour[:3], (round(points[1][0]), round(points[1][1])), max(2, thick // 2))


def steps_bar(screen, current):
    '''
    The bar of the steps at the top of the screen : those done ticked, the current one
    standing out, those to come softened. The rect of the bar
    '''
    look = colours(screen)
    width, height = screen.res_x, screen.res_y
    bar = pygame.Rect(0, 0, width, int(min(width, height) * BAR_HEIGHT))
    rounded(screen, bar, look['card'], 0, alpha=235)
    labels = [screen.lang.translate(step) for step in STEPS]
    radius = int(bar.height * 0.26)
    size = bar.height * 0.36
    joint = int(bar.height * 0.4)
    space = int(bar.height * 0.14)
    left = int(width * 0.035)
    # Smaller when the steps do not fit (portrait, long words) ; then the labels of those not
    # current hidden, then the circles and the joints smaller
    room = width - 2 * left

    def needed(shown_all):
        widths = [font(screen, size * (1.12 if index == current else 1)).size(label)[0]
                  for index, label in enumerate(labels, 1) if shown_all or index == current]
        return sum(widths) + len(labels) * (2 * radius + space) + (len(labels) - 1) * (joint + 2 * space)

    while needed(True) > room and size >= bar.height * 0.22:
        size *= 0.92
    short = needed(True) > room
    while short and needed(False) > room and radius > bar.height * 0.12:
        radius = int(radius * 0.9)
        joint = int(joint * 0.85)
        space = max(2, int(space * 0.85))
    total = needed(not short)
    # (centred when there is room left in short mode)
    if short:
        left = max(left, (width - total) // 2)
    x = left
    middle = bar.centery
    for index, label in enumerate(labels, 1):
        done, now = index < current, index == current
        circle = look['done'] if done else look['accent'] if now else look['muted']
        cshapes.circle(screen.screen, circle[:3], (x + radius, middle), radius)
        if done:
            tick(screen, (x + radius, middle), radius * 1.1, (255, 255, 255))
        else:
            number = font(screen, radius * 1.4).render(str(index), True, readable((255, 255, 255), circle))
            screen.screen.blit(number, number.get_rect(center=(x + radius, middle)))
        x += 2 * radius + space
        if not short or now:
            colour = look['text'] if (done or now) else look['muted']
            text = font(screen, size * (1.12 if now else 1)).render(label, True, colour[:3])
            screen.screen.blit(text, (x, middle - text.get_height() // 2))
            x += text.get_width()
        if index < len(labels):
            x += space
            pygame.draw.line(screen.screen, look['muted'], (x, middle), (x + joint, middle), max(2, bar.height // 40))
            x += joint + space
    return bar


def help_line(screen, text):
    ''' The line of help under the bar of the steps (the subtitle of the menu). Its rect '''
    if not text:
        return None
    look = colours(screen)
    side = min(screen.res_x, screen.res_y)
    height = int(side * HELP_HEIGHT)
    surface = fitted(screen, text, height * 0.62, int(screen.res_x * 0.94) - 2 * height, look['text'])
    rect = pygame.Rect(0, 0, surface.get_width() + 2 * height, height)
    rect.midtop = (screen.res_x // 2, int(side * HELP_TOP))
    rounded(screen, rect, look['card'], height // 2, alpha=235)
    screen.screen.blit(surface, surface.get_rect(center=rect.center))
    return rect


def header(screen, menu_name, title, subtitle, steps=True):
    '''
    The top of a screen of the choice : the steps (the title : the current one ; steps False : outside
    a game, the options of a favorite), the help
    '''
    if steps:
        steps_bar(screen, STEP_OF_MENU.get(menu_name, 1))
    help_line(screen, subtitle)


# The zone of the cards of Type de jeu (parts of the screen), landscape and portrait
CARDS_ZONE = {'landscape': (0.05, 0.21, 0.9, 0.59), 'portrait': (0.04, 0.115, 0.92, 0.77)}


def cards_area(screen, menu=None):
    '''
    The zone of the cards : the one moved in Modifier les écrans (places / places_portrait of the menu
    categories : {cards: {x, y, width, height}}), else the one of always
    '''
    kind = 'portrait' if screen.res_y > screen.res_x else 'landscape'
    x, y, w, h = CARDS_ZONE[kind]
    own = ((menu or {}).get('places_portrait' if kind == 'portrait' else 'places') or {}).get('cards')
    try:
        x, y, w, h = float(own['x']), float(own['y']), float(own['width']), float(own['height'])
    except (KeyError, TypeError, ValueError):
        pass
    return pygame.Rect(int(x * screen.res_x), int(y * screen.res_y), int(w * screen.res_x), int(h * screen.res_y))


def cards_places(screen, count, area=None):
    '''
    The places of count cards (Type de jeu) in their zone (area, else the one of always) : in a row,
    or two per row on a screen taller than wide
    '''
    width, height = screen.res_x, screen.res_y
    area = pygame.Rect(area) if area is not None else cards_area(screen)
    top = area.y
    bottom = area.bottom
    portrait = height > width
    columns = 2 if portrait else max(1, count)
    rows = (count + columns - 1) // columns
    gap = int(width * 0.023)
    room_w = area.width
    card_w = (room_w - (columns - 1) * gap) // columns
    card_h = (bottom - top - (rows - 1) * gap) // rows
    if not portrait:
        # Not too wide when there are few : as tall as 1.6 times their width at most
        card_w = min(card_w, int(card_h / 1.45))
    else:
        card_h = min(card_h, int(card_w * 1.35))
    used_w = columns * card_w + (columns - 1) * gap
    used_h = rows * card_h + (rows - 1) * gap
    x0 = area.x + (area.width - used_w) // 2
    y0 = top + (bottom - top - used_h) // 2
    places = []
    for index in range(count):
        row, column = divmod(index, columns)
        # (the last row, not full : centred)
        in_row = min(columns, count - row * columns)
        shift = (columns - in_row) * (card_w + gap) // 2
        places.append(pygame.Rect(x0 + shift + column * (card_w + gap), y0 + row * (card_h + gap), card_w, card_h))
    return places


def card(screen, rect, selected, logo_path, title, description, chip=None, shortcut=None, available=True):
    '''
    A card of Type de jeu : its shortcut in a corner, the logo, the title, a description of a few
    lines and a chip at the bottom (the number of games). Returns its rect
    '''
    look = colours(screen)
    rect = pygame.Rect(rect)
    radius = look['look']['tile-radius']
    radius = screen.get_radius(rect.width * 0.08) if radius in (None, 'round') else int(rect.height * min(50, radius) / 100)
    background = look['selected'] if selected else look['card']
    rounded(screen, rect, background, radius)
    if selected:
        border = max(3, int(rect.width * 0.012))
        rounded(screen, rect, look['accent'], radius, width=border)
    text = look['text-selected'] if selected else look['text']
    muted = look['muted-selected'] if selected else look['muted']
    pad = int(rect.width * 0.05)
    if shortcut:
        label = font(screen, rect.height * 0.04).render(str(shortcut), True, muted)
        box = pygame.Rect(rect.x + pad, rect.y + pad, label.get_width() + pad, label.get_height() + pad // 3)
        rounded(screen, box, mix(background, (0, 0, 0), 0.15), box.height // 4)
        screen.screen.blit(label, label.get_rect(center=box.center))
    side = int(min(rect.width * 0.62, rect.height * 0.36))
    logo_top = rect.y + int(rect.height * 0.08)
    if logo_path:
        screen.display_image(logo_path, rect.centerx - side // 2, logo_top, side, side, True, False, False,
                             enabledImage=available)
    y = logo_top + side + int(rect.height * 0.04)
    name = fitted(screen, title, rect.height * 0.085, rect.width - 2 * pad, text)
    screen.screen.blit(name, name.get_rect(midtop=(rect.centerx, y)))
    y += name.get_height() + int(rect.height * 0.02)
    if description:
        for line in wrapped(screen, description, rect.height * 0.045, rect.width - 2 * pad, muted, lines=3):
            screen.screen.blit(line, line.get_rect(midtop=(rect.centerx, y)))
            y += line.get_height()
    if chip:
        label = font(screen, rect.height * 0.042).render(str(chip), True, text)
        box = pygame.Rect(0, 0, label.get_width() + 2 * pad, label.get_height() + pad // 2)
        box.midbottom = (rect.centerx, rect.bottom - pad)
        rounded(screen, box, mix(background, (0, 0, 0), 0.18), box.height // 2)
        screen.screen.blit(label, label.get_rect(center=box.center))
    return rect
