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

CHURCH, CRYPT = 'a4_abbey01', 'a4_abbey02'
SCRIPT = (ROOT / 'npc/custom/ashen_cathedral.txt').read_text(encoding='utf-8')
BLOWS = (ROOT / 'npc/custom/act4_blows.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/cathedral.md').read_text(encoding='utf-8'))
WALK = re.sub(r'\s+', ' ', (ROOT / 'portal/src/wiki/cathedral.md').read_text(encoding='utf-8'))
DOOR, NAVE, STAIR = (51, 12), (13, 201), (149, 11)    # the church door, the door on into the nave, and the crypt
UPSTAIRS, DOWNSTAIRS = places(CHURCH, SCRIPT), places(CRYPT, SCRIPT)
CIRCLES = list(zip(numbers('$@HallowX', SCRIPT), numbers('$@HallowY', SCRIPT), strict=True))
REACH = number('$@HallowReach', SCRIPT)
SAINT, ABBOT, WARDEN, BISHOP = 31365, 31405, 31406, 31031


def spawns(map_):
    """The map's zones: (monster, x, y, half the width, half the height)."""
    return [(int(mob), *map(int, box.split(','))) for box, mob in
            re.findall(rf'^{map_},([1-9]\d*,\d+,\d+,\d+)\tmonster\t[^\t]+\t(\d+),', ACT, re.M)]


def boss(mob):
    return tuple(map(int, re.search(rf'^a4_abbey0\d,(\d+),(\d+)\tboss_monster\t[^\t]+\t{mob},', ACT, re.M).groups()))


def apart(one, other):
    return max(abs(one[0] - other[0]), abs(one[1] - other[1]))


class PlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.church, cls.crypt = {*walk_steps(CHURCH, DOOR), *walk_steps(CHURCH, NAVE)}, walk_steps(CRYPT, STAIR)

    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for steps, who in ((self.church, {**UPSTAIRS, 'the Abbot': boss(ABBOT)}),
                           (self.crypt, {**DOWNSTAIRS, 'the Bellwarden': boss(WARDEN), 'the Bishop': boss(BISHOP)})):
            for name, at in who.items():
                if at != (1, 1):        # the marks and the bodies, which a script moves
                    with self.subTest(name):
                        self.assertIn(at, steps)

    def test_circles_should_be_open_ground_when_monsters_are_led_into_them(self):
        for x, y in CIRCLES:
            cells = [(i, j) for i in range(x - REACH, x + REACH + 1) for j in range(y - REACH, y + REACH + 1)]
            with self.subTest((x, y)):
                self.assertGreater(sum(cell in self.church for cell in cells), .9 * len(cells))

    def test_circle_npcs_should_stand_in_their_circles_when_given_the_naves_four(self):
        self.assertEqual([UPSTAIRS[f'Hallowed Circle#ab{k}'] for k in range(4)], CIRCLES[:4])

    def test_helpers_should_stand_clear_of_the_zones_when_given_every_spawn_box(self):
        for map_, people in ((CHURCH, {'Sister Ilse#ab1', 'Brother Tam'}), (CRYPT, {'Sister Ilse#ab2'})):
            for name in people:
                at = (UPSTAIRS if map_ == CHURCH else DOWNSTAIRS)[name]
                for mob, x, y, w, h in spawns(map_):
                    with self.subTest(f'{name}, {mob}'):
                        self.assertGreaterEqual(max(abs(at[0] - x) - w, abs(at[1] - y) - h), CLEAR)

    def test_saints_should_be_watched_when_given_every_cell_they_stand_in(self):
        x1, y1, x2, y2 = numbers('.Cells', SCRIPT)
        saints = [(x, y, w, h) for mob, x, y, w, h in spawns(CHURCH) if mob == SAINT]
        self.assertEqual(len(saints), 15)
        for x, y, w, h in saints:       # a box's monsters stand up to twice as far from its middle
            with self.subTest((x, y)):
                self.assertTrue(x1 <= x - 2 * (w - 1) and x + 2 * (w - 1) <= x2)
                self.assertTrue(y1 <= y - 2 * (h - 1) and y + 2 * (h - 1) <= y2)

    def test_bosses_should_be_called_back_to_their_places_when_a_quest_wants_them(self):
        calls = {int(mob): (int(x), int(y)) for mob, x, y in
                 re.findall(r'callfunc "F_AbbeyCall", (\d+), (\d+), (\d+)', SCRIPT)}
        self.assertEqual(calls, {mob: boss(mob) for mob in (ABBOT, WARDEN, BISHOP)})

    def test_way_south_should_be_longer_than_the_fire_when_the_altar_burns(self):
        altar = number('.AltarX', SCRIPT), number('.AltarY', SCRIPT)
        outside = altar[0], altar[1] - number('.PyreMost', SCRIPT) - 5
        self.assertLess(walk_steps(CRYPT, boss(BISHOP))[outside], 40)


class StateTests(unittest.TestCase):
    def test_monsters_own_state_should_end_with_them_when_they_keep_their_id(self):
        # A permanent spawn comes back with the same ID, so what's kept by ID is cleared by the kill hook
        hook = SCRIPT[SCRIPT.index('function	script	F_AbbeyKill	{'):]
        hook = hook[:hook.index('\n}')]
        for kept in ('.Lashes', '.Saint'):
            self.assertIn(f'set getvariableofnpc(getd("{kept}" + killedgid), "AshenNave"), 0;', hook)


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        reach, soon = (numbers(f'$@Blow{name}', BLOWS) for name in ('Reach', 'In'))
        hit = {mob: (reach[k] + 1, 'a second' if soon[k] == 1000 else f'{soon[k] / 1000} seconds')
               for k, mob in enumerate(numbers('$@BlowMob', BLOWS))}
        near = '| Get {} cells away within {}'.format
        for text in (
                f'take {number(".Dead", SCRIPT) - 100}% more damage in one',
                f'Fire monsters hit {number(".Fire", SCRIPT)}% harder in one',
                f'every {number(".LashEvery", SCRIPT)} seconds in a fight, and hits up to '
                f'{number(".LashMost", SCRIPT) * number(".LashHits", SCRIPT)}% harder',
                f'until you come within {number(".SaintNear", SCRIPT)} cells or hit them. Then they crack for '
                f'{number(".SaintIn", SCRIPT)} seconds',
                f'take {number(".SaintTakes", SCRIPT) - 100}% more damage. After that they walk',
                f'Every {number(".FireEvery", SCRIPT)} seconds he marks a line on the floor, and '
                f'{number(".FireIn", SCRIPT)} seconds later fire runs along it for {number(".FireHurt", SCRIPT)}% of',
                f'leaves a **body** for {number("$@BodyStays", SCRIPT)} seconds',
                f'raises a body within {number(".RaiseFar", SCRIPT)} cells of it every {number(".RaiseEvery", SCRIPT)} '
                f'seconds, up to {number(".RaiseMost", SCRIPT)} at a time',
                f'Every {number(".TollEvery", SCRIPT)} seconds he hauls on the rope',
                f'within {number(".TollNear", SCRIPT)} cells of him loses {number(".TollHurt", SCRIPT)}% of their Max',
                f'every body within {number(".TollFar", SCRIPT)} cells gets up',
                f'these stay for {number(".SermonStays", SCRIPT)} seconds. Every {number(".SermonEvery", SCRIPT)} '
                'seconds he wakes one',
                f'Every {number(".CommunionEvery", SCRIPT)} seconds four bodies come up through the floor. '
                f'{number(".CommunionIn", SCRIPT)} seconds later',
                f'reaches {number(".PyreStep", SCRIPT)} cells farther every {number(".PyreEvery", SCRIPT)} seconds, '
                f'up to {number(".PyreMost", SCRIPT)}. In it you lose {number(".PyreHurt", SCRIPT)}% of',
                near(*hit[31359]), near(*hit[31360]), near(*hit[SAINT]), near(*hit[31363]), near(*hit[31364]),
                f'get {hit[BISHOP][0]} cells away within {hit[BISHOP][1]}',
                *(f'at {x},{y}' for x, y in CIRCLES[:4]),
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        self.assertIn(f'His first line of fire comes {number(".FireFirst", SCRIPT)} seconds into the fight', WALK)
        self.assertIn(f'The fire starts at the altar and reaches {number(".PyreMost", SCRIPT)} cells', WALK)


if __name__ == '__main__':
    unittest.main()
