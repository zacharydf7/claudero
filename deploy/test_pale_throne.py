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

RULES, COURT, BEARER, BLOWS, ACT, TOMBS = (
    (ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
    for name in ('pale_throne', 'pale_court', 'the_bearer', 'act4_blows', 'act4', 'tombs'))
GUIDE, WALK = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{page}/pale.md').read_text(encoding='utf-8'))
               for page in ('guides', 'wiki'))
PLACES = places('a4_dun04', COURT)
STEPS = walk_steps('a4_dun04', (284, 95))
CHAMBERLAIN, KING = 31412, 31033


def boss(mob):
    return tuple(map(int, re.search(rf'^a4_dun04,(\d+),(\d+)\tboss_monster\t[^\t]+\t{mob},', ACT, re.M).groups()))


def spawns():
    """The map's zones: (monster, x, y, half the width, half the height)."""
    return [(int(mob), *map(int, box.split(','))) for box, mob in
            re.findall(r'^a4_dun04,([1-9]\d*,\d+,\d+,\d+)\tmonster\t[^\t]+\t(\d+),', ACT, re.M)]


def apart(one, other):
    return max(abs(one[0] - other[0]), abs(one[1] - other[1]))


def paid(found):
    """A script's "<item>, <amount>" as a page would say it: 10 Grief Mote."""
    item, amount = found.groups()
    items = (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
    return f'{amount} ' + re.search(rf'- Id: {item}\n.*?    Name: ([^\n]+)', items, re.S)[1]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for name, at in {**PLACES, 'his door': boss(CHAMBERLAIN), 'his throne': boss(KING)}.items():
            with self.subTest(name):
                self.assertIn(at, STEPS)

    def test_places_should_be_clear_of_the_zones_when_given_every_spawn_box(self):
        # The veil lies among the Dowagers who left it, and the strongbox is for after the King.
        where = {name: at for name, at in PLACES.items() if name not in ('Fallen Veil', 'Royal Strongbox')}
        where |= {warp: (int(x), int(y)) for warp, x, y in
                  re.findall(r'\twarp\t([^\t]+)\t1,1,a4_dun04,(\d+),(\d+)', ACT)}
        for name, at in where.items():
            for mob, x, y, w, h in spawns():
                with self.subTest(f'{name}, {mob}'):
                    self.assertGreaterEqual(max(abs(at[0] - x) - w, abs(at[1] - y) - h), CLEAR)

    def test_bosses_should_stand_where_the_rules_look_for_them_when_called_back(self):
        calls = {int(mob): (int(x), int(y)) for mob, x, y in
                 re.findall(r'callfunc "F_CallBoss", (\d+), (\d+), (\d+)', COURT)}
        self.assertEqual(calls, {mob: boss(mob) for mob in (CHAMBERLAIN, KING)})
        self.assertEqual(boss(CHAMBERLAIN), (number('.DoorX', RULES), number('.DoorY', RULES)))
        self.assertEqual(boss(KING), (number('.SeatX', RULES), number('.SeatY', RULES)))

    def test_antechamber_should_be_out_of_the_kings_hall_when_somebody_fights_at_the_door(self):
        middle = number('.SeatX', RULES), number('.SeatY', RULES) - 20
        self.assertGreater(apart(boss(CHAMBERLAIN), middle), number('.HallRange', RULES))

    def test_bodies_and_light_should_be_open_floor_when_the_bearer_is_fought(self):
        # a4_heir is the same map under another name
        for at in zip(numbers('.LightX', BEARER), numbers('.LightY', BEARER), strict=True):
            self.assertIn(at, STEPS)
            self.assertLess(at[1], number('.StandY', BEARER))
        open_ = sum((x, y) in STEPS for x in range(180, 205) for y in range(60, 91))
        self.assertGreater(open_, 300)      # where S_Lay looks for four places

    def test_spear_should_hit_once_when_it_comes_down_all_along_its_line(self):
        step, reach = re.search(r"if \(\.@k % (\d) == 1\).*\n\s*strikeground 'Boss, \.@x, \.@y, (\d),", BEARER).groups()
        self.assertEqual(int(step), 2 * int(reach) + 1)


class CallTests(unittest.TestCase):
    def test_bell_should_rest_longer_than_a_call_when_rung_again(self):
        self.assertGreater(number('$@CallRest', RULES), number('.CallWarn', RULES) + number('.CallFor', RULES))

    def test_defiance_should_outlast_the_wait_when_the_court_makes_the_calls(self):
        self.assertGreater(number('$@DefianceFor', RULES),
                           number('$@CallEvery', RULES) + number('.CallWarn', RULES) + number('.CallFor', RULES))

    def test_called_chamberlain_should_leave_nothing_when_the_last_win_didnt_count(self):
        # Kneeling to him keeps No Bended Knee open, and he comes whenever that quest wants him.
        book = re.search(r'\tVisitors\' Book\t.*?\n}', COURT, re.S)[0]
        self.assertRegex(book, r'"Sign it with a B\.", checkquest\(94077\) == 1 && A4Unbowed == 2;')
        self.assertRegex(COURT, r'A4Unbowed = 1;[^}]*} else\s*A4Unbowed = 2;')


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        reach, soon = (numbers(f'$@Blow{name}', BLOWS) for name in ('Reach', 'In'))
        hit = {mob: (reach[k] + 1, soon[k] / 1000) for k, mob in enumerate(numbers('$@BlowMob', BLOWS))}
        _, second, third, fourth = numbers('.PartAt', RULES)
        for text in (
                f'kneel every {number("$@CallEvery", RULES) // 60} minutes',
                f'{number(".CallWarn", RULES)} seconds after the call everything bows for {number(".CallFor", RULES)}',
                f'takes {number("$@LashHurt", RULES)}% of your Max HP. You also get one **Defiance:** '
                f'{number("$@DefianceMore", RULES)}% more damage for {number("$@DefianceFor", RULES)} seconds. It goes '
                f'up to {number("$@DefianceMost", RULES)}, for '
                f'{number("$@DefianceMore", RULES) * number("$@DefianceMost", RULES)}%',
                f'rests for {number("$@CallRest", RULES)} seconds',
                f'Kill her within {number("$@KeenIn", RULES)} seconds',
                f'Get {hit[31380][0]} cells away within a second',
                f'get {hit[CHAMBERLAIN][0]} cells away within {hit[CHAMBERLAIN][1]} seconds',
                f'one every {number(".FightEvery", RULES)} seconds, for everybody within {number(".DoorRange", RULES)}',
                f'down to {second}%.**', f'from {second}%.**', f'from {third}%.**', f'from {fourth}%.**',
                f'Every {number(".CircleEvery", RULES)} seconds a pale circle', f'for {number(".CircleHurt", RULES)}%',
                f'A Despair comes every {number(".DespairEvery", RULES)} seconds',
                f'or {hit[KING][0]} cells away', f'Every {number(".KingEvery", RULES)} seconds he makes the call',
                f'every {number(".CourtEvery", RULES)} seconds, up to {number(".CourtMost", RULES)} of them',
                f'Every {number(".PallorEvery", RULES)} seconds the Max HP of everybody in the hall drops '
                f'by another {number("$@PallorTakes", RULES)}%',
                f'within {number(".PallorFor", RULES)} seconds, or he takes the color for himself and is back at '
                f'{number(".PallorBack", RULES)}%',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        quest = (ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8')
        dowagers = int(re.search(r'- Id: 94071\n.*?Count: (\d+)', quest, re.S)[1])
        steps = {name: number(name, BEARER) for name in ('.BillMore', '.SpearHurt', '.KegHurt', '.KegTakes',
                                                         '.BeatHurt', '.BeatWarn', '.RiseWarn')}
        costs = {mob: paid(re.search(rf'setarray \.Cost{mob}, (\d+), (\d+);', TOMBS)) for mob in (CHAMBERLAIN, KING)}
        toys, strongbox = (paid(re.search(r'getitem (601\d\d), (\d+);', body))
                           for body in COURT.split('\tscript\tToy Chest\t')[::-1])
        for text in (
                f'Defeat {dowagers} Keening Dowagers', f'after {number("$@CallRest", RULES)} seconds',
                f'His first call comes {number(".FightFirst", RULES)} seconds into the fight',
                f'call him for {costs[CHAMBERLAIN]}', f'call him for {costs[KING]}s', f'a Bronze Key and {toys}s',
                f'a Gold Key and {strongbox}s',
                f'he takes another {steps[".BillMore"]}% more damage', f'It takes {steps[".SpearHurt"]}%',
                f'takes {steps[".KegHurt"]}%', f'costs him {steps[".KegTakes"] // 8}% of his HP',
                f'{steps[".BeatWarn"] // 2} seconds after he talks about it, it takes {steps[".BeatHurt"]}%',
                f'reached {steps[".RiseWarn"] // 2} seconds after they lie down',
        ):
            with self.subTest(text):
                self.assertIn(text, WALK)


if __name__ == '__main__':
    unittest.main()
