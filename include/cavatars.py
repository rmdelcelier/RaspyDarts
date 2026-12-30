'''
Avatars of the players (the screen Nom des joueurs, include/cplayersscreen.py) : the images of the game
(images/avatars/<category>/*.png, 512 x 512, round), the one chosen for each player kept in
~/.raspydarts/avatars.json ({name : 'category/file.png' or the full path of one of his images}). A
player without one has his own among them, always the same (drawn from his name) ; the robots have
theirs, one by level (robots_espace).

His own images (photos of the webcam, photos and drawings sent from a phone, include/cplayersweb.py)
are in ~/.raspydarts/avatars/, round as the others, all kept until the player deletes them. The file of
the choices is written by the game and by the server of the phones : read again when it changed,
before each change.
'''
import hashlib
import json
import os
import re
import time
import unicodedata

from include import cpaths

AVATARS_DIR = os.path.join(cpaths.ROOT_DIR, 'images', 'avatars')
CHOSEN_FILE = 'avatars.json'
# The categories offered to the players, in this order (robots_espace : the robots only)
CATEGORIES = ('humains', 'animaux', 'fun_generiques', 'vehicules')
ROBOTS = 'robots_espace'
# The mark of the ghost of a player (include/cghost.py MARK)
GHOST_MARK = '[GhosT]'
# The images of the players (their photos and drawings) : all kept, deleted by the player only
OWN_DIR_NAME = 'avatars'
# The avatars of a theme (for all its players, first in the list) : themes/<theme>/avatars/<folder>/
THEME_DIR_NAME = 'avatars'
IMAGES = ('.png', '.jpg', '.jpeg')
SIZE = 512
# The levels of the robots : the mark before their name (raspydarts.py makes them play by it, see
# Screen.pnj_name), the text of their level, their avatar
ROBOT_LEVELS = (('[NoOb]', 'robot-level-1', 'robot_rose.png'),
                ('[BegiN]', 'robot-level-2', 'robot_bleu.png'),
                ('[InTeR]', 'robot-level-3', 'robot_steampunk.png'),
                ('[PrO]', 'robot-level-4', 'robot_pilote.png'),
                ('[ExperT]', 'robot-level-5', 'robot_samourai.png'))


def category_files(category):
    '''
    The avatars of a category (their names, in order)
    '''
    try:
        return sorted(name for name in os.listdir(os.path.join(AVATARS_DIR, category))
                      if name.lower().endswith(('.png', '.jpg', '.jpeg')))
    except OSError:
        return []


def categories(robot=False):
    '''
    [(category, [files])] : the categories offered to the players which have avatars (robot : the
    avatars of the robots)
    '''
    wanted = (ROBOTS,) if robot else CATEGORIES
    return [(category, files) for category, files in ((category, category_files(category)) for category in wanted)
            if files]


def path(relative):
    '''
    The file of an avatar ('category/file.png', or a full path : a photo), None if it is gone
    '''
    if not relative:
        return None
    full = relative if os.path.isabs(relative) else os.path.join(AVATARS_DIR, relative)
    return full if os.path.isfile(full) else None


def robot_level(name):
    '''
    The level of a robot (its index in ROBOT_LEVELS), None : not a robot
    '''
    for index, (mark, _text, _image) in enumerate(ROBOT_LEVELS):
        if str(name).startswith(mark):
            return index
    return None


def shown_name(name):
    '''
    The name of a player without the mark of a robot
    '''
    level = robot_level(name)
    if level is not None:
        return str(name)[len(ROBOT_LEVELS[level][0]):]
    # The ghost of a player (include/cghost.py) : his name (his avatar is his)
    return str(name)[len(GHOST_MARK):] if str(name).startswith(GHOST_MARK) else str(name)


# The accounts online of the players of the borne (accounts_online), read again when their file changed
_accounts = {'stamp': None, 'players': {}}


def accounts_online():
    '''
    The accounts online of the players of the borne : {name of the account in lower case : name of the
    player}. A pseudo has no space : « Testeur One » plays online as « Testeur_One », with one image
    '''
    from include import craspyhub    # pylint: disable=import-outside-toplevel
    try:
        found = os.stat(craspyhub.KEY_FILE)
        stamp = (found.st_mtime_ns, found.st_size)
    except OSError:
        stamp = None
    if stamp != _accounts['stamp']:
        players = {uid: name for name, uid in craspyhub.linked_players()} if stamp else {}
        _accounts['players'] = {account.casefold(): players[uid] for account, uid in craspyhub.online_accounts().items()
                                if uid in players} if stamp else {}
        _accounts['stamp'] = stamp
    return _accounts['players']


def player_of(name):
    '''
    The player of the borne an account online is, else the name itself (without the mark of a robot)
    '''
    shown = shown_name(name)
    return shown if robot_level(name) is not None else accounts_online().get(shown.casefold(), shown)


def robot_name(name, level):
    '''
    The name of a robot of this level (level None : a player again)
    '''
    base = shown_name(name)
    return base if level is None else f"{ROBOT_LEVELS[level][0]}{base}"


def current_theme_dir():
    '''
    The folder of the theme of the borne, from its configuration (the server of the phones : the
    game knows it, screen.file_class.theme_dir)
    '''
    import configparser    # pylint: disable=import-outside-toplevel
    config = configparser.ConfigParser(inline_comment_prefixes='#', interpolation=None)
    config.optionxform = str
    path_ = os.path.join(cpaths.user_dir(), cpaths.CONFIG_NAME)
    if not os.path.isfile(path_):
        path_ = os.path.join(cpaths.user_dir(), cpaths.OLD_CONFIG_NAME)
    config.read(path_, encoding='utf-8')
    theme = config['SectionGlobals'].get('colorset', '') if config.has_section('SectionGlobals') else ''
    from include.cconfig import theme_folder_name    # pylint: disable=import-outside-toplevel
    theme = theme_folder_name(cpaths.user_dir(), str(theme).strip())
    return os.path.join(cpaths.user_dir(), 'themes', theme) if theme else None


def theme_categories(theme_dir):
    '''
    [(folder, [full paths])] : the avatars of a theme by folder (the images directly in its folder
    avatars : one named after the theme)
    '''
    if not theme_dir:
        return []
    base = os.path.join(theme_dir, THEME_DIR_NAME)
    found = []
    try:
        names = sorted(os.listdir(base), key=str.casefold)
    except OSError:
        return []
    loose = sorted(name for name in names if name.lower().endswith(IMAGES) and os.path.isfile(os.path.join(base, name)))
    if loose:
        found.append((os.path.basename(theme_dir.rstrip(os.sep)), [os.path.join(base, name) for name in loose]))
    for name in names:
        folder = os.path.join(base, name)
        if os.path.isdir(folder):
            files = sorted(file for file in os.listdir(folder) if file.lower().endswith(IMAGES))
            if files:
                found.append((name, [os.path.join(folder, file) for file in files]))
    return found


def is_theme(path_, theme_dir):
    '''
    An avatar of this theme
    '''
    if not path_ or not theme_dir or not os.path.isabs(path_):
        return False
    base = os.path.abspath(os.path.join(theme_dir, THEME_DIR_NAME))
    return os.path.abspath(path_).startswith(base + os.sep)


def folder_name(name):
    '''
    A name of folder (the folder of a USB key copied in a theme) : readable, without what a file
    system refuses
    '''
    cleaned = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', '_', str(name)).strip(' ._')
    return cleaned[:40] or 'avatars'


def import_to_theme(files, theme_dir, category):
    '''
    Images (a USB key, a folder) copied in the avatars of a theme, folder category : made round,
    512 x 512 (the same look as the others, light). The paths written (a file which is not an image
    left out)
    '''
    from PIL import Image    # pylint: disable=import-outside-toplevel
    target_dir = os.path.join(theme_dir, THEME_DIR_NAME, folder_name(category))
    os.makedirs(target_dir, exist_ok=True)
    written = []
    for file in files:
        stem = folder_name(os.path.splitext(os.path.basename(file))[0])
        target = os.path.join(target_dir, f"{stem}.png")
        try:
            with Image.open(file) as picture:
                picture.load()
                temporary = f"{target}.tmp"
                round_image(picture).save(temporary, 'PNG', optimize=True)
            os.replace(temporary, target)
            written.append(target)
        except Exception:    # pylint: disable=broad-except
            continue
    return written


def own_dir():
    return os.path.join(cpaths.user_dir(), OWN_DIR_NAME)


def own_prefix(name):
    '''
    The start of the files of the images of a player : his name readable, and a part of its hash
    (two names written alike stay apart)
    '''
    key = shown_name(name).casefold()
    plain = unicodedata.normalize('NFKD', key).encode('ascii', 'ignore').decode()
    readable = re.sub(r'[^a-z0-9]+', '_', plain).strip('_')[:20] or 'joueur'
    return f"{readable}-{hashlib.md5(key.encode('utf-8')).hexdigest()[:8]}-"


def own_images(name):
    '''
    The images of a player (full paths), the last first
    '''
    prefix = own_prefix(name)
    try:
        files = [file for file in os.listdir(own_dir()) if file.startswith(prefix) and file.endswith('.png')]
    except OSError:
        return []
    return [os.path.join(own_dir(), file) for file in sorted(files, reverse=True)]


def player_images(name):
    '''
    The images offered to a player : his own, with an account online those of its player on the borne
    '''
    return list(dict.fromkeys(own_images(player_of(name)) + own_images(name)))


def is_own(path_):
    '''
    An image of a player (in OWN_DIR_NAME), not one of the game
    '''
    return bool(path_) and os.path.isabs(path_) and os.path.dirname(os.path.abspath(path_)) == os.path.abspath(own_dir())


def round_image(picture):
    '''
    A picture (PIL) made an avatar : its middle square, SIZE x SIZE, round (the corners transparent,
    the edge smooth)
    '''
    from PIL import Image, ImageDraw    # pylint: disable=import-outside-toplevel
    picture = picture.convert('RGBA')
    side = min(picture.size)
    left, top = (picture.width - side) // 2, (picture.height - side) // 2
    picture = picture.crop((left, top, left + side, top + side)).resize((SIZE, SIZE), Image.LANCZOS)
    mask = Image.new('L', (SIZE * 4, SIZE * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
    mask = mask.resize((SIZE, SIZE), Image.LANCZOS)
    alpha = Image.new('L', (SIZE, SIZE), 0)
    alpha.paste(picture.getchannel('A'), (0, 0), mask)
    picture.putalpha(alpha)
    return picture


def save_own(name, picture):
    '''
    A photo or a drawing (PIL) kept as an image of the player : its full path (none is deleted
    here : only the player deletes them, the bin of « Modifier le joueur »)
    '''
    os.makedirs(own_dir(), exist_ok=True)
    target = os.path.join(own_dir(), f"{own_prefix(player_of(name))}{time.strftime('%Y%m%d%H%M%S')}{int(time.time() * 1000) % 1000:03d}.png")
    temporary = f"{target}.tmp"
    round_image(picture).save(temporary, 'PNG', optimize=True)
    os.replace(temporary, target)
    return target


def delete_own(path_):
    '''
    A photo or a drawing of a player deleted (only one of theirs), and forgotten where it was chosen
    '''
    if not is_own(path_):
        return
    try:
        os.remove(path_)
    except OSError:
        pass
    avatars = Avatars()
    gone = [key for key, value in avatars.chosen.items() if value == path_]
    for key in gone:
        avatars.chosen.pop(key)
    if gone:
        avatars.save()


def rename_own(old, new, current=None):
    '''
    The images of a player renamed : named after his new name. The new path of current
    '''
    renamed = current
    old_prefix, new_prefix = own_prefix(old), own_prefix(new)
    if old_prefix == new_prefix:
        return current
    for path_ in own_images(old):
        target = os.path.join(own_dir(), new_prefix + os.path.basename(path_)[len(old_prefix):])
        try:
            os.replace(path_, target)
        except OSError:
            continue
        if path_ == current:
            renamed = target
    return renamed


class Avatars:
    '''
    The avatars chosen, read once (and written at each choice)
    '''
    def __init__(self, logs=None):
        self.logs = logs
        self.file = os.path.join(cpaths.user_dir(), CHOSEN_FILE)
        self.chosen = {}
        self.stamp = None
        self.load()

    def mtime(self):
        try:
            return os.path.getmtime(self.file)
        except OSError:
            return None

    def load(self):
        self.stamp = self.mtime()
        self.chosen = {}
        try:
            with open(self.file, encoding='utf-8') as file:
                data = json.load(file)
            if isinstance(data, dict):
                self.chosen = {str(key): str(value) for key, value in data.items()}
        except (OSError, ValueError):
            pass

    def refresh(self):
        '''
        Read again if the file changed (a phone sent an image) : True if it did
        '''
        if self.mtime() != self.stamp:
            self.load()
            return True
        return False

    def save(self):
        try:
            temporary = f"{self.file}.tmp"
            with open(temporary, 'w', encoding='utf-8') as file:
                json.dump(self.chosen, file, ensure_ascii=False, indent=2, sort_keys=True)
            os.replace(temporary, self.file)
            self.stamp = self.mtime()
        except OSError as error:
            if self.logs is not None:
                self.logs.error(f"Avatars not written ({error})")

    @staticmethod
    def key(name):
        # The same player whatever the case of his name, a robot as the player of his name
        return shown_name(name).casefold()

    def of(self, name):
        '''
        The file of the avatar of a player : the one chosen, a robot's, the one of his account online
        (fetched in an online game), else his own among the avatars (drawn from his name : always the
        same)
        '''
        level = robot_level(name)
        if str(name).startswith(GHOST_MARK):
            # The robot of a player added from RaspyHub (include/craspyhubrobots.py) : the image of his account
            from include import craspyhubrobots    # pylint: disable=import-outside-toplevel
            image = craspyhubrobots.image_of(shown_name(name))
            if image is not None:
                return image
        chosen = path(self.chosen_of(name))
        if chosen is not None:
            return chosen
        if level is None:
            # A player online : the avatar of his account (include/conlineavatars.py), if fetched
            from include import conlineavatars    # pylint: disable=import-outside-toplevel
            online = conlineavatars.cached(shown_name(name))
            if online is not None:
                return online
        return self.default_of(name)

    @staticmethod
    def robot_key(name):
        # A robot keeps its own choice (its name has its mark : not the one of a player)
        return f"robot:{shown_name(name).casefold()}"

    def chosen_of(self, name):
        '''
        The avatar chosen for this player or robot ('category/file.png'), None : none chosen
        '''
        if robot_level(name) is not None:
            return self.chosen.get(self.robot_key(name))
        # An account online : the image of its player on the borne first
        return self.chosen.get(self.key(player_of(name))) or self.chosen.get(self.key(name))

    def default_of(self, name):
        '''
        The avatar of a player when none is chosen : a robot's by its level, else his own among the
        avatars (drawn from his name : always the same)
        '''
        level = robot_level(name)
        if level is not None:
            return path(f"{ROBOTS}/{ROBOT_LEVELS[level][2]}")
        return path(self.default_relative(name))

    def default_relative(self, name):
        '''
        The avatar drawn from the name of a player ('category/file.png'), None : no avatar
        '''
        files = [f"{category}/{file}" for category, names in categories() for file in names]
        if not files:
            return None
        return files[int(hashlib.md5(self.key(player_of(name)).encode('utf-8')).hexdigest(), 16) % len(files)]

    def choose(self, name, relative):
        '''
        The avatar of a player chosen ('category/file.png' ; None : his own again)
        '''
        self.refresh()
        key = self.robot_key(name)
        if robot_level(name) is None:
            key = self.key(player_of(name))
            # One image for the player and his account online : the one kept apart for the account forgotten
            for account in [account for account, player in accounts_online().items() if self.key(player) == key != account]:
                self.chosen.pop(account, None)
        if relative is None:
            self.chosen.pop(key, None)
        else:
            self.chosen[key] = relative
        self.save()

    def rename(self, old, new):
        '''
        The avatar follows a player renamed (or made a robot, or a player again)
        '''
        self.refresh()
        old_key = self.key(old) if robot_level(old) is None else self.robot_key(old)
        value = self.chosen.get(old_key)
        if value is None:
            return
        new_key = self.key(new) if robot_level(new) is None else self.robot_key(new)
        self.chosen.pop(old_key, None)
        # A robot's avatar is not a player's : not carried over between them
        if (robot_level(old) is None) == (robot_level(new) is None):
            if is_own(value):
                # His images are named after him : renamed with him
                value = rename_own(old, new, value)
            self.chosen[new_key] = value
        self.save()
