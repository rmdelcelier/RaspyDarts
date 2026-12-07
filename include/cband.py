'''
A portrait screen : the games without the display « Moderne » drawn in a band 16:9 across the
middle of the screen. Their screens are made for landscape : in the band they keep their look,
where the whole portrait screen squeezed them (texts over each other, boxes cut).

The game draws on a surface of the size of the band (display.screen, display.res), as on a
landscape screen ; what is sent to the screen (pygame.display.update and flip, whoever calls them)
is laid on the band first. Around it : the background of the theme, darkened. The touches and the
clicks are moved into the band (to_band).
'''
import pygame

# (the band : its surface, its place on the screen, what it replaced)
STATE = None
_UPDATE = pygame.display.update
_FLIP = pygame.display.flip
# Around the band : the background darkened this much (0-255)
VEIL = 150


def active():
    return STATE is not None


def offset():
    ''' Where the band starts on the screen '''
    return STATE['rect'].topleft if STATE is not None else (0, 0)


def to_band(position):
    ''' A place on the screen (a click, a touch) : the same place in the band '''
    if STATE is None or position is None:
        return position
    left, top = STATE['rect'].topleft
    return (position[0] - left, position[1] - top)


def _rects(args):
    ''' The rectangles given to pygame.display.update : None for the whole band '''
    if not args or args[0] is None:
        return None
    value = args[0] if len(args) == 1 else args
    if isinstance(value, pygame.Rect) or (isinstance(value, (tuple, list)) and len(value) == 4
                                          and all(isinstance(item, (int, float)) for item in value)):
        value = [value]
    rects = []
    for item in value:
        if item is not None:
            try:
                rects.append(pygame.Rect(item))
            except TypeError:
                pass
    return rects


def _update(*args):
    ''' pygame.display.update while the band is shown : the band laid on the screen, then sent '''
    state = STATE
    if state is None:
        return _UPDATE(*args)
    band, real, place = state['surface'], state['real'], state['rect']
    whole = band.get_rect()
    rects = _rects(args)
    if rects is None:
        real.blit(band, place.topleft)
        return _UPDATE(place)
    sent = []
    for rect in rects:
        rect = rect.clip(whole)
        if rect.width and rect.height:
            real.blit(band, rect.move(place.topleft), rect)
            sent.append(rect.move(place.topleft))
    return _UPDATE(sent) if sent else None


def _flip():
    return _update()


def enter(display):
    '''
    The band 16:9 for the game which starts (a portrait screen only) : display.screen and
    display.res become those of the band. True : entered now
    '''
    global STATE    # pylint: disable=global-statement
    if STATE is not None or not display.portrait():
        return False
    real = display.screen
    width, height = real.get_size()
    band_height = width * 9 // 16
    place = pygame.Rect(0, (height - band_height) // 2, width, band_height)
    # Around the band : the background of the theme (the band is drawn over it by the game)
    try:
        display.paint_background()
    except Exception:    # pylint: disable=broad-except
        real.fill((0, 0, 0))
    veil = pygame.Surface((width, height), pygame.SRCALPHA)
    veil.fill((0, 0, 0, VEIL))
    real.blit(veil, (0, 0))
    pygame.draw.line(real, (90, 90, 100), (0, place.top - 2), (width, place.top - 2), 2)
    pygame.draw.line(real, (90, 90, 100), (0, place.bottom + 1), (width, place.bottom + 1), 2)
    surface = pygame.Surface(place.size, 0, real).convert(real)
    surface.blit(real, (0, 0), place)
    STATE = {'surface': surface, 'real': real, 'rect': place, 'size': (width, height)}
    pygame.display.update = _update
    pygame.display.flip = _flip
    display.screen = surface
    display.init_resolution(place.size)
    _FLIP()
    display.logs.info(f"Portrait : the game drawn in a band of {place.width}x{place.height} at {place.top}")
    return True


def leave(display):
    ''' The whole screen given back (the game ended) '''
    global STATE    # pylint: disable=global-statement
    state = STATE
    if state is None:
        return
    STATE = None
    pygame.display.update = _UPDATE
    pygame.display.flip = _FLIP
    display.screen = state['real']
    display.init_resolution(state['size'])
