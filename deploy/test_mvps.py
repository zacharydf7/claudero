"""Checks on the official MVPs."""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


class MvpsTest(unittest.TestCase):
    def test_official_mvps_should_take_full_damage_when_called(self):
        # Renewal gives them a tenth, too little for one player to kill them (DESIGN.md). Schulang and Twisted God
        # Freyja, who take a hundredth, only spawn in the Villa of Deception, which has no way in (INSTANCES.md).
        mobs = {}
        for path in ('db/re/mob_db.yml', 'db/import/mob_db.yml'):
            for mob in yaml.load((ROOT / path).read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)['Body']:
                mobs.setdefault(mob['Id'], {}).update(mob)
        reduced = [mob['Name'] for mob in mobs.values() if mob.get('DamageTaken', 100) < 100
                   and ('MvpExp' in mob or mob.get('Modes', {}).get('Mvp')) and mob['Id'] not in (21360, 21361)]
        self.assertEqual(reduced, [])


if __name__ == '__main__':
    unittest.main()
