"""Writes the power values (#45 on the request board) that npc/custom/power.txt adds up into its OnInit, between
POWER_START and POWER_END: one for each piece of equipment (its ATK or DEF and its bonuses), each card and each random
option, plus the part of a unique's, mythic's, set piece's or Masterwork's value that refining or ranks scale and each
Masterwork step's value (#96). Weights are in weights.py. A bonus the weights can't score (an autospell, a bonus under
an if) counts DEFAULT_MECHANIC, and a bonus type with no weight is listed so it can get one.

Rerun it after changing item, card or option scripts, from anywhere:
python deploy/power/build.py
"""
import importlib.util
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from weights import BONUS, BONUS2, DEFAULT_MECHANIC, OPTION_PER_POINT, SKILL_OPTION  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
# Loaded under its own name: several builders have a spec.py.
_spec = importlib.util.spec_from_file_location('masterwork_spec', ROOT / 'deploy/masterwork/spec.py')
masterwork_spec = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(masterwork_spec)
MASTERWORKS = masterwork_spec.MASTERWORKS
PAIRS = masterwork_spec.PAIRS
FOCI = masterwork_spec.FOCI
FORMS = masterwork_spec.forms()
NPC = ROOT / 'npc/custom/power.txt'
UNIQUES_NPC = ROOT / 'npc/custom/uniques.txt'
POWER_START = '\t// Power values, written by deploy/power/build.py.\n'
POWER_END = '\t// End of power values.\n'
# Refining scales the script bonuses of uniques and mythics, and ranks those of uniques and set pieces, up to a
# norefinescale (pc_refine_scale in src/map/pc.cpp).
OWN_SCALES = (range(61000, 63000), range(66000, 67000))

# What a set gives from rank 10 on (SET_STATS in deploy/uniques/build.py), which is nothing below it.
SET_STATS = re.compile(r'if \(\.@n >= \d+\) \{ bonus bAllStats,max\(5, wornrank[^}]*\}')

PLAIN = re.compile(r'^bonus\s+(\w+)\s*(?:,\s*(-?\d+))?$')
# A quoted target (a skill name) reaches here as "", since script_power blanks quoted text.
PLAIN2 = re.compile(r'^bonus2\s+(\w+)\s*,\s*(\w+|"")\s*,\s*(-?\d+)$')
STATEMENT = re.compile(r'\b(?:bonus[2-5]?|autobonus[23]?)\s')
CONDITION = re.compile(r'^(?:else\b\s*)?(?:if\s*\((.*)|else\b)(.*)$', re.S)
# An autobonus3 line up to its trigger skill, which is the fourth argument.
TRIGGER = re.compile(r'^(\s*autobonus3\s+"(?:[^"\\]|\\.)*"\s*,[^,]+,[^,]+,)\s*"\w+"')
# A unique event's argument after its item ID (EVENT:n in deploy/uniques/spec.py), which says which skill set it off.
EVENT_ARG = re.compile(r'(F_UniqueEvent\\",\d+),\d+')
# The comment deploy/uniques/build.py (EFFECT_MARK) puts on each line of one effect that several skills set off with
# their own event arguments. Lines of different effects can differ only in their event argument too.
EFFECT = re.compile(r'// Effect \d+$')
# Bonus names are case-insensitive in item scripts (bMaxHPrate and bMaxHPRate are the same bonus).
WEIGHT = {k.lower(): v for k, v in BONUS.items()}
WEIGHT2 = {k.lower(): v for k, v in BONUS2.items()}
SKILL_WEIGHT = {k.lower(): v for k, v in SKILL_OPTION.items()}


def load(path):
    return {i['Id']: i for i in (yaml.safe_load(path.read_text(encoding='utf-8')) or {}).get('Body') or []}


def items():
    merged = {}
    for name in ('item_db_equip.yml', 'item_db_etc.yml'):
        merged.update(load(ROOT / 'db/re' / name))
    for i, item in load(ROOT / 'db/import/item_db.yml').items():
        merged[i] = {**merged.get(i, {}), **item}
    return merged


def strip_condition(text):
    """(statement, True) with an if (...) or else in front taken off, or (text, False) when there is none."""
    m = CONDITION.match(text)
    if not m:
        return text, False
    if m.group(1) is None:
        return m.group(2).strip(), True
    rest, depth = m.group(1), 1
    for n, ch in enumerate(rest):
        depth += {'(': 1, ')': -1}.get(ch, 0)
        if depth == 0:
            return rest[n + 1:].strip(), True
    return '', True


def statement_power(statement, unknown):
    """Power of one unconditional statement: a weighted plain bonus, or DEFAULT_MECHANIC for anything else."""
    m = PLAIN.match(statement)
    if m:
        weight = WEIGHT.get(m.group(1).lower())
        if weight is None:
            unknown[m.group(1)] = unknown.get(m.group(1), 0) + 1
            return 0
        return weight * int(m.group(2) or 1)
    m = PLAIN2.match(statement)
    if m:
        table = WEIGHT2.get(m.group(1).lower())
        if table is None and m.group(2) == '""':
            return DEFAULT_MECHANIC  # a skill bonus with no weight (SP cost, knockback) is a mechanic
        if table is None:
            unknown[m.group(1)] = unknown.get(m.group(1), 0) + 1
            return 0
        return table.get(m.group(2), table.get('*', 0)) * int(m.group(3))
    return DEFAULT_MECHANIC * len(STATEMENT.findall(statement))


_auras = None


def aura_power(item_id):
    """DEFAULT_MECHANIC for a unique whose effect npc/custom/uniques.txt runs on a timer (OnAura), outside its item
    script, else 0."""
    global _auras
    if _auras is None:
        start = re.search(r'if \(!@uniqueaura && \((.*)\)\) \{', UNIQUES_NPC.read_text(encoding='utf-8'))
        _auras = {int(i) for i in re.findall(r'isequipped\((\d+)\)', start[1])}
    return DEFAULT_MECHANIC if item_id in _auras else 0


def one_trigger_each(script):
    """script without the repeats of an autobonus3 that only differ in their trigger skill (and, on lines of one marked
    EFFECT, the event argument that names it): one effect that several skills set off (every song, say) is one
    mechanic, not one for each skill."""
    seen, lines = set(), []
    for line in script.splitlines():
        if TRIGGER.match(line):
            key = TRIGGER.sub(r'\1""', line)
            if EFFECT.search(line):
                key = EVENT_ARG.sub(r'\1', key)
            if key in seen:
                continue
            seen.add(key)
        lines.append(line)
    return '\n'.join(lines)


def script_power(script, unknown):
    """Power of an item script. A bonus under an if or else counts DEFAULT_MECHANIC, since it doesn't always apply."""
    total = 0.0
    script = one_trigger_each(script or '')
    # Quoted scripts (autobonus bodies, autospell skill names) are part of their statement, not statements of their own.
    script = re.sub(r'//[^\n]*', '', re.sub(r'"[^"]*"', '""', script))
    blocks = []  # for each open brace, whether everything in it is under an if or else
    pending = False  # an if or else whose statement or block comes next
    for piece in re.split(r'([{};])', script):
        if piece == '{':
            blocks.append(pending or bool(blocks) and blocks[-1])
            pending = False
        elif piece == '}':
            if blocks:
                blocks.pop()
        elif piece != ';':
            text, guarded, stripped = ' '.join(piece.split()), False, True
            while stripped:
                text, stripped = strip_condition(text)
                guarded = guarded or stripped
            if not text:
                pending = pending or guarded
                continue
            conditional = pending or guarded or bool(blocks) and blocks[-1]
            pending = False
            if conditional:
                total += DEFAULT_MECHANIC * len(STATEMENT.findall(text + ' '))
            else:
                total += statement_power(text, unknown)
    return total


OPTION = re.compile(r'bonus(2?)\s+(\w+)\s*,\s*(?:"?(\w+)"?\s*,\s*)?(-?)(?:\d+\s*\*\s*)?\(?\s*'
                    r'getrandomoptinfo\(ROA_VALUE\)')


def step_powers(steps, unknown):
    """A Masterwork's steps as "<base stat or refine>, <power>" pairs for a setarray."""
    return ', '.join('%d, %d' % (at, round(script_power(' '.join(s for s, _ in bonuses), unknown)))
                     for at, bonuses in steps)


def pair_powers(piece, unknown):
    """A Masterwork piece's pair bonuses as "<partner>, <power>" pairs for a setarray."""
    return ', '.join('%d, %d' % (partner, round(script_power(' '.join(s for s, _ in bonuses), unknown)))
                     for p, partner, bonuses in PAIRS if p == piece)


def options():
    """Two dicts by option id: power per 100 points of the option's value, and a flat power for options with no value
    (weapon element)."""
    per100, flat = {}, {}
    body = yaml.safe_load((ROOT / 'db/import/item_randomopt_db.yml').read_text(encoding='utf-8'))['Body']
    for o in body:
        script = o.get('Script') or ''
        if o['Id'] in OPTION_PER_POINT:
            per100[o['Id']] = round(OPTION_PER_POINT[o['Id']] * 100)
            continue
        total = 0.0
        for two, kind, target, minus in OPTION.findall(script):
            w = WEIGHT2.get(kind.lower(), {}) if two else WEIGHT.get(kind.lower())
            w = w.get(target, w.get('*', SKILL_WEIGHT.get(kind.lower()))) if two else w
            assert w is not None, (o['Id'], kind)
            total += -w if minus else w
        if total:
            per100[o['Id']] = round(total * 100)
        elif 'bAtkEle' in script:
            flat[o['Id']] = DEFAULT_MECHANIC
    return per100, flat


def main():
    db = items()
    unknown = {}
    out = {'Item': {}, 'Scale': {}, 'Card': {}}
    # Each Masterwork and focused form by ID: the Masterwork it is, and its inherent bonuses with the form's focus.
    masterworks = {m[0]: (m[0], m[-3], m[-2], m[-1]) for m in MASTERWORKS}
    for form_id, base, focus in FORMS:
        _, inherent, requires, refine = masterworks[base]
        masterworks[form_id] = (base, inherent + [FOCI[focus]], requires, refine)
    # .MwBase[<form>] is the Masterwork a focused form is, whose steps F_MwPower reads, and .MwForm[<Masterwork>] its
    # first focused form, the second being the next ID, so F_MwPower can count a pair bonus while any form of the
    # partner is worn.
    steps = ['\t.MwBase[%d] = %d;\n' % (form_id, base) for form_id, base, _ in FORMS]
    steps += ['\t.MwForm[%d] = %d;\n' % (base, form_id) for form_id, base, _ in FORMS[::2]]
    for i, item in db.items():
        kind = item.get('Type')
        # A copy with more card slots counts as its original (originalitem in power.txt); a foil card has power of its
        # own, from its raised bonuses.
        if kind not in ('Weapon', 'Armor', 'Card', 'ShadowGear') or ('Original' in item and kind != 'Card'):
            continue
        if i in masterworks:
            # A Masterwork's inherent bonuses always count; its steps count once they're active (.MwStats, .MwRefines).
            base, inherent, requires, refine = masterworks[i]
            p = script_power(' '.join(script for script, _ in inherent), unknown)
            out['Scale'][i] = round(p)
            if base != i:
                # A focused form's steps are its Masterwork's (.MwBase).
                requires, refine = None, []
            if requires:
                steps += ['\t.MwStat[%d] = %s;\n' % (i, requires[0]),
                          '\tsetarray .MwStats%d, %s;\n' % (i, step_powers(requires[1], unknown))]
            if refine:
                steps.append('\tsetarray .MwRefines%d, %s;\n' % (i, step_powers(refine, unknown)))
            if base == i and any(piece == i for piece, _, _ in PAIRS):
                steps.append('\tsetarray .MwPairs%d, %s;\n' % (i, pair_powers(i, unknown)))
        else:
            p = script_power(SET_STATS.sub('', item.get('Script') or ''), unknown)
        if kind == 'Card':
            out['Card'][i] = round(p)
            continue
        if any(i in r for r in OWN_SCALES):
            out['Scale'][i] = round(script_power(item.get('Script', '').split('norefinescale;')[0], unknown))
        p += aura_power(i)
        if kind == 'Weapon':
            p += item.get('Attack', 0) + item.get('MagicAttack', 0)
        else:
            p += WEIGHT['bdef'] * item.get('Defense', 0)
        out['Item'][i] = round(p)
    out['Opt'], out['OptFlat'] = options()
    lines = [POWER_START]
    for table, values in out.items():
        lines += ['\t.%s[%d] = %d;\n' % (table, i, v) for i, v in sorted(values.items()) if v]
    lines += steps
    lines.append(POWER_END)
    text = NPC.read_text(encoding='utf-8')
    start, end = text.index(POWER_START), text.index(POWER_END) + len(POWER_END)
    NPC.write_text(text[:start] + ''.join(lines) + text[end:], encoding='utf-8', newline='\n')
    print(f"{len(out['Item'])} items, {len(out['Card'])} cards, {len(out['Opt']) + len(out['OptFlat'])} options")
    if unknown:
        print('Bonus types with no weight:', ', '.join(f'{k} ({n})' for k, n in sorted(unknown.items())))


if __name__ == '__main__':
    main()
