"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/kings_road.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/road.md').read_text(encoding='utf-8'))
DEEDS = [re.sub(r'"\s*\+\s*"', '', deed) for deed in
         re.findall(r'"(?:\\.|[^"\\])*"(?:\s*\+\s*"(?:\\.|[^"\\])*")*',
                    re.search(r'setarray \.Deed\$,(.*?);\n', SCRIPT, re.S)[1])]


def number(name):
    return int(re.search(rf'\.{name} = (\d+);', SCRIPT)[1])


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_clicks(self):
        found = reachable('a2_fild08', (120, 374))
        places = [(int(x), int(y)) for x, y in re.findall(r'^a2_fild08,(\d+),(\d+),\d+\t(?:script|duplicate)', SCRIPT, re.M)]
        self.assertEqual(len(places), number('Statues') + 3)
        # The road's other end
        self.assertEqual([at for at in places + [(22, 181)] if at not in found], [])


class SpawnTests(unittest.TestCase):
    # Every zone's x, y, half sizes and respawn delay, which is '' for an instant one
    ZONES = re.findall(r'^a2_fild08,(\d+),(\d+),(\d+),(\d+)\t(?:boss_)?monster\t[^\t]+\t\d+,\d+,?(\d*)',
                       (ROOT / 'npc/custom/act2.txt').read_text(encoding='utf-8'), re.M)

    def test_zones_should_wait_before_a_respawn_when_given_every_spawn(self):
        self.assertTrue(self.ZONES)
        self.assertEqual([zone for zone in self.ZONES if not zone[4]], [])

    def test_places_should_be_clear_of_the_zones_when_given_sabri_and_the_caches(self):
        places = re.findall(r'^a2_fild08,(\d+),(\d+),\d+\t\S+\t(?:Sabri|Old Cache)#', SCRIPT, re.M)
        self.assertEqual(len(places), 3)
        for px, py in places:
            for x, y, across, up, _ in self.ZONES:
                with self.subTest(place=(px, py), zone=(x, y)):
                    self.assertTrue(abs(int(px) - int(x)) >= int(across) + 5 or abs(int(py) - int(y)) >= int(up) + 5)


class KingTests(unittest.TestCase):
    def test_notes_should_quote_the_statues_word_for_word_when_given_all_six(self):
        quests = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        entry = quests[quests.index('QuestInfoList[97037]'):].split('\n}', 1)[0]
        self.assertEqual(len(DEEDS), number('Statues'))
        self.assertEqual(['"' + line for line in re.findall(r'"- (.+")', entry)], DEEDS)

    def test_answers_should_be_the_kings_the_deeds_name_when_given_sabris_questions(self):
        names = re.search(r'\.Menu\$ = "([^"]+)"', SCRIPT)[1].split(':')
        right = [int(n) for n in re.search(r'setarray \.Right, ([\d, ]+);', SCRIPT)[1].split(', ')]
        for answer, word in zip(right, ('built this road', 'burned the ledgers', 'buried')):
            with self.subTest(word):
                deed = next(deed for deed in DEEDS if word in deed)
                self.assertIn(names[answer - 1].removeprefix('The '), deed)


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        marks = re.search(r'setarray \.Mark, (\d+), (\d+), 0;', SCRIPT)
        for text in (f'Every {number("CallMin")} to {number("CallMax")} seconds', f'within {number("CallReach")} cells',
                     f'within {number("KneelFor")} seconds', f'you lose {number("StandHurt")}% of your Max HP',
                     f'every {number("OrderEvery")} seconds he gives', f'within {number("OrderReach")} cells',
                     f'you lose {number("OrderHurt")}% of your Max HP', f'at {marks[1]}% HP', f'From {marks[2]}% HP down',
                     f'happens every {number("LightEvery")} seconds', f'takes {number("LitTakes") - 100}% more damage',
                     f'for {number("LitFor")} seconds', f'quiet for {number("QuietFor") // 60} minutes'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
