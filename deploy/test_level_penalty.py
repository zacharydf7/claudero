"""Tests that a monster's own drops come as often at any level. Run: python deploy/test_level_penalty.py"""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def differences(folder, kind):
    body = yaml.safe_load((ROOT / 'db' / folder / 'level_penalty.yml').read_text(encoding='utf-8'))['Body']
    return {row['Difference']: row['Rate'] for table in body if table['Type'] == kind for row in table['LevelDifferences']}


class LevelPenaltyTests(unittest.TestCase):
    def test_drops_should_keep_their_full_chance_when_renewal_would_cut_them(self):
        self.assertEqual(differences('import', 'Drop'), dict.fromkeys(differences('re', 'Drop'), 100))


if __name__ == '__main__':
    unittest.main()
