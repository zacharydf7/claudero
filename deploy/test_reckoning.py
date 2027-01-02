"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from hunt import build as hunt
from stars.build import map_cells

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/reckoning.txt').read_text(encoding='utf-8')
TOMBS = (ROOT / 'npc/custom/tombs.txt').read_text(encoding='utf-8')
LOOT = (ROOT / 'npc/custom/loot.txt').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/reckoning.md').read_text(encoding='utf-8').split())
WALKABLE = 0, 3, 6


def number(name):
    return int(re.search(r'\.%s = (\d+);' % name, SCRIPT)[1])


def slots():
    """The bosses' monster IDs, band by band, with 0 where a band has fewer."""
    return [int(n) for n in re.findall(r'\b\d+\b(?=[,;])', re.search(r'setarray \.Mob, (.*?;)', SCRIPT, re.S)[1])]


class ReckoningTests(unittest.TestCase):
    def test_bosses_should_each_have_a_gravestone_cost_when_called_back(self):
        bosses = hunt.ring_bosses()
        bands = re.search(r'setarray \.Band\$, (.*?);', SCRIPT, re.S)[1].count('"') // 2
        self.assertEqual(len(set(bosses)), len(bosses))
        self.assertEqual(len(slots()), bands * number('PerBand'))
        for boss in bosses:
            self.assertRegex(TOMBS + SCRIPT, r'setarray \.Cost%d, \d+, \d+;' % boss)

    def test_haste_should_give_45_seconds_to_four_and_a_half_minutes_when_given_a_bosss_hp(self):
        mobs = {m['Id']: m for m in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
        rates = [int(n) for n in re.search(r'setarray \.HasteHp, ([\d, ]+);', SCRIPT)[1].split(',')]
        times = [30 + mobs[boss]['Hp'] // rates[i // number('PerBand')] for i, boss in enumerate(slots()) if boss]

        self.assertEqual((min(times) // 5 * 5, max(times)), (45, 270))
        self.assertIn("45 seconds to 4 and a half minutes, by the boss's HP", GUIDE)

    def test_bosses_should_each_drop_a_unique_when_vows_raise_its_chance(self):
        items, by_aegis = hunt.item_table()
        rolled = {int(n) for n in re.findall(r'\b61\d{3}\b', LOOT)}
        mobs = {m['Id']: m for m in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
        for boss in hunt.ring_bosses():
            drops = {by_aegis[d['Item']] for d in mobs[boss]['Drops'] if d['Item'] in by_aegis}
            self.assertTrue(drops & rolled, mobs[boss]['Name'])

    def test_ring_should_be_open_ground_when_given_every_place_in_it(self):
        places = re.findall(r'^(a4_ring|a4_camp),(\d+),(\d+),\d', SCRIPT, re.M)
        places += re.findall(r'warp "(a4_\w+)", (\d+), (\d+);', SCRIPT)
        spawn = re.search(r'monster \.@map\$, (\d+), (\d+),', SCRIPT)
        places.append(('a4_ring', spawn[1], spawn[2]))
        reach = number('LanternRange')
        places += [('a4_ring', number('LanternX') + dx, number('LanternY') + dy) for dx in (-reach, 0, reach)
                   for dy in (-reach, 0, reach) if not dx or not dy]
        grids = {name: map_cells(name) for name in {place[0] for place in places}}
        for name, x, y in places:
            width, _, cells = grids[name]
            self.assertIn(cells[int(y) * width + int(x)], WALKABLE, (name, x, y))

    def test_guide_should_give_the_scripts_numbers_when_it_explains_the_ring(self):
        odds = [int(n) for n in re.search(r'setarray \.Odds, ([\d, ]+);', SCRIPT)[1].split(',')]
        self.assertEqual(odds, [100, 150, 200, 300])
        for text in ('1.5 times as often', 'Twice as often', '3 times as often',
                     'every %d seconds it marks' % number('StepEvery'), '%d seconds later' % number('StepWait'),
                     '%d%% of your Max HP' % number('StepHurt'), 'more than %d cells' % number('LanternRange'),
                     'one spot for %d seconds' % number('Patience'), 'soft for %d seconds' % number('SoftFor'),
                     'within %d cells' % number('SoftRange')):
            self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
