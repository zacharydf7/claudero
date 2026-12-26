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

    def test_quest_variables_should_belong_to_one_script_when_given_custom_scripts(self):
        # A1Pilgrim, A4Open, A3Buyer and A3Done carry a character from one script's part of a quest to the other's, and
        # A2Vex counts what Vex Calloway owes a character all over Act 2.
        shared = {'A1Pilgrim', 'A4Open', 'A3Buyer', 'A3Done', 'A2Vex'}
        scripts = {}
        for path in (ROOT / 'npc/custom').glob('*.txt'):
            code = re.sub(r'//.*', '', path.read_text(encoding='utf-8'))
            for name in re.findall(r'(?<![.@$#\w\'"])(A\d[A-Z]\w*)\s*(?:[|+&-]=|=(?!=)|\+\+)', code):
                scripts.setdefault(name, set()).add(path.name)
        self.assertGreater(len(scripts), 40)
        self.assertEqual({name for name, files in scripts.items() if len(files) > 1}, shared)

    def test_act_progress_should_count_every_side_quest_when_given_quest_db(self):
        for act, count in enumerate(table('Side'), 1):
            first = (90 + act) * 1000
            self.assertEqual({i for i in self.ids if first < i < first + 1000},
                             set(range(first + 1, first + count + 1)))


if __name__ == '__main__':
    unittest.main()
