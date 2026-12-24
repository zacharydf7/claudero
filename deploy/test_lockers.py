"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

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

        self.assertEqual(lockers, [(id, 'locker%d' % (id - first + 1), 100 * (steps + 1))
                                   for id in range(first, last + 1)])

    def test_garden_chest_should_be_the_storage_after_the_lockers_when_given_every_place_that_names_it(self):
        chest = self.setting('GardenChest')
        self.assertEqual(chest, self.setting('LockerLast') + 1)
        self.assertRegex((ROOT / 'conf/import/inter_server.yml').read_text(encoding='utf-8'),
                         r'- ID: %d\n\s+Name: "Garden Chest"\n\s+Table: locker%d\n' % (chest, chest - self.setting('LockerFirst') + 1))
        self.assertEqual(int(self.portal_setting('GARDEN_CHEST')), chest)

    def test_engine_should_size_the_scripts_lockers_when_given_storage_cpp(self):
        source = (ROOT / 'src/map/storage.cpp').read_text(encoding='utf-8')

        self.assertIn('id < %d || id > %d' % (self.setting('LockerFirst'), self.setting('GardenChest')), source)

    def test_portal_should_match_the_script_when_given_lockers_ts(self):
        grow = re.search(r'setarray \$@LockerGrow, ([^;]+);', self.SCRIPT)[1]
        kinds = re.search(r'setarray \$@LockerKind\$, ([^;]+);', self.SCRIPT)[1]
        gear = re.search(r'- ID: (\d+)\n\s+Name: "Gear Locker"\n\s+Table: gear_locker\n\s+Max: (\d+)',
                         (ROOT / 'conf/import/inter_server.yml').read_text(encoding='utf-8'))

        self.assertEqual(int(self.portal_setting('FIRST_LOCKER')), self.setting('LockerFirst'))
        self.assertEqual(int(self.portal_setting('LAST_LOCKER')), self.setting('LockerLast'))
        self.assertEqual(int(self.portal_setting('LOCKER_MARKS')), self.setting('LockerMarks'))
        self.assertEqual([int(n.replace('_', '')) for n in self.portal_setting('LOCKER_GROW').strip('[]').split(',')],
                         [int(n) for n in grow.split(',')])
        self.assertEqual(re.findall(r'"([^"]+)"', self.portal_setting('LOCKER_KINDS')), re.findall(r'"([^"]+)"', kinds))
        self.assertEqual((int(self.portal_setting('GEAR_LOCKER')), int(self.portal_setting('GEAR_LOCKER_SLOTS'))),
                         (int(gear[1]), int(gear[2])))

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
