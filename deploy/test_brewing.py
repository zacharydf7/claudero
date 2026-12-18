"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHARMACY = 228
MEDICINE_BOWL = 7134
# The most off what a shop charges, from a Rogue's Compulsion Discount at level 5 (25%; a Merchant's Discount gives
# 24%), and the most more for what an NPC buys, from Overcharge at level 10 (24%). Both apply to each item's price,
# rounded down.
DISCOUNT, OVERCHARGE = 25, 24


class BrewingTests(unittest.TestCase):
    """The Alchemy Supplier sells herbs, so a potion brewed only from what the shops sell has to sell back to NPCs for
    less than its ingredients cost, or brewing to sell would make zeny without end."""

    def test_potion_should_sell_for_less_than_its_ingredients_when_given_a_recipe_the_shops_supply(self):
        sources = json.loads((ROOT / 'portal/src/items.json').read_text(encoding='utf-8'))['sources']
        items = json.loads((ROOT / 'portal/src/database.json').read_text(encoding='utf-8'))['items']
        buy = {item['id']: item['buy'] for item in items if 'buy' in item}
        sell = {int(block.split('\n', 1)[0]): int(found[1])
                for block in (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8').split('\n  - Id: ')[1:]
                if (found := re.search(r'\n    Sell: (\d+)', block))}

        def shop_price(item):
            prices = [row['zeny'] for row in sources.get(str(item), []) if row['how'] == 'Shop']
            return min(prices) if prices else None

        checked = []
        for line in (ROOT / 'db/re/produce_db.txt').read_text(encoding='utf-8').splitlines():
            fields = [int(n) for n in line.split('//')[0].split(',') if n.strip()]
            if len(fields) < 7 or fields[3] != PHARMACY:
                continue
            product = fields[1]
            # Materials come in pairs after the skill level; an amount of 0 is a creation guide, which isn't used up.
            used = [(item, amount) for item, amount in zip(fields[5::2], fields[6::2]) if amount]
            prices = [shop_price(item) for item, _ in used]
            if None in prices:
                continue
            prices.append(shop_price(MEDICINE_BOWL))
            used.append((MEDICINE_BOWL, 1))
            cost = sum(price * (100 - DISCOUNT) // 100 * amount for price, (_, amount) in zip(prices, used))
            earned = sell.get(product, buy.get(product, 0) // 2)
            with self.subTest(product=product):
                self.assertGreater(cost, earned * (100 + OVERCHARGE) // 100)
            checked.append(product)

        self.assertEqual(sorted(checked), [501, 503, 504, 505, 970])


if __name__ == '__main__':
    unittest.main()
