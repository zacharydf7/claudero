"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class LockerTests(unittest.TestCase):
    """The bought lockers (#150) are set in three places that have to agree: their storages in
    conf/import/inter_server.yml, the script that sells them and the engine code that sizes them."""

    SCRIPT = (ROOT / 'npc/custom/lockers.txt').read_text(encoding='utf-8')

    def setting(self, name):
        return int(re.search(r'\$@%s = (\d+);' % name, self.SCRIPT)[1])

    def test_storages_should_match_the_script_when_given_the_inter_server_file(self):
        first, last = self.setting('LockerFirst'), self.setting('LockerLast')
        steps = len(re.search(r'setarray \$@LockerGrow, ([^;]+);', self.SCRIPT)[1].split(','))
        entries = re.findall(r'- ID: (\d+)\n\s+Name: "[^"]+"\n\s+Table: (\w+)\n\s+Max: (\d+)',
                             (ROOT / 'conf/import/inter_server.yml').read_text(encoding='utf-8'))
        lockers = [(int(id), table, int(most)) for id, table, most in entries if first <= int(id) <= last]

        self.assertEqual(lockers, [(id, 'locker%d' % (id - first + 1), 100 * (steps + 1))
                                   for id in range(first, last + 1)])

    def test_engine_should_size_the_scripts_lockers_when_given_storage_cpp(self):
        source = (ROOT / 'src/map/storage.cpp').read_text(encoding='utf-8')

        self.assertIn('id < %d || id > %d' % (self.setting('LockerFirst'), self.setting('LockerLast')), source)


if __name__ == '__main__':
    unittest.main()
