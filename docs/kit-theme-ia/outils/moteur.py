"""
Placement des boutons : code de RaspyDarts (include/cmenustyle.py, include/cmenus.py), copié par
docs/generer_kit_theme.py. Ne pas modifier.
"""
import math


STYLE_DEFAULTS = {
    'shape': 'rounded',
    'radius': 0.25,
    'background': {'color': 'menu-buttons', 'image': None, 'fit': 'stretch', 'position': 'center',
                   'offset': [0, 0], 'size': [1.0, 1.0], 'opacity': 1.0, 'slice': 12},
    'border': {'width': 0, 'color': 'menu-border'},
    'shadow': False,
    'text': {'font': None, 'size': '4.5%', 'color': 'menu-text', 'align': 'center', 'position': 'center',
             'offset': [0, 0], 'shadow': False, 'bold': False},
    'icon': {'position': 'left', 'size': 0.7, 'fit': 'contain'},
    'selected': {'background': {'color': 'menu-selected'}, 'text': {'color': 'menu-text-white'}},
    'disabled': {'background': {'color': '#808080'}, 'text': {'color': '#C0C0C0'}},
    'pressed': {'scale': 0.96},
}


LAYOUT_DEFAULTS = {
    'list': {'area': {'x': '25%', 'y': '18%', 'width': '50%', 'height': '72%'}, 'columns': 1,
             'button_size': {'width': 1.0, 'height': '9%'}},
    'grid': {'area': {'x': '10%', 'y': '18%', 'width': '80%', 'height': '72%'}, 'columns': 3,
             'button_size': {'width': 1.0, 'height': '9%'}},
    # Cards (Type de jeu, drawn by include/cchoice.py) : here for the editor of the screens, in a row
    'cards': {'area': {'x': '5%', 'y': '21%', 'width': '90%', 'height': '59%'}, 'columns': 4,
              'button_size': {'width': 1.0, 'height': '59%'}},
    'tiles': {'area': {'x': '10%', 'y': '18%', 'width': '80%', 'height': '72%'}, 'columns': 3,
              'button_size': {'width': 1.0, 'height': None}},
}


GAP_DEFAULT = {'x': '2%', 'y': '1.5%'}


ANCHORS = {'top_left': (0, 0), 'top_right': (1, 0), 'bottom_left': (0, 1), 'bottom_right': (1, 1),
           'center': (0.5, 0.5), 'top': (0.5, 0), 'bottom': (0.5, 1), 'left': (0, 0.5), 'right': (1, 0.5)}


SUBCELLS = 12


def merge(base, top):
    '''
    The values of top over those of base, dictionaries key by key
    '''
    if not isinstance(base, dict) or not isinstance(top, dict):
        return top if top is not None else base
    result = dict(base)
    for key, value in top.items():
        result[key] = merge(result.get(key), value) if isinstance(value, dict) else value
    return result


class Units:
    '''
    Values of a file in pixels of the screen (section 4) : fractions of the screen, or
    pixels of a reference resolution, or percentages ('50%'). Rounded once
    '''

    def __init__(self, screen_size, resolution=None):
        self.width, self.height = screen_size
        self.reference = resolution if isinstance(resolution, (list, tuple)) and len(resolution) == 2 else None

    def length(self, value, axis):
        '''
        A position or a size along x or y, in pixels (a float : rounded by the caller)
        '''
        size = self.width if axis == 'x' else self.height
        if isinstance(value, str) and value.strip().endswith('%'):
            return float(value.strip()[:-1]) / 100 * size
        value = float(value or 0)
        if self.reference is not None:
            return value * size / (self.reference[0] if axis == 'x' else self.reference[1])
        return value * size

    def text(self, value):
        '''
        Size of a text : a part of the height of the screen, or pixels of the reference
        '''
        return max(1, int(round(self.length(value, 'y'))))


def round_half_up(value):
    '''
    Rounding of the rules of placement (0.5 goes up), the same in JavaScript (Math.round)
    '''
    return int(math.floor(value + 0.5))


def zones_of(menu, buttons):
    """
    The zones of buttons of a menu (section 7.4) : its own layout (name ''), then those of
    zones: {name: {layout, area, columns...}}, with the indexes (from 1) of their buttons
    (zone: name ; none or unknown : the first zone). Buttons placed freely are in none
    """
    extra = menu.get('zones') if isinstance(menu.get('zones'), dict) else {}
    extra = {str(name): zone for name, zone in extra.items() if isinstance(zone, dict)}
    members = {name: [] for name in [''] + list(extra)}
    for index, button in enumerate(buttons, 1):
        if button.get('place'):
            continue
        name = str(button.get('zone') or '')
        members[name if name in members else ''].append(index)
    return [('', menu, members[''])] + [(name, zone, members[name]) for name, zone in extra.items()]


def layout(menu, buttons, screen_size, resolution=None, selected=1):
    """
    Rectangles (x, y, width, height) of the buttons of a menu (section 12) : those of each zone
    of buttons, page of the selected button only, then those placed freely.
    Returns ({index : rect}, page, pages) ; index from 1 in the order of buttons ; page and
    pages : those of the zone of the selected button (the first zone otherwise)
    """
    units = Units(screen_size, resolution)
    rects, page, pages = {}, 0, 0
    for name, zone, members in zones_of(menu, buttons):
        found, zone_page, zone_pages = layout_zone(zone, buttons, members, units, selected)
        rects.update(found)
        if name == '' or selected in members:
            page, pages = zone_page, zone_pages

    for index, button in enumerate(buttons, 1):
        place = button.get('place')
        if not isinstance(place, dict):
            continue
        rects[index] = place_rect(place, units)
    return rects, page, pages


def place_rect(place, units):
    '''
    The rect of a free placement (section 7.5) : (x, y, width, height) in pixels
    '''
    width = units.length(place.get('width', '10%'), 'x')
    height = units.length(place.get('height', '8%'), 'y')
    anchor = ANCHORS.get(str(place.get('anchor') or 'top_left'), (0, 0))
    pos_x = units.length(place.get('x', 0), 'x') - anchor[0] * width
    pos_y = units.length(place.get('y', 0), 'y') - anchor[1] * height
    return (round_half_up(pos_x), round_half_up(pos_y), round_half_up(width), round_half_up(height))


def layout_zone(menu, buttons, flowing, units, selected=1):
    """
    Rectangles of the buttons of one zone (flowing : their indexes) : ({index : rect}, page, pages)
    """
    kind = str(menu.get('layout') or 'list')
    defaults = LAYOUT_DEFAULTS.get(kind, LAYOUT_DEFAULTS['list'])
    area = merge(defaults['area'], menu.get('area') or {})
    columns = max(1, int(menu.get('columns') or defaults['columns']))
    size = merge(defaults['button_size'], menu.get('button_size') or {})
    gap = merge(GAP_DEFAULT, menu.get('gap') or {})

    area_x, area_y = units.length(area['x'], 'x'), units.length(area['y'], 'y')
    area_w, area_h = units.length(area['width'], 'x'), units.length(area['height'], 'y')
    gap_x, gap_y = units.length(gap['x'], 'x'), units.length(gap['y'], 'y')
    column_w = (area_w - (columns - 1) * gap_x) / columns
    button_w = float(size['width']) * column_w

    if size.get('height') is not None:
        button_h = units.length(size['height'], 'y')
    else:
        # Square tiles : as large as all their rows hold in the area (3 rows at least, then pages)
        needed = max(1, min(3, math.ceil(len(flowing) / columns)))
        button_w = button_h = min(button_w, (area_h - (needed - 1) * gap_y) / needed)
    # Cells of the grid (section 12), in parts of a column (SUBCELLS) : each button takes
    # span.columns x span.rows cells (1 x 1 by default ; 0.5 : half a column), in the first
    # free place in reading order ; wider than the columns : as many as there are, the button
    # wider and centred on them. A button with a cell of its own (cell: {row, column}, from
    # 0) takes it first ; an empty row stays (a space wanted) ; space_left : an empty space
    # on its left, in parts of a column, taken with its cells
    total = columns * SUBCELLS
    cells, taken = {}, set()

    def size_of(index):
        span = buttons[index - 1].get('span') or {}
        span = span if isinstance(span, dict) else {}
        wide = max(1, round_half_up(float(span.get('columns') or 1) * SUBCELLS))
        high = max(1, int(span.get('rows') or 1))
        left = max(0, round_half_up(float(buttons[index - 1].get('space_left') or 0) * SUBCELLS))
        return wide, high, min(wide + left, total), left

    def free(row, start, width, high):
        wanted = {(row + r, start + c) for r in range(high) for c in range(width)}
        return None if wanted & taken else wanted

    for index in flowing:
        cell = buttons[index - 1].get('cell')
        if not isinstance(cell, dict):
            continue
        wide, high, width, left = size_of(index)
        row = max(0, int(cell.get('row') or 0))
        start = min(max(0, round_half_up(float(cell.get('column') or 0) * SUBCELLS)), total - width)
        wanted = free(row, start, width, high)
        if wanted:
            cells[index] = (row, start, width, high, wide, left)
            taken |= wanted
    for index in flowing:
        wide, high, width, left = size_of(index)
        # A button starts on its own steps : a whole column at the start of a column, a half
        # at a half...
        step = SUBCELLS if width % SUBCELLS == 0 else math.gcd(width, SUBCELLS)
        row = 0
        while index not in cells:
            for start in range(0, total - width + 1, step):
                wanted = free(row, start, width, high)
                if wanted:
                    cells[index] = (row, start, width, high, wide, left)
                    taken |= wanted
                    break
            row += 1
    count = max([cell[0] + cell[3] for cell in cells.values()] or [0])
    rows = [[index for index in flowing if cells[index][0] == row] for row in range(count)]
    # Rows tied by a button on several rows stay on the same page
    blocks, end_row = [], -1
    for row in range(count):
        if row > end_row:
            blocks.append([])
        blocks[-1].append(row)
        end_row = max([end_row] + [cells[index][0] + cells[index][3] - 1 for index in rows[row]])

    def space_of(row):
        return sum(float(buttons[index - 1].get('space_before', 0) or 0) for index in rows[row]) * button_h

    def span_width(width):
        # Width of cells : whole columns with their gaps, or parts of a column
        if width % SUBCELLS == 0:
            whole = width // SUBCELLS
            return whole * column_w + (whole - 1) * gap_x
        return width * (column_w + gap_x) / SUBCELLS - gap_x

    # One screen (overflow: fit, by default) : rows which do not hold in the area make the
    # buttons smaller (never larger), all on the screen ; never a second page (a button added
    # to a full menu by a newer version...). overflow: pages / scroll : as before
    overflow = str(menu.get('overflow') or 'fit')
    if overflow == 'fit' and count:
        spaces = sum(float(buttons[index - 1].get('space_before', 0) or 0) for row in range(count) for index in rows[row])
        fitting = max(1.0, (area_h - (count - 1) * gap_y) / (count + spaces))
        if fitting < button_h:
            if size.get('height') is None:
                # Square tiles stay square
                button_w = min(button_w, fitting)
            button_h = fitting

    # Rows of each page : as many as the area holds (space_before included)
    pages, page_rows, used_h = [], [], 0.0
    for block in blocks:
        height = sum(space_of(row) for row in block) + len(block) * button_h + (len(block) - 1) * gap_y
        if page_rows and used_h + height + gap_y > area_h + 0.5:
            pages.append(page_rows)
            page_rows, used_h = [], 0.0
        used_h += height + (gap_y if page_rows else 0)
        page_rows.extend(block)
    if page_rows:
        pages.append(page_rows)
    if overflow in ('scroll', 'fit'):
        pages = [sum(pages, [])] if pages else []

    page = 0
    for number, rows_of_page in enumerate(pages):
        if any(selected in rows[row] for row in rows_of_page):
            page = number

    rects = {}
    if pages:
        rows_of_page = pages[page]
        # Above each row : its space_before, and a gap after the first row
        heights = [space_of(row) + (gap_y if position else 0) for position, row in enumerate(rows_of_page)]
        block_h = sum(heights) + len(rows_of_page) * button_h
        top = area_y + ((area_h - block_h) / 2 if str(menu.get('align') or 'center') == 'center' else 0)
        if overflow == 'scroll' and block_h > area_h:
            # The selected button stays in the area
            row_of = next((position for position, row in enumerate(rows_of_page) if selected in rows[row]), 0)
            selected_bottom = sum(heights[:row_of + 1]) + (row_of + 1) * button_h
            top = area_y - max(0, selected_bottom - area_h)
        tops, pos_y = {}, top
        for position, row in enumerate(rows_of_page):
            pos_y += heights[position]
            tops[row] = pos_y
            pos_y += button_h
        for row in rows_of_page:
            # A row of buttons on one row each (none in a cell of its own), filled from the
            # left : centred in the area (a last row not full too, a button of 2/3...)
            alone = all(cells[index][3] == 1 and not isinstance(buttons[index - 1].get('cell'), dict) for index in rows[row]) and \
                not any(cells[other][0] < row < cells[other][0] + cells[other][3] for other in flowing)
            ordered = sorted(rows[row], key=lambda index: cells[index][1])
            starts = [sum(cells[index][2] for index in ordered[:position]) for position in range(len(ordered))]
            used = sum(cells[index][2] for index in ordered) if alone and [cells[index][1] for index in ordered] == starts else total
            if used % SUBCELLS == 0:
                filled = used // SUBCELLS
                left = area_x + (area_w - (filled * column_w + (filled - 1) * gap_x)) / 2
            else:
                left = area_x + (total - used) * (column_w + gap_x) / SUBCELLS / 2
            for index in rows[row]:
                _, start, width_cells, high, wide, left_part = cells[index]
                # Its empty space on the left first (the button narrower if the row is full)
                start, width_cells = start + left_part, width_cells - left_part
                if left_part:
                    wide = min(wide, width_cells)
                last = row + high - 1
                bottom = tops[last] + button_h if last in tops else tops[row] + high * button_h + (high - 1) * gap_y
                column, within = divmod(start, SUBCELLS)
                cells_x = left + column * (column_w + gap_x) + within * (column_w + gap_x) / SUBCELLS
                cells_w = span_width(width_cells)
                width = button_w + (wide // SUBCELLS - 1) * (column_w + gap_x) if wide % SUBCELLS == 0 else \
                    span_width(wide) - (column_w - button_w) * wide / SUBCELLS
                pos_x = cells_x + (cells_w - width) / 2
                rects[index] = (round_half_up(pos_x), round_half_up(tops[row]), round_half_up(width),
                                round_half_up(bottom - tops[row]))
    return rects, page, len(pages)


def as_list(value):
    '''
    One value or a list of values : a list
    '''
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


SETTINGS_TABS = (
    ('tab-devices', ('setup-buttons', 'usb-pads', 'coins')),
    ('tab-target', ('setup-card',)),
    ('tab-leds', ('setup-target-leds', 'setup-pinleds', 'setup-leds', 'button-leds', 'setup-couleurs-segments')),
    ('tab-camera', ('setup-cam',)),
    ('tab-tests', ('test-buttons', 'test-target', 'test-toys')),
)


SETTINGS_ALWAYS = ('reset',)


TAB_MARGIN, TAB_GAP, TAB_TOP, TAB_HEIGHT = 1 / 32, 0.01, 0.128, 1 / 16


TAB_SHOWN = {'background': {'color': 'menu-selected'}, 'border': {'width': 3, 'color': 'menu-border'}}


def settings_tab(buttons, tab, resolution=None):
    '''
    The page Paramétrage matériel on the tab number tab : the buttons of the tabs, then those of the
    tab, centred in lines (the size and the look of each one kept, and its place when the theme gives
    one ; one moved on its tab in Modifier les écrans is at its tab_place), then those of every tab,
    at their place. resolution : the one of the file of the menus (pixels of a reference screen) ;
    the places made here are percentages, the same whatever the unit of the file
    '''
    reference = resolution if isinstance(resolution, (list, tuple)) and len(resolution) == 2 else None

    def part(value, axis, default):
        '''A length of the file (a fraction, pixels of the reference, '25%') as a part of the screen'''
        try:
            if isinstance(value, str) and value.strip().endswith('%'):
                return float(value.strip()[:-1]) / 100
            value = float(value)
        except (TypeError, ValueError):
            return default
        return value / float(reference[axis]) if reference else value

    def place(x, y, width, height):
        return {key: f'{value * 100:.3f}%' for key, value in (('x', x), ('y', y), ('width', width), ('height', height))}

    def tidy_lines(rects, tolerance=0.02):
        '''Whether the rectangles (x, y, width, height, ...) make tidy lines, see below'''
        if any(x < -0.001 or x + wide > 1.001 or y + high > 1.001 for x, y, wide, high, _ in rects):
            return False
        for number, (x, y, wide, high, _) in enumerate(rects):
            for x2, y2, wide2, high2, _ in rects[number + 1:]:
                if x < x2 + wide2 and x2 < x + wide and y < y2 + high2 and y2 < y + high:
                    return False
        lines = []
        for rect in sorted(rects, key=lambda rect: rect[1]):
            if lines and abs(lines[-1][0][1] - rect[1]) <= tolerance:
                lines[-1].append(rect)
            else:
                lines.append([rect])
        # A tile alone in its line must be centred (else the lines are a staircase)
        return all(len(line) > 1 or abs(line[0][0] + line[0][2] / 2 - 0.5) <= 0.03 for line in lines)

    named = [name for _, names in SETTINGS_TABS for name in names]
    always = [button for button in buttons if button.get('footer') or button.get('id') in SETTINGS_ALWAYS]
    tiles = [button for button in buttons if button not in always
             and (button.get('id') in SETTINGS_TABS[tab][1] or (tab == 0 and button.get('id') not in named))]
    tiles.sort(key=lambda button: SETTINGS_TABS[tab][1].index(button['id'])
               if button.get('id') in SETTINGS_TABS[tab][1] else len(named))
    shown = []
    # The tiles a theme places itself were made for a page without tabs (its first line at y 0.1546) :
    # those of this tab are moved up together to the first line under the heads of the tabs (each tab
    # on its own : its first line at y 0.245), their lines drawn closer if the last would go below the
    # bottom of the page
    def own_place(button):
        return not isinstance(button.get('tab_place'), dict) and isinstance(button.get('place'), dict) \
            and 'x' in button['place'] and 'y' in button['place']

    own_places = [button['place'] for button in tiles if own_place(button)]
    page_top = min((part(own['y'], 1, 1.0) for own in own_places), default=1.0)
    below_tabs, bottom_free = 0.245, 0.87
    # A theme that already starts under the heads of the tabs (every tab together) is left as it is
    theme_top = min((part(button['place']['y'], 1, 1.0) for button in buttons if button not in always and own_place(button)),
                    default=1.0)
    squeeze = min([1.0] + [(bottom_free - below_tabs - part(own.get('height'), 1, 0.156)) / (part(own['y'], 1, 0.0) - page_top)
                           for own in own_places if part(own['y'], 1, 0.0) > page_top])
    squeeze = max(0.3, squeeze)
    gap = 0.01
    # The heads, side by side across the page, always there and at the same place (not changed in Modifier les écrans)
    head_width = (1 - 2 * TAB_MARGIN - TAB_GAP * (len(SETTINGS_TABS) - 1)) / len(SETTINGS_TABS)
    for number, (label, _) in enumerate(SETTINGS_TABS):
        head = {'id': label, 'action': 'tab', 'text': {'text': label, 'align': 'center'}, 'tab': number, 'shape': 'pill',
                'place': place(TAB_MARGIN + number * (head_width + TAB_GAP), TAB_TOP, head_width, TAB_HEIGHT)}
        if number == tab:
            head.update({key: dict(value) for key, value in TAB_SHOWN.items()})
        else:
            # Chosen as soon as the selection is on it, as the tabs of Paramétrage du jeu
            head['follow'] = True
        shown.append(head)
    # First the tiles with a place (moved in Modifier les écrans, or put by the theme) : the lowest bottom
    # of them tells where the others (no place : added after the theme) go, under them
    fixed = {}
    lowest = 0.0
    theme = {}
    for button in tiles:
        own = button.get('place')
        size = own if isinstance(own, dict) else {}
        wide, high = part(size.get('width'), 0, 0.299), part(size.get('height'), 1, 0.156)
        if isinstance(button.get('tab_place'), dict):
            moved = button['tab_place']
            fixed[id(button)] = moved
            lowest = max(lowest, part(moved.get('y'), 1, 0.0) + part(moved.get('height'), 1, high))
        elif own_place(button):
            y = part(own['y'], 1, 0.0)
            if theme_top < below_tabs:
                y = below_tabs + (y - page_top) * squeeze
            theme[id(button)] = (part(own['x'], 0, 0.0), y, wide, high, own)
    # The places of the theme were made for a page of all the tiles : on a tab, a few of them may be left
    # in a staircase or with holes. They are kept only if they make tidy lines (tiles of a line at the same
    # height, a tile alone in its line centred, none over another, all inside the page) ; if not, the
    # tiles of the tab are arranged here, centred in lines, as for a theme without places
    if tidy_lines(list(theme.values())):
        for button in tiles:
            if id(button) in theme:
                x, y, wide, high, own = theme[id(button)]
                fixed[id(button)] = dict(own, **place(x, y, wide, high))
                lowest = max(lowest, y + high)
    free = [button for button in tiles if id(button) not in fixed]
    per_line = 2 if len(free) in (2, 4) else 3
    # The first line of a tab arranged here at the height of the first line of the others (a theme that
    # places tiles : under the heads of the tabs, or where it starts if it is already lower)
    first_line = (below_tabs if theme_top < below_tabs else theme_top) if theme_top < 1.0 else 0.29
    top = max(first_line, lowest + 2 * gap) if fixed else first_line
    places = dict(fixed)
    for first in range(0, len(free), per_line):
        line = free[first:first + per_line]
        sizes = [button.get('place') if isinstance(button.get('place'), dict) else {} for button in line]
        sizes = [(part(size.get('width'), 0, 0.299), part(size.get('height'), 1, 0.156)) for size in sizes]
        x = 0.5 - (sum(size[0] for size in sizes) + gap * (len(line) - 1)) / 2
        for button, (wide, high) in zip(line, sizes):
            places[id(button)] = place(x, top, wide, high)
            x += wide + gap
        top += max(size[1] for size in sizes) + 2 * gap
    shown += [dict(button, place=places[id(button)]) for button in tiles]
    # Those of every tab without a place (theme without its own) : at the bottom, on the right
    return shown + [button if button.get('footer') or button.get('place') else
                    dict(button, place=place(0.759, 0.892, 0.2, 0.071)) for button in always]


class pygame:
    """ Le peu de pygame.Rect dont les tuiles ont besoin """
    class Rect:
        def __init__(self, x, y=None, width=None, height=None):
            self.x, self.y, self.width, self.height = [int(part) for part in ((x, y, width, height) if y is not None else x)]

        def __iter__(self):
            return iter((self.x, self.y, self.width, self.height))

        right = property(lambda self: self.x + self.width)
        bottom = property(lambda self: self.y + self.height)
        centerx = property(lambda self: self.x + self.width // 2)
        centery = property(lambda self: self.y + self.height // 2)

        @property
        def center(self):
            return self.centerx, self.centery

        @center.setter
        def center(self, place):
            self.x, self.y = place[0] - self.width // 2, place[1] - self.height // 2

        def move(self, x, y=None):
            x, y = (x, y) if y is not None else x
            return pygame.Rect(self.x + x, self.y + y, self.width, self.height)


TILE_COLOURS = {'tile-bg': 'menu-buttons', 'tile-selected': 'menu-selected', 'tile-text': 'menu-text-black',
                'tile-text-selected': 'menu-text-white', 'tile-border': None,
                # The ring around the avatar : Auto = the colour of the player
                'tile-ring': None}


TILE_SHAPES = {'tile-radius': None, 'tile-border-size': 12, 'tile-avatar': 74, 'tile-name': 'Bottom',
               # The name : its height (% of the tile), its width (% of the tile : beyond 100, a long name
               # goes over the edges), moved finely (% of the width, of the height : out of the tile too)
               'tile-name-size': 20, 'tile-name-width': 100, 'tile-name-x': 0, 'tile-name-y': 0,
               # The button to take a player out : its corner, then moved freely (% of the width, of the height),
               # its size (% of the width of the tile)
               'tile-remove': 'TopRight', 'tile-remove-x': 0, 'tile-remove-y': 0, 'tile-remove-size': 20,
               # A round tile (tile-radius 'round') : the circle moved from the middle (% of the width, height)
               'tile-round-x': 0, 'tile-round-y': 0,
               # The ring of the colour of the player around the avatar : its thickness (% of the avatar ; 0 : none)
               'tile-ring-size': 6}


TILE_NAMES = ('Bottom', 'Top', 'Hidden')


TILE_CORNERS = ('TopRight', 'TopLeft', 'BottomRight', 'BottomLeft')


TILE_REFERENCE = 340


TILE_RATIO = 1.28


def colour_of(value):
    '''
    A colour of the Colorset : (r, g, b) or (r, g, b, 0) (Transparente) ; None : none
    '''
    if isinstance(value, (tuple, list)) and len(value) >= 3:
        return tuple(int(part) for part in value[:4])
    return None


def tile_look(values):
    '''
    The look of the tiles from the tags of the Colorset (values : a dict of tags) : the colours
    (Auto : the colour of the menus) and the shapes
    '''
    look = {}
    for tag, fallback in TILE_COLOURS.items():
        look[tag] = colour_of(values.get(tag)) or (colour_of(values.get(fallback)) if fallback else None)
    for tag, default in TILE_SHAPES.items():
        value = values.get(tag)
        if tag == 'tile-name':
            look[tag] = value if value in TILE_NAMES else default
        elif tag == 'tile-remove':
            look[tag] = value if value in TILE_CORNERS else default
        elif tag == 'tile-radius' and value == 'round':
            look[tag] = 'round'
        elif value is None:
            look[tag] = default
        else:
            try:
                look[tag] = int(value)
            except (TypeError, ValueError):
                look[tag] = default
    return look


def tile_layout(rect, look, selected, detail=False):
    '''
    The places in a tile : rounding, border width, avatar (a square), name and detail (the level of a
    robot) ; the name above or under the avatar, or none, moved finely ; the button to take the player
    out (in its corner)
    '''
    # The shape drawn (frame) : the tile, or a perfect circle (round), moved as chosen
    if look['tile-radius'] == 'round':
        side = min(rect.width, rect.height)
        frame = pygame.Rect(0, 0, side, side)
        frame.center = (rect.centerx + int(rect.width * look['tile-round-x'] / 100),
                        rect.centery + int(rect.height * look['tile-round-y'] / 100))
        radius = side // 2
    else:
        frame = pygame.Rect(rect)
        # (None : the rounding of the theme, given by the screen which draws)
        radius = None if look['tile-radius'] is None else int(rect.height * max(0, min(50, look['tile-radius'])) / 100)
    border = max(0, int(look['tile-border-size'] * rect.width / TILE_REFERENCE))
    if selected and border:
        border += max(2, border // 4)
    name_place = look['tile-name']
    share = max(30, min(95, look['tile-avatar'])) / 100
    size = int(min(rect.width * share, rect.height * (0.6 if name_place != 'Hidden' else 0.8) * share / 0.74))
    name_height = int(rect.height * max(5, min(60, look['tile-name-size'])) / 100 * (0.75 if detail else 1))
    detail_height = int(rect.height * 0.1) if detail else 0
    # The place of the name : as wide as the tile (inside its border), or wider (it goes over)
    name_width = max(1, int(rect.width * max(30, min(300, look['tile-name-width'])) / 100) - 2 * border)
    inner = pygame.Rect(rect.centerx - name_width // 2, rect.y, name_width, rect.height)
    # The avatar never out of the tile : as large as the place left by the name allows
    margin = int(rect.height * 0.05) + border
    if name_place == 'Top':
        name = pygame.Rect(inner.x, rect.y + int(rect.height * 0.06), inner.width, name_height)
        detail_rect = pygame.Rect(inner.x, name.bottom, inner.width, detail_height)
        avatar_top = (detail_rect.bottom if detail else name.bottom) + int(rect.height * 0.03)
        size = max(1, min(size, rect.bottom - margin - avatar_top))
        avatar = pygame.Rect(rect.centerx - size // 2, avatar_top, size, size)
    elif name_place == 'Hidden':
        size = max(1, min(size, rect.height - 2 * margin))
        avatar = pygame.Rect(rect.centerx - size // 2, rect.centery - size // 2, size, size)
        name = detail_rect = None
    else:
        top = rect.y + int(rect.height * 0.07)
        size = max(1, min(size, rect.bottom - margin - name_height - detail_height - int(rect.height * 0.04) - top))
        avatar = pygame.Rect(rect.centerx - size // 2, top, size, size)
        name = pygame.Rect(inner.x, avatar.bottom + int(rect.height * 0.04), inner.width, name_height)
        detail_rect = pygame.Rect(inner.x, name.bottom, inner.width, detail_height)
    if name is not None:
        # Moved finely (the detail with it)
        shift = (int(rect.width * look['tile-name-x'] / 100), int(rect.height * look['tile-name-y'] / 100))
        name = name.move(shift)
        detail_rect = detail_rect.move(shift)
    # The button to take the player out, in its corner
    side = max(12, int(rect.width * max(5, min(60, look['tile-remove-size'])) / 100))
    high = int(side * 116 / 145)
    corner = look['tile-remove']
    remove_x = rect.right - side - int(side * 0.2) if corner.endswith('Right') else rect.x + int(side * 0.2)
    remove_y = rect.y + int(side * 0.2) if corner.startswith('Top') else rect.bottom - high - int(side * 0.2)
    remove_x += int(rect.width * look['tile-remove-x'] / 100)
    remove_y += int(rect.height * look['tile-remove-y'] / 100)
    return {'radius': radius, 'frame': frame, 'border': border, 'avatar': avatar, 'name': name,
            'detail': detail_rect if detail else None,
            'remove': pygame.Rect(remove_x, remove_y, side, high)}


def tiles_grid(count, area):
    '''
    The tiles of count items in the area : as large as possible (rects, the last row centred)
    '''
    gap = max(6, int(area.width * 0.012))
    best = None
    for columns in range(2, 9):
        rows = math.ceil(count / columns)
        width = min((area.width - (columns - 1) * gap) / columns,
                    ((area.height - (rows - 1) * gap) / rows) / TILE_RATIO)
        if best is None or width > best[0]:
            best = (width, columns, rows)
    width, columns, rows = int(best[0]), best[1], best[2]
    height = int(width * TILE_RATIO)
    left = area.x + (area.width - (columns * width + (columns - 1) * gap)) // 2
    top = area.y + (area.height - (rows * height + (rows - 1) * gap)) // 2
    rects = []
    for index in range(count):
        row, column = divmod(index, columns)
        shift = (columns - min(columns, count - row * columns)) * (width + gap) // 2
        rects.append(pygame.Rect(left + shift + column * (width + gap), top + row * (height + gap), width, height))
    return rects
