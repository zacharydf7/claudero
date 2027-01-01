"""Checks where zeny comes from (#309): the valuables, the maps that drop them and the Loot guide's tables."""
import importlib.util
import re
import statistics
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('hunt_build', ROOT / 'deploy/hunt/build.py')
hunt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hunt)

LOCKERS = (ROOT / 'npc/custom/lockers.txt').read_text(encoding='utf-8')
LOOT = (ROOT / 'npc/custom/loot.txt').read_text(encoding='utf-8')
GUIDE = (ROOT / 'portal/src/guides/loot.md').read_text(encoding='utf-8')
VALUABLES = [int(n) for n in re.findall(r'\d+', re.search(r'\$@LockerValuable, ([^;]+);', LOCKERS)[1])]
TREASURES = [int(n) for kind in ('Treasures', 'GrandTreasures')
             for n in re.findall(r'\d+', re.search(r'setarray \.%s, ([^;]+);' % kind, LOOT)[1])]
# Each level band's zeny maps, by the first level of its maps' monsters
ZENY_MAPS = {1: ['a1_fild06'], 33: ['a2_fild08'], 57: ['a3_cove'], 73: ['a4_shore'], 87: ['a5_wyrm01', 'a5_wyrm02'],
             105: ['a1_ember03'], 112: ['a2_sealed'], 125: ['a3_shrine'], 140: ['a4_crypt01'], 160: ['a5_vault01'],
             185: ['a5_beds'], 200: ['a6_gnawed'], 215: ['a6_splash'], 235: ['a6_under'], 255: ['a6_small']}


class ZenyTests(unittest.TestCase):
    ITEMS, BY_AEGIS = hunt.item_table()
    MOBS = hunt.bestiary.monsters()
    SETTINGS = hunt.battle_settings()

    def sells(self, item):
        return hunt.shop_pays(item, self.SETTINGS)

    def pays(self):
        """{map: (its monsters' average level, what a kill's materials sell for)} for our own maps."""
        by_aegis = {name.lower(): i for name, i in self.BY_AEGIS.items()}
        kill = {}
        for mob_id, mob in self.MOBS.items():
            drops = [(self.ITEMS[by_aegis[drop['Item'].lower()]], drop['Rate']) for drop in mob.get('Drops') or []
                     if drop['Item'].lower() in by_aegis]
            kill[mob_id] = sum(hunt.drop_rate(rate, item, mob, False, self.SETTINGS) / 10000 * self.sells(item)
                               for item, rate in drops if item.get('Type', 'Etc') == 'Etc')
        found = {}
        for name, spawns in hunt.spawn_table(self.MOBS).items():
            amount = sum(n for _, n in spawns)
            if re.match(r'a\d_(?!rift)', name) and amount >= 20:
                found[name] = (sum(self.MOBS[i]['Level'] * n for i, n in spawns) / amount,
                               sum(kill[i] * n for i, n in spawns) / amount)
        return found

    def test_zeny_maps_should_pay_two_to_three_times_the_usual_and_the_most_when_compared_to_their_bands_other_maps(self):
        pays, lows = self.pays(), sorted(ZENY_MAPS)
        zeny_maps = {name for names in ZENY_MAPS.values() for name in names}
        for low, high in zip(lows, [*lows[1:], 1000]):
            others = {name: zeny for name, (level, zeny) in pays.items()
                      if low <= level < high and name not in zeny_maps}
            for name in ZENY_MAPS[low]:
                with self.subTest(name):
                    self.assertTrue(low <= pays[name][0] < high)
                    self.assertTrue(1.9 < pays[name][1] / statistics.median(others.values()) < 3.1)
                    # The Temple's upper floors pay about as well as Wyrm's Roost, as the guide says.
                    self.assertEqual([other for other, zeny in others.items() if zeny > 1.05 * pays[name][1]], [])

    def test_shops_should_pay_a_quarter_rounded_up_when_given_gear(self):
        pays = lambda **item: hunt.shop_pays(item, {'gear_sell_rate': 25})
        self.assertEqual([pays(Type=kind, Buy=20) for kind in ('Weapon', 'Armor', 'ShadowGear', 'Shadowgear')], [3] * 4)
        self.assertEqual((pays(Type='Etc', Buy=20), pays(Sell=7), pays(Buy=20, Trade={'NoSell': True})), (10, 7, 0))

    def test_valuables_should_be_the_items_that_only_sell_when_given_the_clients_texts(self):
        texts = (ROOT / 'client-patch/SystemEN/itemInfo_C.lua').read_bytes().decode('cp949')
        told = {int(m[1]) for m in re.finditer(
            r'\n\t\[(\d+)\] = \{(?:(?!\n\t\}).)*?Sell this to any shop\. It has no other use\.', texts, re.S)}
        self.assertEqual(told, set(VALUABLES))
        self.assertLessEqual(set(TREASURES), set(VALUABLES))
        for item in VALUABLES:
            with self.subTest(self.ITEMS[item]['Name']):
                self.assertGreater(self.sells(self.ITEMS[item]), 0)
                self.assertNotIn('Trade', self.ITEMS[item])
                # What drops them and sorts them, and nothing that takes one
                named = {path.name for path in (ROOT / 'npc/custom').glob('*.txt')
                         if re.search(rf'\b{item}\b', path.read_text(encoding='utf-8', errors='replace'))}
                self.assertLessEqual(named, {'lockers.txt', 'loot.txt', 'loot_filter.txt'})

    def test_treasures_should_glow_by_how_rare_they_are_when_dropped(self):
        half = len(TREASURES) // 2
        for items, pillar in (TREASURES[:half], 'YELLOW_PILLAR'), (TREASURES[half:], 'RED_PILLAR'):
            self.assertEqual({self.ITEMS[item]['Flags']['DropEffect'] for item in items}, {pillar})

    def test_pillars_of_light_should_mark_only_the_best_finds_when_dropped(self):
        shards = [60005, 60007]  # Radiant and Corruption
        for item in self.ITEMS.values():
            if (item.get('Flags') or {}).get('DropEffect', 'CLIENT') != 'CLIENT' and item['Type'] != 'Card':
                original = self.BY_AEGIS[item['Original']] if 'Original' in item else item['Id']
                with self.subTest(item['Name']):
                    self.assertTrue(61000 <= original < 63000 or original in TREASURES + shards)
        # A drop's bonuses give it none, and the guides say how rare anything else has to be.
        self.assertIn('\nrndopt_drop_pillar: off\n', (ROOT / 'conf/import/battle_conf.txt').read_text(encoding='utf-8'))
        code = (ROOT / 'src/map/pc.cpp').read_text(encoding='utf-8')
        rare = re.search(r'return drop_rate > 0 && drop_rate < (\d+);', code)
        self.assertIn(f'if it drops less than {int(rare[1]) / 100:g}% of the time', ' '.join(GUIDE.split()))

    def test_guide_should_give_every_valuable_its_price_when_given_the_loot_guide(self):
        for item in VALUABLES:
            name, zeny = self.ITEMS[item]['Name'], f'{self.sells(self.ITEMS[item]):,}'
            with self.subTest(name):
                self.assertRegex(GUIDE, rf'{re.escape(name)}(?: \||,) {zeny} \|')

    def test_guide_should_give_the_servers_chances_when_given_what_drops_a_valuable(self):
        by_aegis = {name.lower(): i for name, i in self.BY_AEGIS.items()}
        for item in set(VALUABLES) - set(TREASURES):
            name = self.ITEMS[item]['Name']
            chances = {hunt.drop_rate(drop['Rate'], self.ITEMS[item], mob, False, self.SETTINGS) / 100
                       for mob in self.MOBS.values() for drop in mob.get('Drops') or []
                       if by_aegis.get(drop['Item'].lower()) == item}
            said = {float(n) for row in re.findall(rf'^\|.*\| {re.escape(name)} \|.*$', GUIDE, re.M)
                    for n in re.findall(r'([\d.]+)%', row)}
            with self.subTest(name):
                self.assertLessEqual(said, chances)


if __name__ == '__main__':
    unittest.main()
