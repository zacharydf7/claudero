"""Draws the statues of the Kings' Road (npc/custom/kings_road.txt), two sprites the client draws: a king of sandstone
on a plinth, and a plinth with nobody on it.

python deploy/sprites/statue.py <client folder>

The king is the client's own Pharaoh, turned to stone. deploy/sprites/king_statue.json and empty_plinth.json give the
names and the size, and king_statue.json the look it's cut from. pool.py packs them, and deploy/sprites/tables.py adds
the names.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).parent), str(ROOT / 'deploy'), str(ROOT / 'deploy/database')]
from client import Client, first_frame  # noqa: E402
from pool import SCALE, mixed, save  # noqa: E402

DARK, LIGHT = (74, 60, 46), (226, 204, 162)
MIDDLE = (164, 138, 104)
SUNK = 5        # pixels of the king's feet behind the plinth's edge


def stone(picture):
    """The picture in shades of sandstone, with its outline and folds kept."""
    picture = picture.convert('RGBA')
    gray = picture.convert('L')
    low, high = gray.crop(picture.getbbox()).getextrema()
    out = Image.new('RGBA', picture.size)
    for x in range(picture.width):
        for y in range(picture.height):
            alpha = picture.getpixel((x, y))[3]
            if alpha < 128:
                continue
            share = (gray.getpixel((x, y)) - low) / max(1, high - low)
            color = mixed(DARK, MIDDLE, share * 2) if share < 0.5 else mixed(MIDDLE, LIGHT, share * 2 - 1)
            out.putpixel((x, y), color + (255,))
    return out.crop(out.getbbox())


def plinth(width, height):
    """A block of stone seen a little from above: its top, its front with a worn line of signs, and its foot."""
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    draw = ImageDraw.Draw(picture)
    s = SCALE
    wide, tall = width * s, height * s
    top = tall * 0.34
    draw.polygon([(5 * s, 0), (wide - 5 * s, 0), (wide - 2 * s, top), (2 * s, top)], fill=LIGHT + (255,))
    draw.rectangle([2 * s, top, wide - 2 * s, tall - 5 * s], fill=MIDDLE + (255,))
    draw.rectangle([2 * s, top, wide - 2 * s, top + 1.5 * s], fill=mixed(MIDDLE, LIGHT, 0.6) + (255,))
    draw.rectangle([0, tall - 6 * s, wide, tall], fill=mixed(DARK, MIDDLE, 0.7) + (255,))
    draw.rectangle([0, tall - 6 * s, wide, tall - 5 * s], fill=mixed(MIDDLE, LIGHT, 0.4) + (255,))
    draw.rectangle([wide - 9 * s, top + 1.5 * s, wide - 2 * s, tall - 6 * s], fill=mixed(DARK, MIDDLE, 0.6) + (255,))
    for k, x in enumerate(range(8, width - 13, 5)):
        y = top + 5 * s
        draw.rectangle([x * s, y + (k % 3) * s, (x + 2) * s, y + (5 - k % 2) * s], fill=mixed(DARK, MIDDLE, 0.35) + (255,))
    small = picture.resize((width, height), Image.Resampling.LANCZOS)
    small.putalpha(small.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return small


def main(folder='c:/Games/ClaudeRO'):
    king, empty = (json.loads((Path(__file__).parent / f'{name}.json').read_text(encoding='utf-8'))
                   for name in ('king_statue', 'empty_plinth'))
    block = plinth(empty['width'], empty['height'])
    save(empty, [block])
    look = stone(first_frame(Client(folder).read(f"data\\sprite\\몬스터\\{king['look']}.spr")))
    picture = Image.new('RGBA', (max(look.width, block.width), look.height + block.height - SUNK))
    picture.alpha_composite(block, ((picture.width - block.width) // 2, look.height - SUNK))
    picture.alpha_composite(look, ((picture.width - look.width) // 2, 0))
    save(king, [picture])


if __name__ == '__main__':
    main(*sys.argv[1:])
