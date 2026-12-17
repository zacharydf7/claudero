"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


class VentureMonstersTest(unittest.TestCase):
    def test_venture_monsters_should_take_damage_from_every_element_when_called(self):
        # ENDGAME.md's immunity rule. Normal Venture runs spawn their monsters (VEN_ in db/import/mob_db.yml) as the
        # database has them; only Empowered runs go through F_WayScale (npc/custom/waystones.txt), which caps elements.
        table = {}
        for path in ('db/re/attr_fix.yml', 'db/import/attr_fix.yml'):
            for entry in yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))['Body']:
                for attack, row in entry.items():
                    if attack != 'Level':
                        for defense, rate in row.items():
                            table.setdefault((defense, entry['Level']), {})[attack] = rate
        mobs = yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
        for mob in mobs:
            if str(mob.get('AegisName', '')).startswith('VEN_'):
                with self.subTest(mob=mob['Name']):
                    rates = table[(mob.get('Element', 'Neutral'), mob.get('ElementLevel', 1))]
                    self.assertEqual([attack for attack, rate in rates.items() if rate <= 0], [])


if __name__ == '__main__':
    unittest.main()
