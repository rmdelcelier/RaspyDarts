'''
Mes joueurs (Paramètres > Mes joueurs) : the players of the borne in one screen, in place of Joueurs
favoris and Banque de prénoms. Two zones, each in alphabetical order :
- Favoris : the players placed at the start of each game (12 at most) ;
- Disponibles : the others, offered by Ajouter in Choix des joueurs ; then the tile Ajouter un joueur.
The star of a tile makes the player a favorite or not (he goes to the other zone, the cursor with
him), its cross takes him off (everything of his kept, or erased), the tile itself opens his editor
(include/cplayersscreen.py : name, colour, photo, avatar ; its button in the middle merges him into
another player). Many players : the zones scroll (whole rows), arrows on the side for a mouse or a
touch screen.

Everything is written at once (include/cplayersdata.py : raspydarts.cfg and what is kept for each
player) : nothing is lost by leaving with Retour. The robots and the ghosts are not here : players
for a game only (Choix des joueurs).
'''
import math
import os

import pygame

from include import cavatars, cplayersdata, cshapes
from include.cplayersscreen import (PlayersScreen, ENTER_KEYS, ESCAPE_KEYS, MINUS_KEYS, PLUS_KEYS, UP_KEYS, DOWN_KEYS,
                                    LEFT_KEYS, RIGHT_KEYS, EXTRA_KEYS, TARGET_VOLUME_KEYS, TILE_RATIO, IMAGES, BACK,
                                    tile_layout, tile_look)

# The boxes of the screen : the tiles (their place in the screen, 1...), their star and their cross,
# the tile Ajouter un joueur, the arrows to scroll (mouse, touch screen)
STAR = 2000
CROSS = 4000
ADD = 9001
SCROLL_UP, SCROLL_DOWN = 9101, 9102
# The button RaspyHub at the bottom : managed accounts for the players not linked yet
HUB_ALL = 9201
# Tiles in a row
COLUMNS = 7
STAR_GOLD = (255, 196, 32)
STAR_EMPTY = (190, 190, 190)


def star_points(rect, inner=0.45):
    '''
    The points of a star with 5 branches in a square, a branch upwards
    '''
    centre_x, centre_y = rect.centerx, rect.centery + rect.height * 0.05
    outer = rect.width / 2
    points = []
    for number in range(10):
        radius = outer if number % 2 == 0 else outer * inner
        angle = -math.pi / 2 + number * math.pi / 5
        points.append((centre_x + radius * math.cos(angle), centre_y + radius * math.sin(angle)))
    return points


class MyPlayersScreen(PlayersScreen):
    '''
    The screen Mes joueurs (see the module)
    '''
    TAKE_OUT_TEXT = 'myplayers-merge'

    def __init__(self, screen):
        super().__init__(screen)
        self.config = screen.config
        self.logs = screen.logs
        self.players, self.favorites = [], []
        self.waiting = []

    # ------------------------------------------------------------------ the lists
    def reload(self):
        cplayersdata.take_linked(self.config, self.logs)
        self.players, self.favorites = cplayersdata.read(self.config)
        self.avatars.refresh()
        self.waiting = self.not_linked()

    def shown(self):
        '''
        The players in the order of the screen : the favorites, then the others
        '''
        others = [name for name in self.players if cplayersdata.find(self.favorites, name) is None]
        return self.favorites + others

    def is_favorite(self, name):
        return cplayersdata.find(self.favorites, name) is not None

    def not_linked(self):
        '''
        The players of the borne without a RaspyHub account, when the borne is linked (else none :
        no button)
        '''
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        if not craspyhub.linked():
            return []
        return [name for name in self.players if craspyhub.account_of(name) is None]

    # ------------------------------------------------------------------ drawing
    def star_button(self, tile_rect, selected, favorite):
        '''
        The star in the corner facing the cross : filled for a favorite. Its rect
        '''
        remove = tile_layout(tile_rect, tile_look(self.screen.colorset), False)['remove']
        side = remove.width
        rect = pygame.Rect(tile_rect.x + (tile_rect.right - remove.right), remove.y, side, side)
        if selected:
            cshapes.rect(self.screen.screen, self.screen.colorset['menu-border'], rect.inflate(10, 10), 3,
                             border_radius=side // 4)
        points = star_points(rect.inflate(-side // 10, -side // 10))
        if favorite:
            cshapes.polygon(self.screen.screen, STAR_GOLD, points)
            cshapes.polygon(self.screen.screen, (120, 80, 0), points, max(1, side // 18))
        else:
            cshapes.polygon(self.screen.screen, (40, 40, 40), points)
            cshapes.polygon(self.screen.screen, STAR_EMPTY, points, max(2, side // 12))
        return rect

    def scroll_button(self, rect, up, selected=False):
        colorset = self.screen.colorset
        self.screen.new_blit_rect2(rect, colorset['menu-selected'] if selected else colorset['menu-buttons'], corners='All')
        cshapes.rect(self.screen.screen, colorset['menu-border'], rect, 3, border_radius=rect.width // 4)
        size = rect.width // 4
        tip_y = rect.centery - size if up else rect.centery + size
        base_y = rect.centery + size if up else rect.centery - size
        cshapes.polygon(self.screen.screen, self.screen.text_on(colorset['menu-selected'] if selected else colorset['menu-buttons']),
                            [(rect.centerx, tip_y), (rect.centerx - size, base_y), (rect.centerx + size, base_y)])
        return rect

    def area(self):
        screen = self.screen
        return pygame.Rect(int(0.9 * screen.res_x_16), int(2.9 * screen.res_y_16), int(14.2 * screen.res_x_16),
                           int(10.6 * screen.res_y_16))

    def columns(self):
        ''' Tiles in a row : fewer on a screen taller than wide (portrait) '''
        return COLUMNS if self.screen.res_x >= self.screen.res_y else 4

    def rows(self, area):
        '''
        The rows of the screen : ('header', text), ('hint', text), ('tiles', [idents]) ; the size of a
        tile, of a header
        '''
        translate = self.translate
        columns = self.columns()
        gap = max(6, int(area.width * 0.012))
        width = int((area.width - (columns - 1) * gap) / columns)
        # (from the smaller side : as high in portrait as in landscape)
        header = int(0.85 * min(self.screen.res_x, self.screen.res_y) / 16)
        rows = [('header', translate('myplayers-favorites').replace('{n}', str(len(self.favorites)))
                 .replace('{max}', str(cplayersdata.MAX_FAVORITES)))]
        favorites = list(range(1, len(self.favorites) + 1))
        for start in range(0, len(favorites), columns):
            rows.append(('tiles', favorites[start:start + columns]))
        if not favorites:
            rows.append(('hint', translate('myplayers-no-favorite')))
        others = list(range(len(self.favorites) + 1, len(self.players) + 1)) + [ADD]
        rows.append(('header', translate('myplayers-available').replace('{n}', str(len(others) - 1))))
        for start in range(0, len(others), columns):
            rows.append(('tiles', others[start:start + columns]))
        return rows, width, int(width * TILE_RATIO), header, gap

    def draw(self, selected, scroll):
        '''
        The whole screen ; its zones {id : rect}, the rows, the scroll kept in sight of the cursor
        '''
        screen = self.screen
        translate = self.translate
        self.images_shown = {name: self.image_file(name) for name in IMAGES}
        self.draw_background()
        white = screen.text_on_background()
        screen.menu_header(translate('my-players'), translate('myplayers-subtitle'))
        area = self.area()
        rows, width, height, header, gap = self.rows(area)
        heights = [height + gap if kind == 'tiles' else header for kind, _value in rows]
        # The row of the cursor kept in sight (its header too when it is the first row of a zone)
        target = selected - STAR if STAR <= selected < CROSS else selected - CROSS if CROSS <= selected < ADD else selected
        focus = next((number for number, (kind, value) in enumerate(rows) if kind == 'tiles' and target in value), None)
        if focus is not None:
            # (the header of its zone with it when it is the first row of the zone)
            top = focus - 1 if focus > 0 and rows[focus - 1][0] != 'tiles' else focus
            if top > 0 and rows[top - 1][0] == 'header':
                top -= 1
            if focus <= scroll:
                scroll = top
            # (the space under the last row is empty : not counted)
            while sum(heights[scroll:focus + 1]) - gap > area.height + gap and scroll < focus:
                scroll += 1
        scroll = max(0, min(scroll, len(rows) - 1))
        shown = self.shown()
        colours = cplayersdata.colours(self.config)
        zones = {}
        y = area.y
        last = scroll - 1
        clip = screen.screen.get_clip()
        screen.screen.set_clip(area.inflate(gap * 2, gap))
        for number in range(scroll, len(rows)):
            kind, value = rows[number]
            # (its tiles only, not the space under them : two pixels over, the row Disponibles was hidden)
            if y + heights[number] - (gap if kind == 'tiles' else 0) > area.bottom + gap:
                break
            last = number
            if kind in ('header', 'hint'):
                rect = pygame.Rect(area.x, y, area.width, header)
                text_rect = rect.inflate(0, -header // 5)
                if number == 0:
                    # Favoris : the star of the tiles before its title
                    star = pygame.Rect(text_rect.x, text_rect.y, text_rect.height, text_rect.height)
                    points = star_points(star)
                    cshapes.polygon(screen.screen, STAR_GOLD, points)
                    cshapes.polygon(screen.screen, (120, 80, 0), points, 2)
                    text_rect = pygame.Rect(star.right + gap, text_rect.y, text_rect.width - star.width - gap, text_rect.height)
                screen.blit_text2(value, text_rect, color=white,
                                  align='Left' if kind == 'header' else 'Center', margin=False, divider=1.15)
                if kind == 'header':
                    pygame.draw.line(screen.screen, screen.colorset['menu-border'], (area.x, y + header - 3),
                                     (area.right, y + header - 3), 2)
                y += header
                continue
            left = area.x
            for column, ident in enumerate(value):
                rect = pygame.Rect(left + column * (width + gap), y, width, height)
                if ident == ADD:
                    self.draw_tile(rect, selected == ADD, translate('players-add-player'), None, adding='player')
                else:
                    name = shown[ident - 1]
                    # Auto : the colour of the theme (only a fixed colour is shown, see place_in_game)
                    self.draw_tile(rect, selected == ident, name, self.avatars.of(name), colours.get(name),
                                   self.place_in_game(ident))
                    zones[STAR + ident] = self.star_button(rect, selected == STAR + ident, ident <= len(self.favorites))
                    zones[CROSS + ident] = self.remove_button(rect, selected == CROSS + ident)
                zones[ident] = rect
            y += height + gap
        screen.screen.set_clip(clip)
        # Arrows to scroll (a mouse, a touch screen ; the cursor scrolls by itself)
        side = int(0.8 * screen.res_y_16)
        if scroll > 0:
            zones[SCROLL_UP] = self.scroll_button(pygame.Rect(area.right + gap, area.y, side, side), True)
        if last < len(rows) - 1:
            zones[SCROLL_DOWN] = self.scroll_button(pygame.Rect(area.right + gap, area.bottom - side, side, side), False)
        zones[BACK] = self.footer_button('back', 'back', selected == BACK, self.places()['back'])
        if self.waiting:
            zones[HUB_ALL] = pygame.Rect(screen.display_button(selected == HUB_ALL, translate('myplayers-hub-all'),
                                                               special='refresh', rect=self.hub_place(zones[BACK])))
        return zones, rows, scroll

    def hub_place(self, back):
        '''
        The button « Lier les joueurs à mon compte » : beside Retour, on the side where there is
        room, as wide as its text needs (on a screen standing, the place of Mélanger was too small)
        '''
        screen = self.screen
        margin = int(0.9 * screen.res_x_16)
        gap = max(10, screen.res_x_16 // 3)
        width = int(6 * screen.res_x_16) if screen.res_x >= screen.res_y else int(0.55 * screen.res_x)
        if back.centerx > screen.res_x // 2:
            right = back.x - gap
            left = max(margin, right - width)
        else:
            left = back.right + gap
            right = min(screen.res_x - margin, left + width)
        return pygame.Rect(left, back.y, max(back.width, right - left), back.height)

    # ------------------------------------------------------------------ the screen
    def run(self, colors_available=None):
        screen = self.screen
        translate = self.translate
        screen.dmd.send_text(translate('dmd-my-players'))
        self.colors = [(value, tuple(pygame.Color(value))[:3]) for value in colors_available or []
                       if value in pygame.color.THECOLORS]
        # The players added on compte.raspyhub.fr : read again in the background, shown as soon as known
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        # (the state from before the reading : its answer can come during the first drawing)
        self.hub_changes = craspyhub.players_changes()
        craspyhub.refresh_later(craspyhub.game_version(), self.logs)
        self.reload()
        selected = 1 if self.players else ADD
        scroll = 0
        while True:
            zones, rows, scroll = self.draw(selected, scroll)
            screen.update_screen()
            key = self.wait_key(['alpha', 'num', 'fx', 'math', 'arrows'],
                                ['PLAYERBUTTON', 'BACKUPBUTTON', 'GAMEBUTTON', 'EXTRABUTTON', 'escape', 'enter',
                                 'backspace', 'tab', 'TOGGLEFULLSCREEN', 'space', 'single-click'],
                                events=[(screen.wait_event_time, 'EVENT', 'wait')])
            if key is False:
                # A phone sent an image, a player came from RaspyHub : drawn again, the cursor on the same player
                base = next((mark for mark in (CROSS, STAR) if mark <= selected < ADD), 0)
                name = self.shown()[selected - base - 1] if 1 <= selected - base <= len(self.players) else None
                self.reload()
                if name is not None:
                    selected = base + (self.ident_of(name) or 1)
                elif selected == HUB_ALL and not self.waiting:
                    selected = BACK
                continue
            # The star and the cross are in the tile : clicked first
            clicked = screen.is_clicked({ident: rect for ident, rect in zones.items() if ident >= STAR}, key) \
                or screen.is_clicked(zones, key)
            if clicked in (SCROLL_UP, SCROLL_DOWN):
                scroll = max(0, scroll + (1 if clicked == SCROLL_DOWN else -1))
                selected = self.first_visible(rows, scroll, selected, clicked == SCROLL_DOWN)
                continue
            if clicked:
                selected = clicked
                key = 'enter'
            tile = selected - STAR if STAR <= selected < CROSS else selected - CROSS if CROSS <= selected < ADD else selected
            if key in LEFT_KEYS + RIGHT_KEYS:
                order = [box for ident in self.idents(rows) for box in
                         ((ident, STAR + ident, CROSS + ident) if ident != ADD else (ident,))] \
                    + ([HUB_ALL] if HUB_ALL in zones else []) + [BACK]
                if selected in order:
                    selected = order[(order.index(selected) + (1 if key in RIGHT_KEYS else -1)) % len(order)]
                continue
            if key in UP_KEYS + DOWN_KEYS:
                selected = self.vertical(rows, tile, key in DOWN_KEYS)
                continue
            if key in TARGET_VOLUME_KEYS:
                screen.volume_key(key)
                continue
            name = self.shown()[tile - 1] if 1 <= tile <= len(self.players) else None

            if key in ESCAPE_KEYS or (key in ENTER_KEYS and selected == BACK):
                return
            if key in ENTER_KEYS and selected == HUB_ALL:
                self.managed_for_all()
                self.reload()
                selected = HUB_ALL if self.waiting else BACK
                continue
            if key in PLUS_KEYS or (key in ENTER_KEYS and selected == ADD):
                added = self.add_player()
                if added:
                    self.reload()
                    selected = self.ident_of(added)
            elif name is not None and (key in ENTER_KEYS and STAR <= selected < CROSS or key in EXTRA_KEYS + ['space']):
                if not cplayersdata.set_favorite(self.config, name, not self.is_favorite(name)):
                    screen.message([translate('myplayers-full').replace('{max}', str(cplayersdata.MAX_FAVORITES))],
                                   2500, 'menu-ko', 'middle', 'big')
                self.reload()
                # The cursor follows the player (on his star)
                selected = STAR + self.ident_of(name)
            elif name is not None and (key in ENTER_KEYS and CROSS <= selected < ADD or key in MINUS_KEYS):
                if self.ask_remove(name):
                    self.reload()
                    selected = max(1, min(tile, len(self.players))) if self.players else ADD
            elif name is not None and key in ENTER_KEYS:
                shown = self.shown()
                self.edit(shown, tile, cplayersdata.colours(self.config), True)
                self.reload()
                followed = getattr(self, 'followed', None) or name
                self.followed = None
                ident = self.ident_of(followed)
                selected = ident if ident else max(1, min(tile, len(self.players))) if self.players else ADD

    def idents(self, rows):
        return [ident for kind, value in rows if kind == 'tiles' for ident in value]

    def ident_of(self, name):
        '''
        The place of a player in the screen, 0 : gone
        '''
        return next((number for number, other in enumerate(self.shown(), 1) if cplayersdata.same(other, name)), 0)

    def vertical(self, rows, tile, down):
        '''
        Up or down : the tile of the row above or under, in the same column as far as the row goes ;
        under the last row : Retour, above Retour : the last row
        '''
        lines = [value for kind, value in rows if kind == 'tiles']
        if tile == HUB_ALL:
            return lines[-1][0] if not down else HUB_ALL
        if tile == BACK:
            return lines[-1][0] if not down else BACK
        line = next((number for number, value in enumerate(lines) if tile in value), None)
        if line is None:
            return lines[0][0] if lines else BACK
        column = lines[line].index(tile)
        line += 1 if down else -1
        if line >= len(lines):
            return BACK
        if line < 0:
            return tile
        return lines[line][min(column, len(lines[line]) - 1)]

    def first_visible(self, rows, scroll, selected, down):
        '''
        After a scroll with the arrows : the cursor on a tile in sight
        '''
        lines = [value for kind, value in rows[scroll:] if kind == 'tiles']
        if not lines:
            return selected
        current = selected - STAR if STAR <= selected < CROSS else selected - CROSS if CROSS <= selected < ADD else selected
        if any(current in value for value in lines[:2]):
            return selected
        return lines[0][0]

    # ------------------------------------------------------------------ actions
    def add_player(self):
        '''
        A player added (in Disponibles) : one the borne knows by his trophies, or a new name. His
        name, None : given up
        '''
        screen = self.screen
        translate = self.translate
        known = cplayersdata.trophy_players(self.config)
        if known:
            choice = self.pick_list(translate('players-add-player'),
                                    [('', translate('myplayers-new'), None)]
                                    + [(name, name, self.avatars.of(name)) for name in known])
            if choice is None:
                return None
            if choice:
                cplayersdata.add(self.config, choice)
                return choice
        typed = screen.input_value_item('string', '', 1, 12, text='player-name')
        if typed in ('', 'escape', None):
            return None
        typed = typed.strip()
        typed = typed[:1].upper() + typed[1:]
        if not typed:
            return None
        if cplayersdata.find(self.players, typed) is not None:
            screen.message([translate('player-exists')], 2000, 'menu-ko', 'middle', 'big')
            return None
        cplayersdata.add(self.config, typed)
        return typed

    def managed_for_all(self):
        '''
        A RaspyHub account managed by the owner for each player not linked yet (asked first) ; the
        players linked already (managed or with their phone) left as they are
        '''
        from include import caccount, craspyhub    # pylint: disable=import-outside-toplevel
        import queue    # pylint: disable=import-outside-toplevel
        import threading    # pylint: disable=import-outside-toplevel
        screen = self.screen
        translate = self.translate
        names = list(self.waiting)
        if not names:
            return
        if not screen.ask_yes_no(translate('myplayers-hub-all-question').replace('{n}', str(len(names))),
                                 translate('myplayers-hub-all-explanation').replace('{names}', ', '.join(names)),
                                 default_no=True):
            return
        version = screen.config.pyDartsVersion
        results = queue.Queue(maxsize=1)

        def work():
            made, failed = [], None
            for name in names:
                done, error = craspyhub.create_managed(name, version)
                if done:
                    made.append(name)
                else:
                    failed = error
                    # (no owner, RaspyHub not reached : the same for the next ones)
                    if error in ('no_owner', 'unreachable', 'borne_unknown'):
                        break
            return made, failed

        threading.Thread(target=lambda: results.put((work(), None)), daemon=True).start()
        done, _error = caccount.wait_screen(screen, ('raspyhub-player-managing',), results)
        if done is None:
            return
        made, failed = done
        self.logs.info(f"RaspyHub : managed accounts made for {len(made)} player(s) of {len(names)}"
                       + (f" ({failed})" if failed else ''))
        if made:
            craspyhub.send_games_later(version, self.logs)
        texts = []
        if made:
            texts.append(translate('myplayers-hub-all-done').replace('{n}', str(len(made))))
        if failed:
            texts.append(translate('raspyhub-player-managed-no-owner' if failed == 'no_owner'
                                   else 'myplayers-hub-all-failed').replace('{n}', str(len(names) - len(made))))
        screen.message(texts, 3000, screen.colorset['menu-ok' if not failed else 'menu-ko'])

    def ask_remove(self, name):
        '''
        The cross of a player : taken off (everything of his kept), or erased with everything of his
        (asked again). True : done
        '''
        translate = self.translate
        answer = self.pick_list(translate('myplayers-remove-title').replace('{name}', name),
                                [('cancel', translate('cancel'), None),
                                 ('forget', translate('myplayers-forget'), None),
                                 ('erase', translate('myplayers-erase'), None)], 'cancel')
        if answer == 'forget':
            cplayersdata.forget(self.config, self.logs, name)
            return True
        if answer == 'erase' and self.screen.ask_yes_no(translate('myplayers-erase-question').replace('{name}', name),
                                                         translate('myplayers-erase-explanation'), default_no=True):
            cplayersdata.erase(self.config, self.logs, name)
            return True
        return False

    def merge_into(self, name, target):
        '''
        A player merged into another one, once confirmed. True : done
        '''
        translate = self.translate
        if not self.screen.ask_yes_no(translate('myplayers-merge-question').replace('{name}', name).replace('{target}', target),
                                      translate('myplayers-merge-explanation').replace('{name}', name).replace('{target}', target),
                                      default_no=True):
            return False
        cplayersdata.merge(self.config, self.logs, name, target)
        self.followed = target
        return True

    # ------------------------------------------------------------------ the editor of a player
    def take_out(self, players, index, players_color):
        '''
        Fusionner avec... : the player into which he is merged, chosen in a list, then confirmed
        '''
        name = players[index - 1]
        others = [other for other in self.players if not cplayersdata.same(other, name)]
        if not others:
            return False
        target = self.pick_list(self.translate('myplayers-merge-pick').replace('{name}', name),
                                [(other, other, self.avatars.of(other)) for other in others])
        if target is None:
            return False
        return self.merge_into(name, target)

    def place_in_game(self, index):
        '''
        Auto : no colour here (the colour of the theme) ; in the game, the one of his place, given
        when the players are chosen. Only a fixed colour is shown
        '''
        return None

    def typed_name(self, players, index, name):
        '''
        The name typed : the one of another player too (a merge is asked at Valider)
        '''
        typed = self.screen.input_value_item('string', '' if name.startswith(self.translate('Player')) else name, 1, 12,
                                             text='player-name')
        if typed in ('', 'escape', None):
            return None
        typed = typed.strip()
        typed = typed[:1].upper() + typed[1:]
        return typed or None

    def apply(self, players, index, players_color, old, name, level, colour, avatar):
        '''
        Valider : renamed (everything of his with him ; the name of another player : merged into him,
        once confirmed), his colour and his avatar
        '''
        existing = next((other for other in self.players if cplayersdata.same(other, name) and not cplayersdata.same(other, old)), None)
        if existing is not None:
            self.merge_into(old, existing)
            return
        if name != old:
            own_before = cavatars_prefix(old)
            cplayersdata.rename(self.config, self.logs, old, name)
            self.followed = name
            # His photo chosen in the editor : named after him now
            avatar = renamed_own(avatar, own_before, name)
        values = cplayersdata.colours(self.config)
        for key in [key for key in values if cplayersdata.same(key, name)]:
            values.pop(key)
        if colour is not None:
            values[name] = tuple(colour)
        cplayersdata.write_colours(self.config, values)
        self.config.write_file()
        self.avatars.refresh()
        if avatar != self.avatars.chosen_of(name):
            self.avatars.choose(name, avatar)
        # The borne linked to RaspyHub : his image sent to his account if he has one
        from include import craspyhub    # pylint: disable=import-outside-toplevel
        craspyhub.send_games_later(self.screen.config.pyDartsVersion, self.screen.logs)


def cavatars_prefix(name):
    return cavatars.own_prefix(name)


def renamed_own(avatar, old_prefix, new_name):
    '''
    The path of one of his photos once renamed with him (the others : unchanged)
    '''
    if not avatar or not cavatars.is_own(avatar) or os.path.isfile(avatar):
        return avatar
    base = os.path.basename(avatar)
    if not base.startswith(old_prefix):
        return avatar
    candidate = os.path.join(cavatars.own_dir(), cavatars.own_prefix(new_name) + base[len(old_prefix):])
    return candidate if os.path.isfile(candidate) else avatar
