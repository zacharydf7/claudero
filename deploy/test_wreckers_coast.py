"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/wreckers_coast.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/coast.md').read_text(encoding='utf-8'))


def number(name):
    return int(re.search(rf'\t{re.escape(name)} = (\d+);', SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name)}, ([\d,\s]+);', SCRIPT)[1])]


def cells(name):
    return list(zip(numbers(name + 'X'), numbers(name + 'Y'), strict=True))


def placed(name=''):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_fild05,(\d+),(\d+),4\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        found = reachable('a3_fild05', (74, 363))
        places = placed() + [(number('.ShoreX'), number('.ShoreY'))]
        self.assertEqual(len(places), 4 + 1 + 8 + 3 + 1 + 1 + 1 + 1)
        self.assertEqual([at for at in places if at not in found], [])

    def test_places_should_stand_where_the_minimap_marks_them_when_called(self):
        self.assertEqual(placed('False Beacon#'), cells('$@Light'))
        self.assertEqual(placed('Broken Hull#'), cells('$@Hull'))
        self.assertIn(f"$@CargoMark ? 1 : 2, {number('.ShoreX')}, {number('.ShoreY')},", SCRIPT)


class TextTests(unittest.TestCase):
    def test_mark_should_be_word_for_word_in_the_quest_log_when_given_the_wrecks(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        entry = re.search(r'\[97060\](.*?)\n}', log, re.S)[1]
        kept = [line.replace('\\"', '') for line in re.findall(r'"- (.*?)",?\n', entry)]
        lids = re.search(r'setarray \.Lid\$,(.*?);\n', SCRIPT, re.S)[1]
        lids = re.sub(r'\^[0-9A-Fa-f]{6}', '', re.sub(r'"\s*\+\s*"', '', lids))
        self.assertEqual(kept, re.findall(r'"([^"]+)"', lids))

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for x, y in placed('False Beacon#'):
            self.assertIn(f'| {x},{y} |', GUIDE)
        for text in (f'within {number(".LightReach")} cells hit {number(".LitHits") - 100}% harder',
                     f'for {number("$@LightOut") // 60} minutes',
                     f'from {number(".HookFrom")} to {number(".HookTo")} cells away',
                     f'for {number(".PotHurt")}% of your Max HP', f'northwest after {number(".SailFirst")} seconds',
                     f'{number(".SailEvery")} seconds apart', f'again {number(".SailRest") // 60} minutes after a ship',
                     f'for {number(".CargoLasts") // 60} minutes, with gulls',
                     f'Every {number(".SwingEvery")} seconds it draws',
                     f'within {number(".SwingReach")} cells for {number(".SwingHurt")}%',
                     f'in the last {number(".WingEvery") // 60} minutes, or in the last '
                     f'{number(".WingWanted") // 60} while',
                     f'every other time: {number(".SparkHurt")}%', f'stays for {number(".WidowStays") // 60} minutes',
                     f'every {number(".WaveEvery")} seconds, one of them on you: {number(".WaveHurt")}%',
                     f'every {number(".PlanksEvery")} seconds, and takes a tenth of the damage for '
                     f'{number(".PlanksLast")} seconds', f'every {number(".CrewEvery")} seconds, six at most',
                     f'Every {number(".SongEvery")} seconds she sings', f'costs you {number(".SongHurt")}%',
                     *(f'Down to {mark}%' for mark in numbers('.WidowMark')[:2])):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
