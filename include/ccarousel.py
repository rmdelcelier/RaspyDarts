"""
A menu shown as a carousel (docs/menu/menus.md, section 7.4 ; from the pull request 43 of
nicolasguy30pp) : its buttons are cards on a wheel, the chosen one in the middle, larger. For the
main menu and Divers (layout: carousel). The cards are drawn by cmenustyle with the look the theme
gives to the buttons ; the wheel goes where area says, its cards as large as carousel says
(Modifier les écrans changes both). The buttons which leave the menu (Retour, Quitter...), or with
carousel: false, stay out of the wheel, at their place

On a Pi 3, a card made smaller smoothly costs 40 to 100 ms : each card is made once for each place
of the wheel (Wheel.pose, the next ones while the menu waits), a turn only stretches these pictures
"""

import time
from functools import partial

import pygame

from include import cmenustyle
from include import cshapes

# The menus which can be a carousel
MENUS = ('main', 'miscellaneous')
ORIENTATIONS = ('horizontal', 'vertical')
# Out of the wheel unless the button says carousel: true
OUT = ('back', 'update', 'reset', 'restart', 'desktop', 'shutdown', 'infos', 'activity', 'online_players')
# {(vertical wheel, screen on its side) : (area, width and height of a card in the area)}
PLACES = {
    (False, False): ({'x': '2%', 'y': '16%', 'width': '96%', 'height': '68%'}, 0.30, 0.90),
    (False, True): ({'x': '2%', 'y': '18%', 'width': '96%', 'height': '56%'}, 0.62, 0.90),
    (True, False): ({'x': '18%', 'y': '14%', 'width': '64%', 'height': '72%'}, 0.75, 0.36),
    (True, True): ({'x': '5%', 'y': '16%', 'width': '90%', 'height': '66%'}, 0.85, 0.24),
}
# Size and opacity of the cards beside the chosen one ; those after them : this part of both
SIDE_SIZE, SIDE_OPACITY = 0.63, 0.6
FARTHER = 0.62
# Cards seen on each side of the chosen one
SIDES = 2
# A turn of the wheel (s) : as many pictures as this machine draws meanwhile
TURN = 0.22
# The edge of a card the farthest from the middle : this part narrower (a wheel which turns from
# left to right ; from top to bottom, it would bend the letters)
TILT = 0.065
# The rounding of the corners of a card, at most (in part of the smallest side of the screen)
ROUND = 0.045


def wanted(name, menu):
    ''' This menu shown as a carousel '''
    return name in MENUS and str(menu.get('layout')) == 'carousel'


def in_wheel(button):
    ''' A button of the wheel (else at its place) '''
    if button.get('footer'):
        return False
    said = button.get('carousel')
    return said if isinstance(said, bool) else str(button.get('action')) not in OUT


def block_of(menu):
    ''' The settings of the carousel of a menu '''
    block = menu.get('carousel')
    return block if isinstance(block, dict) else {}


def is_vertical(menu):
    return str(block_of(menu).get('orientation')) == 'vertical'


def part(value, default, low, high):
    ''' A number of the settings, in its limits '''
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    return max(low, min(high, float(value)))


def card_part(menu, size):
    ''' (width, height) of the chosen card, in parts of the area '''
    _, width, height = PLACES[(is_vertical(menu), size[1] > size[0])]
    block = block_of(menu)
    return part(block.get('width'), width, 0.05, 1.0), part(block.get('height'), height, 0.05, 1.0)


def area_of(menu, units):
    ''' The place of the wheel on the screen '''
    size = (units.width, units.height)
    area = cmenustyle.merge(PLACES[(is_vertical(menu), size[1] > size[0])][0], menu.get('area') or {})
    return pygame.Rect(cmenustyle.place_rect({**area, 'anchor': 'top_left'}, units))


def row(size, count, others):
    '''
    The places of count buttons in a row at the bottom of the screen, between the others there
    '''
    width, height = size
    low = pygame.Rect(0, int(height * 0.885), width, int(height * 0.08))
    left, right = int(width * 0.03), int(width * 0.97)
    for rect in others:
        if rect.colliderect(low):
            if rect.centerx < width / 2:
                left = max(left, rect.right + width // 50)
            else:
                right = min(right, rect.x - width // 50)
    gap = width // 60
    wide = max(20, min(int(width * (0.4 if height > width else 0.2)), (right - left - gap * (count - 1)) // max(1, count)))
    start = (left + right - wide * count - gap * (count - 1)) // 2
    return [pygame.Rect(start + place * (wide + gap), low.y, wide, low.height) for place in range(count)]


def clear_area(area, rects):
    '''
    The usual place of a wheel, made less high so that it is not under the buttons which stay on the
    screen (under them all the same when they would leave it less than a third of its height)
    '''
    top, bottom = area.top, area.bottom
    for rect in rects:
        if rect.colliderect(area):
            if rect.centery > area.centery:
                bottom = min(bottom, rect.top - area.height // 40)
            else:
                top = max(top, rect.bottom + area.height // 40)
    return pygame.Rect(area.x, top, area.width, bottom - top) if bottom - top > area.height / 3 else pygame.Rect(area)


def between(values, distance):
    ''' The value at this distance from the middle, values : those at 0, 1, 2... '''
    low = min(int(distance), len(values) - 1)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * min(1.0, distance - low)


def straight(surface):
    '''
    A picture drawn on a transparent surface (its colours are then those already blended) made as
    those of a file, for the blending of SDL : 3 ms a card on a Pi 3, 30 ms with the one of pygame
    '''
    # (Pillow, not numpy : the game does without it, for the memory)
    from PIL import Image    # pylint: disable=import-outside-toplevel
    size = surface.get_size()
    picture = Image.frombuffer('RGBa', size, pygame.image.tobytes(surface, 'RGBA'), 'raw', 'RGBa', 0, 1).convert('RGBA')
    return pygame.image.frombytes(picture.tobytes(), size, 'RGBA').convert_alpha()


def tilted(picture, sign):
    ''' A card beside the chosen one : its edge the farthest from it narrower '''
    width, height = picture.get_size()
    result = pygame.Surface((width, height), pygame.SRCALPHA)
    for start in range(0, width, 4):
        thick = min(4, width - start)
        gap = int(TILT * height * (start / width if sign > 0 else 1 - start / width))
        source = pygame.Rect(start, 0, thick, height)
        target = source.inflate(0, -2 * gap)
        if target.height > 0:
            result.blit(pygame.transform.scale(picture.subsurface(source), target.size), target, special_flags=pygame.BLEND_RGBA_ADD)
    return result


class Wheel:
    '''
    The cards of a menu : their pictures, and where they go
    '''
    def __init__(self, screen, menu, buttons, area=None):
        self.screen, self.menu, self.buttons = screen, menu, buttons
        self.count = len(buttons)
        self.vertical = is_vertical(menu)
        self.units = cmenustyle.Units(screen.screen.get_size(), screen.menus().data.get('resolution'))
        self.area = pygame.Rect(area) if area is not None else area_of(menu, self.units)
        self.card = self.card_of()
        self.middling = None    # (the size of the card between the largest and the smallest : see shape)
        block = block_of(menu)
        side = part(block.get('side_size'), SIDE_SIZE, 0.2, 1.0)
        faded = part(block.get('side_opacity'), SIDE_OPACITY, 0.05, 1.0)
        self.scales = (1.0, side, side * FARTHER, side * FARTHER * FARTHER)
        self.opacities = (1.0, faded, faded * FARTHER, 0.0)
        gap = cmenustyle.merge({'x': '1%', 'y': '1%'}, menu.get('gap') or {})
        space = self.units.length(gap['y'], 'y') if self.vertical else self.units.length(gap['x'], 'x')
        self.styles = [self.style_of(button) for button in buttons]
        if self.widen():
            self.styles = [self.style_of(button) for button in buttons]
        # (cards made of images : often less high than their room)
        length = max([self.shape(index)[1 if self.vertical else 0] for index in range(self.count)] or [8])
        self.offsets = [0.0]
        for before, after in zip(self.scales, self.scales[1:]):
            self.offsets.append(self.offsets[-1] + (before + after) * length / 2 + space)
        self.shortcuts = screen.chosen_shortcuts(cmenustyle.merge(
            {'show': screen.colorset.get('main-sub-menu-shortcuts') is not None, 'format': '{key}', 'position': 'top_left'},
            menu.get('shortcuts') or {}))
        self.shortcuts['show'] = self.shortcuts.get('show') or screen.revealed
        self.poses = {}

    def card_of(self):
        ''' The size of the chosen card '''
        width, height = card_part(self.menu, self.screen.screen.get_size())
        return max(8, int(self.area.width * width)), max(8, int(self.area.height * height))

    def widen(self):
        '''
        A wheel which turns from left to right, its cards made of long images (the bars of a list) :
        they would be tiny, their room twice as wide, unless its width is chosen
        '''
        if self.vertical or 'width' in block_of(self.menu) or not self.count or \
                max(self.shape(index)[1] for index in range(self.count)) > 0.35 * self.card[1]:
            return False
        self.card, self.middling = (min(int(self.area.width * 0.7), self.card[0] * 2), self.card[1]), None
        return True

    def style_of(self, button):
        '''
        The look of a card : the one of the button ; without an image, corners not too round, its
        text as large as the one of the other cards, on several lines, beside its icon, or under it
        on a card which is not wide ; then the look of the cards (carousel: card)
        '''
        screen = self.screen
        style = screen.button_style(self.menu, button)
        look = block_of(self.menu).get('card')
        look = look if isinstance(look, dict) else {}
        if not screen.made_of_image(style):
            width, height = self.card
            icon = screen.button_icon(button)
            icon = bool(icon) and screen.menu_painter().image(icon) is not None
            if height > 0.6 * width:
                side = 0.66 * min(width, height) / height
                box = [0.06, 0.08 + side, 0.88, 0.86 - side] if icon else [0.06, 0.1, 0.88, 0.8]
                text = {'box': box, 'size': 0.14 * min(1.0, width / height), 'lines': 3}
            else:
                left = 0.85 * height / width if icon else 0.05
                text = {'box': [left, 0.08, 0.95 - left, 0.84], 'size': 0.34, 'lines': 2}
            icon = {'position': 'top', 'size': 0.66} if height > 0.6 * width else {'position': 'left', 'size': 0.66}
            if 'size' in (look.get('text') or {}):
                text = {}
            style = self.less_round(cmenustyle.merge(style, {'icon': icon, 'text': {'align': 'center', 'position': 'center', **text}}))
        return cmenustyle.merge(style, look)

    def less_round(self, style):
        ''' Corners which follow the height of the button : on a high card, no more than ROUND '''
        most = ROUND * min(self.units.width, self.units.height) / self.card[1]
        style = dict(style)
        for look in [style] + [style[state] for state in cmenustyle.STATES if isinstance(style.get(state), dict)]:
            if look is not style and not ('radius' in look or 'shape' in look):
                continue
            shape = str(look.get('shape') or style.get('shape') or 'rounded')
            radius = 0.5 if shape == 'pill' else look.get('radius', style.get('radius', 0.25))
            if shape in ('pill', 'rounded') and isinstance(radius, (int, float)) and most < radius <= 1:
                changed = {**look, 'shape': 'rounded', 'radius': most}
                if look is style:
                    style = changed
                else:
                    style.update({state: changed for state in cmenustyle.STATES if style.get(state) is look})
        return style

    def shape(self, index):
        '''
        The size of the chosen card : the one it can have (room_taken), a button made of an image not
        much larger than the others (a square one beside bars)
        '''
        width, height = self.room_taken(index)
        if not self.screen.made_of_image(self.styles[index]):
            return width, height
        if self.middling is None:
            areas = sorted(wide * high for wide, high in (self.room_taken(one) for one in range(self.count)))
            self.middling = areas[(len(areas) - 1) // 2]
        scale = min(1.0, (1.2 * self.middling / max(1, width * height)) ** 0.5)
        return max(4, int(width * scale)), max(4, int(height * scale))

    def room_taken(self, index):
        '''
        The size of the chosen card : a button made of an image keeps the proportions its image was
        made for (its place, else its image), the others fill the card
        '''
        width, height = self.card
        style, place = self.styles[index], self.buttons[index].get('place')
        if not self.screen.made_of_image(style):
            return width, height
        if isinstance(place, dict):
            # (an image which keeps its proportions in its place : these)
            own = self.screen.menu_painter().image_rect(style.get('background'), cmenustyle.place_rect(place, self.units)).size
        else:
            path = (style.get('background') or {}).get('image')
            picture = self.screen.menu_painter().image(path) if path else None
            if picture is None:
                return width, height
            own = picture.get_size()
        scale = min(width / max(1, own[0]), height / max(1, own[1]))
        return max(4, int(own[0] * scale)), max(4, int(own[1] * scale))

    def picture(self, index, look):
        ''' The card in this state, at its whole size '''
        screen, button = self.screen, self.buttons[index]
        painter = screen.menu_painter()
        # (its shadow, or its enlarged look, in the picture too)
        rect, bounds = painter.placed(pygame.Rect((0, 0), self.shape(index)), self.styles[index], look)
        around = max(rect.x - bounds.x, bounds.right - rect.right, rect.y - bounds.y, bounds.bottom - rect.bottom)
        whole = rect.inflate(2 * around, 2 * around)
        surface = pygame.Surface(whole.size, pygame.SRCALPHA)
        shown = pygame.Rect((0, 0), self.shape(index))
        shown.center = surface.get_rect().center
        painter.draw_button(surface, shown, self.styles[index],
                            '' if screen.logo_alone(self.menu, button) else screen.styled_text(button),
                            screen.button_icon(button), look, self.units,
                            shortcut=screen.button_label(button, self.menu) if self.shortcuts.get('show') else None,
                            shortcuts=self.shortcuts)
        return straight(surface)

    def pose(self, index, lit, step, sign=0):
        ''' The picture of a card at a place of the wheel (step : 0 the middle, 1, 2), made once '''
        lit = lit and step == 0
        key = (index, lit, step, sign if step else 0)
        found = self.poses.get(key)
        if found is None:
            unavailable = bool(self.buttons[index].get('unavailable'))
            found = self.picture(index, 'disabled' if unavailable else 'selected' if lit else 'normal')
            if step:
                scale = self.scales[step]
                size = (max(2, int(found.get_width() * scale)), max(2, int(found.get_height() * scale)))
                found = pygame.transform.smoothscale(found, size)
                if not self.vertical:
                    found = tilted(found, sign)
                faded = int(255 * self.opacities[step])
                found.fill((255, 255, 255, faded), special_flags=pygame.BLEND_RGBA_MULT)
            self.poses[key] = found
        return found

    def distance(self, index, position):
        ''' How far a card is from the middle, by the shortest way round '''
        return (index - position + self.count / 2) % self.count - self.count / 2

    def forget(self, position):
        ''' Only the pictures near the middle kept (a card is more than a MB) '''
        for key in [key for key in self.poses if abs(self.distance(key[0], position)) > SIDES + 1]:
            del self.poses[key]

    def jobs(self, position):
        ''' The pictures of the next turns, made one at a time while the menu waits (Screen.menu_jobs) '''
        wanted_ = []
        for turn in (1, -1):
            for index in range(self.count):
                away = self.distance(index, position + turn)
                if abs(away) <= SIDES:
                    step = int(abs(away))
                    wanted_.append((index, step == 0, step, (away > 0) - (away < 0)))
        return [partial(self.pose, *key) for key in dict.fromkeys(wanted_) if key not in self.poses]

    def band(self):
        ''' The part of the wheel where its cards go while it turns (without the room around them, nor the dots) '''
        most = [max(sizes) for sizes in zip(*(self.shape(index) for index in range(self.count)))]
        # (their shadow, or their enlarged look)
        rect = pygame.Rect(0, 0, self.area.width, most[1] * 1.12 + 4)
        if self.vertical:
            rect = pygame.Rect(0, 0, most[0] * 1.12 + 4, self.area.height)
        rect.center = self.area.center
        return rect.clip(self.area)

    def draw(self, position, lit=True, look=None):
        '''
        The wheel turned at position (an index, or between two), over the background already there.
        lit : the chosen card in its colours ; look : its state instead. {index : its rect}
        '''
        surface = self.screen.screen
        clip = surface.get_clip()
        surface.set_clip(self.area.clip(clip) if clip else self.area)
        rects = {}
        moving = position != int(position)
        try:
            for index in sorted(range(self.count), key=lambda one: -abs(self.distance(one, position))):
                away = self.distance(index, position)
                far, sign = abs(away), (away > 0) - (away < 0)
                if far >= SIDES + 0.5:
                    continue
                step = min(SIDES, int(far + 0.5))
                picture = self.picture(index, look) if look and step == 0 else self.pose(index, lit, step, sign)
                if moving:
                    ratio = between(self.scales, far) / self.scales[step]
                    picture = pygame.transform.scale(picture, (max(2, int(picture.get_width() * ratio)), max(2, int(picture.get_height() * ratio))))
                shift = int(between(self.offsets, far)) * sign
                center = (self.area.centerx, self.area.centery + shift) if self.vertical else (self.area.centerx + shift, self.area.centery)
                rect = picture.get_rect(center=center)
                if not rect.colliderect(self.area):
                    continue
                surface.blit(picture, rect, special_flags=pygame.BLEND_ALPHA_SDL2)
                rects[index] = rect.clip(self.area)
            if not moving:
                self.marks(surface, int(position + 0.5) % self.count)
        finally:
            surface.set_clip(clip)
        return rects

    def outlines(self):
        ''' The places of the cards, without their pictures (the wheel being resized) '''
        rects = []
        for index in range(self.count):
            away = self.distance(index, 0)
            if abs(away) <= SIDES:
                scale, shift = between(self.scales, abs(away)), int(between(self.offsets, abs(away))) * ((away > 0) - (away < 0))
                rect = pygame.Rect(0, 0, int(self.card[0] * scale), int(self.card[1] * scale))
                rect.center = (self.area.centerx, self.area.centery + shift) if self.vertical else (self.area.centerx + shift, self.area.centery)
                rects.append(rect.clip(self.area))
        return rects

    def marks(self, surface, chosen):
        ''' A dot a card, beside the wheel : where it is (carousel: dots: true ; none without it) '''
        if self.count < 2 or block_of(self.menu).get('dots') is not True:
            return
        small = max(2, int(min(self.units.width, self.units.height) * 0.005))
        length = self.area.height if self.vertical else self.area.width
        step = min(small * 5, int(length * 0.9 / self.count))
        color = self.screen.colorset['menu-text-white']
        for index in range(self.count):
            shift = int((index - (self.count - 1) / 2) * step)
            center = (self.area.right - 3 * small, self.area.centery + shift) if self.vertical else \
                (self.area.centerx + shift, self.area.bottom - 3 * small)
            if index == chosen:
                cshapes.circle(surface, self.screen.colorset['menu-selected'], center, small * 2)
            cshapes.circle(surface, color, center, small if index == chosen else max(1, small * 2 // 3))


def fixed_rects(screen, buttons):
    '''
    The places of the buttons out of the wheel : their own, the one of the buttons at the bottom ;
    without any, in a row at the bottom, between those
    '''
    width, height = screen.screen.get_size()
    units = cmenustyle.Units((width, height), screen.menus().data.get('resolution'))
    rects, free = {}, []
    for number, button in enumerate(buttons):
        if button.get('footer') == 'activity':
            continue
        if button.get('footer'):
            rects[number] = screen.menu_footer_rect(button)
        elif isinstance(button.get('place'), dict):
            rects[number] = pygame.Rect(cmenustyle.place_rect(button['place'], units))
        else:
            free.append(number)
    for number, rect in zip(free, row((width, height), len(free), list(rects.values()))):
        rects[number] = rect
    return rects


class Carousel:
    '''
    A menu shown as a carousel, until a button is chosen
    '''
    def __init__(self, screen, name, items, everything):
        self.screen, self.name, self.everything = screen, name, everything
        self.menus = screen.menus()
        self.menu = self.menus.menu(name)
        self.items = items
        self.cards = [button for button in items if in_wheel(button)]
        self.fixed = [button for button in items if not in_wheel(button)]
        self.index, self.focus = 0, None    # (the card in the middle, the button out of the wheel chosen)
        self.pristine = None
        self.wheel = None
        self.rects, self.zones = {}, {}
        self.turning = block_of(self.menu).get('animation') is not False

    def ident(self, button):
        return self.menus.button_id(button)

    def chosen(self):
        return self.cards[self.index] if self.focus is None else self.fixed[self.focus]

    def choose(self, ident):
        ''' The button of this name chosen (not there : as it is) '''
        for number, button in enumerate(self.cards):
            if self.ident(button) == ident:
                self.index, self.focus = number, None
        for number, button in enumerate(self.fixed):
            if self.ident(button) == ident:
                self.focus = number

    def draw_fixed(self, number):
        ''' A button out of the wheel, over the background '''
        screen, button, lit = self.screen, self.fixed[number], self.focus == number
        if button.get('footer') == 'activity':
            self.rects[number] = pygame.Rect(screen.activities.focus_place(lit))
            return
        if button.get('footer'):
            screen.draw_menu_footer(self.menu, button, lit)
            return
        if button.get('action') == 'online_players':
            screen.online_players_panel(self.rects[number], lit)
            return
        look = 'selected' if lit else 'disabled' if button.get('unavailable') else 'normal'
        shortcuts = self.wheel.shortcuts
        screen.menu_painter().draw_button(
            screen.screen, self.rects[number], screen.button_style(self.menu, button),
            '' if screen.logo_alone(self.menu, button) else screen.styled_text(button), screen.button_icon(button), look,
            self.wheel.units, shortcut=screen.button_label(button, self.menu) if shortcuts.get('show') else None, shortcuts=shortcuts)

    def draw(self, background=False):
        ''' The whole screen '''
        screen = self.screen
        if background or self.pristine is None:
            self.rects = fixed_rects(screen, self.fixed)
            area = None
            if not isinstance(self.menu.get('area'), dict):
                units = cmenustyle.Units(screen.screen.get_size(), screen.menus().data.get('resolution'))
                area = clear_area(area_of(self.menu, units), self.rects.values())
            self.wheel = Wheel(screen, self.menu, self.cards, area)
            self.pristine = screen.styled_background(self.name, self.menu)
        else:
            screen.screen.blit(self.pristine, (0, 0))
        screen.pristine_background = None
        self.zones = self.wheel.draw(self.index, self.focus is None)
        for number in range(len(self.fixed)):
            self.draw_fixed(number)
        screen.update_screen()

    def draw_wheel(self, position, look=None, area=None):
        ''' The wheel only (area : this part of it), and the buttons over it '''
        surface, area = self.screen.screen, area or self.wheel.area
        surface.blit(self.pristine, area, area)
        surface.set_clip(area)
        try:
            self.zones = self.wheel.draw(position, self.focus is None, look)
        finally:
            surface.set_clip(None)
        for number, rect in self.rects.items():
            if rect.colliderect(area):
                self.draw_fixed(number)
        self.screen.update_screen(rect_array=[area.clip(surface.get_rect())])

    def turn(self, delta):
        ''' The wheel turned by delta cards, animated while this machine is fast enough '''
        if not delta or len(self.cards) < 2:
            return
        start = self.index
        self.index = (start + delta) % len(self.cards)
        if self.turning and abs(delta) <= SIDES:
            band = self.wheel.band()
            began, longest, pictures = time.monotonic(), 0, 0
            while True:
                drawn = time.monotonic()
                done = (drawn - began + 0.03) / TURN
                if done >= 1:
                    break
                self.draw_wheel(start + delta * done * done * (3 - 2 * done), area=band)
                took = time.monotonic() - drawn
                longest, pictures = max(longest, took), pictures + 1
                pygame.time.wait(max(1, int(15 - took * 1000)))
            self.screen.logs.debug(f"Carousel : turned in {pictures} pictures, the longest {longest * 1000:.0f} ms")
        self.wheel.forget(self.index)
        self.draw_wheel(self.index)

    def away(self, direction):
        '''
        The arrows across the wheel, or from a button out of it : the closest button this way ; from
        the wheel, nothing this way : the closest one, so that all can be reached
        '''
        rects = {number: tuple(rect) for number, rect in self.rects.items()}
        middle = self.zones.get(self.index)
        rects['wheel'] = tuple(middle if middle is not None else self.wheel.area)
        here = 'wheel' if self.focus is None else self.focus
        found = self.screen.move_selection(rects, here, direction)
        if found == here and here == 'wheel' and self.rects:
            x, y = self.wheel.area.center
            found = min(self.rects, key=lambda number: abs(self.rects[number].centerx - x) + abs(self.rects[number].centery - y))
        self.focus = None if found == 'wheel' else found
        if found != here:
            self.draw()

    def move(self, direction):
        ''' An arrow, or next / previous '''
        step = 1 if direction in ('right', 'down', 'next') else -1
        if direction in ('next', 'previous'):
            # Every button in turn : the cards, then those out of the wheel
            place = (self.index if self.focus is None else len(self.cards) + self.focus) + step
            place %= len(self.items)
            if place < len(self.cards):
                back, self.focus = self.focus is not None, None
                if back:
                    self.index = place
                    self.draw()
                else:
                    self.turn(step)
            else:
                self.focus = place - len(self.cards)
                self.draw()
        elif self.focus is None and (direction in ('up', 'down')) == self.wheel.vertical:
            self.turn(step)
        else:
            self.away(direction)

    def click(self, position):
        ''' A click : the button to launch, None (a card beside : it comes to the middle) '''
        for number, rect in self.rects.items():
            if rect.collidepoint(position):
                if self.focus != number:
                    self.focus = number
                    self.draw()
                return self.fixed[number]
        # (the cards of the middle are over the others)
        order = sorted(self.zones, key=lambda one: abs(self.wheel.distance(one, self.index)))
        for index in order:
            if self.zones[index].collidepoint(position):
                away = int(self.wheel.distance(index, self.index))
                back, self.focus = self.focus is not None, None
                if away:
                    self.turn(away)
                    if back:
                        self.draw()
                    return None
                if back:
                    self.draw()
                return self.cards[index]
        return None

    def run(self, hook=None, initial=None):
        ''' The button chosen '''
        from include import cvoice    # pylint: disable=import-outside-toplevel
        from include import cmenus    # pylint: disable=import-outside-toplevel
        screen, menus = self.screen, self.menus
        keys = {direction: set(menus.keys(direction)) for direction in
                ('up', 'down', 'left', 'right', 'next', 'previous', 'validate', 'back')}
        remembered = screen.__dict__.setdefault('carousel_last', {})
        self.choose(initial if initial is not None else remembered.get(self.name) if self.menu.get('remember') else None)
        widgets = [number for number, button in enumerate(self.fixed) if button.get('action') == 'online_players']
        sent = None
        full = True
        while True:
            hooked = cvoice.menu_command(screen, self.name) or (hook() if hook is not None else None)
            if isinstance(hooked, dict):
                return hooked
            leaving = screen.menu_exit(self.name, self.everything)
            if leaving is not None:
                return leaving
            if full or hooked:
                self.draw(background=True)
                screen.main_menu_drawn(self.name)
                screen.intro_seen()
                full = False
            dmd = self.chosen().get('dmd')
            if dmd and dmd != sent:
                screen.dmd.send_text(screen.lang.translate(str(dmd)))
                sent = dmd
            screen.menu_jobs = self.wheel.jobs(self.index)
            key = screen.rpi.listen_inputs(
                ['arrows', 'fx', 'alpha', 'math'],
                ['escape', 'PLAYERBUTTON', 'BACKUPBUTTON', 'TOGGLEFULLSCREEN', 'GAMEBUTTON', 'single-click', 'double-click',
                 'resize', 'VOLUME-UP', 'VOLUME-DOWN', 'enter', 'space'],
                events=[(screen.wait_event_time, 'EVENT', 'wait')], timeout=1000 if widgets else 0)
            if key in (None, False):
                if widgets:
                    # A second without a key : the panel of the players online drawn again
                    for number in widgets:
                        rect = pygame.Rect(self.rects[number])
                        screen.screen.blit(self.pristine, rect, rect)
                        self.draw_fixed(number)
                        screen.update_screen(rect_array=[rect])
                continue
            if key == 'resize':
                full = True
                continue
            if key == screen.REVEAL_KEY:
                screen.reveal_shortcuts()
                full = True
                continue
            if isinstance(key, tuple):
                button = self.click(key[:2])
            else:
                direction = next((way for way in ('up', 'down', 'left', 'right', 'next', 'previous') if key in keys[way]), None)
                if direction is not None:
                    self.move(direction)
                    continue
                if key in keys['validate']:
                    button = self.chosen()
                else:
                    pressed = 'escape' if key in keys['back'] else key
                    button = next((button for button in self.everything
                                   if pressed in [cmenus.key_name(one) for one in cmenus.as_list(button.get('shortcut'))]), None)
                    if button is None and pressed == 'escape':
                        button = next((button for button in self.everything if button.get('action') == 'back'), None)
                    if button is None:
                        screen.volume_key(key)
            if button is None or button.get('unavailable'):
                continue
            if button.get('action') == 'online_players' and not screen.online_known_session():
                screen.online_session()
                full = True
                continue
            if self.focus is None and button is self.cards[self.index]:
                # Pressed : seen for a moment
                self.draw_wheel(self.index, 'pressed')
                pygame.time.wait(80)
            remembered[self.name] = self.ident(self.cards[self.index])
            if button.get('confirm'):
                full = True
                if not screen.wait_validation(screen.lang.translate(str(button['confirm']))):
                    continue
            return button


def run(screen, name, items, everything, hook=None, initial=None):
    ''' The menu shown as a carousel : the button chosen ; None : no card to show (the usual menu) '''
    carousel = Carousel(screen, name, items, everything)
    return carousel.run(hook, initial) if carousel.cards else None
