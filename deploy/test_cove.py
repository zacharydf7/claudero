"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/cove.txt').read_text(encoding='utf-8')
CAPTAIN = SCRIPT[SCRIPT.index('script\tSmugglersCove'):SCRIPT.index('script\t#ckkeg0')]
FUSED = SCRIPT[SCRIPT.index('script\tFusedKeg\t'):]
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/cove.md').read_text(encoding='utf-8'))


def number(name, script=CAPTAIN):
    return int(re.search(rf'\t{re.escape(name)} = (\d+);', script)[1])


def cells(name):
    x, y = ([int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name + axis)}, ([\d,\s]+);', SCRIPT)[1])]
            for axis in 'XY')
    return list(zip(x, y, strict=True))


def placed(name=''):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_cove,(\d+),(\d+),4\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)
            if (x, y) != ('1', '1')]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        found = reachable('a3_cove', (281, 56))
        places = placed() + cells('.Home') + [(number('.OutX'), number('.OutY'))]
        self.assertEqual(len(places), 4 + 2 + 1 + 2 + 18 + 1)
        self.assertEqual([at for at in places if at not in found], [])

    def test_racks_should_stand_where_the_minimap_marks_them_when_called(self):
        self.assertEqual(placed('Powder Rack#'), cells('$@Rack'))


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'within {number(".Reach")} cells: you for {number(".Hurt")}% of your Max HP, a monster for '
                     f'{number(".Kill")}% of its, an elite for {number(".KillElite")}%, a boss for {number(".KillBoss")}%',
                     f'hurts monsters {number(".LinkMore")}% more', f'back after {number(".KegBack") // 60} minutes',
                     f'for {number(".KegStays") // 60} minutes each', f'costs you {number(".PopHurt")}% of your Max HP',
                     f'or it shoves you {number(".Shove")} cells', f'2 seconds later for {number(".MineHurt")}%',
                     f'Every {number(".RollEvery")} seconds he rolls',
                     f'his cutlass every {number(".LungeEvery")} seconds', f'line: {number(".LungeHurt")}% for everybody',
                     f'the guns every {number(".ShotEvery")} seconds: up to five marks, {number(".ShotHurt")}% each',
                     f'After {number(".HoldFuse")} seconds the hold goes up, for {number(".HoldHurt")}% of your Max HP within '
                     f'{number(".HoldReach")} cells', f'takes {number(".SashTakes")}% off',
                     f'takes {number(".Kill", FUSED)}% of a monster\'s Max HP within {number(".Reach", FUSED)} cells, '
                     f'{number(".KillElite", FUSED)}% of an elite\'s and {number(".KillBoss", FUSED)}% of a boss\'s',
                     *(f'**{word} {mark}%' for word, mark in zip(('Down to', 'At'), re.search(
                         r'\.BonesMark, (\d+), (\d+), 0;', SCRIPT).groups()))):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
