"""
Class used for file identification
"""

import json
import os
import random
import sys
import threading
from os import listdir
from os.path import isdir, isfile, getsize

# Not images
VIDEOS = ('.mp4', '.mkv', '.webm', '.mov', '.avi')
# The sounds of a folder (not a text, an image put with them)
SOUNDS = ('.ogg', '.wav', '.mp3', '.flac')
# The sounds of a folder each played once before one is played again, from a game to the next and
# after a restart : the folder, its sounds left to play, the last one played (the folder was drawn
# again at each game, a few sounds came back game after game)
SOUND_PILES = 'sound_piles.json'
# The last sounds played of the folders side by side (game_start, next_player : many musics are in both,
# under the same name), kept in the piles at the name of their parent folder
SOUNDS_HEARD = 100


class Cfile():
    """
    File class
    """

    def __init__(self, config, logs, theme=None):
        self.logs = logs
        self.config = config
        # Files found, kept during a game (see remember)
        self.remembered = None
        # The sounds left to play of each folder (see draw_sound), read once
        self.piles = None
        self.piles_lock = threading.Lock()
        # Names of folders whose files are drawn one after the other (not kept during a game)
        self.drawn = set()
        self.reset_theme(theme)

    def remember(self, enabled):
        '''
        During a game, the files found are kept : the same ones are searched at each dart (15
        searches, 8 ms per game screen on a Pi 3). Forgotten after : files can change in the menus
        '''
        self.remembered = {} if enabled else None

    def reset_theme(self, theme):
        self.files = {}
        self.theme = theme
        self.theme_dir = f'{self.config.user_dir}/themes/{theme}'

    def is_dir(self, file_name=None, file_type=None):
        if file_type is None or file_name is None:
            self.logs.warning(f"file_type ({file_type}) or file_name ({file_name}) is None.")
            return False

        if isfile(file_name):
            return False

        stack = self.files.get(f'{file_name}-{file_type}', None)
        if isinstance(stack, str) or isinstance(stack, list):
            return True

        config = self.config.dirs.get(file_type, None)
        if config is None:
            self.logs.warning(f"Unknown {file_type} file type")
            return False

        sub_dir = config[0]
        extensions = config[1]

        theme_dir = f'{self.theme_dir}/{sub_dir}/{file_name}'
        personnal_dir = f'{self.config.user_dir}/{sub_dir}/{file_name}'
        official_dir = f'{self.config.root_dir}/{sub_dir}/{file_name}'

        if isdir(theme_dir) and len(listdir(theme_dir)) > 0:
            return True
        elif isdir(personnal_dir) and len(listdir(personnal_dir)) > 0:
            return True
        elif isdir(official_dir) and len(listdir(official_dir)) > 0:
            return True

        return False

    def get_full_filename(self, file_name=None, file_type=None):
        """
        Full file name (see search_full_filename), kept during a game (see remember)
        """
        remembered = self.remembered
        if remembered is None or file_name is None or file_type is None:
            return self.search_full_filename(file_name, file_type)
        key = (file_name, file_type, self.theme_dir)
        if key in remembered:
            return remembered[key]
        found = self.search_full_filename(file_name, file_type)
        # Not a folder of files chosen at random (another one each time)
        if f'{file_name}-{file_type}' not in self.files and (file_name, file_type) not in self.drawn:
            remembered[key] = found
        return found

    @staticmethod
    def usable_files(folder, file_type):
        '''
        The files of a folder among which one is chosen at random. Images : not the videos put with
        them (the animated background of a theme, next to its still image)
        '''
        if not isdir(folder):
            return []
        return [f'{folder}/{name}' for name in listdir(folder)
                if (file_type != 'images' or not name.lower().endswith(VIDEOS))
                and (file_type != 'sounds' or name.lower().endswith(SOUNDS))]

    def piles_file(self):
        return os.path.join(self.config.user_dir, SOUND_PILES)

    def read_piles(self):
        '''
        The sounds left to play of each folder ({folder : {'left' : [names], 'known' : [names],
        'last' : name}}), the folders gone left out
        '''
        if self.piles is None:
            try:
                with open(self.piles_file(), encoding='utf-8') as file:
                    piles = json.load(file)
            except (OSError, ValueError):
                piles = {}
            self.piles = {folder: pile for folder, pile in piles.items()
                          if isinstance(pile, dict) and isdir(folder)} if isinstance(piles, dict) else {}
        return self.piles

    def save_piles(self):
        path = self.piles_file()
        try:
            with open(f'{path}.tmp', 'w', encoding='utf-8') as file:
                json.dump(self.piles, file, ensure_ascii=False)
            os.replace(f'{path}.tmp', path)
        except OSError as error:
            self.logs.warning(f"Sounds left to play not kept ({error})")

    def draw_sound(self, folder, files):
        '''
        A sound of this folder : each one once, in a random order, before they are all played again
        (not the last one first) ; the sounds added to the folder join those left, those removed
        are left out. One of the same name just played from the folder next to it (the same music : at the
        start of a game, then at the turn of a player) waits, as long as others are left
        '''
        names = sorted(os.path.basename(name) for name in files)
        with self.piles_lock:
            pile = self.read_piles().get(folder) or {}
            known = set(pile.get('known') or ())
            left = [name for name in pile.get('left') or () if name in names]
            left += [name for name in names if name not in known and name not in left]
            last = pile.get('last')
            if not left:
                left = list(names)
            beside = self.piles.setdefault(os.path.dirname(folder), {})
            heard = [name for name in beside.get('heard') or () if isinstance(name, str)]
            # (the half of this folder at most : there are always some to choose from)
            recent = set(heard[-(len(names) // 2):]) if len(names) > 1 else set()
            chosen = random.choice([name for name in left if name != last and name not in recent]
                                   or [name for name in left if name != last] or left)
            left.remove(chosen)
            beside['heard'] = (heard + [chosen])[-SOUNDS_HEARD:]
            self.piles[folder] = {'left': left, 'known': names, 'last': chosen}
            self.save_piles()
        return f'{folder}/{chosen}'

    def put_back(self, sound_file):
        '''
        A sound drawn but not played (chosen ahead, then another one chosen) : back among those left
        '''
        folder, name = os.path.dirname(sound_file), os.path.basename(sound_file)
        with self.piles_lock:
            pile = self.read_piles().get(folder)
            if not pile or name in pile.get('left', ()) or name not in pile.get('known', ()):
                return
            pile['left'].append(name)
            heard = (self.piles.get(os.path.dirname(folder)) or {}).get('heard') or []
            if name in heard:
                # (its last time : this one)
                del heard[len(heard) - 1 - heard[::-1].index(name)]
            if pile.get('last') == name:
                pile['last'] = None
            self.save_piles()

    def search_full_filename(self, file_name=None, file_type=None):
        """
        Return full file name (absolute directory / file_name . extension if found
        None if not found
        Seach in personnal directory then in official directory
        """

        #self.logs.warning(f"get_full_filename called by {sys._getframe().f_back.f_code.co_name}")
        #self.logs.warning(f"search for {file_name} of type {file_type}")

        if file_type is None or file_name is None:
            self.logs.warning(f"file_type ({file_type}) or file_name ({file_name}) is None.")
            return None

        if isfile(file_name):
            #self.logs.warning(f"{file_name} is already a file. No need to search more.")
            return file_name

        config = self.config.dirs.get(file_type, None)
        if config is None:
            self.logs.warning(f"Unknown {file_type} file type")
            return None

        sub_dir = config[0]
        extensions = config[1]

        theme_dir = f'{self.theme_dir}/{sub_dir}'

        official = True
        for extension in extensions:
            full_file_name = f"{file_name.replace(f'.{extension}', '')}.{extension}"
            #if file_type != 'fonts':
            #    self.logs.debug(f"Search for {theme_dir}/{full_file_name} null size file")
            if isfile(f'{theme_dir}/{full_file_name}') and getsize(f'{theme_dir}/{full_file_name}') == 0:
            #   self.logs.debug(f"Null size file found for {theme_dir}/{full_file_name}")
                official = False
                return None

        # Search for a folder in personnalfolder
        theme_dir = f'{self.theme_dir}/{sub_dir}/{file_name}'
        personnal_dir = f'{self.config.user_dir}/{sub_dir}/{file_name}'
        official_dir = f'{self.config.root_dir}/{sub_dir}/{file_name}'

        if file_type == 'sounds':
            # A folder of sounds : drawn one after the other, from a game to the next (see draw_sound)
            for found_dir in (theme_dir, personnal_dir) + ((official_dir,) if official else ()):
                found = self.usable_files(found_dir, file_type)
                if found:
                    self.drawn.add((file_name, file_type))
                    return self.draw_sound(found_dir, found)

        stack = self.files.get(f'{file_name}-{file_type}', None)

        if stack is None or len(stack) == 0:

            for found_dir in (theme_dir, personnal_dir) + ((official_dir,) if official else ()):
                stack = self.usable_files(found_dir, file_type)
                if stack:
                    self.files[f'{file_name}-{file_type}'] = stack
                    break
            else:
                stack = None

        if isinstance(stack, str):
            return stack
        elif isinstance(stack, list):
            random_file_index = random.randint(0, len(stack) - 1)
            stacked_file = stack.pop(random_file_index)
            self.files[f'{file_name}-{file_type}'] = stack
            self.logs.debug(f"Return {stacked_file} from stack")
            return stacked_file

        theme_dir = f'{self.theme_dir}/{sub_dir}'
        personnal_dir = f"{self.config.user_dir}/{sub_dir}"
        official_dir = f"{self.config.root_dir}/{sub_dir}"

        directories = [theme_dir, personnal_dir, official_dir]

        for pathDirectory in directories:

            for extension in extensions:
                full_file_name = f"{file_name.replace(f'.{extension}', '')}.{extension}"

                if isfile(f'{pathDirectory}/{full_file_name}') and getsize(f'{pathDirectory}/{full_file_name}') > 0:
                    return f'{pathDirectory}/{full_file_name}'

                # jolie commentaire mais le code ne fait pas le job
                # Search for file first
                # Search in theme first
                # then in personnal folder
                # else in official folder
                #if file_type != 'fonts':
                #    self.logs.debug(f"Search for {theme_dir}/{full_file_name}")
                #if isfile(f'{theme_dir}/{full_file_name}'): #and getsize(f'{theme_dir}/{full_file_name}') > 0:
                #    if file_type != 'fonts':
                #        self.logs.debug(f"Return {theme_dir}/{full_file_name} from 1")
                #    return f'{theme_dir}/{full_file_name}'

                #if file_type != 'fonts':
                #    self.logs.debug(f"Search for {personnal_dir}/{full_file_name}")
                #if isfile(f'{personnal_dir}/{full_file_name}') and getsize(f'{personnal_dir}/{full_file_name}') > 0:
                #    if file_type != 'fonts':
                #        self.logs.debug(f"Return {theme_dir}/{full_file_name} from 2")
                #    return f'{personnal_dir}/{full_file_name}'

                # Else, in official folder
                #if file_type != 'fonts':
                #    self.logs.debug(f"Search for {official_dir}/{full_file_name}")
                #if isfile(f'{official_dir}/{full_file_name}') and getsize(f'{official_dir}/{full_file_name}') > 0:
                #    if file_type != 'fonts':
                #        self.logs.debug(f"Return {theme_dir}/{full_file_name} from 3")
                #    return f'{official_dir}/{full_file_name}'

        self.logs.debug("Return None")
        return None
