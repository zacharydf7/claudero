"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from acts.build import CANYON_CULL, day_variable
from test_skyfall import reachable

SCRIPT = (Path(__file__).resolve().parents[1] / 'npc/custom/canyon.txt').read_text(encoding='utf-8')


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_and_cache(self):
        places = [(int(x), int(y)) for x, y in re.findall(r'^a2_fild02,(\d+),(\d+),[45]\t', SCRIPT, re.M)]
        self.assertEqual(len(places), 7)
        found = reachable('a2_fild02', (48, 249))
        self.assertEqual([at for at in places if at not in found], [])


class NoiseTests(unittest.TestCase):
    def test_swarms_should_be_a_minute_apart_when_one_hit_kills_many(self):
        self.assertGreaterEqual(int(re.search(r'\.Calm = (\d+);', SCRIPT)[1]), 60)
        swarm = SCRIPT.split('\nOnSwarm:\n', 1)[1]
        self.assertLess(swarm.index('@noisecalm > gettimetick(2)'), swarm.index('@noisecalm = '))
        self.assertLess(swarm.index('@noisecalm = '), swarm.index('areamonster'))


class CullTests(unittest.TestCase):
    def test_cull_should_be_daily_on_the_site_when_the_board_keeps_its_day(self):
        self.assertIn(day_variable(2, CANYON_CULL) + ' = .@today;', SCRIPT)


if __name__ == '__main__':
    unittest.main()
