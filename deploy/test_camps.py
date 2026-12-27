"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import struct
import unittest
from collections import defaultdict
from math import dist
from pathlib import Path

from PIL import Image

from stars.build import map_cells, walk_steps

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = '\n'.join(path.read_text(encoding='utf-8') for path in sorted((ROOT / 'npc/custom').glob('*.txt')))
CAMPS = ['a1_camp', 'a2_camp', 'a3_camp', 'a4_camp', 'a5_camp']    # test_loose_roots.py walks Selvage, a6_camp
ARRIVAL = (80, 74)    # where the waypoint, the Kafras and @go bring players
ARRIVALS = dict.fromkeys(CAMPS, ARRIVAL) | {'market': (80, 73)}    # @market and the Market Porters
FIRE = (80, 84)
# "Hatter#a2" and "Hatter#a3" are the same person; a leader or an expedition's giver is only in their own camp.
NPC = re.compile(r'^(a[1-6]_camp),(\d+),(\d+),\d+\t(?:script|shop|duplicate\([^)]*\))\t([^\t#:]+)', re.M)
SPOT = re.compile(r'"?\b(a[1-5]_camp|market)"?, ?(\d+), ?(\d+)')
VENTURE_EXIT = re.compile(r"""'ExitMap\$ = "(a[1-5]_camp|market)";\s+'ExitX = (\d+);\s+'ExitY = (\d+);""")
INSTANCE_EXIT = re.compile(r"""'ExitMap\$ = "a" \+ 'Act \+ "_camp";\s+'ExitX = (\d+);\s+'ExitY = (\d+);""")

WARP = re.compile(r'^([\w@]+),(\d+),(\d+),\d+\t(?:warp\t|(?:script|duplicate\([^)]*\))\t[^\t]+\tWARPNPC)', re.M)
MINIMAPS = ROOT / 'client-patch/data/texture/유저인터페이스/map'
VILLA = ROOT / 'npc/re/instances/VillaofDeception.txt'    # an official script on a map whose minimap is ours


def row(name):
    return re.search(r'setarray %s, ([\d,\s]+);' % re.escape(name), SCRIPTS)[1].replace(' ', '').split(',')


def spots():
    """(map, x, y) for every cell of the camps and the Market Square that scripts and warps name, together or in
    variables of their own."""
    found = SPOT.findall(SCRIPTS) + VENTURE_EXIT.findall(SCRIPTS)
    exits = INSTANCE_EXIT.findall(SCRIPTS)
    back = list(zip(row('$@MemBackX'), row('$@MemBackY')))
    for act, camp in enumerate(CAMPS, 1):
        found += [(camp, *exit) for exit in exits] + [(camp, *back[act])]
    return [(camp, int(x), int(y)) for camp, x, y in found]


class CampsTests(unittest.TestCase):
    def test_services_should_stand_on_the_same_cell_when_camps_share_them(self):
        cells = defaultdict(set)
        camps = defaultdict(set)
        for camp, x, y, name in NPC.findall(SCRIPTS):
            cells[name].add((int(x), int(y)))
            camps[name].add(camp)
        shared = {name for name in cells if len(camps[name]) > 1}
        self.assertGreater(len(shared), 15)
        self.assertEqual({name: cells[name] for name in shared if len(cells[name]) > 1}, {})

    def test_camp_spots_should_be_reachable_when_players_arrive(self):
        self.assertEqual([exit[1:] for exit in VENTURE_EXIT.findall(SCRIPTS) if exit[0] != 'market'],
                         [('65', '62')] * 5)
        self.assertEqual(len(INSTANCE_EXIT.findall(SCRIPTS)), 1)
        found = spots()
        self.assertLessEqual({(name, *arrival) for name, arrival in ARRIVALS.items()}, set(found))
        steps = {name: walk_steps(name, arrival) for name, arrival in ARRIVALS.items()}
        self.assertEqual([spot for spot in found if spot[1:] not in steps[spot[0]]], [])

    def test_players_should_arrive_by_the_fire_when_starting_returning_or_using_go(self):
        for path in ('deploy/render-config.sh', 'renewal/conf/char_conf.txt'):
            config = (ROOT / path).read_text(encoding='utf-8')
            self.assertEqual(set(re.findall(r'^start_point\w*: (.+)$', config, re.M)), {'a1_camp,%d,%d' % ARRIVAL}, path)
        waypoints = [(int(row(f'$@A{act}WaypointX')[0]), int(row(f'$@A{act}WaypointY')[0])) for act in range(1, 6)]
        self.assertEqual(waypoints, [ARRIVAL] * 5)
        source = (ROOT / 'src/map/atcommand.cpp').read_text(encoding='utf-8')
        go = re.findall(r'\{ "(a\d_camp)",\s+(\d+),\s+(\d+) \}', source)
        self.assertEqual(go, [(camp, *map(str, ARRIVAL)) for camp in CAMPS])

    def test_fireside_seats_should_be_raised_and_reachable_when_players_arrive(self):
        for camp in [*CAMPS, 'a6_camp']:
            ground = (ROOT / f'client-patch/data/{camp}.gat').read_bytes()
            width, = struct.unpack_from('<I', ground, 6)

            def height(x, y):
                return -struct.unpack_from('<f', ground, 14 + (y * width + x) * 20)[0]
            seats = [cell for cell in walk_steps(camp, ARRIVAL)
                     if dist(cell, FIRE) <= 10 and height(*cell) > height(*ARRIVAL) + 3]
            self.assertGreaterEqual(len(seats), 8, camp)

    def test_minimaps_should_show_a_red_dot_where_warps_stand_when_given_every_map(self):
        warps = {}
        for name, x, y in WARP.findall(SCRIPTS + '\n' + VILLA.read_text(encoding='utf-8')):
            warps.setdefault(name, []).append((int(x), int(y)))
        ours = [path for path in MINIMAPS.glob('*.bmp') if (ROOT / f'client-patch/data/{path.stem}.gat').exists()]
        self.assertLessEqual({*CAMPS, 'a6_camp'}, {path.stem for path in ours} & set(warps))
        for path in ours:
            width, height, _ = map_cells(path.stem)
            with Image.open(path) as image:
                # The picture is a square as wide as the map's longer side, with the map in its middle.
                cell = image.width / max(width, height)
                dots = [(int(image.width / 2 + (x + 0.5 - width / 2) * cell),
                         int(image.height / 2 - (y + 0.5 - height / 2) * cell)) for x, y in warps.get(path.stem, [])]
                pixels = image.convert('RGB').tobytes()
                red = {(at % image.width, at // image.width) for at in range(len(pixels) // 3)
                       if pixels[3 * at:3 * at + 3] == b'\xff\0\0'}
            self.assertEqual([dot for dot in dots if dot not in red], [], path.stem)
            self.assertEqual([spot for spot in red if all(max(abs(spot[0] - x), abs(spot[1] - y)) > 6 for x, y in dots)],
                             [], path.stem)


if __name__ == '__main__':
    unittest.main()
