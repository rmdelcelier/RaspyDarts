"""
The font of the game, for the screens drawn without the Screen (the trophies) : the Screen gives
it (include/cscreen.py, use_chosen_font). The font of all the texts (Font) : it writes « (robot) » after
a name as a small robot, and the accounts of an online game by the name they show (show_names)
"""
import re

import pygame

path = None

# The robots of the online games : « (robot) » in their name, kept by the server for them alone. The name
# itself never changes (sent, compared) : only what is drawn. Not after a quote (« (robot) » said as a word)
ROBOT = ' (robot)'
ROBOT_MARK = re.compile(r'(?<=[^\s«"“„]) \(robot\)', re.IGNORECASE)
# The robot, in 24 x 24 : (left, top, width, height, rounding) of its parts, then of its holes
ROBOT_PARTS = ((11, 0, 2, 6, 0), (10, 0, 4, 3, 1), (2, 6, 20, 17, 5), (0, 11, 24, 7, 2))
ROBOT_HOLES = ((6, 11, 4, 4, 2), (14, 11, 4, 4, 2), (7, 18, 10, 2, 1))


# The names shown in the online game being played or waited : {pseudo : name} (include/conlinenames.py)
_names = {}
_names_mark = None


def show_names(names):
    '''
    The accounts of the online game written by the name they show, {} : none any more. True : changed
    (the sizes of texts computed before are no longer right)
    '''
    global _names, _names_mark    # pylint: disable=global-statement
    if names == _names:
        return False
    # In a sentence only a pseudo which cannot be a word (« Max », « Score ») : a digit, _, - or a capital inside.
    # Not between brackets : the pseudo said after a name shared by two players
    clear = [name for name in names if re.search(r'[0-9_-]|[a-z][A-Z]', name)]
    marks = '|'.join(re.escape(form) for name in sorted(clear, key=len, reverse=True) for form in dict.fromkeys((name, name.upper())))
    _names, _names_mark = dict(names), re.compile(rf'(?<![\w(-])(?:{marks})(?![\w-])') if marks else None
    return True


def with_names(text):
    '''
    A text with the names shown instead of the pseudos
    '''
    names, mark = _names, _names_mark
    if not names or not isinstance(text, str):
        return text
    if text in names:
        return names[text]
    if mark is None:
        return text
    upper = {name.upper(): shown.upper() for name, shown in names.items()}
    return mark.sub(lambda found: names.get(found.group()) or upper.get(found.group()) or found.group(), text)


def robot_icon(size, color):
    '''
    The small robot, size pixels high, in the colour of the text (transparent around)
    '''
    scale = max(1, -(-4 * size // 24))
    clear, solid = (*tuple(color)[:3], 0), (*tuple(color)[:3], 255)
    big = pygame.Surface((24 * scale, 24 * scale), pygame.SRCALPHA)
    big.fill(clear)
    for parts, ink in ((ROBOT_PARTS, solid), (ROBOT_HOLES, clear)):
        for left, top, width, height, rounding in parts:
            pygame.draw.rect(big, ink, (left * scale, top * scale, width * scale, height * scale), border_radius=rounding * scale)
    return pygame.transform.smoothscale(big, (size, size))


class Font(pygame.font.Font):
    '''
    pygame.font.Font, « Lou (robot) » written with a small robot after the name, as high as its letters.
    Too small to be recognised : the text kept
    '''
    SMALLEST = 9

    def robot_size(self):
        ''' The height of the robot, the space before it '''
        height = int(self.get_ascent() * 0.8)
        return (height, max(2, height // 4)) if height >= self.SMALLEST else (0, 0)

    def size(self, text):
        text = with_names(text)
        found = ROBOT_MARK.findall(text) if isinstance(text, str) and '(' in text else None
        height, space = self.robot_size() if found else (0, 0)
        if not height:
            return super().size(text)
        pieces = [super(Font, self).size(piece) for piece in ROBOT_MARK.split(text) if piece]
        return sum(width for width, _height in pieces) + len(found) * (height + space), max(size[1] for size in pieces)

    def render(self, text, antialias, color, background=None, *more):
        text = with_names(text)
        found = isinstance(text, str) and '(' in text and ROBOT_MARK.search(text)
        height, space = self.robot_size() if found else (0, 0)
        if not height:
            return super().render(text, antialias, color, background, *more)
        shown = pygame.Surface(self.size(text), pygame.SRCALPHA)
        shown.fill(background if background is not None else (*tuple(pygame.Color(color))[:3], 0))
        icon = robot_icon(height, pygame.Color(color))
        left = 0
        for index, piece in enumerate(ROBOT_MARK.split(text)):
            if index:
                shown.blit(icon, (left + space, self.get_ascent() - height))
                left += space + height
            if piece:
                picture = super().render(piece, antialias, color)
                # (copied as it is on a clear ground : its smooth edges kept)
                shown.blit(picture, (left, 0), special_flags=0 if background is not None else pygame.BLEND_RGBA_MAX)
                left += picture.get_width()
        return shown


def cut(text, fits, end='...'):
    '''
    A text too long cut at its end until it fits (fits : said of a text), a robot always said to be one
    '''
    text = with_names(text)
    mark = ROBOT if ROBOT_MARK.search(text) and text.casefold().endswith(ROBOT) else ''
    text = text[:len(text) - len(mark)]
    while text and not fits(text + end + mark):
        text = text[:-1]
    # (cut in the middle of the mark of another robot)
    whole = re.sub(r' \((r(o(b(ot?)?)?)?)?$', '', text, flags=re.IGNORECASE)
    return whole + end + mark


def font(size, bold=False):    # pylint: disable=unused-argument
    '''
    The font of the game at this size. bold : kept for the callers, not applied : the bold made by
    pygame (set_bold) thickens the strokes of the font of the theme until it is not recognised
    (CompactaBT, condensed : Trophées et progression looked written in another font)
    '''
    return Font(path, int(size))
