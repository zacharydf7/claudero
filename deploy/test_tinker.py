"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OVERCHARGE = 24     # the most more an NPC pays, from Overcharge at level 10, rounded down


class TinkerTests(unittest.TestCase):
    """The Roadside Tinker's gear has to sell to NPCs for less than its materials, or making it to sell would be worth
    more than hunting."""

    def test_gear_should_sell_for_less_than_its_materials_when_given_each_tinker_recipe(self):
        script = (ROOT / 'npc/custom/greenwood.txt').read_text(encoding='utf-8')
        items = {item['id']: item for item in
                 json.loads((ROOT / 'portal/src/database.json').read_text(encoding='utf-8'))['items']}
        sell = {int(block.split('\n', 1)[0]): int(found[1])
                for block in (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8').split('\n  - Id: ')[1:]
                if (found := re.search(r'\n    Sell: (\d+)', block.split('\n  #')[0]))}

        def value(item):
            return sell.get(item, items[item].get('buy', 0) // 2)

        gear = [int(n) for n in re.search(r'setarray \.Gear, ([\d, ]+);', script)[1].split(',')]
        recipes = re.findall(r'"([\d ]+)"', re.search(r'setarray \.Recipe\$, (.*?);', script, re.S)[1])
        self.assertEqual(len(gear), len(recipes))
        # The Tusker's Grudge makes one piece cheaper.
        index, cheaper = re.search(r'\.@recipe\$\[(\d)\] = "([\d ]+)";', script).groups()
        for item, recipe in [*zip(gear, recipes), (gear[int(index)], cheaper)]:
            numbers = [int(n) for n in recipe.split()]
            cost = sum(value(material) * amount for material, amount in zip(numbers[::2], numbers[1::2]))
            with self.subTest(item=item, recipe=recipe):
                self.assertLess(value(item) * (100 + OVERCHARGE) // 100, cost)


if __name__ == '__main__':
    unittest.main()
