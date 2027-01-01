"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import test_currencies

ROOT = Path(__file__).resolve().parent.parent


class LockerTests(unittest.TestCase):
    """The lockers (#150) are set in several places that have to agree: their storages in
    conf/import/inter_server.yml, the script that sells them, the engine code that sizes them and the website's
    Storage page."""

    SCRIPT = (ROOT / 'npc/custom/lockers.txt').read_text(encoding='utf-8')
    PORTAL = (ROOT / 'portal/src/lockers.ts').read_text(encoding='utf-8')

    def setting(self, name):
        return int(re.search(r'\$@%s = (\d+);' % name, self.SCRIPT)[1])

    def portal_setting(self, name):
        return re.search(r'export const %s = ([^;]+);' % name, self.PORTAL)[1]

    def test_storages_should_match_the_script_when_given_the_inter_server_file(self):
        first, last = self.setting('LockerFirst'), self.setting('LockerLast')
        steps = len(re.search(r'setarray \$@LockerGrow, ([^;]+);', self.SCRIPT)[1].split(','))
        entries = re.findall(r'- ID: (\d+)\n\s+Name: "[^"]+"\n\s+Table: (\w+)\n\s+Max: (\d+)',
                             (ROOT / 'conf/import/inter_server.yml').read_text(encoding='utf-8'))
        lockers = [(int(id), table, int(most)) for id, table, most in entries if first <= int(id) <= last]

        self.assertEqual(lockers, [(id, 'locker%d' % (id - first) if id > first else 'gear_locker', 100 * (steps + 1))
                                   for id in range(first, last + 1)])

    def test_slots_should_match_the_servers_when_given_storage_ts(self):
        """The Storage page shows how full Kafra storage and a cart are (#341)."""
        page, server = ((ROOT / path).read_text(encoding='utf-8')
                        for path in ('portal/src/storage.ts', 'src/common/mmo.hpp'))
        for here, there in (('KAFRA_SLOTS', 'MAX_STORAGE'), ('CART_SLOTS', 'MAX_CART')):
            self.assertEqual(re.search(r'export const %s = (\d+);' % here, page)[1],
                             re.search(r'#define %s (\d+)' % there, server)[1])

    def test_uniques_should_have_the_same_ids_when_given_the_script_and_lockers_ts(self):
        page = (ROOT / 'portal/src/lockers.ts').read_text(encoding='utf-8')
        here = re.findall(r'original >= (\d+) && original < (\d+)', page)

        self.assertEqual(here, re.findall(r'\.@base >= (\d+) && \.@base < (\d+)', self.SCRIPT))
        self.assertTrue(here)

    def test_first_locker_should_start_with_what_the_site_shows_when_given_the_script_and_lockers_ts(self):
        id = self.setting('LockerFirst')
        kinds = re.search(r'if \(!#LockerSlots%d\) \{\n\t\t#LockerSlots%d = \$@LockerMost;\n\t\t#LockerTakes%d = ([^;]+);'
                          % (id, id, id), self.SCRIPT)[1]
        name = re.search(r'#LockerName%d\$ = ("[^"]+");' % id, self.SCRIPT)[1]

        self.assertEqual(self.portal_setting('FIRST_LOCKER_KINDS'),
                         kinds.replace('$@LockerHolds', 'LOCKER_HOLDS').replace('$@LockerGear', 'LOCKER_GEAR'))
        self.assertIn('id === FIRST_LOCKER ? %s :' % name, self.portal_setting('lockerDefaultName'))

    def test_web_requests_should_set_the_first_locker_up_first_when_they_come_before_the_login_event(self):
        apply = (ROOT / 'npc/custom/webrequests.txt').read_text(encoding='utf-8').split('F_WebApply\t{')[1]

        self.assertLess(apply.index('callfunc "F_LockerStart";'), apply.index('callfunc("F_Web"'))

    def test_garden_chest_should_be_the_storage_after_the_lockers_when_given_every_place_that_names_it(self):
        chest = self.setting('GardenChest')
        self.assertEqual(chest, self.setting('LockerLast') + 1)
        self.assertRegex((ROOT / 'conf/import/inter_server.yml').read_text(encoding='utf-8'),
                         r'- ID: %d\n\s+Name: "Garden Chest"\n\s+Table: locker%d\n' % (chest, chest - self.setting('LockerFirst')))
        self.assertEqual(int(self.portal_setting('GARDEN_CHEST')), chest)
        self.assertEqual(re.findall(r'if \(#LockerSlots(\d+)\)', self.SCRIPT), [str(chest)])
        fennel = (ROOT / 'npc/custom/under_gardener.txt').read_text(encoding='utf-8')
        self.assertEqual(re.findall(r'#Locker[A-Z][a-z]+(\d+)', fennel), [str(chest)] * 3)

    def test_engine_should_size_the_scripts_lockers_when_given_storage_cpp(self):
        source = (ROOT / 'src/map/storage.cpp').read_text(encoding='utf-8')

        self.assertIn('id < %d || id > %d' % (self.setting('LockerFirst'), self.setting('GardenChest')), source)

    def test_portal_should_match_the_script_when_given_lockers_ts(self):
        grow = re.search(r'setarray \$@LockerGrow, ([^;]+);', self.SCRIPT)[1]
        kinds = re.search(r'setarray \$@LockerKind\$, ([^;]+);', self.SCRIPT)[1]

        self.assertEqual(int(self.portal_setting('FIRST_LOCKER')), self.setting('LockerFirst'))
        self.assertEqual(int(self.portal_setting('LAST_LOCKER')), self.setting('LockerLast'))
        self.assertEqual(int(self.portal_setting('LOCKER_MARKS')), self.setting('LockerMarks'))
        self.assertEqual([int(n.replace('_', '')) for n in self.portal_setting('LOCKER_GROW').strip('[]').split(',')],
                         [int(n) for n in grow.split(',')])
        self.assertEqual(re.findall(r'"([^"]+)"', self.portal_setting('LOCKER_KINDS')), re.findall(r'"([^"]+)"', kinds))
        self.assertEqual(int(self.portal_setting('LOCKER_GEAR')), self.setting('LockerGear'))

    def items(self, name):
        return [int(id) for id in re.search(r'setarray %s, ([^;]+);' % re.escape(name), self.SCRIPT)[1].split(',')]

    def test_item_lists_should_match_the_portal_when_given_lockers_ts(self):
        for name, constant in ('$@LockerCraft', 'CRAFT'), ('$@LockerToken', 'TOKENS'), ('$@LockerValuable', 'VALUABLES'):
            with self.subTest(name):
                portal = re.search(r'const %s = new Set\(\[([^\]]+)\]' % constant, self.PORTAL)[1]
                self.assertEqual([int(id) for id in portal.split(',')], self.items(name))

    def test_crafting_materials_should_have_everything_when_given_the_artificers_and_the_refiners_lists(self):
        scripts = ''.join((ROOT / 'npc/custom' / name).read_text(encoding='utf-8') for name in
                          ('crafting.txt', 'refiner.txt'))
        needed = {int(id) for name in ('Shards', 'Essence', 'Stones') for id in
                  re.search(r'setarray \.%s,([^;]+);' % name, scripts)[1].split(',')}
        items = (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        needed |= {int(id) for id in re.findall(r'- Id: (\d+)\n    AegisName: \w+\n    Name: [^\n]*Catalyst\n', items)}
        self.assertGreater(len(needed), 40)
        self.assertEqual(needed - set(self.items('$@LockerCraft')), set())

    def test_tokens_should_have_every_currency_when_given_the_ones_that_are_not_crafting_materials(self):
        needed = set(test_currencies.ITEMS) - set(self.items('$@LockerCraft'))
        self.assertEqual(needed - set(self.items('$@LockerToken')), set())

    def test_web_requests_should_reach_each_locker_function_when_given_the_portals_kinds(self):
        functions = re.findall(r'^function\tscript\tF_Web(Locker\w+)\t', self.SCRIPT, re.M)
        allowed = re.search(r'setarray \.@kinds\$, ([^;]+);',
                            (ROOT / 'npc/custom/webrequests.txt').read_text(encoding='utf-8'))[1]
        sent = re.search(r'const LOCKER_REQUESTS[^=]*= \[([^\]]+)\]',
                         (ROOT / 'portal/src/app.ts').read_text(encoding='utf-8'))[1]
        typed = re.search(r'kind: ("[^;]+);', (ROOT / 'portal/src/store.ts').read_text(encoding='utf-8'))[1]

        self.assertEqual(len(functions), 4)
        self.assertEqual(re.findall(r'"(\w+)"', sent), functions)
        for kind in functions:
            self.assertIn('"%s"' % kind, allowed)
            self.assertIn('"%s"' % kind, typed)


if __name__ == '__main__':
    unittest.main()
