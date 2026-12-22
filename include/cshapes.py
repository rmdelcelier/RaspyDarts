# -*- coding: utf-8 -*-
'''
Shapes with smooth edges (not a staircase), in the place of pygame.draw.circle / polygon / line / rect (rounded) :
the same arguments, so that a call changes by its name only.

Two ways, by where the shape goes :
The shape is drawn 4 to 8 times larger on a small surface, reduced (the edge pixels get a part of
the colour, by how much of them the shape covers), then put in its place : on the screen as well
as on a picture with transparency (SRCALPHA : the pictures kept to be shown again and again). The
colour is in every pixel of the small surface, transparent ones included, so the edge has no dark
fringe. The small image is kept for the next image (the shapes of the screens are the same at
each image) : a shape costs a few hundredths of a millisecond when it is already made (measured on
a Raspberry Pi 4), a few milliseconds the first time. A thin straight line on the screen comes
from pygame.draw.aaline.

Where this would be worse than before, the shape is drawn by pygame.draw as it was : a shape too
small to have an edge to smooth, a colour with transparency on a surface with transparency (it
replaces what is there, an image would add to it), a shape too large for its image to be worth
it, a coordinate that cannot be drawn (16 bits integers).
'''
import collections
import math

import pygame
from pygame import gfxdraw

from include import cplatform

# The largest circle (radius) drawn from an image : beyond, the image costs more than it brings
# (above 160 it is drawn only twice as large, so as not to take the memory of a Pi Zero)
SPRITE_LARGEST = 400
# The largest polygon (pixels, one side) drawn from an image : beyond, the image costs more than it brings
BIG_LARGEST = 400
SCALE = 4
# What the images kept for the next image may take (bytes) : the oldest one goes first
KEPT_BYTES = 24 * 1024 * 1024

KEPT = collections.OrderedDict()
KEPT_SIZE = [0]


# The setting « Bords lisses » (smooth_edges) : auto (smooth, except on a machine too slow for it), yes, no.
# Read once at the start (configure) : what is off is drawn by pygame.draw, as it was before
MODE = ['auto']
ACTIVE = [True]
FASTER = ('Pi 4', 'Pi 400', 'Compute Module 4', 'Pi 5', 'Pi 500', 'Compute Module 5')


def memory_mb():
    '''
    The memory of the machine (MB), 0 if unknown
    '''
    try:
        with open('/proc/meminfo', encoding='utf-8') as meminfo:
            for line in meminfo:
                if line.startswith('MemTotal:'):
                    return int(line.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        pass
    return 0


def limited(model=None, memory=None):
    '''
    A machine too slow to smooth every shape by itself : a Raspberry Pi older than the 4 (the Zero 2 W and
    the 3 : about 3 times slower than a 4, by what was measured), or any machine with less than 700 MB
    '''
    model = cplatform.model() if model is None else model
    memory = memory_mb() if memory is None else memory
    if 'Raspberry' in model and not any(name in model for name in FASTER):
        return True
    return bool(memory and memory < 700)


def wanted(setting, model=None, memory=None):
    '''
    Whether the shapes are smooth for this setting : yes / no, or auto (not on a machine which is limited)
    '''
    setting = str(setting if setting is not None else 'auto').strip().lower()
    if setting in ('yes', 'true', '1', 'on'):
        return True
    if setting in ('no', 'false', '0', 'off'):
        return False
    return not limited(model, memory)


def capsule(surface, color, start, end, radius):
    '''
    A thick stroke with round ends, from start to end (a diagonal or a horizontal one) : what the games'
    marks (the crosses and rings of Cricket and Mickey) were made of, a disc put at each pixel of the path.
    Smooth : one smooth line and its two end discs ; not smooth (or a small radius) : the discs one by one,
    as it was
    '''
    x0, y0 = int(start[0]), int(start[1])
    x1, y1 = int(end[0]), int(end[1])
    steps = max(abs(x1 - x0), abs(y1 - y0))
    if not ACTIVE[0] or steps == 0 or radius < 3 or (transparent(surface) and not solid(color)):
        for index in range(steps + 1):
            pygame.draw.circle(surface, color, (x0 + (x1 - x0) * index // steps if steps else x0, y0 + (y1 - y0) * index // steps if steps else y0), radius, 0)
        return
    line(surface, color, (x0, y0), (x1, y1), 2 * radius)
    circle(surface, color, (x0, y0), radius)
    circle(surface, color, (x1, y1), radius)


def configure(setting):
    '''
    The setting read at the start : smooth shapes or not
    '''
    MODE[0] = str(setting if setting is not None else 'auto')
    ACTIVE[0] = wanted(setting)
    return ACTIVE[0]


def active():
    '''
    Whether the shapes are drawn smooth
    '''
    return ACTIVE[0]


def kept(key, make):
    '''
    The image kept for this key, made (and kept) by make() if there is none
    '''
    sprite = KEPT.get(key)
    if sprite is not None:
        KEPT.move_to_end(key)
        return sprite
    sprite = make()
    KEPT[key] = sprite
    KEPT_SIZE[0] += sprite.get_width() * sprite.get_height() * 4
    while KEPT_SIZE[0] > KEPT_BYTES and len(KEPT) > 1:
        old = KEPT.popitem(last=False)[1]
        KEPT_SIZE[0] -= old.get_width() * old.get_height() * 4
    return sprite


def transparent(surface):
    '''
    Whether the surface has transparency (a picture kept to be shown)
    '''
    return bool(surface.get_flags() & pygame.SRCALPHA)


def solid(color):
    '''
    Whether a colour has no transparency
    '''
    return len(color) < 4 or color[3] == 255


def opaque(color):
    '''
    A colour as pygame.draw reads it on a surface without transparency : its three components
    '''
    return (int(color[0]), int(color[1]), int(color[2]))


def whole(point):
    '''
    A point with integer coordinates
    '''
    return int(round(point[0])), int(round(point[1]))


def reduced(big, size, color):
    '''
    A surface drawn larger, reduced to its size, its colour back to what it was (the reduction
    loses a level or two of every component)
    '''
    sprite = pygame.transform.smoothscale(big, size)
    sprite.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
    sprite.fill(color + (0,), special_flags=pygame.BLEND_RGBA_ADD)
    return sprite


def circle_sprite(radius, width, color):
    '''
    A disc or a ring as a small image with smooth edges (kept : see the top of the file)
    '''
    scale = 8 if radius <= 40 else SCALE if radius <= 160 else 2
    side = 2 * radius + 2
    big = pygame.Surface((side * scale, side * scale), pygame.SRCALPHA, 32)
    big.fill(color + (0,))
    pygame.draw.circle(big, color + (255,), (side * scale // 2, side * scale // 2), radius * scale - scale // 2, width * scale)
    return reduced(big, (side, side), color)


def polygon_sprite(corners, width, color, size):
    '''
    A polygon as a small image with smooth edges, its corners in the image (kept : the shapes of
    the screens are the same at each image)
    '''
    big = pygame.Surface((size[0] * SCALE, size[1] * SCALE), pygame.SRCALPHA, 32)
    big.fill(color + (0,))
    pygame.draw.polygon(big, color + (255,), [(x * SCALE, y * SCALE) for x, y in corners], width * SCALE)
    return reduced(big, size, color)


def drawn_polygon(surface, color, points, width):
    '''
    A polygon put as an image with smooth edges, or None where it is too large for that
    '''
    xs, ys = [point[0] for point in points], [point[1] for point in points]
    margin = width + 2
    left, top = math.floor(min(xs)) - margin, math.floor(min(ys)) - margin
    right, bottom = math.ceil(max(xs)) + margin, math.ceil(max(ys)) + margin
    if right - left > BIG_LARGEST or bottom - top > BIG_LARGEST:
        return None
    # (the corners to a quarter of a pixel : a shape which moves slowly is not made again at each step)
    corners = tuple((round((x - left) * 4) / 4, round((y - top) * 4) / 4) for x, y in points)
    shown = pygame.Rect(left, top, right - left + 1, bottom - top + 1)
    surface.blit(kept(('polygon', corners, width, color), lambda: polygon_sprite(corners, int(width), color, shown.size)), shown.topleft)
    return shown


def circle(surface, color, center, radius, width=0, fresh=False):
    '''
    pygame.draw.circle with smooth edges : a disc (width 0) or a ring of this thickness
    (inward from radius)
    '''
    if not ACTIVE[0]:
        return pygame.draw.circle(surface, color, center, radius, width)
    radius = int(round(radius))
    over = transparent(surface)
    if fresh and over and not solid(color) and 3 <= radius <= SPRITE_LARGEST:
        return fresh_circle(surface, color, center, radius, width)
    if radius < 3 or (over and not solid(color)):
        return pygame.draw.circle(surface, color, center, radius, width)
    color = opaque(color)
    x, y = whole(center)
    try:
        if radius <= SPRITE_LARGEST:
            thick = 0 if width <= 0 or width >= radius else int(width)
            surface.blit(kept(('circle', radius, thick, color), lambda: circle_sprite(radius, thick, color)), (x - radius - 1, y - radius - 1))
        elif not over and (width <= 0 or width >= radius):
            gfxdraw.filled_circle(surface, x, y, radius, color)
            gfxdraw.aacircle(surface, x, y, radius, color)
        else:
            # Too large for an image to be worth it : as pygame.draw makes it
            return pygame.draw.circle(surface, color, center, radius, width)
    except (OverflowError, TypeError, ValueError, pygame.error):
        return pygame.draw.circle(surface, color, center, radius, width)
    return pygame.Rect(x - radius, y - radius, 2 * radius + 1, 2 * radius + 1)


def fresh_circle(surface, color, center, radius, width):
    '''
    A translucent disc or ring on a transparent surface with nothing there yet : see fresh_rect
    '''
    rgb, alpha = opaque(color), max(0, min(255, int(color[3])))
    thick = 0 if width <= 0 or width >= radius else int(width)

    def make():
        sprite = circle_sprite(radius, thick, rgb)
        sprite.fill((255, 255, 255, alpha), special_flags=pygame.BLEND_RGBA_MULT)
        return bare(sprite)
    x, y = whole(center)
    try:
        surface.blit(kept(('circle-fresh', radius, thick, rgb, alpha), make), (x - radius - 1, y - radius - 1), special_flags=pygame.BLEND_RGBA_MAX)
    except (OverflowError, TypeError, ValueError, pygame.error):
        return pygame.draw.circle(surface, color, center, radius, width)
    return pygame.Rect(x - radius, y - radius, 2 * radius + 1, 2 * radius + 1)


def polygon(surface, color, points, width=0):
    '''
    pygame.draw.polygon with smooth edges : filled (width 0), or its outline
    '''
    if not ACTIVE[0] or len(points) < 3 or (transparent(surface) and not solid(color)):
        return pygame.draw.polygon(surface, color, points, width)
    try:
        shown = drawn_polygon(surface, opaque(color), points, max(0, int(width)))
    except (OverflowError, TypeError, ValueError, pygame.error):
        shown = None
    return shown if shown is not None else pygame.draw.polygon(surface, color, points, width)


# The largest rounded rectangle kept as an image (in pixels) : a larger one is made when drawn, not kept
RECT_KEPT = 250000


def rect(surface, color, area, width=0, border_radius=0, fresh=False, **each):
    '''
    pygame.draw.rect with smooth rounded corners : the box (filled, or its outline of this thickness) is
    made by cmenustyle.smooth_box and put in its place, kept for the next image. A rectangle with square
    corners, or of a few pixels, is drawn by pygame.draw as it was
    '''
    box = pygame.Rect(area)
    radius = int(border_radius or 0)
    if each:
        return unequal_rect(surface, color, box, width, radius, each)
    if fresh and transparent(surface) and not solid(color) and ACTIVE[0] and radius >= 3 and box.width >= 6 and box.height >= 6 \
            and width >= 0 and box.width * box.height <= RECT_KEPT:
        return fresh_rect(surface, color, box, width, radius)
    if not ACTIVE[0] or radius < 3 or box.width < 6 or box.height < 6 or width < 0 or (transparent(surface) and not solid(color)):
        return pygame.draw.rect(surface, color, box, width, border_radius=radius)
    color = opaque(color)
    radius = min(radius, box.width // 2, box.height // 2)
    thick = 0 if width <= 0 else int(width)

    def make():
        from include import cmenustyle     # pylint: disable=import-outside-toplevel
        return cmenustyle.smooth_box(box.size, color, radius, thick)
    try:
        if box.width * box.height <= RECT_KEPT:
            surface.blit(kept(('rect', box.size, color, radius, thick), make), box.topleft)
        elif not thick or thick < radius:
            # A large one : a whole sprite would cost more than the rectangle itself, at each image. The
            # straight parts are drawn as they are, only the four corners (small, kept) are smooth
            corners(surface, color, box, radius, thick)
        else:
            surface.blit(make(), box.topleft)
    except (OverflowError, TypeError, ValueError, pygame.error):
        return pygame.draw.rect(surface, color, box, width, border_radius=radius)
    return box


def bare(sprite):
    '''
    A sprite whose transparent pixels have no colour (black) : put with the strongest of both, it leaves
    what is under it untouched where it is transparent
    '''
    cover = pygame.mask.from_surface(sprite, 0).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 255))
    sprite.blit(cover, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return sprite


def fresh_rect(surface, color, box, width, radius):
    '''
    A translucent rectangle on a transparent surface which has nothing there yet (a new layer, a picture
    made to be kept) : its smooth box is put there by taking the strongest of both (what is there stays)
    '''
    color = tuple(int(part) for part in color[:4])
    thick = 0 if width <= 0 else int(width)
    radius = min(radius, box.width // 2, box.height // 2)

    def make():
        from include import cmenustyle     # pylint: disable=import-outside-toplevel
        return bare(cmenustyle.smooth_box(box.size, color, radius, thick))
    try:
        surface.blit(kept(('rect-fresh', box.size, color, radius, thick), make), box.topleft, special_flags=pygame.BLEND_RGBA_MAX)
    except (OverflowError, TypeError, ValueError, pygame.error):
        return pygame.draw.rect(surface, color, box, width, border_radius=radius)
    return box


def unequal_rect(surface, color, box, width, radius, each):
    '''
    A rectangle with a radius for each corner (border_top_left_radius...) : the same box, kept, with smooth
    corners ; drawn by pygame.draw where it is too large, translucent or of corners under 3 pixels
    '''
    names = ('border_top_left_radius', 'border_top_right_radius', 'border_bottom_left_radius', 'border_bottom_right_radius')
    radii = tuple(int(each.get(name, -1)) if each.get(name, -1) >= 0 else radius for name in names)
    if not ACTIVE[0] or max(radii) < 3 or box.width < 6 or box.height < 6 or width < 0 or box.width * box.height > RECT_KEPT or (transparent(surface) and not solid(color)):
        return pygame.draw.rect(surface, color, box, width, border_radius=radius, **each)
    color = opaque(color)
    thick = 0 if width <= 0 else int(width)

    def make():
        from include import cmenustyle     # pylint: disable=import-outside-toplevel
        return cmenustyle.smooth_box(box.size, color, radii, thick)
    try:
        surface.blit(kept(('unequal', box.size, color, radii, thick), make), box.topleft)
    except (OverflowError, TypeError, ValueError, pygame.error):
        return pygame.draw.rect(surface, color, box, width, border_radius=radius, **each)
    return box


def corners(surface, color, box, radius, thick):
    '''
    A large rounded rectangle (filled, or its outline thinner than the radius) : its straight parts by
    pygame.draw, its four corners from one small smooth sprite of the radius
    '''
    def make():
        from include import cmenustyle     # pylint: disable=import-outside-toplevel
        return cmenustyle.smooth_box((2 * radius, 2 * radius), color, radius, thick)
    sprite = kept(('corners', radius, color, thick), make)
    left, top, right, bottom = box.left, box.top, box.right, box.bottom
    if thick:
        for strip in ((left + radius, top, box.width - 2 * radius, thick), (left + radius, bottom - thick, box.width - 2 * radius, thick),
                      (left, top + radius, thick, box.height - 2 * radius), (right - thick, top + radius, thick, box.height - 2 * radius)):
            if strip[2] > 0 and strip[3] > 0:
                surface.fill(color, strip)
    else:
        surface.fill(color, (left + radius, top, box.width - 2 * radius, box.height))
        surface.fill(color, (left, top + radius, radius, box.height - 2 * radius))
        surface.fill(color, (right - radius, top + radius, radius, box.height - 2 * radius))
    for part, place in (((0, 0), (left, top)), ((radius, 0), (right - radius, top)), ((0, radius), (left, bottom - radius)), ((radius, radius), (right - radius, bottom - radius))):
        surface.blit(sprite, place, (part[0], part[1], radius, radius))


def arc(surface, color, area, start, stop, width=1):
    '''
    pygame.draw.arc with smooth edges : the band of the arc (its width inward from the ellipse of the
    rectangle, angles in radians, counterclockwise) is a polygon, drawn by polygon. A full turn is a ring
    '''
    box = pygame.Rect(area)
    width = max(1, int(width))
    if not ACTIVE[0] or box.width < 6 or box.height < 6 or (transparent(surface) and not solid(color)):
        return pygame.draw.arc(surface, color, box, start, stop, width)
    if stop < start:
        stop += 2 * math.pi * (1 + int((start - stop) / (2 * math.pi)))
    if stop - start >= 2 * math.pi:
        if box.width == box.height:
            return circle(surface, color, box.center, box.width // 2, width)
        return pygame.draw.arc(surface, color, box, start, stop, width)
    center_x, center_y = box.left + box.width / 2, box.top + box.height / 2
    outer = (box.width / 2, box.height / 2)
    inner = (max(0.5, outer[0] - width), max(0.5, outer[1] - width))
    steps = max(6, min(90, int((stop - start) * max(outer) / 2)))
    angles = [start + (stop - start) * step / steps for step in range(steps + 1)]
    points = [(center_x + outer[0] * math.cos(angle), center_y - outer[1] * math.sin(angle)) for angle in angles]
    points += [(center_x + inner[0] * math.cos(angle), center_y - inner[1] * math.sin(angle)) for angle in reversed(angles)]
    try:
        shown = drawn_polygon(surface, opaque(color), points, 0)
    except (OverflowError, TypeError, ValueError, pygame.error):
        shown = None
    return shown if shown is not None else pygame.draw.arc(surface, color, box, start, stop, width)


def line(surface, color, start, end, width=1):
    '''
    pygame.draw.line with smooth edges : a smooth rectangle along it (with square ends, as
    pygame.draw makes it)
    '''
    if not ACTIVE[0] or tuple(start) == tuple(end) or start[0] == end[0] or start[1] == end[1] or (transparent(surface) and not solid(color)):
        # (a line along a row or a column of pixels has no staircase to smooth)
        return pygame.draw.line(surface, color, start, end, width)
    if width <= 1 and not transparent(surface):
        return pygame.draw.aaline(surface, opaque(color), start, end)
    length = math.hypot(end[0] - start[0], end[1] - start[1])
    # (a quarter of a pixel less on each side : the smooth edges add it back)
    half = max(0.5, width / 2.0 - 0.25)
    shift = ((end[1] - start[1]) / length * half, -(end[0] - start[0]) / length * half)
    shown = polygon(surface, color, [(start[0] + shift[0], start[1] + shift[1]), (end[0] + shift[0], end[1] + shift[1]),
                                     (end[0] - shift[0], end[1] - shift[1]), (start[0] - shift[0], start[1] - shift[1])])
    return shown


def lines(surface, color, closed, points, width=1):
    '''
    pygame.draw.lines with smooth edges : each stroke by line, a round joint (a disc) where two meet
    (a check mark, an arrow). The thin ones and the translucent ones are left to pygame.draw
    '''
    if not ACTIVE[0] or len(points) < 2 or width < 2 or (transparent(surface) and not solid(color)):
        return pygame.draw.lines(surface, color, closed, points, width)
    path = list(points) + ([points[0]] if closed else [])
    for start, end in zip(path, path[1:]):
        line(surface, color, start, end, width)
    if width >= 3:
        for point in (path if closed else path[1:-1]):
            circle(surface, color, point, int(width // 2))
    return pygame.Rect(min(p[0] for p in path) - width, min(p[1] for p in path) - width,
                       max(p[0] for p in path) - min(p[0] for p in path) + 2 * width, max(p[1] for p in path) - min(p[1] for p in path) + 2 * width)


def ellipse(surface, color, area, width=0):
    '''
    pygame.draw.ellipse with smooth edges (filled : the outline is left to pygame.draw) : a polygon on
    the ellipse
    '''
    box = pygame.Rect(area)
    if not ACTIVE[0] or width or box.width < 6 or box.height < 6 or (transparent(surface) and not solid(color)):
        return pygame.draw.ellipse(surface, color, box, width)
    center_x, center_y = box.left + box.width / 2, box.top + box.height / 2
    steps = max(16, min(120, (box.width + box.height) // 2))
    points = [(center_x + box.width / 2 * math.cos(math.tau * step / steps), center_y + box.height / 2 * math.sin(math.tau * step / steps)) for step in range(steps)]
    try:
        shown = drawn_polygon(surface, opaque(color), points, 0)
    except (OverflowError, TypeError, ValueError, pygame.error):
        shown = None
    return shown if shown is not None else pygame.draw.ellipse(surface, color, box, width)
