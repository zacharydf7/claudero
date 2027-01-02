"""Writes portal/src/crafting.json for the portal's Crafting page (#117): the materials the Artisan, the Refiner and
their helpers use, the bonus families shards roll and their weights in each gear pool, the catalysts' groups, the jobs
and element each skill bonus is for, the offering of zeny, the bonus lock's price, what moving a bonus costs, the refining table, the items whose power is set,
the corruptions, the top of each unique's rolled bonuses, the items a Socket Shard takes, the original of each copied
item, the shards the Artisan trades for dust or trades up, with the most one portal trade asks for, the Card Remover's
fee and chances, the items the Salvager takes, and the gear and charms monsters drop at random.
It reads:
- npc/custom/bonuses.txt: the Affixes NPC's S_Family, S_Skill and S_Charm calls (the families, their weights in the
  eleven pools of F_AffixPool and their value range at each tier), the class lines of S_Skill, S_ClassSkill and S_Trait,
  .SkillElement$, F_ItemTier's shop prices and equip levels, and F_RollTier's levels;
- src/map's class IDs (deploy/calc/build.py's class_maps), for the jobs in each class line as F_SkillFits checks them;
- npc/custom/crafting.txt: the Artificer's shards and offering, F_LockPrice's prices, what F_FusePrice and F_FuseDust
  make of them for moving a bonus, the Salvager's Shard Dust and dust prices, the Shard Exchange's line,
  F_WebTradeMost, the Essences and their bonuses, the item ranges of F_FixedPower, the option range of F_IsCorrupted
  and the uniques' range, which F_Corrupt rerolls with F_RollUnique;
- npc/custom/collections.txt: what F_RankDust asks for a unique's next rank;
- npc/custom/refiner.txt: the chances, stone tiers, stones, fee and Warding Seal;
- db/re/refine.yml: the ATK or DEF each refine level adds (#137);
- npc/custom/bonuses.txt's F_RefineScales: the items whose bonuses refining raises too;
- src/map/script.cpp's script_refine_scaled and src/map/script_constants.hpp: the bonus types whose amount refining
  raises, to tell which rolled options (db/import/item_randomopt_db.yml, and those npc/custom/loot.txt adds up with
  F_EquippedBonus) and which of a unique's or mythic's own amounts (its item script) grow with each refine level;
- npc/custom/pull_cards.txt: the Card Remover's fee and chances;
- npc/custom/uniques.txt: each unique's rolled bonuses (.Rolls$), whose tops a Radiant Shard can't reroll past;
- npc/custom/sockets.txt: the items the Socket Shard gives another slot;
- npc/custom/loot.txt: the loot's gear bases, charms and Masterworks, which the Salvager takes (F_SalvageYield), and
  the levels of the monsters that drop them;
- the item databases (deploy/hunt/build.py's item_table): each copy's Original, as the game's originalitem() follows it.
A catalyst's group is built in a loop in crafting.txt's OnInit, which catalyst_groups() follows: it stops with an
error when the loop changes. The Skill Catalysts' groups are bonuses.txt's skill options (.SkillGroup$).

Rerun it after changing any of those scripts, from anywhere: python deploy/crafting/build.py
"""
import importlib.util
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'portal/src/crafting.json'
CUSTOM = ROOT / 'npc/custom'
FAMILY = re.compile(r'callsub S_Family, ("[\d ]*"|\.SkillIds\$|\.Kind\$\[\d\]|\.Trait\$), "([\d ]+)", '
                    r'"([\d ]+)"(, 1)?;(?:\t// (.*))?')
COMMENT = re.compile(r'^\t// (.*)$')
ISSUE = re.compile(r' \(#\d+\)')
# An S_Skill or S_ClassSkill call: its options and class line or lines, in either order.
CLASS_LINE = re.compile(r'callsub S_Skill, "(?P<power>[\d ]+)", (?P<lines>\w+(?:, \w+)?);'
                        r'|callsub S_ClassSkill, (?P<line>\w+), (?P<kinds>[\d, ]+);')
ELEMENT = re.compile(r'\.SkillElement\$\[(\d+)\] = ("[\d "+\s]*");')
TRAIT = re.compile(r'callsub S_Trait, "([\d ]+)";')
CHARM = re.compile(r'callsub S_Charm, (\d+), "([\d ]+)";')
SCALED = re.compile(r'\bbonus(2?) (b\w+),([^;]*);')
CATALYST_LOOP = '''\tfor (.@i = 0; .@i < 10; .@i++) {
\t\t.CatalystItem[.@i] = 60186 + .@i;
\t\t.Group$[.@i] = (97 + .@i) + " " + (107 + .@i) + " " + (87 + .@i);
\t\t.CatalystItem[10 + .@i] = 60196 + .@i;
\t\t.Group$[10 + .@i] = (37 + 2 * .@i) + " " + (57 + 2 * .@i) + " " + (25 + .@i)
\t\t\t+ (.@i ? " " + (221 + .@i) + " " + (175 + .@i) : "");
\t}'''
SKILL_CATALYSTS = '''\tsetarray .CatalystItem[20], 60406, 60407;
\tsetarray .Group$[20], "skill:0", "skill:1";'''
SKILL_GROUPS = '''\t.SkillGroup$[0] = .Kind$[0] + " " + .Kind$[1] + " " + .SkillIds$;
\t.SkillGroup$[1] = .Kind$[2] + " " + .Kind$[3] + " " + .Kind$[4] + " " + .Kind$[5] + " " + .Kind$[6];'''


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The items builder, for its setarray reader and its NPC splitter
items_build = _module('items_build', 'deploy/items/build.py')
array, bodies = items_build.array, items_build.bodies
# The hunt planner's builder, for its item table
hunt_build = _module('hunt_build', 'deploy/hunt/build.py')
# The calculator's builder, for the class IDs
calc_build = _module('calc_build', 'deploy/calc/build.py')
# The album's bonus kinds, for the divisor each bonus's amount is shown with (bAddMaxWeight's 5000 reads +500)
album_bonuses = _module('album_bonuses', 'deploy/album/bonuses.py')

# The amounts that refining raises too in a unique's effects that scripts work out, as its description gives them, such as
# the Bondkeeper's Locket's Bond (uniques.txt's OnBond) or what each kill adds to the Trophy Hunter's Crest and its limit.
SCRIPT_SCALED = {61016: (3, 5), 61028: (1,), 61042: (1, 100), 61194: (1, 5), 61195: (1, 15), 61203: (2, 4, 20),
                 61502: (10, 15, 25), 61543: (1, 2, 8, 16), 61544: (2,), 61582: (12, 16), 61588: (1,), 61594: (30, 45),
                 61631: (50, 75), 61647: (40, 60), 61660: (1,), 61672: (1,), 61675: (3, 18), 61722: (8, 16, 40, 56),
                 61762: (20,), 61767: (5, 10, 25), 61770: (8, 14), 61771: (30, 40), 61772: (25, 35), 61773: (2, 3, 5),
                 61794: (2, 5), 61795: (20, 30), 61798: (30,), 61801: (30, 50), 61817: (15,), 61884: (1,), 66002: (5,)}


def numbers(text):
    return [int(n) for n in text.split()]


def skill_options(body):
    """bonuses.txt's skill power options (#83) and its skill bonuses (#183) by kind: .Kind$[<kind>] in S_ClassSkill's
    order."""
    calls = list(CLASS_LINE.finditer(body))
    skills = [n for call in calls if call['power'] for n in numbers(call['power'])]
    kinds = [[n for n in column if n] for column in zip(*(numbers(call['kinds'].replace(',', ' '))
                                                           for call in calls if call['kinds']))]
    return skills, kinds


def families():
    """Each family as bonuses.txt adds it: its name (the comment on its line, or on the line before; the skill power
    family's is the first sentence of the comment before its S_Skill calls), its options, its weight in each pool, its
    range at each tier (low and high for tiers 1 to 6), whether an item rolls at most one of its options, and whether
    it's a skill family (skill power or a skill bonus kind), whose options roll only for their class line. The
    fourth-class traits (#183) roll only for fourth classes, which their name says."""
    body = (CUSTOM / 'bonuses.txt').read_text(encoding='utf-8')
    pools = int(re.search(r'\.Pools = (\d+);', body)[1])
    charm_weight = int(re.search(r'^S_Charm:.*?\] = (\d+);', body, re.S | re.M)[1])
    skills, kinds = skill_options(body)
    lines = body.splitlines()
    found = []
    for number, line in enumerate(lines):
        match = FAMILY.search(line)
        if not match:
            continue
        options, weights, ranges, exclusive, name = match.groups()
        skill = options == '.SkillIds$' or options.startswith('.Kind$')
        if options == '.SkillIds$':
            start = next(i for i, text in enumerate(lines) if 'callsub S_Skill' in text)
            name = COMMENT.match(lines[start - 2])[1].split(':')[0]
        elif not name:
            name = COMMENT.match(lines[number - 1])[1]
        members = (skills if options == '.SkillIds$' else kinds[int(options[7])] if skill
                   else numbers(TRAIT.search(body)[1]) if options == '.Trait$' else numbers(options.strip('"')))
        found.append({'name': ISSUE.sub('', name), 'options': members,
                      'weights': numbers(weights) + [0] * (pools - len(numbers(weights))), 'ranges': numbers(ranges),
                      'exclusive': bool(exclusive), 'skill': skill})
    family_of = {option: family for family in found for option in family['options']}
    for pool, options in CHARM.findall(body):
        for option in numbers(options):
            family_of[option]['weights'][int(pool)] = charm_weight
    return found


def skill_jobs():
    """The class lines skill bonuses roll for, each as its job IDs (F_SkillFits), and {option: [its class line's index,
    its skill's element or -1]} for every skill power option, skill bonus and fourth-class trait."""
    body = (CUSTOM / 'bonuses.txt').read_text(encoding='utf-8')
    values, mapids, _, eaj = calc_build.class_maps()
    jobs = {job_id: mapids[name.upper()] for name, job_id in calc_build.job_ids().items() if name.upper() in mapids}
    masks = [eaj[name] for name in ('EAJ_BASEMASK', 'EAJ_UPPERMASK', 'EAJ_THIRDMASK', 'EAJ_FOURTHMASK')]
    element_of = {option: int(element) for element, ids in ELEMENT.findall(body)
                  for option in numbers(re.sub(r'\D+', ' ', ids))}
    lines, options = [], {}

    def add(ids, fits):
        line = sorted(job for job, mapid in jobs.items() if fits(mapid))
        if line not in lines:
            lines.append(line)
        options.update({str(n): [lines.index(line), element_of.get(n, -1)] for n in ids if n})
    for call in CLASS_LINE.finditer(body):
        want = [eaj[name] for name in (call['lines'] or call['line']).split(', ')]
        add(numbers((call['power'] or call['kinds']).replace(',', ' ')),
            lambda mapid: any(mapid & mask in want for mask in masks))
    # Fourth classes and what stands in for one (F_FourthClass in jobmaster.txt).
    add(numbers(TRAIT.search(body)[1]), lambda mapid: mapid & eaj['EAJL_FOURTH']
        or mapid & eaj['EAJ_UPPERMASK'] == eaj['EAJ_SPIRIT_HANDLER']
        or mapid & eaj['EAJ_THIRDMASK'] in (eaj['EAJ_NIGHT_WATCH'], eaj['EAJ_SHINKIROSHIRANUI']))
    return lines, options


def tier_prices():
    """The shop prices F_ItemTier starts tiers 4, 3 and 2 at, lowest first."""
    return sorted(int(n) for n in re.findall(r'\.@buy >= (\d+)', function_body('F_ItemTier')))


def tier_levels():
    """The equip levels F_ItemTier starts tiers 6 and 5 at, lowest first."""
    return sorted(int(n) for n in re.findall(r'\.@level >= (\d+)', function_body('F_ItemTier')))


def function_body(name, file='bonuses.txt'):
    """The body of the function <name> in <file>."""
    body = (CUSTOM / file).read_text(encoding='utf-8')
    return re.search(r'function\tscript\t%s\t\{(.*?)\n\}' % name, body, re.S)[1]


def catalyst_groups():
    """[catalyst item, its group's options] in item order, as crafting.txt's OnInit builds them: damage and magic
    damage against a race and resistance to it, then an element's damage, magic damage and resistance, with magic
    skill damage of the element and the weapon element for every element but Neutral; then the Skill Catalysts (#183),
    Force with skill damage, healing and skill power, and Flow with the skill bonuses' other kinds. A Skill Catalyst
    rolls only the receiver's class line's options (skill_jobs)."""
    crafting = (CUSTOM / 'crafting.txt').read_text(encoding='utf-8')
    bonuses = (CUSTOM / 'bonuses.txt').read_text(encoding='utf-8')
    if CATALYST_LOOP not in crafting or SKILL_CATALYSTS not in crafting or SKILL_GROUPS not in bonuses:
        raise SystemExit("crafting.txt's or bonuses.txt's catalysts changed: update catalyst_groups(), CATALYST_LOOP, "
                         "SKILL_CATALYSTS and SKILL_GROUPS to match")
    groups = [[60186 + i, [97 + i, 107 + i, 87 + i]] for i in range(10)]
    groups += [[60196 + i, [37 + 2 * i, 57 + 2 * i, 25 + i] + ([221 + i, 175 + i] if i else [])] for i in range(10)]
    skills, kinds = skill_options(bonuses)
    groups += [[60406, kinds[0] + kinds[1] + skills], [60407, [n for kind in kinds[2:] for n in kind]]]
    return groups


def id_ranges(body, function, subject=r'getarg\(0\)'):
    """The [low, high] ID ranges (inclusive) a function's `<subject> >= <low> && <subject> < <end>` tests accept."""
    code = re.search(r'function\tscript\t%s\t\{(.*?)\n\}' % function, body, re.S)[1]
    return [[int(low), int(end) - (op == '<')]
            for low, op, end in re.findall(r'%s >= (\d+) && %s (<=?) (\d+)' % (subject, subject), code)]


def originals():
    """[copy, original] for each item made as a copy of another (its Original), following copies of copies."""
    items, by_aegis = hunt_build.item_table()
    found = []
    for item_id, item in sorted(items.items()):
        original = item_id
        while items[original].get('Original'):
            original = by_aegis[items[original]['Original']]
        if original != item_id:
            found.append([item_id, original])
    return found


def pull():
    """The Card Remover's card-pulling fee and chances."""
    body = bodies('pull_cards.txt')['Card Remover#camp']
    value = lambda name: int(re.search(rf'\.{name} = (\d+);', body)[1])
    return {'extractRate': value('ExtractRate'), 'safeFactor': value('SafeFactor'), 'crumble': value('CrumbleChance')}


def salvage():
    """The items the Salvager takes, as F_SalvageYield reads them from Loot: its gear bases and charms (ten numbers
    a tier from .CharmFirst, .CharmSlots of them), and its Masterworks and their focused forms, which give twice the
    dust."""
    loot = (CUSTOM / 'loot.txt').read_text(encoding='utf-8')
    first, slots = (int(re.search(r'\.%s = (\d+);' % name, loot)[1]) for name in ('CharmFirst', 'CharmSlots'))
    charms = [first + tier * 10 + slot for tier in range(len(array(loot, 'CharmMinLevel'))) for slot in range(slots)]
    return {'bases': array(loot, 'Bases') + charms, 'masterworks': array(loot, 'Masterworks') + array(loot, 'MwForms')}


def random_gear():
    """What monsters drop at random, a row for each tier of gear and of charms: the levels of the monsters that drop
    it and of the elites, which drop a tier higher (F_LootGear), and the items."""
    loot = (CUSTOM / 'loot.txt').read_text(encoding='utf-8')
    items, _ = hunt_build.item_table()
    bases, chest = salvage()['bases'], array(loot, 'MwMonastery')
    gear = array(loot, 'Bases')
    charms = bases[len(gear):]
    gear += [item_id for item_id in array(loot, 'Masterworks') if item_id not in chest]

    def tier(item_id):
        level, buy = (items[item_id].get(key, 0) for key in ('EquipLevelMin', 'Buy'))
        by_level = sum(level >= start for start in tier_levels())
        return 4 + by_level if by_level else 1 + sum(buy >= price for price in tier_prices())

    rows = []
    for ids, starts in ((gear, array(loot, 'TierMinLevel')), (charms, array(loot, 'CharmMinLevel'))):
        for i, low in enumerate(starts):
            last = i == len(starts) - 1
            rows.append({'low': low, 'high': None if last else starts[i + 1] - 1,
                         'elites': [starts[i - 1], None if last else low - 1] if i else None,
                         'items': [item_id for item_id in ids if tier(item_id) == i + 1]})
    return rows


def unique_rolls():
    """Each unique's rolled bonuses as [option, top of its range], in its option slots' order (uniques.txt's
    .Rolls$, "<option> <min> <max> ...")."""
    uniques = (CUSTOM / 'uniques.txt').read_text(encoding='utf-8')
    return {int(unique): [[option, top] for option, _, top in zip(*[iter(numbers(rolls))] * 3, strict=True)]
            for unique, rolls in re.findall(r'\.Rolls\$\[(\d+)\] = "([\d ]+)";', uniques)}


def refine_bonuses():
    """What refining adds by refine level 0 to 20, in hundredths: 'armor' DEF, and by weapon level 1 to 5 'weapon'
    ATK and 'weaponRandom', the most a hit adds on top of it past refine.yml's safe level for that weapon level
    (db/re/refine.yml)."""
    groups = {group['Group']: group['Levels'] for group in
              yaml.safe_load((ROOT / 'db/re/refine.yml').read_text(encoding='utf-8'))['Body']}

    def by_level(levels, key):
        values = {row['Level']: row.get(key, 0) for row in levels['RefineLevels']}
        return [values.get(level, 0) for level in range(21)]
    weapons = sorted(groups['Weapon'], key=lambda levels: levels['Level'])
    return {'armor': by_level(groups['Armor'][0], 'Bonus'),
            'weapon': [by_level(levels, 'Bonus') for levels in weapons],
            'weaponRandom': [by_level(levels, 'RandomBonus') for levels in weapons]}


def refine_scaled_types():
    """The bonus names (bStr and so on) whose amount refining scales, as src/map/script.cpp's script_refine_scaled
    lists their SP_ types: (one-argument bonuses, bonus2 with the amount last, bonus2 with the amount first)."""
    code = (ROOT / 'src/map/script.cpp').read_text(encoding='utf-8')
    code = code[code.index('static int32 script_refine_scaled'):]
    names = {sp: name for name, sp in re.findall(r'export_constant2\("(b\w+)",\s*(SP_\w+)\)',
                                                 (ROOT / 'src/map/script_constants.hpp').read_text(encoding='utf-8'))}
    def types(var):
        listed = re.search(r'unordered_set<int32> %s = \{([^}]*)\}' % var, code)[1]
        return {names[sp] for sp in re.findall(r'SP_\w+', listed)}
    return types('one'), types('two'), types('two_first')


def scaled_amount(match, scaled):
    """The amount argument of a bonus or bonus2 call (SCALED's match) when refining scales it, else None."""
    one, two, two_first = scaled
    count, name, args = match[1], match[2], [arg.strip() for arg in match[3].split(',')]
    if not count:
        return args[0] if name in one else None
    return args[0] if name in two_first else args[-1] if name in two else None


NUMBER = re.compile(r'(?<![\w.])-?\d+(?![\w.])')


def bonus_amounts(code, scaled):
    """(raised, others): the amounts that the bonus calls in code give, outright or for each refine level or charge, that
    refining raises, and the numbers of its other bonus calls."""
    raised, others = set(), set()
    for m in SCALED.finditer(code):
        amount = re.sub(r'^(-?)(?:(\d+)\*)?(?:getrefine\(\)|@charge\d+)$', lambda each: each[1] + (each[2] or '1'),
                        scaled_amount(m, scaled) or '')
        if re.fullmatch(r'-?\d+', amount):
            kind = album_bonuses.KIND.get((m[2], bool(m[1])))
            raised.add(abs(int(amount)) // (kind[3] if kind else 1))
        else:
            # A cooldown is in milliseconds, but its description gives seconds.
            unit = 1000 if m[2] == 'bSkillCooldown' else 1
            others.update(abs(int(n)) // unit for n in NUMBER.findall(m[3]))
    return raised, others


def script_amounts(scaled):
    """{item ID: (raised, others)}, as bonus_amounts gives them, for the timed bonuses that npc/custom's scripts give for
    it: those in what they run under isequipped(<ID>), such as a unique's kill effects, and in its case in uniques.txt's
    F_UniqueEvent, which its autobonus calls. Refining raises only the ones that start with F_Grows."""
    found = {}
    def add(ids, code):
        raised, others = bonus_amounts(code, scaled)
        if '"F_Grows"' not in code or 'norefinescale' in code:
            raised, others = set(), raised | others
        for item_id in ids:
            sets = found.setdefault(item_id, (set(), set()))
            sets[0].update(raised)
            sets[1].update(others)
    for path in CUSTOM.glob('*.txt'):
        text = path.read_text(encoding='utf-8', errors='replace')
        for m in re.finditer(r'isequipped\(([\d, ]+)\)', text):
            rest = text[m.end():text.index('\n', m.end())]
            if rest.rstrip().endswith('{'):
                # The block the condition opens, to its matching brace (bonus_script strings' braces pair up too).
                start = end = m.end() + rest.rindex('{')
                depth = 0
                while True:
                    depth += {'{': 1, '}': -1}.get(text[end], 0)
                    end += 1
                    if not depth:
                        break
                add(numbers(m[1].replace(',', ' ')), text[start:end])
            else:
                add(numbers(m[1].replace(',', ' ')), text[m.end():text.index(';', m.end())])
        # Some run under a variable that holds what isequipped gave, such as the Warlord's Ring's aura.
        for item_id, code in re.findall(r'callfunc\("F_Grows", (\d+)\) \+ ("(?:\\.|[^"\\])*")', text):
            add([int(item_id)], f'"F_Grows" {code}')
    event = re.search(r'function\tscript\tF_UniqueEvent\t\{(.*?)\n\}', (CUSTOM / 'uniques.txt').read_text(
        encoding='utf-8'), re.S)[1]
    # Each case's code, from its labels (several can share one) to the next label.
    for labels, code in re.findall(r'((?:^\tcase \d+:[^\n]*\n)+)(.*?)(?=^\tcase \d+:|\Z)', event, re.S | re.M):
        add([int(n) for n in re.findall(r'case (\d+):', labels)], code)
    return found


def refine_scaling(scales):
    """The rolled options whose amount refining raises (their script's getrandomoptinfo amount scales, or a script
    adds them up with F_EquippedBonus, which scales the same), and for each item in the ID ranges `scales`, the amounts
    its bonuses give (bonus_amounts, script_amounts) that refining or its rank raises, in two parts: those nothing else
    gives, and those that a bonus they don't raise also gives. A set piece's bonuses after its norefinescale are the
    set's."""
    scaled = refine_scaled_types()
    scripted = script_amounts(scaled)
    options = []
    for entry in yaml.safe_load((ROOT / 'db/import/item_randomopt_db.yml').read_text(encoding='utf-8'))['Body']:
        if any('getrandomoptinfo' in (scaled_amount(m, scaled) or '') for m in SCALED.finditer(entry['Script'])):
            options.append(entry['Id'])
    loot = (CUSTOM / 'loot.txt').read_text(encoding='utf-8')
    options += [int(n) for n in re.findall(r'callfunc\("F_EquippedBonus", (\d+)\)', loot)]
    items, _ = hunt_build.item_table()
    uniques, shared = {}, {}
    for item_id, item in sorted(items.items()):
        if not any(low <= item_id <= high for low, high in scales) or not item.get('Script'):
            continue
        amounts, others = bonus_amounts(item['Script'].split('norefinescale;')[0], scaled)
        raised, fixed = scripted.get(item_id, ((), ()))
        worked_out = SCRIPT_SCALED.get(item_id, ())
        amounts.update(raised, worked_out)
        others = (others | set(fixed)) - set(worked_out)
        if amounts - others:
            uniques[str(item_id)] = sorted(amounts - others)
        if amounts & others:
            shared[str(item_id)] = sorted(amounts & others)
    return sorted(set(options)), uniques, shared


def render():
    crafting = bodies('crafting.txt')
    script = (CUSTOM / 'crafting.txt').read_text(encoding='utf-8')
    sockets = bodies('sockets.txt')['Sockets']
    refiner = bodies('refiner.txt')['Refiner#camp']
    salvager, essences, exchange = crafting['Salvager#camp'], crafting['Essences#camp'], crafting['Shard Exchange#camp']
    artificer = crafting['Artificer#camp']
    shards = array(artificer, '@shards')
    scales = id_ranges((CUSTOM / 'bonuses.txt').read_text(encoding='utf-8'), 'F_RefineScales', r'\.@id')
    sets = id_ranges((CUSTOM / 'bonuses.txt').read_text(encoding='utf-8'), 'F_RankBonus', r'\.@id')
    scaled_options, scaled_amounts, shared_amounts = refine_scaling(scales + sets)
    lines, skill_options_of = skill_jobs()
    data = {
        'materials': {'shards': shards, 'dust': int(re.search(r'\.Dust = (\d+);', salvager)[1]),
                      'essences': array(essences, 'Essence'), 'stones': array(refiner, 'Stones'),
                      'seal': int(re.search(r'\.Seal = (\d+);', refiner)[1])},
        'families': families(),
        'tierPrices': tier_prices(),
        'tierLevels': tier_levels(),
        'steps': [{key.lower(): value for key, value in step.items()} for step in
                  yaml.safe_load((ROOT / 'db/gear_steps.yml').read_text(encoding='utf-8'))['Body']],
        'reforged': array(bodies('uniques.txt')['Uniques'], 'Reforge'),
        'rollLevels': array(function_body('F_RollTier'), '@top'),
        'catalysts': catalyst_groups(),
        'skillLines': lines,
        'skillOptions': skill_options_of,
        'offering': {'options': numbers(re.search(r'\.Group\$\[\d+\] = "([\d ]+)";', artificer)[1]),
                     'prices': array(artificer, 'OfferPrice')[1:]},
        'lockPrices': array(re.search(r'function\tscript\tF_LockPrice\t\{(.*?)\n\}', script, re.S)[1],
                            '@lockprice')[1:],
        # Moving a bonus costs this many first locks, and this much Shard Dust per item tier.
        'move': {'locks': int(re.search(r'"F_IsEndgame", getarg\(0\)\) \? \.@price : \.@price \* (\d+);', script)[1]),
                 'dust': int(re.search(r'\? 0 : callfunc\("F_ItemTier", getarg\(0\), getarg\(1\)\) \* (\d+);',
                                       script)[1])},
        # Each rank of a unique takes this much Shard Dust for each of its tier and rank.
        'rankDust': int(re.search(r'(\d+) \* \$@LootGear', function_body('F_RankDust', 'collections.txt'))[1]),
        # What takes a spare unique's place, and how many for each of its tier and rank
        'rankKnots': [int(re.search(r'F_Take\((\d+), \.@knots\)', function_body('F_RankUp', 'collections.txt'))[1]),
                      int(re.search(r'\? (\d+) \* \$@LootGear', function_body('F_RankKnots', 'collections.txt'))[1])],
        'refine': {'chance': array(refiner, 'Chance'), 'stoneTier': array(refiner, 'StoneTier'),
                   'stoneCount': array(refiner, 'StoneCount'), 'bonus': refine_bonuses(),
                   'scales': scales, 'options': scaled_options, 'amounts': scaled_amounts,
                   'shared': shared_amounts,
                   'pity': int(re.search(r'\.Pity = (\d+);', refiner)[1]),
                   'bandTier': int(re.search(r'\.BandTier = (\d+);', refiner)[1]),
                   'stoneLevel': array(refiner, 'StoneLevel'),
                   'stoneMarks': int(re.search(r'\.StoneMarks = (\d+);', refiner)[1]),
                   'dust': array(refiner, 'DustPrice') + [int(re.search(r'\.SealDust = (\d+);', refiner)[1])],
                   'fee': int(re.search(r'\.Fee = (\d+);', refiner)[1]),
                   'safe': int(re.search(r'\.Safe = (\d+);', refiner)[1])},
        'fixedPower': id_ranges(script, 'F_FixedPower'),
        'essenceBonuses': array(essences, 'Option'),
        'corruptions': id_ranges(script, 'F_IsCorrupted')[0],
        'uniqueRolls': unique_rolls(),
        'uniques': [int(n) - i for i, n in enumerate(
            re.search(r'if \(\.@item >= (\d+) && \.@item < (\d+)[^\n]*\)\s*callfunc "F_RollUnique"', script).groups())],
        'socketable': array(sockets, 'From'),
        'dustPrices': [list(pair) for pair in
                       zip(array(salvager, 'Shards'), array(salvager, 'ShardPrice'), strict=True)],
        'tradeUp': {'line': array(exchange, 'Line'), 'cost': int(re.search(r'\.Cost = (\d+);', exchange)[1])},
        'tradeMost': int(re.search(r'F_WebTradeMost\t\{\s*return (\d+);', script)[1]),
        'pull': pull(),
        'salvage': salvage(),
        'randomGear': random_gear(),
        'originals': originals(),
    }
    return json.dumps(data, separators=(',', ':')) + '\n'


def main():
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    data = json.loads(OUT.read_text(encoding='utf-8'))
    print('%d families, %d catalysts, %d materials' % (len(data['families']), len(data['catalysts']),
                                                       sum(len(v) if isinstance(v, list) else 1
                                                           for v in data['materials'].values())))


if __name__ == '__main__':
    main()
