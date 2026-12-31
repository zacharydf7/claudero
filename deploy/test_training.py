"""Checks the Training Grounds (npc/custom/training_grounds.txt, #188) against their map and the typical monsters they copy.
Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import defaultdict
from math import dist
from pathlib import Path
from statistics import median

import yaml

from power import areas
from stars.build import map_cells, walk_steps

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/training_grounds.txt').read_text(encoding='utf-8')
TYPICAL = (ROOT / 'npc/custom/area_power.txt').read_text(encoding='utf-8')
INSTANCE = next(entry for entry in yaml.safe_load((ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8'))['Body']
                if entry['Name'] == 'Training Grounds')
ENTRY = (INSTANCE['Enter']['X'], INSTANCE['Enter']['Y'])


def numbers(name):
    return [int(n) for n in re.search(r'setarray \.%s, ([\d, ]+);' % name, SCRIPT)[1].split(',')]


def names(name):
    return re.findall(r'"([^"]+)"', re.search(r'setarray \.%s, (.+?);' % re.escape(name), SCRIPT, re.S)[1])


def typical(name):
    return [int(n) for n in re.search(r'setarray \$@Typical%s\[1\], ([\d,\s]+);' % name, TYPICAL)[1].split(',')]


class TrainingGroundsTest(unittest.TestCase):
    def test_yard_should_let_players_walk_to_every_dummy_and_npc_when_they_enter(self):
        found = walk_steps('drill_yard', ENTRY)
        npcs = [(int(x), int(y)) for x, y in re.findall(r'^drill_yard,(\d+),(\d+),\d\t', SCRIPT, re.M)]
        self.assertEqual(5, len(npcs))
        for spot in npcs + list(zip(numbers('DummyX'), numbers('DummyY'))):
            self.assertIn(spot, found)

    def test_posts_should_stand_beside_the_quiet_dummies_and_out_of_the_other_ones_reach_when_placed(self):
        posts = re.findall(r'^drill_yard,(\d+),(\d+),\d\t[^\t]+\tTraining Post#tg(\d)', SCRIPT, re.M)
        away = [max(abs(int(x) - numbers('DummyX')[int(post)]), abs(int(y) - numbers('DummyY')[int(post)]))
                for x, y, post in posts]
        self.assertEqual([3, 3, 3], away[:3])
        self.assertGreater(away[3], 9)

    def test_yard_should_have_water_to_cast_from_near_a_quiet_dummy_when_a_spell_needs_the_caster_to_stand_in_it(self):
        # The highest levels of Water Ball use up the water two cells around the caster, and reach 9 cells.
        width, _, cells = map_cells('drill_yard')
        quiet = list(zip(numbers('DummyX'), numbers('DummyY')))[:3]
        spots = [(x, y) for x, y in walk_steps('drill_yard', ENTRY)
                 if all(cells[x + dx + (y + dy) * width] == 3 for dx in range(-2, 3) for dy in range(-2, 3))]
        self.assertTrue(any(dist(spot, dummy) <= 9 for spot in spots for dummy in quiet))

    def test_drill_masters_should_stand_within_reach_of_the_artisan_when_in_a_camp(self):
        artisans = {}
        for path in (ROOT / 'npc/custom').glob('*.txt'):
            artisans.update({camp: (int(x), int(y)) for camp, x, y in re.findall(
                r'^(a\d_camp),(\d+),(\d+),\d\t(?:script|duplicate\(\w+\))\tArtisan#', path.read_text(encoding='utf-8'), re.M)})
        masters = re.findall(r'^(a\d_camp),(\d+),(\d+),\d\tduplicate\(Drill Master\)', SCRIPT, re.M)
        self.assertEqual(6, len(masters))
        for camp, x, y in masters:
            steps = walk_steps(camp, (int(x), int(y))).get(artisans[camp])
            self.assertIsNotNone(steps, camp)
            self.assertLessEqual(steps, 12, camp)

    def test_spells_should_have_a_skill_and_a_ratio_each_when_the_dummy_can_cast_them(self):
        kinds, spells, ratios = names('Attack$'), names('Spell$[2]'), numbers('Ratio')
        self.assertEqual(len(kinds), len(ratios))
        self.assertEqual(len(kinds) - 2, len(spells))

    def test_typical_monsters_should_have_every_number_the_dummies_copy_when_the_script_reads_them(self):
        for name in set(re.findall(r'\$@Typical(\w+)\[', SCRIPT)) | {'Def', 'Mdef'}:
            self.assertEqual(areas.CURVE_LEVELS, len(typical(name)), name)

    def test_typical_monsters_should_be_like_the_middle_one_of_their_levels_when_the_act_maps_have_some(self):
        mobs, uses, spawns = areas.monsters()
        # The Backwater's old ones are what its others turn into, and tougher than their levels (GrowsInto).
        grown = {mob.get('GrowsInto') for mob in mobs.values()}
        old = {mob_id for mob_id, mob in mobs.items() if mob['AegisName'] in grown and 'GrowsInto' not in mob}
        bands, levels = defaultdict(list), defaultdict(set)
        for name, lines in spawns.items():
            for mob_id, n in lines if areas.ACT_MAP.match(name) else []:
                mob = mobs[mob_id]
                take = areas.needs(mob, uses[mob_id])[1]
                if take and mob.get('Class') != 'Boss' and mob_id not in old:
                    bands[(mob['Level'] - 1) // 10] += [(mob['Hp'], take / areas.SURVIVE_SECONDS)] * n
                    levels[(mob['Level'] - 1) // 10].add(mob['Level'])
        # A band's middle says little until maps have most of its levels.
        bands = {band: found for band, found in bands.items() if len(levels[band]) > 3}
        self.assertEqual(28, len(bands))
        for band, found in bands.items():
            for name, values in zip(('Hp', 'Dps'), zip(*found)):
                ratio = median(typical(name)[band * 10:band * 10 + 10]) / median(values)
                self.assertTrue(0.7 < ratio < 1.4, f'{name} of levels {band * 10 + 1} to {band * 10 + 10}: {ratio:.2f}')


if __name__ == '__main__':
    unittest.main()
