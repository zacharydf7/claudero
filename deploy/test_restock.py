"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class RestockShopTests(unittest.TestCase):
    """Restock buys from every shop of the server's own (#239), which npc/custom/stash.txt lists by name."""

    @classmethod
    def setUpClass(cls):
        loaded = re.findall(r'(?m)^npc: (npc/custom/[^/\s]+\.txt)',
                            (ROOT / 'npc/scripts_custom.conf').read_text(encoding='utf-8'))
        cls.shops = {name: stock for path in loaded for name, stock in re.findall(
            r'(?m)^(?!//)[^\t\n]+\tshop\t([^\t]+)\t[^,]+,(\S+)', (ROOT / path).read_text(encoding='utf-8'))}
        # The Armory's stock and prices depend on the account, so Restock asks F_ArmoryPrice instead.
        del cls.shops['Armory#shop']

    def test_shops_should_agree_on_a_price_when_given_an_item_several_sell(self):
        prices = {}
        for name, stock in self.shops.items():
            for item, price in re.findall(r'(\d+):(-?\d+)', stock):
                self.assertEqual(prices.setdefault(item, price), price, f'{name} sells {item} at its own price')

    def test_shop_list_should_name_every_shop_when_given_the_loaded_scripts(self):
        script = (ROOT / 'npc/custom/stash.txt').read_text(encoding='utf-8')
        listed = re.findall(r'"([^"]+)"', re.search(r'setarray \$@RestockShop\$, ([^;]+);', script)[1])

        self.assertEqual(sorted(listed), sorted(self.shops))

    def test_menu_should_have_a_case_for_each_option_when_given_the_kafras_menu(self):
        menu = re.search(r'(?ms)^function\tscript\tF_StashMenu\t.*?^}',
                         (ROOT / 'npc/custom/stash.txt').read_text(encoding='utf-8'))[0]
        # One option's text depends on whether buying is on.
        options = re.sub(r'\(RestockBuy \? "[^"]*" : ("[^"]*")\)', r'\1', re.search(r'select\((.*?)\);', menu, re.S)[1])
        most = len(''.join(re.findall(r'"([^"]*)"', options)).split(':'))

        self.assertEqual([int(n) for n in re.findall(r'(?m)^\tcase (\d+):', menu)], [*range(1, most)])
        self.assertIn(f'if (.@pick == {most})\n\t\treturn 0;', menu)    # Never mind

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
