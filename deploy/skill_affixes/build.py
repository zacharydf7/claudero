"""Writes the skill bonuses of the third, fourth and expanded classes (#183) from deploy/skill_affixes/skills.txt:
- db/import/item_randomopt_db.yml: an option for each kind of bonus each skill rolls, and one for each fourth-class
  trait (TRAITS) and each map of the Waystones' last three bands (WAY_MAPS), between the generated markers;
- npc/custom/bonuses.txt: an S_ClassSkill call for each skill, between the generated markers, which puts its options
  in the skill bonus families and ties them to the skill's class line, an S_Trait call with the traits' options, and
  .SkillElement$, each element's skill bonuses and skill power options (#233), for a Skill Catalyst paired with an
  element's;
- the client's enumvar.lub and addrandomoptionnametable.lub (client-patch/): the options' IDs and their text;
- AFFIXES.md and the portal's Crafting guide: each class line's skills, between the generated markers in AFFIXES.md and
  as the guide's "Skill bonuses" list.

A skill rolls only the kinds that do something for it, judged from db/re/skill_db.yml at its top level: damage for an
attack, healing for a heal, variable and fixed cast time, after-cast delay and cooldown when it has enough of them, and
SP cost. Cast-time and SP-cost bonuses are percentages the engine applies itself; after-cast delay and cooldown are
milliseconds, so their scripts turn the percentage into time at the skill's top level.

Each option keeps its ID for good (deploy/skill_affixes/ids.txt), since gear stores the ID: new ones take the next
free ID, and ones no longer rolled keep theirs. Rerun it from any directory after changing skills.txt, then
deploy/options/build.py, deploy/database/build.py, deploy/crafting/build.py and deploy/power/build.py:
python deploy/skill_affixes/build.py
"""
import functools
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import LIMBO, OBLIVION, RAGNAROK  # noqa: E402

HERE = Path(__file__).resolve().parent
SKILLS = HERE / 'skills.txt'
IDS = HERE / 'ids.txt'
SKILL_DB = ROOT / 'db/re/skill_db.yml'
SKILL_CPP = ROOT / 'src/map/skill.cpp'
OPTION_DB = ROOT / 'db/import/item_randomopt_db.yml'
BONUSES = ROOT / 'npc/custom/bonuses.txt'
DATAINFO = ROOT / 'client-patch/data/luafiles514/lua files/datainfo'
ENUM = DATAINFO / 'enumvar.lub'
NAME_TABLE = DATAINFO / 'addrandomoptionnametable.lub'
AFFIXES = ROOT / 'AFFIXES.md'
GUIDE = ROOT / 'portal/src/guides/crafting.md'
# Class lines whose EAJ_ name doesn't read as words.
CLASS_NAMES = {'MINSTRELWANDERER': 'Minstrel and Wanderer', 'KAGEROUOBORO': 'Kagerou and Oboro',
               'TROUBADOURTROUVERE': 'Troubadour and Trouvere', 'SHINKIROSHIRANUI': 'Shinkiro and Shiranui'}
# Each kind as the docs name it.
KIND_NAMES = {'damage': 'damage', 'healing': 'healing', 'cast': 'cast time', 'fixed': 'fixed cast time',
              'delay': 'after-cast delay', 'cooldown': 'cooldown', 'sp': 'SP cost'}
# The client's EnumVAR_LAST, which follows its own options (1 to 256); the skill bonuses' IDs come after it.
OFFICIAL_LAST = 257
# The heals, which roll healing instead of damage.
HEALS = {'AB_HIGHNESSHEAL', 'AB_CHEAL', 'CD_DILECTIO_HEAL', 'CD_MEDIALE_VOTUM', 'SU_TUNABELLY'}
# Heals that roll no healing either, as the engine reads no healing bonus for them: Coluceo Heal works out its heal as
# Heal's, and Tuna Belly heals a share of max HP.
UNBOOSTED_HEALS = {'AB_CHEAL', 'SU_TUNABELLY'}
# Each kind: its key, the client text after the skill's name, the bonus script, and the least time (milliseconds) a
# skill needs for the kind to roll on it.
KINDS = [
    ('damage', 'damage +%d%%', 'bonus2 bSkillAtk,"{skill}",getrandomoptinfo(ROA_VALUE);', 0),
    ('healing', 'healing +%d%%', 'bonus2 bSkillHeal,"{skill}",getrandomoptinfo(ROA_VALUE);', 0),
    ('cast', 'cast time -%d%%', 'bonus2 bVariableCastrate,"{skill}",-getrandomoptinfo(ROA_VALUE);', 500),
    ('fixed', 'fixed cast time -%d%%', 'bonus2 bFixedCastrate,"{skill}",-getrandomoptinfo(ROA_VALUE);', 300),
    ('delay', 'after-cast delay -%d%%',
     'bonus2 bSkillDelay,"{skill}",-{time}*getrandomoptinfo(ROA_VALUE)/100;', 500),
    ('cooldown', 'cooldown -%d%%', 'bonus2 bSkillCooldown,"{skill}",-{time}*getrandomoptinfo(ROA_VALUE)/100;', 1000),
    ('sp', 'SP cost -%d%%', 'bonus2 bSkillUseSPrate,"{skill}",getrandomoptinfo(ROA_VALUE);', 0),
]
# The fourth classes' trait bonuses (#183), which roll only for fourth classes: key, bonus and client text. Their
# options share the skill bonuses' ledger, under the skill name TRAIT.
TRAITS = [('pow', 'bPow', 'POW +%d'), ('sta', 'bSta', 'STA +%d'), ('wis', 'bWis', 'WIS +%d'),
          ('spl', 'bSpl', 'SPL +%d'), ('con', 'bCon', 'CON +%d'), ('crt', 'bCrt', 'CRT +%d'),
          ('patk', 'bPAtk', 'P.ATK +%d'), ('smatk', 'bSMatk', 'S.MATK +%d'), ('res', 'bRes', 'RES +%d'),
          ('mres', 'bMRes', 'MRES +%d')]
# The elements as skill_db names them, in the order of the Ele_ constants and the element catalysts (crafting.txt).
ELEMENTS = ['Neutral', 'Water', 'Earth', 'Fire', 'Wind', 'Poison', 'Holy', 'Dark', 'Ghost', 'Undead']
BEGIN = 'Skill bonuses (#183): generated by deploy/skill_affixes/build.py'
END = 'End of the generated skill bonuses'


# The maps of the Waystones' last three bands, whose options do nothing (deploy/waystones.py): the client's own entries
# only went around for the first twelve. They share the ledger too, under the skill name WAYMAP.
WAY_MAPS = [(name.removeprefix('ws_'), 'Map: ' + shown.split(': ', 1)[1])
            for name, _, shown, _ in [*LIMBO, *OBLIVION, *RAGNAROK]]


def skill_db():
    """Each skill's entry text in db/re/skill_db.yml, by AegisName."""
    entries = {}
    for entry in re.split(r'\n  - Id: ', SKILL_DB.read_text(encoding='utf-8'))[1:]:
        name = re.search(r'\n    Name: (\S+)', entry)
        if name:
            entries[name[1]] = entry
    return entries


def at_top(entry, field, indent='    '):
    """A skill field's value at the skill's top level: the field's number, or the last of its per-level values."""
    single = re.search(r'\n%s%s: (-?\d+)' % (indent, field), entry)
    if single:
        return int(single[1])
    levels = re.search(r'\n%s%s:\n((?:%s  .*\n)+)' % (indent, field, indent), entry)
    values = re.findall(r'(?:Time|Amount): (-?\d+)', levels[1]) if levels else []
    return int(values[-1]) if values else 0


def kinds(skill, entry):
    """{kind: the skill's time for it in milliseconds (0 where it has none)} for the kinds the skill rolls."""
    requires = re.search(r'\n    Requires:\n((?:      .*\n)+)', entry)
    times = {'cast': at_top(entry, 'CastTime'), 'fixed': at_top(entry, 'FixedCastTime'),
             'delay': at_top(entry, 'AfterCastActDelay'), 'cooldown': at_top(entry, 'Cooldown')}
    found = {}
    for key, _, _, least in KINDS:
        if key == 'damage':
            works = skill not in HEALS and (re.search(r'\n    Type: ', entry) or skill in helpers())
        elif key == 'healing':
            works = skill in HEALS and skill not in UNBOOSTED_HEALS
        elif key == 'sp':
            works = requires and at_top('\n' + requires[1], 'SpCost', '      ') > 0
        else:
            works = times[key] >= least
        if works:
            found[key] = times.get(key, 0)
    return found


def class_lines():
    """[(class line, [skill, ...])] in skills.txt's order."""
    lines = []
    for line in SKILLS.read_text(encoding='utf-8').splitlines():
        if line.strip() and not line.startswith('#'):
            line_class, skills = line.split(':')
            lines.append((line_class.strip(), skills.split()))
    return lines


def assign_ids(wanted):
    """Each (skill, kind) in `wanted` with its option ID from ids.txt, new ones taking the next free ID; rewrites
    ids.txt with every ID it has ever held."""
    held = {}
    if IDS.exists():
        for line in IDS.read_text(encoding='utf-8').splitlines():
            if line and not line.startswith('#'):
                option, skill, kind = line.split()
                held[(skill, kind)] = int(option)
    following = max(held.values(), default=OFFICIAL_LAST) + 1
    for key in wanted:
        if key not in held:
            held[key] = following
            following += 1
    IDS.write_text('# Option ID, skill and kind of every skill bonus deploy/skill_affixes/build.py has made. Gear '
                   'keeps the IDs, so\n# none is ever reused.\n'
                   + ''.join('%d %s %s\n' % (option, *key) for key, option in sorted(held.items(), key=lambda x: x[1])),
                   encoding='utf-8', newline='\n')
    return held


def replace_between(text, begin, end, body, path):
    """`text` with the lines between the lines holding `begin` and `end` replaced by `body`."""
    match = re.search(r'(\n[^\n]*%s[^\n]*\n).*?(\n?[^\n]*%s)' % (re.escape(begin), re.escape(end)), text, re.S)
    if not match:
        raise SystemExit('%s has no generated block (%s ... %s)' % (path, begin, end))
    return text[:match.start()] + match[1] + body + match[2] + text[match.end():]


@functools.cache
def helpers():
    """{skill: the helper skills it deals its damage through}, which the engine counts as its own (skill_dummy2skill_id
    in src/map/skill.cpp), so damage bonuses work on it though skill_db gives it no attack type."""
    source = SKILL_CPP.read_text(encoding='utf-8')
    body = re.search(r'\nuint16 skill_dummy2skill_id\(uint16 skill_id\) \{(.*?)\n\}', source, re.S)[1]
    return {skill: re.findall(r'case (\w+):', cases)
            for cases, skill in re.findall(r'((?:\s*case \w+:)+)\s*return ([A-Z][A-Z0-9_]+);', body)}


def element(skill, db):
    """The element (an index into ELEMENTS) `skill` attacks or heals with, or None for one that takes the weapon's or
    the caster's, or does neither. An attack that skill_db gives no element is its helper skill's, or else Neutral,
    even one a buff gives an element (Psychic Wave with a summoned spirit)."""
    named = lambda name: re.search(r'\n    Element: (\w+)', db[name])
    found = named(skill) or next(filter(None, map(named, helpers().get(skill, []))), None)
    if found:
        return ELEMENTS.index(found[1]) if found[1] in ELEMENTS else None
    return 0 if 'damage' in kinds(skill, db[skill]) else None


def write_elements(db, options, body):
    """.SkillElement$'s lines: each element's options, of the skill power options in bonuses.txt's S_Skill calls
    (`body`) and the skill bonuses, {option: skill} in `options`."""
    scripts = dict(re.findall(r'- Id: (\d+)\n    Option: \w+\n    Script: \|\n[^"\n]*"(\w+)"',
                              OPTION_DB.read_text(encoding='utf-8')))
    power = [n for found in re.findall(r'callsub S_Skill, "([\d ]+)"', body) for n in found.split()]
    options = {**{int(n): scripts[n] for n in power}, **options}
    lines = ''
    for number, name in enumerate(ELEMENTS):
        ids = ' '.join(str(option) for option, skill in options.items() if element(skill, db) == number)
        # In pieces of up to 90 characters, for lines of up to 120.
        pieces = re.findall(r'.{1,90}(?: |$)', ids) or ['']
        lines += '\t// %s\n\t.SkillElement$[%d] = %s;\n' % (name, number, '\n\t\t+ '.join('"%s"' % p for p in pieces))
    return lines


def skill_name(entry):
    """A skill's name from its skill_db entry, with a dash between its parts made a colon, as in "Huuma Shuriken:
    Construct", and "of", "and" and "the" in lowercase after the first word."""
    name = re.search(r'\n    Description: (.+)', entry)[1].strip().replace(' - ', ': ')
    return re.sub(r'(?<= )(Of|And|The)\b', lambda word: word[1].lower(), name)


def class_name(line_class):
    """A class line's name as players know it, from its EAJ_ name."""
    return CLASS_NAMES.get(line_class) or line_class.replace('_', ' ').title()


def write_docs(lines, rolls):
    """Each class line's skills in AFFIXES.md, with the kinds each rolls, and in the Crafting guide's list."""
    names = {skill: name for _, skill, name, _, _ in rolls}
    rolled = {}
    for _, skill, _, key, _ in rolls:
        rolled.setdefault(skill, []).append(KIND_NAMES[key])
    table = ''.join('| %s | %s |\n' % (class_name(line_class), '; '.join(
        '%s (%s)' % (names[skill], ', '.join(rolled[skill])) for skill in skills if skill in rolled))
        for line_class, skills in lines)
    text = AFFIXES.read_text(encoding='utf-8')
    AFFIXES.write_text(replace_between(text, BEGIN, END, '| Class line | Skills (kinds) |\n|---|---|\n' + table,
                                       AFFIXES), encoding='utf-8', newline='\n')
    items = ''.join('- **%s:** %s\n' % (class_name(line_class), ', '.join(names[s] for s in skills if s in rolled))
                    for line_class, skills in lines)
    text = GUIDE.read_text(encoding='utf-8')
    section = re.search(r'\n## Skill bonuses\n(.*?\n\n)(- .*?\n)(?=\n## |\Z)', text, re.S)
    if not section:
        raise SystemExit('%s has no "## Skill bonuses" list' % GUIDE)
    GUIDE.write_text(text[:section.start(2)] + items + text[section.end(2):], encoding='utf-8', newline='\n')


def main():
    db = skill_db()
    lines = class_lines()
    # Skills of different class lines that share a name, as Cross Slash does, add their class line to it.
    seen = {}
    for line_class, skills in lines:
        for skill in skills:
            if skill not in db:
                raise SystemExit('%s is not in %s' % (skill, SKILL_DB.name))
            seen.setdefault(skill_name(db[skill]), []).append(skill)
    rolls = []
    for line_class, skills in lines:
        for skill in skills:
            name = skill_name(db[skill])
            if len(seen[name]) > 1:
                name += ' (%s)' % class_name(line_class)
            for key, time in kinds(skill, db[skill]).items():
                rolls.append((line_class, skill, name, key, time))
    ids = assign_ids([(skill, key) for _, skill, _, key, _ in rolls] + [('TRAIT', key) for key, _, _ in TRAITS]
                     + [('WAYMAP', key) for key, _ in WAY_MAPS])
    kind = {key: (text, script) for key, text, script, _ in KINDS}
    # Every option as (ID, option name, script, client text): the skill bonuses', the traits', then the maps'.
    entries = [(ids[(skill, key)], 'VAR_SKILL_%s_%s' % (key.upper(), skill),
                kind[key][1].format(skill=skill, time=time), '%s %s' % (name, kind[key][0]))
               for _, skill, name, key, time in rolls]
    entries += [(ids[('TRAIT', key)], 'VAR_TRAIT_%s' % key.upper(), 'bonus %s,getrandomoptinfo(ROA_VALUE);' % bonus,
                 text) for key, bonus, text in TRAITS]
    entries += [(ids[('WAYMAP', key)], 'VAR_WAYMAP_%s' % key.upper(), 'end;', text) for key, text in WAY_MAPS]

    options = ''.join('  - Id: %d\n    Option: %s\n    Script: |\n      %s\n' % entry[:3] for entry in entries)
    text = OPTION_DB.read_text(encoding='utf-8')
    OPTION_DB.write_text(replace_between(text, BEGIN, END, options, OPTION_DB), encoding='utf-8', newline='\n')

    rolled = {(skill, key) for _, skill, _, key, _ in rolls}
    calls = ''
    for line_class, skills in lines:
        for skill in skills:
            calls += '\tcallsub S_ClassSkill, EAJ_%s, %s;\t// %s\n' % (line_class, ', '.join(
                str(ids[(skill, key)]) if (skill, key) in rolled else '0' for key, _, _, _ in KINDS),
                skill_name(db[skill]))
    calls += '\tcallsub S_Trait, "%s";\t// Traits\n' % ' '.join(str(ids[('TRAIT', key)]) for key, _, _ in TRAITS)
    text = BONUSES.read_text(encoding='utf-8')
    calls += write_elements(db, {ids[(skill, key)]: skill for _, skill, _, key, _ in rolls}, text)
    BONUSES.write_text(replace_between(text, BEGIN, END, calls, BONUSES), encoding='utf-8', newline='\n')

    official = re.findall(r'\n\t(\w+) = \{ (\d+), (-?\d+) \},', ENUM.read_text(encoding='utf-8'))
    official = [entry for entry in official if int(entry[1]) <= OFFICIAL_LAST and entry[0] != 'EnumVAR_LAST']
    enum = official + [(name, str(option), '0') for option, name, _, _ in entries]
    last = max(int(entry[1]) for entry in enum) + 1
    ENUM.write_text('-- The client\'s random option IDs, with the skill and trait bonuses (#183) and the Limbo and '
                    'Oblivion bands\'\n-- maps added past them. Generated by deploy/skill_affixes/build.py.\n'
                    'EnumVAR = {\n'
                    + ''.join('\t%s = { %s, %s },\n' % entry for entry in enum)
                    + '\tEnumVAR_LAST = { %d, 0 }\n}\n' % last, encoding='utf-8', newline='\r\n')

    names = ''.join('\t[EnumVAR.%s[1]] = "%s",\n' % (name, text) for _, name, _, text in entries)
    text = NAME_TABLE.read_text(encoding='utf-8')
    NAME_TABLE.write_text(replace_between(text, BEGIN, END, names, NAME_TABLE), encoding='utf-8', newline='\r\n')
    write_docs(lines, rolls)
    print('%d skills, %d options' % (sum(len(skills) for _, skills in lines), len(entries)))


if __name__ == '__main__':
    main()
