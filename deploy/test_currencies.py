import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def script(name):
    return (ROOT / 'npc/custom' / name).read_text(encoding='utf-8')


def numbers(text, name):
    return [int(n) for n in re.search(r'setarray %s,([^;]*);' % re.escape(name), text)[1].split(',')]


# Currencies kept as variables, each with a script that takes it any number of times.
VARIABLES = {
    'Marks': ('refiner.txt', '#CASHPOINTS -= .@cost;'),  # band stones
    'Fortune charges': ('relics.txt', '#Fortune--;'),  # the Memory Instances' chests
    'Labyrinth threads': ('labyrinth.txt', '#LabThreads -= '),
}
# Items that are spent: each with a repeatable use items.json lists for it (deploy/items/build.py).
ITEMS = {
    60006: 'Salvager',  # Shard Dust: shards
    60016: 'Santa Claus',  # Candy Canes: his shop in December
    60021: 'Santa Claus',  # Krampus's Horns
    60022: 'Star Atlas',  # Bronze Keys
    60023: 'Treasure Chest', 60024: 'Treasure Chest',  # Silver and Gold Keys
    25271: 'Winkle',  # Illusion Stones: Morrigane's set
    60036: 'Woods Hermit',  # Witching Hour Tokens
    60270: 'Card Album',  # Album Pages
    60534: 'Ferryman of the Dead',  # Ferry Pennies
    60594: 'Trademistress Ayla',  # Sun Coins
    60692: 'Nulla',  # Ironhide Feathers
    60693: 'Gaffer Gorl',  # Orc-Forged Iron
    60709: 'Oyelaran',  # Harbor Tokens
    **{catalyst: 'Artificer' for catalyst in [*range(60186, 60206), 60406, 60407]},
    **{shard: 'Artificer' for shard in numbers(script('marks.txt'), '.Shards')},
    **{stone: 'Refiner' for stone in numbers(script('refiner.txt'), '.Stones')},
    60056: 'Refiner',  # Warding Seals
    **{relic: 'Relics' for relic in numbers(script('relics.txt'), '.Relics')},
}


class CurrencyTests(unittest.TestCase):
    def test_variable_currencies_should_each_have_a_sink_when_called(self):
        for name, (path, spends) in VARIABLES.items():
            with self.subTest(name):
                self.assertIn(spends, script(path))

    def test_item_currencies_should_each_have_a_repeatable_sink_when_called(self):
        uses = json.loads((ROOT / 'portal/src/items.json').read_text(encoding='utf-8'))['uses']
        for item, how in ITEMS.items():
            with self.subTest(item):
                self.assertIn(how, {use['how'] for use in uses.get(str(item), [])})

    def test_candy_canes_should_trade_for_dust_at_the_portals_rate_when_santas_shop_is_closed(self):
        rate = re.search(r'\$@CaneDust = (\d+);', script('christmas.txt'))[1]
        uses = json.loads((ROOT / 'portal/src/items.json').read_text(encoding='utf-8'))['uses']['60016']
        portal = (ROOT / 'portal/src/relics.ts').read_text(encoding='utf-8')

        self.assertEqual([use['amount'] for use in uses if use.get('item') == 60006], [int(rate)])
        self.assertIn('CANDY_CANE = { id: 60016, dust: %s }' % rate, portal)


if __name__ == '__main__':
    unittest.main()
