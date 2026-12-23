"""Checks the Atlas tree (npc/custom/atlas.txt): its tables, the names the scripts ask for, and the portal's copy.

Run it from the repository's root: python -m unittest deploy.test_atlas
"""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('atlas_build', ROOT / 'deploy/atlas/build.py')
atlas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(atlas)
SCRIPTS = {path.name: path.read_text(encoding='utf-8') for path in (ROOT / 'npc/custom').glob('*.txt')}
NODES = atlas.texts(SCRIPTS['atlas.txt'], 'AtlasNode')


class AtlasTests(unittest.TestCase):
    def test_portal_tree_should_match_the_scripts_when_built(self):
        self.assertEqual((ROOT / 'portal/src/atlas.json').read_text(encoding='utf-8'), atlas.render())

    def test_scripts_should_ask_for_real_nodes_when_they_read_the_tree(self):
        # A misspelled name reads as "not taken" and leaves the node doing nothing, without an error.
        asked = {name for script in SCRIPTS.values()
                 for name in re.findall(r'"F_AtlasHas",\s*[\'#]?\w+,\s*"([^"]+)"', script)}
        self.assertEqual(asked, set(NODES))

    def test_node_names_should_fit_the_menus_when_shown(self):
        for name in NODES + atlas.texts(SCRIPTS['atlas.txt'], 'AtlasBranch'):
            self.assertNotIn(':', name)


if __name__ == '__main__':
    unittest.main()
