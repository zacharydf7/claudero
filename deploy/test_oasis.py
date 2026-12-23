"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/mirage_oasis.txt').read_text(encoding='utf-8')
ELITES = (ROOT / 'npc/custom/sunscorched.txt').read_text(encoding='utf-8')
JOB = re.compile(r'callfunc "F_A2BountyAdd", (\d), (\d+), (\d+), "(\w+)", "([^"]+)";')
JOBS = [(int(slot), int(mob), int(count), where, text) for slot, mob, count, where, text in JOB.findall(SCRIPT)]


class OasisBoardTests(unittest.TestCase):
    def test_jobs_should_name_a_monster_on_their_map_when_given_the_spawns(self):
        spawns = {}
        for path in (ROOT / 'npc/custom').glob('*.txt'):
            for where, name, mob in re.findall(r'^(\w+),\S+\t(?:boss_)?monster\t([^\t]+)\t(\d+),',
                                               path.read_text(encoding='utf-8'), re.M):
                spawns.setdefault(where, {})[int(mob)] = name
        for _slot, mob, count, where, text in JOBS:
            with self.subTest(text):
                if mob:
                    # Date Thieves and Ridge Mantises, but the Grand Toad and Old Sunback
                    name = spawns[where][mob]
                    said = {f'{count} {name}s', f'{count} {name}es', f'{count} {re.sub("f$", "ves", name)}'}
                    self.assertIn(text, said if count > 1 else {name, f'the {name}'})
                else:
                    self.assertEqual(text, f'{count} elites')
                    self.assertIn(where, spawns)

    def test_day_steps_should_reach_every_job_when_given_each_lists_length(self):
        steps = [int(n) for n in re.search(r'setarray \.@step, ([\d, ]+);', SCRIPT)[1].split(',')]
        for slot, step in enumerate(steps):
            with self.subTest(slot=slot):
                self.assertEqual(math.gcd(step, sum(job[0] == slot for job in JOBS)), 1)


class SunscorchedTests(unittest.TestCase):
    def test_flames_should_stand_on_their_map_when_numbered(self):
        lands = re.findall(r'"(\w+)"', re.search(r'setarray \$@SunMaps\$, ([^;]+);', ELITES)[1])
        each = int(re.search(r'\.Flames = (\d+);', ELITES)[1])
        flames = re.findall(r'^(\w+),.*\t(Scorched Ground#\d+)\t4_BONFIRE', ELITES, re.M)
        self.assertEqual(flames, [(land, f'Scorched Ground#{n * each + k}') for n, land in enumerate(lands)
                                  for k in range(each)])


if __name__ == '__main__':
    unittest.main()
