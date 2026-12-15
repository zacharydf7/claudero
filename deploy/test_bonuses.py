"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('bonuses_build',
                                               Path(__file__).resolve().parent / 'bonuses' / 'build.py')
bonuses = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bonuses)


class BonusesTests(unittest.TestCase):
    DATA = json.loads(bonuses.render())

    def test_render_should_read_legacys_tables_when_given_legacy_txt(self):
        legacy = self.DATA['legacy']
        self.assertEqual(legacy['slots'][:3], ['', 'EXP +1%', '%s +1'])
        self.assertEqual(legacy['stats'], ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK'])
        self.assertEqual(len(legacy['milestones']), 10)

    def test_render_should_read_each_class_line_when_given_mastery_txt(self):
        mastery = self.DATA['mastery']
        self.assertEqual(mastery['names'][0], 'Knight')
        self.assertEqual(mastery['bonuses'][0], 'Max HP +%d%')
        self.assertEqual(mastery['per'][16], 2)
        self.assertEqual(sorted(mastery['order']), list(range(len(mastery['names']))))

    def test_render_should_read_each_honor_when_given_honors_data_txt(self):
        self.assertEqual(self.DATA['honors'][0]['name'], "Nightmare's Bane")

    def test_written_file_should_match_the_scripts_when_called(self):
        self.assertEqual(bonuses.OUT.read_text(encoding='utf-8'), bonuses.render(),
                         'portal/src/bonuses.json is stale: run python deploy/bonuses/build.py')


if __name__ == '__main__':
    unittest.main()
