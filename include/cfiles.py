"""
Class used for file identification
"""

import random
import sys
from os import listdir
from os.path import isdir, isfile, getsize

# Not images
VIDEOS = ('.mp4', '.mkv', '.webm', '.mov', '.avi')


class Cfile():
    """
    File class
    """

    def __init__(self, config, logs, theme=None):
        self.logs = logs
        self.config = config
        # Files found, kept during a game (see remember)
        self.remembered = None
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
        if f'{file_name}-{file_type}' not in self.files:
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
                if file_type != 'images' or not name.lower().endswith(VIDEOS)]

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
