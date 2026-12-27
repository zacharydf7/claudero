"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from itertools import combinations
from pathlib import Path

from stars.build import walk_steps

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/strangler.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/strangler.md').read_text(encoding='utf-8'))
QUESTS = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
MAP = 'a3_fild01'
NORTH = (215, 336)    # where the way in from Vinehaven ends


def number(name):
    return int(re.search(rf'\.{name} = (\d+);', SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.search(rf'setarray \.{re.escape(name)}, ([\d,\s]+);', SCRIPT)[1].split(',')]


def placed(pattern):
    """The cells of the NPCs whose name matches."""
    return [(int(m[1]), int(m[2])) for m in
            re.finditer(rf'^{MAP},(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{pattern}', SCRIPT, re.M)]


CROSSINGS = list(zip(numbers('CrossX'), numbers('CrossY'), strict=True))
WALLS = [[(x, y + i) if not way else (x + i, y) for i in range(long)] for x, y, long, way in
         zip(numbers('WallX'), numbers('WallY'), numbers('WallLong'), numbers('WallDir'), strict=True)]
PATHS = list(zip(numbers('From'), numbers('To'), strict=True))
TRAILS = [[divmod(int(cell), 1000) for cell in line.split()] for line in
          re.findall(r'"([\d ]+)"', re.search(r'setarray \.@ways\$,(.*?);', SCRIPT, re.S)[1])]
OPEN = set(walk_steps(MAP, NORTH))


def around(closed):
    """The crossings that can be reached from the first with these walls standing, by the map's own cells."""
    shut = OPEN - {cell for wall in closed for cell in WALLS[wall]}
    found, queue = set(), [CROSSINGS[0]]
    while queue:
        x, y = queue.pop()
        if (x, y) in found:
            continue
        found.add((x, y))
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            if (x + dx, y + dy) in shut and (x + dx, y) in shut and (x, y + dy) in shut:
                queue.append((x + dx, y + dy))
    return {at for at in CROSSINGS if at in found}


def joined(closed):
    """Whether the paths that aren't closed join every crossing, as the script's S_Keeps works it out."""
    group = list(range(len(CROSSINGS)))
    for path, (a, b) in enumerate(PATHS):
        if path not in closed:
            group = [group[a] if g == group[b] else g for g in group]
    return len(set(group)) == 1


class WallTests(unittest.TestCase):
    def test_walls_should_close_their_path_when_given_the_map(self):
        self.assertEqual(len(PATHS), number('Paths'))
        self.assertEqual(len(WALLS), number('Walls'))
        self.assertEqual(len(CROSSINGS), number('Crossings'))
        for wall, cells in enumerate(WALLS):
            with self.subTest(wall):
                self.assertLessEqual(set(cells), OPEN)
        # With every wall up, no crossing can be reached from another: each closes the whole width of its path.
        self.assertEqual(around(range(len(PATHS))), {CROSSINGS[0]})

    def test_crossings_should_all_stay_reachable_when_the_script_lets_a_path_close(self):
        self.assertEqual(around([]), set(CROSSINGS))
        for closed in [*combinations(range(len(PATHS)), 1), *combinations(range(len(PATHS)), 2)]:
            with self.subTest(closed):
                self.assertEqual(around(closed) == set(CROSSINGS), joined(closed))
        # Fewer paths than this can't join the crossings, so more than four walls never stand on them.
        self.assertEqual(len(PATHS) - (len(CROSSINGS) - 1), 4)

    def test_dead_ends_should_cut_off_no_crossing_when_the_choking_closes_them(self):
        self.assertEqual(around(range(len(PATHS), len(WALLS))), set(CROSSINGS))

    def test_dead_ends_should_shut_a_clearing_off_when_the_choking_closes_them(self):
        for wall in range(len(PATHS), len(WALLS)):
            with self.subTest(wall):
                left = walk_steps(MAP, CROSSINGS[0], set(WALLS[wall]))
                self.assertLess(len(left), len(OPEN) - len(WALLS[wall]) - 100)

    def test_trails_should_run_from_crossing_to_crossing_when_given_every_path(self):
        self.assertEqual(len(TRAILS), len(PATHS))
        for (a, b), trail in zip(PATHS, TRAILS):
            with self.subTest((a, b)):
                self.assertEqual((trail[0], trail[-1]), (CROSSINGS[a], CROSSINGS[b]))
                self.assertLessEqual(set(trail), OPEN)


    def test_thorns_should_stand_where_the_script_says_when_given_every_trail(self):
        every = {cell for wall in WALLS for cell in wall}
        for path, (at, trail) in enumerate(zip(numbers('WallAt'), TRAILS, strict=True)):
            with self.subTest(path):
                near = set(walk_steps(MAP, trail[0], every))
                self.assertEqual([point in near for point in trail], [2 * k < at for k in range(len(trail))])
                self.assertEqual([point in WALLS[path] for point in trail], [2 * k == at for k in range(len(trail))])

    def test_blood_should_reach_the_end_when_given_the_longest_run(self):
        # The run ends at a crossing at least 60 steps away, the nearest one if none is within 120.
        step, walls = number('WayStep'), numbers('WallAt')
        longest = 0
        for closed in [c for n in range(5) for c in combinations(range(len(PATHS)), n) if joined(c)]:
            far = [[0 if a == b else 9999 for b in range(len(CROSSINGS))] for a in range(len(CROSSINGS))]
            for path, (a, b) in enumerate(PATHS):
                if path not in closed:
                    far[a][b] = far[b][a] = min(far[a][b], (len(TRAILS[path]) - 1) * step)
            for via in range(len(CROSSINGS)):
                far = [[min(d, row[via] + far[via][b]) for b, d in enumerate(row)] for row in far]
            for path, (a, b) in enumerate(PATHS):
                last = len(TRAILS[path]) - 1
                for k in range(last + 1):
                    if path in closed and 2 * k == walls[path]:
                        continue
                    ends = [9999 if path in closed and 2 * k > walls[path] else k * step,
                            9999 if path in closed and 2 * k < walls[path] else (last - k) * step]
                    away = [min(ends[0] + x, ends[1] + y) for x, y in zip(far[a], far[b])]
                    if not any(60 <= d <= 120 for d in away):
                        longest = max(longest, min(d for d in away if d >= 60))
        self.assertEqual(int(re.search(r'\.Blood < (\d+)', SCRIPT)[1]), longest // step + 1)
        self.assertEqual(len(re.findall(r'\t#sgblood\d+\t', SCRIPT)), longest // step + 1)


class PlaceTests(unittest.TestCase):
    def test_heartblooms_should_open_clear_of_everything_else_when_given_every_crossing(self):
        blooms = list(zip(numbers('BloomX'), numbers('BloomY'), strict=True))
        others = [at for at in placed('') if at[0] > 2]
        self.assertEqual(len(blooms), len(CROSSINGS))
        for (x, y), (cx, cy) in zip(blooms, CROSSINGS):
            with self.subTest((x, y)):
                self.assertIn((x, y), OPEN)
                self.assertLessEqual(max(abs(x - cx), abs(y - cy)), 4)
                self.assertGreater(min(max(abs(x - a), abs(y - b)) for a, b in others), 2)

    def test_places_should_be_reachable_when_given_everything_a_player_clicks(self):
        places = [at for at in placed('') if at[0] > 2]    # markers wait at 1,1 and the Heartbloom at 2,2
        self.assertGreater(len(places), 20)
        self.assertEqual([at for at in places if at not in OPEN], [])

    def test_marks_should_be_where_the_things_are_when_given_the_beacons_mandrakes_and_first_page(self):
        marks = re.search(r'setarray \.@x, ([\d, ]+);\r?\n\tsetarray \.@y, ([\d, ]+);', SCRIPT)
        xs, ys = ([int(n) for n in part.split(', ')] for part in marks.groups())
        self.assertEqual(list(zip(xs, ys, strict=True)),
                         placed('Beacon Stone#') + placed('Young Mandrake#') + placed('Torn Page#')[:1])

    def test_log_should_give_every_beam_when_given_the_beacons(self):
        beams = re.search(r'setarray \.Beam\$, (.*?);', SCRIPT, re.S)[1]
        for (x, y), beam in zip(placed('Beacon Stone#'), re.findall(r'"([^"]+)"', beams), strict=True):
            self.assertRegex(QUESTS, rf'\({x}, {y}\) points {beam}\.')


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'Every {number("GrowEvery") // 60} minutes a wall', f'withers after {number("StandsFor") // 60} minutes',
                     f'Every {number("ChokeMin") // 60} to {number("ChokeMax") // 60} minutes it thunders',
                     f'lasts {number("ChokeFor") // 60} minutes', f'or after {number("BloomFor") // 60} minutes, and then',
                     f'everything within {number("ScreamFor")} cells', f'leaves you alone for {number("GrabEvery")}',
                     f'rears up every {number("SwipeEvery")} seconds', f'takes {number("SwipeHurt")}% of your Max HP if',
                     f'loses {number("ThornHurt")}% of their Max HP', f'takes {number("SaplingHurt")}% of your Max HP if',
                     f'takes {number("LeapHurt")}% of your Max HP and stuns',
                     f'back {number("CatMin") // 60} to {number("CatMax") // 60} minutes',
                     f'stays {number("ProwlFor") // 60} minutes at each', f'within {number("LiesFor") // 60} minutes, it heals',
                     f'away from it for {number("IdleFor")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_guide_should_give_every_recipe_when_called(self):
        recipes = re.search(r'setarray \.Recipe\$, (.*?);', SCRIPT, re.S)[1]
        self.assertEqual(re.findall(r'"([^"]+)"', recipes),
                         ['60104 40 60103 25 60682 2', '60104 30 60102 25 60682 1', '60103 30 60102 25 60682 1',
                          '60683 3 60104 20 60102 15', '60684 3 60103 20 60102 15'])
        for text in ('40 Canopy Carapaces, 25 Mandrake Sap and 2 Heartbloom Nectar', '30 Canopy Carapaces, 25 Quill Barbs and 1',
                     '30 Mandrake Sap, 25 Quill Barbs and 1 Nectar', '3 Briarhide Thorns, one from each Briarhide, 20 Canopy',
                     '3 Shadow Fangs, one from each Green Shadow, 20 Mandrake Sap and 15 Quill Barbs'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
