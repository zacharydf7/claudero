"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import flights, map_cells, walk_steps

ROOT = Path(__file__).resolve().parents[1]
ISLES = (ROOT / 'npc/custom/windscar_adrift.txt').read_text(encoding='utf-8')
COIL = (ROOT / 'npc/custom/cloudbreak_coil.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act5.txt').read_text(encoding='utf-8')
MOBS = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/sky.md').read_text(encoding='utf-8').split())
ENTRY = {'a5_isles': (142, 28), 'a5_coil': (58, 312)}
STEP = 17    # unitwalk's longest walk


def numbers(name, script):
    return [int(n) for n in re.search(r'setarray %s, ([\d,\s]+);' % re.escape(name), script)[1].split(',')]


def number(name, script):
    return int(re.search(r'%s = (\d+);' % re.escape(name), script)[1])


def reachable(name, start):
    """Every cell of the map a player can get to from start, on foot and by its flights."""
    over, found, queue = flights(name), set(), [start]
    while queue:
        at = queue.pop()
        if at in found:
            continue
        walked = set(walk_steps(name, at))
        found |= walked
        queue += [to for cell, to in over.items() if cell in walked and to not in found]
    return found


class SkyfallTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_and_boss(self):
        for name, script in (('a5_isles', ISLES), ('a5_coil', COIL)):
            places = [(int(x), int(y)) for x, y in
                      re.findall(r'^%s,(\d+),(\d+),\d\t(?!script\t#|duplicate\(#)' % name, script, re.M)]
            places += [(int(x), int(y)) for x, y in
                       re.findall(r'^%s,(\d+),(\d+),(?:0\twarp|\d\tduplicate\(Waypoint)' % name, ACT, re.M)]
            places += [(int(x), int(y)) for x, y in re.findall(r'\t1,1,%s,(\d+),(\d+)' % name, ACT)]
            places += [(int(x), int(y)) for x, y in re.findall(r'^%s,(\d+),(\d+),0,0\tboss_monster' % name, ACT, re.M)]
            self.assertGreater(len(places), 10, name)
            found = reachable(name, ENTRY[name])
            self.assertEqual([at for at in places if at not in found], [], name)

    def test_spawn_boxes_should_hold_open_ground_when_given_every_spawn(self):
        for name in ENTRY:
            width, _, cells = map_cells(name)
            for x, y, w, h, mob in re.findall(r'^%s,(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)' % name, ACT, re.M):
                open_cells = sum(cells[j * width + i] in (0, 3, 6)
                                 for i in range(int(x) - int(w), int(x) + int(w) + 1)
                                 for j in range(int(y) - int(h), int(y) + int(h) + 1))
                self.assertGreaterEqual(open_cells, 40, (name, x, y, mob))

    def test_courses_should_connect_when_flown_in_order(self):
        takeoff = {int(k): (int(x), int(y)) for x, y, k in
                   re.findall(r'^a5_isles,(\d+),(\d+),4\tduplicate\(IsleFlight\)\t\w+#sf(\d+)', ISLES, re.M)}
        landing = list(zip(numbers('$@FlyX', ISLES), numbers('$@FlyY', ISLES)))
        self.assertEqual(len(takeoff), len(landing))
        post = tuple(int(n) for n in re.search(r'^a5_isles,(\d+),(\d+),4\tscript\tRace Post', ISLES, re.M).groups())
        for course in range(3):
            at = post
            for flight in numbers(f'$@Race{course}_', ISLES):
                self.assertIn(takeoff[flight], walk_steps('a5_isles', at), (course, flight))
                at = landing[flight]
            self.assertIn(post, walk_steps('a5_isles', at), course)

    def test_boss_should_wait_where_a_flight_lands_when_it_flies_on(self):
        landing = set(zip(numbers('$@FlyX', ISLES), numbers('$@FlyY', ISLES)))
        stops = list(zip(numbers('.StopX', ISLES), numbers('.StopY', ISLES)))
        for stop in stops[1:]:
            self.assertIn(stop, landing)

    def test_march_should_walk_its_route_when_given_each_leg(self):
        route = list(zip(numbers('$@MarchX', COIL), numbers('$@MarchY', COIL), strict=True))
        # The standard turns to its next point up to 2 cells before the one it's at, and the armies walk opposite ways.
        for at, to in [*zip(route, route[1:]), *zip(route[1:], route)]:
            for start, steps in walk_steps('a5_coil', at).items():
                if steps <= 2:
                    self.assertLessEqual(walk_steps('a5_coil', start).get(to, STEP + 1), STEP, (start, to))
        self.assertTrue(all(0 < k < len(route) - 1 for k in numbers('.Ambush', COIL)))

    def test_armies_should_match_the_database_when_given_each_side(self):
        sides = {1: set(), 2: set()}
        for mob, body in re.findall(r'^  - Id: (\d+)\n((?:    .*\n)+)', MOBS, re.M):
            if side := re.search(r'^    Side: (\d)', body, re.M):
                sides[int(side[1])].add(int(mob))
        spawned = {int(m) for m in re.findall(r'^a5_coil,[\d,]+\tmonster\t[^\t]+\t(\d+)', ACT, re.M)}
        for side, mobs in sides.items():
            self.assertEqual(set(numbers(f'$@ArmyMobs_{side}', COIL)), mobs)
        self.assertEqual(sides[1] | sides[2], spawned)

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'the next one that counts is {re.search(r"@LandAt = gettimetick\(2\) \+ (\d+);", ISLES)[1]} seconds',
                     f'**Land beside it within {number(".WaitFor", ISLES)} seconds**',
                     f'50% more damage for {number(".Winded", ISLES)} seconds',
                     f'it gets {number(".Rest", ISLES)}% of its HP back',
                     f"isn't through within {number('.Minutes', COIL)} minutes",
                     f"{number('.Every', COIL)} minutes after the last one set out",
                     f'If you leave the ring for {number(".OutFor", COIL) // 1000} seconds',
                     f'the stone rests for {number(".Again", COIL) // 60} minutes'):
            self.assertIn(text, GUIDE)
        self.assertEqual(number('$@ArmyGoodsRate', COIL), 25)    # "a quarter of your kills"
        medals = zip(*(numbers(f'.{medal}', ISLES) for medal in ('Gold', 'Silver', 'Bronze')))
        for course, times in enumerate(medals):
            flown = len(numbers(f'$@Race{course}_', ISLES))
            self.assertIn(f'| {flown} | {" | ".join(f"{t} s" for t in times)} |', GUIDE)
        marks = numbers('.Mark', ISLES)
        self.assertIn(f'At {marks[0]}%, {marks[1]}% and {marks[2]}% of its HP', GUIDE)


if __name__ == '__main__':
    unittest.main()
