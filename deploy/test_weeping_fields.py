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

MAP = 'a4_fild02'
SCRIPT = (ROOT / 'npc/custom/weeping_fields.txt').read_text(encoding='utf-8')
BLOWS = (ROOT / 'npc/custom/act4_blows.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/fields.md').read_text(encoding='utf-8'))
WALK = re.sub(r'\s+', ' ', (ROOT / 'portal/src/wiki/fields.md').read_text(encoding='utf-8'))
DOOR = 343, 322     # where players come in from Gallows Heath
NPCS = places(MAP, SCRIPT)
# The spawn boxes: (x, y, half the width, half the height)
BOXES = [tuple(map(int, box.split(','))) for box in re.findall(rf'^{MAP},([1-9]\d*,\d+,\d+,\d+)\tmonster\t', ACT, re.M)]
LIGHT = number('.LightX', SCRIPT), number('.LightY', SCRIPT)
DRY = numbers('.Dry', SCRIPT)


def spots(name):
    return list(zip(numbers(f'.{name}X', SCRIPT), numbers(f'.{name}Y', SCRIPT), strict=True))


class PlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.steps = walk_steps(MAP, DOOR)

    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        self.assertEqual(len(NPCS), 18)
        everything = [*NPCS.values(), *spots('Lane'), *spots('Letter'), LIGHT, tuple(numbers('.Shore', SCRIPT))]
        self.assertEqual([at for at in everything if at not in self.steps], [])

    def test_npcs_should_stand_clear_of_the_zones_when_they_arent_what_the_zone_is_for(self):
        # The headstones stand among the widows on purpose: a wrong one calls one more.
        for who, at in NPCS.items():
            if not who.startswith('Headstone'):
                with self.subTest(who):
                    self.assertGreaterEqual(min(max(abs(at[0] - x) - w, abs(at[1] - y) - h) for x, y, w, h in BOXES),
                                            CLEAR)

    def test_causeway_box_should_hold_the_causeway_and_the_island_only_when_given_the_way_over(self):
        x0, y0, x1, y1 = numbers('.Over', SCRIPT)
        held = {who for who, (x, y) in NPCS.items() if x0 <= x <= x1 and y0 <= y <= y1}
        self.assertEqual(held, {'The Light', 'Coat in the Reeds', 'Drowned Chest'})
        shore_x, shore_y = numbers('.Shore', SCRIPT)
        self.assertFalse(x0 <= shore_x <= x1 and y0 <= shore_y <= y1)
        # Nothing of the island is outside the box: whatever can't be reached around it is in it
        box = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        around = walk_steps(MAP, (shore_x, shore_y), box)
        self.assertEqual([at for at in self.steps if at not in box and at not in around], [])
        # Nobody stands in the box who hasn't come over its south edge
        bank = walk_steps(MAP, (shore_x, shore_y), {(x, y0) for x in range(x0, x1 + 1)})
        self.assertEqual([at for at in bank if x0 <= at[0] <= x1 and y0 <= at[1] <= y1], [])

    def test_lane_should_always_have_a_spot_in_reach_when_somebody_walks_in(self):
        lane = spots('Lane')
        for at, to in zip(lane, lane[1:]):
            self.assertLessEqual(walk_steps(MAP, at)[to], 14, (at, to))

    def test_flood_should_leave_room_to_stand_when_its_at_its_highest(self):
        self.assertEqual(DRY, sorted(DRY, reverse=True))
        dry = [at for at in self.steps if max(abs(at[0] - LIGHT[0]), abs(at[1] - LIGHT[1])) <= DRY[-1]]
        self.assertGreater(len(dry), 80)


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        blow = dict(zip(numbers('$@BlowMob', BLOWS), zip(*(numbers(f'$@Blow{name}', BLOWS)
                                                           for name in ('Reach', 'In', 'Hurt'))), strict=True))
        for mob in (31349, 31348, 31347):
            self.assertEqual(blow[mob][:2], (2, 1000))
        for text in (
                f'every {number(".KeenEvery", SCRIPT)} seconds or so each one near you lifts her veil, and '
                f'{number(".KeenIn", SCRIPT)} seconds later everybody within {number(".KeenReach", SCRIPT)} cells',
                f'Get {number(".KeenReach", SCRIPT) + 1} cells away',
                'Get 3 cells away within a second |',
                f'from where you stand within {blow[31346][1] / 1000} seconds',
                f'howls three times, {number(".HowlEvery", SCRIPT)} seconds apart',
                f'cowers for {number(".DogCowers", SCRIPT)} seconds',
                f'the marked line, for {blow[31401][2]}% of your Max HP',
                f'comes back after {number("$@WeepDogRestFor", SCRIPT) // 60} minutes',
                f'every {number(".LureEvery", SCRIPT)} seconds it turns toward up to three',
                f'loses {number(".LureHurt", SCRIPT)}% of their Max HP',
                f'come out of the pool every {number(".ProcessionEvery", SCRIPT)} seconds',
                f'a little more every {number(".FloodEvery", SCRIPT)} seconds',
                f'you lose {number(".FloodHurt", SCRIPT)}% of your Max HP every second',
                f'In the end it\'s dry for {DRY[-1]} cells',
                f'only a lantern for {number("$@WeepLightRestFor", SCRIPT) // 60} minutes, or until',
                f'while you carry {number(".LetterNeeds", SCRIPT)} Sorrow',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_give_the_dry_cells_when_the_pool_rises(self):
        self.assertEqual({a - b for a, b in zip(DRY, DRY[1:])}, {2})
        self.assertEqual(NPCS['The Light'], (LIGHT[0], LIGHT[1] + 3))
        self.assertIn(f"dry for {DRY[0]} cells around the middle of the island, 3 cells south of the lantern, and then "
                      f"for 2 fewer every {number('.FloodEvery', SCRIPT)} seconds, until it's {DRY[-1]}", WALK)

    def test_walkthrough_should_name_the_true_graves_when_given_the_scripts_order(self):
        for i, clerk in enumerate(('Barnaby Penn', 'Tom Inkley', 'Linus Rook', 'Edmund Sumner')):
            stones = [NPCS[f'Headstone#wf{k}'] for k in range(8)]
            x, y = stones[i * 2]
            self.assertRegex(WALK, rf'\*\*{clerk},\*\*[^*]*at {x}, {y}\.')


if __name__ == '__main__':
    unittest.main()
