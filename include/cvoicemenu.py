"""
Paramètres > Commande vocale : the game listens to a microphone (include/cvoice.py).

- On the left : its state, the listening on or off, the microphone with its level, its
  installation if needed, the last words heard.
- On the right : all that can be said, in the language of the game, the numbered favorites
  included. What is said here is shown (its line lit), and not done : the place to try.

Drawn as the other screens (Autodarts, GranBoard...) : the colours of the theme, their lines and
their buttons.
"""

import time

import pygame

from include import cvoice
from include import cvoicewords
from include.cautodartsmenu import button
from include.cgranboardmenu import ask

# A command heard stays lit this long (s)
LIT = 3


def state_of(screen, voice):
    '''
    Its state : the text, the colour
    '''
    tr = screen.lang.translate
    installation = voice.installation
    if installation is not None and installation.state == 'running':
        return f"{tr('voice-state-installing')} {int(installation.fraction * 100)} %", 'menu-warning'
    if cvoice.machine() is None:
        return tr('voice-state-unsupported'), 'menu-ko'
    if not cvoice.installed(voice.language):
        return tr('voice-state-missing'), 'menu-warning'
    tag = {'ready': 'menu-ok', 'loading': 'menu-warning', 'off': 'menu-text-white'}.get(voice.state, 'menu-ko')
    return tr(f'voice-state-{voice.state}'), tag


def installation_state(screen, voice):
    '''
    The installation in the activity indicator, then its end
    '''
    installation = voice.installation

    def state():
        tr = screen.lang.translate
        ended(screen, voice)
        if installation.state == 'running':
            return {'text': tr('voice-state-installing'), 'fraction': installation.fraction}
        failed = installation.state == 'failed'
        return {'text': tr('voice-install-error' if failed else 'voice-install-done'), 'final': True, 'failed': failed}

    return state


def ended(screen, voice):
    '''
    The installation ended, its screen shown or not : the listening put on at once
    '''
    installation = voice.installation
    if installation is None or installation.state == 'running':
        return
    voice.installation = None
    if installation.state == 'done':
        voice.settings['enabled'] = True
        cvoice.save(voice.settings, screen.logs)
        voice.configure()
    else:
        voice.install_error = installation.error or 'other'


def install(screen, voice):
    '''
    Installer : asked, then done in the background (the screen can be left)
    '''
    if not screen.wait_validation('voice-install-question'):
        return
    voice.install_error = None
    voice.installation = cvoice.Installation(screen.logs, voice.language)
    screen.activities.add('voice-install', installation_state(screen, voice))


def choose_microphone(screen, voice):
    '''
    The microphone : automatic (the first one), or one of those plugged
    '''
    choices = [['auto', screen.lang.translate('voice-microphone-auto')]] + [list(found) for found in cvoice.microphones()]
    picked = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, choices, navigate=voice.settings['microphone'],
                             width=6 * screen.res_x_16)
    return picked if picked in [value for value, _ in choices] else None


def microphone_name(screen, setting, found):
    '''
    The microphone shown : its name (auto : the first one)
    '''
    if not found:
        return screen.lang.translate('voice-microphone-none')
    if setting == 'auto':
        return found[0][1]
    return dict(found).get(setting) or screen.lang.translate('voice-microphone-lost')


def draw_level(screen, rect, level):
    '''
    The level of the microphone (0 to 100) : a bar, red when the sound is too strong for it
    '''
    colorset = screen.colorset
    radius = rect.height // 2
    pygame.draw.rect(screen.screen, (70, 70, 70), rect, border_radius=radius)
    width = rect.width * max(0, min(100, level)) // 100
    if width > 0:
        color = colorset['menu-ko'] if level >= 99 else colorset['menu-ok']
        pygame.draw.rect(screen.screen, color, (rect.x, rect.y, max(width, rect.height), rect.height), border_radius=radius)


def draw_commands(screen, voice, area):
    '''
    What can be said : the command, then its phrase ; the one just heard lit
    '''
    colorset = screen.colorset
    white = colorset['menu-text-white']
    accent = colorset.get('menu-favorite') or white
    heard = voice.heard
    lit = heard[1] if heard is not None and time.monotonic() - heard[2] < LIT else None
    commands = list(cvoicewords.COMMANDS) + [f'favorite:{slot}' for slot, _ in voice.favorites]
    line = min(area.height // (len(commands) + 2), int(screen.res['y'] * 0.055))
    screen.blit_text(screen.lang.translate('voice-say'), area.x, area.y, area.width, line, accent)
    top = area.y + int(line * 1.4)
    left = int(area.width * 0.4)
    wake = cvoicewords.WAKE[voice.language][0]
    for index, command in enumerate(commands):
        rect = pygame.Rect(area.x, top + index * line, area.width, line)
        if command == lit:
            screen.new_blit_rect2(rect, colorset['menu-ok'], corners='All', border_radius=line // 4)
        size = int(line * 0.95)
        place = rect.y + (line - size) // 2
        screen.blit_text(cvoice.label(screen, command, voice.favorites), rect.x, place, left, size, white, align='Left')
        # (the name called, then the command : a short silence between them)
        phrase = (voice.phrase_of(command) or '-').replace(f'{wake} ', f'{wake}, ', 1)
        screen.blit_text(f'« {phrase} »', rect.x + left, place, rect.width - left, size,
                         white if command == lit else accent, align='Left')


def voice_menu(screen):
    '''
    The screen of the voice
    '''
    voice = cvoice.shared(screen.logs)
    voice.trying = True
    voice.heard = None
    voice.install_error = None
    voice.configure(screen.lang.lang, screen.favorites().numbered())
    try:
        voice_loop(screen, voice)
    finally:
        voice.trying = False
        voice.pending = None


def voice_loop(screen, voice):
    '''
    Until Retour
    '''
    from include import cmenueditor    # pylint: disable=import-outside-toplevel
    tr = screen.lang.translate
    portrait = screen.res['y'] > screen.res['x']
    unit_x, unit_y = screen.res['x'] / 16, screen.res['y'] / 16
    if portrait:
        left = pygame.Rect(int(unit_x), int(2.5 * unit_y), int(14 * unit_x), int(4.8 * unit_y))
        right = pygame.Rect(int(unit_x), int(7.7 * unit_y), int(14 * unit_x), int(6.2 * unit_y))
        line = int(0.6 * unit_y)
    else:
        left = pygame.Rect(int(0.8 * unit_x), int(3.1 * unit_y), int(6.2 * unit_x), int(10.8 * unit_y))
        right = pygame.Rect(int(7.8 * unit_x), int(3.1 * unit_y), int(7.6 * unit_x), int(10.8 * unit_y))
        line = int(0.95 * unit_y)
    selected = 'enabled'
    found, found_at = [], None
    white = screen.colorset['menu-text-white']
    while True:
        if found_at is None or time.monotonic() - found_at > 5:
            found, found_at = cvoice.microphones(), time.monotonic()
        ended(screen, voice)
        if voice.install_error is not None:
            error, voice.install_error = voice.install_error, None
            screen.message([tr('voice-install-error'), tr(f'voice-install-error-{error}')], 4000,
                           screen.colorset['menu-ko'], 'middle', 'big')
        running = voice.installation is not None
        ready = cvoice.installed(voice.language)

        screen.display_background()
        screen.menu_header(tr('voice'), tr('voice-sub'))
        zones = {}
        pos_y = left.y

        def row(height, gap=0.3):
            nonlocal pos_y
            rect = pygame.Rect(left.x, pos_y, left.width, int(height * line))
            pos_y += int((height + gap) * line)
            return rect

        text, tag = state_of(screen, voice)
        rect = row(1.0, 0.4)
        screen.blit_text(text, rect.x, rect.y, rect.width, rect.height, screen.colorset.get(tag) or screen.colorset['menu-ko'])
        if ready:
            rect = row(1.05)
            cmenueditor.value_item(screen, rect, tr('voice-enabled'), tr('yes' if voice.settings['enabled'] else 'no'),
                                   selected == 'enabled')
            zones['enabled'] = tuple(rect)
        elif cvoice.machine() is not None:
            rect = row(1.05)
            size = voice.installation.total if running else cvoice.download_size(voice.language)
            button(screen, rect, tr('voice-install').replace('{size}', str(round(size / 1e6))),
                   selected == 'install' and not running, greyed=running)
            if not running:
                zones['install'] = tuple(rect)
        rect = row(1.05)
        cmenueditor.value_item(screen, rect, tr('voice-microphone'), microphone_name(screen, voice.settings['microphone'], found),
                               selected == 'microphone', ratio=0.6)
        zones['microphone'] = tuple(rect)
        if voice.state == 'ready':
            rect = row(0.35, 0.5)
            draw_level(screen, rect, voice.level)
            if voice.heard is not None:
                rect = row(0.8)
                screen.blit_text(f"{tr('voice-heard')} : {voice.heard[0]}", rect.x, rect.y, rect.width, rect.height, white)
        if pos_y + 2 * line < left.bottom:
            # What to know, under the rest
            height = int((1.2 if portrait else 3.2) * line)
            cmenueditor.paragraph(screen, tr('voice-help').replace('{wake}', cvoicewords.WAKE[voice.language][0]),
                                  pygame.Rect(left.x, left.bottom - height, left.width, height), white)
        draw_commands(screen, voice, right)
        zones['back'] = screen.display_button(selected == 'back', 'back', special='escape')
        if selected not in zones:
            selected = next(iter(zones))
            continue
        screen.update_screen()

        selected, done = ask(screen, zones, selected, 300 if voice.process is not None or running else 1500)
        if done == 'escape' or (done and selected == 'back'):
            return
        if not done:
            continue
        if selected == 'install':
            install(screen, voice)
        elif selected == 'enabled':
            voice.settings['enabled'] = not voice.settings['enabled']
            cvoice.save(voice.settings, screen.logs)
            voice.configure()
        elif selected == 'microphone':
            picked = choose_microphone(screen, voice)
            if picked is not None:
                voice.settings['microphone'] = picked
                cvoice.save(voice.settings, screen.logs)
                voice.configure()
            found_at = None
