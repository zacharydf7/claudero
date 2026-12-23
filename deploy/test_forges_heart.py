"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import walk_steps
from test_forge import ACT, GUIDE, number, numbers
from test_skyfall import reachable

SCRIPT = (Path(__file__).resolve().parents[1] / 'npc/custom/forges_heart.txt').read_text(encoding='utf-8')
MAP = 'a5_heart'
ENTRY = (159, 21)
SLIT = {(190, 175), (190, 176), (190, 177)}
WALK = 14    # the most steps unitwalk goes around obstacles


def gates():
    """Each valve's cells."""
    valves = {}
    for valve, x, y, wide, up in zip(*(numbers(f'$@Gate{name}', SCRIPT) for name in ('Valve', 'X', 'Y', 'Wide', 'Up')),
                                     strict=True):
        valves.setdefault(valve, set()).update((x, y + i) if up else (x + i, y) for i in range(wide))
    return valves


ANVILS = list(zip(numbers('$@AnvilX', SCRIPT), numbers('$@AnvilY', SCRIPT), strict=True))
GATES = gates()


class ForgesHeartTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_chest_and_boss(self):
        moved = r'script\t#lo|duplicate\((?:#lo|HeartValve|HeartSlit)|script\tHeart#'
        places = [(int(x), int(y)) for x, y in
                  re.findall(rf'^a5_heart,(\d+),(\d+),[0-9]\t(?!{moved})', SCRIPT, re.M)]
        places += [(int(x), int(y)) for x, y in
                   re.findall(r'^a5_heart,(\d+),(\d+),(?:0\twarp|\d\tduplicate\(Waypoint|0,0\tboss_monster)', ACT,
                              re.M)]
        self.assertGreater(len(places), 15)
        found = reachable(MAP, ENTRY)
        self.assertEqual([at for at in places if at not in found], [])

    def test_valves_should_never_leave_a_chamber_alone_when_given_each_pair_that_is_shut(self):
        for shut in range(5):
            walls = GATES[shut] | GATES[(shut + 2) % 5] | SLIT
            parts = [frozenset(k for k, at in enumerate(ANVILS) if at in walk_steps(MAP, anvil, walls))
                     for anvil in ANVILS]
            self.assertEqual(sorted(len(part) for part in set(parts)), [2, 3], shut)

    def test_valves_should_shut_every_way_between_chambers_when_all_are(self):
        walls = set().union(*GATES.values()) | SLIT
        for anvil in ANVILS:
            self.assertEqual([at for at in ANVILS if at in walk_steps(MAP, anvil, walls)], [anvil])

    def test_gates_should_put_whoever_stands_in_them_on_open_ground_when_given_where(self):
        walls = set().union(*GATES.values())
        found = reachable(MAP, ENTRY)
        for at in zip(numbers('$@GateOffX', SCRIPT), numbers('$@GateOffY', SCRIPT), strict=True):
            self.assertIn(at, found)
            self.assertNotIn(at, walls)

    def test_runs_should_lead_to_the_anvil_in_short_legs_when_given_every_way(self):
        points = list(zip(numbers('$@RunX', SCRIPT), numbers('$@RunY', SCRIPT), strict=True))
        first = numbers('$@RunFirst', SCRIPT)
        starts = list(zip(numbers('$@RunFromX', SCRIPT), numbers('$@RunFromY', SCRIPT), strict=True))
        self.assertEqual((len(first), first[-1]), (11, len(points)))
        for way, start in enumerate(starts):
            chamber, own = divmod(way, 2)
            legs = [start, *points[first[way]:first[way + 1]]]
            self.assertEqual(legs[-1], ANVILS[chamber])
            # Every valve but the one they come through is shut.
            through = chamber if own else (chamber + 4) % 5
            walls = SLIT.union(*(cells for valve, cells in GATES.items() if valve != through))
            for at, to in zip(legs, legs[1:]):
                self.assertLessEqual(walk_steps(MAP, at, walls).get(to, 99), WALK, (way, at, to))

    def test_cold_ground_should_have_a_hint_each_when_given_every_patch(self):
        patches = re.findall(r'^a5_heart,(\d+),(\d+),0\tduplicate\(ColdGround\)\t#cold(\d)', SCRIPT, re.M)
        self.assertEqual([int(k) for _x, _y, k in patches], [0, 1, 2, 3, 4])
        self.assertEqual(len(re.search(r'setarray \.@hint\$,(.*?);', SCRIPT, re.S)[1].split('",\n')), 6)

    def test_guide_should_say_what_the_heart_does_when_given_its_numbers(self):
        glows, cycle = number('.Glows', SCRIPT), number('.Cycle', SCRIPT)
        self.assertIn(f'It glows for {glows} seconds out of every {cycle}.', GUIDE)
        self.assertIn(f'takes at least {number(".StageFor", SCRIPT)} seconds', GUIDE)
        self.assertIn(f'holds the blades up for {number(".HelpFor", SCRIPT)} seconds', GUIDE)
        self.assertEqual(number('.Strokes', SCRIPT), 9)
        self.assertIn(f'more than {number(".Reach", SCRIPT)} cells away from her for nine strokes, '
                      f'{number(".Every", SCRIPT)} seconds each', GUIDE)
        spared, usual = map(int, re.search(r'== 2 \? (\d+) : (\d+);\n}', SCRIPT).groups())
        self.assertIn(f'rests for {usual} seconds', GUIDE)
        self.assertIn(f"anvils rest {spared} seconds for you, not {usual}", GUIDE)
        self.assertIn(f"**{re.search(r'#Heartsparks [+]= (\d+)', SCRIPT)[1]} Heartsparks**", GUIDE)


if __name__ == '__main__':
    unittest.main()
