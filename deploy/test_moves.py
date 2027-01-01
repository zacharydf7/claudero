"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


class MovesTests(unittest.TestCase):
    """What the Storage page and the game tell each other about moving items (#341)."""

    def test_reasons_should_mean_the_same_when_given_the_games_numbers(self):
        values = dict(re.findall(r'STORAGE_MOVE_(\w+) = -(\d+)', read('src/map/storage.hpp')))
        reasons = re.findall(r'"([^"]*)"', re.search(r'const REASONS = \[(.*?)\];', read('portal/src/moves.ts'), re.S)[1])
        words = {'GONE': 'there anymore', 'REFUSED': "can't go there", 'FULL': 'fit', 'HEAVY': 'heavy', 'NOCART': 'cart'}

        self.assertEqual({name: str(next(i for i, reason in enumerate(reasons) if word in reason))
                          for name, word in words.items()}, values)
        # The game's moves.txt has two more of its own, for the zeny of a sale.
        for reason, word in ((6, 'brought in more zeny'), (7, 'cost more zeny')):
            self.assertIn(word, reasons[reason])
            self.assertIn(f'return -{reason};', read('npc/custom/moves.txt'))
        self.assertEqual(len(reasons), len(values) + 3)

    def test_stack_should_list_the_same_fields_when_written_and_read(self):
        command = re.search(r'(?ms)^static bool script_readstack\(.*?^}', read('src/map/script.cpp'))[0]
        key = re.search(r'(?s)const stackKey = .*?\.join\(":"\);', read('portal/src/mariadb.ts'))[0]
        taken = re.findall(r'(?:wanted|option)\.(\w+)(?:\[i\])? = static_cast|wanted\.(unique_id) = ', command)
        columns = {'unique_text': 'unique_id', 'option_id': 'id', 'option_val': 'value', 'option_parm': 'param'}
        sent = [columns.get(name, name) for name in re.findall(r'row(?:\.|\[`)([a-z_]+)', key)]

        self.assertEqual([*dict.fromkeys(sent)], [a or b for a, b in taken])
        self.assertEqual(sent.count('card'), int(re.search(r'#define MAX_SLOTS (\d+)', read('src/common/mmo.hpp'))[1]))
        # Quick Stash looks a copy's rule up by the same name.
        name = re.search(r'(?ms)^BUILDIN_FUNC\(stackname\).*?^}', read('src/map/script.cpp'))[0].split('else {')[1]
        self.assertEqual(re.findall(r'(?:it|option)\.(\w+)(?:\[i\])?(?: <<|;|\n)', name), [a or b for a, b in taken])

    def test_sort_rules_should_read_what_the_site_writes_when_quick_stash_runs(self):
        stash, table = read('npc/custom/stash.txt'), read('portal/src/mariadb.ts')
        columns = re.search(r'(?s)TABLE IF NOT EXISTS portal_sort \((.*?)PRIMARY KEY', table)[1]
        query = re.search(r'(?s)"SELECT CONCAT_WS\(.*?\.@in\$', stash)[0]

        self.assertEqual(set(re.findall(r'`([a-z_]+)`', query)) - {'portal_sort'},
                         set(re.findall(r'^ +([a-z_]+) ', columns, re.M)))
        stays = re.search(r'STAYS = (-?\d+);', read('portal/src/lockers.ts'))[1]
        self.assertIn(f'if (.@own == {stays})', stash)
        self.assertIn(f'IF(`place` = {stays}, 65535, 1 << `place`)', stash)

    def test_sold_items_should_be_kept_alike_when_given_the_games_limits(self):
        script, page = read('npc/custom/moves.txt'), read('portal/src/selling.ts')
        storage = re.search(r'(?s)- ID: 15\n\s+Name: "Sold"\n\s+Table: sold\n\s+Max: (\d+)',
                            read('conf/import/inter_server.yml'))

        self.assertIn('$@MoveSold = 15;', script)
        self.assertIn('export const SOLD = 15;', read('portal/src/moves.ts'))
        for name, constant in (('SoldHours', 'BUYBACK_HOURS'), ('SoldSales', 'BUYBACK_SALES')):
            self.assertEqual(re.search(rf'\$@{name} = (\d+);', script)[1],
                             re.search(rf'export const {constant} = (\d+);', page)[1])
        # One sale has to fit, or its own first stacks would make room for its last ones.
        self.assertIn('export const SALE_MOST = KAFRA_SLOTS;', page)
        self.assertEqual(re.search(r'export const KAFRA_SLOTS = (\d+);', read('portal/src/storage.ts'))[1], storage[1])
        self.assertIn(f'$@SoldStacks = {storage[1]};', script)

    def test_sold_items_should_stay_when_a_waiting_buyback_wants_them(self):
        script = read('npc/custom/moves.txt')
        bodies = dict(re.findall(r'(?ms)^function\tscript\t(\w+)\t(.*?)^}', script))
        for condition in ('b.`undoes` = i.`move`', 'b.`state` = 0', 'l.`line` = i.`line`', 'l.`moved` IS NULL'):
            self.assertIn(condition, bodies['F_SoldWanted'])
        self.assertIn('AND NOT " + callfunc("F_SoldWanted")', bodies['F_SellStack'])
        self.assertRegex(bodies['F_SoldTidy'], r'stays\$ = [^;]+callfunc\("F_SoldWanted"\)')


if __name__ == '__main__':
    unittest.main()
