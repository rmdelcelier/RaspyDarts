'''
The emotes of an online game : four pictures sent to the players of the other bornes with the
arrows (the keyboard, the buttons up, left, right and down, a gamepad), or touched in the small pad
shown at the bottom right of the screen. In the corners of the pad : the webcam, the microphone and the
voices of the others cut or not (include/cmedias.py), and the messages ready to be sent (a number : each
borne writes it in its language), with F1 to F6 on a keyboard. The picture itself is sent (the server of the online games
gives it to the bornes of the same room, and keeps nothing) : any picture can be chosen.

The pad and the emotes are laid over what is sent to the screen (Screen.update_screen), as the
activity indicator (include/cactivity.py) : the screens of the games keep no trace of them.

Chosen in Réglages jeux en ligne (include/conlinemenu.py) : online_emotes (shown and received, or not)
and emote_pictures (up, left, right, down) of SectionGlobals ; the ones of the game are in
images/emotes (a theme can have its own, of the same names, in its folder images/emotes, and its pictures of
the pad in images/online), the ones of the players in ~/.raspydarts/emotes.
'''
import base64
import hashlib
import io
import os
import threading
import time

import pygame
from include import cshapes

from include import cmedias
from include import cpaths

GAME_DIR = os.path.join(cpaths.ROOT_DIR, 'images', 'emotes')
OWN_DIR_NAME = 'emotes'
SLOTS = ('up', 'left', 'right', 'down')
DEFAULT = ('woman_joy', 'man_tease', 'woman_surprise', 'man_anger')
BUILT_IN = ('woman_joy', 'woman_tease', 'woman_surprise', 'woman_anger', 'man_joy', 'man_tease', 'man_surprise', 'man_anger')
# The inputs which send one of them (not the segments of the target, which are arrows in the menus)
KEYS = {'up': 0, 'BTN_UP': 0, 'left': 1, 'BTN_LEFT': 1, 'right': 2, 'BTN_RIGHT': 2, 'down': 3, 'BTN_DOWN': 3}
# A picture as it is sent : its side (pixels), its size at most (bytes, what the server takes)
SIDE = 128
MOST_BYTES = 16000
# Two arrows pressed together (seconds between them at most) : the button of the corner between them ; an
# arrow alone is done after this time ; the arrows ignored after the two
TOGETHER = 0.25
AFTER = 0.6
BETWEEN = {frozenset((0, 1)): 'webcam', frozenset((0, 2)): 'mic', frozenset((1, 3)): 'voices', frozenset((2, 3)): 'phrases'}
# The time between two (the server forgets the ones sent within 0.6 s)
PAUSE = 0.8
# An emote on the screen (seconds) : it comes, floats up, fades out
SHOWN = 4.2
COMES, GOES = 0.28, 0.5
FRAME = 0.05
# Those shown together at most (the oldest go : a Pi 3)
MOST = 6
# Its size : in the pad (part of the pad), on the player who plays (part of the smallest side of the
# screen, at most) ; its height with the name under it
SMALL = 0.5
LARGE = 0.22
LABELLED = 1.22
# The pad : its side (part of the smallest side of the screen), how much is seen through it
PAD = 0.22
PAD_ALPHA = 190
# The messages ready to be sent : phrase-1 to phrase-6 of the translations, the keys F1 to F6
PHRASES = 6
# Their list closed by itself (seconds)
LIST_TIME = 10
# The buttons in the corners of the pad : their place (0 left or top, 1 right or bottom), their size (part
# of the pad), their key
CORNER = 0.27
CORNERS = {'webcam': (0, 0), 'mic': (1, 0), 'voices': (0, 1), 'phrases': (1, 1)}
CORNER_KEYS = {'F7': 'webcam', 'F8': 'mic', 'F9': 'voices'}
WAITING_ALPHA = 70


def own_dir():
    return os.path.join(cpaths.user_dir(), OWN_DIR_NAME)


def path_of(name, files=None):
    '''
    The file of an emote (of the theme, of the game or of the players), None if it is gone
    files : screen.file_class, which knows the theme
    '''
    theme = [os.path.join(files.theme_dir, 'images', 'emotes')] if files is not None else []
    for folder in (*theme, GAME_DIR, own_dir()):
        path = os.path.join(folder, f'{os.path.basename(str(name))}.png')
        if os.path.isfile(path):
            return path
    return None


def chosen(config):
    '''
    The four emotes chosen (up, left, right, down) ; one which is gone : the one of the game
    '''
    names = [name.strip() for name in str(config.get_value('SectionGlobals', 'emote_pictures', False, None) or '').split(',')]
    names += [''] * len(SLOTS)
    return [name if name and path_of(name) else default for name, default in zip(names, DEFAULT)]


def wanted(config):
    return str(config.get_value('SectionGlobals', 'online_emotes', False, None)) != 'False'


def squared(picture):
    '''
    A picture (PIL) in a square SIDE x SIDE, whole, what is empty around it cut
    '''
    from PIL import Image    # pylint: disable=import-outside-toplevel
    picture = picture.convert('RGBA')
    box = picture.getchannel('A').getbbox()
    if box:
        picture = picture.crop(box)
    picture.thumbnail((SIDE, SIDE), Image.LANCZOS)
    square = Image.new('RGBA', (SIDE, SIDE), (0, 0, 0, 0))
    square.paste(picture, ((SIDE - picture.width) // 2, (SIDE - picture.height) // 2))
    return square


def add_own(path):
    '''
    A picture of the player kept as an emote : its name (the same picture twice : the same name)
    '''
    from PIL import Image, ImageOps    # pylint: disable=import-outside-toplevel
    with Image.open(path) as picture:
        picture = squared(ImageOps.exif_transpose(picture))
    data = io.BytesIO()
    picture.save(data, 'PNG', optimize=True)
    name = hashlib.md5(data.getvalue()).hexdigest()[:12]
    os.makedirs(own_dir(), exist_ok=True)
    target = os.path.join(own_dir(), f'{name}.png')
    with open(f'{target}.tmp', 'wb') as file:
        file.write(data.getvalue())
    os.replace(f'{target}.tmp', target)
    return name


def light(path):
    '''
    An emote as it is sent : a PNG of MOST_BYTES at most (fewer colours, else smaller)
    '''
    from PIL import Image    # pylint: disable=import-outside-toplevel
    with Image.open(path) as picture:
        picture = picture.convert('RGBA')
        picture.thumbnail((SIDE, SIDE), Image.LANCZOS)
        for side, colours in ((SIDE, 256), (SIDE, 128), (SIDE, 64), (96, 64), (64, 64)):
            small = picture if side == SIDE else picture.resize((side, side), Image.LANCZOS)
            data = io.BytesIO()
            small.quantize(colours, method=Image.FASTOCTREE).save(data, 'PNG', optimize=True)
            if len(data.getvalue()) <= MOST_BYTES:
                return data.getvalue()
    raise ValueError(f'{path} : too big')


class Emotes:
    '''
    The emotes of the online game being played on this borne
    '''
    def __init__(self, screen):
        self.owner = screen
        self.playing = False
        # The emotes are shown and received (else : the buttons of the corners only)
        self.shown = True
        self.names = list(DEFAULT)
        # The list of the messages open (over the pad)
        self.listed = False
        self.drawn_state = None
        # The message chosen in the list by the arrows, the arrow just pressed (number, time), the last time of
        # two arrows together
        self.row = 1
        self.arrow = None
        self.both = 0.0
        self.heard = (-10.0, False)
        # The webcams of the display « Classique » shown
        self.windows = []
        self.payloads = {}
        self.sent = 0.0
        self.waiting = False
        # A screen of the game is waiting for the darts (not the question to leave, nor the winner) : the
        # pad is shown, the arrows send the emotes
        self.reading = False
        # The pad is on the screen
        self.pad_drawn, self.pad_place = False, pygame.Rect(0, 0, 0, 0)
        self.shows = []
        self.shown_rects = []
        # The emotes move at the turns of tick only (the parts of the screen sent between them keep them in place)
        self.clock = 0.0
        self.count = 0
        self.under = []
        self.pads = {}
        self.last = 0.0

    # ------------------------------------------------------------------ the game
    def play(self, playing):
        '''
        An online game starts, or is over (or there was none)
        '''
        playing = bool(playing)
        self.shown = wanted(self.owner.config)
        self.listed = False
        if playing and not self.playing:
            self.names = chosen(self.owner.config)
            self.pads = {}
            self.payloads = {}
            client = self.client()
            if client is not None:
                client.emotes.clear()
            threading.Thread(target=self.prepare, args=(list(self.names),), daemon=True, name='emotes').start()
        if not playing:
            self.shows = []
        self.playing = playing
        self.reading = False

    def prepare(self, names):
        ''' The pictures made ready to be sent, in the background '''
        for slot, name in enumerate(names):
            try:
                self.payloads[slot] = base64.b64encode(light(path_of(name, self.owner.file_class))).decode('ascii')
            except Exception as error:    # pylint: disable=broad-except
                self.owner.logs.error(f"Emote {name} : not ready to be sent ({error})")

    def client(self):
        return getattr(self.owner, '_lobby_chat_client', None)

    def with_pad(self):
        return self.playing and self.reading and bool(self.shown or self.buttons())

    def buttons(self):
        '''
        The buttons of the corners of the pad : name -> its look (on, off, 'loud' : heard now)
        '''
        found = self.media_buttons()
        if self.shown and self.client() is not None:
            found['phrases'] = True
        return found

    def microphone(self):
        ''' This borne has a microphone (looked at every 5 seconds) '''
        now = time.monotonic()
        if now - self.heard[0] > 5:
            self.heard = (now, self.owner.medias.available('mic'))
        return self.heard[1]

    def media_buttons(self):
        ''' Those of the webcam, the microphone and the voices : while other bornes are there '''
        medias = self.owner.medias
        found = {}
        if medias.connected and medias.others:
            if medias.filming():
                found['webcam'] = medias.wanted('webcam')
            if self.microphone():
                found['mic'] = medias.wanted('mic') and ('loud' if time.monotonic() - medias.loud < 0.5 else True)
            found['voices'] = medias.wanted('voices')
        return found

    # ------------------------------------------------------------------ the inputs
    def take(self, key, arrows=True):
        '''
        An input of the game read : True if it was for the emotes (sent, or too soon after the last
        one). arrows False : the arrows are for the screen shown
        '''
        if not self.with_pad():
            return False
        slot = None
        if arrows and isinstance(key, str) and key in KEYS:
            self.press(KEYS[key])
            return True
        if isinstance(key, tuple):
            listed, self.listed = self.listed, False
            number = self.phrase_at(key) if listed else None
            slot = self.touched(key)
            if number is not None:
                self.say(number)
                return True
            if listed:
                # (elsewhere : the list closed, nothing else)
                return True
        elif isinstance(key, str) and key[:1] == 'F' and key[1:].isdigit():
            slot = CORNER_KEYS.get(key)
            if slot not in self.buttons():
                slot = None
                if self.shown and int(key[1:]) in range(1, PHRASES + 1):
                    self.say(int(key[1:]))
            if slot is None:
                # (never a dart of the game)
                return True
        if slot is None:
            return False
        if slot in CORNERS:
            self.corner_done(slot)
        else:
            self.send(slot)
        return True

    def corner_done(self, name):
        ''' A button of the corners '''
        if name == 'phrases':
            self.listed = time.monotonic()
            self.row = 1
        else:
            self.owner.medias.toggle(name)

    def press(self, slot):
        '''
        An arrow (a button of the borne) : its emote, unless the one beside it comes with it, the button of the
        corner between them then. The list of the messages open : up and down choose, right sends, left closes
        '''
        now = time.monotonic()
        if now - self.both < AFTER:
            return
        if self.listed:
            self.listed = now
            if slot in (0, 3):
                self.row = (self.row - 1 + (1 if slot == 3 else -1)) % PHRASES + 1
            else:
                self.listed = False
                if slot == 2:
                    self.say(self.row)
            return
        if self.arrow is not None and self.arrow[0] != slot and self.together({slot, self.arrow[0]}, now):
            return
        if self.arrow is None:
            self.arrow = (slot, now)

    def together(self, slots, now):
        ''' Two arrows pressed : the button between them done, True '''
        name = BETWEEN.get(frozenset(slots))
        if name not in self.buttons():
            return False
        self.arrow, self.both = None, now
        self.corner_done(name)
        return True

    def arrows_now(self):
        ''' The arrows : those held together, the one waiting for another one '''
        now = time.monotonic()
        held = {KEYS[name] for name in self.owner.rpi.arrows_held()}
        if now - self.both < AFTER:
            if held:
                self.both = now
            self.arrow = None
        elif len(held) == 2 and not self.listed and self.together(held, now):
            pass
        elif self.arrow is not None and now - self.arrow[1] >= TOGETHER:
            slot, self.arrow = self.arrow[0], None
            if self.shown and self.with_pad():
                self.send(slot)

    def say(self, number):
        ''' A message ready sent '''
        now = time.monotonic()
        client = self.client()
        if now - self.sent < PAUSE or client is None or not client.command({'type': 'phrase', 'number': number}):
            return
        self.sent = now
        self.show(self.bubble(number), client.name.replace(' (borne)', ''), sent=True)

    def bubble(self, number):
        ''' A message in its bubble '''
        text = self.owner.lang.translate(f'phrase-{number}')
        picture = self.owner.get_font(60).render(text, True, (24, 24, 28))
        high = picture.get_height()
        surface = pygame.Surface((picture.get_width() + high, int(high * 1.45)), pygame.SRCALPHA)
        body = pygame.Rect(0, 0, surface.get_width(), int(high * 1.15))
        cshapes.rect(surface, (255, 255, 255, 245), body, border_radius=body.height // 2, fresh=True)
        pygame.draw.polygon(surface, (255, 255, 255, 245), [(high, body.bottom - 2), (high * 2, body.bottom - 2), (int(high * 1.1), surface.get_height())])
        surface.blit(picture, (high // 2, (body.height - high) // 2))
        return surface

    def send(self, slot):
        now = time.monotonic()
        payload = self.payloads.get(slot)
        client = self.client()
        if now - self.sent < PAUSE or payload is None or client is None:
            return
        if not client.command({'type': 'emoticon', 'slot': slot + 1, 'mime': 'image/png', 'image': payload}):
            return
        self.sent = now
        picture = self.load(path_of(self.names[slot], self.owner.file_class))
        if picture is not None:
            self.show(picture, client.name.replace(' (borne)', ''), sent=True)

    def receive(self):
        ''' The emotes of the other bornes, given by the thread of the chat '''
        client = self.client()
        while client is not None and client.emotes:
            event = client.emotes.popleft()
            if not self.shown:
                continue
            try:
                if event.get('type') == 'phrase':
                    number = int(event.get('number') or 0)
                    if 1 <= number <= PHRASES:
                        self.show(self.bubble(number), self.sender(event))
                    continue
                picture = pygame.image.load(io.BytesIO(base64.b64decode(event['image'])), 'emote.png').convert_alpha()
            except Exception as error:    # pylint: disable=broad-except
                self.owner.logs.warning(f"Emote received not read ({error})")
                continue
            self.show(picture, self.sender(event))

    @staticmethod
    def sender(event):
        ''' « 003 · Anna (borne) » : the name the server gives to a borne '''
        return str(event.get('name') or '').split('·')[-1].replace('(borne)', '').strip()

    # ------------------------------------------------------------------ what is shown
    @staticmethod
    def load(path):
        try:
            return pygame.image.load(path).convert_alpha()
        except (pygame.error, OSError, TypeError):
            return None

    def show(self, picture, name, sent=False):
        '''
        An emote on the screen : the one sent, or one received ; it floats in front of those already there
        '''
        zone, side = self.zone(name, sent)
        labelled = not sent
        now = time.monotonic()
        # (a message : wide, as much as the place allows)
        wide = picture.get_width() > picture.get_height() * 1.5
        size = (side, side)
        if wide:
            part = min(zone.width * (1 if sent else 0.92) / picture.get_width(), side * (0.5 if sent else 0.42) / picture.get_height())
            size = (max(1, int(picture.get_width() * part)), max(1, int(picture.get_height() * part)))
            side = size[1]
        # (side by side when there is room : left, right, middle)
        self.count = sum(1 for item in self.shows if item['zone'] == zone) and self.count + 1
        free = max(0, zone.width - side) // 2
        lane = 0 if wide else int(min(free, side * 0.55) * (0, -1, 1)[self.count % 3])
        self.shows.append({'name': name, 'sent': sent, 'zone': zone, 'side': side, 'lane': lane, 'start': now,
                           'picture': pygame.transform.smoothscale(picture, size), 'size': size, 'ready': {}, 'labelled': labelled})
        self.shows = self.shows[-MOST:]
        self.last = 0.0

    def zone(self, name, sent):
        '''
        Where an emote floats, and its size. On the player who plays (display « Moderne ») : those received by
        the borne which plays, and his own on the others ; at the bottom right, over the pad : the one sent,
        and those the others send to the player who plays
        '''
        width, height = self.owner.screen.get_size()
        pad = self.pad_rect()
        board = getattr(self.owner, 'modern_shown', None)
        playing = board.playing_name() if board is not None else None
        if not sent and playing is None:
            # (no board : left of the pad)
            side = int(min(width, height) * 0.16)
            return pygame.Rect(pad.x - side * 3 // 2, height - side * 3, side * 5 // 4, side * 3), side
        if not sent and (playing == name or playing not in (self.owner.remote_players or ())):
            zone = board.emote_zone().clip(pygame.Rect(0, 0, width, height))
            return zone, int(min(zone.height * 0.8 / LABELLED, zone.width * 0.9, min(width, height) * LARGE))
        side = int(pad.width * SMALL)
        return pygame.Rect(pad.x, pad.y - side // 4, pad.width, pad.height + side // 4), side

    def pad_rect(self):
        width, height = self.owner.screen.get_size()
        side = int(min(width, height) * PAD)
        margin = side // 16
        board = getattr(self.owner, 'modern_shown', None)
        if board is None and self.owner.classic_table and width > height:
            # (the table fills the bottom of the screen : at the left of the name of the game)
            return pygame.Rect(width * 16 // 100, height * 34 // 100 - side, side, side)
        row = board.others_end() if board is not None else None
        if row is not None and width - row.right >= side + 2 * margin and row.centery + side // 2 < height:
            # (room beside the cards of the others)
            return pygame.Rect(width - side - margin, min(row.centery - side // 2, height - side - margin), side, side)
        return pygame.Rect(width - side - margin, height - side - margin, side, side)

    @staticmethod
    def cells(side):
        ''' The places of the four emotes in the pad '''
        cell = int(side * 0.36)
        middle, end = (side - cell) // 2, side - cell
        return [pygame.Rect(x, y, cell, cell) for x, y in ((middle, 0), (0, middle), (end, middle), (middle, end))]

    @staticmethod
    def corner(side, name):
        ''' The place of a button of the corners in the pad '''
        small = int(side * CORNER)
        return pygame.Rect(CORNERS[name][0] * (side - small), CORNERS[name][1] * (side - small), small, small)

    def touched(self, place):
        ''' The emote (its number) or the button (its name) of the pad at this place (a click, a touch) '''
        pad = self.pad_rect()
        for name in self.buttons():
            if self.corner(pad.width, name).move(pad.topleft).collidepoint(place[0], place[1]):
                return name
        for slot, cell in enumerate(self.cells(pad.width) if self.shown else ()):
            if cell.move(pad.topleft).collidepoint(place[0], place[1]):
                return slot
        return None

    # ------------------------------------------------------------------ the list of the messages
    def list_rect(self):
        ''' Over the pad, against the right of the screen '''
        width, height = self.owner.screen.get_size()
        pad = self.pad_rect()
        line = int(pad.width * 0.24)
        high, wide = line * PHRASES, min(width - 8, int(pad.width * 1.5))
        return pygame.Rect(min(pad.right, width) - wide, max(4, min(pad.y, height - high) - high - 6 if pad.y > high else pad.bottom - high), wide, high)

    def phrase_at(self, place):
        box = self.list_rect()
        return (place[1] - box.y) * PHRASES // box.height + 1 if box.collidepoint(place[0], place[1]) else None

    def phrases(self, size):
        ''' The messages, one a line, the one chosen by the arrows filled '''
        key = ('phrases', size, self.row)
        if key not in self.pads:
            surface = pygame.Surface(size, pygame.SRCALPHA)
            line = size[1] // PHRASES
            for index in range(PHRASES):
                row = pygame.Rect(0, index * line, size[0], line - 4)
                cshapes.rect(surface, (*self.owner.colorset['menu-selected'][:3], 245) if index + 1 == self.row else (18, 18, 22, 240), row, border_radius=row.height // 3, fresh=True)
                cshapes.rect(surface, (255, 255, 255, 200), row, 2, border_radius=row.height // 3, fresh=True)
                text = self.owner.get_font(int(row.height * 0.62)).render(self.owner.lang.translate(f'phrase-{index + 1}'), True,
                                                                        self.owner.colorset['menu-text-white'] if index + 1 == self.row else (255, 255, 255))
                most = row.width - row.height // 2
                if text.get_width() > most:
                    text = pygame.transform.smoothscale(text, (most, max(1, text.get_height() * most // text.get_width())))
                surface.blit(text, text.get_rect(center=row.center))
            self.pads[key] = surface
        return self.pads[key]

    def pad(self, side, waiting, buttons=()):
        '''
        The pad : the four emotes at the places of the arrows which send them, each with its arrow ;
        paler while another one cannot be sent yet ; the buttons of the corners
        '''
        key = (side, waiting, tuple(buttons))
        if key in self.pads:
            return self.pads[key]
        surface = pygame.Surface((side, side), pygame.SRCALPHA)
        cells = self.cells(side)
        center = side // 2
        # (the pictures of the theme, else painted)
        disc = self.load(cmedias.theme_picture(self.owner.file_class, 'emote'))
        arrows = self.load(cmedias.theme_picture(self.owner.file_class, 'arrows'))
        if arrows is not None and self.shown:
            wide = int(side * 0.27)
            surface.blit(pygame.transform.smoothscale(arrows, (wide, wide)), (center - wide // 2, center - wide // 2))
        for slot, (cell, (way_x, way_y)) in enumerate(zip(cells if self.shown else (), ((0, -1), (-1, 0), (1, 0), (0, 1)))):
            if disc is not None:
                surface.blit(pygame.transform.smoothscale(disc, cell.size), cell)
            else:
                cshapes.circle(surface, (18, 18, 22, 235), cell.center, cell.width // 2, fresh=True)
                cshapes.circle(surface, (255, 255, 255, 200), cell.center, cell.width // 2, max(2, side // 90), fresh=True)
            picture = self.load(path_of(self.names[slot], self.owner.file_class))
            if picture is not None:
                inside = int(cell.width * 0.74)
                surface.blit(pygame.transform.smoothscale(picture, (inside, inside)),
                             (cell.centerx - inside // 2, cell.centery - inside // 2))
            if arrows is not None:
                continue
            # Its arrow, between the middle of the pad and the emote
            tip = side * 0.135
            wide = side * 0.062
            base = side * 0.055
            cshapes.polygon(surface, (255, 255, 255, 255), [
                (center + way_x * tip, center + way_y * tip),
                (center + way_x * base + way_y * wide, center + way_y * base + way_x * wide),
                (center + way_x * base - way_y * wide, center + way_y * base - way_x * wide)])
        surface.fill((255, 255, 255, WAITING_ALPHA if waiting else PAD_ALPHA), special_flags=pygame.BLEND_RGBA_MULT)
        for name, state in buttons:
            cmedias.draw_button(surface, self.corner(side, name), name, state, self.owner.file_class)
        surface.set_alpha(255, pygame.RLEACCEL)
        self.pads[key] = surface
        return surface

    def look(self, item, rank):
        '''
        An emote as it is now : its picture and its place. rank : how many came after it at the same place. The further back and
        the higher it is, the more it is blurred ; it grows when it comes, fades out at the top
        '''
        elapsed = min(SHOWN, max(0.0, self.clock - item['start']))
        part = elapsed / SHOWN
        blur = min(2, rank) if rank else 0
        if part > 0.6:
            blur = min(2, blur + 1)
        # (a few sizes and transparencies, each made once : scaling at each frame is slow on a Pi 3)
        size = min(6, 1 + int(elapsed / COMES * 6)) if elapsed < COMES else 6
        fade = min(3, int((SHOWN - elapsed) / GOES * 3))
        picture = self.ready(item, size, blur, fade)
        side = item['side']
        zone = item['zone']
        high = int(side * LABELLED) if item['labelled'] else side
        # (faster at first, then slower and slower)
        rise = 1 - (1 - part) ** 1.6
        center_x = zone.centerx + item['lane']
        center_y = zone.bottom - high + side / 2 - (zone.height - high) * rise
        rect = picture.get_rect()
        rect.midtop = (int(center_x), int(center_y) - side * size // 12)
        return picture, rect

    def ready(self, item, size, blur, fade):
        key = (size, blur, fade)
        if key not in item['ready']:
            wide, side = (max(1, length * size // 6) for length in item['size'])
            picture = pygame.transform.smoothscale(item['picture'], (wide, side))
            # (a message stays sharp : it is read)
            if blur and wide == side:
                small = max(26, side // (2 + 2 * blur))
                picture = pygame.transform.smoothscale(pygame.transform.smoothscale(picture, (small, small)), (side, side))
            if size == 6 and item['labelled'] and item['name']:
                label = self.label(item)
                whole = pygame.Surface((max(wide, label.get_width()), side + label.get_height()), pygame.SRCALPHA)
                whole.blit(picture, ((whole.get_width() - wide) // 2, 0))
                whole.blit(label, ((whole.get_width() - label.get_width()) // 2, whole.get_height() - label.get_height()))
                picture = whole
            if fade < 3:
                picture.fill((255, 255, 255, (70, 130, 190)[fade]), special_flags=pygame.BLEND_RGBA_MULT)
            picture = picture.convert_alpha()
            # (its empty and its plain parts drawn at once : 0.4 ms instead of 16 on a Pi 3)
            picture.set_alpha(255, pygame.RLEACCEL)
            item['ready'][key] = picture
        return item['ready'][key]

    def label(self, item):
        ''' The name of who sent it, on a dark band '''
        if item.get('label') is None:
            side = item['side'] if item['size'][0] == item['size'][1] else item['side'] * 2
            height = int(side * (LABELLED - 1))
            text = self.owner.get_font(int(height * 0.8)).render(item['name'], True, (255, 255, 255))
            most = int(side * 1.2) - height
            if text.get_width() > most:
                text = pygame.transform.smoothscale(text, (most, max(1, text.get_height() * most // text.get_width())))
            label = pygame.Surface((text.get_width() + height, height), pygame.SRCALPHA)
            cshapes.rect(label, (18, 18, 22, 225), label.get_rect(), border_radius=height // 2, fresh=True)
            label.blit(text, (height // 2, (height - text.get_height()) // 2))
            item['label'] = label
        return item['label']

    # ------------------------------------------------------------------ over the screen
    def over(self, surface, rects=None, pad=True):
        '''
        Laid over a screen about to be sent (rects : the parts of it which are sent, None : the whole),
        what was under kept (see restore) : what must be sent too. pad False : the pad, already on the
        screen, only if an emote touches it
        '''
        now = time.monotonic()
        self.shows = [item for item in self.shows if now - item['start'] < SHOWN]
        windows = self.windows if self.playing and self.reading else []
        if not self.with_pad() and not self.shows and not windows:
            return []
        whole = surface.get_rect()
        items = [(rect, picture) for picture, rect in
                 (self.look(item, sum(1 for other in self.shows[index + 1:] if other['zone'] == item['zone'])) for index, item in enumerate(self.shows))]
        items = [(item[4], item) for item in windows] + items
        place = self.pad_rect()
        if self.with_pad() and (pad or any(place.colliderect(rect) for rect in self.shown_rects + [rect for rect, _ in items])):
            items.insert(0, (place, None))
        if self.with_pad() and self.listed:
            items.append((self.list_rect(), 'phrases'))
        if rects is not None:
            # Only what the parts sent touch (and what touches it : an emote over the pad)
            parts = [pygame.Rect(rect) for rect in rects if rect is not None]
            if not any(rect.colliderect(part) for rect, _ in items for part in parts):
                return []
        sent = []
        for rect, picture in items:
            area = rect.clip(whole)
            if not area.width or not area.height:
                continue
            self.under.append((area, surface.subsurface(area).copy()))
            if picture is None:
                surface.blit(self.pad(rect.width, self.shown and now - self.sent < PAUSE, tuple(self.buttons().items())), rect)
                self.pad_place = area
            elif isinstance(picture, tuple):
                surface.blit(self.owner.medias.classic_picture(picture), rect)
            elif isinstance(picture, str):
                surface.blit(self.phrases(rect.size), rect)
            else:
                surface.blit(picture, rect)
            sent.append(area)
        return sent

    def restore(self, surface):
        ''' What was under back in the surface '''
        while self.under:
            area, picture = self.under.pop()
            surface.blit(picture, area)

    def tick(self):
        '''
        At the turns of the reading of the inputs : the emotes received, those shown moving
        '''
        if self.playing:
            self.receive()
            self.arrows_now()
            if time.monotonic() - self.last < FRAME:
                return
        self.windows = self.owner.medias.classic() if self.playing and self.reading else []
        shown = self.with_pad()
        if not shown or (self.listed and time.monotonic() - self.listed > LIST_TIME):
            self.listed = False
        waiting = shown and self.shown and time.monotonic() - self.sent < PAUSE
        state = (waiting, shown, shown and tuple(self.buttons().items()), self.listed, self.row,
                 tuple((item[0], item[2], item[3]) for item in self.windows))
        changed = state != self.drawn_state
        if not self.shows and not self.shown_rects and not changed:
            return
        now = time.monotonic()
        if now - self.last < FRAME:
            return
        self.last = self.clock = now
        self.waiting, self.drawn_state = waiting, state
        surface = self.owner.screen
        drawn = self.over(surface, pad=changed)
        gone = [rect for rect in self.shown_rects if rect not in drawn]
        if self.pad_drawn and not shown:
            gone.append(self.pad_place)
        self.pad_drawn = shown
        if drawn or gone:
            pygame.display.update([pygame.Rect(rect) for rect in drawn + gone])
        self.restore(surface)
        self.shown_rects = [rect for rect in drawn if rect != self.pad_place]
