'''
Type de jeu in the journey (layout journey of the menu categories) : full-height panels side by side
(bands one under the other on a screen taller than wide), each over the image of its kind of games
blurred ; the one chosen wider, less dark, a line of the colour of the theme on its edge, its logo, its
name, its description and the number of games. The question over them, Retour at the bottom, the column
of the steps (include/cparcours.py).

Each panel is drawn once for each size (narrow or wide) and kept : a key only lays them side by side.
'''
import time

import pygame

from include import cmenus, cparcours
from include.cchoice import font, fitted, mix

# The image of each kind of games when its button gives none (image: in the files) : drawn for these
# panels (a banner at the top, the middle free for the texts), shown sharp
IMAGES = {'classic': 'type_classic', 'fun': 'type_fun', 'sport': 'type_sport',
          'favoris': 'type_favoris', 'favorites': 'type_favoris'}
DARK = (8, 10, 14)
# A panel not chosen : its image darkened so (multiplied)
DIMMED = (120, 120, 128)
# The images at the size of the panels, cut from them (4 MB each in 1080p) : {(file, size) : surface}
BIG = {}


class TypeChoice:
    '''
    The screen. run() returns the button chosen (Retour : the button back of the menu)
    '''

    def __init__(self, screen, buttons, everything, initial=None):
        self.screen = screen
        self.everything = everything
        self.buttons = [button for button in buttons if button.get('footer') not in screen.FOOTER_KINDS]
        self.back_button = next((button for button in everything if button.get('action') == 'back'),
                                {'id': 'back', 'action': 'back'})
        menus = screen.menus()
        self.selected = next((index for index, button in enumerate(self.buttons) if menus.button_id(button) == initial), 0)
        self.focus = 'list'
        self.touch = {}
        self.rects = []

    # ----------------------------------------------------------------------------- places
    def default_places(self):
        ''' The places of its elements as the game draws them {name : rect} : the question, the panels, Retour '''
        places = self.places
        if places.portrait:
            top = places.top + places.px(130)
            area = pygame.Rect(0, top, places.width, places.buttons_y - places.px(70) - top)
        else:
            # (under the question : the images have their banner at the top)
            left = places.column.right if places.column else 0
            top = places.px(180)
            area = pygame.Rect(left, top, places.width - left, places.height - top)
        title = cparcours.title_place(places, places.top / places.unit + (15 if places.portrait else 40),
                                      90 if places.portrait else 96)
        return {'title': title, 'panels': area, 'back': places.back()}

    def layout(self):
        screen = self.screen
        self.settings = cparcours.settings(screen)
        self.places = cparcours.Places(screen, self.settings['column'])
        self.colours = cparcours.palette(screen)
        self.part = cparcours.part(screen, 'categories')
        self.elements = cparcours.placed(screen, self.part, self.default_places())
        places = self.places
        count = max(1, len(self.buttons))
        self.area = self.elements['panels']
        side = self.area.height if places.portrait else self.area.width
        self.big = int(side * min(0.5, 1.47 / count)) if count > 1 else side
        self.small = (side - self.big) // (count - 1) if count > 1 else side
        self.back_rect = self.elements['back']

    def panels(self, selected):
        ''' The rects of the panels when selected is the one chosen '''
        rects = []
        position = self.area.y if self.places.portrait else self.area.x
        for index in range(len(self.buttons)):
            length = self.big if index == selected else self.small
            if index == len(self.buttons) - 1:
                length = (self.area.bottom if self.places.portrait else self.area.right) - position
            if self.places.portrait:
                rects.append(pygame.Rect(self.area.x, position, self.area.width, length))
            else:
                rects.append(pygame.Rect(position, self.area.y, length, self.area.height))
            position += length
        return rects

    # ----------------------------------------------------------------------------- texts of a button
    def result_of(self, button):
        try:
            return str(self.screen.menus().result(button) or '')
        except Exception:    # pylint: disable=broad-except
            return ''

    def image_of(self, button):
        ''' The image of its panel : the one of the button, else the one of its kind, else its logo '''
        name = button.get('image') or IMAGES.get(self.result_of(button)) or IMAGES.get(str(button.get('id')))
        path = cparcours.picture_file(self.screen, name) if name else None
        if path and str(path).lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.webp')):
            return path
        return self.logo_of(button)

    def logo_of(self, button):
        return cparcours.logo_file(self.screen, button.get('logo'))

    def description_of(self, button):
        screen = self.screen
        description = button.get('description')
        if isinstance(description, dict):
            language = str(screen.config.get_value('SectionGlobals', 'locale', False) or 'en')[:2]
            description = description.get(language) or description.get('en') or next(iter(description.values()), '')
        return screen.lang.translate(str(description)) if description else ''

    # ----------------------------------------------------------------------------- drawing
    def background_key(self):
        screen = self.screen
        places, colours = self.places, self.colours
        entries = cparcours.steps(screen, 1)
        question = screen.lang.translate('journey-type')
        source = cparcours.source_of(screen, None, {'none': 'none', 'image': 'image'}.get(self.settings['decor'], 'theme'), on='categories')
        return ('journey', 'type', places.key, colours['key'], repr(entries), question, screen.defaultfontpath, source,
                repr(self.part)), entries, source

    def background_work(self):
        ''' The decor, the column of the steps, the question : a generator (see cparcours.made) '''
        screen = self.screen
        places, colours = self.places, self.colours
        _, entries, source = self.background_key()
        decor = yield from cparcours.decor_work(screen, source, colours, places)
        screen.screen.blit(decor, (0, 0))
        yield
        cparcours.draw_steps(screen, colours, places, entries)
        if not cparcours.is_hidden(self.part, 'title'):
            cparcours.title(screen, colours, places, screen.lang.translate('journey-type'), self.elements['title'],
                            90 if places.portrait else 96)
        return None

    def background(self):
        ''' The background drawn once, then copied ; the places of the steps which can be touched '''
        screen = self.screen
        key, entries, _ = self.background_key()
        started = time.perf_counter()
        drawn = key in cparcours.DRAWN
        screen.screen.blit(cparcours.made(screen, key, self.background_work), (0, 0))
        if not drawn:
            cparcours.took(screen, 'type background', started)
        if getattr(self, 'touch_key', None) != key:
            # (the places of the steps : the same drawing, made again where it is not seen)
            with cparcours.drawing_on(screen, cparcours.hidden(screen)):
                self.touch = cparcours.draw_steps(screen, self.colours, self.places, entries)
            self.touch_key = key

    def panel_key(self, index, rect, chosen):
        screen = self.screen
        button = self.buttons[index]
        return ('type-panel', self.places.key, self.colours['key'], screen.menus().button_id(button), tuple(rect), chosen,
                button.get('count'), screen.defaultfontpath, self.description_of(button),
                screen.lang.translate(screen.button_text(button)), self.image_of(button), self.logo_of(button))

    def panel(self, index, rect, chosen):
        ''' A panel at its place (kept for each size) '''
        screen = self.screen
        key = self.panel_key(index, rect, chosen)
        started = time.perf_counter()
        drawn = key in cparcours.DRAWN
        screen.screen.blit(cparcours.made(screen, key, lambda: self.panel_work(index, rect, chosen)), rect.topleft)
        if not drawn:
            cparcours.took(screen, f'panel {index} {rect.size}', started)

    def big_image(self, path, size):
        '''
        The image of a panel at its size, sharp (a generator : read, then enlarged ; its result : the
        surface, None if it cannot be read). Kept for each size
        '''
        key = (path, size)
        if key in BIG:
            BIG[key] = BIG.pop(key)
            return BIG[key]
        def make():
            # (in the thread : read and enlarged, not converted)
            return cparcours.cover(pygame.image.load(path), size)
        picture = yield from cparcours.aside(key, make)
        if picture is None:
            return None
        picture = picture.convert()
        BIG[key] = picture
        while len(BIG) > 4:
            BIG.pop(next(iter(BIG)))
        return picture

    def panel_work(self, index, rect, chosen):
        ''' A panel drawn on the screen : a generator, its result the panel alone '''
        button = self.buttons[index]
        screen = self.screen
        places, colours = self.places, self.colours
        px = places.px
        target = screen.screen
        path = self.image_of(button)
        picture = None
        if path and path != self.logo_of(button):
            # The image of the kind : the same surface cut for each panel (wide ones and narrow ones)
            portrait = places.portrait
            side = (self.area.width, self.big) if portrait else (self.big, self.area.height)
            picture = yield from self.big_image(path, side)
        if picture is not None:
            if places.portrait:
                part = pygame.Rect(0, (picture.get_height() - rect.height) // 2, rect.width, rect.height)
            else:
                part = pygame.Rect((picture.get_width() - rect.width) // 2, 0, rect.width, rect.height)
            target.blit(picture, rect.topleft, part.clip(picture.get_rect()))
            if not chosen:
                target.fill(DIMMED, rect, special_flags=pygame.BLEND_RGB_MULT)
        else:
            # No image : its logo blurred, darkened (less when chosen)
            small_size = (max(8, rect.width // 4), max(8, rect.height // 4))
            small = cparcours.small_cover(path, small_size, 6) if path else None
            small = small.copy() if small is not None else pygame.Surface(small_size, 0, 32)
            if small.get_flags() & pygame.SRCALPHA:
                flat = pygame.Surface(small_size, 0, 32)
                flat.fill(DARK)
                flat.blit(small, (0, 0))
                small = flat
            shade = pygame.Surface(small_size, pygame.SRCALPHA, 32)
            shade.fill(DARK + (90 if chosen else 175,))
            small.blit(shade, (0, 0))
            target.blit(pygame.transform.smoothscale(small, rect.size), rect.topleft)
        yield
        if chosen:
            line = pygame.Rect(rect.x, rect.y, px(10), rect.height) if places.portrait else pygame.Rect(rect.x, rect.y, rect.width, px(8))
            pygame.draw.rect(target, colours['accent'], line)
        # Its logo, its name, its description (chosen), the number of games : one under the other, in the
        # middle of the image (its banner above it, its darts and its board under it)
        name = screen.lang.translate(screen.button_text(button))
        description = self.description_of(button) if chosen else ''
        count = button.get('count')
        count_text = screen.lang.translate('games-count-one' if count == 1 else 'games-count').replace('{count}', str(count)) if count is not None else ''
        white = (255, 255, 255)
        if places.portrait:
            side, name_size, gap = (px(210), px(84), px(8)) if chosen else (px(130), px(56), px(4))
        else:
            side, name_size, gap = (px(170), px(84), px(10)) if chosen else (px(130), px(58), px(8))
        room = rect.width - 2 * px(24)
        title = self.shadowed(name, name_size, room)
        lines = [self.shadowed(line, px(34), room, (235, 237, 245)) for line in
                 self.wrap_texts(description, px(34), room)] if description else []
        pill_h = px(50) if chosen else px(44)
        block = side + gap + title.get_height() + sum(line.get_height() for line in lines) + px(14) + (pill_h if count_text else 0)
        if places.portrait or picture is None:
            y = rect.y + (rect.height - block) // 2
        else:
            # (under the banner of the image ; higher when it would go under Retour : a description on two
            # lines in a narrower panel, the column of the steps wider ; or out of a panel made smaller)
            y = rect.y + int(rect.height * 0.42)
            y = max(rect.y + px(16), min(y, min(places.buttons_y, rect.bottom) - px(16) - block))
        logo = cparcours.fitted_image(self.logo_of(button), side) if self.logo_of(button) else None
        if logo is not None:
            target.blit(logo, logo.get_rect(midtop=(rect.centerx, y + (side - logo.get_height()) // 2)))
        y += side + gap
        target.blit(title, title.get_rect(midtop=(rect.centerx, y)))
        y += title.get_height()
        for line in lines:
            target.blit(line, line.get_rect(midtop=(rect.centerx, y)))
            y += line.get_height()
        y += px(14)
        if count_text:
            label = font(screen, px(30)).render(count_text, True, cparcours.INK if chosen else white)
            box = pygame.Rect(0, y, max(px(150), label.get_width() + px(40)), pill_h)
            box.centerx = rect.centerx
            pygame.draw.rect(target, white if chosen else mix(DARK, white, 0.25), box, border_radius=pill_h // 2)
            target.blit(label, label.get_rect(center=box.center))
        # The edge between two panels
        if places.portrait:
            pygame.draw.line(target, (0, 0, 0), rect.topleft, rect.topright, max(1, px(4)))
        else:
            pygame.draw.line(target, (0, 0, 0), rect.topleft, rect.bottomleft, max(1, px(4)))
        return target.subsurface(rect.clip(target.get_rect())).copy()

    def wrap_texts(self, text, size, width):
        ''' The text cut in two lines at most within width (the words kept whole) '''
        face = font(self.screen, size)
        lines, current = [], ''
        for word in str(text).split():
            attempt = f'{current} {word}'.strip()
            if face.size(attempt)[0] <= width or not current:
                current = attempt
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        if len(lines) > 2:
            lines = lines[:2]
            lines[1] = lines[1].rstrip('.,;:') + '…'
        return lines

    def shadowed(self, text, size, width, colour=(255, 255, 255)):
        ''' A text over an image : a soft shadow under it (read over the light colours of the images too) '''
        face = fitted(self.screen, text, size, width, colour)
        shadow = fitted(self.screen, text, size, width, (0, 0, 0))
        offset = max(2, size // 22)
        surface = pygame.Surface((face.get_width() + offset, face.get_height() + offset), pygame.SRCALPHA, 32)
        shadow.set_alpha(170)
        surface.blit(shadow, (offset, offset))
        surface.blit(face, (0, 0))
        return surface

    def draw(self, update=True):
        screen = self.screen
        places, colours = self.places, self.colours
        self.background()
        self.rects = self.panels(self.selected)
        for index, rect in enumerate(self.rects):
            self.panel(index, rect, index == self.selected)
        back = dict(colours)
        if not places.portrait and 'button' not in cparcours.chosen_colours(screen)[0]:
            # (over the images : dark, as they are)
            back.update({'button': (16, 16, 20), 'button-text': (255, 255, 255), 'text': (255, 255, 255)})
        self.back_rect = cparcours.look_button(screen, back, places, self.back_rect, screen.lang.translate('back'),
                                               self.part, 'back', 'categories', focus=self.focus == 'back')
        if update:
            screen.update_screen()

    def wanted(self):
        ''' What can be shown next, the closest first : [(key, how it is drawn)] '''
        jobs = []
        for selected in [self.selected, self.selected + 1, self.selected - 1] + list(range(len(self.buttons))):
            if not 0 <= selected < len(self.buttons):
                continue
            for index, rect in enumerate(self.panels(selected)):
                key = self.panel_key(index, rect, index == selected)
                if all(key != known for known, _ in jobs):
                    jobs.append((key, (lambda index=index, rect=rect, chosen=index == selected:
                                       self.panel_work(index, rect, chosen))))
        return jobs

    def prepare(self):
        '''
        The panels of the other choices drawn while waiting (not shown), then Choix du jeu of the kind chosen ;
        piece by piece, stopped as soon as something comes
        '''
        for key, start in self.wanted():
            if not cparcours.advance(self.screen, key, start):
                return
        if self.buttons and self.focus == 'list' and not cparcours.pressed(self.screen):
            category = self.result_of(self.buttons[self.selected])
            if category in ('classic', 'fun', 'sport', 'favoris'):
                from include import cparcoursjeu    # pylint: disable=import-outside-toplevel
                cparcoursjeu.warm(self.screen, category)

    def warm(self):
        ''' Made while Qui joue ? waits : the background and the panels, seen at once when it opens '''
        self.layout()
        key = self.background_key()[0]
        if cparcours.advance(self.screen, key, self.background_work):
            self.prepare()

    # ----------------------------------------------------------------------------- the keys
    def run(self):
        with cparcours.repeating():
            return self.loop()

    def loop(self):
        screen = self.screen
        menus = screen.menus()
        keys = {direction: set(menus.keys(direction)) for direction in
                ('up', 'down', 'left', 'right', 'next', 'previous', 'validate', 'back')}
        self.layout()
        cparcours.journey(screen)
        sent = None
        while True:
            leaving = screen.menu_exit('categories', self.everything)
            if leaving is not None:
                return leaving
            if self.focus == 'list' and self.buttons:
                dmd = self.buttons[self.selected].get('dmd')
                if dmd and dmd != sent:
                    screen.dmd.send_text(screen.lang.translate(str(dmd)))
                    sent = dmd
            # Keys held or coming fast : only the last one drawn
            if not cparcours.pressed(self.screen):
                self.draw()
                self.prepare()
            key = screen.rpi.listen_inputs(['arrows', 'fx', 'alpha', 'math'],
                                           ['escape', 'PLAYERBUTTON', 'BACKUPBUTTON', 'TOGGLEFULLSCREEN', 'GAMEBUTTON',
                                            'single-click', 'double-click', 'resize', 'VOLUME-UP', 'VOLUME-DOWN', 'enter', 'space', 'wheel'],
                                           events=[(screen.wait_event_time, 'EVENT', 'wait')])
            if key == 'resize':
                self.layout()
                continue
            if key in ('wheel-up', 'wheel-down'):
                self.cycle(1 if key == 'wheel-down' else -1)
                continue
            if isinstance(key, tuple):
                step = next((step for step, rect in self.touch.items() if rect.collidepoint(key)), None)
                if step is not None:
                    # A step done touched : back to it
                    screen.journey_jump = step
                    return self.back_button
                if self.back_rect.collidepoint(key):
                    return self.back_button
                hit = next((index for index, rect in enumerate(self.rects) if rect.collidepoint(key)), None)
                if hit is None:
                    continue
                self.selected, self.focus = hit, 'list'
                return self.chosen()
            if self.move(key, keys):
                continue
            if key in keys['validate']:
                if self.focus == 'back' or not self.buttons:
                    return self.back_button
                return self.chosen()
            # Shortcuts : all the buttons, hidden ones too ; Échap : back
            pressed = 'escape' if key in keys['back'] else key
            button = next((button for button in self.everything
                           if pressed in [cmenus.key_name(name) for name in cmenus.as_list(button.get('shortcut'))]), None)
            if button is None and pressed == 'escape':
                button = self.back_button
            if button is not None and not button.get('unavailable'):
                if button in self.buttons:
                    self.selected = self.buttons.index(button)
                    return self.chosen()
                return button
            if button is None and not any(key in keys[kind] for kind in keys):
                screen.volume_key(key)

    def cycle(self, direction):
        '''
        One further in the order of the screen, round : the panels then Retour (a knob, a wheel, ← → alone
        go through it all)
        '''
        order = list(range(len(self.buttons))) + ['back']
        here = 'back' if self.focus == 'back' else self.selected
        there = order[(order.index(here) + direction) % len(order)]
        if there == 'back':
            self.focus = 'back'
        else:
            self.focus, self.selected = 'list', there

    def move(self, key, keys):
        ''' The arrows. True : the key was one of them '''
        portrait = self.places.portrait
        ahead = keys['right'] | keys['next'] | (keys['down'] if portrait else set())
        behind = keys['left'] | keys['previous'] | (keys['up'] if portrait else set())
        if key in ahead:
            self.cycle(1)
            return True
        if key in behind:
            self.cycle(-1)
            return True
        if not portrait and key in keys['down']:
            self.focus = 'back'
            return True
        if not portrait and key in keys['up'] and self.focus == 'back' and self.buttons:
            self.focus = 'list'
            return True
        return False

    def chosen(self):
        button = self.buttons[self.selected]
        if self.screen.menus().menu('categories').get('remember'):
            self.screen.selected_menu['categories'] = self.selected + 1
        return button


def warm(screen):
    ''' Type de jeu made while Qui joue ? waits, with what the main loop gave (journey_context) '''
    given = cparcours.context(screen)
    if 'favorites' not in given or cparcours.pressed(screen):
        return
    buttons, everything = screen.category_buttons(screen.favorite_entries(given['favorites']))
    menus = screen.menus()
    initial = next((menus.button_id(button) for button in buttons if menus.result(button) == given.get('category')), None)
    TypeChoice(screen, buttons, everything, initial).warm()
