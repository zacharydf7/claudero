"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells

SCRIPT = (Path(__file__).resolve().parents[1] / 'npc/custom/glassfall.txt').read_text(encoding='utf-8')
WALKABLE = 0, 3, 6


def numbers(name):
    return [int(n) for n in re.search(re.escape(name) + r', ([\d,\s]+);', SCRIPT)[1].split(',')]


class GlassfallTests(unittest.TestCase):
    def test_open_sides_should_match_the_maze_when_given_every_room(self):
        width, _, cells = map_cells('a2_sealed')
        rooms = numbers('setarray .Open')
        self.assertEqual(len(rooms), 256)
        for room, sides in enumerate(rooms):
            x, y = 10 + room % 16 * 14, 10 + room // 16 * 14
            for side, (dx, dy) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
                # Open when at least three straight lines of cells lead from this room into the next.
                lines = sum(all(cells[(y + dy * step + dx * off) * width + x + dx * step + dy * off] in WALKABLE
                                for step in range(4, 11)) for off in range(-4, 5)) if (
                    0 <= room % 16 + dx < 16 and 0 <= room // 16 + dy < 16) else 0
                self.assertEqual(bool(sides & 1 << side), lines >= 3, (room, side))

    def test_mirrors_should_end_the_light_on_the_place_when_faced_as_the_menu_faces_them(self):
        faces = {first // 3: numbers(f'setarray $@GlassFaces[{first}]') for first in range(0, 15, 3)}
        for place in range(1, 7):
            turned = numbers(f'setarray .Face[{place * 5}]')
            mirror, end = 0, 10
            while end >= 10:
                end = faces[mirror][turned[mirror]]
                mirror = end - 10
            self.assertEqual(end, place)
