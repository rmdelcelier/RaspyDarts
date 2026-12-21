'''
The options imposed by a match of a tournament of RaspyHub (options_free false : the tournament gives its game, all
its options of rules and its sets ; include/craspyhub.py tournament_matches). The match chosen in Qui joue ?
(include/cplayersscreen.py choose_match) is screen.tournament_match : {'options', 'sets', 'game', ...}. Those
options are set on the game and locked on the screens of the options (include/coptionschoice.py, the journey,
the classic one) ; the sets locked on the screen of the players. The options of the look (theme, display...) stay
free : the tournament does not give them.
'''


def imposed(screen, game=None):
    '''
    {option: value} imposed by the match chosen (for this game : its file name, Ho_One), else None
    '''
    match = getattr(screen, 'tournament_match', None)
    if not match or not isinstance(match.get('options'), dict):
        return None
    if game is not None and match.get('game') != str(game).replace(' ', '_'):
        return None
    return match['options']


def imposed_sets(screen):
    ''' The sets imposed by the match chosen, else None '''
    match = getattr(screen, 'tournament_match', None)
    if not match or not isinstance(match.get('options'), dict):
        return None
    try:
        return int(match.get('sets'))
    except (TypeError, ValueError):
        return None


def converted(value, current):
    ''' A value of RaspyHub (JSON) of the type the game has for this option '''
    if isinstance(current, bool):
        if isinstance(value, str):
            return value.strip().lower() in ('true', '1', 'yes', 'on')
        return bool(value)
    if isinstance(current, int):
        try:
            return int(float(str(value)))
        except ValueError:
            return current
    if isinstance(current, float):
        try:
            return float(str(value))
        except ValueError:
            return current
    if isinstance(value, bool):
        return value
    return str(value) if isinstance(current, str) and not isinstance(value, str) else value


def apply(screen, game, options):
    '''
    The options imposed set on the options of the game (a dict, changed) ; screen.locked_options : their names
    (the screens of the options do not change them). The names locked
    '''
    wanted = imposed(screen, game)
    locked = set()
    if wanted and isinstance(options, dict):
        for name, value in wanted.items():
            if name in options:
                options[name] = converted(value, options[name])
                locked.add(name)
    screen.locked_options = locked
    return locked


def is_locked(screen, name):
    ''' This option is imposed by the tournament (not to be changed) '''
    return name in (getattr(screen, 'locked_options', None) or ())


def refuse(screen):
    ''' An option or the sets imposed : said, nothing changed '''
    screen.message([screen.lang.translate('tournament-imposed')], 1500, None, 'middle', 'big')


def played(options):
    '''
    The options of a game as RaspyHub takes them (POST /games : the options played) : JSON values only
    '''
    kept = {}
    for name, value in (options or {}).items():
        if isinstance(value, (bool, int, float, str)) or value is None:
            kept[str(name)] = value
    return kept


def draw_lock(surface, center, size, colour):
    '''
    A small padlock (the place of the arrows of an option imposed) : center (x, y), size its height in pixels
    '''
    import pygame    # pylint: disable=import-outside-toplevel
    from include import cshapes    # pylint: disable=import-outside-toplevel
    x, y = int(center[0]), int(center[1])
    size = max(8, int(size))
    width = max(2, size // 9)
    body = pygame.Rect(0, 0, int(size * 0.72), int(size * 0.52))
    body.midbottom = (x, y + size // 2)
    shackle = pygame.Rect(0, 0, int(size * 0.48), int(size * 0.62))
    shackle.midbottom = (x, body.y + int(size * 0.18))
    pygame.draw.arc(surface, colour, shackle, 0, 3.1416, width)
    pygame.draw.line(surface, colour, (shackle.x + width // 2, shackle.centery), (shackle.x + width // 2, body.y), width)
    pygame.draw.line(surface, colour, (shackle.right - 1 - width // 2, shackle.centery), (shackle.right - 1 - width // 2, body.y), width)
    cshapes.rect(surface, colour, body, border_radius=max(1, size // 10))
