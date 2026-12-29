"""A key that appears twice in one database entry, as a bad merge leaves it, is an error neither the server nor the tools
report: the server reads the first of the two, and Python the last.

python deploy/test_db_keys.py
"""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def duplicates(node):
    """The lines of the keys that repeat an earlier one of their mapping, in a composed YAML node."""
    if isinstance(node, yaml.ScalarNode):
        return []
    if isinstance(node, yaml.SequenceNode):
        return [line for child in node.value for line in duplicates(child)]
    keys = [key.value for key, _ in node.value]
    return [key.start_mark.line + 1 for i, (key, _) in enumerate(node.value) if key.value in keys[:i]] + [
        line for _, child in node.value for line in duplicates(child)]


class DatabaseKeysTest(unittest.TestCase):
    def test_entry_ShouldHaveEachKeyOnce_WhenGivenEachImportFile(self):
        for path in sorted((ROOT / 'db/import').glob('*.yml')):
            with self.subTest(path=path.name):
                node = yaml.compose(path.read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
                self.assertEqual([], duplicates(node) if node else [])

    def test_monsters_ShouldEachHaveTheirOwnAegisName_WhenMobAvailFindsThemByIt(self):
        ids = {}
        for mob in yaml.load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)['Body']:
            ids.setdefault(mob.get('AegisName'), set()).add(mob['Id'])
        ids.pop(None, None)  # an entry that changes an official monster can leave its name out
        self.assertEqual({}, {name: found for name, found in ids.items() if len(found) > 1})


if __name__ == '__main__':
    unittest.main()
