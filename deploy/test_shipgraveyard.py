"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/shipgraveyard.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act3.txt').read_text(encoding='utf-8')
WARPS = re.findall(r'^a3_wreck,(\d+),(\d+),0\twarp\t(\w+)\t\d+,\d+,a3_wreck,(\d+),(\d+)$', ACT, re.M)
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/shipgraveyard.md').read_text(encoding='utf-8'))


def number(name):
    return int(re.search(rf'\t{re.escape(name)} = (\d+);', SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name)}, ([\d,\s]+);', SCRIPT)[1])]


def wreck_at(x, y):
    """What F_WreckAt answers."""
    return next((w for w, (x1, y1, x2, y2) in enumerate(zip(*(numbers(f'$@Wreck{n}') for n in ('X1', 'Y1', 'X2', 'Y2')),
                                                            strict=True)) if x1 <= x <= x2 and y1 <= y <= y2), -1)


def placed(name):
    return [(int(x), int(y), int(n)) for x, y, n in
            re.findall(rf'^a3_wreck,(\d+),(\d+),4\tduplicate\(\w+\)\t{name}#wr(\d+)\t', SCRIPT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_holds_and_trunks_should_stand_on_their_own_wreck_when_called(self):
        self.assertEqual([wreck_at(x, y) for x, y, _ in placed('Hold')], [n // 4 for n in range(20)])
        self.assertEqual([wreck_at(x, y) for x, y, _ in placed('Sealed Trunk')], list(range(5)))
        self.assertEqual([n for _, _, n in placed('Hold')], list(range(20)))

    def test_holds_and_trunks_should_be_reachable_when_given_the_planks_landing(self):
        for x, y, tx, ty in ((int(x), int(y), int(tx), int(ty)) for x, y, name, tx, ty in WARPS if '_on' in name):
            wreck = wreck_at(tx, ty)
            with self.subTest(wreck=wreck):
                found = reachable('a3_wreck', (tx, ty))
                spots = [at[:2] for kind in ('Hold', 'Sealed Trunk') for at in placed(kind) if wreck_at(*at[:2]) == wreck]
                self.assertEqual(len(spots), 5)
                self.assertEqual([at for at in spots if at not in found], [])

    def test_planks_should_lead_on_and_off_the_wreck_they_are_named_after_when_called(self):
        planks = {name: (int(x), int(y), int(tx), int(ty)) for x, y, name, tx, ty in WARPS if 'wreck_o' in name}
        self.assertEqual(len(planks), 10)
        landing = reachable('a3_wreck', (164, 36))
        self.assertEqual({wreck_at(*at) for at in landing}, {-1})
        for wreck in range(5):
            on, off = planks[f'a3_wreck_on{wreck}'], planks[f'a3_wreck_off{wreck}']
            self.assertEqual((wreck_at(*on[:2]), wreck_at(*on[2:])), (-1, wreck))
            self.assertEqual((wreck_at(*off[:2]), wreck_at(*off[2:])), (wreck, -1))
            self.assertEqual({wreck_at(*at) for at in reachable('a3_wreck', on[2:])}, {wreck})
            self.assertIn(off[2:], landing)
            # Whoever goes down with her comes out where the plank would have taken them
            self.assertEqual((numbers('.OutX')[wreck], numbers('.OutY')[wreck]), off[2:])

    def test_script_should_move_players_with_warp_when_the_map_forbids_teleports(self):
        self.assertRegex(ACT, r'(?m)^a3_wreck\tmapflag\tnoteleport\b')
        self.assertNotRegex(SCRIPT, r'unitwarp (?:\.@aids?\b|getcharid)')    # it does nothing to players there

    def test_warp_should_end_the_progress_bar_when_a_player_goes_down_with_a_crate_half_open(self):
        engine = (ROOT / 'src/map/pc.cpp').read_text(encoding='utf-8')
        engine = engine[engine.index('enum e_setpos pc_setpos('):]
        engine = engine[:engine.index('\n}')]
        self.assertIn('sd->progressbar.npc_id = 0;', engine)
        self.assertIn('sd->progressbar.timeout = 0;', engine)

    def test_a_trunk_should_stop_weighing_when_its_quest_is_finished_without_it(self):
        self.assertRegex(SCRIPT, r'(?s)\nS_Players:.*?if \(checkquest\(93066\) == 2\)[^\n]*\n\t+A3Trunk = 0;.*?if \(A3Trunk\)\n')

    def test_quest_log_should_give_the_skippers_spot_when_called(self):
        x, y = re.search(r'^a3_wreck,(\d+),(\d+),4\tscript\tSkipper Nance#', SCRIPT, re.M).groups()
        self.assertIn(f'Nance is at the landing, where you come in ({x}, {y}).',
                      (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8'))


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'{number("$@WreckHolds")} kills aboard', f'you\'ve got {number(".GoesFor")} seconds',
                     f'costs {number(".DrownHurt")}% of your Max HP', f'under for {number(".UnderFor") // 60} minutes',
                     f'get {number(".HoldFrom") + 1} cells away within a second', f'you can\'t see for {number(".InkFor")}',
                     f'Every {number(".HookEvery")} seconds he throws his hook along a marked line of {number(".HookFar")} cells',
                     f'whoever is on it {number(".HookHurt")}% of their Max HP',
                     f'half the deck every {number(".SaleEvery")} seconds',
                     f'{number(".SaleWarn")} seconds later it\'s under water for {number(".SaleFor")} seconds: '
                     f'{number(".SaleHurt")}%'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
