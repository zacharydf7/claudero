"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/archive.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/archive.md').read_text(encoding='utf-8'))


def number(name):
    return int(re.search(rf'\t{re.escape(name)} = (\d+);', SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name)}, ([\d,\s]+);', SCRIPT)[1])]


def cells(name):
    return list(zip(numbers(name + 'X'), numbers(name + 'Y'), strict=True))


def placed(name):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_lib,(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


def words():
    return re.findall(r'"([^"]+)"', re.search(r'setarray \$@Word\$, ([^;]+);', SCRIPT)[1])


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        found = reachable('a3_lib', (156, 12))
        places = cells('$@Lectern') + cells('$@Psalm') + placed('Thessaly#') + placed('Lost Property#') + placed('Atlas Chest#')
        self.assertEqual(len(places), 5 + 9 + 1 + 2)
        self.assertEqual([at for at in places if at not in found], [])

    def test_places_should_stand_where_the_minimap_marks_them_when_called(self):
        self.assertEqual(placed('Lectern#'), cells('$@Lectern'))
        self.assertEqual(placed('Hymnal#'), cells('$@Psalm'))


class PsalmTests(unittest.TestCase):
    LINES = re.findall(r'"([^"]+)"', re.search(r'setarray \.Line\$,([^;]+);', SCRIPT)[1])
    MORE = numbers('.More')

    def test_only_the_first_six_should_keep_marens_rules_when_given_all_nine(self):
        self.assertEqual((len(self.LINES), len(self.MORE)), (27, 9))
        true = []
        for psalm in range(9):
            text = ' '.join(self.LINES[psalm * 3:psalm * 3 + 3]).lower()
            sea, shore = text.find('sea'), text.find('shore')
            true.append(0 <= sea < shore and 3 + self.MORE[psalm] <= 7 and 'king' not in text)
        self.assertEqual(true, [True] * 6 + [False] * 3)

    def test_hymnals_should_hold_all_nine_psalms_when_given_any_character(self):
        steps = numbers('.@step')
        held = re.search(r'function\tscript\tF_PsalmIn\t{.*?return ([^;]+);', SCRIPT, re.S)[1]
        for old, new in (('getarg(0)', 'k'), ('getcharid(0)', 'character'), ('.@step', 'steps'), ('/', '//')):
            held = held.replace(old, new)
        for character in range(2 * 9 * len(steps)):    # past the end of .@step, too
            psalms = {eval(held, {'k': k, 'character': character, 'steps': steps}) for k in range(9)}
            self.assertEqual(psalms, set(range(9)))

    def test_rules_should_be_word_for_word_in_the_quest_log_when_given_thessalys(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        rules = re.search(r'\[93057\][^}]*- \\"(.*?)\\"', log)[1]
        said = re.sub(r'"\s*\+\s*"|\^[0-9A-Fa-f]{6}', '', SCRIPT)
        self.assertIn(rules, said)


class TextTests(unittest.TestCase):
    def test_guide_should_name_every_word_when_given_the_scripts(self):
        self.assertEqual(len(words()), 9)
        for word in words():
            with self.subTest(word):
                self.assertIn(f'**{word}:**', GUIDE)

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        now, here, everything = numbers('$@SayFor')
        for text in (f'has a {number("$@WordChance")}% chance', f'the whole library, for {now} seconds',
                     f'within {number("$@SayReach")} cells of the lectern, for {here // 60} minutes',
                     f'every kind of monster, for {everything} seconds', f'lose {number(".Burn") // 10}% of their Max HP a second',
                     f'Elites burn at {number(".BurnElite") // 10}% a second', f'burns at 0.{number(".BurnBoss")}% a second',
                     f'drop items {number(".PayDrops") - 100}% more often, but hit {number(".PayHits") - 100}% harder',
                     f'dry up after {number("$@BlotFor")} seconds', f'Every {number(".BookEvery")} seconds he opens',
                     f'for {number(".BookHurt")}% of their Max HP', f'at half speed for {number(".HushFor")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
