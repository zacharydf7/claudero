"""Tests that only what upgrades gear comes less often from monsters far below a character. Run:
python deploy/test_level_penalty.py"""
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CUSTOM = ROOT / 'npc/custom'


def differences(folder, kind):
    body = yaml.safe_load((ROOT / 'db' / folder / 'level_penalty.yml').read_text(encoding='utf-8'))['Body']
    return {row['Difference']: row['Rate'] for table in body if table['Type'] == kind for row in table['LevelDifferences']}


class LevelPenaltyTests(unittest.TestCase):
    def test_drops_should_keep_their_full_chance_when_renewal_would_cut_them(self):
        self.assertEqual(differences('import', 'Drop'), dict.fromkeys(differences('re', 'Drop'), 100))

    def test_over_level_should_only_cut_what_upgrades_gear_when_a_kill_or_a_chest_pays(self):
        texts = {path.name: path.read_text(encoding='utf-8') for path in CUSTOM.glob('*.txt')}
        self.assertEqual({name for name, text in texts.items() if 'callfunc("F_OverLevel"' in text},
                         {'loot.txt', 'instances.txt'})
        shards = {str(item) for item in range(60001, 60009)}
        chest = re.search(r'setarray \.@rareid, (.*);', texts['instances.txt'])[1]
        self.assertLessEqual(set(chest.split(', ')), shards | {'60056'})
        roll = texts['loot.txt'].split('\nS_Roll:')[1]
        # Each roll that counts .@rare, with what it drops. Only the shards' chance and where it's set mention it besides.
        cut = re.findall(r'\.@rare\)\s+makeitem (\S+)', roll)
        self.assertEqual(sorted(cut), sorted(['.RefineStones[.@i],', '.BandStones[.@band],', '.SealItem,', '60186', '60196',
                                              '60406']))
        self.assertIn('.Supplies[.@i] >= 60001 && .Supplies[.@i] <= 60008)\n'
                      '\t\t\t.@chance = .SupplyChance[.@i] * .@shardboost / 100 * .@rare;', roll)
        self.assertEqual(roll.count('.@rare'), len(cut) + 2)


if __name__ == '__main__':
    unittest.main()
