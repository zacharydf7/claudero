"""Checks the crafting trades (npc/custom/trades.txt, #231): that everything their crafts take can be found, and that
later acts' rich spots are richer."""
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'deploy'))
from items import build as items  # noqa: E402

# The skills the trades' crafting uses
CRAFTS = {'AM_PHARMACY', 'ASC_CDP', 'GC_RESEARCHNEWPOISON', 'RK_RUNEMASTERY', 'SA_CREATECON', 'BO_BIONIC_PHARMACY',
          'GN_MIX_COOKING', 'GN_S_PHARMACY', 'MT_M_MACHINE', 'BS_STEEL', 'BS_ENCHANTEDSTONE', 'BS_SWORD', 'BS_DAGGER',
          'BS_TWOHANDSWORD', 'BS_AXE', 'BS_MACE', 'BS_KNUCKLE', 'BS_SPEAR'}


def body(path):
    return yaml.load((ROOT / path).read_text(encoding='utf-8'), Loader=yaml.CSafeLoader).get('Body') or []


def recipes():
    """{skill: [(product, [materials])]} for the crafts in CRAFTS."""
    names = {skill['Id']: skill['Name'] for skill in body('db/re/skill_db.yml')}
    found = {}
    for line in (ROOT / 'db/re/produce_db.txt').read_text(encoding='utf-8').splitlines():
        numbers = [int(n) for n in re.findall(r'\d+', line.split('//')[0])]
        if len(numbers) >= 7 and names.get(numbers[3]) in CRAFTS:
            found.setdefault(names[numbers[3]], []).append((numbers[1], numbers[5::2]))
    return found


class TradesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = items.bodies('trades.txt')['Trades']
        cls.trades = range(1, len(items.array(cls.script, '$@TradeName$')))
        cls.known, cls.ids = items.hunt.item_table()

    def test_recipes_should_only_take_what_players_can_find_when_a_trade_covers_their_skill(self):
        found = {item for trade in self.trades for item in items.array(self.script, f'$@TradeItem_{trade}')}
        for line in (ROOT / 'npc/custom/market.txt').read_text(encoding='utf-8').splitlines():
            if '\tshop\t' in line:
                found |= {int(item) for item in re.findall(r',(\d+):', line)}
        for mob in body('db/import/mob_db.yml'):
            if mob['Id'] >= 31000:  # the acts' monsters
                found |= {self.ids[drop['Item']] for drop in mob.get('Drops') or []}
        crafts = recipes()
        self.assertEqual(set(crafts), CRAFTS)
        found |= {product for made in crafts.values() for product, _ in made}
        for skill, made in crafts.items():
            for product, materials in made:
                with self.subTest(skill=skill, product=product):
                    self.assertEqual([item for item in materials if item not in found], [])

    def test_trades_should_weigh_every_material_once_when_called(self):
        for trade in self.trades:
            materials, odds = (items.array(self.script, f'$@{name}_{trade}') for name in ('TradeItem', 'TradeOdds'))
            with self.subTest(trade=trade):
                self.assertEqual(len(materials), len(odds))
                self.assertEqual(len(materials), len(set(materials)))
                self.assertEqual([item for item in materials if item not in self.known], [])
                self.assertGreater(min(odds), 0)

    def test_rich_spots_should_get_richer_when_they_come_later(self):
        maps, trades, chances = (items.array(self.script, f'$@Rich{name}') for name in ('Map$', 'Trade', 'Chance'))
        self.assertEqual(len(maps), len(trades))
        self.assertEqual(len(maps), len(chances))
        for trade in self.trades:
            own = [chance for of, chance in zip(trades, chances) if of == trade]  # in the order players reach the maps
            self.assertGreaterEqual(len(own), 2, trade)
            self.assertEqual(own, sorted(own), trade)
        spawned = set(re.findall(r'^(\w+),[^\t]*\t(?:boss_)?monster\t', '\n'.join(
            path.read_text(encoding='utf-8') for path in (ROOT / 'npc/custom').glob('*.txt')), re.M))
        self.assertEqual([name for name in maps if name not in spawned], [])


if __name__ == '__main__':
    unittest.main()
