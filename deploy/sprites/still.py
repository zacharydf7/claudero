"""Makes the sprites of things that only stand there, such as the weapons the slain leave in the Restless Hall
(npc/custom/restless_hall.txt), from the pictures the client shows for items.

python deploy/sprites/still.py <client folder>

Each deploy/sprites/<name>.json with an "item" gives the picture's name (<item>.bmp in the client's collection folder),
how far to turn it clockwise and how tall to draw it. The white background and the shadow painted on it are cut away.
"pale" is for an item about as light as its shadow: only light lavender counts as shadow then.
Every action of the .act is the one picture, standing on its lowest point. deploy/sprites/tables.py adds the names.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).parent), str(ROOT / 'deploy'), str(ROOT / 'deploy/database')]
from build import act, outline, pack, palette_of, spr  # noqa: E402
from client import Client  # noqa: E402

ACTIONS = 40    # a monster's five actions, in eight directions each
SPECK = 20      # islands of fewer pixels than this are the specks a grainy shadow leaves behind
SUNK = 3        # pixels of it below the ground, so it's stuck in the floor and not lying on it


def background(color, pale):
    """Whether a pixel is the white behind an item or its painted shadow: light, or a light gray with more blue in it
    (for a "pale" item, light lavender)."""
    red, green, blue = color
    if pale:
        return min(color) > 240 or min(color) > 170 and blue >= green + 5 and green <= red + 5
    return min(color) > 225 or min(color) > 120 and blue >= max(red, green) and max(color) - min(color) < 60


def cut_out(picture, pale):
    """The item without what's behind it, from the picture's edges inward so that light parts of the item stay."""
    picture = picture.convert('RGB')
    behind = Image.new('L', picture.size)
    behind.putdata([255 if background(color, pale) else 0 for color in picture.get_flattened_data()])
    framed = Image.new('L', (picture.width + 2, picture.height + 2), 255)
    framed.paste(behind, (1, 1))
    ImageDraw.floodfill(framed, (0, 0), 128)
    alpha = framed.crop((1, 1, picture.width + 1, picture.height + 1)).point(lambda value: 0 if value == 128 else 255)
    # What shows through a loop or a grip.
    white = picture.convert('L').point(lambda value: 0 if value > (250 if pale else 235) else 255)
    item = picture.convert('RGBA')
    item.putalpha(without_specks(ImageChops.darker(alpha, white)))
    return item


def without_specks(alpha):
    alpha = alpha.copy()
    for y in range(alpha.height):
        for x in range(alpha.width):
            if alpha.getpixel((x, y)) == 255:
                ImageDraw.floodfill(alpha, (x, y), 1)
                ImageDraw.floodfill(alpha, (x, y), 2 if alpha.histogram()[1] >= SPECK else 0)
    return alpha.point(lambda value: 255 if value else 0)


def standing(picture, turn, height, pale=False):
    """The item turned clockwise, cropped and drawn height pixels tall, each pixel opaque or clear."""
    picture = cut_out(picture, pale).rotate(-turn, Image.Resampling.BICUBIC, expand=True)
    picture = picture.crop(picture.getbbox())
    picture = picture.resize((max(1, round(picture.width * height / picture.height)), height), Image.Resampling.LANCZOS)
    picture.putalpha(picture.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return outline(picture)


def main(folder='c:/Games/ClaudeRO'):
    client = Client(folder)
    for path in sorted(Path(__file__).parent.glob('*.json')):
        thing = json.loads(path.read_text(encoding='utf-8'))
        if 'item' not in thing:
            continue
        picture = standing(client.item_picture(thing['item']), thing['turn'], thing['height'], thing.get('pale', False))
        palette = palette_of([picture])
        raw = palette.getpalette()
        colors = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)][:255]
        images, placed = pack({0: (picture, 0, 0)}, palette, (picture.width / 2, picture.height - SUNK))
        index, x, y, width, height = placed[0]
        frames = [([(x, y, index, 0, width, height)], -1)]
        out = ROOT / 'client-patch/data/sprite/몬스터' / thing['sprite']
        out.with_suffix('.spr').write_bytes(spr(images, colors))
        out.with_suffix('.act').write_bytes(act([frames] * ACTIONS, [], [4] * ACTIONS))
        print(f"{thing['sprite']}: {width}x{height}")


if __name__ == '__main__':
    main(*sys.argv[1:])
