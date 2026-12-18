"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('options_build',
                                               Path(__file__).resolve().parent / 'options' / 'build.py')
options = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(options)


class OptionsTests(unittest.TestCase):
    def test_written_file_should_match_the_option_table_and_families_when_called(self):
        self.assertEqual(options.OUT.read_text(encoding='utf-8'), options.render(),
                         'npc/custom/option_names.txt is stale: run python deploy/options/build.py')


if __name__ == '__main__':
    unittest.main()
