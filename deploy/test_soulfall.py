"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/soulfall.txt').read_text(encoding='utf-8')
CRYPT = (ROOT / 'npc/custom/pale_crypt.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/soul.md').read_text(encoding='utf-8').split())
WALKABLE = 0, 3, 6


def number(name, script=SCRIPT):
    return int(re.search(r'%s = (\d+);' % re.escape(name), script)[1])


class SoulfallTests(unittest.TestCase):
    def test_places_should_be_open_ground_when_given_every_way_in_and_boss_lair(self):
        landings = [
            *re.findall(r'warp "(a4_soul\d+)", (\d+), (\d+);', SCRIPT + ACT),
            *re.findall(r'\twarp\t\S+\t\d+,\d+,(a4_(?:soul|crypt)\d+),(\d+),(\d+)', ACT),
            *re.findall(r'^(a4_soul\d+),(\d+),(\d+),\d\tduplicate\((?:CrossingStone|HeathPyre)\)', SCRIPT, re.M),
            *re.findall(r'^(a4_(?:soul|crypt)\d+),(\d+),(\d+),\d\tduplicate\(Waypoint\)', ACT, re.M),
            *re.findall(r'^(a4_\w+),(\d+),(\d+),4\t', CRYPT, re.M),
            *re.findall(r'\.Map\$ = "(\w+)";(?:(?!\.Map\$ = ).)*?F_BossHide", \.@boss, \.Map\$, (\d+), (\d+)',
                        SCRIPT + CRYPT, re.S)]
        self.assertEqual({name for name, _, _ in landings},
                         {'a4_soul01', 'a4_soul02', 'a4_soul03', 'a4_crypt01', 'a4_crypt02'})
        self.assertEqual(len(landings), 53)
        for name, x, y in landings:
            width, _, cells = map_cells(name)
            self.assertIn(cells[int(y) * width + int(x)], WALKABLE, (name, x, y))

    def test_dead_should_rise_when_given_every_monster_the_heath_spawns(self):
        spawned = set(re.findall(r'^a4_soul01,[\d,]+\tmonster\t[^\t]+\t(\d+),', ACT, re.M))
        kinds = re.search(r'setarray \.Kinds, ([\d, ]+);', SCRIPT)[1].split(', ')
        self.assertEqual(sorted(kinds), sorted(spawned))

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'within {number("$@PyreRange")} cells of a burning pyre',
                     f'up to {number("$@SoulMost")}. Each 10 souls',
                     f'until somebody carries {number(".TollAt")} souls',
                     f'they wait {number(".WaitFor") // 60} minutes where you fell',
                     f'within {number("$@ChainBeat") // 1000} seconds of your last kill',
                     f'gets up when a chain reaches {number(".HarkAt")}'):
            self.assertIn(text, GUIDE)
        rises = [int(n) for n in re.search(r'setarray \.Hp\[1\], ([\d, ]+);', SCRIPT)[1].split(', ')]
        self.assertIn(f'with {rises[0]}% of its HP, then a Gaunt one with {rises[1]}%', GUIDE)
        self.assertEqual((len(rises), rises[2]), (number('.Lives'), 100))

    def test_guide_should_give_the_crypts_numbers_when_called(self):
        for text in (f'Within {number("$@ScaleEven", CRYPT)} of each other',
                     f'More than {number(".Tilt", CRYPT)} apart',
                     f'more of them come every {number(".MoreEvery", CRYPT)} seconds',
                     f'when there are at least {number(".Full", CRYPT)} in each pan',
                     f'keep their count for {number(".KeepFor", CRYPT) // 60} minutes',
                     f'fights her for {number(".HealsAfter", CRYPT) // 60} minutes',
                     f'{re.search(r"110 - (\d+) \* .@apart", CRYPT)[1]}% less for each one',
                     f'Every {number(".ThumbEvery", CRYPT)} seconds she adds {number(".Thumb", CRYPT)} to one pan',
                     f'he stops for {number(".OfferFor", CRYPT)} seconds',
                     f"he's gone for {number('.Rest', CRYPT) // 60} minutes"):
            self.assertIn(text, GUIDE)

    def test_scales_quest_should_give_the_scripts_numbers_when_called(self):
        quests = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        self.assertIn(f'at least {number(".Full", CRYPT)} into each pan', quests)
        self.assertIn(f'within {number("$@ScaleEven", CRYPT)} of each other', quests)
        self.assertIn(f'the scales keep it for {number(".KeepFor", CRYPT) // 60} minutes', quests)

    def test_player_stat_events_should_run_once_when_given_scripts_with_copies(self):
        # Each copy of a script runs its events, so a bonus given in one would count once for every copy.
        repeated = {}
        for path in (ROOT / 'npc/custom').rglob('*.txt'):
            text = path.read_text(encoding='utf-8', errors='replace')
            copied = set(re.findall(r'\tduplicate\(([^)]+)\)', text))
            for name, body in re.findall(r'^[^\t\n/]+\tscript\t([^\t\n]+)\t[^\n]*\{\n(.*?)^\}', text, re.S | re.M):
                if copied & set(name.split('::')) and re.search(r'^OnPC(?:Stat|Run)CalcEvent:', body, re.M):
                    repeated[name] = path.name
        self.assertEqual(repeated, {})

    def test_rand_should_not_take_a_count_in_a_condition_when_given_the_custom_scripts(self):
        # ?:, && and || work out every side, and rand(0) ends the script, so a check beside it doesn't guard it.
        for path in (ROOT / 'npc/custom').rglob('*.txt'):
            self.assertNotRegex(path.read_text(encoding='utf-8', errors='replace'),
                                r'(?:\?|&&|\|\|)[^;"{}\n]*\brand\(\.@\w+\)', path.name)


if __name__ == '__main__':
    unittest.main()
