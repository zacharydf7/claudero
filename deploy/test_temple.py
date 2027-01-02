"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, near, places  # noqa: E402
from test_roost import ACT, apart, boxes, monster  # noqa: E402

TEMPLE, PEOPLE, SIDE, TOMBS, VALOR, STATUS = (
    (ROOT / path).read_text(encoding='utf-8') for path in
    ('npc/custom/temple.txt', 'npc/custom/temple_people.txt', 'npc/custom/act5_side.txt', 'npc/custom/tombs.txt',
     'npc/custom/valor.txt', 'db/import/status.yml'))
SPEC = (ROOT / 'deploy/uniques/spec.py').read_text(encoding='utf-8')
GUIDE, WALK = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{page}/valhall.md').read_text(encoding='utf-8'))
               for page in ('guides', 'wiki'))
MAPS = ('a5_tem01', 'a5_tem02', 'a5_tem03')
PLACES = {at: places(at, PEOPLE) | places(at, SIDE) for at in MAPS}
STEPS = {at: walk_steps(at, start) for at, start in zip(MAPS, ((100, 146), (28, 180), (120, 54)), strict=True)}
# The Valhall Warden, the Fallen Valkyrie and the Hlidskjalf Watcher, in the order of .HomeX
BOSSES = {31420: 'a5_tem01', 31421: 'a5_tem02', 31422: 'a5_tem03'}
SEAT = 'The High Seat'      # its steps are where somebody can stand


def gates():
    """The cells in front of each of the high seat's gates where OnTouch stops somebody."""
    return [(int(x), int(y), int(w), int(h)) for x, y, w, h in
            re.findall(r'^a5_tem03,(\d+),(\d+),0\t(?:script|duplicate\(\S+ \S+\))\tWorthy Gate#tm\d\tCLEAR_NPC,(\d+),(\d+)',
                       TEMPLE, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for at in MAPS:
            for name, cell in PLACES[at].items():
                with self.subTest(name):
                    self.assertTrue(near(cell, 4 if name == SEAT else 2, STEPS[at]))

    def test_places_should_be_clear_of_the_zones_when_given_every_spawn_box(self):
        for at in MAPS:
            for name, cell in PLACES[at].items():
                for x, y, w, h in boxes(at):
                    with self.subTest(f'{name}, {x}, {y}'):
                        self.assertGreaterEqual(max(abs(cell[0] - x) - w, abs(cell[1] - y) - h), CLEAR)

    def test_bosses_should_come_back_to_where_they_live_when_called(self):
        homes = list(zip(numbers('.HomeX', TEMPLE), numbers('.HomeY', TEMPLE), strict=True))
        for (boss, at), home in zip(BOSSES.items(), homes, strict=True):
            with self.subTest(boss):
                spawn = re.search(rf'^{at},(\d+),(\d+)\tboss_monster\t[^\t]+\t{boss},', ACT, re.M)
                self.assertEqual(tuple(map(int, spawn.groups())), home)
                self.assertIn(home, STEPS[at])
                self.assertIn('NoRandomWalk: true', monster(boss))
        called = {int(boss): (int(x), int(y)) for boss, x, y in
                  re.findall(r'callfunc "F_CallBoss", (\d+), (\d+), (\d+),', PEOPLE)}
        self.assertEqual(called, dict(zip(BOSSES, homes, strict=True)))

    def test_ravens_should_come_down_where_ravens_live_when_they_have_flown(self):
        nests = [(int(x), int(y)) for x, y in re.findall(r'^a5_tem01,(\d+),(\d+),\d+,\d+\tmonster\tMemory Raven', ACT, re.M)]
        for down in zip(numbers('.RookX', TEMPLE), numbers('.RookY', TEMPLE), strict=True):
            self.assertIn(down, STEPS['a5_tem01'])
            self.assertLessEqual(min(apart(down, nest) for nest in nests), 5)


class SeatTests(unittest.TestCase):
    def test_gates_should_be_the_only_way_in_when_somebody_goes_to_the_seat(self):
        self.assertEqual(len(gates()), 3)
        inside = numbers('.HomeX', TEMPLE)[2], numbers('.HomeY', TEMPLE)[2]
        for x, y, w, h in gates():
            shut = {(x + i, y + j) for i in range(-w, w + 1) for j in range(-h, h + 1)}
            with self.subTest(x=x, y=y):
                self.assertNotIn(inside, walk_steps('a5_tem03', (120, 54), shut))

    def test_blinks_should_stay_between_the_rings_when_the_watcher_is_hurt(self):
        outer = gates()[0]
        shut = {(outer[0] + i, outer[1] + j) for i in range(-outer[2], outer[2] + 1) for j in range(-outer[3], outer[3] + 1)}
        outside = walk_steps('a5_tem03', (120, 54), shut)
        for cell in zip(numbers('.BlinkX', TEMPLE), numbers('.BlinkY', TEMPLE), strict=True):
            with self.subTest(cell=cell):
                self.assertIn(cell, STEPS['a5_tem03'])
                self.assertNotIn(cell, outside)

    def test_stones_should_all_stand_behind_the_first_gate_when_somebody_reads_them(self):
        shut = {(x + i, y + j) for x, y, w, h in gates()[1:] for i in range(-w, w + 1) for j in range(-h, h + 1)}
        ring = walk_steps('a5_tem03', (222, 150), shut)
        for name, cell in PLACES['a5_tem03'].items():
            if name.startswith('Seeing-Stone'):
                with self.subTest(name):
                    self.assertTrue(near(cell, 2, ring))


    def test_gaze_should_reach_every_stone_when_it_turns_to_it(self):
        first, apart_by, size = map(int, re.search(
            r'\((\d+) \+ (\d+) \* \.@k\), (\d+) \+ \.@k;', TEMPLE).groups())
        out, cells = first + 2 * apart_by, size + 2
        x, y = numbers('.HomeX', TEMPLE)[2], numbers('.HomeY', TEMPLE)[2]
        lights = [(x + dx * out, y + dy * out) for dx, dy in ((0, 1), (-1, 0), (0, -1), (1, 0))]
        for name, cell in PLACES['a5_tem03'].items():
            if name.startswith('Seeing-Stone'):
                with self.subTest(name):
                    self.assertLessEqual(min(apart(cell, light) for light in lights), cells)


class TextTests(unittest.TestCase):
    def test_quest_log_should_name_real_places_when_called(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        log = re.search(r"-- The Allfather's Temple \(npc.*?\n-- ", log, re.S)[0]
        homes = set(zip(numbers('.HomeX', TEMPLE), numbers('.HomeY', TEMPLE), strict=True))
        known = homes | {cell for at in MAPS for cell in PLACES[at].values()}
        zones = {(x, y) for at in MAPS for x, y, w, h in boxes(at)}
        for x, y in re.findall(r'(\d+), (\d+)(?=\)| and \d)', log):
            with self.subTest(f'{x}, {y}'):
                self.assertTrue((int(x), int(y)) in known or near((int(x), int(y)), 8, zones))

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        self.assertEqual(number('.GateStays', TEMPLE), 300)         # "for 5 minutes"
        self.assertEqual(number('.RuneWants', TEMPLE), 3)           # "Kill three"
        for text in (
                f'within {number("$@ValorLasts", VALOR)} seconds of the last one gives you a Valor,** up to '
                f'{number("$@ValorMost", VALOR)}.',
                f'you\'re Chosen** for {number("$@ChosenFor", VALOR)} seconds',
                f'Each is {re.search(r"RC_All,(\d+) [*] getstatus[(]SC_VALOR", STATUS)[1]}% more damage',
                f'another {re.search(r"Status: Chosen.*?RC_All,(\d+);", STATUS, re.S)[1]}% more damage',
                f'take {100 - number(".Shielded", TEMPLE)}% less damage behind their shields',
                f'the shield is behind them for {number(".BareFor", TEMPLE)} seconds, and until it\'s back they take '
                f'{number(".Bare", TEMPLE) - 100}% more',
                f'You have {number(".FliesFor", TEMPLE)} seconds to get it',
                f'lift a horn every {number(".HornEvery", TEMPLE)} seconds',
                f'everybody within {number(".HornHeard", TEMPLE)} cells loses their Valor',
                f'moves on every {number(".GazeEvery", TEMPLE)} seconds',
                f'comes for you for {number(".SeenFor", TEMPLE)} seconds',
                f'Light goes around his feet** every {number(".RingEvery", TEMPLE)} seconds',
                f'A bell ends everybody\'s Valor** every {number(".ChimeEvery", TEMPLE)} seconds',
                f'it goes out after {number(".SealStays", TEMPLE)} seconds',
                f'She spreads her wings** every {number(".WingsEvery", TEMPLE)} seconds',
                f'anything within {number(".RuneLasts", TEMPLE)} seconds',
                f'Its light narrows** every {number(".ThunderEvery", TEMPLE)} seconds',
                f'it blinks,** every {number(".BlinkEvery", TEMPLE)} seconds',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)
        self.assertEqual(re.findall(r'isequipped\((\d+), (\d+), (\d+)\)', VALOR), [('62313', '62314', '62315')])
        self.assertIn("('Your Valor lasts 2 seconds longer', None)", SPEC)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        costs = {boss: re.search(rf'setarray \.Cost{boss}, (\d+), (\d+);', TOMBS) for boss in BOSSES}
        self.assertEqual([cost[1] for cost in costs.values()], ['60175', '60176', '60176'])
        for text in (
                f'call him for {costs[31420][2]} Runeblade Shards', f'call her for {costs[31421][2]} Herald\'s Plumes',
                f'call it for {costs[31422][2]} Herald\'s Plumes', f'goes once around in {number(".GazeEvery", TEMPLE) * 8}',
        ):
            with self.subTest(text):
                self.assertIn(text, WALK)


if __name__ == '__main__':
    unittest.main()
