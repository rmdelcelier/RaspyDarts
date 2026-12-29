"""
Fond animé (the background of a screen in Boutons et raccourcis, or Fond des écrans) : the type of
animated background first (none, drawn effect, animated background drawn, both, video or animated
GIF), then only its settings, what it gives played on the right (live, while a list is gone through
too) ; Valider gives them back (written by the one who asked, in the menus of the theme), Retour
leaves it as it was. The video is chosen in the explorer (include/cexplorer.py), played in its
preview.
"""

import os
import time

import pygame
from include import cshapes

from include import cbganim
from include import ceffects
from include import cexplorer
from include import cmemory
from include import cpaths

LOGO = os.path.join(cpaths.ROOT_DIR, 'images', 'boot_logo.png')
EFFECT_KEYS = (('effect', 'animated_effect', ceffects.EFFECTS, 'animated-effect-', 'none'),
               ('effect-color', 'animated_effect_color', tuple(ceffects.COLORS), 'animated-effect-color-', 'auto'),
               ('effect-amount', 'animated_effect_amount', tuple(ceffects.AMOUNTS), 'animated-effect-amount-', 'normal'),
               ('effect-speed', 'animated_effect_speed', tuple(ceffects.SPEEDS), 'animated-effect-speed-', 'normal'))
RATE = 25


def menu_background(screen, size):
    '''
    The background of the menus as they are shown (the still picture of the video chosen, or
    the background of the theme), at this size : what an effect is seen over
    '''
    animated = screen.bganim
    picture = None
    if animated.still and animated.still_surface() is not None:
        picture = animated.still_surface()
    else:
        picture = pygame.Surface(screen.screen.get_size(), 0, screen.screen)
        saved = screen.screen
        screen.screen = picture
        try:
            screen.display_background()
        finally:
            screen.screen = saved
    return pygame.transform.smoothscale(picture, size)


class Preview:
    '''
    Something played in the box of the preview of the explorer, or of the screen of the effect :
    drawn at each turn of the reading of the inputs (tick), RATE times a second at most
    '''

    def __init__(self, screen, box):
        self.screen = screen
        self.box = pygame.Rect(box)
        self.surface = pygame.Surface(self.box.size, 0, screen.screen)
        self.last = time.time()
        self.next = 0
        self.path = None

    def caption(self, translate):
        return ''

    def frame(self, elapsed):
        raise NotImplementedError

    def tick(self):
        now = time.time()
        if now < self.next:
            return
        # Someone looking with VNC : slower (see cbganim.remote_viewer)
        self.next = now + 1 / (cbganim.REMOTE_RATE if cbganim.remote_viewer() else RATE)
        elapsed, self.last = now - self.last, now
        if self.frame(elapsed) is False:
            # Nothing changed : nothing sent
            return
        self.screen.screen.blit(self.surface, self.box)
        self.screen.update_screen(rect=self.box)

    def stop(self):
        pass


class EffectPreview(Preview):
    '''
    A drawn effect over the background of the menus, or over the animated background chosen
    (what it gives on the screen)
    '''

    def __init__(self, screen, box, settings, scene='none', scene_color='auto'):
        super().__init__(screen, box)
        self.scene_name = scene
        self.scene = ceffects.make_scene(scene, self.box.size, LOGO, theme_color=screen.colorset.get('menu-selected'),
                                         color=scene_color)
        self.base = self.scene.background() if self.scene is not None else menu_background(screen, self.box.size)
        self.settings = None
        self.effect = None
        self.set(settings)

    def set(self, settings):
        if settings != self.settings:
            self.settings = settings
            self.still = False
            name, color, amount, speed = settings
            # As big as on the screen (the box is smaller : the particles would be barely seen)
            self.effect = ceffects.make(name, self.box.size, color, amount, speed,
                                        theme_color=self.screen.colorset.get('menu-selected'), scale=0.8)

    def caption(self, translate):
        text = translate(f'animated-effect-{self.settings[0]}')
        if self.scene is not None:
            text = f"{translate('animated-scene-' + self.scene_name)} + {text}"
        return text

    def frame(self, elapsed):
        if self.effect is None and self.scene is None and getattr(self, 'still', False):
            return False
        self.still = self.effect is None
        self.surface.blit(self.base, (0, 0))
        if self.scene is not None:
            self.scene.step(elapsed)
            self.scene.draw(self.surface)
        if self.effect is not None:
            self.effect.step(elapsed)
            self.effect.draw(self.surface)
        return True


class ScenePreview(Preview):
    '''
    An animated background drawn (its background kept once)
    '''

    def __init__(self, screen, box, name):
        super().__init__(screen, box)
        self.name = name
        self.scene = ceffects.make_scene(name, self.box.size, LOGO, theme_color=screen.colorset.get('menu-selected'))
        self.base = self.scene.background() if self.scene is not None else None

    def caption(self, translate):
        return translate(f'animated-scene-{self.name}')

    def frame(self, elapsed):
        if self.scene is None:
            # No animated background : drawn once
            if getattr(self, 'blank', False):
                return False
            self.blank = True
            self.surface.fill((0, 0, 0))
            return True
        self.surface.blit(self.base, (0, 0))
        self.scene.step(elapsed)
        self.scene.draw(self.surface)


class StatusPreview(Preview):
    '''
    The rate, how the preparation of the video goes, what the animated background does
    '''

    def __init__(self, screen, box):
        super().__init__(screen, box)
        self.text = None

    def frame(self, elapsed):
        from include import cmenueditor    # pylint: disable=import-outside-toplevel
        translate = self.screen.lang.translate
        status = cmenueditor.animated_status(self.screen)
        text = (status, translate('animated-background-help'))
        if text == self.text:
            return False
        self.text = text
        self.surface.fill((40, 40, 40))
        inner = self.surface.get_rect().inflate(-int(self.box.width * 0.08), -int(self.box.height * 0.08))
        saved = self.screen.screen
        self.screen.screen = self.surface
        try:
            cmenueditor.paragraph(self.screen, status, pygame.Rect(inner.x, inner.y, inner.width, int(inner.height * 0.3)),
                                  (255, 220, 0))
            cmenueditor.paragraph(self.screen, text[1], pygame.Rect(inner.x, inner.y + int(inner.height * 0.35), inner.width,
                                                                    int(inner.height * 0.65)), (255, 255, 255))
        finally:
            self.screen.screen = saved

    def tick(self):
        # Once a second is enough
        now = time.time()
        if now < self.next:
            return
        super().tick()
        self.next = now + 1


TYPES = ('none', 'effect', 'scene', 'scene-effect', 'video')
# The lines of a colour : chosen in the palette of Personnaliser le thème (cthemeeditor.pick_color)
COLOR_ROWS = ('effect-color', 'scene-color')
COLOR_BUTTONS = ('fine', 'auto', 'theme')
SCENE_CHOICES = tuple(name for name in ceffects.SCENES if name != 'none')
# The lines shown for each type
TYPE_ROWS = {'none': ('type',),
             'effect': ('type', 'effect', 'effect-color', 'effect-amount', 'effect-speed'),
             'scene': ('type', 'scene', 'scene-color'),
             'scene-effect': ('type', 'scene', 'scene-color', 'effect', 'effect-color', 'effect-amount', 'effect-speed'),
             'video': ('type', 'video', 'rate')}


def load(animated=None):
    '''
    The settings given ({animated : ...} of a background ; none : a new one), as the screen shows
    them : the type, and each value
    '''
    animated = animated if isinstance(animated, dict) else {}
    work = {'video': str(animated.get('video') or ''),
            'scene': str(animated.get('scene') or 'none'),
            'scene-color': str(animated.get('scene-color') or 'auto'),
            'rate': str(animated.get('rate') or 'auto')}
    for name, _key, _choices, _prefix, default in EFFECT_KEYS:
        work[name] = str(animated.get(name) or default)
    work['type'] = animated.get('type') if animated.get('type') in TYPES else (
        'video' if work['video'] else ('scene' if work['scene'] != 'none' else ('effect' if work['effect'] != 'none' else 'none')))
    if work['scene'] == 'none':
        work['scene'] = SCENE_CHOICES[0]
    if work['effect'] == 'none':
        work['effect'] = 'sparks'
    return work


def settings_of_work(work):
    '''
    The settings to write ({animated : ...}) : what the type uses
    '''
    kind = work['type']
    used = {'type': kind}
    if kind == 'video':
        used.update(video=work['video'], rate=work['rate'])
    if kind in ('scene', 'scene-effect'):
        used.update(scene=work['scene'], **{'scene-color': work['scene-color']})
    if kind in ('effect', 'scene-effect'):
        used.update({name: work[name] for name, *_rest in EFFECT_KEYS})
    return used


# A still picture of an animated background (the screens drawn by the game itself : no animation),
# kept : {(settings, size) : surface}
STILLS = {}


def still_of(screen, animated, size):
    '''
    A still picture of these settings at this size : the first picture of the video, the animated
    background drawn at a moment ; None : nothing of its own (an effect alone : over the theme)
    '''
    work = load(animated)
    key = (repr(sorted(settings_of_work(work).items())), cbganim.video_file(screen, work['video']), tuple(size))
    if key in STILLS:
        return STILLS[key]
    picture = None
    try:
        if work['type'] == 'video' and os.path.isfile(cbganim.video_file(screen, work['video'])):
            path = cbganim.make_still(cbganim.video_file(screen, work['video']), size)
            if path:
                picture = pygame.transform.smoothscale(pygame.image.load(path).convert(), size)
        elif work['type'] in ('scene', 'scene-effect'):
            scene = ceffects.make_scene(work['scene'], size, LOGO, theme_color=screen.colorset.get('menu-selected'),
                                        color=work['scene-color'])
            if scene is not None:
                picture = scene.background()
                scene.step(0.6)
                scene.draw(picture)
    except Exception as error:    # pylint: disable=broad-except
        screen.logs.warning(f"Animated background : no still picture ({error})")
        picture = None
    while len(STILLS) >= cmemory.limit(4, 1):
        STILLS.pop(next(iter(STILLS)))
    STILLS[key] = picture
    return picture


def preview_of(screen, box, work):
    '''
    What the screen will show for these settings, played in the box
    '''
    kind = work['type']
    effect = tuple(work[name] for name, *_rest in EFFECT_KEYS)
    if kind == 'video':
        video = cbganim.video_file(screen, work['video'])
        if os.path.isfile(video):
            return cexplorer.VideoPreview(screen, video, box)
        return ScenePreview(screen, box, 'none')
    if kind == 'none':
        return EffectPreview(screen, box, ('none',) + effect[1:], 'none')
    if kind == 'effect':
        return EffectPreview(screen, box, effect, 'none')
    if kind == 'scene':
        return EffectPreview(screen, box, ('none',) + effect[1:], work['scene'], work['scene-color'])
    return EffectPreview(screen, box, effect, work['scene'], work['scene-color'])


def preview_key(work):
    return tuple(work[name] for name in ('type', 'video', 'scene', 'scene-color', 'effect', 'effect-color', 'effect-amount',
                                         'effect-speed'))


def choose(screen, keys, animated=None):
    '''
    Fond animé : the type first (none, drawn effect, animated background drawn, both, video or
    animated GIF), then only its settings ; each line with a choice opens its list (what it gives
    seen in the preview while going through it) ; Valider gives the settings back ({type, ...}),
    Retour : None. The wheel of a knob goes from a line to the next
    '''
    # pylint: disable=import-outside-toplevel
    from include.cscreen import DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS
    translate = screen.lang.translate
    work = load(animated)
    unit_x, unit_y = screen.res['x'] / 16, screen.res['y'] / 16
    box = pygame.Rect(int(8.6 * unit_x), int(2.6 * unit_y), int(6.6 * unit_x), int(8.6 * unit_y))
    inner = box.inflate(-int(unit_x / 3), -int(unit_y / 3))
    state = {'preview': None, 'key': None}

    def show(values):
        # The preview of these settings (made again when they change)
        key = preview_key(values)
        if key == state['key']:
            return
        if state['preview'] is not None:
            state['preview'].stop()
        state['preview'] = preview_of(screen, inner, values)
        state['key'] = key
        screen.idle_hook = state['preview'].tick

    selected = 0
    try:
        while True:
            rows = TYPE_ROWS[work['type']]
            count = len(rows) + 2
            selected = min(selected, count - 1)
            show(work)
            zones = draw_screen(screen, work, rows, selected, box)
            key = screen.rpi.listen_inputs(['arrows', 'fx'], ['escape', 'enter', 'space', 'single-click', 'PLAYERBUTTON',
                                                              'BACKUPBUTTON', 'GAMEBUTTON'])
            clicked = screen.is_clicked(zones, key)
            if clicked is not False and clicked is not None:
                selected, key = clicked, 'enter'
            if key in keys['escape']:
                return None
            if key in DOWN_KEYS + RIGHT_KEYS:
                selected = (selected + 1) % count
            elif key in UP_KEYS + LEFT_KEYS:
                selected = (selected - 1) % count
            elif key in keys['enter'] + ['space']:
                if selected == len(rows):
                    return None
                if selected == len(rows) + 1:
                    return settings_of_work(work)
                name = rows[selected]
                if name in COLOR_ROWS:
                    work[name] = choose_color(screen, keys, work, name, show)
                    state['key'] = None
                    continue
                if name == 'video':
                    chosen = cexplorer.explore(screen, translate('animated-background-choose-video'),
                                               cbganim.video_file(screen, work['video']) or None,
                                               kinds=cexplorer.VIDEOS)
                    if chosen and os.path.isfile(chosen):
                        screen.message([translate('animated-background-copying')], 0, None, 'middle', 'big')
                        kept = cbganim.keep_source(chosen, screen.logs)
                        if kept is None:
                            screen.message([translate('editor-import-failed')], 2500, 'menu-ko', 'middle', 'big')
                        else:
                            work['video'] = kept
                    state['key'] = None
                    continue
                choices, label = row_choices(screen, name)
                trial = dict(work)

                def preview(value, name=name, trial=trial):
                    # The choice shown in the list : seen at once in the preview
                    trial[name] = value
                    show(trial)
                    return box
                picked = screen.dropdown(unit_x, 3 * unit_y, [[choice, label(choice)] for choice in choices],
                                         navigate=work[name], width=7 * unit_x, preview=preview)
                if picked != 'escape':
                    work[name] = picked
                state['key'] = None
    finally:
        if state['preview'] is not None:
            state['preview'].stop()
        screen.idle_hook = None


def choose_color(screen, keys, work, name, show):
    '''
    The colour of a line chosen in the palette (its own colours, that of the theme, Réglage fin),
    the colour gone to seen at once in the preview ; on the left, the preview kept in sight.
    The setting given back (the same : Retour)
    '''
    from include import cthemeeditor    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    unit_x, unit_y = screen.res['x'] / 16, screen.res['y'] / 16
    value = work[name]
    current = value if value in COLOR_BUTTONS else ceffects.color_of(value)
    trial = dict(work)

    def hover(chosen):
        trial[name] = ceffects.color_text(chosen)
        show(trial)

    def label(button):
        return translate({'fine': 'theme-fine', 'back': 'theme-back'}.get(button, f'animated-effect-color-{button}'))
    panel = pygame.Rect(int(0.5 * unit_x), int(2.6 * unit_y), int(7.9 * unit_x), int(9.8 * unit_y))
    chosen = cthemeeditor.pick_color(screen, keys, translate(f'animated-background-{name}'), current, COLOR_BUTTONS, label,
                                     panel=panel, hover=hover)
    return value if chosen == 'back' else ceffects.color_text(chosen)


def row_choices(screen, name):
    '''
    The choices of a line and how each is said
    '''
    from include import cmenueditor    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    if name == 'type':
        return TYPES, lambda value: translate(f'animated-type-{value}')
    if name == 'scene':
        return SCENE_CHOICES, lambda value: translate(f'animated-scene-{value}')
    if name == 'scene-color':
        return tuple(ceffects.COLORS), lambda value: translate(f'animated-effect-color-{value}')
    if name == 'rate':
        choices = ('auto',) + (('30', '20', '15', '10') if screen.bganim.machine['memory'] else ()) + ('still',)
        return choices, lambda value: cmenueditor.rate_text(screen, value)
    _name, _key, choices, prefix, _default = next(row for row in EFFECT_KEYS if row[0] == name)
    if name == 'effect':
        choices = tuple(choice for choice in choices if choice != 'none')
    return choices, lambda value, prefix=prefix: translate(prefix + value)


def value_text(screen, work, name):
    translate = screen.lang.translate
    if name in COLOR_ROWS and work[name] not in COLOR_BUTTONS:
        # A colour : seen in its box (swatch)
        return ''
    if name == 'video':
        return os.path.basename(work['video']) if work['video'] else translate('animated-background-video-none')
    choices, label = row_choices(screen, name)
    return label(work[name])


def draw_screen(screen, work, rows, selected, box):
    '''
    The lines of the type chosen (value in its box, name beside it), the preview, the state of the
    video, Retour and Sauvegarder. The zones to click (the index of each line)
    '''
    from include import cmenueditor    # pylint: disable=import-outside-toplevel
    translate = screen.lang.translate
    colorset = screen.colorset
    unit_x, unit_y = screen.res['x'] / 16, screen.res['y'] / 16
    screen.display_background()
    white = screen.text_on_background()
    screen.menu_header(translate('animated-background'), translate('animated-background-hint'))
    zones = {}
    bottom = 0
    for index, name in enumerate(rows):
        rect = pygame.Rect(int(unit_x), int(2.8 * unit_y + index * 1.35 * unit_y), int(7 * unit_x), int(1.1 * unit_y))
        cmenueditor.value_item(screen, rect, translate(f'animated-background-{name}'), value_text(screen, work, name),
                               index == selected)
        if name in COLOR_ROWS and work[name] not in COLOR_BUTTONS:
            color = ceffects.color_of(work[name])
            if color is not None:
                swatch = pygame.Rect(rect.x, rect.y, int(rect.width * 0.3), rect.height).inflate(-int(unit_x / 3),
                                                                                                -int(rect.height / 2.5))
                cshapes.rect(screen.screen, color, swatch, border_radius=int(unit_y / 8))
                cshapes.rect(screen.screen, (255, 255, 255), swatch, 2, border_radius=int(unit_y / 8))
        zones[index] = tuple(rect)
        bottom = rect.bottom
    if work['type'] == 'video':
        # How the preparation of the video goes
        status = pygame.Rect(int(unit_x), bottom + int(unit_y * 0.4), int(7 * unit_x), int(1.6 * unit_y))
        cmenueditor.paragraph(screen, cmenueditor.animated_status(screen), status, white)
    help_rect = pygame.Rect(int(unit_x), int(11.4 * unit_y), int(14 * unit_x), int(1.2 * unit_y))
    cmenueditor.paragraph(screen, translate(f'animated-type-help-{work["type"]}'), help_rect, white)
    screen.new_blit_rect2(box, colorset['menu-buttons'], corners='All', border_radius=int(unit_y / 4))
    zones[len(rows)] = screen.display_button(selected == len(rows), 'back', special='escape')
    zones[len(rows) + 1] = screen.display_button(selected == len(rows) + 1, 'validate', special='return')
    screen.update_screen()
    return zones
