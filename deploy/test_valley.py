"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells, walk_steps
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/valley_of_kings.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/valley.md').read_text(encoding='utf-8'))
LONGEST_WALK = 14  # what a monster walks around a corner (OFFICIAL_WALKPATH, src/map/unit.cpp)


def number(name):
    return int(re.search(rf'\.{name} = (\d+);', SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.search(rf'setarray \.{name}, ([\d,\s]+);', SCRIPT)[1].split(',')]


class RoadTests(unittest.TestCase):
    def test_roads_should_be_short_enough_to_walk_when_given_each_pair_of_points(self):
        width, _, cells = map_cells('a2_fild05')
        for road in 'ABCDE':
            points = [(at // 1000, at % 1000) for at in numbers(f'Route{road}')]
            pairs = list(zip(points, points[1:]))
            if road in 'AB':  # loops
                pairs.append((points[-1], points[0]))
            for a, b in pairs:
                with self.subTest(road=road, a=a, b=b):
                    self.assertLessEqual(max(abs(a[0] - b[0]), abs(a[1] - b[1])), 12)
                    self.assertLessEqual(walk_steps('a2_fild05', a).get(b, 99), LONGEST_WALK)


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_clicks(self):
        found = reachable('a2_fild05', (191, 25))
        places = [(int(x), int(y)) for x, y in re.findall(r'^a2_fild05,(\d+),(\d+),\d+\t(?:script|duplicate)', SCRIPT, re.M)
                  if (x, y) != ('1', '1')]
        for x, y in zip(numbers('TombX'), numbers('TombY')):
            # Where the race's crew and the Hoard stand
            places += [(x + dx, y + dy) for dx, dy in ((2, 0), (-2, 1), (-1, -2), (0, 2))]
        self.assertGreater(len(places), 25)
        self.assertEqual([at for at in places if at not in found], [])


class ClueTests(unittest.TestCase):
    def test_good_questions_should_be_the_first_three_when_given_the_robbers_answers(self):
        asks = re.findall(r'"([^"]+)"', re.search(r'setarray \.Ask\$,(.*?);', SCRIPT, re.S)[1])
        self.assertEqual(len(asks), 6)
        notes = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        notes = notes[notes.index('QuestInfoList[97034]'):].split('\n}', 1)[0]
        for ask, word in zip(asks, ('gold', 'coin', 'list')):
            with self.subTest(ask):
                self.assertIn(word, ask)
                self.assertIn(word, notes)


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        marks = numbers('Mark')
        for text in (f'the others take {100 - number("CaptainTakes")}% less damage',
                     f'two Legionnaires take {100 - number("WallTakes")}% less damage',
                     f'{number("RiseAfter")} seconds after the first one fell', f'Every {number("CurseEvery")} seconds he',
                     f"He's back {number('CaptainEvery') // 60} minutes after he falls",
                     f"about {number('FormEvery')} seconds after the last one fell",
                     f"until you're {number('WakeAt')} cells away", f'Come within {number("GazeAt")} cells',
                     f'They need {number("RaceLasts") // 60} minutes', f'opens for {number("HoardFor") // 60} minutes',
                     f'loses {number("CleaveHurt")}% of their Max HP', f'every {number("DecreeEvery")} seconds three squares',
                     f'loses {number("DecreeHurt")}% of their Max HP', f'at {marks[0]}% HP two Royal Guards',
                     f'at {marks[1]}% HP there are three'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
