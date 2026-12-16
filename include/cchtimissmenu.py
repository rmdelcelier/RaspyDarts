"""
Paramètres > ChtiMISS (after the work of Pascal62110) : a piezo sensor counts the darts out of the
target (include/cchtimiss.py).

- At the top : the sensor found or not (ADS1015 / ADS1115 at the address 0x48 of the I2C bus).
- Its settings : the detection on or off, its sensitivity (its threshold in mV), the time to take
  the darts out after a turn.
- Its calibration : the rest, three darts in the target, three in the wood, a threshold proposed
  between the noise and the shocks. Its tries : the shocks of the target, of the wood, of the
  sound of the cabinet, beside the noise and the threshold.

Drawn as the other screens (GranBoard, Commande vocale...) : the colours of the theme, their
lines and their buttons, everything in the middle.
"""

import time

import pygame

from include import cbganim
from include import cchtimiss
from include.cautodartsmenu import button
from include.cgranboardmenu import VALIDATE, Column, ask

# The tries : their name, their shocks measured
TRIES = {'target': ('chtimiss-throw-target', 3), 'wood': ('chtimiss-throw-wood', 3), 'sound': ('chtimiss-play-sound', 1)}
# A measure : its time (s), and the time before it
MEASURE = 5
COUNTDOWN = 5
# A result shown until a key, this time at most (ms)
RESULT = 10000


def sensor_found():
    '''
    The converter answers on the I2C bus
    '''
    try:
        cchtimiss.Sensor().close()
        return True
    except (ImportError, OSError):
        return False


@cbganim.moving
def chtimiss_menu(screen):
    '''
    The screen of ChtiMISS, until Retour
    '''
    from include import cmenueditor    # pylint: disable=import-outside-toplevel
    tr = screen.lang.translate
    selected = 'enabled'
    found = sensor_found()
    while True:
        settings = cchtimiss.load()
        white = screen.colorset['menu-text-white']

        screen.display_background()
        screen.menu_header(tr('chtimiss'), tr('chtimiss-sub'))
        column = Column(screen, 14)
        column.text(tr('chtimiss-found' if found else 'chtimiss-missing'),
                    screen.colorset.get('menu-ok' if found else 'menu-ko') or white)
        column.skip(0.3)
        zones = {}
        threshold = settings['threshold']
        for name, label, value in (
                ('enabled', 'chtimiss-enabled', tr('yes' if settings['enabled'] else 'no')),
                ('sensitivity', 'chtimiss-sensitivity', f"{cchtimiss.sensitivity(threshold)} % ({threshold:g} mV)"),
                ('takeout', 'chtimiss-takeout', f"{settings['takeout']} s")):
            rect = column.rect(1.05)
            cmenueditor.value_item(screen, rect, tr(label), value, selected == name, ratio=0.4)
            zones[name] = tuple(rect)
        column.skip(0.3)
        # Without the sensor, its measures cannot be done : greyed
        for name, label in (('calibrate', 'chtimiss-calibrate'), ('target', 'chtimiss-test-target'),
                            ('wood', 'chtimiss-test-wood'), ('sound', 'chtimiss-test-sound')):
            rect = column.rect(1.05)
            button(screen, rect, tr(label), selected == name and found, greyed=not found)
            if found:
                zones[name] = tuple(rect)
        rect = column.rect(1.05)
        button(screen, rect, tr('chtimiss-defaults'), selected == 'defaults')
        zones['defaults'] = tuple(rect)
        column.skip(0.2)
        rect = column.rect(1.6, 0)
        cmenueditor.paragraph(screen, tr('chtimiss-help'), rect, white)
        zones['back'] = screen.display_button(selected == 'back', 'back', special='escape')
        if selected not in zones:
            selected = 'enabled'
            continue
        screen.update_screen()

        selected, done = ask(screen, zones, selected, 5000)
        if done == 'escape' or (done and selected == 'back'):
            return
        if not done:
            if done is None:
                found = sensor_found()
            continue
        if selected == 'enabled':
            settings['enabled'] = not settings['enabled']
            cchtimiss.save(settings, screen.logs)
        elif selected == 'sensitivity':
            value = screen.slider(f"{tr('chtimiss-sensitivity')} (%)", cchtimiss.sensitivity(threshold), 0, 100)
            if value != 'escape':
                settings['threshold'] = cchtimiss.threshold_of(value)
                cchtimiss.save(settings, screen.logs)
        elif selected == 'takeout':
            value = screen.slider(f"{tr('chtimiss-takeout')} (s)", settings['takeout'], *cchtimiss.TAKEOUTS)
            if value != 'escape':
                settings['takeout'] = int(value)
                cchtimiss.save(settings, screen.logs)
        elif selected == 'defaults':
            if screen.popup_yes_no(tr('chtimiss-defaults-ask'), title=tr('chtimiss')):
                cchtimiss.save(dict(cchtimiss.DEFAULTS), screen.logs)
        elif selected in ('calibrate',) + tuple(TRIES):
            measures(screen, selected)
            found = sensor_found()


def measures(screen, kind):
    '''
    The calibration or a try : the darts of the target not read meanwhile (not taken as keys of
    this screen)
    '''
    tr = screen.lang.translate
    sensor = None
    target = screen.rpi.target_enabled
    screen.rpi.target_enabled = False
    try:
        clear_inputs()
        sensor = cchtimiss.Sensor()
        if kind == 'calibrate':
            calibration(screen, sensor)
        else:
            noise = rest(screen, sensor)
            label, count = TRIES[kind]
            peaks = measure(screen, sensor, label, count)
            settings = cchtimiss.load()
            result(screen, [f"{tr('chtimiss-shocks')} : {' / '.join(f'{peak:g}' for peak in peaks)} mV",
                            tr('chtimiss-noise').replace('{mv}', f'{noise:.1f}'),
                            tr('chtimiss-threshold').replace('{mv}', f"{settings['threshold']:g}")])
    except (ImportError, OSError) as error:
        screen.logs.error(f"ChtiMISS : measure stopped ({error})")
        screen.message([tr('chtimiss-error'), str(error)], 4000, screen.colorset['menu-ko'], 'middle', 'big')
    finally:
        if sensor is not None:
            sensor.close()
        clear_inputs()
        screen.rpi.target_enabled = target


def calibration(screen, sensor):
    '''
    The rest, three darts in the target, three in the wood : the threshold proposed, kept if
    wanted
    '''
    tr = screen.lang.translate
    noise = rest(screen, sensor)
    peaks = measure(screen, sensor, 'chtimiss-throw-target', 3) + measure(screen, sensor, 'chtimiss-throw-wood', 3)
    threshold = cchtimiss.proposed(noise, peaks)
    lines = [tr('chtimiss-noise').replace('{mv}', f'{noise:.1f}'),
             f"{tr('chtimiss-shocks')} : {' / '.join(f'{peak:g}' for peak in peaks)} mV",
             tr('chtimiss-proposed').replace('{mv}', f'{threshold:g}') if threshold is not None else tr('chtimiss-not-valid')]
    page(screen, lines + [tr('chtimiss-take-out')])
    time.sleep(COUNTDOWN)
    clear_inputs()
    if threshold is None:
        result(screen, lines)
    elif screen.popup_yes_no(tr('chtimiss-save-ask').replace('{mv}', f'{threshold:g}'), title=tr('chtimiss')):
        settings = cchtimiss.load()
        settings['threshold'] = threshold
        cchtimiss.save(settings, screen.logs)


def rest(screen, sensor):
    '''
    The rest measured, nothing touching the cabinet : its noise (mV)
    '''
    tr = screen.lang.translate
    countdown(screen, tr('chtimiss-rest'))
    page(screen, [tr('chtimiss-rest'), tr('chtimiss-measuring')])
    return sensor.calibrate(MEASURE)[1]


def measure(screen, sensor, label, count):
    '''
    The strongest shock of each measure (mV)
    '''
    tr = screen.lang.translate
    peaks = []
    for index in range(count):
        title = f"{tr(label)} - {index + 1}/{count}"
        countdown(screen, title)
        page(screen, [title, tr('chtimiss-now').replace('{n}', str(MEASURE))], screen.colorset.get('menu-ok'))
        peak = sensor.peak(MEASURE)
        peaks.append(peak)
        page(screen, [title, tr('chtimiss-peak').replace('{mv}', f'{peak:g}')])
        time.sleep(2)
    return peaks


def result(screen, lines):
    '''
    What was measured : shown until a key (RESULT at most)
    '''
    page(screen, lines, screen.colorset.get('menu-favorite'), first=True)
    clear_inputs()
    screen.rpi.listen_inputs(['arrows', 'fx'], VALIDATE, timeout=RESULT)


def countdown(screen, title):
    for left in range(COUNTDOWN, 0, -1):
        page(screen, [title, screen.lang.translate('chtimiss-start-in').replace('{n}', str(left))])
        time.sleep(1)


def page(screen, lines, color=None, first=False):
    '''
    A step of the measures : its lines in the middle (the second in this colour, or the first)
    '''
    white = screen.colorset['menu-text-white']
    screen.display_background()
    screen.menu_header(screen.lang.translate('chtimiss'), screen.lang.translate('chtimiss-sub'))
    column = Column(screen, 1.4 * len(lines))
    for index, line in enumerate(lines):
        column.text(line, (color or white) if index == (0 if first else 1) else white, height=1.1, gap=0.3)
    screen.update_screen()
    pygame.event.pump()


def clear_inputs():
    '''
    What was touched during the measures : not for the screen after
    '''
    pygame.event.pump()
    pygame.event.clear([pygame.KEYDOWN, pygame.KEYUP, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP,
                        pygame.FINGERDOWN, pygame.FINGERUP])
