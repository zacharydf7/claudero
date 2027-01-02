"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STRING = re.compile(r'"(?:[^"\\]|\\.)*"')
# A colon and a space read as prose ("Tier 3: ...", "Charms: keep all"), but select(), prompt() and menu split their
# options on every colon, so the option turns into two and every choice after it is off by one. Official scripts
# often start an option with "~ " (" ~ Falcon: ~ Warg"), so ": ~ " is a real separator followed by that prefix, and
# is allowed.
PROSE_COLON = re.compile(r': (?!~)')
# An assignment to a string variable anywhere in a statement, also after the header of a for, if or else without
# braces: "<var> =", "<var> +=", or set and setarray's "<var>,".
ASSIGNMENT = re.compile(r"(?:^|[\s)])(?:(?:set|setarray)\s+([.@$']*\w+\$)\s*(?:\[[^\]]*\])?\s*,"
                        r"|([.@$']*\w+\$)\s*(?:\[[^\]]*\])?\s*\+?=(?!=))")


def statements(text):
    """The script's statements, split at ; { and } outside strings, with comments taken out."""
    text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S)
    parts, current, i = [], [], 0
    while i < len(text):
        if text[i] == '"':
            end = STRING.match(text, i).end()
            current.append(text[i:end])
            i = end
        elif text.startswith('//', i):
            i = text.find('\n', i)
            i = len(text) if i < 0 else i
        elif text[i] in ';{}':
            parts.append(''.join(current))
            current, i = [], i + 1
        else:
            current.append(text[i])
            i += 1
    parts.append(''.join(current))
    return parts


def blank(statement):
    """The statement with each string's text replaced by spaces, so words in dialog aren't taken for code."""
    return STRING.sub(lambda match: '"' + ' ' * (len(match.group(0)) - 2) + '"', statement)


def menu_arguments(statement):
    """The text inside each select( or prompt( call of a statement, or the rest of a menu command. F_PickLine
    (collections.txt) shows the lines it's given as a menu, so its arguments count too."""
    found = []
    for match in [*re.finditer(r'\b(?:select|prompt)\s*\(', blank(statement)),
                  *re.finditer(r'\bcallfunc\s*\(\s*"F_PickLine",', statement)]:
        depth, j = 1, match.end()
        while j < len(statement) and depth:
            if statement[j] == '"':
                j = STRING.match(statement, j).end()
                continue
            depth += {'(': 1, ')': -1}.get(statement[j], 0)
            j += 1
        found.append(statement[match.end():j])
    menu = re.search(r"(?<![\w.@$'])menu\s", blank(statement))
    if menu:
        found.append(statement[menu.end():])
    return found


def colon_options(text):
    """Strings with a prose colon in a menu, or in a variable a menu is built from, however many steps away."""
    parts = statements(text)
    variables = set()
    for statement in parts:
        for arguments in menu_arguments(statement):
            variables.update(re.findall(r"[.@$']*\w+\$", STRING.sub('', arguments)))
    targets = [{a or b for a, b in ASSIGNMENT.findall(blank(statement))} for statement in parts]
    grown = True
    while grown:
        before = len(variables)
        for statement, assigned in zip(parts, targets):
            if assigned & variables:
                variables.update(re.findall(r"[.@$']*\w+\$", STRING.sub('', statement)))
        grown = len(variables) > before
    found = []
    for statement, assigned in zip(parts, targets):
        if menu_arguments(statement) or assigned & variables:
            found += [s for s in STRING.findall(statement) if PROSE_COLON.search(s)]
    return found


class MenuTests(unittest.TestCase):
    def test_colon_options_should_find_a_prose_colon_when_given_a_menu_variable(self):
        script = '.@menu$ += "Tier " + .@t + ": " + .@name$ + ":";\n.@q = select(.@menu$ + "Done");'
        self.assertEqual(colon_options(script), ['": "'])

    def test_colon_options_should_find_a_prose_colon_when_given_bodies_without_braces(self):
        script = ('for (.@i = 0; .@i < 2; .@i++)\n\t.@menu$ += "a: b:";\nif (.@x)\n\t.@menu$ += "c: d:";\n'
                  'else\n\t.@menu$ += "e: f:";\n.@q = select(.@menu$);\nif (.@y) menu "g: h",L_G;')
        self.assertEqual(colon_options(script), ['"a: b:"', '"c: d:"', '"e: f:"', '"g: h"'])

    def test_colon_options_should_find_a_prose_colon_when_given_an_array_a_menu_is_built_from(self):
        script = 'setarray .@does$, "x: y", "z";\n.@menu$ += .@does$[0] + ":";\n.@q = select(.@menu$);'
        self.assertEqual(colon_options(script), ['"x: y"'])

    def test_colon_options_should_find_a_prose_colon_when_given_lines_for_the_menu_helper(self):
        script = '.@list$[.@i] = .@name$ + " rank: " + .@rank;\n.@pick = callfunc("F_PickLine", .@list$, .@n);'
        self.assertEqual(colon_options(script), ['" rank: "'])

    def test_colon_options_should_find_nothing_when_given_separators_and_messages(self):
        script = ('mes "Note: this is fine.";\n.@q = select("Yes:No: ~ ^777777Cancel^000000");\n'
                  'if (select("A:B") == 1) { mes "Pick one: A or B."; }\nmes "Back to the menu then pick: A or B.";')
        self.assertEqual(colon_options(script), [])

    def test_menus_should_have_no_prose_colon_when_called(self):
        for path in sorted((ROOT / 'npc/custom').rglob('*.txt')):
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                self.assertEqual(colon_options(path.read_text(encoding='utf-8', errors='replace')), [],
                                 'select(), prompt() and menu split options on every colon; write " - " instead '
                                 'of ": " in option text')

    def test_item_names_should_have_no_colon_when_a_menu_can_list_them(self):
        text = (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        self.assertEqual(re.findall(r'^    Name: (.*:.*)$', text, re.M), [])


if __name__ == '__main__':
    unittest.main()
