"""Run with: python -m unittest discover -s deploy -p "test_*.py"

Mistakes in npc/custom that load without an error and then do the wrong thing.
"""
import re
import unittest
from pathlib import Path

SCRIPTS = sorted((Path(__file__).resolve().parents[1] / 'npc/custom').glob('*.txt'))
# An array's element, or an argument, which can be one the caller passed.
ELEMENT = re.compile(r"[.$@#']*\w+\$?\[(?:[^\[\]]|\[[^\[\]]*\])*\]|getarg\([^()]*\)")


def arguments(text, start):
    """The arguments of the call whose opening parenthesis is just before start."""
    depth, out = 0, []
    for i in range(start, len(text)):
        if text[i] in '([{':
            depth += 1
        elif text[i] in ')]}' and depth:
            depth -= 1
        elif text[i] in '),' and not depth:
            out.append(text[start:i].strip())
            start = i + 1
            if text[i] == ')':
                return out


def scanned_elements(text):
    """The min() and max() calls given an array's element or an argument as it is: they read the array from
    there to its end."""
    return [arguments(text, call.end()) for call in re.finditer(r'(?<!\w)(?:min|max)\(', text)
            if any(ELEMENT.fullmatch(argument) for argument in arguments(text, call.end()))]


def late_arrays(text):
    """Arrays that only the source of some duplicates fills (strnpcinfo(2) == ""), read elsewhere in the same OnInit: a
    duplicate's OnInit can run before the source's."""
    found = []
    for init in re.findall(r'^OnInit:\n(.*?)^\}', text, re.M | re.S):
        for only in re.findall(r'^\tif \(strnpcinfo\(2\) == ""\) \{\n(.*?)^\t\}\n', init, re.M | re.S):
            rest = init.replace(only, '')
            found += [name for name in re.findall(r'setarray ([.$@]+\w+\$?)', only) if name in rest]
    return found


def lost_rewards(text):
    """The bosses given a mode of 0 while they can still be hurt, which takes their immunities and an MVP's reward
    too (F_BossHold)."""
    lines = text.split('\n')
    return [line.strip() for i, line in enumerate(lines) if 'UMOB_MODE, 0;' in line
            and not any('UMOB_DMGIMMUNE, 1;' in near for near in lines[max(i - 2, 0):i + 3])]


class ScriptTrapTests(unittest.TestCase):
    def test_scanned_elements_should_find_only_bare_elements_when_given_calls(self):
        self.assertEqual(scanned_elements('min(.@mob[UMOB_MAXHP], 5); max(1, .@a[.@i] + 1); min(.@n, f(.@a[2]));'
                                          'max(getarg(0), 0); max(getarg(0) + 0, 0)'),
                         [['.@mob[UMOB_MAXHP]', '5'], ['getarg(0)', '0']])

    def test_scripts_should_not_give_min_or_max_an_element_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(scanned_elements(path.read_text(encoding='utf-8')), [], path.name)

    def test_lost_rewards_should_find_only_what_can_be_hurt_when_given_scripts(self):
        hold = '\tsetunitdata .Boss, UMOB_MODE, 0;\n'
        self.assertEqual(lost_rewards(hold + '\tsetunitdata .Boss, UMOB_DAMAGETAKEN, 200;\n'), [hold.strip()])
        self.assertEqual(lost_rewards('\tsetunitdata .Boss, UMOB_DMGIMMUNE, 1;\n' + hold), [])

    def test_scripts_should_not_take_an_mvps_reward_when_it_stands_still(self):
        for path in SCRIPTS:
            self.assertEqual(lost_rewards(path.read_text(encoding='utf-8')), [], path.name)

    def test_late_arrays_should_find_what_a_duplicate_reads_when_only_the_source_fills_it(self):
        start = 'OnInit:\n\tif (strnpcinfo(2) == "") {\n\t\tsetarray $@A, 1;\n\t\tend;\n\t}\n'
        self.assertEqual(late_arrays(start + '\t.@k = inarray($@A, 1);\n\tend;\n}\n'), ['$@A'])
        self.assertEqual(late_arrays(start.replace(':\n', ':\n\t.@k = inarray($@A, 1);\n', 1) + '\tend;\n}\n'), ['$@A'])
        self.assertEqual(late_arrays(start + '\tend;\n}\n'), [])

    def test_duplicates_should_not_read_the_sources_arrays_on_init_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(late_arrays(path.read_text(encoding='utf-8')), [], path.name)


if __name__ == '__main__':
    unittest.main()
