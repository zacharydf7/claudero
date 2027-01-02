"""Checks the EXP bonus of a character below its account's highest base level (npc/custom/alt_exp.txt)."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent


class AltExpTests(unittest.TestCase):
    def test_site_should_show_the_games_bonus_when_a_character_is_below_the_highest_level(self):
        script = (ROOT / 'npc/custom/alt_exp.txt').read_text(encoding='utf-8')
        views = (ROOT / 'portal/src/accountViews.ts').read_text(encoding='utf-8')
        bonus = re.search(r'^\t\$@AltExp = (\d+);', script, re.M)[1]
        self.assertIn(f'\nconst ALT_EXP = {bonus};', views)
        self.assertIn(f'gets {bonus}% more base and job experience',
            ' '.join((ROOT / 'portal/src/guides/lasting.md').read_text(encoding='utf-8').split()))


if __name__ == '__main__':
    unittest.main()
