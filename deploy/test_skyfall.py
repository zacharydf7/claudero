"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import struct
import unittest
from itertools import permutations, product
from pathlib import Path

from stars.build import flights, map_cells, walk_steps
from test_clues import lines

ROOT = Path(__file__).resolve().parents[1]
ISLES = (ROOT / 'npc/custom/windscar_adrift.txt').read_text(encoding='utf-8')
COIL = (ROOT / 'npc/custom/cloudbreak_coil.txt').read_text(encoding='utf-8')
RIME = (ROOT / 'npc/custom/rimeholt_asunder.txt').read_text(encoding='utf-8')
VAULT = (ROOT / 'npc/custom/allfathers_vault.txt').read_text(encoding='utf-8')
ORDERS = (ROOT / 'npc/custom/vault_orders.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act5.txt').read_text(encoding='utf-8')
MOBS = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/sky.md').read_text(encoding='utf-8').split())
ENTRY = {'a5_isles': (142, 28), 'a5_coil': (58, 312), 'a5_rime': (216, 290), 'a5_vault01': (140, 27),
         'a5_vault02': (36, 183)}
STEP = 17    # unitwalk's longest walk
WAYS = [way for way in product((-1, 0, 1), repeat=2) if way != (0, 0)]


def numbers(name, script):
    return [int(n) for n in re.search(r'setarray %s, ([\d,\s]+);' % re.escape(name), script)[1].split(',')]


def number(name, script):
    return int(re.search(r'%s = (\d+);' % re.escape(name), script)[1])


def reachable(name, start, over=None):
    """Every cell of the map a player can get to from start, on foot and by the {cell: landing} of over, its flights
    by default."""
    over, found, queue = over or flights(name), set(), [start]
    while queue:
        at = queue.pop()
        if at in found:
            continue
        walked = set(walk_steps(name, at))
        found |= walked
        queue += [to for cell, to in over.items() if cell in walked and to not in found]
    return found


def garden_and_summit():
    """The open cells in the middle of the Vault's second floor, inside the ring of courts and roads."""
    width, _, cells = map_cells('a5_vault02')
    return [(x, y) for x, y in product(range(112, 188), range(78, 222)) if cells[y * width + x] in (0, 3)]


class SkyfallTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_and_boss(self):
        for name, script in zip(ENTRY, (ISLES, COIL, RIME, VAULT, ORDERS)):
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
        for name in (*ENTRY, 'a5_works', 'a5_beds', 'a5_heart'):
            width, _, cells = map_cells(name)
            for x, y, w, h, mob, count in re.findall(
                    r'^%s,(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+),(\d+)' % name, ACT, re.M):
                open_cells = sum(cells[j * width + i] in (0, 3, 6)
                                 for i in range(int(x) - int(w), int(x) + int(w) + 1)
                                 for j in range(int(y) - int(h), int(y) + int(h) + 1))
                self.assertGreaterEqual(open_cells, max(30, 8 * int(count)), (name, x, y, mob))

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

    def test_flights_should_be_the_only_way_over_when_they_cross_a_gap(self):
        for name in ('a5_isles', 'a5_coil'):
            for takeoff, landing in flights(name).items():
                self.assertNotIn(landing, walk_steps(name, takeoff), (name, takeoff))

    def test_boss_should_wait_where_a_flight_lands_when_it_flies_on(self):
        landing = set(zip(numbers('$@FlyX', ISLES), numbers('$@FlyY', ISLES)))
        stops = list(zip(numbers('.StopX', ISLES), numbers('.StopY', ISLES)))
        for stop in stops[1:]:
            self.assertIn(stop, landing)

    def test_cracked_edges_should_drop_off_when_something_slides_over_them(self):
        data = (ROOT / 'client-patch/data/a5_rime.gat').read_bytes()
        width, = struct.unpack_from('<I', data, 6)

        def cell(x, y):
            *corners, kind = struct.unpack_from('<4fI', data, 14 + 20 * (y * width + x))
            return -sum(corners) / 4, kind == 0     # the corners' heights grow downward

        seals = [(int(x), int(y)) for x, y in re.findall(r"^a5_rime,(\d+),(\d+),\d\t\S+\tGiants' Seal#", RIME, re.M)]
        self.assertEqual(len(seals), 3)
        for x0, y0, x1, y1 in zip(*(numbers(f'.Sea{side}', RIME) for side in ('X1', 'Y1', 'X2', 'Y2')), strict=True):
            drops = []    # for each slide that something stops in the box, whether that's the edge
            for x, y in product(range(x0, x1 + 1), range(y0, y1 + 1)):
                height, is_open = cell(x, y)
                for u, v in WAYS:
                    if is_open and cell(x - u, y - v)[1] and not cell(x + u, y + v)[1]:
                        drops.append(min(cell(x + u * k, y + v * k)[0] for k in (1, 2, 3)) < height - 6)
                        self.assertFalse([seal for seal in seals if max(abs(x - seal[0]), abs(y - seal[1])) <= 4], (x, y))
            self.assertGreater(sum(drops), 0.9 * len(drops), (x0, y0))

    def test_blocks_should_reach_their_marks_when_shoved_one_after_another(self):
        width, _, cells = map_cells('a5_rime')
        marks = list(zip(numbers('.MarkX', RIME), numbers('.MarkY', RIME), strict=True))
        far = number('.Far', RIME)

        def shoved(start, mark, others):
            """Where the block ends up near its mark, or None if it can't get there."""
            queue, seen = [start], {start}
            free = lambda x, y: cells[y * width + x] in (0, 3) and (x, y) not in others  # noqa: E731
            for x, y in queue:
                if max(abs(x - mark[0]), abs(y - mark[1])) <= 1:
                    return x, y
                for u, v in WAYS:
                    if free(x - u, y - v):    # where the player stands
                        steps = next((k for k in range(far) if not free(x + u * (k + 1), y + v * (k + 1))), far)
                        to = x + u * steps, y + v * steps
                        if to not in seen:
                            seen.add(to)
                            queue.append(to)
            return None

        def solved(order):
            blocks = list(zip(numbers('.StartX', RIME), numbers('.StartY', RIME), strict=True))
            for k in order:
                blocks[k] = shoved(blocks[k], marks[k], [block for i, block in enumerate(blocks) if i != k])
                if not blocks[k]:
                    return False
            return True

        self.assertTrue(any(solved(order) for order in permutations(range(3))))

    def test_vaults_middle_should_stay_empty_when_given_every_spawn_box(self):
        middle = garden_and_summit()
        for x, y, w, h in re.findall(r'^a5_vault02,(\d+),(\d+),(\d+),(\d+)\tmonster', ACT, re.M):
            x, y, w, h = int(x), int(y), int(w), int(h)
            self.assertFalse([at for at in middle if abs(at[0] - x) <= w and abs(at[1] - y) <= h], (x, y))

    def test_orders_should_cover_the_summit_when_the_chair_is_taken(self):
        areas = {tuple(map(int, area)) for area in
                 re.findall(r'getareaunits\(BL_PC, [^,]+, (\d+), (\d+), (\d+), (\d+),', ORDERS)}
        areas = [area for area in areas if area[2] - area[0] > 10]    # the others are the chair
        self.assertEqual(len(areas), 1)
        x0, y0, x1, y1 = areas[0]
        summit = [(x, y) for x, y in garden_and_summit() if y >= 148]
        self.assertEqual([(x, y) for x, y in summit if not (x0 <= x <= x1 and y0 <= y <= y1)], [])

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

    def test_guide_should_give_the_later_maps_numbers_when_called(self):
        marks = numbers('.Mark', VAULT)
        for text in (f'loses {number(".WallHurt", RIME)}% of its Max HP', f'both lose {number(".MobHurt", RIME)}%',
                     f'Tempering Stone from {number(".Price", RIME)} of them',
                     f'**Every {number(".Shove", RIME)}% of its HP you take knocks it a step back down,** once every '
                     f'{number(".ShoveEvery", RIME)} seconds at most, and every {number(".CrawlEvery", RIME)} seconds',
                     f'warms itself, {number(".Warm", RIME)}% of its HP each time',
                     f'At {marks[0]}%, {marks[1]}% and {marks[2]}% of his HP',
                     f'he hits {number(".Bare", VAULT)}% harder each time instead',
                     f'**Sit in the empty chair for {number(".SitFor", ORDERS)} seconds,**',
                     f'you lose {number(".Wrong", ORDERS)}% of your Max HP'):
            self.assertIn(text, GUIDE)
        self.assertEqual((numbers('.StepX', RIME)[number('.Start', RIME)], number('.Start', RIME)), (251, 5))
        self.assertEqual(number('.Warms', RIME), 3)     # "After the third time"
        self.assertEqual(number('.Another', ORDERS), 60)    # "once a minute"
        self.assertEqual(number('.Again', ORDERS), 3600)    # "for an hour"

    def test_six_fakes_should_have_the_scripts_answer_only_when_given_every_fact(self):
        # Halls 1-3 are the south arm, 4-6 the west, 7-9 the east and 10-12 the north, each from the middle hall out.
        relic = dict(enumerate(numbers('$@HallRelic[1]', VAULT), 1))
        pairs = [[hall for hall in relic if relic[hall] == k] for k in range(6)]

        def facts_hold(copies):
            real = {hall for pair, copy in zip(pairs, copies) for hall in pair if hall != pair[copy - 1]}
            return (len(real & {1, 4, 7, 10}) == 2 and len(real & {4, 5, 6}) == 1 and len(real & {10, 11, 12}) == 1
                    and 12 not in real and 3 not in real and 8 in real)

        self.assertEqual((relic[3], relic[8]), (2, 3))  # the nails name the Cup and the Ring
        self.assertEqual([c for c in product((1, 2), repeat=6) if facts_hold(c)], [tuple(numbers('.Copy', VAULT))])

    def test_six_fakes_notes_should_give_each_relics_arms_when_given_the_halls(self):
        relic = numbers('$@HallRelic[1]', VAULT)
        notes = [line for line in lines('97014') if line.startswith('The ')]
        for k, line in enumerate(notes):
            arms = [('south', 'west', 'east', 'north')[i // 3] for i in range(12) if relic[i] == k]
            self.assertEqual(re.findall(r'(\w+) arm', line), arms)
        self.assertEqual(len(notes), 6)


if __name__ == '__main__':
    unittest.main()
