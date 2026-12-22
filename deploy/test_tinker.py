"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OVERCHARGE = 24     # the most more an NPC pays, from Overcharge at level 10, rounded down


class TinkerTests(unittest.TestCase):
    """Gear made from a field's materials has to sell to NPCs for less than those materials, or making it to sell would
    be worth more than hunting."""

    def test_gear_should_sell_for_less_than_its_materials_when_given_each_field_recipe(self):
        items = {item['id']: item for item in
                 json.loads((ROOT / 'portal/src/database.json').read_text(encoding='utf-8'))['items']}
        sell = {int(block.split('\n', 1)[0]): int(found[1])
                for block in (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8').split('\n  - Id: ')[1:]
                if (found := re.search(r'\n    Sell: (\d+)', block.split('\n  #')[0]))}

        def value(item):
            return sell.get(item, items[item].get('buy', 0) // 2)

        # The Roadside Tinker, the Mycologist, the Woods Hermit, Ilse and the Shieldwright, with how many pieces a favor makes cheaper.
        for path, favors in [('npc/custom/greenwood.txt', 1), ('npc/custom/spore_hollow.txt', 2),
                             ('npc/custom/haunted_woods.txt', 1), ('npc/custom/moonlit_hollows.txt', 0),
                             ('npc/custom/rotwood_den.txt', 0)]:
            script = (ROOT / path).read_text(encoding='utf-8')
            gear = [int(n) for n in re.search(r'setarray \.Gear, ([\d, ]+);', script)[1].split(',')]
            recipes = re.findall(r'"([\d ]+)"', re.search(r'setarray \.Recipe\$, (.*?);', script, re.S)[1])
            cheaper = re.findall(r'\.@recipe\$\[(\d)\] = "([\d ]+)";', script)
            self.assertEqual((len(gear), favors), (len(recipes), len(cheaper)))
            for item, recipe in [*zip(gear, recipes), *((gear[int(index)], recipe) for index, recipe in cheaper)]:
                numbers = [int(n) for n in recipe.split()]
                cost = sum(value(material) * amount for material, amount in zip(numbers[::2], numbers[1::2]))
                with self.subTest(item=item, recipe=recipe):
                    self.assertLess(value(item) * (100 + OVERCHARGE) // 100, cost)


if __name__ == '__main__':
    unittest.main()
