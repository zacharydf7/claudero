"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class RestockShopTests(unittest.TestCase):
    """Restock's buying (#150) copies the Tool Dealer's and then the Alchemy Supplier's stock into
    npc/custom/stash.txt, since scripts can't read a shop's stock, so the copy has to match the shops."""

    def test_stock_should_match_the_tool_dealer_and_alchemy_supplier_when_given_the_script(self):
        stock = []
        for path, name in (('starter_camp.txt', 'Tool Dealer#camp'), ('market.txt', 'Alchemy Supplier#mk')):
            shop = re.search(r'\tshop\t%s\t[^,]+,(\S+)' % name,
                             (ROOT / 'npc/custom' / path).read_text(encoding='utf-8'))[1]
            stock += [tuple(int(n) for n in entry.split(':')) for entry in shop.split(',')]
        script = (ROOT / 'npc/custom/stash.txt').read_text(encoding='utf-8')

        def script_array(name):
            return [int(n) for n in re.search(r'setarray \$@%s, ([^;]+);' % name, script)[1].split(',')]

        self.assertEqual(list(zip(script_array('RestockShop'), script_array('RestockPrice'))), stock)

    def test_web_request_should_reach_the_script_when_given_the_portals_kind(self):
        allowed = re.search(r'setarray \.@kinds\$, ([^;]+);',
                            (ROOT / 'npc/custom/webrequests.txt').read_text(encoding='utf-8'))[1]

        self.assertIn('"RestockBuy"', allowed)
        self.assertRegex((ROOT / 'npc/custom/stash.txt').read_text(encoding='utf-8'),
                         r'(?m)^function\tscript\tF_WebRestockBuy\t')
        self.assertRegex((ROOT / 'portal/src/app.ts').read_text(encoding='utf-8'),
                         r'const TRAINING_KINDS[^;]*"RestockBuy"')


if __name__ == '__main__':
    unittest.main()
