"""Run with: python -m unittest discover -s deploy -p "test_*.py"

Mistakes in npc/custom that load without an error and then do the wrong thing.
"""
import re
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = sorted((ROOT / 'npc/custom').glob('*.txt'))
# An array's element, or an argument, which can be one the caller passed.
ELEMENT = re.compile(r"[.$@#']*\w+\$?\[(?:[^\[\]]|\[[^\[\]]*\])*\]|getarg\([^()]*\)")
# A ?: that asks whether a variable is more than 0: the variable, and both sides.
CHOICE = re.compile(r"(?<![=!<>]= )(?<![<>] )(?<![$@.'\w])([$@.'\w]+) (?:> 0 )?\?([^;{}]*:[^;{}]*)")
# The character variables that count a quest's finished steps where a mistake costs something else (MAPS.md), and the
# writes of theirs that a check just before them keeps from lowering the count.
KEPT_STEPS = dict.fromkeys(('A1Charges', 'A1Walked', 'A2Breath', 'A2Every', 'A2Gorgons', 'A2Lamps', 'A2Passed',
                            'A2Water', 'A3Four', 'A3Pilot', 'A3Rung', 'A4Pyres', 'A5Runes'), ())
KEPT_STEPS |= {'A2QuietWalk': ['A2QuietWalk = 1'], 'A3EggMarks': ['A3EggMarks = .@mark + 1'],
               'RiftMind': ['RiftMind = 0']}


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


def loose_bits(text):
    """The bit tests next to a == or != without brackets of their own: the comparison is worked out first, so
    .Bits & 3 == 3 is .Bits & 1."""
    code = re.sub(r'"(?:[^"\\\n]|\\.)*"|//.*', '""', text)
    inner, parts = re.compile(r'\([^()\[\]]*\)|\[[^()\[\]]*\]'), []
    while found := inner.findall(code):
        parts += found
        code = inner.sub('x', code)
    return [part.strip() for piece in [*parts, code] for part in re.split(r'&&|\|\||[?:,;{}()\[\]]|(?<![=!<>])=(?!=)', piece)
            if re.search(r'[=!]=', part) and re.search(r'[&|^]', part)]


def lost_rewards(text):
    """The bosses given a mode of 0 while they can still be hurt, which takes their immunities and an MVP's reward
    too (F_BossHold)."""
    lines = text.split('\n')
    return [line.strip() for i, line in enumerate(lines) if 'UMOB_MODE, 0;' in line
            and not any('UMOB_DMGIMMUNE, 1;' in near for near in lines[max(i - 2, 0):i + 3])]


def lost_zeros(text):
    """Loop variables that start at 0 and are added at an array's getarraysize: 0 doesn't count towards its size, so
    the next one overwrites it."""
    lines = text.split('\n')
    found = []
    for i, line in enumerate(lines):
        added = re.search(r'(\S+)\[getarraysize\(\1\)\] = ([.$@#\']*\w+);', line)
        if not added:
            continue
        for near in reversed(lines[max(i - 12, 0):i]):
            loop = re.search(rf'for \({re.escape(added[2])} = (\S+);', near)
            if loop:
                found += [line.strip()] if loop[1] == '0' else []
                break
    return found


def empty_arrays(text):
    """The NPC arrays read by an index that nothing in the script fills: they read as 0 or "" without an error. A name
    used without an index is handed to something that can fill it, unless that only counts or searches it."""
    code = re.sub(r'//[^\n]*|(?:getarraysize|inarray)\(\.\w+\$?', '', text)
    filled = re.findall(r"(?<![\w.@$#'])(\.[A-Za-z]\w*\$?)(?![\w$\[])", code)
    filled += re.findall(r"(\.[A-Za-z]\w*\$?)\[(?:[^\[\]]|\[[^\[\]]*\])*\](?:\+\+|--|\s*(?:[-+*/%|&^]|<<|>>)?=(?!=))", code)
    filled += re.findall(r'(?:set(?:array)? |getvariableofnpc\()(\.\w+\$?)\[', code)
    filled += [name for call in re.findall(r'getmapxy([^;]+)', code) for name in re.findall(r'(\.\w+)\[', call)]
    return sorted(set(re.findall(r"(?<![\w.@$#'])(\.[A-Za-z]\w*\$?)\[", code)) - set(filled))


def early_calls(text):
    """The functions called by their bare name, which only works once they're defined, before their definition further
    down: the function or NPC with the call doesn't load. callfunc("<name>") works anywhere."""
    found = []
    for made in re.finditer(r'^function\tscript\t(\w+)\t', text, re.M):
        code = re.sub(r'"(?:[^"\\\n]|\\.)*"|//.*', '', text[:made.start()])
        if re.search(r'(?<![\w"])%s\(' % made[1], code):
            found.append(made[1])
    return found


def early_copies(texts):
    """The NPCs that a script copies before they're loaded, which leaves the copies out. <texts> are the scripts in the
    order they load in."""
    line = re.compile(r'^[^/\s][^\t\n]*\t(?:script(?:\(\w+\))?|\w*shop|duplicate\(([^)\n]+)\))\t([^\t\n]+)\t', re.M)
    ours = {made[2].split('::')[-1] for text in texts for made in line.finditer(text)}
    loaded, found = set(), []
    for text in texts:
        for made in line.finditer(text):
            if made[1] in ours - loaded:
                found.append(made[1])
            loaded.add(made[2].split('::')[-1])
    return found


def guarded_indexes(text):
    """The indexes in a ?: that seems to keep them from going below 0, because something is taken off them, they're what
    inarray finds, or the choice asks whether they're below 0: both sides are always worked out, and an index below 0
    ends the script."""
    code = re.sub(r'"(?:[^"\\\n]|\\.)*"|//.*', '""', text)
    found = [index[1] for choice in re.finditer(r'\?[^;{}]*:[^;{}]*', code)
             for index in re.finditer(r'[$@.\'\w]\[([^\[\]]* - \d[^\[\]]*|inarray\([^\[\]]*\))\]', choice[0])]
    return found + [asked[1] for asked in re.finditer(r'([$@.\'\w]+) (?:<|>=) 0 \?([^;{}]*:[^;{}]*)', code)
                    if f'[{asked[1]}]' in asked[2]]


def guarded_rolls(text):
    """The variables a ?: asks about and also rolls up to: both sides are always worked out, and rand(0) ends the
    script."""
    code = re.sub(r'"(?:[^"\\\n]|\\.)*"|//.*', '""', text)
    return [asked[1] for asked in CHOICE.finditer(code) if f'rand({asked[1]})' in asked[2]]


def guarded_divisions(text):
    """The variables a ?: asks about and also divides by: both sides are always worked out, and a division by 0 ends the
    script."""
    code = re.sub(r'"(?:[^"\\\n]|\\.)*"|//.*', '""', text)
    return [asked[1] for asked in CHOICE.finditer(code)
            if not asked[1].isdigit() and re.search(rf'[/%] {re.escape(asked[1])}(?![\w\[])', asked[2])]


def unguarded_indexes(text):
    """The indexes in a condition that also asks whether they're below 0, or take 1 off what it asks is above 0: || and
    && always look at both sides, and an index below 0 ends the script."""
    code = re.sub(r'"(?:[^"\\\n]|\\.)*"|//.*', '""', text)
    conditions = [', '.join(arguments(code, asked.end())) for asked in re.finditer(r'\b(?:if|while) \(', code)]
    return [asked[1] for condition in conditions
            for asked in re.finditer(r"([$@.'\w]+) (?:< 0|== -1|>= 0|> -1|!= -1) (?:\|\||&&)", condition)
            if f'[{asked[1]}]' in condition] + [
            index[1] for condition in conditions for index in re.finditer(r"\[([$@.'\w]+) - \d+\]", condition)
            if re.search(rf"(?<![$@.'\w]){re.escape(index[1])} (?:> 0 )?&&|!{re.escape(index[1])} \|\|", condition)]


def busy_checks(text):
    """The subroutines called on the right of && or || that do something, or take 1 off a variable for an index without
    asking about it: both sides always run."""
    called = re.findall(r'(?:&&|\|\|)\s+!?callsub\((\w+)', re.sub(r'"(?:[^"\\\n]|\\.)*"|//.*', '""', text))
    return [name for name in called for body in re.findall(rf'^{name}:\n(.*?)(?=^\w+:|\Z)', text, re.M | re.S)
            if re.search(r'^\t+(?:areamonster|callfunc|callsub|monster|movenpc|setd|setunitdata|unit\w+) ', body, re.M)
            or any(not re.search(rf'if \({re.escape(index)}\b', body)
                   for index in re.findall(r"\[([$@.'\w]+) - \d+\]", body))]


def stale_bonuses(text):
    """The bonus scripts that read a variable and replace themselves (flag 1024) without a recalculatestat right after
    them. The same text again only moves the timer, so the variable's new value wouldn't count."""
    found = []
    for match in re.finditer(r'bonus_script ((?:"(?:[^"\\]|\\.)*"|[^";])*);(?=((?:[^\n]*\n){4}))', text):
        script = ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', match[1]))
        if (re.search(r'(?<!\.)@\w', script) and re.search(r'\|\s*1024', match[1])
                and 'recalculatestat;' not in match[2]):
            found.append(script)
    return found


def lost_labels(texts):
    """The "NPC::OnLabel" strings whose NPC is in the texts without that label, so they only log an error."""
    labels, named = {}, []
    for text in texts:
        for name, body in re.findall(r'^\S+\tscript\t([^\t]+)\t[^{\n]*\{(.*?)(?=^\S+\t|\Z)', text, re.S | re.M):
            labels[name.split('::')[-1]] = set(re.findall(r'^\s*(On\w+):', body, re.M))
        named += re.findall(r'(?<!\+ )"([^":]+)::(On\w+)"(?! \+)', re.sub(r'//.*', '', text))
    for name, source in [pair for text in texts for pair in
                         re.findall(r'^\S+\tduplicate\(([^)]+)\)\t([^\t]+)', text, re.M)]:
        labels[source.split('::')[-1]] = labels.get(name, set())
    return sorted({f'{name}::{label}' for name, label in named if label not in labels.get(name, {label})})


def stuck_dialogs(text):
    """The scripts that show a dialog, let go of the player with detachrid and end, without a close2 on the way: nothing
    closes the window, and the player can't do anything else. A block that ends the script leaves what follows as it
    was."""
    found = []
    for name, body in re.findall(r'^\S+\tscript\t([^\t]+)\t[^{\n]*\{(.*?)^\}', text, re.S | re.M):
        shown, detached, blocks, last = False, False, [], ''
        for word in re.findall(r'"(?:[^"\\\n]|\\.)*"|//.*|[{}]|^On\w+:|return\b[^;]*|\w+', body, re.M):
            if word.startswith('//'):
                continue
            if word == '{':
                blocks.append((shown, detached))
            elif word == '}':
                before = blocks.pop()
                if last in ('end', 'close') or last.startswith('return'):
                    shown, detached = before
            elif word.endswith(':'):
                shown = detached = False
            elif word in ('mes', 'select', 'close2'):
                shown, detached = word != 'close2', False
            elif word == 'detachrid':
                detached = shown
            elif word == 'end' and detached:
                found.append(name)
            last = word
    return found


def falls_through(text):
    """The subroutines that are called right before a case and can return, which runs on into that case."""
    found = []
    for block in re.split(r'^\}', text, flags=re.M):
        for name in re.findall(r'^\t+callsub (S_\w+)[^;]*;\n(?=\t+(?:case .+|default):\n)', block, re.M):
            body = re.search(r'^%s:\n.*?^\t(?:close|end|return\b[^;]*);' % name, block, re.S | re.M)[0]
            found += [name] if re.search(r'\breturn\b', body) else []
    return found


def stepped_reads(text):
    """The lines that raise or lower a variable with ++ or -- and read it as well. A variable is only read once the
    operator around it is worked out, and by then it has changed: .Left && !--.Left is never true."""
    found = []
    for line in text.split('\n'):
        code = re.sub(r'"(?:[^"\\]|\\.)*"|//.*|\bfor ?\(.*', '""', line)
        for step in re.finditer(r"(?:\+\+|--)([.$@#']*[A-Za-z]\w*)|([.$@#']*[A-Za-z]\w*)(?:\+\+|--)", code):
            rest = code[:step.start()] + ';' + code[step.end():]
            if re.search(rf"(?<![\w.$@#']){re.escape(step[1] or step[2])}(?!\w)", rest):
                found.append(line.strip())
    return found


def unit_fields(text):
    """The names getmonsterinfo(), getunitdata and setunitdata are given. One the server doesn't have reads as 0."""
    return set(re.findall(r'(?:getmonsterinfo\([^,;]*, |\[|setunitdata[ (][^,;]*, )(U?MOB_\w+)', text))


def lasting_statuses():
    """The statuses sc_end refuses to end."""
    statuses = (ROOT / 'db/re/status.yml').read_text(encoding='utf-8').split('\n  - Status: ')[1:]
    return {'SC_' + status.split('\n')[0].upper() for status in statuses
            if 'NoClearbuff: true' in status and 'NoForcedEnd: true' in status}


def endless_statuses(text):
    """The statuses started without an end on the attached player: a sixth argument would be somebody else."""
    return [name for name, rest in re.findall(r'sc_start (SC_\w+), INFINITE_TICK([^;]*);', text)
            if rest.count(',') < 4]


def killed_by_others(text):
    """The functions that ask what the attached player killed after attaching somebody else, which is whatever that one
    killed last. .@me is the killer."""
    code = re.sub(r'//[^\n]*', '', text)
    return [name for name, body in re.findall(r'^function\tscript\t(\w+)\t[^{]*\{\n(.*?)^\}', code, re.M | re.S)
            if re.search(r'\battachrid\b(?![ (]\.@me\b)(?:(?!\breturn;|\bend;|\battachrid[ (]\.@me\b).)*?'
                         r'\bkilled[gr]id\b', body, re.S)]


def parked_effects(text):
    """The NPCs an effect is shown on that stand at 1, 1 and never move: nobody sees it there. A function that's given
    their name moves them."""
    text = re.sub(r'getnpcid\([^)]*\)', '', text)
    parked = set(re.findall(r'^\w+,1,1,\d\t(?:script|duplicate\([^)]*\))\t([^\t#]*#[a-z]+)\d*\t', text, re.M))
    shown = re.findall(r'specialeffect \w+, AREA, "([^"#]*#[a-z]+)\d*"', text)
    return sorted({name for name in shown if name in parked
                   and not re.search(rf'(?:movenpc|callfunc)\b[^;]*"{re.escape(name)}', text)})


def lost_steps(text, counter):
    """The writes that can lower a quest's counter: all but adding 1, setting bits, and 0 next to its setquest."""
    code = re.sub(r'//[^\n]*', '', text)
    code = re.sub(rf'setquest \d+;\n\s*{counter} = 0;|{counter} = 0;\n\s*setquest \d+;', '', code)
    writes = re.findall(rf"(?<![\w@$#'.])(?:--\s*{counter}\b|{counter}\s*(?:--|[-+*/%|&^]?=(?!=)[^;]*))", code)
    writes += re.findall(rf'\bset\w* ?\(?"?{counter}\b[^;]*', code)
    return [write for write in writes if not write.startswith(f'{counter} |=')]


def shared_arrays(texts):
    """The server-wide arrays that one of the texts fills with setarray, and another one that way or by index: they
    overwrite each other."""
    filled = [set(re.findall(r'setarray (\$@\w+\$?)', text)) for text in texts]
    written = [names | set(re.findall(r'^\s*(\$@\w+\$?)\[.*\] = ', text, re.M)) for names, text in zip(filled, texts)]
    return sorted(name for name in set().union(*filled) if sum(name in names for names in written) > 1)


def shared_bits(text):
    """The bits of an area's Legacy variable that two quests are paid for: whoever has finished one never gets the
    other's."""
    users = {}
    for i, (quest, variable, bit) in enumerate(re.findall(
            r'callfunc "(?:F_AreaLegacy"|F_SideDone", (\d+)), ("#\w+"), ([^,]+),', text)):
        users.setdefault((variable.strip('"'), bit), set()).add(quest or i)
    return [f'{variable} {bit}' for (variable, bit), quests in users.items() if len(quests) > 1]


def bare_items(text, names):
    """The items given to an item command by a name of theirs without quotes."""
    found = []
    for line in text.split('\n'):
        code = re.sub(r'//.*', '', re.sub(r'"(?:[^"\\]|\\.)*"', '""', line))
        if re.search(r'item|checkweight|F_(?:Have|Take)\b', code):
            found += [word for word in re.findall(r"(?<![\w.@$#'])[A-Za-z]\w*", code) if word in names]
    return found


class ScriptTrapTests(unittest.TestCase):
    def test_arrays_should_be_filled_by_one_script_when_given_every_server_wide_one(self):
        self.assertEqual(shared_arrays(['setarray $@A$[1], "x";', 'setarray $@A$, "y";', 'setarray $@B, 1;',
                                        '\t$@B[.@w] = .@x;', '\t$@C[0] = 1;', '\t$@C[1] = 1;']), ['$@A$', '$@B'])
        self.assertEqual(shared_arrays([path.read_text(encoding='utf-8') for path in SCRIPTS]), [])

    def test_scripts_should_not_name_a_constant_when_the_server_has_none_by_that_name(self):
        # A misspelled one is read as a variable: 0.
        exported = (ROOT / 'src/map/script_constants.hpp').read_text(encoding='utf-8')
        known = set(re.findall(r'\bexport_(?:deprecated_)?constant2?\("?(\w+)', exported))
        for path in SCRIPTS:
            code = re.sub(r'//.*', '', path.read_text(encoding='utf-8'))
            used = set(re.findall(r'(?<![\w"$@.#])(?:ET|EF|SC|SCSTART|QMARK|QTYPE)_\w+', code))
            self.assertEqual(used - known, set(), path.name)

    def test_bare_items_should_find_only_unquoted_names_when_given_item_commands(self):
        self.assertEqual(bare_items('\tif (countitem(Some_Item) + .Some_Item)\n\tgetitem "Some_Item", 1; // Some_Item\n'
                                    '\tdelitem Other_Item, 1;\n\tSome_Item = 1;', {'Some_Item', 'Other_Item'}),
                         ['Some_Item', 'Other_Item'])

    def test_scripts_should_quote_an_items_name_when_they_use_one(self):
        # A bare one is read as a variable: 0.
        names = {name for path in [*(ROOT / 'db/re').glob('item_db*.yml'), ROOT / 'db/import/item_db.yml']
                 for name in re.findall(r'^    AegisName: "?(\w+)', path.read_text(encoding='utf-8'), re.M)}
        self.assertIn('Strange_Embryo', names)
        for path in SCRIPTS:
            self.assertEqual(bare_items(path.read_text(encoding='utf-8'), names), [], path.name)

    def test_scripts_should_not_name_a_monsters_field_when_the_server_has_none_by_that_name(self):
        exported = (ROOT / 'src/map/script_constants.hpp').read_text(encoding='utf-8')
        known = set(re.findall(r'\bexport_(?:deprecated_)?constant2?\("?(U?MOB_\w+)', exported))
        self.assertEqual(unit_fields('getmonsterinfo(31005, MOB_NONE); .@mob[UMOB_HP];'), {'MOB_NONE', 'UMOB_HP'})
        for path in SCRIPTS:
            self.assertEqual(unit_fields(path.read_text(encoding='utf-8')) - known, set(), path.name)

    def test_scripts_should_read_a_monsters_place_with_getunitdata_when_they_need_it(self):
        """getmapxy doesn't know BL_MOB: it warns, and leaves the place unset."""
        for path in SCRIPTS:
            self.assertNotRegex(path.read_text(encoding='utf-8'), r'getmapxy.*BL_MOB', path.name)

    def test_scripts_should_not_sc_end_a_status_when_the_server_refuses_to_end_it(self):
        lasting = lasting_statuses()
        self.assertIn('SC_ALL_RIDING', lasting)
        for path in SCRIPTS:
            ended = re.findall(r'\bsc_end[ (]+(SC_\w+)', path.read_text(encoding='utf-8'))
            self.assertEqual(lasting & set(ended), set(), path.name)

    def test_a_maps_search_should_lift_the_loop_guard_when_the_map_is_full(self):
        script = (ROOT / 'npc/custom/haunted_woods.txt').read_text(encoding='utf-8')
        search = script.split('function\tscript\tF_MapMob\t{')[1].split('\n}')[0]
        self.assertLess(search.index('\tfreeloop(1);'), search.index('\tfor ('))

    def test_stuck_dialogs_should_find_only_those_nothing_closes_when_given_scripts(self):
        npc = '-\tscript\tSign\t-1,{\n\tif (.@a) {\n\t\tclose2;\n\t\tend;\t// too late:\n\t}\n%s\tdetachrid;\n\tend;\n}\n'
        self.assertEqual(stuck_dialogs(npc % '\tmes "Go?";\n\tselect("Yes");\n'), ['Sign'])
        self.assertEqual(stuck_dialogs(npc % '\tmes "Go?";\n\tclose2;\n'), [])
        self.assertEqual(stuck_dialogs(npc % '\tmes "Go?";\n\tclose;\n\nOnTouch:\n'), [])

    def test_scripts_should_close_a_dialog_when_they_let_go_of_the_player(self):
        self.assertEqual([name for path in SCRIPTS for name in stuck_dialogs(path.read_text(encoding='utf-8'))], [])

    def test_falls_through_should_find_only_what_can_return_when_given_calls_before_a_case(self):
        npc = '\tswitch (.@a) {\n\tcase 1:\n\t\tcallsub S_Ask;\n%s\tcase 2:\n\t\tclose;\n\t}\n\nS_Ask:\n%s}\n'
        may_return = '\tif (select("Yes:No") == 2) {\n\t\treturn;\n\t}\n\tclose;\n'
        self.assertEqual(falls_through(npc % ('', may_return)), ['S_Ask'])
        self.assertEqual(falls_through(npc % ('\t\tbreak;\n', may_return)), [])
        self.assertEqual(falls_through(npc % ('', '\tmes "No.";\n\tclose;\n')), [])

    def test_scripts_should_not_run_on_into_the_next_case_when_a_subroutine_returns(self):
        self.assertEqual([name for path in SCRIPTS for name in falls_through(path.read_text(encoding='utf-8'))], [])

    def test_stepped_reads_should_find_only_what_reads_a_variable_twice_when_given_lines(self):
        self.assertEqual(stepped_reads('if (.Left && !--.Left)\n\tif (.At && ++.Idle > 9)\nfor (.@i = 0; .@i < 3; .@i++)\n'
                                       '.@k[.@n++] = .@n;\nmes "" + .@n++; // .@n\n.@i++;'),
                         ['if (.Left && !--.Left)', '.@k[.@n++] = .@n;'])

    def test_scripts_should_not_read_a_variable_they_step_when_loaded(self):
        self.assertEqual([(path.name, line) for path in SCRIPTS
                          for line in stepped_reads(path.read_text(encoding='utf-8'))], [])

    def test_loose_bits_should_find_only_bare_bit_tests_when_given_comparisons(self):
        self.assertEqual(loose_bits('if (.@b & 33 << .@k == 33 << .@k)\n\tmes .@a && .@b & 3 != 3 ? "& ==" : "";'),
                         ['.@b & 33 << .@k == 33 << .@k', '.@b & 3 != 3'])
        self.assertEqual(loose_bits('if ((.@b & 3) == 3 || .@b & 4 && .@c == 1 || f(.@b & 1) == 2)\n\t.@b |= 4;'), [])

    def test_scripts_should_bracket_a_bit_test_when_they_compare_it(self):
        for path in SCRIPTS:
            self.assertEqual(loose_bits(path.read_text(encoding='utf-8')), [], path.name)

    def test_guarded_indexes_should_find_only_what_can_go_below_0_when_given_choices(self):
        self.assertEqual(guarded_indexes('mes .@n ? .Name$[.@n - 1] : "Nobody - 1";'), ['.@n - 1'])
        self.assertEqual(guarded_indexes('mes .@n < 7 ? .A$[.@n] : .B$[(.@n - 7) * 3];'), ['(.@n - 7) * 3'])
        self.assertEqual(guarded_indexes('.@a = .@n < 0 ? 0 : .A[.@n];\n.@b = .@n >= 0 ? .B[.@n] : 0;'), ['.@n', '.@n'])
        self.assertEqual(guarded_indexes('mes .@n ? .A$[inarray(.B, .@n)] : "";'), ['inarray(.B, .@n)'])
        self.assertEqual(guarded_indexes('return .@n < 0 ? 0 : .A[max(.@n, 0)];'), [])
        self.assertEqual(guarded_indexes('if (.@n)\n\tmes .Name$[.@n - 1];\nmes .@n ? .A$[.@n + 1] : "";'), [])

    def test_scripts_should_not_guard_an_index_with_a_choice_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(guarded_indexes(path.read_text(encoding='utf-8')), [], path.name)

    def test_guarded_rolls_should_find_only_what_can_be_0_when_given_choices(self):
        self.assertEqual(guarded_rolls('.@a = .@n ? .@b[rand(.@n)] : 1;'), ['.@n'])
        self.assertEqual(guarded_rolls('if (.@n)\n\t.@a = .@b[rand(.@n)];\n.@c = .@n ? rand(3) : 1;'), [])
        self.assertEqual(guarded_rolls(".@a = 'Ground == $@All ? rand($@All) : 'Ground;"), [])

    def test_scripts_should_not_guard_a_roll_with_a_choice_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(guarded_rolls(path.read_text(encoding='utf-8')), [], path.name)

    def test_guarded_divisions_should_find_only_what_can_be_0_when_given_choices(self):
        self.assertEqual(guarded_divisions('.@a += .@n ? .@b * 100 / .@n : 100;'), ['.@n'])
        self.assertEqual(guarded_divisions('if (.@n)\n\t.@a = .@b / .@n;\n.@c = .@n ? .@b / .@name : 1;'), [])
        self.assertEqual(guarded_divisions('.@a = .@b % 10 ? 1 : .@b / 10;'), [])

    def test_scripts_should_not_guard_a_division_with_a_choice_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(guarded_divisions(path.read_text(encoding='utf-8')), [], path.name)

    def test_unguarded_indexes_should_find_only_what_can_go_below_0_when_given_conditions(self):
        self.assertEqual(unguarded_indexes('if (.@m < 0 || !$@T[.@m] || .@n)\n\tend;'), ['.@m'])
        self.assertEqual(unguarded_indexes('if (.Up && .Gid[.Up - 1])\n\tend;\nif (!.@n || .A[.@n - 1])\n\tend;'),
                         ['.Up', '.@n'])
        self.assertEqual(unguarded_indexes('if (.@n > 1 && .A[.@n - 1])\n\tend;'), [])
        self.assertEqual(unguarded_indexes('if (.@m >= 0 && .@n)\n\t.A[.@m]++;\nif (.@m < 0)\n\tend;'), [])

    def test_scripts_should_not_guard_an_index_in_its_own_condition_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(unguarded_indexes(path.read_text(encoding='utf-8')), [], path.name)

    def test_busy_checks_should_find_only_what_acts_when_given_subroutines(self):
        subs = 'S_Call:\n\tmonster .Map$, 1, 1, "--ja--", 1002, 1;\n\treturn true;\n\nS_Look:\n\treturn .Up;\n'
        self.assertEqual(busy_checks('\tif (.@n < 3 && callsub(S_Call, 1))\n\t\tend;\n' + subs), ['S_Call'])
        self.assertEqual(busy_checks('\tif (.@n < 3 &&\n\t\t!callsub(S_Call, 1))\n\t\tend;\n' + subs), ['S_Call'])
        self.assertEqual(busy_checks('\tif (.@n < 3 && callsub(S_Look))\n\t\tend;\n' + subs), [])
        self.assertEqual(busy_checks('\tif (callsub(S_Call, 1) && .@n)\n\t\tend;\n' + subs), [])
        self.assertEqual(busy_checks('\tif (.Up && callsub(S_Spot))\n\t\tend;\nS_Spot:\n\tif (.UpWas)\n'
                                     '\t\treturn 1;\n\treturn .X[.Up - 1];\n'), ['S_Spot'])
        self.assertEqual(busy_checks('\tif (.Up && callsub(S_Spot))\n\t\tend;\nS_Spot:\n\tif (.Up)\n'
                                     '\t\treturn .X[.Up - 1];\n\treturn 0;\n'), [])

    def test_scripts_should_not_act_on_the_right_of_a_condition_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(busy_checks(path.read_text(encoding='utf-8')), [], path.name)

    def test_functions_should_have_names_of_their_own_when_every_script_is_loaded(self):
        names = [name for path in SCRIPTS
                 for name in re.findall(r'^function\tscript\t(\w+)\t', path.read_text(encoding='utf-8'), re.M)]
        self.assertGreater(len(names), 500)
        self.assertEqual(sorted({name for name in names if names.count(name) > 1}), [])

    def test_scripts_should_not_use_what_explode_returns_when_loaded(self):
        # It returns nothing, which reads as 0.
        for path in SCRIPTS:
            self.assertEqual(re.findall(r'(?:=|return) explode\(.*', path.read_text(encoding='utf-8')), [], path.name)

    def test_scanned_elements_should_find_only_bare_elements_when_given_calls(self):
        self.assertEqual(scanned_elements('min(.@mob[UMOB_MAXHP], 5); max(1, .@a[.@i] + 1); min(.@n, f(.@a[2]));'
                                          'max(getarg(0), 0); max(getarg(0) + 0, 0)'),
                         [['.@mob[UMOB_MAXHP]', '5'], ['getarg(0)', '0']])

    def test_scripts_should_not_give_min_or_max_an_element_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(scanned_elements(path.read_text(encoding='utf-8')), [], path.name)

    def test_early_calls_should_find_only_bare_calls_when_given_a_later_function(self):
        later = '\nfunction\tscript\tF_Late\t{\n\treturn;\n}\n'
        self.assertEqual(early_calls('\t.@n = F_Late(1);' + later), ['F_Late'])
        self.assertEqual(early_calls('\t.@n = callfunc("F_Late", 1);\t// F_Late(1)\n\tquestinfo 1, "F_Late()";' + later),
                         [])

    def test_scripts_should_not_call_a_function_by_name_before_it_is_defined_when_loaded(self):
        self.assertEqual({path.name: early_calls(path.read_text(encoding='utf-8')) for path in SCRIPTS
                          if early_calls(path.read_text(encoding='utf-8'))}, {})

    def test_early_copies_should_find_only_copies_of_later_npcs_when_given_scripts_in_order(self):
        mill = '-\tscript\tMill::Mill\t-1,{\n\tend;\n}\na,1,1,0\tduplicate(Mill)\tMill#1\t-1\n'
        shop = '-\tshop\tStall#1\t-1,501:-1\n'
        copies = ('a,2,2,0\tduplicate(Mill)\tMill#2\t-1\na,3,3,0\tduplicate(Stall#1)\tStall#2\t-1\n'
                  'b,1,1,0\tduplicate(Official)\tHis\t-1\n')
        self.assertEqual(early_copies([mill, shop, copies]), [])
        self.assertEqual(early_copies([copies, mill, shop]), ['Mill', 'Stall#1'])

    def test_scripts_should_not_copy_an_npc_before_it_is_loaded_when_the_server_starts(self):
        names = re.findall(r'^npc: (npc/custom/\S+\.txt)', (ROOT / 'npc/scripts_custom.conf').read_text(encoding='utf-8'), re.M)
        self.assertEqual(early_copies([(ROOT / name).read_text(encoding='utf-8') for name in names]), [])

    def test_lost_labels_should_find_only_missing_ones_when_given_an_npc_and_its_duplicate(self):
        npc = '-\tscript\tMill\t-1,{\nOnGrind:\n\tend;\n}\na,1,1,0\tduplicate(Mill)\tMill#2\t-1\n'
        uses = 'monster "a", 1, 1, "x", 1002, 1, "Mill::OnGrind"; donpcevent "Mill#2::OnGrind"; doevent "Mill::OnStop";'
        self.assertEqual(lost_labels([npc + uses]), ['Mill::OnStop'])

    def test_scripts_should_not_name_a_label_when_its_npc_has_none_by_that_name(self):
        self.assertEqual(lost_labels([path.read_text(encoding='utf-8') for path in SCRIPTS]), [])

    def test_scripts_should_start_their_timers_from_0_when_loaded(self):
        # startnpctimer goes on where the timer was stopped, and after its last OnTimer label that's nowhere.
        starts = re.compile(r'^[^/\n]*\bstartnpctimer\b', re.M)
        self.assertEqual([path.name for path in SCRIPTS if starts.search(path.read_text(encoding='utf-8'))], [])

    def test_scripts_should_call_a_function_when_they_attach_somebody_else(self):
        # doevent only queues its event for a player whose script is still running, and attachrid doesn't let it go.
        waits = re.compile(r'^[^/\n]*\battachrid\b[^\n]*\n(?:(?![^\n]*\b(?:attachrid|detachrid|end;))[^\n]*\n)*?'
                           r'\s*doevent\b', re.M)
        self.assertEqual([path.name for path in SCRIPTS if waits.search(path.read_text(encoding='utf-8'))], [])

    def test_lost_rewards_should_find_only_what_can_be_hurt_when_given_scripts(self):
        hold = '\tsetunitdata .Boss, UMOB_MODE, 0;\n'
        self.assertEqual(lost_rewards(hold + '\tsetunitdata .Boss, UMOB_DAMAGETAKEN, 200;\n'), [hold.strip()])
        self.assertEqual(lost_rewards('\tsetunitdata .Boss, UMOB_DMGIMMUNE, 1;\n' + hold), [])

    def test_lost_steps_should_find_only_what_lowers_a_counter_when_given_writes(self):
        for lost in ('A1Walked = 0', 'A1Walked--', '--A1Walked', 'A1Walked -= 2', 'A1Walked &= A1Walked - 1',
                     'A1Walked = max(0, .@now)', 'set A1Walked, 0', 'setd("A1Walked", 0)'):
            self.assertEqual(len(lost_steps(f'\t{lost};\n', 'A1Walked')), 1, lost)
        for kept in ('A1Walked++', 'A1Walked |= 1 << .@k', 'setquest 91116;\n\tA1Walked = 0',
                     'if (A1Walked == 4)\n\t\tend', '@A1Walked = 0', 'A1WalkedFar = 0'):
            self.assertEqual(lost_steps(f'\t{kept};\n', 'A1Walked'), [], kept)

    def test_quests_should_never_take_back_a_finished_step_when_a_mistake_is_made(self):
        text = '\n'.join(path.read_text(encoding='utf-8') for path in SCRIPTS)
        for counter, kept in KEPT_STEPS.items():
            self.assertRegex(text, rf"(?<![\w@$#'.]){counter}(?:\+\+| \|= | = )", counter)
            self.assertCountEqual(lost_steps(text, counter), kept, counter)
        # Let Them Scream and Quiet, Please count kills in the quest itself, which only starting it over takes back.
        self.assertNotIn('erasequest', (ROOT / 'npc/custom/spore_hollow.txt').read_text(encoding='utf-8'))

    def test_shared_bits_should_find_only_those_of_two_quests_when_given_calls(self):
        area, side = 'callfunc "F_AreaLegacy", "#A", {}, 300, "x";', 'callfunc "F_SideDone", {}, "#A", {}, 100, "x";'
        self.assertEqual(shared_bits(area.format(4) + side.format(7, 4)), ['#A 4'])
        self.assertEqual(shared_bits(area.format(1) * 2 + side.format(7, 2) + side.format(8, 2)), ['#A 1', '#A 2'])
        self.assertEqual(shared_bits(side.format(7, 4) * 2 + area.format(8)), [])    # one quest with two endings

    def test_quests_should_have_a_legacy_bit_of_their_own_when_every_script_is_loaded(self):
        text = '\n'.join(path.read_text(encoding='utf-8') for path in SCRIPTS)
        self.assertGreater(len(re.findall('"F_AreaLegacy"|"F_SideDone"', text)), 150)
        self.assertEqual(shared_bits(text), [])

    def test_quests_should_be_done_before_their_gear_is_given_when_the_bag_is_nearly_full(self):
        # F_SideDone ends the dialog when there's no room, so gear given before it could be had again and again.
        early = re.compile(r'"F_GetUnique"[^\n]*\n\s*callfunc[ (]+"F_SideDone"')
        self.assertEqual([path.name for path in SCRIPTS if early.search(path.read_text(encoding='utf-8'))], [])

    def test_pumpkin_wraiths_should_attack_on_sight_only_when_an_event_calls_them(self):
        monsters = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        self.assertIn('Aggressive: false', re.search(r'\n  - Id: 31104\n(.*?)\n  - Id: ', monsters, re.S)[1])
        woods = (ROOT / 'npc/custom/haunted_woods.txt').read_text(encoding='utf-8')
        called = re.findall(r'monster [^;]*\b31104, (\d+)[^;]*;\n([^\n]*)', woods)
        self.assertTrue(called)
        for count, after in called:
            self.assertEqual(after.strip(), f'callfunc "F_Rouse", 31104, {count};')
        waves = (ROOT / 'npc/custom/act1_side.txt').read_text(encoding='utf-8')
        self.assertRegex(waves, r'if \(\.@mob == 31104\)[^\n]*\n\t*callfunc "F_Rouse", \.@mob, \.@count;')

    def test_lost_zeros_should_find_only_loops_from_0_when_given_scripts(self):
        add = '.@left[getarraysize(.@left)] = .@k;'
        self.assertEqual(lost_zeros('for (.@k = 0; .@k < 5; .@k++)\n\t' + add), [add])
        self.assertEqual(lost_zeros('for (.@k = 1; .@k < 5; .@k++)\n\t' + add), [])

    def test_scripts_should_not_lose_a_0_when_they_add_a_loops_variable_to_an_array(self):
        for path in SCRIPTS:
            self.assertEqual(lost_zeros(path.read_text(encoding='utf-8')), [], path.name)

    def test_empty_arrays_should_find_only_what_nothing_fills_when_given_reads(self):
        self.assertEqual(empty_arrays('.@k = getarraysize(.Way$) + atoi(.Way$[.@i]);'), ['.Way$'])
        for filled in ('setarray .Way$, "a";', '.Way$[0] = "a";'):
            self.assertEqual(empty_arrays(filled + '\n.@k$ = .Way$[.@i];'), [], filled)

    def test_viewpoints_should_only_show_or_remove_a_mark_when_loaded(self):
        # 0 shows one for a while, 1 until it's removed, and 2 removes it. The client knows nothing else.
        for path in SCRIPTS:
            self.assertEqual(re.findall(r'\bviewpoint (?![012]\b)\d+', path.read_text(encoding='utf-8')), [], path.name)

    def test_functions_should_have_a_name_of_their_own_when_loaded(self):
        # The server replaces a function by a later one of the same name, and only says so in its log.
        names = Counter(name for path in SCRIPTS
                        for name in re.findall(r'^function\tscript\t(\w+)\t', path.read_text(encoding='utf-8'), re.M))
        self.assertEqual([name for name, count in names.items() if count > 1], [])

    def test_scripts_should_not_read_an_array_that_nothing_fills_when_loaded(self):
        for path in SCRIPTS:
            self.assertEqual(empty_arrays(path.read_text(encoding='utf-8')), [], path.name)

    def test_stale_bonuses_should_find_only_those_that_keep_their_first_value_when_given_scripts(self):
        bonus = '\tbonus_script "{ bonus bAtkRate,@up; }", 3, 8|1024, 1;\n'
        for stale in (bonus, bonus.replace('|1024', ' | 1024'), bonus.replace('; }', ';" +\n\t\t" }')):
            self.assertEqual(stale_bonuses(stale + '\n' * 4), ['{ bonus bAtkRate,@up; }'], stale)
        for fresh in (bonus + '\trecalculatestat;\n\n\n\n', bonus.replace('|1024', '') + '\n' * 4, bonus.replace('@up', '.@up') + '\n' * 4):
            self.assertEqual(stale_bonuses(fresh), [], fresh)

    def test_scripts_should_not_keep_a_bonuss_first_value_when_it_reads_a_variable(self):
        for path in SCRIPTS:
            self.assertEqual(stale_bonuses(path.read_text(encoding='utf-8')), [], path.name)

    def test_scripts_should_not_name_an_elite_after_a_condition_when_loaded(self):
        # && and || work out both sides, so the name would go to monsters that aren't elites too.
        for path in SCRIPTS:
            self.assertNotRegex(path.read_text(encoding='utf-8'), r'(?:&&|\|\|)\s*!?callfunc\("F_EliteName"', path.name)

    def test_crafters_should_hand_over_what_they_make_when_they_take_its_materials(self):
        # F_TradeFor only takes the materials, and returns what its caller has to give.
        self.assertEqual([path.name for path in SCRIPTS
                          if re.search(r'^\s*(?:callfunc "F_TradeFor"|F_TradeFor\()', path.read_text(encoding='utf-8'),
                                       re.M)], [])

    def test_scripts_should_count_worn_cards_with_isequippedcnt_when_they_look_for_one(self):
        # isequipped finds a card once, then says no until the player's stats are worked out again.
        for path in SCRIPTS:
            with self.subTest(path.name):
                self.assertNotRegex(path.read_text(encoding='utf-8'),
                                    r'\bisequipped\([^)]*?(?:\b(?:4\d{3}|63\d{3}|64[2-6]\d{2}|27\d{3}|[78][34]\d{3}|300\d{3}|90[0-5]\d{3})\b|Card\b)')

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

    def test_scripts_should_not_leave_a_status_on_the_player_when_they_change_maps(self):
        rows = (ROOT / 'db/import/status.yml').read_text(encoding='utf-8').split('\n  - Status: ')[1:]
        ending = {'SC_' + row.split('\n')[0].upper() for row in rows if 'RemoveOnMapWarp: true' in row}
        # What a unique gives for as long as it's worn, and the owner's own switches for testing
        kept = {'SC_INCREASEAGI', 'SC_EXPBOOST', 'SC_ITEMBOOST'}
        self.assertEqual(endless_statuses('sc_start SC_A, INFINITE_TICK, 0, 10000, SCSTART_NOAVOID;\n'
                                          'sc_start SC_B, INFINITE_TICK, 0, 10000, SCSTART_NOAVOID, .@gid;'), ['SC_A'])
        for path in SCRIPTS:
            with self.subTest(script=path.name):
                self.assertEqual(set(endless_statuses(path.read_text(encoding='utf-8'))) - ending - kept, set())

    def test_scripts_should_ask_what_was_killed_first_when_they_attach_the_rest_of_the_party(self):
        self.assertEqual(killed_by_others('function\tscript\tF_A\t{\n\tattachrid .@a;\n'
                                          '\tif (@b == killedgid)\n\t\tend;\n}\n'
                                          'function\tscript\tF_B\t{\n\tattachrid .@a;\n\treturn;\n\t.@b = killedgid;\n}\n'
                                          'function\tscript\tF_C\t{\n\tattachrid .@a;\n\tattachrid(.@me);\n'
                                          '\t.@b = killedgid;\n}\n'),
                         ['F_A'])
        for path in SCRIPTS:
            with self.subTest(script=path.name):
                self.assertEqual(killed_by_others(path.read_text(encoding='utf-8')), [])

    def test_effects_should_show_where_the_attack_lands_when_their_npc_waits_in_the_corner(self):
        self.assertEqual(parked_effects('a_map,1,1,0\tscript\tFire#a0\tHIDDEN_NPC,{\n}\n'
                                        'a_map,9,9,0\tscript\tFire#b0\t1,{\n}\n'
                                        '\tspecialeffect EF_A, AREA, "Fire#a" + .@i;\n'
                                        '\tspecialeffect EF_A, AREA, "Fire#b0";'), ['Fire#a'])
        moved = {'#fusedkeg', '#hallw'}   # by unitwarp, and with the name in a variable
        for path in SCRIPTS:
            with self.subTest(script=path.name):
                self.assertEqual(set(parked_effects(path.read_text(encoding='utf-8'))) - moved, set())


def spot_marks(source):
    """The names of the NPCs that F_SpotMarks marks."""
    return [f'{name}{k}' for name, count in re.findall(r'"F_SpotMarks", "([^"]+)", (\d+)', source)
            for k in range(int(count))]


class SpotMarkTests(unittest.TestCase):
    def test_npc_should_be_there_when_its_place_is_marked(self):
        sources = [path.read_text(encoding='utf-8') for path in SCRIPTS]
        # A name is what follows ::, or all of it. An NPC with only a hidden part in its name is found by that.
        names = {name.split('::')[-1] for source in sources
                 for name in re.findall(r'^\S+\t(?:script|duplicate\([^)]*\))\t([^\t]+)', source, re.M)}
        self.assertEqual([name for source in sources for name in spot_marks(source) if name not in names], [])


if __name__ == '__main__':
    unittest.main()
