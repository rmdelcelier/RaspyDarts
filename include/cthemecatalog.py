"""
Modifier les écrans > Importer un thème > Télécharger depuis RaspyHub : the themes validated on
RaspyHub (the API of the themes, include/cthemehub.py).

- The catalogue read again at each opening : on the left its themes (the most recent first ; the
  one installed here, or its update), on the right their captures (one after the other every few
  seconds, or with the arrows), what is known of the theme under them. A theme with an animated
  background : its preview (preview_url, a small video made by RaspyHub) played once first, when
  the player stays on the theme ; its first capture until then, or if it cannot be played.
- Télécharger : the zip through the address given by the catalogue (it can lead elsewhere :
  Google Drive), then installed as an imported theme (include/cthemefiles.py), its id and its
  version kept with it, then « Appliquer le thème ? ».
- The captures kept in ~/.raspydarts/raspyhub/cache (CACHE_MOST at most, the oldest deleted) ;
  never an address kept : the catalogue gives them each time.
"""

import html
import json
import os
import re
import shutil
import threading
import time

import pygame
from include import cshapes

from include import cbganim
from include import cpaths
from include import cthemehub

CACHE_MOST = 50 * 1024 ** 2
# A capture shown this long, then the next one
TURN = 4.0
# On a theme this long : its animated preview read and played ; not there after this : its captures
SETTLE = 0.7
PREVIEW_WAIT = 15.0
# A theme bigger than this : its size said before it is downloaded
BIG = 100 * 1024 ** 2
# The wheel of a knob : through the themes and the buttons (the arrows of the keyboard : the captures)
WHEEL = {'BTN_RIGHT': 1, 'BTN_LEFT': -1}


def translate(screen, key):
    return screen.lang.translate(key)


def cache_dir():
    return os.path.join(cpaths.user_dir(), 'raspyhub', 'cache')


def version_tuple(text):
    return tuple(int(part) for part in re.findall(r'\d+', str(text or '')))


# The author of the themes given with RaspyDarts (clair, sombre ; clear before) in the catalogue
DELIVERED_AUTHOR = 'RaspyDarts'
# Their last version given without HUB_FILE (the example files of the 4.6.10 and before ; clair
# since the 4.6.13) : a newer one in the catalogue is an update
DELIVERED_VERSIONS = {'clear': 1, 'clair': 1, 'sombre': 2}
# A theme given with RaspyDarts in the folder of the one it replaces : clair, where clear (a
# Colorset.cfg only) was ; that one is its version 0, the new one installed beside it
REPLACED = {'clair': 'clear'}
# Given with RaspyDarts after the borne was made : fetched once at the start if it is not here (small,
# made on Sombre ; the big ones and the old Clear are only in the catalogue)
FETCHED_ONCE = ('clair',)
# Mark of such a theme in screen.theme_offer : downloaded and installed, the theme in use kept
FETCH_ONLY = 'fetch_only'


def delivered_folder(theme, folder):
    '''
    The folder where a theme of the catalogue goes : its own (clair), not the one it replaces (clear)
    '''
    name = str(theme.get('name') or '').casefold()
    if folder and str(theme.get('author') or '') == DELIVERED_AUTHOR and REPLACED.get(name) == folder.casefold():
        return name
    return folder
# The versions of a theme already proposed at the start : {"<id>": version}
OFFERS_FILE = os.path.join(cpaths.user_dir(), 'raspyhub', 'theme_offers.json')
# In it : the version of RaspyDarts which looked for them last
SEARCHED = 'raspydarts'


def installed(screen, themes=None):
    '''
    The themes of RaspyHub installed here : their id -> (version, folder). themes (the catalogue) :
    a theme given with RaspyDarts is installed when a folder has its name (without raspyhub.json :
    it came with the game), at the last version given so (DELIVERED_VERSIONS)
    '''
    from include import cthemefiles    # pylint: disable=import-outside-toplevel
    found = {}
    folder = cthemefiles.themes_dir(screen)
    try:
        names = os.listdir(folder)
    except OSError:
        return found
    # (an old theme kept by an update has its mark too : not the theme installed)
    names = [name for name in names if '.avant-import-' not in name]
    for name in names:
        try:
            with open(os.path.join(folder, name, cthemefiles.HUB_FILE), encoding='utf-8') as source:
                origin = json.load(source)
            found[origin['id']] = (int(origin.get('version') or 0), name)
        except (OSError, ValueError, KeyError, TypeError):
            continue
    folders = {name.casefold(): name for name in names if os.path.isdir(os.path.join(folder, name))}
    for theme in themes or []:
        if theme.get('id') in found or str(theme.get('author') or '') != DELIVERED_AUTHOR:
            continue
        wanted = str(theme.get('name') or '').casefold()
        name = folders.get(wanted)
        if name is not None:
            version = int(theme.get('version') or 0)
            found[theme['id']] = (min(version, DELIVERED_VERSIONS.get(name.casefold(), version)), name)
        elif folders.get(REPLACED.get(wanted, '')) is not None:
            # (the old one it replaces : any version of the new one is newer)
            found[theme['id']] = (0, folders[REPLACED[wanted]])
    return found


def read_catalog(logs):
    '''
    The themes validated (a list), None : not read
    '''
    try:
        import requests    # pylint: disable=import-outside-toplevel
        answer = requests.get(cthemehub.API, timeout=10)
        answer.raise_for_status()
        themes = answer.json().get('themes')
        return [theme for theme in themes if isinstance(theme, dict) and theme.get('id') is not None]
    except Exception as error:    # pylint: disable=broad-except
        logs.error(f"RaspyHub : catalogue not read ({error})")
        return None


def trim_cache():
    '''
    The cache of the captures kept under CACHE_MOST : the oldest deleted
    '''
    try:
        files = [os.path.join(cache_dir(), name) for name in os.listdir(cache_dir())]
        files = sorted((os.path.getmtime(path), os.path.getsize(path), path) for path in files if os.path.isfile(path))
    except OSError:
        return
    total = sum(size for _when, size, _path in files)
    for _when, size, path in files:
        if total <= CACHE_MOST:
            break
        try:
            os.remove(path)
            total -= size
        except OSError:
            pass


class Captures:
    '''
    The captures of the catalogue : read in the background, kept in the cache ; path() : the file
    when it is there, else None (asked)
    '''

    def __init__(self, logs):
        self.logs = logs
        self.asked = set()
        self.failed = set()
        os.makedirs(cache_dir(), exist_ok=True)

    @staticmethod
    def file(theme, number):
        return os.path.join(cache_dir(), f"{theme['id']}-v{theme.get('version') or 1}-{number}.jpg")

    def path(self, theme, number):
        urls = theme.get('capture_urls') or []
        return self.ask(self.file(theme, number), urls[number - 1] if number <= len(urls) else None)

    @staticmethod
    def preview_file(theme):
        return os.path.join(cache_dir(), f"{theme['id']}-v{theme.get('version') or 1}-preview.mp4")

    def ask(self, path, url):
        if os.path.isfile(path):
            return path
        if url and path not in self.asked:
            self.asked.add(path)
            threading.Thread(target=self.fetch, args=(url, path), daemon=True).start()
        return None

    def fetch(self, url, path):
        try:
            import requests    # pylint: disable=import-outside-toplevel
            answer = requests.get(url, timeout=15)
            answer.raise_for_status()
            with open(path + '.part', 'wb') as written:
                written.write(answer.content)
            os.replace(path + '.part', path)
            trim_cache()
        except Exception as error:    # pylint: disable=broad-except
            self.failed.add(path)
            self.logs.warning(f"RaspyHub : capture {url} not read ({error})")


class Preview:
    '''
    The animated preview of the theme shown : one at a time, played by ffmpeg in the box of the
    captures (VideoPreview of the explorer)
    '''

    def __init__(self, screen, captures):
        self.screen = screen
        self.captures = captures
        self.player = None
        self.path = None

    def offered(self, theme):
        ''' The theme has one, which can be played as far as known '''
        return bool(theme.get('preview_url')) and self.captures.preview_file(theme) not in self.captures.failed

    def play(self, theme, box):
        '''
        Read if it is not here, then played ; called again until it is
        '''
        from include import cexplorer    # pylint: disable=import-outside-toplevel
        path = self.captures.ask(self.captures.preview_file(theme), theme.get('preview_url'))
        if path is None:
            return
        if self.path != path:
            self.stop()
            self.path = path
            self.player = cexplorer.VideoPreview(self.screen, path, box, later=True)
            self.screen.idle_hook = self.player.tick
        elif self.player.failed:
            self.stop()
            self.captures.failed.add(path)
            self.screen.logs.warning(f"RaspyHub : animated preview {os.path.basename(path)} not played")
            try:
                # (read again the next time)
                os.remove(path)
            except OSError:
                pass

    def draw(self):
        ''' Its last frame in the screen being drawn. False : none yet '''
        return self.player is not None and self.player.draw() is not None

    def seen(self, since):
        ''' Played once, or not there after a while (since : when it was chosen) '''
        if self.player is None or self.player.started is None:
            return time.time() - since >= PREVIEW_WAIT
        return time.monotonic() - self.player.started >= max(TURN, self.player.length or 0)

    def stop(self):
        if self.player is not None:
            self.player.stop()
            self.screen.idle_hook = None
        self.player = self.path = None


def past_warning(session, answer):
    '''
    A big file of Google Drive : a page « impossible to scan it for viruses » comes first, its
    form sent again gives the file. Any other answer : as it is
    '''
    if 'text/html' not in answer.headers.get('Content-Type', ''):
        return answer
    page = answer.text
    answer.close()
    form = re.search(r'<form[^>]*action="([^"]+)"[^>]*>(.*?)</form>', page, re.S)
    if not form:
        raise ValueError('a page instead of the zip')
    fields = dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', form.group(2)))
    return session.get(html.unescape(form.group(1)), params=fields, stream=True, timeout=(10, 60))


def download(screen, theme):
    '''
    The zip of the theme read (the address of the catalogue, its redirections followed), its
    progress shown ; returns its file, or None
    '''
    from include import cthemefiles    # pylint: disable=import-outside-toplevel
    folder = os.path.join(cthemefiles.themes_dir(screen), '.download')
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, f"raspyhub-{theme['id']}.zip")
    state = {'done': 0, 'total': int(theme.get('size') or 0), 'error': None, 'finished': False}

    def run():
        try:
            import requests    # pylint: disable=import-outside-toplevel
            session = requests.Session()
            answer = session.get(theme['download_url'], stream=True, timeout=(10, 60), allow_redirects=True)
            answer = past_warning(session, answer)
            with answer:
                answer.raise_for_status()
                if 'text/html' in answer.headers.get('Content-Type', ''):
                    raise ValueError('a page instead of the zip')
                state['total'] = int(answer.headers.get('Content-Length') or state['total'] or 0)
                with open(target, 'wb') as written:
                    for block in answer.iter_content(256 * 1024):
                        written.write(block)
                        state['done'] += len(block)
                        if state['done'] > cthemefiles.IMPORT_LIMIT:
                            raise ValueError('too big')
        except Exception as error:    # pylint: disable=broad-except
            state['error'] = error
        state['finished'] = True

    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    shown = None
    while not state['finished']:
        percent = min(int(100 * state['done'] / state['total']) if state['total'] else 0, 100)
        if percent != shown:
            # The figure changes in place : the animation of the messages would start again at each one
            screen.message([translate(screen, 'hub-downloading').replace('{percent}', str(percent))], 0, None,
                           'middle', 'big', animate=False)
            shown = percent
        worker.join(0.3)
    if state['error'] is not None:
        screen.logs.error(f"RaspyHub : theme {theme.get('name')} (id {theme['id']}) not downloaded ({state['error']})")
        shutil.rmtree(folder, ignore_errors=True)
        screen.message([translate(screen, 'hub-download-failed')], 3500, 'menu-ko', 'middle', 'big')
        return None
    screen.logs.info(f"RaspyHub : theme {theme.get('name')} (id {theme['id']}, version {theme.get('version')}) "
                     f"downloaded ({state['done'] // 1024} KB)")
    return target


def offers_said():
    try:
        with open(OFFERS_FILE, encoding='utf-8') as source:
            said = json.load(source)
        return said if isinstance(said, dict) else {}
    except (OSError, ValueError):
        return {}


def offer_said(screen, theme):
    ''' This version proposed : not again (it stays in the catalogue, « Mise à jour disponible ») '''
    keep_offers({**offers_said(), str(theme['id']): int(theme.get('version') or 0),
                 SEARCHED: str(cthemehub.theme_version(screen))})


def keep_offers(said):
    try:
        os.makedirs(os.path.dirname(OFFERS_FILE), exist_ok=True)
        with open(OFFERS_FILE + '.tmp', 'w', encoding='utf-8') as target:
            json.dump(said, target)
        os.replace(OFFERS_FILE + '.tmp', OFFERS_FILE)
    except OSError:
        pass


def find_offer(screen, asked=False):
    '''
    The theme given with RaspyDarts in use here, when the catalogue has a newer version this game
    can show, not proposed yet (asked : looked for by the player, proposed even if refused before) ;
    else None
    '''
    used = str(screen.config.get_value('SectionGlobals', 'colorset', False) or '')
    if used.casefold() not in DELIVERED_VERSIONS and asked:
        return None
    themes = read_catalog(screen.logs)
    if themes is None:
        return None
    here = installed(screen, themes)
    said = offers_said()
    for theme in themes:
        version, folder = here.get(theme['id'], (0, None))
        newer = int(theme.get('version') or 0)
        if used.casefold() not in DELIVERED_VERSIONS:
            break
        if folder != used or str(theme.get('author') or '') != DELIVERED_AUTHOR or newer <= version:
            continue
        if said.get(str(theme['id'])) == newer and not asked:
            continue
        if not shown_here(screen, theme):
            continue
        # (SEARCHED is kept with the answer : asked again if the borne is switched off before)
        return theme
    if not asked:
        # A theme given with RaspyDarts which is not here at all (Clair, with the 4.6.13) : fetched
        # once, beside the others, the theme in use kept ; deleted afterwards, it does not come back
        for theme in themes:
            name = str(theme.get('name') or '').casefold()
            _version, folder = here.get(theme['id'], (0, None))
            if str(theme.get('author') or '') != DELIVERED_AUTHOR or name not in FETCHED_ONCE \
                    or (folder or '').casefold() == name or str(theme['id']) in said or not shown_here(screen, theme):
                continue
            return {**theme, FETCH_ONLY: True}
    keep_offers({**said, SEARCHED: str(cthemehub.theme_version(screen))})
    return None


def shown_here(screen, theme):
    ''' This version of RaspyDarts can show the theme (its minimum version) '''
    return version_tuple(theme.get('raspydarts_min_version')) <= version_tuple(cthemehub.theme_version(screen))


def offer_due(screen):
    '''
    The new version of the theme is looked for at this start : at each one when the updates are looked for
    (Rechercher les mises à jour), else once after each update of RaspyDarts (a borne updated by hand, this
    setting off, never knew it)
    '''
    if screen.config.get_value('SectionGlobals', 'check_for_updates', False):
        return True
    return offers_said().get(SEARCHED) != str(cthemehub.theme_version(screen))


def start_offer(screen):
    ''' At the start, in the background : screen.theme_offer, asked by the main menu '''
    def search():
        try:
            screen.theme_offer = find_offer(screen)
        except Exception as error:    # pylint: disable=broad-except
            screen.logs.warning(f"RaspyHub : update of the theme not read ({error})")

    threading.Thread(target=search, daemon=True, name='theme-offer').start()


def offer(screen):
    '''
    The new version of the theme in use : downloaded and put in its place (the old one kept
    beside it) if wanted. True : installed, the game to start again
    '''
    from include import cthemefiles    # pylint: disable=import-outside-toplevel
    theme, screen.theme_offer = screen.theme_offer, None
    if theme.get(FETCH_ONLY):
        return fetch(screen, theme)
    size = int(theme.get('size') or 0)
    wanted = screen.popup_yes_no(translate(screen, 'theme-offer-question').replace('{theme}', str(theme.get('name')))
                                 .replace('{size}', f"{size / 1048576:.0f}"),
                                 translate(screen, 'theme-offer-explain'), title=translate(screen, 'theme-offer-title'))
    if not wanted or not room(screen, size):
        offer_said(screen, theme)
        return False
    zip_path = download(screen, theme)
    if zip_path is None:
        # (proposed again at the next start)
        return False
    _version, folder = installed(screen, [theme])[theme['id']]
    try:
        # (clair beside clear : the old one stays, its own colours kept)
        name = cthemefiles.install(screen, zip_path, origin=origin_of(theme), name=delivered_folder(theme, folder),
                                   replace=True)
    finally:
        shutil.rmtree(os.path.dirname(zip_path), ignore_errors=True)
    if name is None:
        return False
    offer_said(screen, theme)
    # (its font too, if this version has another one)
    screen.apply_look(theme=name)
    screen.message([translate(screen, 'theme-offer-done').replace('{theme}', str(theme.get('name'))), 'restarting'], 2000,
                   'menu-ok', 'middle', 'big')
    return True


def fetch(screen, theme):
    '''
    A theme given with RaspyDarts which was not here (Clair) : downloaded and installed beside the
    others, without a question, the theme in use kept ; where to choose it said. Not downloaded (no
    Internet) : tried again at the next start ; no room : not again (it stays in the catalogue).
    False : the game goes on
    '''
    from include import cthemefiles    # pylint: disable=import-outside-toplevel
    if not room(screen, int(theme.get('size') or 0)):
        offer_said(screen, theme)
        return False
    zip_path = download(screen, theme)
    if zip_path is None:
        return False
    try:
        name = cthemefiles.install(screen, zip_path, origin=origin_of(theme), name=str(theme.get('name') or '').casefold(),
                                   replace=True)
    finally:
        shutil.rmtree(os.path.dirname(zip_path), ignore_errors=True)
    if name is not None:
        offer_said(screen, theme)
        screen.logs.info(f"RaspyHub : theme {theme.get('name')} given with RaspyDarts installed beside the others")
        screen.message([translate(screen, 'theme-new-installed').replace('{theme}', str(theme.get('name'))),
                        translate(screen, 'theme-new-where')], 6000, 'menu-ok', 'middle', 'big')
    return False


def check_offer(screen):
    '''
    Vérifier les mises à jour : the theme in use too. True : installed, the game to start again ;
    False : refused, or not downloaded ; None : no newer version
    '''
    screen.theme_offer = find_offer(screen, asked=True)
    return None if screen.theme_offer is None else offer(screen)


def origin_of(theme):
    ''' What is kept of a theme of RaspyHub with it (HUB_FILE) '''
    return {'id': theme['id'], 'version': theme.get('version'), 'name': theme.get('name'),
            'author': theme.get('author'), 'installed': time.strftime('%Y-%m-%d %H:%M')}


def room(screen, size):
    ''' The room on the card for a theme (the zip, then the theme unpacked beside it) ; said if not '''
    from include import cthemefiles    # pylint: disable=import-outside-toplevel
    try:
        free = shutil.disk_usage(cthemefiles.themes_dir(screen)).free
    except OSError:
        return True
    if free >= 2.2 * size + 200 * 1024 ** 2:
        return True
    screen.message([translate(screen, 'hub-no-room').replace('{size}', f"{size / 1048576:.0f}")
                    .replace('{free}', f"{free / 1048576:.0f}")], 5000, 'menu-ko', 'middle', 'big')
    return False


def take(screen, theme):
    '''
    Télécharger : the theme downloaded, installed (its id and version kept), applied if wanted
    '''
    from include import cthemefiles    # pylint: disable=import-outside-toplevel
    needed = theme.get('raspydarts_min_version')
    if needed and version_tuple(needed) > version_tuple(cthemehub.theme_version(screen)):
        if not screen.ask_yes_no(translate(screen, 'hub-needs-version').replace('{version}', str(needed)),
                                 translate(screen, 'hub-needs-version-explain')):
            return
    # A big theme (its videos) : its size said first, the room on the card checked (the zip, then
    # the theme unpacked beside it)
    size = int(theme.get('size') or 0)
    if not room(screen, size):
        return
    if size > BIG and not screen.ask_yes_no(translate(screen, 'hub-download-big').replace('{size}', f"{size / 1048576:.0f}"),
                                            translate(screen, 'hub-download-big-explain')):
        return
    zip_path = download(screen, theme)
    if zip_path is None:
        return
    # (installed here : in its folder, « sombre » and not « Sombre » beside it)
    name = delivered_folder(theme, installed(screen, [theme]).get(theme['id'], (0, None))[1]) \
        or re.sub(r'[^\w.-]+', '_', str(theme.get('name') or '')).strip('._') or None
    try:
        cthemefiles.install(screen, zip_path, origin=origin_of(theme), name=name)
    finally:
        shutil.rmtree(os.path.dirname(zip_path), ignore_errors=True)


def details(screen, theme, here):
    '''
    What is known of a theme : its author, its date, its size, its media, an animated background ; installed here or not
    '''
    if theme.get('own_only'):
        # A theme of this borne waiting or refused : not in the catalogue, seen here only
        return translate(screen, 'hub-not-online'), status(screen, theme, here)
    date = str(theme.get('updated_at') or theme.get('created_at') or '')[:10]
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
        date = '/'.join(reversed(date.split('-')))
    parts = [translate(screen, 'hub-by').replace('{author}', str(theme.get('author') or '?')),
             translate(screen, 'hub-updated').replace('{date}', date),
             translate(screen, 'hub-size').replace('{size}', f"{int(theme.get('size') or 0) / 1048576:.1f}"),
             translate(screen, 'hub-with-media' if theme.get('with_media') else 'hub-without-media')]
    if theme.get('animated_background') is True:
        parts.append(translate(screen, 'editor-background-animated'))
    return ' - '.join(parts), status(screen, theme, here)


def status(screen, theme, here):
    '''
    Installed here, its update, or nothing
    '''
    if theme['id'] not in here:
        return ''
    version = here[theme['id']][0]
    return translate(screen, 'hub-update-available' if int(theme.get('version') or 0) > version else 'hub-installed')


def own_mark(screen, theme, own, short=False):
    '''
    A theme sent from this borne : said (short : in the list, its state only). Its last version
    waiting or refused while an older one is online : that version said (the theme is online)
    '''
    sent = own.get(theme.get('id'))
    if sent is None:
        return ''
    state = sent.get('state')
    said = ''
    if state in ('pending', 'refused'):
        if sent.get('published_version'):
            said = translate(screen, f'hub-state-{state}-version').replace('{version}', str(sent.get('version')))
        else:
            said = translate(screen, f'hub-state-{state}')
    if short:
        return said
    text = translate(screen, 'hub-mine')
    return f"{text} ({said})" if said else text


def remove(screen, theme):
    '''
    Supprimer de RaspyHub : a theme of this borne deleted from the site for good, after a question
    (the theme installed on the borne stays). True : deleted
    '''
    name = str(theme.get('name') or '?')
    if not screen.ask_yes_no(translate(screen, 'hub-remove-question').replace('{name}', name),
                             translate(screen, 'hub-remove-explain')):
        return False
    screen.message([translate(screen, 'hub-removing')], 0, None, 'middle', 'big')
    done, error = cthemehub.delete_hub(screen.logs, theme.get('id'))
    if done:
        screen.message([translate(screen, 'hub-remove-done').replace('{name}', name)], 2500, 'menu-ok', 'middle', 'big')
        return True
    screen.message([translate(screen, 'hub-remove-failed').replace('{name}', name).replace('{error}', error)],
                   4000, 'menu-ko', 'middle', 'big')
    return False


def bottom_button(zones):
    '''
    The button at the bottom the arrows go to from the list : Télécharger, else Supprimer (a
    theme of this borne not online), else Retour
    '''
    return next(name for name in ('download', 'delete', 'back') if name in zones)


def catalog_screen(screen):
    '''
    Télécharger depuis RaspyHub : the list of the themes, their captures, Télécharger
    '''
    captures = Captures(screen.logs)
    preview = Preview(screen, captures)
    try:
        browse_catalog(screen, captures, preview)
    finally:
        preview.stop()


def wait_input(screen, theme, view, turned, preview, area):
    '''
    An input, or None : something to draw again (the next view, a capture read, a preview which cannot
    be played). Until then the screen is not drawn again : the preview goes on in it.
    view : (animated preview shown, views of the theme, file of the capture waited for or None)
    '''
    animated, count, waited = view
    captures = preview.captures
    while True:
        key = screen.rpi.listen_inputs(['arrows', 'fx'], ['escape', 'enter', 'space', 'BACKUPBUTTON', 'single-click', 'resize'],
                                       timeout=300)
        if key is not False and key is not None:
            return key
        if animated and time.time() - turned >= SETTLE:
            preview.play(theme, area)
            if not preview.offered(theme):
                return None
        if waited is not None and (os.path.isfile(waited) or waited in captures.failed):
            return None
        if count > 1 and (preview.seen(turned) if animated else time.time() - turned >= TURN):
            return None


@cbganim.moving
def browse_catalog(screen, captures, preview):
    '''
    The catalogue shown until the player leaves it (its animated preview stopped by catalog_screen)
    '''
    from include import cautodartsmenu    # pylint: disable=import-outside-toplevel
    from include import cmenueditor    # pylint: disable=import-outside-toplevel
    from include.cscreen import DOWN_KEYS, ENTER_KEYS, ESCAPE_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS    # pylint: disable=import-outside-toplevel
    screen.message([translate(screen, 'hub-catalog-loading')], 0, None, 'middle', 'big')
    themes = read_catalog(screen.logs)
    if themes is None:
        screen.message([translate(screen, 'hub-catalog-failed')], 3500, 'menu-ko', 'middle', 'big')
        return
    # The themes sent from this borne : their decisions not said yet, then those not in the
    # catalogue (waiting, refused) added to it
    own = {}
    if cthemehub.has_sent():
        sent = cthemehub.mine(screen.logs) or []
        cthemehub.show_news(screen, cthemehub.news(sent))
        own = {theme['id']: theme for theme in sent if theme.get('state') != 'removed'}
        listed = {theme.get('id') for theme in themes}
        themes = themes + [dict(theme, own_only=True) for theme_id, theme in own.items() if theme_id not in listed]
    if not themes:
        screen.message([translate(screen, 'hub-catalog-empty')], 3500, None, 'middle', 'big')
        return
    here = installed(screen, themes)
    unit_x, unit_y = screen.res['x'] / 16, screen.res['y'] / 16
    selected, number, focus = 0, 1, 'list'
    turned = time.time()
    shown = {}
    rows_shown = 8
    while True:
        theme = themes[selected]
        if focus == 'delete' and theme.get('id') not in own:
            focus = 'download'
        # Its views : its animated preview first (its first capture until it plays), then its captures
        animated = preview.offered(theme)
        count = max(1, int(theme.get('captures') or len(theme.get('capture_urls') or []) or 1)) + int(animated)
        number = max(1, min(number, count))
        capture = max(1, number - int(animated))
        animated = animated and number == 1
        if not animated or preview.path != captures.preview_file(theme):
            preview.stop()
        screen.display_background()
        white = screen.text_on_background()
        screen.menu_header(translate(screen, 'theme-import-raspyhub'),
                           translate(screen, 'hub-catalog-count').replace('{count}', str(len(themes))))
        zones = {}
        # On the left : the themes
        first = max(0, min(selected - rows_shown + 1, len(themes) - rows_shown)) if selected >= rows_shown else 0
        for row, index in enumerate(range(first, min(len(themes), first + rows_shown))):
            rect = pygame.Rect(int(0.5 * unit_x), int((3.0 + row * 1.25) * unit_y), int(5.0 * unit_x), int(1.05 * unit_y))
            label = str(themes[index].get('name') or '?')
            mark = status(screen, themes[index], here) or own_mark(screen, themes[index], own, short=True)
            if mark:
                label = f"{label} ({mark})"
            cautodartsmenu.button(screen, rect, label, index == selected and focus == 'list')
            if index == selected and focus != 'list':
                cshapes.rect(screen.screen, screen.colorset['menu-selected'], rect, 3, border_radius=int(rect.height / 4))
            zones[('theme', index)] = tuple(rect)
        # On the right : its capture, what is known of it
        area = pygame.Rect(int(6.0 * unit_x), int(3.0 * unit_y), int(9.5 * unit_x), int(7.6 * unit_y))
        path = captures.path(theme, capture)
        waited = None
        if path is not None:
            key = (path, area.size)
            if key not in shown:
                if len(shown) > 12:
                    shown.clear()
                shown[key] = cthemehub.picture(path, area.size)
            image = shown[key]
        else:
            image = None
        if animated and preview.draw():
            pass
        elif image is not None:
            screen.blit(image, image.get_rect(center=area.center))
        else:
            # No address (a theme of this borne not online) or not read : unavailable
            unavailable = capture > len(theme.get('capture_urls') or []) or captures.file(theme, capture) in captures.failed
            waited = None if unavailable or path is not None else captures.file(theme, capture)
            waiting = 'hub-capture-unavailable' if unavailable else 'hub-capture-loading'
            cmenueditor.paragraph(screen, translate(screen, waiting), area, white)
        zones['previous'] = (area.x, area.y, area.width // 2, area.height)
        zones['next'] = (area.centerx, area.y, area.width - area.width // 2, area.height)
        line = int(0.55 * unit_y)
        info, mark = details(screen, theme, here)
        mine_mark = own_mark(screen, theme, own)
        if mine_mark:
            mark = f"{mark} - {mine_mark}" if mark else mine_mark
        screen.blit_text(f"< {number} / {count} >", area.x, area.bottom + int(0.1 * unit_y), area.width, line,
                         white)
        screen.blit_text(info, area.x, area.bottom + int(0.75 * unit_y), area.width, line, white)
        if mark:
            screen.blit_text(mark, area.x, area.bottom + int(1.35 * unit_y), area.width, line, screen.colorset['menu-ok'])
        rect = pygame.Rect(int(8.75 * unit_x), int(12.4 * unit_y), int(4.0 * unit_x), int(1.0 * unit_y))
        # A theme of this borne not online (waiting, refused) : nothing to download
        cautodartsmenu.button(screen, rect, translate(screen, 'hub-download-button'), focus == 'download',
                              greyed=bool(theme.get('own_only')))
        if not theme.get('own_only'):
            zones['download'] = tuple(rect)
        if theme.get('id') in own:
            delete_rect = pygame.Rect(int(12.95 * unit_x), int(12.4 * unit_y), int(2.75 * unit_x), int(1.0 * unit_y))
            cautodartsmenu.button(screen, delete_rect, translate(screen, 'hub-remove-button'), focus == 'delete')
            zones['delete'] = tuple(delete_rect)
        screen.blit_text(translate(screen, 'hub-catalog-help'), 0, int(13.6 * unit_y), screen.res['x'], int(0.5 * unit_y),
                         white)
        zones['back'] = screen.display_button(focus == 'back', 'back', special='escape')
        screen.update_screen()

        key = wait_input(screen, theme, (animated, count, waited), turned, preview, area)
        if key is None or key == 'resize':
            # Nothing pressed : the next view after a while
            if count > 1 and (preview.seen(turned) if animated and preview.offered(theme) else time.time() - turned >= TURN):
                number = number % count + 1
                turned = time.time()
            continue
        clicked = screen.is_clicked(zones, key)
        if clicked is not False and clicked is not None:
            if isinstance(clicked, tuple):
                # A theme touched : chosen ; touched again : Télécharger chosen (as Valider)
                focus = 'download' if clicked[1] == selected else 'list'
                if clicked[1] != selected:
                    selected, number, turned = clicked[1], 1, time.time()
                continue
            if clicked in ('previous', 'next'):
                key = 'left' if clicked == 'previous' else 'right'
            else:
                focus, key = clicked, 'enter'
        if key in ESCAPE_KEYS or key == 'escape':
            return
        if key in WHEEL:
            # The wheel of a knob : the themes, then Retour, then Télécharger (and round again)
            places = [('list', index) for index in range(len(themes))] + [('back', None), ('download', None)]
            if theme.get('id') in own:
                places.append(('delete', None))
            here_at = places.index(('list', selected)) if focus == 'list' else places.index((focus, None))
            focus, index = places[(here_at + WHEEL[key]) % len(places)]
            if focus == 'list' and index != selected:
                selected, number, turned = index, 1, time.time()
        elif key in LEFT_KEYS + RIGHT_KEYS and focus != 'list':
            # The buttons at the bottom : from one to the next as drawn (Retour, Télécharger,
            # Supprimer), round again ; the captures changed in the list only
            buttons = sorted((name for name in ('back', 'download', 'delete') if name in zones), key=lambda name: zones[name][0])
            if buttons:
                at = buttons.index(focus) if focus in buttons else 0
                focus = buttons[(at + (1 if key in RIGHT_KEYS else -1)) % len(buttons)]
        elif key in LEFT_KEYS:
            number = (number - 2) % count + 1
            turned = time.time()
        elif key in RIGHT_KEYS:
            number = number % count + 1
            turned = time.time()
        elif key in DOWN_KEYS:
            # The list, then the buttons at the bottom, then the top of the list again
            if focus == 'list' and selected + 1 < len(themes):
                selected, number, turned = selected + 1, 1, time.time()
            elif focus == 'list':
                focus = bottom_button(zones)
            else:
                focus = 'list'
                if selected != 0:
                    selected, number, turned = 0, 1, time.time()
        elif key in UP_KEYS:
            # The buttons at the bottom : back to the theme they are for ; the top of the list :
            # the buttons at the bottom
            if focus != 'list':
                focus = 'list'
            elif selected > 0:
                selected, number, turned = selected - 1, 1, time.time()
            else:
                focus = bottom_button(zones)
        elif key in ENTER_KEYS + ['space']:
            if focus == 'back':
                return
            if focus == 'list':
                # Valider on a theme : Télécharger chosen (one more Valider downloads it)
                focus = 'download'
                continue
            preview.stop()
            turned = time.time()
            if focus == 'delete':
                if theme.get('id') in own and remove(screen, theme):
                    own.pop(theme.get('id'), None)
                    themes = [item for item in themes if item.get('id') != theme.get('id')]
                    if not themes:
                        return
                    selected, number, focus = min(selected, len(themes) - 1), 1, 'list'
                continue
            if theme.get('own_only'):
                continue
            take(screen, theme)
            here = installed(screen, themes)
            turned = time.time()
