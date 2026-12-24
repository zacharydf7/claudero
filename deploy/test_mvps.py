"""Checks on the official MVPs."""
import re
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

    def test_rift_mvps_should_have_mvp_exp_when_they_spawn_in_a_rift(self):
        # Scripts tell an MVP by its MVP EXP (Legacy XP, gravestones, Waystones and loot).
        mobs = {}
        for path in ('db/re/mob_db.yml', 'db/import/mob_db.yml'):
            for mob in yaml.load((ROOT / path).read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)['Body']:
                mobs.setdefault(mob['Id'], {}).update(mob)
        rifts = (ROOT / 'npc/custom/rift_maps.txt').read_text(encoding='utf-8')
        spawned = {int(mob) for mob in re.findall(r'\t(?:boss_)?monster\t[^\t]*\t(\d+),', rifts)}
        self.assertEqual([mobs[mob]['Name'] for mob in sorted(spawned)
                          if mobs[mob].get('Modes', {}).get('Mvp') and not mobs[mob].get('MvpExp')], [])


if __name__ == '__main__':
    unittest.main()
