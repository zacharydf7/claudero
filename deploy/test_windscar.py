"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, engine, near, places  # noqa: E402

STORM, PEOPLE, ELITES, BLOWS, ACT, TOMBS = (
    (ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
    for name in ('windscar', 'windscar_people', 'act5_elites', 'act4_blows', 'act5', 'tombs'))
ENGINE = (ROOT / 'src/map/storm.hpp').read_text(encoding='utf-8')
GUIDE, WALK = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{page}/heights.md').read_text(encoding='utf-8'))
               for page in ('guides', 'wiki'))
MAP = 'a5_fild01'
PLACES = places(MAP, PEOPLE)
STEPS = walk_steps(MAP, (200, 367))
OWL = 31413


def tour(cloud):
    return list(zip(numbers(f'.WayX{cloud}', STORM), numbers(f'.WayY{cloud}', STORM), strict=True))


class CalledTests(unittest.TestCase):
    def test_what_a_player_called_should_be_left_alone_when_a_script_looks_at_what_is_near(self):
        # Tamsin's Bell calls goats that fight for a player. An elite's minions have a master too: the elite.
        ridge = (ROOT / 'npc/custom/cloudbreak.txt').read_text(encoding='utf-8')
        loops = re.findall(r'getareaunits\(BL_MOB.*\n\t+for .*\n(?:.*\n)?(.*getunitdata.*\n(?:.*\n){4})',
                           STORM + PEOPLE + ridge)
        self.assertEqual(len(loops), 4)
        for loop in loops:
            with self.subTest(loop):
                self.assertRegex(loop, r'getunittype\(\.@\w+\[UMOB_MASTERAID\]\) == BL_PC')


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for name, at in PLACES.items():
            with self.subTest(name):
                # The posts and the nest are models nobody can stand in.
                self.assertTrue(near(at, 3 if name == 'Great Nest' else 1, STEPS))

    def test_places_should_be_clear_of_the_zones_when_given_every_spawn_box(self):
        boxes = [tuple(map(int, box)) for box in
                 re.findall(rf'^{MAP},([1-9]\d*),(\d+),(\d+),(\d+)\tmonster\t', ACT, re.M)]
        self.assertEqual(len(boxes), 4)
        for name, at in PLACES.items():
            for x, y, w, h in boxes:
                with self.subTest(f'{name}, {x}, {y}'):
                    self.assertGreaterEqual(max(abs(at[0] - x) - w, abs(at[1] - y) - h), CLEAR)

    def test_owl_should_come_back_to_its_nest_when_called(self):
        spawn = tuple(map(int, re.search(rf'^{MAP},(\d+),(\d+)\tboss_monster\t[^\t]+\t{OWL},', ACT, re.M).groups()))
        called = re.search(rf'callfunc "F_CallBoss", {OWL}, (\d+), (\d+), \.@on,', PEOPLE)
        self.assertEqual(spawn, tuple(map(int, called.groups())))
        self.assertIn(spawn, STEPS)


class CloudTests(unittest.TestCase):
    def test_tours_should_be_walkable_when_a_cloud_goes_from_one_way_point_to_the_next(self):
        for cloud in range(3):
            with self.subTest(cloud):
                self.assertTrue(all(at in STEPS for at in tour(cloud)))
                # An NPC walks a cell a second, and stands still for as long again before it goes on.
                longest = max(max(abs(x - to_x), abs(y - to_y)) for (x, y), (to_x, to_y) in pairwise(tour(cloud)))
                self.assertLessEqual(longest * 2, number('.GoEvery', STORM))

    def test_tours_should_cross_what_needs_a_cloud_when_followed_to_their_end(self):
        golems = [tuple(map(int, box)) for box in
                  re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\tLodestone Golem\t', ACT, re.M)]
        for x, y, w, h in golems:
            self.assertTrue(any(abs(at[0] - x) < w and abs(at[1] - y) < h for at in tour(2)))

    def test_charge_should_fill_before_the_cloud_leaves_when_somebody_waits_in_its_way(self):
        # Ten seconds under it, while it's over the same spot for its rest and the cells of its reach on both sides.
        self.assertLess(number('.PicksUp', STORM) * engine('STATIC_MOST', ENGINE),
                        number('.GoEvery', STORM) / 2 + number('.Reach', STORM))


class QuestTests(unittest.TestCase):
    def test_herd_should_have_a_name_for_every_goat_when_the_bell_is_rung(self):
        names = re.search(r'setarray \.@names\$, ([^;]+);', PEOPLE)[1]
        most = int(re.search(r'A5Herd >= (\d+)', PEOPLE)[1])
        self.assertEqual(len(re.findall(r'"[^"]+"', names)), most)

    def test_eggs_should_be_one_pair_for_each_cloud_when_they_are_placed(self):
        self.assertEqual(len(re.findall(r'\tGlowing Egg#ws\d\t', PEOPLE)), 6)

    def test_reading_should_come_from_the_cloud_it_was_filled_under_when_let_go_elsewhere(self):
        self.assertRegex(STORM, r'if \(getstatus\(SC_STATIC, 1\) == 5\)\s*@staticfrom = \.@c \+ 1;')
        self.assertRegex(STORM, r'A5Storms \|= 1 << @staticfrom - 1;')


class TextTests(unittest.TestCase):
    def test_elites_should_have_something_to_give_on_each_map_when_given_their_lists(self):
        maps = re.search(r'setarray \$@BornMaps\$, ([^;]+);', ELITES)[1]
        self.assertEqual(len(numbers('$@BornGoods', ELITES)), maps.count(',') + 1)

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        most, adds = engine('STATIC_MOST', ENGINE), engine('STATIC_ADDS', ENGINE)
        self.assertEqual(most * adds, 100)      # "twice the damage"
        for text in (
                f'hits {number(".Charged", STORM)}% harder', f'Every {number(".PicksUp", STORM)} seconds under a cloud',
                f'{adds}% more damage for each', f'jumps to {engine("STATIC_JUMPS", ENGINE)} more monsters within '
                f'{engine("STATIC_REACH", ENGINE)} cells', f'one every {number(".Loses", STORM)} seconds',
                f'Lightning strikes every {number(".StrikeEvery", STORM)} seconds',
                f'It takes {number(".Strikes", STORM)}% of your Max HP',
                f"and {number('.StrikesMob', STORM)}% of a monster's",
                f'within {number(".Sees", STORM)} cells in front of it',
                f'lets the charge go, for {number("$@BornHurts", ELITES)}% of your Max HP. Get '
                f'{number("$@BornReach", ELITES) + 1} cells away',
                f'every {number(".DiveEvery", STORM)} seconds, or every {number(".DiveHalf", STORM)} below half',
                f'spreads its wings** every {number(".ClapEvery", STORM)} seconds',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)
        self.assertEqual(number('$@BornEvery', ELITES), 25)     # "a quarter of its HP"

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        cost = re.search(rf'setarray \.Cost{OWL}, (\d+), (\d+);', TOMBS)
        self.assertEqual(cost[1], '60905')
        for text in (
                f'call it for {cost[2]} Storm-Gray Feathers', f'after {number(".EggRest", STORM)} seconds',
                f'after {number(".EggStays", STORM)} seconds', f'every {number(".GoEvery", STORM)} seconds',
                'takes ' + re.search(r'progressbar "FFE070", (\d+);', PEOPLE)[1] + ' seconds',
        ):
            with self.subTest(text):
                self.assertIn(text, WALK)


if __name__ == '__main__':
    unittest.main()
