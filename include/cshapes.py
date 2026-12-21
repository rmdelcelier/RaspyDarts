# -*- coding: utf-8 -*-
'''
Shapes with smooth edges (not a staircase), in the place of pygame.draw.circle / polygon / line :
the same arguments, so that a call changes by its name only.

Drawn straight on the surface by pygame.gfxdraw (the edge pixels get a part of the colour, by
how much of them the shape covers) : no surface to make, no cache, 2 to 3 times what pygame.draw
takes, that is a few hundredths of a millisecond for a shape of the screens (measured on a
Raspberry Pi 4). Nothing is drawn twice : the shapes of the menus are the same at each image.

Where this would be worse than before, the shape is drawn by pygame.draw as it was :
- a surface with transparency (SRCALPHA) : gfxdraw blends the colour with the transparent pixels,
  the edge gets a dark fringe and a half transparent colour is divided by two ;
- a shape too small to have an edge to smooth, a coordinate gfxdraw does not take (it reads
  16 bits integers), a surface it does not know.
A colour with transparency on a surface without it : drawn opaque, as pygame.draw does.
'''
import functools
import math

import pygame
from pygame import gfxdraw

# The largest circle (radius) drawn from an image : beyond, the image costs more than it brings
SPRITE_LARGEST = 160


def can_smooth(surface):
    '''
    Whether gfxdraw can draw smooth on this surface : not on a surface with transparency
    '''
    return not surface.get_flags() & pygame.SRCALPHA


def opaque(color):
    '''
    A colour as pygame.draw reads it on a surface without transparency : its three components
    '''
    return (int(color[0]), int(color[1]), int(color[2]))


def whole(point):
    '''
    A point with integer coordinates (gfxdraw takes no other)
    '''
    return int(round(point[0])), int(round(point[1]))


@functools.lru_cache(maxsize=64)
def circle_sprite(radius, width, color):
    '''
    A disc or a ring as a small image with smooth edges : drawn 4 times larger then reduced (cached : the rings
    of the screens are the same at each image). The colour is in every pixel, transparent ones
    included, so that the edge has no dark fringe.
    '''
    scale = 8 if radius <= 40 else 4
    side = 2 * radius + 2
    big = pygame.Surface((side * scale, side * scale), pygame.SRCALPHA, 32)
    big.fill(color + (0,))
    pygame.draw.circle(big, color + (255,), (side * scale // 2, side * scale // 2), radius * scale - scale // 2, width * scale)
    sprite = pygame.transform.smoothscale(big, (side, side))
    sprite.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
    sprite.fill(color + (0,), special_flags=pygame.BLEND_RGBA_ADD)
    return sprite


def circle(surface, color, center, radius, width=0):
    '''
    pygame.draw.circle with smooth edges : a disc (width 0) or a ring of this thickness
    (inward from radius)
    '''
    radius = int(round(radius))
    if radius < 3 or not can_smooth(surface):
        return pygame.draw.circle(surface, color, center, radius, width)
    color = opaque(color)
    x, y = whole(center)
    try:
        if radius <= SPRITE_LARGEST:
            surface.blit(circle_sprite(radius, 0 if width <= 0 or width >= radius else int(width), color), (x - radius - 1, y - radius - 1))
        elif width <= 0 or width >= radius:
            gfxdraw.filled_circle(surface, x, y, radius, color)
            gfxdraw.aacircle(surface, x, y, radius, color)
        else:
            # Too large for an image to be worth it : as pygame.draw makes it
            return pygame.draw.circle(surface, color, center, radius, width)
    except (OverflowError, TypeError, ValueError, pygame.error):
        return pygame.draw.circle(surface, color, center, radius, width)
    return pygame.Rect(x - radius, y - radius, 2 * radius + 1, 2 * radius + 1)


def polygon(surface, color, points, width=0):
    '''
    pygame.draw.polygon with smooth edges : filled (width 0), or its outline (width 1 : smooth,
    thicker : as pygame.draw makes it)
    '''
    if len(points) < 3:
        return pygame.draw.polygon(surface, color, points, width)
    if not can_smooth(surface) or width > 1:
        return pygame.draw.polygon(surface, color, points, width)
    color = opaque(color)
    try:
        corners = [whole(point) for point in points]
        if width <= 0:
            gfxdraw.filled_polygon(surface, corners, color)
        gfxdraw.aapolygon(surface, corners, color)
    except (OverflowError, TypeError, ValueError, pygame.error):
        return pygame.draw.polygon(surface, color, points, width)
    xs, ys = [corner[0] for corner in corners], [corner[1] for corner in corners]
    return pygame.Rect(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)


def line(surface, color, start, end, width=1):
    '''
    pygame.draw.line with smooth edges : a line of one pixel is smooth, a thicker one is a
    smooth rectangle along it (with square ends, as pygame.draw makes it)
    '''
    if not can_smooth(surface) or tuple(start) == tuple(end):
        return pygame.draw.line(surface, color, start, end, width)
    if width <= 1:
        return pygame.draw.aaline(surface, opaque(color), start, end)
    length = math.hypot(end[0] - start[0], end[1] - start[1])
    # (a quarter of a pixel less on each side : the smooth edges add it back)
    half = width / 2.0 - 0.25
    shift = ((end[1] - start[1]) / length * half, -(end[0] - start[0]) / length * half)
    return polygon(surface, color, [(start[0] + shift[0], start[1] + shift[1]), (end[0] + shift[0], end[1] + shift[1]),
                                    (end[0] - shift[0], end[1] - shift[1]), (start[0] - shift[0], start[1] - shift[1])])
