"""Draws the World Root's root (npc/custom/world_root.txt), sprites the client draws: its tip, which stands out of the
floor, looks around and glows, the arch it leaves behind where it has grown, and the tip of the pale root that somebody
grows from the other end.

python deploy/sprites/root.py

deploy/sprites/root_tip.json, root_arch.json and root_other.json give their names, sizes and frames. pool.py packs them, and
deploy/sprites/tables.py adds the names.
"""
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

from pool import SCALE, mixed, save

# Each root's bark, its shade and its light, then the tip's own color, where the bark hasn't grown yet, and its glow
OURS = (150, 112, 74), (84, 58, 42), (204, 168, 118), (214, 196, 142), (255, 226, 130), (255, 250, 214)
THEIRS = (178, 170, 156), (92, 84, 88), (232, 226, 212), (222, 200, 190), (236, 104, 58), (255, 214, 160)
EARTH = [(92, 68, 50), (72, 52, 40), (112, 86, 62)]


def curve(points, steps):
    """A smooth line through the points, each x, y, thickness."""
    points = [points[0], *points, points[-1]]
    for k in range(len(points) - 3):
        a, b, c, d = points[k:k + 4]
        for i in range(steps):
            t = i / steps
            yield tuple(((2 * q) + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) / 2
                        for p, q, r, s in zip(a, b, c, d))


def tube(draw, line, young=lambda share: 0, colors=OURS):
    """A root along the line: round, lit from the upper left, with rings of bark and a dark edge."""
    line = list(line)
    bark, shade, lit, tender, *_ = colors
    for grow, color, across, up in ((1.16, mixed(shade, (0, 0, 0), 0.35), 0, 0), (1, shade, 0, 0), (0.8, bark, -0.16, -0.12),
                                    (0.36, lit, -0.42, -0.3)):
        for i, (x, y, thick) in enumerate(line):
            r = thick * grow
            tint = mixed(color, tender if grow < 1 else mixed(tender, shade, 0.55), young(i / len(line)))
            cx, cy = x + across * thick, y + up * thick
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(tint) + (255,))
    gone = 0
    for (ax, ay, thick), (bx, by, _) in zip(line, line[1:]):
        gone += math.hypot(bx - ax, by - ay)
        if gone > thick * 1.5 and thick > 2.4 * SCALE:
            gone = 0
            along = math.atan2(by - ay, bx - ax)
            across = along + math.pi / 2
            ends = [(ax + math.cos(across) * thick * k + math.cos(along) * thick * 0.3 * (1 - k * k),
                     ay + math.sin(across) * thick * k + math.sin(along) * thick * 0.3 * (1 - k * k))
                    for k in (-0.8, -0.4, 0, 0.4, 0.8)]
            draw.line(ends, fill=mixed(shade, bark, 0.3) + (255,), width=max(1, SCALE // 2))


def clods(draw, middle, ground, across, seed):
    """Earth heaped up where the root comes out of the floor."""
    pick = random.Random(seed)
    for k in range(26):
        angle = math.pi * (k % 13 + pick.random() * 0.8) / 13
        reach = across * (0.6 if k < 13 else 1)
        x, y = middle - math.cos(angle) * reach, ground + math.sin(angle) * reach * 0.34 - pick.random() * 2 * SCALE
        r = pick.uniform(2.4, 4.6) * SCALE
        draw.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=pick.choice(EARTH) + (255,))
        draw.ellipse([x - r * 0.7, y - r * 0.7, x + r * 0.2, y], fill=mixed(EARTH[2], OURS[2], 0.25) + (255,))


def shrunk(picture, width, height):
    small = picture.resize((width, height), Image.Resampling.LANCZOS)
    small.putalpha(small.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return small


def tip(width, height, phase, colors=OURS):
    """The tip at a point of its loop, phase going from 0 to 1: it leans, and its light swells."""
    *_, tender, glow, core = colors
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    draw = ImageDraw.Draw(picture)
    s = SCALE
    lean, nod = math.sin(2 * math.pi * phase), math.sin(4 * math.pi * phase + 0.8)
    ground, middle = (height - 14) * s, width * s * 0.44
    # Two side roots, the main one over them, and earth over the foot of each
    tube(draw, curve([(middle - 4 * s, ground, 6 * s), (middle - 17 * s, ground - 15 * s, 4.6 * s),
                      (middle - 25 * s - lean * s, ground - 8 * s, 3 * s), (middle - 29 * s, ground + 2 * s, 2 * s)], 24),
         colors=colors)
    tube(draw, curve([(middle + 5 * s, ground, 6 * s), (middle + 19 * s, ground - 22 * s, 4.4 * s),
                      (middle + 30 * s + lean * s, ground - 14 * s, 2.8 * s),
                      (middle + 34 * s, ground + 2 * s, 1.8 * s)], 24), colors=colors)
    main = [(middle, ground - 7 * s, 11 * s), (middle - 7 * s, ground - 24 * s, 9.6 * s),
            (middle + (2 + 2 * lean) * s, ground - 50 * s, 8 * s), (middle + (17 + 4 * lean) * s, ground - 68 * s, 6.6 * s),
            (middle + (31 + 6 * lean) * s, ground - (69 - 2 * nod) * s, 5.4 * s),
            (middle + (39 + 7 * lean) * s, ground - (56 - 3 * nod) * s, 4.4 * s)]
    tube(draw, curve(main, 40), lambda share: max(0, share - 0.5) * 1.9, colors)
    # Rootlets on the bend
    for x, y, long, turn in ((-8, 30, 13, 2.7), (3, 52, 11, -0.35), (15, 71, 12, -1.9), (-7, 14, 10, 3.0)):
        base = middle + x * s + lean * s * y / 30, ground - y * s
        far = base[0] + math.cos(turn) * long * s, base[1] + math.sin(turn) * long * s
        tube(draw, curve([(*base, 1.8 * s), ((base[0] + far[0]) / 2, (base[1] + far[1]) / 2 - 3 * s, 1.4 * s),
                          (*far, 0.9 * s)], 14), lambda share: 0.3, colors)
    x, y, _ = main[-1]
    r = (6.6 + 0.9 * math.sin(2 * math.pi * phase)) * s
    for grow, color in ((1.28, mixed(glow, tender, 0.6)), (1, glow), (0.56, core)):
        draw.ellipse([x - r * grow, y - r * grow * 1.12, x + r * grow, y + r * grow * 1.12], fill=color + (255,))
    clods(draw, middle, ground, 21 * s, 5)
    return shrunk(picture, width, height)


def arch(width, height, phase):
    """A stretch of grown root: out of the floor and back into it."""
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    draw = ImageDraw.Draw(picture)
    s = SCALE
    ground = (height - 10) * s
    left, right = 15 * s, (width - 15) * s
    tube(draw, curve([(left, ground - 5 * s, 8 * s), (left + 7 * s, ground - 13 * s, 7.6 * s),
                      ((left + right) / 2, ground - 21 * s, 7 * s), (right - 7 * s, ground - 13 * s, 7.4 * s),
                      (right, ground - 5 * s, 8 * s)], 30))
    for x, y in ((left + 13 * s, ground - 25 * s), (right - 12 * s, ground - 24 * s)):
        tube(draw, curve([(x, y + 6 * s, 1.7 * s), (x + 2 * s, y, 1.3 * s), (x + 6 * s, y - 4 * s, 0.9 * s)], 12))
    for x, seed in ((left, 3), (right, 9)):
        clods(draw, x, ground, 12 * s, seed)
    return shrunk(picture, width, height)


def other(width, height, phase):
    """The other end's tip, which is pale and leans the other way."""
    return tip(width, height, phase, THEIRS).transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def main():
    for name, draw in (('root_tip', tip), ('root_arch', arch), ('root_other', other)):
        thing = json.loads((Path(__file__).parent / f'{name}.json').read_text(encoding='utf-8'))
        save(thing, [draw(thing['width'], thing['height'], index / thing['frames']) for index in range(thing['frames'])])


if __name__ == '__main__':
    main()
