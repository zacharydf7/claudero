"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)

REFINER = 'npc/custom/refiner.txt'
# refineui isn't here: it opens nothing while feature.refineui is off, so cashmall.txt, which uses it, can stay loaded.
REFINES = re.compile(r'\b(?:successrefitem|failedrefitem|downrefitem|enchantgradeui)\b')


class RefinerTests(unittest.TestCase):
    """Gear is refined only at our Refiner (PROGRESSION.md, Refining): the official refiners break items past +4 for
    other materials, and enchant grades are a power layer the plan leaves out."""

    def test_loaded_scripts_should_leave_refining_to_the_refiner_when_called(self):
        refining = [path for path in bestiary.loaded_files('npc/re/scripts_main.conf', set())
                    if REFINES.search((ROOT / path).read_text(encoding='utf-8', errors='replace'))]

        self.assertEqual(refining, [REFINER])

    def test_loaded_scripts_should_never_destroy_a_players_item_when_a_try_fails(self):
        # failedrefitem deletes the item it's used on, and so does failedremovecards in modes 0 and 2.
        breaks = re.compile(r'\bfailedrefitem\b|\bfailedremovecards [^;]*, *[02];')
        breaking = [path for path in bestiary.loaded_files('npc/re/scripts_main.conf', set())
                    if breaks.search((ROOT / path).read_text(encoding='utf-8', errors='replace'))]

        self.assertEqual(breaking, [])

    def test_item_packages_should_be_unobtainable_when_they_hold_graded_gear(self):
        # A grade is a gear step here (db/gear_steps.yml), which only the Artisan and the portal give.
        def graded(value):
            if isinstance(value, dict):
                return 'Grade' in value or any(graded(part) for part in value.values())
            return isinstance(value, list) and any(graded(part) for part in value)
        packages = yaml.load((ROOT / 'db/re/item_packages.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
        names = {package['Item'] for package in packages['Body'] if graded(package)}
        ids = {item['Id'] for kind in ('usable', 'etc') for item in yaml.load(
            (ROOT / f'db/re/item_db_{kind}.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)['Body']
            if item['AegisName'] in names}
        hidden = json.loads((ROOT / 'portal/src/obtainable.json').read_text(encoding='utf-8'))['hidden']['items']

        self.assertTrue(ids)
        self.assertEqual(ids - set(hidden), set())

    def test_item_scripts_should_not_refine_when_called(self):
        refining = [path.relative_to(ROOT).as_posix() for folder in ('db/re', 'db/import')
                    for path in sorted((ROOT / folder).glob('item*.yml'))
                    if REFINES.search(path.read_text(encoding='utf-8', errors='replace'))]

        self.assertEqual(refining, [])

    def test_laphine_upgrade_items_should_be_unobtainable_when_they_set_a_refine_level(self):
        usable = yaml.load((ROOT / 'db/re/item_db_usable.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)
        upgraders = {item['Id'] for item in usable['Body'] if 'laphine_upgrade' in item.get('Script', '')}
        hidden = json.loads((ROOT / 'portal/src/obtainable.json').read_text(encoding='utf-8'))['hidden']['items']

        self.assertTrue(upgraders)
        self.assertEqual(upgraders - set(hidden), set())

    def test_refine_window_should_be_off_when_given_the_battle_settings(self):
        settings = (ROOT / 'conf/import/battle_conf.txt').read_text(encoding='utf-8')

        self.assertRegex(settings, r'(?m)^feature\.refineui: off$')


if __name__ == '__main__':
    unittest.main()
