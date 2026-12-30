"""Draws the dice of House Rules (npc/custom/house_rules.txt), six sprites the client draws: a worn ivory die that shows
one to six on top, seen from the game's camera.

python deploy/sprites/dice.py

Each deploy/sprites/die_<n>.json gives its name, its size and the number on top. pool.py packs them, and
deploy/sprites/tables.py adds the names.
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

from pool import SCALE, mixed, save

IVORY = (240, 228, 198)
EDGE = (255, 248, 226)
WORN = (206, 184, 140)
PIP = (52, 34, 38)
ONE = (176, 40, 40)         # the single pip, larger and red, as on an old die
TURN = math.radians(-24)    # how far the die is turned, so that its right side shows too
TILT = math.radians(52)     # how far down the camera looks, so that the top is the face people read
LIGHT = {'top': 1.0, 'left': 0.86, 'right': 0.66}
# Where the pips of a face are, in the face's own -1 to 1
SPOTS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
         5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
         6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
# The two numbers that face the camera under each one on top: neither it nor its opposite
SIDES = {1: (2, 3), 2: (3, 6), 3: (6, 5), 4: (5, 1), 5: (4, 6), 6: (4, 2)}


def flat(x, y, z):
    """A point of the die, z upward, on the picture: turned, then looked down on."""
    across = x * math.cos(TURN) - y * math.sin(TURN)
    away = x * math.sin(TURN) + y * math.cos(TURN)
    return across, -(away * math.sin(TILT) + z * math.cos(TILT))


def die(width, top):
    """The die with that number on top, on a picture that wide."""
    reach = max(flat(x, y, 0)[0] for x in (-1, 1) for y in (-1, 1))
    size = (width / 2 - 2) * SCALE / reach
    levels = [flat(x, y, z)[1] * size for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    height = math.ceil((max(levels) - min(levels)) / SCALE) + 8
    picture = Image.new('RGBA', (width * SCALE, height * SCALE))
    draw = ImageDraw.Draw(picture)
    middle_x, middle_y = picture.width / 2, 4 * SCALE - min(levels)

    def at(point):
        x, y = flat(*point)
        return middle_x + x * size, middle_y + y * size

    faces = {'left': (SIDES[top][0], lambda u, v, d=0: (u, -1 - d, -v)),        # toward the camera, its left
             'right': (SIDES[top][1], lambda u, v, d=0: (1 + d, u, -v)),
             'top': (top, lambda u, v, d=0: (u, -v, 1 + d))}
    for name, (number, place) in faces.items():
        lit = LIGHT[name]
        color = tuple(round(channel * lit) for channel in IVORY)
        corners = [place(u, v) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        draw.polygon([at(corner) for corner in corners], fill=color + (255,))
        # Worn darker toward its rim, and paler in the middle
        for step in range(1, 6):
            part = 1 - step * 0.05
            tone = mixed(tuple(round(channel * lit) for channel in WORN), color, step / 5)
            draw.polygon([at(place(u * part, v * part)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                         fill=tone + (255,))
        big = 0.34 if number == 1 else 0.215
        ink = mixed((0, 0, 0), ONE if number == 1 else PIP, 0.55 + 0.45 * lit)
        for u, v in SPOTS[number]:
            round_spot = [at(place(u * 0.54 + big * math.cos(a), v * 0.54 + big * math.sin(a)))
                          for a in (math.tau * k / 40 for k in range(40))]
            draw.polygon(round_spot, fill=ink + (255,))
            glint = [at(place(u * 0.54 + big * 0.62 * math.cos(a), v * 0.54 + 0.09 + big * 0.62 * math.sin(a)))
                     for a in (math.tau * k / 40 for k in range(40))]
            draw.polygon(glint, fill=mixed(ink, (255, 255, 255), 0.13) + (255,))
    # The three edges that catch the light
    for one, other in (((-1, -1, 1), (1, -1, 1)), ((1, -1, 1), (1, 1, 1)), ((1, -1, 1), (1, -1, -1))):
        draw.line([at(one), at(other)], fill=EDGE + (255,), width=int(1.4 * SCALE))
    small = picture.resize((width, height), Image.Resampling.LANCZOS)
    small.putalpha(small.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return small


def main():
    for path in sorted(Path(__file__).parent.glob('die_[1-6].json')):
        thing = json.loads(path.read_text(encoding='utf-8'))
        save(thing, [die(thing['width'], thing['top'])])


if __name__ == '__main__':
    main()
