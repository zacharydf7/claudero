"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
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
# ENDGAME.md section 4: 200 points add about as much as one strong Tier 4 unique (the strongest scores 411 by
# deploy/power/build.py). The best points come first, but no more than half again an even share.
STRONG_TIER_4 = 420
FULL_BOARD = 200
FRONT_LOADING = 1.5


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

    def test_board_should_average_200_points_to_a_strong_tier_4_unique_when_given_the_best_points(self):
        spend = min(sum(MAX), FULL_BOARD)
        self.assertLessEqual(best(spend) / spend, STRONG_TIER_4 / FULL_BOARD)

    def test_board_should_keep_50_points_near_their_share_when_given_50_points(self):
        # A character fights with weapons or with spells, so its build leaves out Sorcery (path 1) or Might (path 0).
        self.assertLessEqual(max(best(50, skip=1), best(50, skip=0)),
                             STRONG_TIER_4 * 50 / FULL_BOARD * FRONT_LOADING)

    def test_portal_data_should_match_the_board_when_called(self):
        self.assertEqual((ROOT / 'portal/src/paragon.json').read_text(encoding='utf-8'), board.render())


if __name__ == '__main__':
    unittest.main()
