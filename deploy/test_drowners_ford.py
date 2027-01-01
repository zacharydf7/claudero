"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import map_cells, walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, places  # noqa: E402

MAP = 'a4_ford'
SCRIPT = (ROOT / 'npc/custom/drowners_ford.txt').read_text(encoding='utf-8')
BLOWS = (ROOT / 'npc/custom/act4_blows.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/ford.md').read_text(encoding='utf-8'))
WALK = re.sub(r'\s+', ' ', (ROOT / 'portal/src/wiki/ford.md').read_text(encoding='utf-8'))
DOOR = 300, 268     # where players come in from the Weeping Fields
LANDING = 38, 46    # where the ferryman of the shore puts them down
NPCS = places(MAP, SCRIPT)
POSTS = [NPCS[f'Ferry Post#ford{k}'] for k in range(14)]
LANDS = list(zip(numbers('.LandX', SCRIPT), numbers('.LandY', SCRIPT), strict=True))
SANDBAR = 11        # the post on the sandbar
BURROWS = [NPCS[f'Burrow#ford{k}'] for k in range(8)]
# The spawn boxes, by monster: (x, y, half the width, half the height)
BOXES = [(int(mob), tuple(map(int, box.split(',')))) for box, mob in
         re.findall(rf'^{MAP},([1-9]\d*,\d+,\d+,\d+)\tmonster\t[^\t]+\t(\d+),', ACT, re.M)]
KEEPER = tuple(map(int, re.search(rf'^{MAP},(\d+),(\d+)\tboss_monster', ACT, re.M).groups()))
SIREN, LADY = 31358, 31350


def box(mob):
    """How far from the middle of their box its monsters can stand: each has a home in it, and comes back within as much
    again of that home (randomize_center_cell)."""
    (x, y, w, h), = (at for who, at in BOXES if who == mob)
    return x, y, 2 * (w - 1), 2 * (h - 1)


class RiverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.width, cls.height, cls.cells = map_cells(MAP)
        # Everything but the river: what's left of the map for somebody who won't swim
        cls.wet = {(x, y) for x in range(cls.width) for y in range(cls.height) if cls.cells[y * cls.width + x] == 3}
        cls.dry = walk_steps(MAP, DOOR, cls.wet)

    def test_every_place_should_be_reachable_on_foot_when_it_isnt_on_the_sandbar(self):
        on_foot = {**NPCS, 'the Toll-Keeper': KEEPER, 'the landing': LANDING}
        for who, at in on_foot.items():
            if re.search('line|spot', who) or who in ('Alms Box', f'Ferry Post#ford{SANDBAR}'):
                continue
            with self.subTest(who):
                self.assertIn(at, self.dry)

    def test_sandbar_should_only_be_reachable_by_ferry_when_given_the_alms_box(self):
        sandbar = walk_steps(MAP, LANDS[SANDBAR], self.wet)
        self.assertNotIn(DOOR, sandbar)
        self.assertIn(NPCS['Alms Box'], sandbar)
        self.assertIn(POSTS[SANDBAR], sandbar)

    def test_current_should_turn_everybody_around_when_they_go_to_the_sandbar_without_the_ferry(self):
        north, west, east = numbers('.Sea', SCRIPT)
        ashore = walk_steps(MAP, LANDS[SANDBAR], self.wet)
        self.assertEqual([at for at in ashore if at[1] > north or not west <= at[0] <= east], [])
        shore = number('.Shore', SCRIPT)
        self.assertEqual([at for at in self.dry if at[1] < shore and west <= at[0] <= east], [])
        for at in (tuple(numbers('.Jetty', SCRIPT)), POSTS[SANDBAR ^ 1]):
            self.assertGreater(at[1], north)
            self.assertIn(at, self.dry)

    def test_ferry_posts_should_save_a_long_walk_when_taken_across(self):
        for k in range(0, len(POSTS), 2):
            for here, there in ((k, k + 1), (k + 1, k)):
                with self.subTest(f'{POSTS[here]} to {POSTS[there]}'):
                    self.assertLessEqual(max(abs(a - b) for a, b in zip(LANDS[here], POSTS[here], strict=True)), 2)
                    if SANDBAR not in (here, there):
                        self.assertGreaterEqual(walk_steps(MAP, LANDS[here], self.wet)[LANDS[there]], 75)

    def test_bell_pool_should_be_harmless_when_the_sirens_swim_in_it(self):
        x, y, harmless = numbers('.Pool', SCRIPT)
        pool = walk_steps(MAP, (x, y), {(i, j) for i in range(self.width) for j in range(self.height)} - self.wet)
        self.assertLessEqual(max(max(abs(i - x), abs(j - y)) for i, j in pool), harmless)
        bx, by, _, _ = box(SIREN)
        self.assertEqual((bx, by), (x, y))


class PlaceTests(unittest.TestCase):
    def test_imke_should_stand_clear_of_the_zones_when_given_every_spawn_box(self):
        x, y = NPCS['Imke Teale']
        for mob, (bx, by, w, h) in BOXES:
            self.assertGreaterEqual(max(abs(x - bx) - w, abs(y - by) - h), CLEAR, mob)

    def test_ladies_should_all_be_watched_when_given_everywhere_they_spawn(self):
        x, y, w, h = box(LADY)
        bx, by, far, tall = numbers('.Bend', SCRIPT)
        self.assertEqual((x, y), (bx, by))
        self.assertGreaterEqual(far, w)
        self.assertGreaterEqual(tall, h)

    def test_burrows_should_be_in_reach_when_a_mudlark_runs_from_anywhere(self):
        steps = walk_steps(MAP, DOOR)   # the river is no obstacle to them
        self.assertEqual([at for at in BURROWS if at not in steps], [])


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        reach, hurt, soon = (numbers(f'$@Blow{name}', BLOWS) for name in ('Reach', 'Hurt', 'In'))
        kinds = numbers('$@BlowMob', BLOWS)
        revenant, shade, siren, pole = (kinds.index(mob) for mob in (31357, 31351, SIREN, 31716))
        for text in (
                f'at {"half" if number(".Slows", SCRIPT) == 100 else "?"} your speed and lose '
                f'{number(".Drowns", SCRIPT)}% of your Max HP every second',
                f'every {number("$@BlowRest", BLOWS)} seconds',
                f'Step 2 cells out of the marked line within {"a second" if soon[revenant] == 1000 else "?"}',
                f'or get {reach[shade] + 1} cells away, within {soon[shade] / 1000} seconds |',
                f'from where you stand within {soon[siren] / 1000} seconds',
                f'she curses you for {number(".CurseFor", SCRIPT) // 1000} seconds',
                f'Every {number(".AskEvery", SCRIPT)} seconds** he holds his hand out for {number(".AskIn", SCRIPT)}',
                f'Everybody within {number(".AskReach", SCRIPT)} cells pays him',
                f'you lose {number(".BrokeHurt", SCRIPT)}% of your Max HP and he shoves',
                f'up to {number(".PaidMost", SCRIPT)}, makes him hit {number(".PaidHits", SCRIPT)}% harder and take '
                f'{number(".PaidTakes", SCRIPT)}% less damage',
                f'or get {reach[pole] + 1} cells away, within {soon[pole] / 1000} seconds. It takes {hurt[pole]}% of your',
                *(f'| {a[0]},{a[1]} and {b[0]},{b[1]} |' for a, b in zip(POSTS[::2], POSTS[1::2], strict=True)),
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)
        most = number('.PaidMost', SCRIPT)
        self.assertIn(f'With {most} Obols he hits {most * number(".PaidHits", SCRIPT)}% harder and takes '
                      f'{most * number(".PaidTakes", SCRIPT)}% less damage, and he drops {most * 2}', WALK)
        self.assertIn(f'the first time {number(".AskFirst", SCRIPT)} seconds into the fight', WALK)


if __name__ == '__main__':
    unittest.main()
