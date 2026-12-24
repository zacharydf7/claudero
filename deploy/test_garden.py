"""Checks the Gathering Garden and Fennel's Almanac (#242): npc/custom/garden.txt, the plants in deploy/garden/plants.yml,
what the site and the guide say of them, and The Under-Gardener (npc/custom/under_gardener.txt).
Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import itertools
import json
import re
import unittest
from pathlib import Path

import yaml

from items import build as items
from stars.build import walk_steps
from test_brewing import DISCOUNT, OVERCHARGE

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('garden_build', ROOT / 'deploy/garden/build.py')
garden = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(garden)

SCRIPT = (ROOT / 'npc/custom/garden.txt').read_text(encoding='utf-8')
QUEST = (ROOT / 'npc/custom/under_gardener.txt').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/garden.md').read_text(encoding='utf-8').split())
PLANTS = garden.plants()
RULES = garden.rules()
PLOTS = list(zip(RULES['plotX'], RULES['plotY']))
FIRST = [int(n) for n in re.search(r'setarray \$@PlotFirst, ([\d, ]+);', SCRIPT)[1].split(',')]
MESSAGE_MOST = 255  # web_request.message in npc/custom/webrequests.txt


def touching(plots):
    """{plot: the plots of <plots> up, down and sideways from it}."""
    return {a: [b for b in plots if abs(PLOTS[a][0] - PLOTS[b][0]) + abs(PLOTS[a][1] - PLOTS[b][1]) == 3] for a in plots}


class GardenTests(unittest.TestCase):
    def test_plots_should_stand_where_the_script_says_when_placed(self):
        placed = re.findall(r'^garden,(\d+),(\d+),\d\t.*?Planting Bed#gp(\d)\t4_SOIL', SCRIPT, re.M)
        self.assertEqual([(int(x), int(y), int(plot)) for x, y, plot in placed],
                         [(x, y, plot) for plot, (x, y) in enumerate(PLOTS)])

    def test_npcs_should_be_in_walking_reach_when_given_the_entrance(self):
        entrance = next(entry['Enter'] for entry in yaml.safe_load(
            (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8'))['Body'] if entry['Enter']['Map'] == 'garden')
        walk = walk_steps('garden', (entrance['X'], entrance['Y']))
        for x, y, name in re.findall(r'^garden,(\d+),(\d+),\d\t[^\t]+\t([^\t]+)\t', SCRIPT + QUEST, re.M):
            near = [(int(x) + i, int(y) + j) for i in range(-2, 3) for j in range(-2, 3)]
            self.assertTrue(any(cell in walk for cell in near), name)

    def test_first_plots_should_touch_each_other_when_given_the_four_by_the_door(self):
        self.assertEqual([len(near) for near in touching(FIRST).values()], [2, 2, 2, 2])

    def test_data_should_be_current_when_built_again(self):
        listed, drops = garden.plants(), garden.compost()
        for path, text in ((garden.OUT, garden.render_script(listed, drops)),
                           (garden.JSON_OUT, garden.render_json(listed))):
            self.assertEqual(path.read_text(encoding='utf-8'), text, 'rerun deploy/garden/build.py')

    def test_plants_should_grow_every_trades_material_once_when_called(self):
        script = items.bodies('trades.txt')['Trades']
        for trade, name in enumerate(garden.trades(), start=1):
            grown = [row['Item'] for plant in PLANTS.values() if plant['Trade'] == name for row in plant['Harvest']]
            with self.subTest(trade=name):
                self.assertEqual(sorted(grown), sorted(items.array(script, f'$@TradeItem_{trade}')))

    def test_plants_should_differ_in_their_likes_when_they_share_a_trade(self):
        likes = [(plant['Trade'], *plant['Likes'].values()) for plant in PLANTS.values()]
        self.assertEqual(len(likes), len(set(likes)))
        self.assertLessEqual({plant['Likes']['Rest'] for plant in PLANTS.values()}, {0, 12, 24})

    def test_plants_should_have_ids_in_order_and_names_of_their_own_when_called(self):
        self.assertEqual(list(PLANTS), list(range(1, len(PLANTS) + 1)))
        known, _ = items.hunt.item_table()
        taken = {item.get('Name') for item in known.values()} | {mob['Name'] for mob in garden.bestiary.monsters().values()}
        names = [plant['Name'] for plant in PLANTS.values()]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual([name for name in names if name in taken], [])

    def test_starters_should_all_be_happy_at_once_when_laid_out_right_in_the_first_plots(self):
        starters = [plant for plant in PLANTS.values() if plant['From'] == 'Fennel']
        self.assertEqual(len(starters), 12)
        near = touching(FIRST)
        for wanted in starters:
            found = any(all(any(other['Trade'] == plant['Likes']['Neighbor'] for other in
                                (layout[FIRST.index(b)] for b in near[a]))
                            for a, plant in zip(FIRST, layout))
                        for rest in itertools.product(starters, repeat=3) for layout in [(wanted, *rest)])
            self.assertTrue(found, wanted['Name'])

    def test_tiers_should_give_more_each_time_when_listed(self):
        perfect, more, save = ([n for n in RULES[key] if n is not None] for key in ('tierPerfect', 'tierMore', 'tierSave'))
        for values in (perfect, more, save):
            self.assertEqual(values, sorted(values))
        self.assertEqual(RULES['base'] + RULES['water'] + 3 * RULES['like'], 100)

    def test_messages_should_fit_the_portals_log_when_a_harvest_says_the_most(self):
        known, _ = items.hunt.item_table()
        name = max((known[row['Item']]['Name'] for plant in PLANTS.values() for row in plant['Harvest']), key=len)
        plant = max((plant['Name'] for plant in PLANTS.values()), key=len)
        wrong = 'not what it wanted'
        parts = ['You pick ', '999 ', name, '. ', 'They go', ' into the Garden Chest.', ' Neighbor: ', wrong, '. Compost: ',
                 wrong, '. Picking: ', wrong, '. ', plant, ': ', 'Mastery III', '. ', '20', '% more of what it grows', ', and ', '15',
                 '% of it saved when you craft', '.']
        pick = re.search(r'\tF_GardenPick\t\{\n(.*?)\n\}', SCRIPT, re.S)[1]
        for part in (part for part in parts if len(part) > 4 and part not in (name, plant, 'Mastery III')):
            self.assertIn(part, pick)
        self.assertLessEqual(len(''.join(parts)), MESSAGE_MOST)

    def test_web_garden_should_load_the_almanac_first_when_a_request_waits_for_a_login(self):
        """Pending requests can run before the Almanac's own login event, and a harvest would then overwrite its record."""
        body = re.search(r'\tF_WebGarden\t\{\n(.*?)\n\}', SCRIPT, re.S)[1]
        first = min(body.index(f'"{name}"') for name in ('F_GardenPlant', 'F_GardenPick'))
        self.assertLess(body.index('callfunc "F_GardenLoad";'), first)

    def test_guide_should_say_the_rules_when_called(self):
        tiers = [f'**{name}:** {perfect} perfect harvests. {more}% more, and {save}% saved.' for name, perfect, more, save in
                 zip(*(RULES[key][3:] for key in ('tierNames', 'tierPerfect', 'tierMore', 'tierSave')))]
        for text in (f"**{RULES['grow']} hours**", f"gives {RULES['base']}% of a full harvest", f"Water adds {RULES['water']}%",
                     f"each like adds {RULES['like']}%", f"{RULES['tierMore'][2]}% more of its materials",
                     f"takes {RULES['plotTiers']} tiers in your Almanac", *tiers):
            self.assertIn(text, GUIDE)

    def test_crafts_should_not_sell_for_more_than_they_cost_when_shops_sell_everything_they_take(self):
        """Even with Mastery IV's saving and the best discount and overcharge. Garden materials that no shop sells have no
        such loop: they cost time."""
        known, _ = items.hunt.item_table()
        prices = {}
        for path in (ROOT / 'npc/custom').glob('*.txt'):
            for line in path.read_text(encoding='utf-8').splitlines():
                found = garden.SHOP.match(line)
                for entry in found[1].split(',') if found else []:
                    item, price = (int(n) for n in entry.split(':')[:2])
                    prices[item] = min(prices.get(item, 1 << 31), price if price >= 0 else known[item].get('Buy', 0))
        grown = {row['Item'] for plant in PLANTS.values() for row in plant['Harvest']}
        kept = 1 - RULES['tierSave'][-1] / 100
        checked = []
        for line in (ROOT / 'db/re/produce_db.txt').read_text(encoding='utf-8').splitlines():
            numbers = [int(n) for n in re.findall(r'\d+', line.split('//')[0])]
            taken = list(zip(numbers[5::2], numbers[6::2]))
            if len(numbers) < 7 or not all(item in prices or not amount for item, amount in taken) or numbers[1] not in known:
                continue
            product = known[numbers[1]]
            cost = sum(prices[item] * (100 - DISCOUNT) // 100 * amount * (kept if item in grown else 1)
                       for item, amount in taken if amount)
            sells = product.get('Sell', product.get('Buy', 0) / 2) * (1 + OVERCHARGE / 100)
            checked.append(numbers[1])
            self.assertLessEqual(sells, cost, product['Name'])
        self.assertEqual(sorted(checked), [501, 503, 504, 505, 523, 970, 6128, 12047, 12333, 1000276, 1000277, 1000278,
                                           1000279, 1000280])


class UnderGardenerTests(unittest.TestCase):
    def test_layouts_should_only_make_a_ring_when_all_four_plants_are_happy(self):
        ids = [int(n) for n in re.search(r'setarray \.@plants, ([\d, ]+);\t// Twinwort, Kitweed', QUEST)[1].split(',')]
        near = touching(FIRST)
        happy = [layout for layout in itertools.permutations(ids)
                 if all(any(PLANTS[layout[FIRST.index(b)]]['Trade'] == PLANTS[plant]['Likes']['Neighbor'] for b in near[a])
                        for a, plant in zip(FIRST, layout))]
        # One ring, turned or mirrored: Kitweed and Rumproot, whose like the hint gives away, are in opposite corners.
        self.assertEqual(len(happy), 8)
        names = {plant['Name']: key for key, plant in PLANTS.items()}
        for layout in happy:
            across = FIRST[layout.index(names['Kitweed'])], FIRST[layout.index(names['Rumproot'])]
            self.assertNotIn(across[1], near[across[0]])

    def test_plants_should_be_the_ones_the_dialog_names_when_the_script_uses_their_ids(self):
        for comment, wanted in (('Kitweed, Rumproot and Hornbean', ['Kitweed', 'Rumproot', 'Hornbean']),
                                ('Twinwort, Kitweed, Rumproot and Hornbean', ['Twinwort', 'Kitweed', 'Rumproot', 'Hornbean'])):
            ids = re.search(r'setarray \.@\w+, ([\d, ]+);\t// %s' % comment, QUEST)[1].split(',')
            self.assertEqual([PLANTS[int(n)]['Name'] for n in ids], wanted)
        gift = [int(n) for n in re.search(r'setarray \.@plants, ([\d, ]+);\n\tsetarray \.@known', QUEST)[1].split(',')]
        self.assertEqual(gift, [key for key, plant in PLANTS.items() if plant['From'] == 'Fennel'])

    def test_clues_should_be_word_for_word_when_the_quest_log_repeats_them(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        spoken = [re.sub(r'\^[0-9a-fA-F]{6}', '', line) for line in re.findall(
            r'^\tmes "((?:Twinwort is|Feed it|Pick it|Kitweed likes|Rumproot settles|Hornbean goes)[^"]*)";', QUEST, re.M)]
        self.assertEqual(len(set(spoken)), 6)
        for quest, count in ((98003, 3), (98004, 4)):
            entry = re.search(r'QuestInfoList\[%d\] = \{(.*?)\n\}' % quest, log, re.S)[1]
            clues = re.findall(r'"- \\"(.*?)\\""', entry)
            self.assertEqual(len(clues), count)
            for clue in clues:
                self.assertIn(clue, spoken)


if __name__ == '__main__':
    unittest.main()
