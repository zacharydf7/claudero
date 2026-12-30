"""Run with: python -m unittest discover -s deploy -p "test_*.py"

The client's menu window doesn't grow or wrap: an option wider than WINDOW is cut off. These tests estimate how wide each
option of a select(), prompt() or menu gets, with typical text for what a script fills in.
"""
import re
import unittest

from test_menus import ASSIGNMENT, ROOT, STRING, blank, menu_arguments, statements

# Arial's letter widths from the space to the tilde, in 2048ths of the font's size.
LETTERS = [569, 569, 727, 1139, 1139, 1821, 1366, 391, 682, 682, 797, 1196, 569, 682, 569, 569, 1139, 1139, 1139, 1139,
           1139, 1139, 1139, 1139, 1139, 1139, 569, 569, 1196, 1196, 1196, 1139, 2079, 1366, 1366, 1479, 1479, 1366,
           1251, 1593, 1479, 569, 1024, 1366, 1139, 1706, 1479, 1593, 1366, 1593, 1479, 1366, 1251, 1479, 1366, 1933,
           1366, 1366, 1251, 569, 569, 569, 961, 1139, 682, 1139, 1139, 1024, 1139, 1139, 569, 1139, 1139, 455, 455,
           1024, 455, 1706, 1139, 1139, 1139, 1139, 682, 1024, 569, 1139, 1024, 1479, 1024, 1024, 1024, 684, 532, 684,
           1196]
# From a player's screenshot: "Plant Berserk Potion in every bed you haven't u" was all that fit.
SHOWN = "Plant Berserk Potion in every bed you haven't u"
NAME = 'Berserk Potion'    # what stands in for a name a script fills in, and for a number
NUMBER = '24'
MOST = 200    # texts kept for one expression
TOKEN = re.compile(r'\s*("(?:[^"\\]|\\.)*"|[.@$\'#]*[A-Za-z_]\w*\$?|\d\w*|<<|>>|&&|\|\||[=!<>]=|.)', re.S)


def width(text):
    """The text's width in the font's sizes, without its color codes."""
    text = re.sub(r'\^[0-9A-Fa-f]{6}', '', text)
    return sum(LETTERS[ord(c) - 32] if ' ' <= c <= '~' else 1139 for c in text) / 2048


WINDOW = width(SHOWN)


class Expression:
    """The texts a script expression can be: every side of each ?:, with a variable's longest known text."""

    def __init__(self, source, known):
        self.tokens, self.i, self.known = TOKEN.findall(source), 0, known

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else ''

    def choice(self):
        texts = self.sum()
        if self.peek() != '?':
            return texts
        self.i += 1
        first = self.choice()
        self.i += self.peek() == ':'
        return first + self.choice()

    def sum(self):
        texts = self.term()
        while self.peek() and self.peek() not in '?:,)]':
            operator, self.i = self.peek(), self.i + 1
            more = self.term()
            if operator == '+':
                # Two numbers are added up, not joined.
                texts = sorted({a if a.isdigit() and b.isdigit() else a + b for a in texts for b in more},
                               key=width)[-MOST:]
        return texts

    def term(self):
        token, self.i = self.peek(), self.i + 1
        if token.startswith('"'):
            return [token[1:-1].replace('\\"', '"')]
        if token == '(':
            texts = self.choice()
            self.skip()
            return texts
        if token in ('-', '!', '~'):
            return self.term()
        if token[:1].isdigit():
            return [token]
        text = self.known.get(token, NAME if token.endswith('$') else NUMBER)
        while self.peek() in ('(', '['):
            if token == 'callfunc':
                text = self.known.get(self.tokens[self.i + 1].strip('"'), NUMBER)
            start, self.i = self.i, self.i + 1
            self.skip()
            if token != 'callfunc' and self.tokens[start] == '(' and (
                    re.search(r'name|str$', token) or any(t.endswith('$') for t in self.tokens[start:self.i])):
                text = NAME
        return [text]

    def skip(self):
        """Goes on past the bracket that closes the one just read."""
        depth = 1
        while self.i < len(self.tokens) and depth:
            depth += {'(': 1, '[': 1, ')': -1, ']': -1}.get(self.tokens[self.i], 0)
            self.i += 1

    def all(self):
        texts = []
        while self.i < len(self.tokens):
            texts += self.choice()
            self.i += 1
        return texts


def assigned(statement):
    """The string variable a statement sets and the expression it's set to, or nothing."""
    match = ASSIGNMENT.search(blank(statement))
    return (match[1] or match[2], statement[match.end():]) if match else None


def longest_texts(parts, known):
    """Each string variable's widest text, and which of them hold more than one option, given what's known so far."""
    texts, several = {}, set()
    for statement in parts:
        if set_to := assigned(statement):
            found = Expression(set_to[1], known).all() or ['']
            texts[set_to[0]] = max([*found, texts.get(set_to[0], '')], key=width)
            if any(':' in each for each in found):
                several.add(set_to[0])
    return texts, several


def scripts_of(text):
    """The statements of each script in a file."""
    return [statements(script) for script in re.split(r'\n(?=[^\n/]*\tscript\t)', text)]


def shared_texts(texts):
    """The widest text of what all the files share: their server-wide $variables, and the functions that return one."""
    scripts = [parts for text in texts for parts in scripts_of(text)]
    known, _ = longest_texts([statement for parts in scripts for statement in parts], {})
    shared = {name: text for name, text in known.items() if name.startswith('$')}
    for parts in scripts:
        name = re.search(r'(?:^|\n)function\tscript\t(\w+)', parts[0])
        for statement in parts if name else ():
            given = re.search(r'\breturn\b(?=.*[$"])', blank(statement), re.S)
            if given:
                known, _ = longest_texts(parts, shared)
                found = Expression(statement[given.end():], shared | known).all()
                shared[name[1]] = max([*found, shared.get(name[1], '')], key=width)
    return shared


def wide_options(text, everywhere=()):
    """The options of a file's menus that are too wide for the window, given what all the files share."""
    # A .@variable belongs to its own script, and the others to the file.
    scripts = scripts_of(text)
    shared, _ = longest_texts([statement for parts in scripts for statement in parts], {})
    shared = dict(everywhere) | {name: known for name, known in shared.items() if not name.startswith(('.@', '$'))}
    found = []
    for parts in scripts:
        known, _ = longest_texts(parts, shared)
        known, several = longest_texts(parts, shared | known)    # again, now that what they're made of is known
        building = {name for statement in parts for arguments in menu_arguments(statement)
                    for name in re.findall(r"[.@$']*\w+\$", STRING.sub('', arguments))}
        # A menu that's put together piece by piece is measured where each piece is added.
        listed = {name for statement in parts if menu_arguments(statement)
                  for name in re.findall(r"(?:implode\(|\"F_PickLine\",\s*)([.@$']*\w+\$)", statement)}
        pieces = building & several | listed
        known = shared | known | dict.fromkeys(pieces, '')
        for statement in parts:
            sources = menu_arguments(statement)
            if (set_to := assigned(statement)) and set_to[0] in pieces:
                sources.append(set_to[1])
            for source in sources:
                for texts in Expression(source, known).all():
                    found += [option for option in texts.split(':') if width(option) > WINDOW]
    return list(dict.fromkeys(found))


class MenuWidthTests(unittest.TestCase):
    def test_wide_options_should_find_the_cut_off_option_when_given_the_reported_menu(self):
        script = 'select("Plant " + .@last$ + ":Plant " + .@last$ + " in every bed you haven\'t used:Leave it");'
        self.assertEqual(wide_options(script), [f"Plant {NAME} in every bed you haven't used"])

    def test_wide_options_should_measure_what_a_variable_and_a_function_hold_when_given_a_menu_built_from_them(self):
        shared = shared_texts(['function\tscript\tF_State\t{\n\treturn .@a ? "ready" : "away for a long while yet";\n}'])
        script = ('.@who$ = "The Keeper of the Lighthouse";\n.@menu$ += .@who$ + ", " + callfunc("F_State", 1) + ":";\n'
                  '.@menu$ += "Nobody:";\nselect(.@menu$ + "Leave");')
        self.assertEqual(wide_options(script, shared), ['The Keeper of the Lighthouse, away for a long while yet'])

    def test_shared_texts_should_know_what_a_function_returns_when_given_a_server_wide_list(self):
        shared = shared_texts(['OnInit:\n\tsetarray $@Kinds$[1], "odd", "crowded";\n',
                               'function\tscript\tF_Kind\t{\n\treturn ", " + $@Kinds$[.@k];\n}'])
        self.assertEqual(shared['F_Kind'], ', crowded')

    def test_wide_options_should_measure_each_entry_when_given_a_menu_joined_from_a_list(self):
        script = '.@menu$[.@i] = "Hearth loaf (+100% HP and SP recovery, even while walking)";\nselect(implode(.@menu$, ":"));'
        self.assertEqual(wide_options(script), ['Hearth loaf (+100% HP and SP recovery, even while walking)'])

    def test_wide_options_should_measure_each_line_when_given_lines_for_the_menu_helper(self):
        script = ('.@list$[.@i] = "Hearth loaf (+100% HP and SP recovery, even while walking)";\n'
                  '.@pick = callfunc("F_PickLine", .@list$, .@n);')
        self.assertEqual(wide_options(script), ['Hearth loaf (+100% HP and SP recovery, even while walking)'])

    def test_menus_should_fit_their_window_when_given_every_script(self):
        scripts = {path: path.read_text(encoding='utf-8', errors='replace')
                   for path in sorted((ROOT / 'npc/custom').rglob('*.txt'))}
        shared = shared_texts(scripts.values())
        shared['F_RiftTags'] = ', MVP'    # test_rifts.py measures each rift map with its own theme and MVP
        for path, text in scripts.items():
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                self.assertEqual(wide_options(text, shared), [],
                                 'the client cuts these options off: shorten them')


if __name__ == '__main__':
    unittest.main()
