"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POWER = ROOT / 'deploy' / 'power'
sys.path.insert(0, str(POWER))
_spec = importlib.util.spec_from_file_location('power_build', POWER / 'build.py')
power = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(power)
_board = importlib.util.spec_from_file_location('paragon_build', ROOT / 'deploy/paragon/build.py')
board = importlib.util.module_from_spec(_board)
_board.loader.exec_module(board)

SCRIPT = (ROOT / 'npc/custom/paragon.txt').read_text(encoding='utf-8')


def table(name):
    return [int(n) for n in re.search(r'setarray \$@%s,([\d,\s]+);' % name, SCRIPT).group(1).split(',')]


STEP = table('ParagonStep')
MAX = table('ParagonMax')
# case <node>: bonus <type>, [<target>, ][-].@v;
CASES = {int(node): (head, sign)
         for node, head, sign in re.findall(r'case (\d+):\s+(bonus2? [\w, ]+?), (-?)\.@v;', SCRIPT)}
# ENDGAME.md section 4 (#184): a third class's 50 points add about as much as one strong Tier 5 unique (Heartfire
# Plate scores 466 by deploy/power/build.py), and a fourth class's 88 points at most half again as much.
STRONG_TIER_5 = 466
THIRD_CLASS = 50
FOURTH_CLASS = 88
FOURTH_CLASS_MOST = 1.5


def point_power(node):
    """The power one point in the node adds, scored by deploy/power/build.py with the bonus's sign."""
    head, sign = CASES[node]
    return power.statement_power('%s,%s%d' % (head.replace(', ', ','), sign, STEP[node]), {})


def best(points, skip=None):
    """The most power <points> can buy, leaving out the path <skip>: every point adds a fixed amount, so the best
    points are simply the largest."""
    values = sorted((point_power(node) for node in range(25) if node // 5 != skip for _ in range(MAX[node])),
                    reverse=True)
    return sum(values[:points])


class ParagonBoardTests(unittest.TestCase):
    def test_board_should_give_every_node_a_bonus_when_called(self):
        self.assertEqual((len(STEP), len(MAX)), (25, 25))
        self.assertEqual(sorted(CASES), list(range(25)))

    def test_every_point_should_add_power_or_a_utility_when_called(self):
        # Healing items' HP has no combat weight; every other point must count, and none may count against.
        for node in range(25):
            with self.subTest(node=node):
                self.assertGreaterEqual(point_power(node), 0)
                if node != 24:
                    self.assertGreater(point_power(node), 0)

    def test_board_should_give_50_points_about_a_strong_tier_5_unique_when_given_the_best_points(self):
        # A character fights with weapons or with spells, so its build leaves out Sorcery (path 1) or Might (path 0).
        for skip in (0, 1):
            with self.subTest(skip=skip):
                self.assertGreaterEqual(best(THIRD_CLASS, skip), STRONG_TIER_5 * 0.9)
                self.assertLessEqual(best(THIRD_CLASS, skip), STRONG_TIER_5)

    def test_board_should_hold_more_than_a_fourth_class_spends_when_called(self):
        self.assertGreater(sum(MAX), FOURTH_CLASS)
        self.assertEqual(int(re.search(r'\$@ParagonCap = (\d+);', SCRIPT).group(1)), FOURTH_CLASS)

    def test_board_should_keep_88_points_under_half_again_a_strong_tier_5_unique_when_given_the_best_points(self):
        for skip in (0, 1):
            with self.subTest(skip=skip):
                self.assertLessEqual(best(FOURTH_CLASS, skip), STRONG_TIER_5 * FOURTH_CLASS_MOST)

    def test_keystones_should_follow_the_engines_order_when_called(self):
        # paragon.txt gives keystone n as bKeystone,n, whose rule is the nth of e_keystone.
        names = re.findall(r'"([^"]*)"', re.search(r'setarray \$@ParagonKey\$,(.*?);', SCRIPT, re.S).group(1))
        header = (ROOT / 'src/map/keystone.hpp').read_text(encoding='utf-8')
        engine = re.findall(r'KEY_(\w+)', re.search(r'enum e_keystone .*?\{(.*?)\}', header, re.S).group(1))
        self.assertEqual([re.sub(r'\W', '_', name).upper() for name in names] + ['MAX'], engine)

    def test_keystone_texts_should_give_the_engines_numbers_when_called(self):
        # keystone.hpp's constants are named after their keystones. Texts spell out the smallest counts.
        words = {3: 'three', 5: 'five'}
        texts = {re.sub(r'\W', '_', key['name']).upper(): key['text'] for key in json.loads(board.render())['keystones']}
        header = (ROOT / 'src/map/keystone.hpp').read_text(encoding='utf-8')
        numbers = re.findall(r'constexpr int32 KEY_(\w+)_([A-Z]+) = (\d+);', header)
        self.assertTrue(numbers)
        for name, unit, number in numbers:
            number = int(number) // (1000 if unit == 'MS' else 1)
            with self.subTest(keystone=name, unit=unit):
                self.assertRegex(texts[name], rf'\b({number}|{words.get(number, number)})\b')

    def test_portal_data_should_match_the_board_when_called(self):
        self.assertEqual((ROOT / 'portal/src/paragon.json').read_text(encoding='utf-8'), board.render())


if __name__ == '__main__':
    unittest.main()
