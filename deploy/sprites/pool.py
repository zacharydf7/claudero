"""Draws the Mirage Oasis's pools (npc/custom/mirage_oasis.txt), a sprite the client draws: a small pool in the sand
with ripples running over it and a fringe of grass.

python deploy/sprites/pool.py

deploy/sprites/oasis_pool.json gives its name, its size and how many frames its ripples take. Every action of the .act
is the same loop. The client hides what lies far below a sprite's feet, so most of the pool is above them.
deploy/sprites/tables.py adds the name.
"""
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from build import BELOW, act, pack, palette_of, spr  # noqa: E402

ACTIONS = 40    # a monster's five actions, in eight directions each
DELAY = 7       # ticks each frame shows for
BLADE = 12      # pixels the tallest grass stands above the pool
SCALE = 4       # how much larger it's drawn before it's shrunk
WET_SAND = (150, 118, 78)
SHALLOW = (120, 190, 188)
DEEP = (32, 98, 130)
CREST = (206, 240, 236)
GRASS = [(70, 112, 52), (98, 142, 62), (128, 166, 78)]


def mixed(one, other, share):
    return tuple(round(a + (b - a) * share) for a, b in zip(one, other))


def shore(angle):
    """How far the uneven shore reaches at an angle, as a share of the pool's radius."""
    return 0.86 + 0.05 * math.sin(3 * angle + 1) + 0.035 * math.sin(5 * angle + 4) + 0.02 * math.sin(9 * angle)


def pool(width, height, phase):
    """The pool at a point of its loop, phase going from 0 to 1, with BLADE pixels above it for the grass."""
    picture = Image.new('RGBA', (width * SCALE, (height + BLADE) * SCALE))
    pixels = picture.load()
    for y in range(height * SCALE):
        for x in range(picture.width):
            across = (x + 0.5) / picture.width * 2 - 1
            down = (y + 0.5) / (height * SCALE) * 2 - 1
            reach = math.hypot(across, down) / shore(math.atan2(down, across))
            if reach > 1.12:
                continue
            if reach > 1:
                pixels[x, y + BLADE * SCALE] = WET_SAND + (255,)
                continue
            color = mixed(DEEP, SHALLOW, max(0, reach * 1.35 - 0.35) ** 1.5)
            # Rings run outward from a spot off the middle, and the sky lies on the far side.
            ring = math.sin(2 * math.pi * (math.hypot(across + 0.2, (down + 0.1) * 1.1) * 3.2 - phase))
            if ring > 0.86 and reach < 0.93:
                color = mixed(color, CREST, 0.55)
            elif down < -0.25 and reach < 0.9:
                color = mixed(color, CREST, 0.16)
            pixels[x, y + BLADE * SCALE] = color + (255,)
    # Grass along the back and the sides, the same in every frame
    pick = random.Random(4)
    draw = ImageDraw.Draw(picture)
    for angle in [math.radians(a) for a in (188, 201, 216, 239, 262, 284, 305, 322, 337, 350, 14, 163)]:
        reach = shore(angle) * 1.05
        x = (math.cos(angle) * reach + 1) / 2 * picture.width
        y = ((math.sin(angle) * reach + 1) / 2 * height + BLADE) * SCALE
        for _ in range(5):
            tip = x + pick.randint(-4, 4) * SCALE, y - pick.randint(5, 11) * SCALE
            root = x + pick.randint(-2, 2) * SCALE
            draw.polygon([(root - SCALE * 0.7, y), (root + SCALE * 0.7, y), tip], fill=pick.choice(GRASS) + (255,))
    small = picture.resize((width, height + BLADE), Image.Resampling.LANCZOS)
    small.putalpha(small.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return small


def save(thing, pictures):
    """Writes a thing's sprite: every action of the .act plays its pictures, one after the other."""
    drawn = {index: (picture, 0, 0) for index, picture in enumerate(pictures)}
    palette = palette_of(pictures)
    raw = palette.getpalette()
    colors = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)][:255]
    width, height = pictures[0].size
    images, placed = pack(drawn, palette, (width / 2, height - BELOW))
    frames = [([(x, y, index, 0, wide, tall)], -1) for index, x, y, wide, tall in placed.values()]
    out = ROOT / 'client-patch/data/sprite/몬스터' / thing['sprite']
    out.with_suffix('.spr').write_bytes(spr(images, colors))
    out.with_suffix('.act').write_bytes(act([frames] * ACTIONS, [], [DELAY] * ACTIONS))
    print(f"{thing['sprite']}: {len(images)} pictures, {width}x{height}")


def main():
    thing = json.loads((Path(__file__).parent / 'oasis_pool.json').read_text(encoding='utf-8'))
    save(thing, [pool(thing['width'], thing['height'], index / thing['frames']) for index in range(thing['frames'])])


if __name__ == '__main__':
    main()
