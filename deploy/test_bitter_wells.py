"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/bitter_wells.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/wells.md').read_text(encoding='utf-8'))
WELLS = [(int(x), int(y)) for x, y in re.findall(r'^a2_fild07,(\d+),(\d+),0\tduplicate\(Old Well\)', SCRIPT, re.M)]


def number(name):
    return int(re.search(rf'\.{name} = (\d+);', SCRIPT)[1])


def numbers(name):
    return re.search(rf'setarray \.{name}(?:\[\d+\])?, ([\d, ]+);', SCRIPT)[1].split(', ')


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_the_wells_and_yusra(self):
        self.assertEqual(len(WELLS), number('Wells'))
        found = reachable('a2_fild07', (110, 355))
        # Deepdrinker comes up two cells southeast of a well
        places = WELLS + [(116, 300)] + [(x + 2, y - 2) for x, y in WELLS]
        self.assertEqual([at for at in places if at not in found], [])


class JarTests(unittest.TestCase):
    def test_jar_should_follow_through_the_gate_when_given_both_maps_warps(self):
        act = (ROOT / 'npc/custom/act2.txt').read_text(encoding='utf-8')
        out, there = re.search(r'^a2_fild07,(\d+,\d+),0\twarp\t\S+\t1,1,a2_fild04,(\d+,\d+)', act, re.M).groups()
        into, here = re.search(r'^a2_fild04,(\d+,\d+),0\twarp\t\S+\t1,1,a2_fild07,(\d+,\d+)', act, re.M).groups()
        ways = re.findall(r'distance\(\S+ \S+ (\d+), (\d+)\)', SCRIPT[SCRIPT.index('\nOnJar:'):SCRIPT.index('\nOnFill:')])
        self.assertEqual([','.join(way) for way in ways], [into, out, there, here])

    def test_the_jar_should_stop_waiting_when_its_quest_is_finished_without_it(self):
        self.assertIn('checkquest(92053) == 2', SCRIPT[SCRIPT.index('\nOnJar:'):SCRIPT.index('\tend;', SCRIPT.index('\nOnJar:'))])

    def test_the_refill_mark_should_come_before_the_ready_one_when_both_fit(self):
        self.assertLess(SCRIPT.index('questinfo QTYPE_QUEST2'), SCRIPT.index('questinfo QTYPE_CLICKME'))


class SignTests(unittest.TestCase):
    def test_signs_should_be_word_for_word_in_each_wells_quest_log_when_given_yusras(self):
        quests = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        signs = re.findall(r'"([^"]+)"', re.search(r'setarray \.Signs\$,(.*?);', SCRIPT, re.S)[1])
        self.assertEqual(len(signs), 4 * len(WELLS))
        for well in range(len(WELLS)):
            entry = quests[quests.index(f'QuestInfoList[{97029 + well}]'):].split('\n}', 1)[0]
            with self.subTest(well=well):
                self.assertEqual(re.findall(r'"- \\"(.+?)\\""', entry), signs[4 * well:4 * well + 4])


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for tips in numbers('Tips'):
            self.assertIn(f'| {tips}% |', GUIDE)
        for text in (f'draw from each well once every {number("RestFor") // 60} minutes',
                     f'at most once every {number("CallEvery") // 60} minutes',
                     f'takes {100 - number("SkinTakes")}% less damage',
                     f'for {number("CleanFor")} seconds every hit counts in full',
                     f'takes {number("SpitHurt")}% of your Max HP', f'poisoned for {number("PoisonFor")} seconds',
                     f'At {numbers("Mark")[0]}% and {numbers("Mark")[1]}% HP',
                     f'If nobody hurts it for {number("LeaveAfter") // 60} minutes',
                     f'at most one every {number("SpillEvery")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
