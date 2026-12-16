"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('market_build', Path(__file__).resolve().parent / 'market' / 'build.py')
market = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(market)

MONSTERS = [{'id': 1, 'kind': 'normal', 'level': 10, 'maps': [['a1_fild01', 5]]},
            {'id': 2, 'kind': 'normal', 'level': 30, 'maps': [['a2_rift001', 5]]},
            {'id': 3, 'kind': 'boss', 'level': 50, 'maps': [['a1_dun01', 1]]}]
CRAFTING = {'fixedPower': [[61000, 61999]], 'catalysts': [[7000, 'Catalyst']],
            'materials': {'shards': [7001], 'essences': [], 'stones': [], 'dust': 7002, 'seal': 7003}}
OBTAINABLE = {'hidden': {'items': [1203]}, 'events': {'christmas': {'items': [1204]}}}


def item(id, type, drops, **fields):
    return {'id': id, 'type': type, 'drops': [[m, 100] for m in drops], **fields}


def pools(*items, prices={}, gated=()):
    database = {'monsters': MONSTERS, 'items': list(items) + [item(i, 'Healing', [], buy=100) for i in market.SUPPLIES]}
    return market.pools(database, OBTAINABLE, CRAFTING, prices, set(gated))


class PoolsTests(unittest.TestCase):
    def test_pools_should_sell_gear_at_three_quarters_of_its_buy_price_when_given_regular_drops(self):
        sword = item(1201, 'Weapon', [1], buy=1000, locations=['Right_Hand'], slots=3)
        boots = item(2401, 'Armor', [1, 3], buy=1, locations=['Shoes'])

        self.assertEqual(pools(sword, boots)[0], [(1201, 750, 0, 3), (2401, 1, 4, 0)])

    def test_pools_should_leave_out_gear_when_given_boss_only_hidden_event_costume_or_fixed_power_items(self):
        left_out = [item(1202, 'Weapon', [3], buy=1000, locations=['Right_Hand']),
                    item(1203, 'Weapon', [1], buy=1000, locations=['Right_Hand']),
                    item(1204, 'Weapon', [1], buy=1000, locations=['Right_Hand']),
                    item(19500, 'Armor', [1], buy=1000, locations=['Costume_Head_Top']),
                    item(61500, 'Armor', [1], buy=1000, locations=['Head_Top']),
                    item(1205, 'Weapon', [1], locations=['Right_Hand'])]

        self.assertEqual(pools(*left_out)[0], [])

    def test_pools_should_price_cards_by_weakest_dropper_and_skip_boss_cards_when_given_cards(self):
        cards = [item(4001, 'Card', [1, 2], locations=['Armor']),
                 item(4002, 'Card', [1, 3], locations=['Armor']),
                 item(4003, 'Card', [2], locations=['Both_Accessory'])]

        self.assertEqual(pools(*cards)[1], [(4001, 17000, [2]), (4003, 47000, [6])])

    def test_pools_should_sell_act_materials_only_when_given_regular_drops_outside_rifts_and_not_artisan_ones(self):
        materials = [item(909, 'Etc', [1], buy=10), item(910, 'Etc', [2], buy=10), item(911, 'Etc', [3], buy=10),
                     item(7001, 'Etc', [1], buy=10), item(7000, 'Etc', [1], buy=10)]

        self.assertEqual(pools(*materials)[2], [(909, 7)])

    def test_pools_should_price_supplies_from_shops_when_given_shop_prices(self):
        prices = {market.SUPPLIES[0]: 1200, market.SUPPLIES[1]: None}

        self.assertEqual(pools(prices=prices)[3][:3], [(market.SUPPLIES[0], 900), (market.SUPPLIES[1], 75),
                                                       (market.SUPPLIES[2], 75)])

    def test_pools_should_leave_out_ammo_when_given_ammo_the_armory_gates_or_without_a_buy_price(self):
        ammo = [item(1750, 'Ammo', [], buy=1), item(1751, 'Ammo', [], buy=3), item(1752, 'Ammo', [])]

        self.assertEqual(pools(*ammo, prices={1750: 4}, gated=[1751])[4], [(1750, 3)])


class ShopsTests(unittest.TestCase):
    def test_shops_should_read_prices_and_gated_ammo_when_given_the_tool_dealer_alchemy_supplier_and_armory(self):
        npcs = ('a1_camp,50,132,6\tshop\tTool Dealer#camp\t53,611:-1,60010:50\n'
                'market,150,95,2\tshop\tAlchemy Supplier#mk\t4_F_ALCHE_A,508:150')
        armory = ('\tcallsub S_Ammo, 1750, 1, -1, 1, 12004;\t// Arrow\n\tcallsub S_Ammo, 1753, 2, -1, 5, 12006;\n'
                  '\tcallsub S_Ammo, 1752, 1, 0, 5, 12008;')

        self.assertEqual(market.shops(npcs, armory),
                         ({611: None, 60010: 50, 508: 150, 1750: 1, 1753: 5, 1752: 5}, {1753, 1752}))


class SetarrayTests(unittest.TestCase):
    def test_setarray_should_fit_lines_in_120_columns_counting_tabs_as_4_when_given_many_values(self):
        lines = market.setarray('$@MkGear', list(range(10000, 10200))).split('\n')

        self.assertEqual([line for line in lines if len(line.expandtabs(4)) > 120], [])
        self.assertTrue(lines[-1].endswith('10199;'))


class WrittenTests(unittest.TestCase):
    def test_written_file_should_match_the_portal_data_when_called(self):
        load = lambda name: json.loads((market.SRC / name).read_text(encoding='utf-8'))  # noqa: E731
        self.assertEqual(market.OUT.read_text(encoding='utf-8'),
                         market.render(load('database.json'), load('obtainable.json'), load('crafting.json'),
                                       *market.read_shops()),
                         'rerun python deploy/market/build.py')


if __name__ == '__main__':
    unittest.main()
