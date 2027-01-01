"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, places  # noqa: E402

MAP = 'a4_moor'
SCRIPT = (ROOT / 'npc/custom/cauldron_moor.txt').read_text(encoding='utf-8')
BLOWS = (ROOT / 'npc/custom/act4_blows.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/moor.md').read_text(encoding='utf-8'))
WALK = re.sub(r'\s+', ' ', (ROOT / 'portal/src/wiki/moor.md').read_text(encoding='utf-8'))
DOOR = 302, 46      # where players come in from Gallows Heath
NPCS = places(MAP, SCRIPT)
POTS = list(zip(numbers('.PotX', SCRIPT), numbers('.PotY', SCRIPT), strict=True))
# The spawn boxes, by monster: (x, y, half the width, half the height)
BOXES = {int(mob): tuple(map(int, box.split(','))) for box, mob in
         re.findall(rf'^{MAP},([1-9]\d*,\d+,\d+,\d+)\tmonster\t[^\t]+\t(\d+),', ACT, re.M)}
HOME = tuple(map(int, re.search(rf'^{MAP},(\d+),(\d+)\tboss_monster', ACT, re.M).groups()))
WITCH = 31344


def beside(steps, at):
    """How many steps to a cell within 2 of something nobody stands on, such as a pot, and that cell."""
    return min((steps[x, y], (x, y)) for x in range(at[0] - 2, at[0] + 3) for y in range(at[1] - 2, at[1] + 3)
               if (x, y) in steps)


class PlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.steps = walk_steps(MAP, DOOR)

    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        spots = {who: at for who, at in NPCS.items() if not re.search('line|spot|serve', who)} | {'Grandam': HOME}
        self.assertEqual(len(spots), 6)
        for who, at in spots.items():
            with self.subTest(who):
                beside(self.steps, at)

    def test_yarrow_should_stand_clear_of_the_zones_when_given_every_spawn_box(self):
        x, y = NPCS['Yarrow']
        for mob, (bx, by, w, h) in BOXES.items():
            self.assertGreaterEqual(max(abs(x - bx) - w, abs(y - by) - h), CLEAR, mob)

    def test_pots_should_be_where_the_cauldrons_are_when_given_the_maps_npcs(self):
        self.assertEqual([NPCS[f'Cauldron#moor{k}'] for k in range(3)], POTS)

    def test_pots_should_be_in_the_witches_reach_when_given_their_zone(self):
        x, y, w, h = BOXES[WITCH]
        for px, py in POTS:
            self.assertTrue(abs(px - x) <= w and abs(py - y) <= h, (px, py))

    def test_grandam_should_reach_every_pot_when_she_sets_off_from_home(self):
        reach = number('.DrinkReach', SCRIPT)
        for x, y in POTS:
            self.assertLessEqual(max(abs(x - HOME[0]), abs(y - HOME[1])), reach, (x, y))

    def test_pots_should_be_a_short_run_apart_when_all_three_go_over_in_two_minutes(self):
        for here, there in zip(POTS, POTS[1:] + POTS[:1]):
            steps, _ = beside(walk_steps(MAP, beside(self.steps, here)[1]), there)
            self.assertLessEqual(steps, 45, (here, there))


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        reach, hurt, soon = (numbers(f'$@Blow{name}', BLOWS) for name in ('Reach', 'Hurt', 'In'))
        kinds = numbers('$@BlowMob', BLOWS)
        butcher, witch, horse, eldest = (kinds.index(mob) for mob in (31340, WITCH, 31345, 31699))
        self.assertEqual((soon[butcher], soon[horse]), (1000, 1000))
        blast = re.search(r'"F_MobBlast", .*?, \.BurnReach \+ 1, (\d+), (\d+), (\d+),', SCRIPT).groups()
        for text in (
                f'brews for {number(".Brews", SCRIPT) // 60} minutes and then boils for '
                f'{number(".Boiling", SCRIPT) // 60}',
                f'They take {100 - number(".Hard", SCRIPT)}% less damage',
                f'get {number(".Heals", SCRIPT)}% of their Max HP back',
                f'every {number("$@BlowRest", BLOWS)} seconds',
                f'Get {reach[butcher] + 1} cells away within a second',
                f'from where you stand within {soon[witch] / 1000} seconds',
                f'get {number(".ShroudNear", SCRIPT) + 1} cells away within {number(".ShroudIn", SCRIPT)} seconds',
                f'within {number(".BurnReach", SCRIPT)} cells loses {number(".BurnHurt", SCRIPT)}% of their Max HP',
                f'never in its first {number(".BurnsFirst", SCRIPT) - 1} seconds',
                f'After {number(".BurnsFor", SCRIPT)} seconds it goes off',
                f'lose {blast[0]}% of theirs. An elite loses {blast[1]}% and a boss {blast[2]}%',
                f'A pot within {number(".BurnTips", SCRIPT)} cells falls over',
                f'Every {number(".DrinkEvery", SCRIPT)} seconds** she goes',
                f'which takes her {number(".DrinkTakes", SCRIPT)} seconds',
                f'takes {100 - number(".DrunkTakes", SCRIPT)}% less damage, or gets',
                f'For {number(".StuckFor", SCRIPT)} seconds she can\'t do anything, and takes '
                f'{number(".StuckTakes", SCRIPT) - 100}% more damage',
                f'Every {number(".ServeEvery", SCRIPT)} seconds** a ladleful',
                f'{number(".ServeIn", SCRIPT)} seconds after the ground is marked',
                f'it takes {number(".ServeHurt", SCRIPT)}% of your Max HP',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)
        self.assertIn(f'get {reach[eldest] + 1} cells away within {soon[eldest] / 1000} seconds. It takes '
                      f'{hurt[eldest]}% of your Max HP', WALK)


if __name__ == '__main__':
    unittest.main()
