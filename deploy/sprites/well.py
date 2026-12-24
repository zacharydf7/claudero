"""Draws the Bitter Wells' wells (npc/custom/bitter_wells.txt), a sprite the client draws: a ring of stones around dark
water, two posts, a beam, and a bucket that swings a little on its rope.

python deploy/sprites/well.py

deploy/sprites/bitter_well.json gives its name, its size and how many frames the swing takes. pool.py packs it, and
deploy/sprites/tables.py adds the name.
"""
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

from pool import SCALE, mixed, save

STONE = [(150, 134, 112), (134, 118, 98), (120, 104, 88), (164, 148, 122)]
MORTAR = (78, 66, 56)
WATER = (44, 62, 40)
GLINT = (134, 158, 84)
WOOD = (112, 76, 46)
WOOD_DARK = (74, 50, 32)
WOOD_LIGHT = (146, 104, 64)
ROPE = (188, 166, 118)
IRON = (92, 94, 98)
RING = 0.36     # the ring's height, as a share of its width
WALL = 13       # pixels the ring stands above the ground
STONES = 13     # stones along the front of each course


def well(width, height, phase):
    """The well at a point of its loop, phase going from 0 to 1."""
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    draw = ImageDraw.Draw(picture)
    s = SCALE
    left, right = 6 * s, (width - 6) * s
    middle, across = (left + right) / 2, (right - left) / 2
    deep = across * RING
    ground = height * s - deep - 2 * s      # the middle of the ring's foot
    top = ground - WALL * s

    def ellipse(y, share, fill):
        draw.ellipse([middle - across * share, y - deep * share, middle + across * share, y + deep * share], fill=fill)

    # The wall: two courses of stones around the front, lighter on the left
    ellipse(ground, 1, MORTAR + (255,))
    draw.rectangle([left, top, right, ground], fill=MORTAR + (255,))
    pick = random.Random(7)
    for course in range(2):
        for k in range(STONES + 1):
            one, two = ((k + course / 2 + side) / STONES * math.pi for side in (0.06, 0.94))
            one, two = min(one, math.pi), min(two, math.pi)
            if two - one < 0.05:
                continue
            color = mixed(pick.choice(STONE), MORTAR, 0.1 + 0.4 * (1 - math.cos(math.pi - (one + two) / 2)) / 2)
            base = top + (course + 0.12) * WALL * s / 2, top + (course + 0.92) * WALL * s / 2
            arc = one, (one + two) / 2, two
            points = [(middle - math.cos(a) * across, base[0] + math.sin(a) * deep) for a in arc]
            points += [(middle - math.cos(a) * across, base[1] + math.sin(a) * deep) for a in reversed(arc)]
            draw.polygon(points, fill=color + (255,))
    # The rim, and the water a little way down
    ellipse(top, 1, STONE[3] + (255,))
    ellipse(top, 0.78, MORTAR + (255,))
    draw.ellipse([middle - across * 0.7, top - deep * 0.5, middle + across * 0.7, top + deep * 0.74],
                 fill=WATER + (255,))
    glint = middle + math.sin(2 * math.pi * phase) * 3 * s
    draw.ellipse([glint - 7 * s, top + 1.5 * s, glint + 2 * s, top + 3 * s], fill=GLINT + (255,))
    # The posts and the beam
    beam = 5 * s
    for x in (middle - across * 0.86, middle + across * 0.86):
        draw.rectangle([x - 2 * s, beam, x + 2 * s, top + 2 * s], fill=WOOD + (255,))
        draw.rectangle([x - 2 * s, beam, x - s, top + 2 * s], fill=WOOD_LIGHT + (255,))
        draw.rectangle([x + s, beam, x + 2 * s, top + 2 * s], fill=WOOD_DARK + (255,))
    draw.rectangle([middle - across - s, beam - 2 * s, middle + across + s, beam + 3 * s], fill=WOOD + (255,))
    draw.rectangle([middle - across - s, beam - 2 * s, middle + across + s, beam - s], fill=WOOD_LIGHT + (255,))
    draw.rectangle([middle - 6 * s, beam - 3 * s, middle + 6 * s, beam + 4 * s], fill=ROPE + (255,))
    for x in range(-6, 7, 3):
        draw.line([middle + x * s, beam - 3 * s, middle + x * s, beam + 4 * s], fill=WOOD_DARK + (255,), width=s // 2)
    # The bucket on its rope
    swing = middle + math.sin(2 * math.pi * phase) * 2 * s
    hang = top - 17 * s
    draw.line([middle, beam + 4 * s, swing, hang], fill=ROPE + (255,), width=int(1.4 * s))
    draw.arc([swing - 5 * s, hang - s, swing + 5 * s, hang + 9 * s], 180, 360, fill=IRON + (255,), width=s)
    draw.polygon([(swing - 5.5 * s, hang + 4 * s), (swing + 5.5 * s, hang + 4 * s), (swing + 4 * s, hang + 13 * s),
                  (swing - 4 * s, hang + 13 * s)], fill=WOOD + (255,))
    draw.polygon([(swing + 2 * s, hang + 4 * s), (swing + 5.5 * s, hang + 4 * s), (swing + 4 * s, hang + 13 * s),
                  (swing + 1.5 * s, hang + 13 * s)], fill=WOOD_DARK + (255,))
    draw.rectangle([swing - 5.2 * s, hang + 6 * s, swing + 5.2 * s, hang + 7.4 * s], fill=IRON + (255,))
    small = picture.resize((width, height), Image.Resampling.LANCZOS)
    small.putalpha(small.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return small


def main():
    thing = json.loads((Path(__file__).parent / 'bitter_well.json').read_text(encoding='utf-8'))
    save(thing, [well(thing['width'], thing['height'], index / thing['frames']) for index in range(thing['frames'])])


if __name__ == '__main__':
    main()
