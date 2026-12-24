"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import math
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/mirage_oasis.txt').read_text(encoding='utf-8')
ELITES = (ROOT / 'npc/custom/sunscorched.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/oasis.md').read_text(encoding='utf-8'))
START = (147, 364)  # where the road from the Wastes comes in
JOB = re.compile(r'callfunc "F_A2BountyAdd", (\d), (\d+), (\d+), "(\w+)", "([^"]+)";')
JOBS = [(int(slot), int(mob), int(count), where, text) for slot, mob, count, where, text in JOB.findall(SCRIPT)]


def numbers(name):
    return [int(n) for n in re.search(r'setarray \.%s, ([-\d,\s]+);' % name, SCRIPT)[1].split(',')]


def number(name):
    return int(re.search(r'\t\.%s = (\d+);' % name, SCRIPT)[1])


def points(name):
    return list(zip(numbers(name + 'X'), numbers(name + 'Y'), strict=True))


def placed(name):
    """Where the script's NPCs of that name stand, by their number."""
    found = re.findall(r'^a2_fild04,(\d+),(\d+),0\tduplicate\([^)]+\)\t%s#oa(\d+)\t' % name, SCRIPT, re.M)
    return [(int(x), int(y)) for x, y, _number in sorted(found, key=lambda at: int(at[2]))]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_to_walk_to(self):
        found = reachable('a2_fild04', START)
        clicked = [(int(x), int(y)) for x, y in re.findall(r'^a2_fild04,(\d+),(\d+),[1-9]\tscript', SCRIPT, re.M)]
        for name, places in (('pools', points('Pool')), ('palms', points('Palm')), ('shore', points('Shore')),
                             ('the Leviathan', [(number('DeepX'), number('DeepY'))]), ('NPCs', clicked)):
            with self.subTest(name):
                self.assertEqual([at for at in places if at not in found], [])

    def test_pools_and_palms_should_stand_where_the_script_looks_when_called(self):
        self.assertEqual(placed('Pool'), points('Pool'))
        self.assertEqual(placed('Palm'), points('Palm'))


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'every {number("PoolsFor") // 60} minutes it\'s a different four',
                     f'gives you {number("Heals")}% of your Max HP a second',
                     f'glints every {number("GlintEvery")} seconds',
                     f'takes {number("Drains")}% of your Max SP a second',
                     f'takes {number("TongueHurt")}% of their Max HP',
                     f'from {numbers("Mark")[0]}% HP he goes under', f'from {numbers("Mark")[1]}% HP he stays up',
                     f'won\'t take another from you for {number("RestFor") // 60} minutes',
                     f'nobody\'s there for {number("DeepFor") // 60} minutes',
                     f'Everyone within {number("SpinReach")} cells',
                     f'can\'t beat Old Sawtooth in {number("Minutes")} minutes',
                     f'Each takes {number("WalkerCost")} Sun Coins'):
            self.assertIn(text, GUIDE)


class QuestTests(unittest.TestCase):
    def test_marks_should_wait_for_what_the_quests_ask_when_given_the_scripts_numbers(self):
        # The conditions of questinfo can't read the script's settings
        self.assertEqual(set(re.findall(r'A2Crates >= (\d+)', SCRIPT)), {str(number('Wanted'))})
        self.assertEqual(set(re.findall(r'A2Water\) (?:<|>=) (\d+)', SCRIPT)), {str(number('Water'))})


class SawtoothTests(unittest.TestCase):
    def test_wait_should_be_as_long_as_his_respawn_when_he_was_called_up(self):
        quests = (ROOT / 'npc/custom/act2_quests.txt').read_text(encoding='utf-8')
        spawns = (ROOT / 'npc/custom/act2.txt').read_text(encoding='utf-8')
        called = int(re.search(r'A2SawCalled \+ (\d+)', quests)[1])
        self.assertEqual(called * 1000, int(re.search(r'\tOld Sawtooth\t31005,1,(\d+)', spawns)[1]))
        self.assertIn(f'one more every {called // 60} minutes', GUIDE)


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
                    # Date Thieves and Ridge Mantises, but the Grand Toad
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
