"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class KillHookTests(unittest.TestCase):
    """The kill hook (npc/custom/killhook.txt) calls each of its hooks by name, so a misspelled or missing one only
    shows up as a script error on a kill, after the server has loaded cleanly."""

    def test_hooks_should_be_defined_functions_when_given_the_kill_hook(self):
        scripts = ROOT / 'npc/custom'
        hooks = re.findall(r'"(\w+)"', re.search(r'setarray \.Hooks\$, ([^;]+);',
                                                 (scripts / 'killhook.txt').read_text(encoding='utf-8'))[1])
        defined = {name for path in scripts.glob('*.txt')
                   for name in re.findall(r'(?m)^function\tscript\t(\w+)\t', path.read_text(encoding='utf-8'))}

        self.assertTrue(hooks)
        self.assertEqual([hook for hook in hooks if hook not in defined], [])


if __name__ == '__main__':
    unittest.main()
