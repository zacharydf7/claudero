"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/drowned_temple.txt').read_text(encoding='utf-8')
CHOIR, FONTS = (SCRIPT[SCRIPT.index(f'\t{name}\t-1'):] for name in ('DrownedChoir', 'DrownedFonts'))
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/temple.md').read_text(encoding='utf-8'))
DOORS = {'a3_dun01': (148, 264), 'a3_dun02': (132, 189)}


def number(script, name):
    return int(re.search(rf'\t{re.escape(name)} = (\d+);', script)[1])


def cells(script, name, axes='XY'):
    x, y = ([int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name + axis)}, ([\d,\s]+);', script)[1])]
            for axis in axes)
    return list(zip(x, y, strict=True))


def placed(place, name=''):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^{place},(\d+),(\d+),4\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for place, more, count in (('a3_dun01', cells(CHOIR, '.Lead'), 7 + 1 + 1 + 4 + 1), ('a3_dun02', [], 6 + 1 + 1 + 1)):
            with self.subTest(place):
                found = reachable(place, DOORS[place])
                places = placed(place) + more
                self.assertEqual(len(places), count)
                self.assertEqual([at for at in places if at not in found], [])

    def test_fonts_should_stand_where_the_script_looks_when_called(self):
        self.assertEqual(placed('a3_dun02', 'Font#'), cells(FONTS, '$@Font'))

    def test_bells_should_hang_where_the_minimap_marks_them_when_called(self):
        marks = SCRIPT[SCRIPT.index('F_BellMarks\t{'):]
        self.assertEqual(placed('a3_dun01', r'\w+ Bell#'), cells(marks, '.@', 'xy'))


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'Every {number(CHOIR, ".DirgeEvery") // 60} minutes three Lead Singers', f'For {number(CHOIR, ".DirgeFor")} '
                     f'seconds everything that lives on this floor hits {number(CHOIR, ".DirgeHits") - 100}% harder',
                     f'within {number(CHOIR, ".NoteReach")} cells when a singer falls',
                     f'more damage for {number(CHOIR, ".NoteFor") // 60} minutes',
                     f'lands on you for {number(CHOIR, ".LeapHurt")}% of your Max HP',
                     f'two Choristers within {number(CHOIR, ".CallReach")} cells',
                     f'Every {number(CHOIR, ".RingEvery")} seconds it climbs the rope',
                     f'within {number(CHOIR, ".RingReach")} cells is stunned and loses {number(CHOIR, ".RingHurt")}% of their Max HP',
                     f'every monster within {number(FONTS, ".Reach")} cells heals {number(FONTS, ".Heals")}% of its Max HP a second',
                     f'climbs out every {number(FONTS, ".SpawnEvery")} seconds',
                     f'cleans a font for {number(FONTS, ".CleanFor") // 60} minutes',
                     f'until you come within {number(FONTS, ".DollReach")} cells',
                     f'been dead for {number(FONTS, ".EarlyAfter") // 60} minutes',
                     f'heals {number(FONTS, ".FontHeals") / 10}% of its Max HP a second for each',
                     f'Every {number(FONTS, ".PullEvery")} seconds the water swirls',
                     f'everybody within {number(FONTS, ".PullReach")} cells to it, and hurts them for '
                     f'{number(FONTS, ".PullHurt")}% of their Max HP',
                     f'runs for {number(FONTS, ".HighFor") // 60} minutes'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
