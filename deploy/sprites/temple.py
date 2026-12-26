"""Draws the Drowned Temple's fonts and bells (npc/custom/drowned_temple.txt) and the Tyrant's Throne's dry stones and
cold fire (tyrants_throne.txt), sprites the client draws: a stone basin on a foot, with black water that bubbles or clear
water that glints, a bronze bell in a wooden frame, a round slab with the sea running off its edge, and charred logs on ash
in a ring of stones.

python deploy/sprites/temple.py

foul_font.json, clean_font.json, temple_bell.json, dry_stone.json and cold_fire.json in deploy/sprites give each one's name,
its size and how many frames its loop takes. pool.py packs them, and deploy/sprites/tables.py adds the names.
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

from keg import shade
from pool import SCALE, mixed, save

STONE, STONE_LIGHT, STONE_DARK = (122, 128, 124), (190, 196, 184), (62, 68, 76)
MOSS = (92, 116, 78)
FOUL, FOUL_LIGHT, BUBBLE = (24, 22, 34), (58, 52, 76), (112, 100, 136)
CLEAN, CLEAN_LIGHT, GLINT = (70, 148, 178), (150, 212, 222), (240, 252, 250)
BRONZE, BRONZE_LIGHT, BRONZE_DARK = (168, 124, 58), (240, 208, 128), (88, 58, 38)
WOOD, WOOD_LIGHT, WOOD_DARK = (110, 78, 58), (164, 124, 88), (58, 40, 40)
ASH, ASH_DARK, CHAR, CHAR_DARK = (142, 138, 132), (88, 84, 80), (62, 54, 50), (32, 27, 25)
FLAT = 0.34     # how tall a level circle is drawn, as a share of its width


def turned(picture, middle, top, foot, half_width, colors):
    """A round shape standing upright: half_width(level), from 0 at the top to 1 at the foot, is how wide it is."""
    pixels = picture.load()
    widest = max(half_width(k / 20) for k in range(21))
    for y in range(int(top), min(picture.height, int(foot + widest * FLAT) + 1)):
        for x in range(picture.width):
            reach, level = widest, 0
            for _ in range(4):      # its half width and its height on the side depend on each other
                bend = math.sqrt(max(0, 1 - ((x - middle) / reach) ** 2))
                level = (y - bend * reach * FLAT - top) / (foot - top)
                reach = half_width(min(1, max(0, level)))
            across = (x - middle) / reach
            if abs(across) <= 1 and 0 <= level <= 1:
                pixels[x, y] = colors(across, level) + (255,)


def small(picture, width, height):
    picture = picture.resize((width, height), Image.Resampling.LANCZOS)
    picture.putalpha(picture.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return picture


def font(clean):
    water, light, spark = (CLEAN, CLEAN_LIGHT, GLINT) if clean else (FOUL, FOUL_LIGHT, BUBBLE)

    def drawn(width, height, phase):
        """The font at a point of its loop, phase going from 0 to 1."""
        picture = Image.new('RGBA', (width * SCALE, height * SCALE))
        s = SCALE
        middle, rim = width * s / 2, (width / 2 - 2) * s
        top, foot = (rim * FLAT / s + 3) * s, (height - 7) * s

        def half_width(level):
            if level < 0.13:
                return rim
            if level < 0.45:    # the bowl
                return rim * (0.93 - 0.6 * ((level - 0.13) / 0.32) ** 1.8)
            if level < 0.84:    # the stem
                return rim * (0.33 + 0.05 * math.cos((level - 0.45) / 0.39 * 2 * math.pi))
            return rim * (0.5 if level < 0.91 else 0.6)

        def stone(across, level):
            color = shade(across, STONE_LIGHT, STONE, STONE_DARK)
            if any(abs(level - line) < 0.012 for line in (0.13, 0.45, 0.84, 0.91)):
                return mixed(color, STONE_DARK, 0.6)
            grown = math.sin(across * 9 + 2) * 0.04 + math.sin(across * 23) * 0.02
            return mixed(color, MOSS, 0.55) if level > 0.93 + grown or 0.13 < level < 0.17 + grown else color

        turned(picture, middle, top, foot, half_width, stone)
        draw = ImageDraw.Draw(picture)

        def ellipse(x, y, wide, tall, fill):
            draw.ellipse([x - wide, y - tall, x + wide, y + tall], fill=fill + (255,))

        ellipse(middle, top, rim, rim * FLAT, STONE_LIGHT)
        ellipse(middle, top + 0.3 * s, rim - 3 * s, (rim - 3 * s) * FLAT, STONE_DARK)
        ellipse(middle, top + 1.2 * s, rim - 4 * s, (rim - 4 * s) * FLAT, water)
        ellipse(middle - 4 * s, top + 0.4 * s, rim * 0.5, rim * 0.5 * FLAT * 0.6, light)
        ellipse(middle - 4 * s, top + 0.9 * s, rim * 0.44, rim * 0.44 * FLAT * 0.6, water)
        for k, (x, y) in enumerate(((-9, 0.5), (3, 2.6), (10, -0.6))):
            age = (phase + k / 3) % 1
            if clean:           # a glint that opens and closes
                size = math.sin(math.pi * age) * 2.6 * s
                draw.line([(middle + x * s - size, top + y * s), (middle + x * s + size, top + y * s)],
                          fill=spark + (255,), width=s)
                draw.line([(middle + x * s, top + y * s - size * 0.8), (middle + x * s, top + y * s + size * 0.8)],
                          fill=spark + (255,), width=s)
            elif age < 0.8:     # a bubble that swells, and is gone
                size = (0.9 + 2.2 * age) * s
                ellipse(middle + x * s, top + y * s, size, size * 0.8, spark)
                ellipse(middle + x * s - 0.3 * s, top + y * s + 0.3 * s, size * 0.7, size * 0.55, light)
        return small(picture, width, height)
    return drawn


def bell(width, height, phase):
    """The bell at a point of its loop: it hangs still but for a breath of a swing."""
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    s = SCALE
    middle, foot = width * s / 2, (height - 5) * s
    draw = ImageDraw.Draw(picture)

    def beam(x0, y0, x1, y1):
        draw.rectangle([x0 * s, y0 * s, x1 * s, y1 * s], fill=WOOD_DARK + (255,))
        draw.rectangle([(x0 + 1) * s, (y0 + 1) * s, (x1 - 1) * s, (y1 - 1) * s], fill=WOOD + (255,))
        draw.rectangle([(x0 + 1) * s, (y0 + 1) * s, (x0 + 2) * s, (y1 - 1) * s], fill=WOOD_LIGHT + (255,))

    for x in (3, width - 9):
        beam(x, 6, x + 6, height - 4)
        beam(x - 2, height - 8, x + 8, height - 3)
    beam(0, 3, width - 1, 10)
    draw.rectangle([2 * s, 4 * s, (width - 3) * s, 5 * s], fill=WOOD_LIGHT + (255,))
    hung = Image.new('RGBA', picture.size)
    top, lip = 15 * s, foot - 17 * s
    rope = ImageDraw.Draw(hung)
    rope.line([(middle, lip), (middle, lip + 13 * s)], fill=(206, 188, 146, 255), width=int(1.6 * s))
    rope.ellipse([middle - 3 * s, lip + 1 * s, middle + 3 * s, lip + 7 * s], fill=BRONZE_DARK + (255,))
    wide = (width / 2 - 12) * s

    def bronze(across, level):
        color = shade(across, BRONZE_LIGHT, BRONZE, BRONZE_DARK)
        return mixed(color, BRONZE_DARK, 0.55) if abs(level - 0.3) < 0.025 or abs(level - 0.82) < 0.025 else color

    turned(hung, middle, top, lip, lambda level: wide * (0.42 + 0.26 * min(1, level * 4) ** 0.5 + 0.32 * level ** 3), bronze)
    crown = wide * 0.42
    rope.ellipse([middle - crown, top - crown * FLAT, middle + crown, top + crown * FLAT],
                 fill=mixed(BRONZE, BRONZE_LIGHT, 0.6) + (255,))
    rope.line([(middle, 9 * s), (middle, top)], fill=WOOD_DARK + (255,), width=3 * s)
    swing = math.sin(2 * math.pi * phase) * 2.5
    picture.alpha_composite(hung.rotate(swing, Image.Resampling.BICUBIC, center=(middle, 9 * s)))
    return small(picture, width, height)


def slab(width, height, phase):
    """The dry stone at a point of its loop: foam runs around it."""
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    s = SCALE
    middle, rim, top = width * s / 2, (width / 2 - 5) * s, (width / 2 - 5) * FLAT * s + 3 * s
    pixels = picture.load()
    foot = top + 9 * s
    for y in range(picture.height):
        for x in range(picture.width):
            across, down = (x - middle) / (rim + 4 * s), (y - foot) / ((rim + 4 * s) * FLAT)
            reach, angle = math.hypot(across, down), math.atan2(down, across)
            if reach < 1 + 0.03 * math.sin(7 * angle + 2 * math.pi * phase):
                light = math.sin(11 * angle - 2 * math.pi * phase) > -0.2 and reach > 0.9
                pixels[x, y] = (GLINT if light else CLEAN_LIGHT) + (255,)
    turned(picture, middle, top, foot, lambda level: rim * (0.96 + 0.04 * level),
           lambda across, level: mixed(shade(across, STONE_LIGHT, STONE, STONE_DARK), MOSS, 0.5 * (level > 0.7)))
    draw = ImageDraw.Draw(picture)
    for size, color in ((1, STONE_LIGHT), (0.94, STONE), (0.62, STONE_DARK), (0.59, STONE)):
        draw.ellipse([middle - rim * size, top - rim * size * FLAT, middle + rim * size, top + rim * size * FLAT],
                     fill=color + (255,))
    for turn in range(8):   # the ring's marks
        angle = math.pi * turn / 4
        x, y = middle + math.cos(angle) * rim * 0.77, top + math.sin(angle) * rim * 0.77 * FLAT
        draw.ellipse([x - 2 * s, y - 0.9 * s, x + 2 * s, y + 0.9 * s], fill=STONE_DARK + (255,))
    return small(picture, width, height)


def cold_fire(width, height, _phase):
    """The camp's fire, long out."""
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    s, draw = SCALE, ImageDraw.Draw(picture)
    middle, level, ring = width * s / 2, height * s * 0.6, (width / 2 - 8) * s

    def stones(back):
        for turn in range(11):
            angle = 2 * math.pi * turn / 11 + 0.2
            if (math.sin(angle) < 0) != back:
                continue
            x, y, wide = middle + math.cos(angle) * ring, level + math.sin(angle) * ring * FLAT * 1.3, (5.5 + turn % 3) * s
            for size, color, up in ((1, STONE_DARK, 0), (0.82, STONE, 1), (0.45, STONE_LIGHT, 2.5)):
                draw.ellipse([x - wide * size, y - (wide * 0.75 * size + up * s), x + wide * size, y + wide * 0.6 * size - up * s],
                             fill=color + (255,))
    stones(True)
    draw.ellipse([middle - ring * 0.9, level - ring * FLAT, middle + ring * 0.9, level + ring * FLAT * 1.1],
                 fill=ASH_DARK + (255,))
    draw.ellipse([middle - ring * 0.6, level - ring * FLAT * 0.7, middle + ring * 0.6, level + ring * FLAT * 0.6],
                 fill=ASH + (255,))
    for (ax, ay), (bx, by) in (((-0.66, 0.12), (0.4, -0.62)), ((0.68, 0.16), (-0.3, -0.7)), ((-0.1, 0.42), (0.1, -0.8))):
        ends = [middle + ax * ring, level + ay * ring, middle + bx * ring, level + by * ring]
        for wide, color, up in ((8, CHAR_DARK, 0), (5, CHAR, 1), (1.5, ASH, 2.4)):
            draw.line([ends[0], ends[1] - up * s, ends[2], ends[3] - up * s], fill=color + (255,), width=int(wide * s))
    stones(False)
    return small(picture, width, height)


def main():
    for name, draw in (('foul_font', font(False)), ('clean_font', font(True)), ('temple_bell', bell),
                       ('dry_stone', slab), ('cold_fire', cold_fire)):
        thing = json.loads((Path(__file__).parent / f'{name}.json').read_text(encoding='utf-8'))
        save(thing, [draw(thing['width'], thing['height'], index / thing['frames']) for index in range(thing['frames'])])


if __name__ == '__main__':
    main()
