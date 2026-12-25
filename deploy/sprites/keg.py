"""Draws Smugglers' Cove's powder kegs (npc/custom/cove.txt), a sprite the client draws: a small barrel with three iron
hoops, a smudge of powder and a fuse that sways a little.

python deploy/sprites/keg.py

deploy/sprites/powder_keg.json gives its name, its size and how many frames the sway takes. pool.py packs it, and
deploy/sprites/tables.py adds the name.
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

from pool import SCALE, mixed, save

WOOD = (128, 86, 56)
WOOD_LIGHT = (188, 146, 100)
WOOD_DARK = (66, 42, 38)
SEAM = (54, 32, 30)
IRON = (96, 98, 110)
IRON_LIGHT = (176, 182, 194)
IRON_DARK = (46, 46, 62)
LID = (156, 112, 74)
POWDER = (44, 42, 48)
FUSE = (214, 196, 150)
STAVES = 7
FLAT = 0.3      # the lid's height, as a share of its width
FUSE_UP = 11    # pixels the fuse stands above the lid


def shade(across, light, middle, dark):
    """A color on the barrel's round side, from -1 on the left, where the light is, to 1."""
    lit = math.cos((across + 0.42) * 1.25)
    return mixed(middle, light, (lit - 0.72) / 0.28) if lit > 0.72 else mixed(dark, middle, max(0, lit) / 0.72)


def keg(width, height, phase):
    """The keg at a point of its loop, phase going from 0 to 1."""
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    pixels = picture.load()
    s = SCALE
    middle = width * s / 2
    top, foot = (FUSE_UP + 5) * s, (height - 5) * s
    belly, ends = (width / 2 - 2) * s, (width / 2 - 6) * s
    # The side: staves that bulge, with hoops around them
    for y in range(int(top - ends * FLAT), int(foot + belly * FLAT)):
        for x in range(picture.width):
            reach, level = belly, 0
            for _ in range(3):      # its half width and its height on the side depend on each other
                bend = math.sqrt(max(0, 1 - ((x - middle) / reach) ** 2))
                level = (y - bend * reach * FLAT - top) / (foot - top)
                reach = ends + (belly - ends) * math.sin(math.pi * min(1, max(0, level)))
            across = (x - middle) / reach
            if abs(across) > 1 or not 0 <= level <= 1:
                continue
            stave = (math.asin(across) / math.pi + 0.5) * STAVES
            color = shade(across, WOOD_LIGHT, WOOD, WOOD_DARK)
            if stave % 1 < 0.09 and 0.2 < stave < STAVES - 0.2:
                color = mixed(color, SEAM, 0.75)
            for hoop in (0.1, 0.5, 0.86):
                if hoop - 0.05 <= level <= hoop + 0.05:
                    color = shade(across, IRON_LIGHT, IRON, IRON_DARK)
            pixels[x, y] = color + (255,)
    draw = ImageDraw.Draw(picture)

    def ellipse(x, y, wide, tall, fill):
        draw.ellipse([x - wide, y - tall, x + wide, y + tall], fill=fill + (255,))

    # The lid, spilled powder and the bung
    ellipse(middle, top, ends, ends * FLAT, IRON)
    ellipse(middle, top + 0.4 * s, ends - 1.5 * s, ends * FLAT - 0.9 * s, LID)
    ellipse(middle + 3 * s, top + 0.8 * s, 4.5 * s, 1.5 * s, POWDER)
    ellipse(middle, top, 2.2 * s, 1.1 * s, WOOD_DARK)
    # The fuse
    sway = math.sin(2 * math.pi * phase) * 1.1 * s
    points = [(middle + math.sin(k / 8 * math.pi) * 3 * s + sway * k / 8, top - k / 8 * FUSE_UP * s) for k in range(9)]
    draw.line(points, fill=FUSE + (255,), width=int(1.5 * s), joint='curve')
    ellipse(*points[-1], 1.1 * s, 1.1 * s, POWDER)
    small = picture.resize((width, height), Image.Resampling.LANCZOS)
    small.putalpha(small.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return small


def main():
    thing = json.loads((Path(__file__).parent / 'powder_keg.json').read_text(encoding='utf-8'))
    save(thing, [keg(thing['width'], thing['height'], index / thing['frames']) for index in range(thing['frames'])])


if __name__ == '__main__':
    main()
