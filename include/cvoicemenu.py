"""
Paramètres > Commande vocale : the game listens to a microphone (include/cvoice.py).

- On the left : its state, the listening on or off, the microphone with its level, its
  installation if needed, the last words heard.
- The name called first : chosen by saying it (heard, shown, validated or said again) or by typing
  it (its words looked for in those the model knows).
- On the right : all that can be said, in the language of the game, the numbered favorites
  included. What is said here is shown (its line lit), and not done : the place to try.

Drawn as the other screens (Autodarts, GranBoard...) : the colours of the theme, their lines and
their buttons.
"""

import time

import pygame

from include import cbganim
from include import cvoice
from include import cvoicewords
from include.cactivity import draw_wave
from include.cautodartsmenu import button
from include.cgranboardmenu import Column, ask

# A command heard stays lit this long (s)
LIT = 3
# The words typed not checked in this time (s) : given up (the model is loaded first)
CHECK_TIME = 40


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
    wake = voice.wakes()[0]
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


def wake_menu(screen, voice):
    '''
    The name called first chosen. The program of the listening runs meanwhile, even if the game
    does not listen
    '''
    voice.learn(True)
    try:
        wake = wake_loop(screen, voice)
        if wake is not None:
            voice.settings['wakes'].pop(voice.language, None)
            if wake not in cvoicewords.WAKE[voice.language]:
                voice.settings['wakes'][voice.language] = wake
            cvoice.save(voice.settings, screen.logs)
            screen.logs.info(f"Voice : called by « {voice.wakes()[0]} »")
    finally:
        screen.idle_hook = None
        voice.learn(False)
    if wake is not None:
        screen.message([screen.lang.translate('voice-wake-saved').replace('{wake}', voice.wakes()[0])], 2500,
                       screen.colorset['menu-ok'], 'middle', 'big')


def wave_drawing(screen, voice, rect):
    '''
    The voice drawn in this zone at the turns of the reading of the inputs (Screen.idle_hook)
    '''
    last = 0

    def draw():
        nonlocal last
        now = time.monotonic()
        if now - last < 0.08:
            return
        last = now
        pygame.draw.rect(screen.screen, (25, 25, 25), rect)
        draw_wave(screen.screen, rect, voice.levels(24), screen.colorset['menu-selected'])
        screen.update_screen(rect)

    return draw


def draw_wake(screen, voice, panel, line, proposal):
    '''
    The panel of the screen of the name called first. proposal : (its step, the word, why it is
    refused). The zone of the voice, None : it is not drawn
    '''
    from include import cmenueditor    # pylint: disable=import-outside-toplevel
    tr = screen.lang.translate
    step, word, refused = proposal
    white = (255, 255, 255)
    radius = line // 4
    frame = screen.colorset['menu-selected']
    if step == 'found':
        frame = screen.colorset['menu-ko' if refused else 'menu-ok']
    pygame.draw.rect(screen.screen, (25, 25, 25), panel, border_radius=radius)
    pygame.draw.rect(screen.screen, frame, panel, 3, border_radius=radius)
    inside = panel.inflate(-2 * radius, -2 * radius)
    above = pygame.Rect(inside.x, inside.y, inside.width, inside.height - line)
    under = pygame.Rect(inside.x, above.bottom, inside.width, line)
    if step == 'speak':
        if voice.state != 'ready' or not voice.free:
            screen.blit_text(tr('voice-state-' + ('loading' if voice.state == 'ready' else voice.state)), *under, white)
            return None
        screen.blit_text((voice.dictated[0] if voice.dictated else '') or tr('voice-wake-speak'), *under, white)
        return above
    if step == 'found':
        screen.blit_text(f'« {word} »', *above, white)
        screen.blit_text(tr(f'voice-wake-{refused}' if refused else 'voice-wake-found'), *under, white)
    elif step == 'check':
        screen.blit_text(tr('voice-wake-checking'), *under, white)
    else:
        cmenueditor.paragraph(screen, tr('voice-wake-help'), inside, white)
    return None


def wake_loop(screen, voice):
    '''
    The name chosen, None : given up
    '''
    tr = screen.lang.translate
    standard = cvoicewords.WAKE[voice.language][0]
    # choice ; speak : it is being said ; check : typed, its words looked for ; found : shown, to
    # validate or to choose again
    step, selected = 'choice', 'say'
    word, refused, asked = '', None, 0
    while True:
        # (before anything is drawn : what changes meanwhile is seen at the next turn)
        shown = (voice.dictated, voice.state, voice.free, voice.checked)
        answer = None
        if step == 'speak' and voice.dictated is not None and voice.dictated[1]:
            text = voice.dictated[0].replace('[unk]', ' ').replace('<unk>', ' ')
            voice.dictated = None
            if text.strip():
                answer = cvoicewords.wake_words(text, voice.language)
        elif step == 'check' and voice.checked is not None:
            words = [spelled or typed for spelled, typed in zip(voice.checked, word.split())]
            answer = (words, 'unknown') if None in voice.checked else cvoicewords.wake_words(' '.join(words), voice.language)
        elif step == 'check' and (time.monotonic() - asked > CHECK_TIME or voice.state == 'error'):
            screen.message([tr('voice-state-error')], 2500, screen.colorset['menu-ko'], 'middle', 'big')
            step, selected = 'choice', 'type'
        if answer is not None:
            step, word, refused = 'found', ' '.join(answer[0]), answer[1]
            selected = 'again' if refused else 'valid'

        screen.display_background()
        screen.menu_header(tr('voice-wake'), tr('voice-wake-sub'))
        column = Column(screen, 8.6)
        column.text(f"{tr('voice-wake')} : {voice.wakes()[0]}", screen.colorset['menu-text-white'])
        waved = draw_wake(screen, voice, column.rect(3.0, 0.3), column.line, (step, word, refused))
        commands = {'choice': ['say', 'type'], 'found': ['again', 'type'] if refused else ['valid', 'again', 'type']}.get(step, [])
        if step == 'choice' and voice.language in voice.settings['wakes']:
            commands.append('standard')
        zones = {}
        for name in commands:
            rect = column.rect(1.05)
            button(screen, rect, tr(f'voice-wake-{name}').replace('{wake}', standard), selected == name)
            zones[name] = tuple(rect)
        zones['back'] = screen.display_button(selected == 'back' or not commands, 'back', special='escape')
        if selected not in zones:
            selected = next(iter(zones))
        screen.update_screen()

        screen.idle_hook = wave_drawing(screen, voice, waved) if waved is not None else None
        while True:
            chosen, done = ask(screen, zones, selected, 150)
            if done or chosen != selected or shown != (voice.dictated, voice.state, voice.free, voice.checked) \
                    or (step == 'check' and time.monotonic() - asked > CHECK_TIME):
                break
        screen.idle_hook = None
        selected = chosen
        if done == 'escape' or (done and selected == 'back'):
            if step == 'choice':
                return None
            step, selected = 'choice', 'say'
        elif not done:
            continue
        elif selected in ('say', 'again'):
            voice.dictate()
            step = 'speak'
        elif selected == 'valid':
            return word
        elif selected == 'standard':
            return standard
        elif selected == 'type':
            typed = screen.input_value_item('string', '', 1, 40, text='voice-wake')
            if typed in (None, False, 'escape') or not str(typed).strip():
                continue
            words, refused = cvoicewords.wake_words(typed, voice.language)
            word, step, asked = ' '.join(words), 'found' if refused else 'check', time.monotonic()
            selected = 'type'
            if not refused:
                voice.check(words)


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


@cbganim.moving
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
        if ready:
            rect = row(1.05)
            cmenueditor.value_item(screen, rect, tr('voice-wake'), voice.wakes()[0], selected == 'wake', ratio=0.6)
            zones['wake'] = tuple(rect)
        if voice.state == 'ready':
            rect = row(0.35, 0.5)
            draw_level(screen, rect, voice.level)
            if voice.heard is not None:
                rect = row(0.8)
                screen.blit_text(f"{tr('voice-heard')} : {voice.heard[0]}", rect.x, rect.y, rect.width, rect.height, white)
        if pos_y + 2 * line < left.bottom:
            # What to know, under the rest
            height = int((1.2 if portrait else 3.2) * line)
            cmenueditor.paragraph(screen, tr('voice-help').replace('{wake}', voice.wakes()[0]),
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
        elif selected == 'wake':
            wake_menu(screen, voice)
        elif selected == 'microphone':
            picked = choose_microphone(screen, voice)
            if picked is not None:
                voice.settings['microphone'] = picked
                cvoice.save(voice.settings, screen.logs)
                voice.configure()
            found_at = None
