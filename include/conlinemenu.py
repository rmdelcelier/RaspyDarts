"""
Paramètres > Réglages jeux en ligne : what concerns the online games, in one screen (it replaces Serveurs
favoris).

- The account of the borne on the server of the online games : logged in or out, its page on a
  phone (QR code : password, data, deletion).
- « Ma fiche » and « Mes parties » of this account (include/ccard.py), its statistics erased.
- The server, one of the favorite ones, their list changed.
- The webcams and the microphone (include/cmedias.py), the emotes (include/cemotes.py), the statistics of the games.

On the right (under the lines on a portrait screen) : what the line chosen does.
"""

import json
import os
import queue
import ssl
import threading
import urllib.request

import pygame
from include import cshapes

from include import cbganim
from include import caccount
from include import cemotes
from include import craspyhub
from include import cmedias
from include import cmenueditor
from include.cautodartsmenu import button
from include.cexplorer import explore
from include.cgranboardmenu import ask

# The lines which are yes or no : (what is kept in SectionGlobals, its value without it)
SWITCHES = {'stats': 'send_stats', 'emotes-shown': 'online_emotes'}


def switched(screen, name):
    '''
    A line yes or no : its value (yes until it is changed)
    '''
    return str(screen.config.get_value('SectionGlobals', SWITCHES[name], False, None)) != 'False'


def switch(screen, name):
    '''
    A line yes or no changed, kept at once
    '''
    screen.config.config['SectionGlobals'][SWITCHES[name]] = not switched(screen, name)
    screen.config.write_file()


def pseudo(screen):
    return str(screen.config.get_value('SectionGlobals', 'netgamecreator', False) or '')


def change_pseudo(screen):
    '''
    The name under which a game is created online (without an account), kept at once
    '''
    typed = screen.input_value_item('string', pseudo(screen), 1, 12, text='netgamecreator')
    if typed in ('', 'escape', None):
        return
    screen.config.config['SectionGlobals']['netgamecreator'] = typed
    screen.config.write_file()


def forget_chat(screen):
    '''
    The chat of the account or of the server before stopped
    '''
    client = getattr(screen, '_lobby_chat_client', None)
    if client is not None:
        client.stop()
        screen._lobby_chat_client = None
    screen._lobby_ready_online = False


def choose_server(screen):
    '''
    Another server : the favorite ones, or their list changed
    '''
    servers = screen.online_servers()
    choices = [[server, server] for server in servers] + [['edit', screen.lang.translate('online-set-servers-edit')]]
    picked = screen.dropdown(screen.res['x'] * 6 / 16, 3 * screen.res_y_16, choices, navigate=(servers or ['edit'])[0],
                             width=6 * screen.res_x_16)
    if picked == 'edit':
        changed = screen.favorites_servers_menu(str(screen.config.get_value('Favorites', 'servers', False) or ''))
        if changed == 'escape':
            return
    elif picked in servers and picked != servers[0]:
        # (the first of the favorite ones is the server of the online games)
        changed = ','.join([picked] + [server for server in servers if server != picked])
    else:
        return
    screen.config.config.setdefault('Favorites', {})['servers'] = changed
    screen.config.write_file()
    forget_chat(screen)


def change_account(screen, session):
    '''
    Logged in if it was not, else logged out (asked first)
    '''
    if session is None:
        screen.online_session()
    elif screen.wait_validation('online-set-logout-question'):
        caccount.logout(screen)


def erase_statistics(screen, session):
    '''
    The statistics of the account (Ma fiche, Mes parties) erased on the server, asked first : as on its
    page on a phone, kept no more (which erases them), then kept again (the next games)
    '''
    if not screen.wait_validation('online-set-erase-question'):
        return
    results = queue.Queue(maxsize=1)

    def work():
        from include.ccard import fetch    # pylint: disable=import-outside-toplevel
        card = fetch(session, 'fiche')
        if isinstance(card, dict) and not card.get('keep', True):
            # (refused on the page of the account : there is nothing, and it stays refused)
            results.put((True, None))
            return
        try:
            for keep in (False, True):
                request = urllib.request.Request(
                    caccount.BASE + '/joueurs-parties/statistiques', data=json.dumps({'garder': keep}).encode('utf-8'),
                    headers={'Content-Type': 'application/json', 'Origin': caccount.BASE,
                             'Cookie': caccount.COOKIE + '=' + session['token']}, method='POST')
                urllib.request.urlopen(request, timeout=10, context=ssl.create_default_context()).close()
            results.put((True, None))
        except (OSError, ValueError) as error:
            screen.logs.error(f"Online statistics not erased ({error})")
            results.put((False, error))
    threading.Thread(target=work, daemon=True).start()
    done, _error = caccount.wait_screen(screen, ('online-set-erasing',), results)
    if done is not None:
        screen.message([screen.lang.translate('online-set-erased' if done else 'online-games-unavailable')], 2500,
                       screen.colorset['menu-ok' if done else 'menu-ko'])


def choose_emote(screen, names, slot):
    '''
    The emote of an arrow : one of the game, one already added, or any picture (a USB key, ~/.raspydarts...)
    '''
    translate = screen.lang.translate
    extra = [(name, translate(f'emote-{name}'), cemotes.path_of(name, screen.file_class)) for name in cemotes.BUILT_IN]
    try:
        own = sorted(file[:-4] for file in os.listdir(cemotes.own_dir()) if file.endswith('.png'))
    except OSError:
        own = []
    extra += [(name, translate('emote-own').replace('{number}', str(index + 1)), cemotes.path_of(name))
              for index, name in enumerate(own)]
    picked = explore(screen, translate(f'emote-choose-{cemotes.SLOTS[slot]}'), extra=extra, initial=names[slot])
    if not picked:
        return
    if picked not in [choice[0] for choice in extra]:
        try:
            picked = cemotes.add_own(picked)
        except Exception as error:    # pylint: disable=broad-except
            screen.logs.error(f"Emote not added from {picked} ({error})")
            screen.message([translate('emote-unreadable')], 2500, screen.colorset['menu-ko'])
            return
    names[slot] = picked
    screen.config.config['SectionGlobals']['emote_pictures'] = ','.join(names)
    screen.config.write_file()


@cbganim.moving
def emotes_menu(screen):
    '''
    The emotes of the online games : shown or not, the picture of each arrow
    '''
    tr = screen.lang.translate
    unit_x, unit_y = screen.res['x'] / 16, screen.res['y'] / 16
    portrait = screen.res['y'] > screen.res['x']
    side = int(min(screen.res['x'], screen.res['y']) * (0.24 if portrait else 0.22))
    center = (int(8 * unit_x) if portrait else int(5 * unit_x), int((9.4 if portrait else 8.9) * unit_y))
    step_x, step_y = int(side * 1.15), int(side * 0.95)
    places = [(0, -step_y), (-step_x, 0), (step_x, 0), (0, step_y)]
    if portrait:
        line = pygame.Rect(int(unit_x), int(3 * unit_y), int(14 * unit_x), int(0.62 * unit_y))
        panel = pygame.Rect(int(unit_x), int(3.9 * unit_y), int(14 * unit_x), int(1.8 * unit_y))
    else:
        line = pygame.Rect(int(10 * unit_x), int(3.3 * unit_y), int(5.2 * unit_x), int(1.1 * unit_y))
        panel = pygame.Rect(int(10 * unit_x), int(4.9 * unit_y), int(5.2 * unit_x), int(8.4 * unit_y))
    selected = 'shown'
    while True:
        names = cemotes.chosen(screen.config)
        screen.display_background()
        screen.menu_header(tr('online-set-emotes'), tr('online-set-emotes-sub'))
        cmenueditor.value_item(screen, line, tr('online-set-emotes-shown'), tr('yes' if switched(screen, 'emotes-shown') else 'no'),
                               selected == 'shown', ratio=0.3)
        zones = {'shown': tuple(line)}
        for slot, (shift_x, shift_y) in enumerate(places):
            rect = pygame.Rect(0, 0, side, int(side * 0.9))
            rect.center = (center[0] + shift_x, center[1] + shift_y)
            chosen = selected == cemotes.SLOTS[slot]
            screen.new_blit_rect2(rect, screen.colorset['menu-selected' if chosen else 'menu-buttons'], corners='All', border_radius=side // 8)
            picture = cemotes.Emotes.load(cemotes.path_of(names[slot], screen.file_class))
            if picture is not None:
                big = int(side * 0.78)
                screen.blit(pygame.transform.smoothscale(picture, (big, big)), (rect.centerx - big // 2, rect.centery - big // 2))
            zones[cemotes.SLOTS[slot]] = tuple(rect)
        # The arrows, in the middle of the cross
        for way_x, way_y in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            tip, base, wide = side * 0.34, side * 0.16, side * 0.13
            cshapes.polygon(screen.screen, (255, 255, 255), [
                (center[0] + way_x * tip, center[1] + way_y * tip),
                (center[0] + way_x * base + way_y * wide, center[1] + way_y * base + way_x * wide),
                (center[0] + way_x * base - way_y * wide, center[1] + way_y * base - way_x * wide)])
        cshapes.rect(screen.screen, (25, 25, 25), panel, border_radius=int(0.3 * unit_y))
        cmenueditor.paragraph(screen, tr('online-set-emotes-help'), panel.inflate(-int(0.5 * unit_x), -int(0.4 * unit_y)), (255, 255, 255))
        zones['back'] = screen.display_button(selected == 'back', 'back', special='escape')
        screen.update_screen()

        selected, done = ask(screen, zones, selected, 2000)
        if done == 'escape' or (done and selected == 'back'):
            return
        if done and selected == 'shown':
            switch(screen, 'emotes-shown')
        elif done:
            choose_emote(screen, names, cemotes.SLOTS.index(selected))


def places(screen):
    '''
    Where the lines, what the one chosen does, go, and the height wanted for a line
    '''
    portrait = screen.res['y'] > screen.res['x']
    unit_x, unit_y = screen.res['x'] / 16, screen.res['y'] / 16
    if portrait:
        return (pygame.Rect(int(unit_x), int(2.9 * unit_y), int(14 * unit_x), int(5.2 * unit_y)),
                pygame.Rect(int(unit_x), int(8.4 * unit_y), int(14 * unit_x), int(5.2 * unit_y)), int(0.62 * unit_y))
    return (pygame.Rect(int(0.8 * unit_x), int(3.3 * unit_y), int(8.6 * unit_x), int(10 * unit_y)),
            pygame.Rect(int(10 * unit_x), int(3.3 * unit_y), int(5.2 * unit_x), int(10 * unit_y)), int(1.1 * unit_y))


@cbganim.moving
def medias_menu(screen):
    '''
    The webcams and the microphones of the online games : what is given to the others, what is shown and heard
    '''
    tr = screen.lang.translate
    left, right, line = places(screen)
    step = int(1.35 * line)
    # (a borne without webcam, without microphone : not its line)
    names = [name for name in cmedias.CHOICES if screen.medias.available(name)]
    selected = names[0]
    while True:
        screen.display_background()
        screen.menu_header(tr('online-set-webcam'), tr('online-medias-sub'))
        zones = {}
        for index, name in enumerate(names):
            rect = pygame.Rect(left.x, left.y + index * step, left.width, line)
            cmenueditor.value_item(screen, rect, tr(f'online-medias-{name}'), tr('yes' if cmedias.chosen(screen.config, name) else 'no'),
                                   selected == name, ratio=0.35)
            zones[name] = tuple(rect)
        panel = right.copy()
        cshapes.rect(screen.screen, (25, 25, 25), panel, border_radius=line // 4)
        help_text = tr('online-set-webcam-help')
        if selected in cmedias.CHOICES:
            help_text = tr(f'online-medias-{selected}-help') + ('\n\n' + help_text if selected in ('webcam', 'mic') else '')
        cmenueditor.paragraph(screen, help_text, panel.inflate(-line // 2, -line // 2), (255, 255, 255))
        zones['back'] = screen.display_button(selected == 'back', 'back', special='escape')
        screen.update_screen()

        selected, done = ask(screen, zones, selected, 2000)
        if done == 'escape' or (done and selected == 'back'):
            return
        if done:
            cmedias.choose(screen.config, selected, not cmedias.chosen(screen.config, selected))


@cbganim.moving
def online_menu(screen):
    '''
    The screen of the online games, until Retour
    '''
    tr = screen.lang.translate
    portrait = screen.res['y'] > screen.res['x']
    left, right, line_wanted = places(screen)
    selected = 'account'
    while True:
        session = screen.online_known_session()
        servers = screen.online_servers()
        screen.display_background()
        screen.menu_header(tr('online-settings'), tr('online-settings-sub'))
        rows = [('account', tr('online-set-account'), session['user']['username'] if session else tr('online-set-none')),
                ('login', tr('online-set-logout' if session else 'online-identify'), None)]
        if session:
            rows += [('games', tr('online-games-title'), None), ('erase', tr('online-set-erase'), None)]
        rows += [('pseudo', tr('netgamecreator'), pseudo(screen)),
                 ('server', tr('online-set-server'), servers[0] if servers else tr('online-set-none')),
                 ('webcam', tr('online-set-webcam'), None),
                 ('emotes', tr('online-set-emotes'), None),
                 ('stats', tr('online-set-stats'), tr('yes' if switched(screen, 'stats') else 'no'))]
        # The borne linked to RaspyHub (the accounts of the players, include/craspyhub.py)
        hub = craspyhub.load()
        rows.append(('raspyhub', tr('online-set-raspyhub'), hub.get('name') or craspyhub.shown_id(hub.get('id'))
                     if hub else tr('raspyhub-not-linked')))
        if hub:
            rows.append(('raspyhub-unlink', tr('online-set-raspyhub-unlink'), None))
        # (the lines which fit in the height, with a space between them)
        step = min(int(1.35 * line_wanted), left.height // len(rows))
        line = min(line_wanted, int(step * 0.84))
        zones = {}
        for index, (name, label, value) in enumerate(rows):
            rect = pygame.Rect(left.x, left.y + index * step, left.width, line)
            if value is None:
                button(screen, rect, label, selected == name)
            else:
                cmenueditor.value_item(screen, rect, label, value, selected == name, ratio=0.45)
            zones[name] = tuple(rect)

        # What the line chosen does ; the account : its page on a phone too
        panel = right.copy()
        cshapes.rect(screen.screen, (25, 25, 25), panel, border_radius=line // 4)
        inside = panel.inflate(-line // 2, -line // 2)
        about = {'login': 'account', 'back': 'account'}.get(selected, selected)
        if about == 'account':
            side = int(min(inside.height * (0.85 if portrait else 0.5), inside.width * (0.42 if portrait else 0.8)))
            code = screen.online_qrcode(caccount.BASE + '/joueurs', side)
            if portrait:
                screen.blit(code, (inside.x, inside.centery - side // 2))
                inside = pygame.Rect(inside.x + side + line // 2, inside.y, inside.width - side - line // 2, inside.height)
            else:
                screen.blit(code, (inside.centerx - side // 2, inside.y))
                inside = pygame.Rect(inside.x, inside.y + side + line // 3, inside.width, inside.height - side - line // 3)
        cmenueditor.paragraph(screen, tr(f'online-set-{about}-help'), inside, (255, 255, 255))
        zones['back'] = screen.display_button(selected == 'back', 'back', special='escape')
        if selected not in zones:
            selected = 'account'
            continue
        screen.update_screen()

        selected, done = ask(screen, zones, selected, 2000)
        if done == 'escape' or (done and selected == 'back'):
            return
        if not done:
            continue
        if selected in ('account', 'login'):
            change_account(screen, session)
        elif selected == 'games':
            from include.ccard import Card    # pylint: disable=import-outside-toplevel
            Card(screen, session).run()
        elif selected == 'erase':
            erase_statistics(screen, session)
        elif selected == 'webcam':
            medias_menu(screen)
        elif selected == 'emotes':
            emotes_menu(screen)
        elif selected == 'pseudo':
            change_pseudo(screen)
        elif selected == 'server':
            choose_server(screen)
        elif selected == 'raspyhub':
            if craspyhub.linked():
                craspyhub.borne_screen(screen)
            else:
                craspyhub.link_screen(screen)
        elif selected == 'raspyhub-unlink':
            craspyhub.unlink_screen(screen)
            selected = 'raspyhub'
        elif selected in SWITCHES:
            switch(screen, selected)
