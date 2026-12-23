"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/whistling_spires.txt').read_text(encoding='utf-8')


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_roost_nest_and_npc(self):
        places = [(int(x), int(y)) for x, y in re.findall(r'^a2_fild06,(\d+),(\d+),4\t', SCRIPT, re.M)]
        self.assertEqual(len(places), 13)
        found = reachable('a2_fild06', (200, 325))
        self.assertEqual([at for at in places if at not in found], [])


class NestTests(unittest.TestCase):
    def test_nest_lines_should_be_word_for_word_in_the_quest_log_when_given_tareks(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        entry = log[log.index('QuestInfoList[92025]'):].split('\n}', 1)[0]
        lines = re.findall(r'mes "\\"(.+?)\\""', SCRIPT.split('S_Lines:', 1)[1].split('return;', 1)[0])
        self.assertEqual(len(lines), 4)
        for line in lines:
            with self.subTest(line=line):
                self.assertIn(line, entry)


if __name__ == '__main__':
    unittest.main()
