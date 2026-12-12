"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def table(name):
    """One of the @act command's per-act quest counts (npc/custom/acts.txt), as a list from Act 1."""
    script = (ROOT / 'npc/custom/acts.txt').read_text(encoding='utf-8')
    return [int(n) for n in re.search(r'setarray \.%s\[1\], ([\d, ]+);' % name, script)[1].split(', ')]


class ActQuestTests(unittest.TestCase):
    def setUp(self):
        db = (ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8')
        self.ids = {int(i) for i in re.findall(r'^  - Id: (\d+)$', db, re.M)}

    def test_act_progress_should_count_every_main_quest_when_given_quest_db(self):
        for act, count in enumerate(table('Main'), 1):
            first = 90000 + (act - 1) * 100
            self.assertEqual({i for i in self.ids if first < i < first + 100}, set(range(first + 1, first + count + 1)))

    def test_act_progress_should_count_every_side_quest_when_given_quest_db(self):
        for act, count in enumerate(table('Side'), 1):
            first = (90 + act) * 1000
            self.assertEqual({i for i in self.ids if first < i < first + 1000},
                             set(range(first + 1, first + count + 1)))


if __name__ == '__main__':
    unittest.main()
