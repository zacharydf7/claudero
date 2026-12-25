"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AWARDS = (ROOT / 'db/import/achievement_db.yml').read_text(encoding='utf-8')
NAMES = (ROOT / 'client-patch/data/luafiles514/lua files/datainfo/titletable.lub').read_text(encoding='cp949')


class TitleTests(unittest.TestCase):
    def test_titles_should_have_a_name_in_the_client_when_an_achievement_awards_them(self):
        awarded = set(re.findall(r'^\s+TitleId: (\d+)', AWARDS, re.M))
        self.assertTrue(awarded)
        self.assertLessEqual(awarded, set(re.findall(r'^\t\[(\d+)\] = "[^"]+"', NAMES, re.M)))


if __name__ == '__main__':
    unittest.main()
