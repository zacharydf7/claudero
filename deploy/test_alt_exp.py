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
        twice = re.search(r'\$@AltExp \* \(#LegacyLv >= (\d+) \? 2 : 1\)', script)[1]
        self.assertIn(f'\nconst ALT_EXP = {bonus};\nconst ALT_EXP_TWICE = {twice};', views)
        guide = ' '.join((ROOT / 'portal/src/guides/lasting.md').read_text(encoding='utf-8').split())
        self.assertIn(f'gets {bonus}% more base and job experience', guide)
        self.assertIn(f"level {twice} on, it's {int(bonus) * 2}% instead", guide)


if __name__ == '__main__':
    unittest.main()
