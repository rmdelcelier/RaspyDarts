"""
« Vérifions vos paramètres » : a configuration put on the SD card (made on the web site, copied from
another borne) checked line by line before the first game. Each line : what the file says (the card,
the LED of the target, the buttons...), a test where there is one (the real target lit segment after
segment, the strip lit, the darts and the buttons read, a picture of the webcam), C'est bon, or
Modifier : the screens of the wizard for it (include/cscreen.py wizard_run). Shown at each start
while the file raspydarts.cfg.a-verifier is there (include/cconfig.py check_file), the lines checked
kept in it : a change which needs the game started again comes back to this screen.
"""

import os
import time

import pygame

from include import cconfig, cshapes
from include import cwizard

# The lines, in this order : their name, the steps of the wizard which change them (None : a screen
# of its own), whether the game starts again after a change
LINES = (('language', None, False),
         ('orientation', None, True),
         ('card', ('card', 'autodarts', 'granboard', 'au_pins', 'calibrate'), True),
         # (the LED of the target only : its GPIO, its board, its parts ; not the strip)
         ('target_leds', ('leds_ji', 'led_board', 'leds_target', 'tire', 'tire_order', 'led_map'), False),
         ('strip', ('leds',), False),
         ('buttons', ('buttons',), False),
         ('webcam', ('webcam',), True),
         ('raspyhub', None, False))
# A card changed : its buttons given again by the card (section Raspberry) : checked again
AFTER = {'card': ('buttons',)}
# The LED of the target lit segment after segment (seconds each)
SWEEP = 0.5
OK_COLOR = (90, 190, 110)
TODO_COLOR = (150, 152, 160)
WARN_COLOR = (235, 160, 60)
TEXT = (245, 247, 250)
DIM = (185, 188, 196)
PANEL = (36, 38, 44)


def check(screen):
    '''
    The screen of the lines ; True : the game to start again (a setting changed), else False (all
    checked : the file of the check removed ; Plus tard : shown again at the next start)
    '''
    from include import cscreen    # pylint: disable=import-outside-toplevel
    config = screen.config
    done = config.checks_done() or []
    names = [name for name, _steps, _restart in LINES if shown(screen, name)]
    selected = next((index for index, name in enumerate(names) if name not in done), 'all')
    while True:
        zones, back_rect, all_rect = draw_list(screen, names, done, selected)
        key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'resize'])
        if isinstance(key, tuple):
            if back_rect.collidepoint(key):
                key, selected = 'enter', cwizard.BACK
            elif all_rect.collidepoint(key):
                key, selected = 'enter', 'all'
            else:
                hit = next((index for index, rect in zones.items() if rect.collidepoint(key)), None)
                if hit is None:
                    continue
                key, selected = 'enter', hit
        if key in cscreen.ESCAPE_KEYS:
            selected = cwizard.BACK
            key = 'enter'
        if key in cscreen.ENTER_KEYS or key == 'space':
            if selected == cwizard.BACK:
                # Plus tard : the lines checked kept, the screen back at the next start
                screen.logs.info(f"Settings to check : later ({len(done)} checked)")
                return False
            if selected == 'all':
                config.keep_checks(None)
                screen.logs.info(f"Settings to check : all good ({', '.join(done) or 'none checked'})")
                return False
            name = names[selected]
            answer = line_screen(screen, name)
            if answer == 'ok':
                if name not in done:
                    done.append(name)
                config.keep_checks(done)
                following = [index for index, other in enumerate(names) if other not in done]
                selected = following[0] if following else 'all'
            elif answer == 'restart':
                # (the orientation : checked by its change, the screen seen turned after the restart)
                lost = AFTER.get(name, ()) + ((name,) if name != 'orientation' else ())
                config.keep_checks([other for other in done if other not in lost])
                return True
            continue
        if key in cscreen.UP_KEYS + cscreen.DOWN_KEYS + cscreen.LEFT_KEYS + cscreen.RIGHT_KEYS:
            selected = screen.spatial_step(list(zones.items()) + [(cwizard.BACK, back_rect), ('all', all_rect)], selected, key)


def shown(screen, name):
    '''
    The lines which mean something here : the orientation where the screen can turn, the LED,
    the buttons and the webcam on a Raspberry
    '''
    from include import corientation, cplatform    # pylint: disable=import-outside-toplevel
    if name == 'orientation':
        return bool(corientation.supported())
    if name in ('card', 'target_leds', 'strip', 'buttons'):
        return cplatform.has_gpio()
    return True


# ---------------------------------------------------------------------------- what the file says
def section(screen, name):
    return dict(screen.config.config.get(name) or {})


def leds_of(screen, kind):
    '''
    The LED of the target ('TARGET') or of the strip ('STRIP') : (GPIO, number), None : none
    '''
    leds = section(screen, 'Raspberry_Leds')
    pin = str(leds.get(f'PIN_{kind}LED') or '').strip()
    if pin in ('', '0', cwizard.NO_LED):
        return None
    if kind == 'STRIP':
        count = cwizard.number(leds.get('NBR_STRIPLED'), 0)
    else:
        count = 1 + max([int(led) for value in section(screen, 'LEDTarget').values()
                         for led in str(value).split(',') if led.strip().isdigit()] or [-1])
    return pin, count


def target_parts(screen):
    '''
    The parts of the target which have LED (cconfig.TARGET_PARTS)
    '''
    leds = section(screen, 'LEDTarget')
    parts = []
    if any(str(leds.get(f'E{number}') or '').strip() for number in range(1, 21)):
        parts.append('tire')
    if any(str(leds.get(f'{kind}{number}') or '').strip() for kind in 'SDT' for number in range(1, 21)):
        parts.append('quarters')
    if any(str(leds.get(part) or '').strip() for part in ('SB', 'DB')):
        parts.append('bull')
    return tuple(parts)


def card_name(screen):
    '''
    The name of the interface card whose wiring the file has (several cards wired alike : their
    names together ; the one whose segments the file has too, if there is one), the Bluetooth board, Autodarts, or None : a card of its own
    '''
    from include import cautodarts, cgranboardconfig    # pylint: disable=import-outside-toplevel
    if cgranboardconfig.enabled():
        used = cgranboardconfig.family().code
        return next(cwizard.CARDS[code][0] for code, family in cwizard.BLUETOOTH.items() if family == used)
    if cautodarts.load().get('enabled'):
        return 'Autodarts'

    class Probe:
        ''' What a setting of a card writes, kept here '''
        def __init__(self):
            self.sections = {}

        def set_config(self, name, values):
            self.sections[name] = {key: str(value).strip() for key, value in dict(values).items()}

    wiring = [{key: str(value).strip() for key, value in section(screen, name).items() if str(value).strip()}
              for name in ('Raspberry_BoardPinsIns', 'Raspberry_BoardPinsOuts')]
    if not any(wiring):
        return None
    found, exact = [], []
    segments = {key: str(value).strip() for key, value in section(screen, 'SectionKeys').items() if str(value).strip()}
    order = cwizard.CURRENT + cwizard.OLD
    for code in sorted(screen.CARD_SETTERS, key=lambda code: order.index(code) if code in order else len(order)):
        if code == cwizard.AUTODARTS or code in cwizard.BLUETOOTH or code not in cwizard.CARDS:
            continue
        probe = Probe()
        try:
            getattr(cconfig.Config, screen.CARD_SETTERS[code])(probe)
        except Exception:    # pylint: disable=broad-except
            continue
        expected = [{key: value for key, value in probe.sections.get(name, {}).items() if value}
                    for name in ('Raspberry_BoardPinsIns', 'Raspberry_BoardPinsOuts')]
        if expected == wiring and cwizard.CARDS[code][0] not in found:
            found.append(cwizard.CARDS[code][0])
            keys = {key: value for key, value in probe.sections.get('SectionKeys', {}).items() if value}
            if keys and all(segments.get(key) == value for key, value in keys.items()):
                exact.append(cwizard.CARDS[code][0])
    # (the VDarts and the Lit Board V2 : the same pins, other segments)
    found = exact or found
    return ' / '.join(found[:2]) if found else None


def card_code(screen):
    '''
    The code of the card of the file, as the wizard knows them (Mm, Ch..., BLUETOOTH), AUTODARTS, OTHER (a
    wiring of its own), None : nothing set
    '''
    name = card_name(screen)
    if name is None:
        wired = any(str(value).strip() for kind in ('Raspberry_BoardPinsIns', 'Raspberry_BoardPinsOuts')
                    for value in section(screen, kind).values())
        return cwizard.OTHER if wired else None
    if name == 'Autodarts':
        return cwizard.AUTODARTS
    label = name.split(' / ')[0]
    return next((code for code in cwizard.CURRENT + cwizard.OLD + list(cwizard.BLUETOOTH) if cwizard.CARDS.get(code, ('',))[0] == label), None)


def buttons_of(screen):
    '''
    The buttons learnt : (number, where : MCP or GPIO)
    '''
    buttons = section(screen, 'Raspberry')
    # (the buttons only, not their lights LIGHT_... ; on the GPIO of the Raspberry : GPIO9, else a pin
    # of an extension board : A0, B4)
    learnt = [str(value).strip() for key, value in buttons.items() if key.startswith('PIN_') and str(value or '').strip()]
    where = 'GPIO' if learnt and all(value.upper().startswith('GPIO') for value in learnt) else 'MCP'
    return len(learnt), where


def camera_of(screen):
    '''
    The webcam of the file : (its number, its size 'WxH'), None : none
    '''
    camera = section(screen, 'Camera')
    ident = str(camera.get('camera_id', '-1')).strip()
    if ident in ('', '-1', 'None'):
        return None
    return ident, f"{camera.get('picture_res_width') or 640}x{camera.get('picture_res_height') or 480}"


def value_of(screen, name):
    '''
    What the file says of a line, as shown ; and its state : 'warn' (to set : a target without
    its segments), else None
    '''
    from include import corientation, craspyhub    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    none = translate('check-none')
    if name == 'language':
        locale = str(screen.config.get_value('SectionGlobals', 'locale', False) or 'fr_FR')
        return next((label for code, label, _flag in cwizard.LANGUAGES if code == locale), locale), None
    if name == 'orientation':
        return translate(f"orientation-{corientation.NAMES.get(corientation.current(), 'landscape')}"), None
    if name == 'card':
        card = card_name(screen) or translate('check-own-card')
        if screen.calibration_needed():
            return f"{card} · {translate('check-not-calibrated')}", 'warn'
        return card, None
    if name in ('target_leds', 'strip'):
        leds = leds_of(screen, 'TARGET' if name == 'target_leds' else 'STRIP')
        if leds is None:
            return none, None
        return translate('check-leds-value').replace('{pin}', leds[0]).replace('{n}', str(leds[1])), None
    if name == 'buttons':
        count, where = buttons_of(screen)
        if not count:
            return none, None
        return translate('check-buttons-value').replace('{n}', str(count)).replace('{where}', where), None
    if name == 'webcam':
        camera = camera_of(screen)
        return (translate('check-webcam-value').replace('{size}', camera[1]) if camera else none), None
    if name == 'raspyhub':
        return translate('check-linked' if craspyhub.linked() else 'check-not-linked'), None
    return '', None


# ---------------------------------------------------------------------------- the screens
def draw_list(screen, names, done, selected):
    '''
    The lines (their mark : checked, to check, to set), Plus tard and Tout est bon
    '''
    translate = screen.lang.translate
    screen.display_background()
    screen.menu_header(translate('check-title'))
    accent = cwizard.color(screen, 'menu-selected', (112, 156, 118))
    base = min(screen.res_x, screen.res_y)
    font, lines = cwizard.wrap(screen, translate('check-sub'), int(base * 0.04), int(screen.res_x * 0.86))
    y = int(screen.res_y * 0.15)
    for line in lines:
        rendered = font.render(line, True, DIM)
        screen.screen.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, y)))
        y += font.get_linesize()
    top = y + int(screen.res_y * 0.02)
    gap = int(screen.res_y * 0.012)
    height = min(int(screen.res_y * 0.085), int((screen.res_y * 0.86 - top) / len(names)) - gap)
    width = int(screen.res_x * 0.86)
    left = (screen.res_x - width) // 2
    # (in portrait the name and the value on two lines : smaller)
    two = screen.res_x < screen.res_y
    label_font = screen.font(screen.defaultfontpath, int(height * (0.34 if two else 0.42)))
    value_font = screen.font(screen.defaultfontpath, int(height * (0.3 if two else 0.38)))
    zones = {}
    for index, name in enumerate(names):
        rect = pygame.Rect(left, top + index * (height + gap), width, height)
        zones[index] = rect
        value, state = value_of(screen, name)
        mark = OK_COLOR if name in done else WARN_COLOR if state == 'warn' else TODO_COLOR
        chosen = index == selected
        cshapes.rect(screen.screen, PANEL, rect, border_radius=14)
        cshapes.rect(screen.screen, accent if chosen else (90, 92, 100), rect, 6 if chosen else 2, border_radius=14)
        # The mark : a tick (checked), a ring (to check), ! (to set)
        center = (rect.x + int(height * 0.55), rect.centery)
        size = int(height * 0.26)
        if name in done:
            cshapes.circle(screen.screen, mark, center, size)
            cshapes.lines(screen.screen, PANEL, False, [(center[0] - size * 0.5, center[1]), (center[0] - size * 0.1, center[1] + size * 0.4),
                                                            (center[0] + size * 0.55, center[1] - size * 0.4)], max(2, size // 4))
        else:
            cshapes.circle(screen.screen, mark, center, size, max(2, size // 5))
            if state == 'warn':
                rendered = label_font.render('!', True, mark)
                screen.screen.blit(rendered, rendered.get_rect(center=center))
        label = label_font.render(translate(f'check-{name}'), True, TEXT)
        text_x = rect.x + int(height * 1.1)
        # The value on the right of the name ; in portrait, under it (the line too narrow for both)
        under = screen.res_x < screen.res_y
        if under:
            screen.screen.blit(label, label.get_rect(midleft=(text_x, rect.y + int(height * 0.32))))
            room = rect.right - int(height * 0.3) - text_x
        else:
            screen.screen.blit(label, label.get_rect(midleft=(text_x, rect.centery)))
            room = rect.right - int(height * 0.4) - (text_x + label.get_width() + int(height * 0.5))
        shown_value = value
        while shown_value and value_font.size(shown_value)[0] > room:
            shown_value = shown_value[:-2].rstrip() + '…' if len(shown_value) > 2 else ''
        rendered = value_font.render(shown_value, True, WARN_COLOR if state == 'warn' else DIM)
        if under:
            screen.screen.blit(rendered, rendered.get_rect(midleft=(text_x, rect.y + int(height * 0.72))))
        else:
            screen.screen.blit(rendered, rendered.get_rect(midright=(rect.right - int(height * 0.4), rect.centery)))
    back_rect = cwizard.back_button(screen, focused=selected == cwizard.BACK, label='check-later')
    all_rect = cwizard.next_button(screen, focused=selected == 'all', label='check-all-good')
    screen.update_screen()
    return zones, back_rect, all_rect


def line_screen(screen, name):
    '''
    A line : what the file says, its test (running while it is shown, or Tester), C'est bon or
    Modifier. 'ok', 'restart' (changed : the game to start again), None : Retour
    '''
    from include import cscreen    # pylint: disable=import-outside-toplevel
    test = Test(screen, name)
    actions = (['test'] if test.button else []) + ['edit', 'ok']
    selected = 'ok'
    try:
        while True:
            zones, back_rect = draw_line(screen, name, test, actions, selected)
            key = screen.rpi.listen_inputs(['arrows'], ['escape', 'enter', 'space', 'single-click', 'resize'],
                                           timeout=int(test.period * 1000) if test.period else 0)
            if key is False:
                test.step()
                continue
            if isinstance(key, tuple):
                if back_rect.collidepoint(key):
                    return None
                hit = next((action for action, rect in zones.items() if rect.collidepoint(key)), None)
                if hit is None:
                    continue
                key, selected = 'enter', hit
            if key in cscreen.ESCAPE_KEYS:
                return None
            if key in cscreen.ENTER_KEYS or key == 'space':
                if selected == cwizard.BACK:
                    return None
                if selected == 'ok':
                    return 'ok'
                if selected == 'test':
                    test.run_screen()
                    continue
                test.stop()
                changed = edit(screen, name)
                if changed == 'restart':
                    return 'restart'
                # Back on the line, its test again with what was changed (the LED lit by their servers
                # started again) : C'est bon validates it
                test = Test(screen, name)
                selected = 'ok'
                continue
            if key in cscreen.UP_KEYS + cscreen.DOWN_KEYS + cscreen.LEFT_KEYS + cscreen.RIGHT_KEYS:
                selected = screen.spatial_step(list(zones.items()) + [(cwizard.BACK, back_rect)], selected, key)
    finally:
        test.stop()


def draw_line(screen, name, test, actions, selected):
    '''
    The screen of a line : its value, what to look at, the drawing of its test, the actions
    '''
    translate = screen.lang.translate
    screen.display_background()
    screen.menu_header(translate(f'check-{name}'))
    base = min(screen.res_x, screen.res_y)
    value, state = value_of(screen, name)
    font = screen.font(screen.defaultfontpath, int(base * 0.06))
    rendered = font.render(value, True, WARN_COLOR if state == 'warn' else TEXT)
    y = int(screen.res_y * 0.15)
    screen.screen.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, y)))
    y += font.get_linesize() + int(screen.res_y * 0.01)
    help_font, lines = cwizard.wrap(screen, translate(test.help), int(base * 0.038), int(screen.res_x * 0.84))
    for line in lines:
        rendered = help_font.render(line, True, DIM)
        screen.screen.blit(rendered, rendered.get_rect(midtop=(screen.res_x // 2, y)))
        y += help_font.get_linesize()
    # The actions in a row above Retour
    height = int(screen.res_y * 0.09)
    bottom = int(screen.res_y * 0.86) - height
    area = pygame.Rect(int(screen.res_x * 0.06), y + int(screen.res_y * 0.02), int(screen.res_x * 0.88),
                       bottom - y - int(screen.res_y * 0.04))
    test.draw(area)
    accent = cwizard.color(screen, 'menu-selected', (112, 156, 118))
    gap = int(screen.res_x * 0.03)
    width = min(int(screen.res_x * 0.26), int((screen.res_x * 0.9 - gap * (len(actions) - 1)) / len(actions)))
    left = (screen.res_x - (width * len(actions) + gap * (len(actions) - 1))) // 2
    zones = {}
    label_font = screen.font(screen.defaultfontpath, int(height * 0.36))
    for index, action in enumerate(actions):
        rect = pygame.Rect(left + index * (width + gap), bottom, width, height)
        zones[action] = rect
        chosen = action == selected
        fill = (46, 92, 60) if action == 'ok' else PANEL
        cshapes.rect(screen.screen, fill, rect, border_radius=16)
        cshapes.rect(screen.screen, accent if chosen else (90, 92, 100), rect, 6 if chosen else 2, border_radius=16)
        rendered = label_font.render(translate(f'check-{action}'), True, TEXT)
        screen.screen.blit(rendered, rendered.get_rect(center=rect.center))
    back_rect = cwizard.back_button(screen, focused=selected == cwizard.BACK)
    screen.update_screen()
    return zones, back_rect


class Test:
    '''
    The test of a line : the LED of the target lit segment after segment, the strip lit, a picture
    of the webcam (shown at once) ; the darts and the buttons on their screens (Tester)
    '''

    def __init__(self, screen, name):
        self.screen = screen
        self.name = name
        self.period = 0
        self.button = name in ('card', 'buttons')
        self.help = f'check-help-{name}'
        # (the first step lights the 20)
        self.position = -1
        self.picture = None
        self.parts = ()
        self.order = []
        self.event = getattr(screen.rpi, 'event', None)
        if name == 'target_leds' and leds_of(screen, 'TARGET'):
            self.parts = target_parts(screen)
            # The segments clockwise from the 20 (their tire with them), then the bull
            self.order = [f'{number}' for number in cwizard.ORDER] + (['B'] if 'bull' in self.parts else [])
            self.period = SWEEP
            self.send('target', 'off')
            self.step()
        elif name == 'strip' and leds_of(screen, 'STRIP'):
            # (in a thread of the server, as the long animations of the game : the next order, off or quit, stops
            # it ; as it was, the server played its 1000 rounds before reading anything else, and went on while the
            # wizard lit the same strip)
            self.send('strip', 'thread:Rainbow,1000,random,20')
        elif name == 'webcam' and camera_of(screen):
            self.picture = self.webcam_picture()
        elif name in ('target_leds', 'strip', 'webcam'):
            self.help = f'check-help-{name}-none'

    def send(self, device, message):
        ''' An order to the server of the LED of the target or of the strip (the game's own) '''
        if self.event is None:
            return
        topic = getattr(self.event, f'{device}_topic', None)
        try:
            if topic:
                self.event.mqtt_publish(topic, message)
        except Exception as error:    # pylint: disable=broad-except
            self.screen.logs.error(f"Settings to check : LED not lit ({error})")

    def step(self):
        ''' The next segment of the target lit '''
        if not self.order:
            return
        self.position = (self.position + 1) % len(self.order)
        lit = self.order[self.position]
        if lit == 'B':
            goals = ['SB', 'DB']
        else:
            goals = [f'{kind}{lit}' for kind in ('S', 'D', 'T')] + ([f'E{lit}'] if 'tire' in self.parts else [])
        self.send('target', 'goal:' + '|'.join(f'{goal}#white' for goal in goals))

    def stop(self):
        ''' The LED put out '''
        if self.name == 'target_leds' and self.order:
            self.send('target', 'nogoal')
            self.send('target', 'off')
            self.order = []
        elif self.name == 'strip':
            self.send('strip', 'off')

    def webcam_picture(self):
        from include import ccamera    # pylint: disable=import-outside-toplevel
        ident, size = camera_of(self.screen)
        if not str(ident).isdigit():
            # (camera_id I : the first one found at the start)
            cameras = ccamera.find_cameras(self.screen.logs) or {}
            if not cameras:
                return None
            ident = next(iter(cameras))
        target = os.path.join('/tmp', 'raspydarts_check_webcam.jpg')
        try:
            if ccamera.snapshot(ident, size, target, self.screen.logs):
                return pygame.image.load(target).convert()
        except (pygame.error, OSError, ValueError):
            pass
        return None

    def draw(self, area):
        ''' The drawing of the test in area '''
        surface = self.screen.screen
        if self.name == 'target_leds' and self.order:
            cwizard.draw_target(surface, area, self.parts or cconfig.TARGET_PARTS, numbers=True)
            center, radius = cwizard.target_geometry(area, 'tire' in self.parts)
            lit = self.order[self.position]
            yellow = (255, 214, 0)
            if lit == 'B':
                cshapes.circle(surface, yellow, center, int(radius * cwizard.RINGS['SB'][1]), max(4, radius // 25))
            else:
                angle = cwizard.segment_angle(int(lit))
                outer = cwizard.TIRE_RING[1] if 'tire' in self.parts else 1.0
                polygon = cwizard.ring_polygon(center, radius * cwizard.RINGS['SB'][1], radius * outer, angle - 9, angle + 9)
                cshapes.polygon(surface, yellow, polygon, max(4, radius // 25))
        elif self.name == 'webcam' and self.picture is not None:
            image = self.picture
            ratio = min(area.width / image.get_width(), area.height / image.get_height())
            size = (max(1, int(image.get_width() * ratio)), max(1, int(image.get_height() * ratio)))
            scaled = pygame.transform.smoothscale(image, size)
            surface.blit(scaled, scaled.get_rect(center=area.center))
        elif self.name == 'webcam' and camera_of(self.screen):
            # (set in the file, but no picture from it : not plugged, another number)
            font = self.screen.font(self.screen.defaultfontpath, int(min(self.screen.res_x, self.screen.res_y) * 0.05))
            rendered = font.render(self.screen.lang.translate('check-no-picture'), True, WARN_COLOR)
            surface.blit(rendered, rendered.get_rect(center=area.center))
        elif self.name == 'language':
            code = str(self.screen.config.get_value('SectionGlobals', 'locale', False) or 'fr_FR')
            flag = next((flag for lang, _label, flag in cwizard.LANGUAGES if lang == code), None)
            if flag:
                side = min(area.width, area.height) * 0.6
                cwizard.flag_drawing(flag)(surface, pygame.Rect(0, 0, int(side * 1.5), int(side)).move(
                    area.centerx - int(side * 0.75), area.centery - int(side / 2)))

    def run_screen(self):
        ''' Tester : the screen of the test of the target or of the buttons, Escape back here '''
        if self.name == 'card':
            self.screen.test_target_menu()
        elif self.name == 'buttons':
            self.screen.test_buttons_menu()


# ---------------------------------------------------------------------------- Modifier
# What the setting of a card writes (Config.set_..._card_config) : the wiring of the target, its segments, the buttons
CARD_SECTIONS = ('Raspberry_BoardPinsIns', 'Raspberry_BoardPinsOuts', 'SectionKeys', 'Raspberry')


def put_back(screen, sections):
    ''' Sections of the configuration as they were (in memory) '''
    for name, values in sections.items():
        screen.config.set_config(name, values)


def edit(screen, name, keep_buttons=False):
    '''
    The screens which change a line : 'restart' (written, the game to start again), True (written,
    no restart), None : nothing changed (Retour). keep_buttons (the card, from Paramétrage matériel : its
    buttons set in Périphériques, not checked again after it) : the buttons of the borne kept, and the
    same card chosen again : its wiring and its segments too
    '''
    steps = dict((line, steps) for line, steps, _restart in LINES)[name]
    restart = dict((line, restart) for line, _steps, restart in LINES)[name]
    if name == 'language':
        return edit_language(screen)
    if name == 'orientation':
        return edit_orientation(screen)
    if name == 'raspyhub':
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        if not craspyhub.online():
            screen.message([screen.lang.translate('check-no-internet')], 3000, None, 'middle', 'big')
            return None
        return True if craspyhub.link_screen(screen, wizard=False) == 'linked' else None
    state = prepared_state(screen, name)
    # The LED tried by the wizard on their GPIO : the servers of the game stopped meanwhile (both cannot use the
    # same GPIO), started again with what was chosen
    servers = getattr(screen, 'led_servers', None) if name in ('target_leds', 'strip') else None
    buttons_before = section(screen, 'Raspberry')
    # (the setting of a card changes them as soon as it is chosen : put back on Retour)
    card_before = {kind: section(screen, kind) for kind in CARD_SECTIONS} if name == 'card' else {}
    if servers is not None:
        servers.stop()
    try:
        if screen.wizard_run(state, list(steps)) == cwizard.BACK:
            if card_before:
                put_back(screen, card_before)
                screen.apply_card_target()
            return None
        if card_before and keep_buttons:
            # (another card or wiring of its own : its pins typed again, they are kept)
            same = state.get('card') == state.get('card_now') and state.get('card') != cwizard.OTHER
            put_back(screen, card_before if same else {'Raspberry': card_before['Raspberry']})
            if same:
                screen.apply_card_target()
                restart = False
        if name == 'target_leds':
            keep_target_pin(screen, state)
        if name == 'buttons' and state.get('buttons'):
            state['buttons'] = kept_buttons(buttons_before, state['buttons'])
            try:
                screen.rpi.set_io(state['buttons'])
                screen.rpi.apply_gpio_buttons(state['buttons'])
            except Exception as error:    # pylint: disable=broad-except
                screen.logs.error(f"Settings to check : buttons not read at once ({error})")
        screen.wizard_keep(state)
        screen.config.write_file()
    finally:
        if servers is not None:
            servers.start(section(screen, 'Raspberry_Leds'), section(screen, 'LEDTarget'))
    screen.logs.info(f"Settings to check : {name} changed")
    if restart:
        screen.message([screen.lang.translate('config-restart')], 2500, None, 'middle', 'big')
        return 'restart'
    return True


def keep_target_pin(screen, state):
    '''
    The GPIO of the LED of the target chosen (the step of the strip, which wrote it, not shown) : the strip
    left as it is
    '''
    leds = section(screen, 'Raspberry_Leds')
    target = state.get('led_target') if state.get('leds_ji') == 'yes' else None
    if target:
        leds.update({'PIN_TARGETLED': target['pin'], 'BRI_TARGETLED': target['bri'], 'TYP_TARGETLED': target['typ']})
    else:
        leds['PIN_TARGETLED'] = cwizard.NO_LED
    screen.config.set_config('Raspberry_Leds', leds)
    try:
        screen.rpi.set_leds_conf(leds)
    except (KeyError, TypeError, ValueError) as error:
        screen.logs.error(f"Settings to check : LED of the target not given to the game ({error})")


def kept_buttons(before, learnt):
    '''
    The buttons learnt again, with what the learning does not ask kept (the shock sensor not knocked, a toy,
    a button on a GPIO) : a setting of before, on a pin no other one took now
    '''
    result = dict(learnt)
    taken = {str(value).strip() for value in result.values() if str(value).strip()}
    for key, value in before.items():
        value = str(value or '').strip()
        # (the pins only : not EXTENDED_GPIO, the kind of board learnt again)
        if not key.startswith(('PIN_', 'LIGHT_', 'TOY')):
            continue
        if value and not str(result.get(key) or '').strip() and value not in taken:
            result[key] = value
            taken.add(value)
    return result


def prepared_state(screen, name):
    '''
    The answers of the wizard the steps of a line start from (those of the file)
    '''
    state = {}
    target = leds_of(screen, 'TARGET')
    leds = section(screen, 'Raspberry_Leds')
    if target:
        state['leds_ji'] = 'yes'
        state['led_target'] = {'pin': target[0], 'bri': leds.get('BRI_TARGETLED'), 'typ': leds.get('TYP_TARGETLED')}
    if name == 'card':
        # (the card of the file shown first)
        state['card_now'] = card_code(screen)
    if name == 'target_leds':
        # (the parts with LED offered : those of the file)
        parts = target_parts(screen)
        state['tire_parts'] = next((kind for kind, kept in cconfig.TIRE_CHOICES.items() if tuple(kept) == parts), None)
        # (the board of LED offered : the one of the card of the file)
        code = next((code for code, (label, _maker, _photo) in cwizard.CARDS.items() if label == (card_name(screen) or '').split(' / ')[0]), None)
        state['card'] = code
    return state


def edit_language(screen):
    '''
    The language : chosen on the flags, taken at once
    '''
    now = str(screen.config.get_value('SectionGlobals', 'locale', False) or 'fr_FR')
    choices = [(code, label, cwizard.flag_drawing(flag)) for code, label, flag in cwizard.LANGUAGES]
    initial = next((index for index, (code, _label, _drawing) in enumerate(choices) if code == now), 0)
    answer = cwizard.ask(screen, 'language-title', 'language-question', choices, initial=initial, columns=3, translated=False)
    if answer == cwizard.BACK:
        return None
    if answer != now and screen.lang.use(answer):
        screen.config.config['SectionGlobals']['locale'] = answer
        screen.config.write_file()
        screen.logs.info(f"Settings to check : language {answer}")
    return True


def edit_orientation(screen):
    '''
    The orientation of the screen : another one written for the system, the borne started again
    (Raspberry Pi 3 and 4 : the Raspberry, else the game)
    '''
    from include import corientation    # pylint: disable=import-outside-toplevel
    now = corientation.current()
    choices = [(angle, f'orientation-{corientation.NAMES[angle]}', cwizard.orientation_drawing(angle)) for angle in corientation.CHOICES]
    initial = next((index for index, (angle, _label, _drawing) in enumerate(choices) if angle == now), 1)
    answer = cwizard.ask(screen, 'orientation-title', 'orientation-question', choices, initial=initial,
                         turns=lambda angle: (angle - now) % 360)
    if answer == cwizard.BACK:
        return None
    if answer == now:
        return True
    if not corientation.write(answer):
        screen.logs.error(f"Settings to check : orientation {answer} degrees not written")
        screen.message([screen.lang.translate('orientation-not-written')], 4000, screen.colorset['menu-ko'], 'middle', 'big')
        return None
    screen.config.config['SectionGlobals']['screen_rotation'] = answer
    screen.config.write_file()
    screen.logs.info(f"Settings to check : orientation {now} -> {answer} degrees, restart")
    # The line kept as checked : the screen turned is seen at once after the restart
    done = screen.config.checks_done() or []
    screen.config.keep_checks(done + (['orientation'] if 'orientation' not in done else []))
    screen.display_background()
    background = screen.screen.copy()
    cwizard.turned_notice(screen, (answer - now) % 360, screen.lang.translate('orientation-restarting'), background)
    corientation.restart()
    return 'restart'
