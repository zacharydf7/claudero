"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/ruins.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/ruins.md').read_text(encoding='utf-8'))


def number(name):
    return int(re.search(rf'\t{re.escape(name)} = (\d+);', SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name)}, ([\d,\s]+);', SCRIPT)[1])]


def cells(name):
    return list(zip(numbers(name + 'X'), numbers(name + 'Y'), strict=True))


def placed(name):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_fild04,(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


def canal(x, y):
    """F_Canal, with the script's limits."""
    south, east, north = (int(n) for n in re.search(
        r'F_Canal\t\{\s+if \(getarg\(1\) < (\d+)\)\s+return 3;\s+if \(getarg\(0\) >= (\d+)\)\s+return 2;'
        r'\s+return getarg\(1\) < (\d+);', SCRIPT).groups())
    return 3 if y < south else 2 if x >= east else int(y < north)


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        found = reachable('a3_fild04', (36, 145))
        people = sum((placed(f'{name}#') for name in ('Sister Ione', 'Corin', 'Willa', r'Raider \w+')), [])
        places = cells('$@Sluice') + cells('$@Pile') + cells('$@Statue') + cells('$@Crate') + cells('$@Listen')
        places += people + placed('Silted Chest#') + placed('Offering Chest#')
        self.assertEqual(len(places), 4 + 24 + 10 + 3 + 3 + 6 + 2)
        for x, y in places:
            with self.subTest((x, y)):
                self.assertTrue(any((x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1)))

    def test_places_should_stand_where_the_minimap_marks_them_when_called(self):
        for name, marks in (('Sluice Gate#', '$@Sluice'), ('Salvage#', '$@Pile'), ('#ruwater', '$@Pile'),
                            ('Old Statue#', '$@Statue'), (r'Raider \w+#', '$@Crate')):
            with self.subTest(name):
                self.assertEqual(placed(name), cells(marks))

    def test_salvage_should_lie_in_the_canal_its_gate_empties_when_called(self):
        self.assertEqual([canal(x, y) for x, y in cells('$@Pile')], [k for k in range(4) for _ in range(6)])
        self.assertEqual([canal(x, y) for x, y in placed('Silted Chest#')], [3])


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        names = ('the North Basin', 'the Temple Canal', 'the East Canal', 'the South Canal')
        stages = numbers('.IdolMark')
        gates = [f'| {x},{y} | {names[k]} | {names[(k + 1) % 4]} |' for k, (x, y) in enumerate(cells('$@Sluice'))]
        for text in (*gates, f'the flood both last {number("$@GateHolds") // 60} minutes',
                     f'After {number(".DigAfter")} seconds five', f'take a pile every {number(".DigEvery")} seconds',
                     f'takes {number(".FloodTakes") - 100}% more damage', f'for you within {number(".RaiderSees")} cells',
                     f'every {number(".HoldEvery")} seconds, from', f'you come within {number(".WakesAt")} cells',
                     f'Every {number(".SmokeEvery")} seconds she drops',
                     f'hits for {number(".SmokeHurt")}% of their Max HP',
                     f'Every {number(".StompEvery")} seconds it draws itself up',
                     f'for {number(".StompHurt")}% of your Max HP within {number(".StompReach")} cells',
                     f'To {stages[0]}% HP', f'To {stages[1]}% HP', f'two more every {number(".CourtEvery")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
