"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/deep_jungle.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act3.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/jungle.md').read_text(encoding='utf-8'))
CLOSE = 14    # unitwalk gives up on longer ways


def number(name):
    return int(re.search(rf'[.@]{name} = (\d+);', SCRIPT)[1])


def array(name):
    return [int(n) for n in re.search(rf'setarray {re.escape(name)}, ([\d,\s]+);', SCRIPT)[1].split(',')]


def points(xs, ys):
    return list(zip(array(xs), array(ys), strict=True))


def placed(name):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_fild02,(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


def function(name):
    return re.search(rf'^function\tscript\t{name}\t\{{(.*?)^\}}', SCRIPT, re.S | re.M)[1]


class PlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.found = reachable('a3_fild02', placed('Envoy Josse#dj')[0])

    def test_places_should_be_reachable_when_given_everything_a_player_clicks(self):
        places = [at for at in placed('') if at != (1, 1)]    # the marks wait there for their turn
        self.assertEqual(len(places), 19)
        self.assertEqual([at for at in places if at not in self.found], [])

    def test_ways_should_be_walkable_when_given_their_legs(self):
        for xs, ys in (('.WayX', '.WayY'), ('.HomeX', '.HomeY')):
            with self.subTest(xs):
                way = points(xs, ys)
                self.assertEqual([at for at in way if at not in self.found], [])
                legs = [max(abs(x - a), abs(y - b)) for (x, y), (a, b) in zip(way, way[1:])]
                self.assertLess(max(legs), CLOSE)

    def test_raid_should_stop_beside_its_piles_when_called(self):
        way = points('.WayX', '.WayY')
        piles = points('$@LogX', '$@LogY')
        self.assertEqual(piles, placed('Log Pile#dj'))
        for at, (x, y) in zip(array('.PileAt'), piles, strict=True):
            # A raider sets the pile alight from 5 cells, and counts as being at a point from 3.
            self.assertLessEqual(max(abs(way[at][0] - x), abs(way[at][1] - y)), 2)

    def test_marks_should_be_where_the_stumps_are_when_called(self):
        self.assertEqual(points('$@StumpX', '$@StumpY'), placed('Sacred Stump#'))

    def test_marks_should_have_their_npcs_when_given_the_chiefs_spear(self):
        self.assertEqual(re.findall(r'\t#djspear(\d)\t', SCRIPT), ['0', '1', '2'])


class WarTests(unittest.TestCase):
    def test_ways_out_should_be_clear_of_orcs_when_given_their_spawns(self):
        ways = [(int(x), int(y)) for x, y in
                re.findall(r'^a3_fild02,(\d+),(\d+),\d+\t(?:warp|duplicate\(Waypoint\))\t', ACT, re.M)]
        spawns = [tuple(map(int, spawn)) for spawn in
                  re.findall(r'^a3_fild02,(\d+),(\d+),(\d+),(\d+)\tmonster\t(?:Vine Orc|Ironhide Hunter)\t', ACT, re.M)]
        self.assertEqual((len(ways), len(spawns)), (5, 3))
        near = number('Near')
        for x, y in ways:
            for sx, sy, w, h in spawns:
                self.assertFalse(abs(x - sx) <= w + near and abs(y - sy) <= h + near, ((x, y), (sx, sy)))


class TruceTests(unittest.TestCase):
    def test_truce_should_start_both_debts_over_when_earned(self):
        self.assertIn('A3Debt1 = A3Debt2 = 0;', function('F_BloodDebt'))

    def test_truce_should_hold_when_given_the_chiefs_own_warriors(self):
        near = SCRIPT[SCRIPT.index('if (.@side == .@peace) {'):SCRIPT.index('callfunc "F_TruceBreaks";\n\t\t\t\tdetachrid;')]
        self.assertIn('.@mob[UMOB_MASTERAID] || inarray($@BroodGid, .@gid) >= 0)\n\t\t\t\t\tcontinue;', near)

    def test_sapling_should_be_lost_when_its_planter_comes_back_to_the_map(self):
        loads = SCRIPT[SCRIPT.index('OnPCLoadMapEvent:'):SCRIPT.index('OnMoment:')]
        self.assertRegex(loads, r'if \(@grove\) \{\s+@grove = 0;')


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        marks = array('.Mark')
        usual, after = map(int, re.search(r'\? (\d+) : (\d+);', function('F_DebtNeed')).groups()[::-1])
        pay = int(re.search(r'@raidside == \.@won \? (\d+) : 1;', SCRIPT)[1])
        for text in (f'Kill {usual} of one side', f'need only {after} kills',
                     f'Every {number("WrongedEvery") // 60} minutes of a truce',
                     f'within {number("TotemReach")} cells of one gets {number("TotemMight")}% more ATK',
                     f'Every {number("GrukkEvery")} seconds he lifts his axe', f'he spins, for {number("GrukkHurt")}% of your Max HP',
                     f'**To {marks[0]}%:** every {number("ChantEvery")} seconds he sings',
                     f'**To {marks[1]}%:** every {number("SpearEvery")} seconds he throws',
                     f'marked line, for {number("SpearHurt")}% of your Max HP', f'Every {number("CallEvery")} seconds two Warriors',
                     f'After {number("RaidAfter")} deaths in the war', f'up to {number("RaidFor") // 60} minutes',
                     f'gets paid: {pay} pieces if it wins'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
