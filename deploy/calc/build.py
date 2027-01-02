"""Writes portal/src/calc/game.json, the game data the damage calculator reads (PROGRESSION.md, phase 1): every
equipment, card and ammo item with its script, every monster's combat stats, every skill's timings and flags, each
job's HP, SP, stat bonuses, base ASPD, class IDs and skill tree with its prerequisites and earlier jobs, the refine,
size, element and status point tables, each monster's card drops, the battle settings the formulas read, the EAJ_
script constants, loot.txt's drop settings with each unique's skills and droppers, the
Refiner's, Shard Broker's and Cash Shop's prices, what else pays Marks, and the custom maps' spawns. Each comes from
db/re with the server's db/import entries merged on top, field by field, as rAthena merges a YAML import, and
conf/battle with conf/import/battle_conf.txt over it.

python deploy/calc/build.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from mobs import DROPS, merged_drops  # noqa: E402

OUT = ROOT / 'portal/src/calc/game.json'
Loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

# The battle settings the calculator and the pace simulation read.
BATTLE_SETTINGS = ('max_aspd', 'max_third_aspd', 'max_extended_aspd', 'max_summoner_aspd', 'item_rate_equip',
                   'item_rate_equip_boss', 'item_rate_equip_mvp', 'item_rate_card', 'agi_penalty_count',
                   'agi_penalty_num', 'elite_chance', 'elite_minion_min', 'elite_minion_max', 'max_res_mres_ignored',
                   'trait_points_job_change')

# What each hit of a field monster's attack skill deals: % of ATK (MATK for magic) at level 1, and what each further
# level adds (calculateSkillRatio in src/map/skills). The build stops at an attack that isn't here.
MONSTER_ATTACKS = {
    **dict.fromkeys(('NPC_STUNATTACK', 'NPC_POISON', 'NPC_CURSEATTACK', 'NPC_BLINDATTACK', 'NPC_SLEEPATTACK',
                     'NPC_SILENCEATTACK', 'NPC_PETRIFYATTACK', 'NPC_CRITICALSLASH', 'NPC_ARMORBRAKE', 'NPC_BLEEDING',
                     'NPC_RANGEATTACK', 'NPC_GUIDEDATTACK', 'NPC_DARKBREATH', 'NPC_MENTALBREAKER', 'MG_FIREBOLT',
                     'MG_COLDBOLT', 'MG_LIGHTNINGBOLT', 'MG_THUNDERSTORM', 'MG_SOULSTRIKE', 'NPC_DARKSTRIKE',
                     'WZ_JUPITEL', 'TF_THROWSTONE'), (100, 0)),
    **dict.fromkeys(('NPC_WATERATTACK', 'NPC_GROUNDATTACK', 'NPC_FIREATTACK', 'NPC_WINDATTACK', 'NPC_POISONATTACK',
                     'NPC_HOLYATTACK', 'NPC_DARKNESSATTACK', 'NPC_TELEKINESISATTACK', 'NPC_UNDEADATTACK',
                     'NPC_BLOODDRAIN', 'NPC_FIREBREATH', 'NPC_ICEBREATH', 'NPC_THUNDERBREATH',
                     'NPC_ACIDBREATH'), (100, 100)),
    'NPC_PIERCINGATT': (75, 0), 'NPC_COMBOATTACK': (125, 25), 'NPC_ENERGYDRAIN': (200, 100),
    'NPC_SPLASHATTACK': (100, 0),
    'MG_FROSTDIVER': (110, 10), 'MG_FIREBALL': (160, 20), 'MG_FIREWALL': (50, 0), 'WZ_WATERBALL': (130, 30),
    'WZ_METEOR': (125, 0), 'WZ_EARTHSPIKE': (200, 0), 'WZ_STORMGUST': (120, 50), 'WZ_VERMILION': (100, 20),
    'WZ_FROSTNOVA': (110, 10), 'WZ_SIGHTRASHER': (120, 20), 'AL_HOLYLIGHT': (125, 0), 'AC_DOUBLE': (100, 10),
    'AC_SHOWER': (160, 10), 'SM_BASH': (130, 30), 'SM_MAGNUM': (120, 20), 'KN_BOWLINGBASH': (140, 40),
    'KN_SPEARBOOMERANG': (150, 50), 'KN_SPEARSTAB': (120, 20), 'CR_SHIELDBOOMERANG': (80, 80), 'WZ_HEAVENDRIVE': (125, 0),
    'CR_SHIELDCHARGE': (120, 20), 'CR_HOLYCROSS': (135, 35), 'AS_GRIMTOOTH': (120, 20), 'MC_MAMMONITE': (150, 50),
    'TF_SPRINKLESAND': (130, 0), 'MC_CARTREVOLUTION': (250, 0),
}
# A monster's Water Ball turns each cell around it into a ball, at levels 1 to 5; skill_db lists one hit.
WATER_BALLS = (1, 9, 9, 25, 25)
# Deals the HP left to whoever hurt the Smugglers' Mine, which sits still and takes 2 seconds: the power window's limits
# leave it out (PROGRESSION.md).
UNRATED_ATTACKS = {'NPC_SELFDESTRUCTION'}

# Nested fields that rAthena merges key by key when an import entry names an existing ID; every other field is
# replaced whole.
MERGED_FIELDS = {'Jobs', 'Classes', 'Locations', 'Flags', 'Modes', 'Trade', 'NoUse', 'Delay', 'Stack'}


def body(path):
    if not path.exists():
        return []
    return (yaml.load(path.read_text(encoding='utf-8'), Loader=Loader) or {}).get('Body') or []


def merged(files, key='Id'):
    entries = {}
    for path in files:
        for entry in body(ROOT / path):
            old = entries.get(entry[key])
            if old is None:
                entries[entry[key]] = dict(entry)
                continue
            for field, value in entry.items():
                if field in MERGED_FIELDS and isinstance(value, dict) and isinstance(old.get(field), dict):
                    old[field] = {**old[field], **value}
                elif field in DROPS:
                    old[field] = merged_drops(old.get(field), value)
                else:
                    old[field] = value
    return entries


def per_level(value, field='Value'):
    """A skill_db field that is either one value or a list of {Level, <field>}: as a list indexed by level - 1."""
    if value is None:
        return [0]
    if not isinstance(value, list):
        return [value]
    levels = {entry['Level']: entry.get(field, 0) for entry in value}
    out = []
    for level in range(1, max(levels) + 1):
        # A level the list skips keeps the value of the level below it.
        out.append(levels.get(level, out[-1] if out else 0))
    return out


def flags(value):
    return sorted(key for key, on in (value or {}).items() if on)


def items():
    out = []
    files = ['db/re/item_db_equip.yml', 'db/re/item_db_etc.yml', 'db/re/item_db_usable.yml', 'db/import/item_db.yml']
    for item in merged(files).values():
        # rAthena reads Type without regard to case, and the import file writes ShadowGear.
        kind = {'weapon': 'Weapon', 'armor': 'Armor', 'card': 'Card', 'ammo': 'Ammo',
                'shadowgear': 'Shadowgear'}.get(item.get('Type', 'Etc').lower())
        if kind is None:
            continue
        entry = {'id': item['Id'], 'aegis': item['AegisName'], 'name': item.get('Name', item['AegisName']),
                 'type': kind}
        for source, target in (('SubType', 'subType'), ('Attack', 'atk'), ('MagicAttack', 'matk'),
                               ('Defense', 'def'), ('WeaponLevel', 'weaponLevel'), ('ArmorLevel', 'armorLevel'),
                               ('Slots', 'slots'), ('EquipLevelMin', 'equipLevel'), ('Weight', 'weight'),
                               ('Range', 'range'), ('Script', 'script'),
                               ('Original', 'original')):
            if item.get(source) not in (None, '', 0):
                entry[target] = item[source].strip() if isinstance(item[source], str) else item[source]
        if item.get('Locations'):
            entry['locations'] = flags(item['Locations'])
        if item.get('Jobs'):
            entry['jobs'] = flags(item['Jobs'])
        out.append(entry)
    return sorted(out, key=lambda entry: entry['id'])


def guided_attacks():
    """{monster: milliseconds between its Guided Attacks}, the danger pass's undodgeable swing (PROGRESSION.md)."""
    lines = (ROOT / 'db/import/mob_skill_db.txt').read_text(encoding='utf-8').splitlines()
    rows = (line.split(',') for line in lines if not line.startswith('//'))
    return {int(row[0]): int(row[7]) for row in rows if len(row) > 7 and row[3] == '172'}


def field_attacks():
    """{monster: its attack skills at their highest level}, for the ordinary monsters of the acts' maps."""
    mobs = merged(['db/re/mob_db.yml', 'db/import/mob_db.yml'])
    field = {spawn['mob'] for spawn in spawns() if re.match(r'a[1-6]_(?!rift)', spawn['map'])
             and mobs[spawn['mob']].get('Class') != 'Boss'}
    entries = merged(['db/re/skill_db.yml', 'db/import/skill_db.yml'])
    levels = {mob: {} for mob in sorted(field)}
    for path in ('db/re/mob_skill_db.txt', 'db/import/mob_skill_db.txt'):
        for line in (ROOT / path).read_text(encoding='utf-8').splitlines():
            cols = line.split(',')
            if not cols[0].isdigit() or int(cols[0]) not in field:
                continue
            uses = levels[int(cols[0])]
            if cols[1] == 'clear':
                uses.clear()  # the import replaces the monster's official skills
            else:
                uses[int(cols[3])] = max(uses.get(int(cols[3]), 0), int(cols[4]))
    out = {}
    for mob, skill_id, level in ((mob, *use) for mob, uses in levels.items() for use in sorted(uses.items())):
        skill = entries[skill_id]
        if skill['Name'] not in MONSTER_ATTACKS:
            # Brandish Spear damages through its splash, so it's flagged as dealing none.
            if (skill['Name'] not in UNRATED_ATTACKS and skill.get('Type') in ('Weapon', 'Magic', 'Misc')
                    and skill.get('TargetType') in ('Attack', 'Ground', 'Self')
                    and (not skill.get('DamageFlags', {}).get('NoDamage') or skill['Name'] == 'KN_BRANDISHSPEAR')):
                raise ValueError(f'{mobs[mob]["Name"]} uses {skill["Name"]}, which MONSTER_ATTACKS lacks')
            continue
        base, step = MONSTER_ATTACKS[skill['Name']]
        hits = WATER_BALLS if skill['Name'] == 'WZ_WATERBALL' else per_level(skill.get('HitCount', 1), 'Count')
        element = per_level(skill.get('Element', 'Neutral'), 'Element')[0]
        out.setdefault(mob, []).append({
            'skill': skill['Name'], 'level': level, 'ratio': base + step * (level - 1),
            # A negative count only splits the damage.
            'hits': max(1, hits[min(level, len(hits)) - 1]), 'magic': skill['Type'] == 'Magic',
            'ignoreDef': skill.get('DamageFlags', {}).get('IgnoreDefense', False),
            'critical': skill['Name'] == 'NPC_CRITICALSLASH',
            'element': 'Neutral' if element == 'Weapon' else element})
    return out


def monsters(card_ids):
    out = []
    guided = guided_attacks()
    attacks = field_attacks()
    keep = (('Level', 'level'), ('Hp', 'hp'), ('Attack', 'atk'), ('Attack2', 'matk'), ('Defense', 'def'),
            ('MagicDefense', 'mdef'), ('Resistance', 'res'), ('MagicResistance', 'mres'), ('Str', 'str'),
            ('Agi', 'agi'), ('Vit', 'vit'), ('Int', 'int'), ('Dex', 'dex'), ('Luk', 'luk'),
            ('AttackRange', 'range'), ('AttackDelay', 'attackDelay'), ('DamageTaken', 'damageTaken'))
    for mob in merged(['db/re/mob_db.yml', 'db/import/mob_db.yml']).values():
        entry = {'id': mob['Id'], 'aegis': mob['AegisName'], 'name': mob.get('Name', mob['AegisName']),
                 'size': mob.get('Size', 'Small'), 'race': mob.get('Race', 'Formless'),
                 'element': mob.get('Element', 'Neutral'), 'elementLevel': mob.get('ElementLevel', 1),
                 'class': mob.get('Class', 'Normal')}
        for source, target in keep:
            if mob.get(source):
                entry[target] = mob[source]
        if mob.get('RaceGroups'):
            entry['raceGroups'] = flags(mob['RaceGroups'])
        if mob.get('Modes'):
            entry['modes'] = flags(mob['Modes'])
        if mob.get('MvpExp'):
            entry['mvp'] = True
        if mob['Id'] in guided:
            entry['guidedDelay'] = guided[mob['Id']]
        if mob['Id'] in attacks:
            entry['attacks'] = attacks[mob['Id']]
        cards = [{'item': card_ids[drop['Item']], 'rate': drop['Rate']} for drop in mob.get('Drops') or []
                 if drop['Item'] in card_ids]
        if cards:
            entry['cards'] = cards
        out.append(entry)
    return sorted(out, key=lambda entry: entry['id'])


def skills(item_ids):
    out = []
    for skill in merged(['db/re/skill_db.yml', 'db/import/skill_db.yml']).values():
        entry = {'id': skill['Id'], 'name': skill['Name'], 'description': skill.get('Description', skill['Name']),
                 'maxLevel': skill.get('MaxLevel', 1), 'type': skill.get('Type', 'None'),
                 'target': skill.get('TargetType', 'Passive')}
        for source, target in (('HitCount', 'hits'), ('Element', 'element'), ('Range', 'range'), ('CastTime', 'cast'),
                               ('FixedCastTime', 'fixedCast'), ('AfterCastActDelay', 'delay'), ('Cooldown', 'cooldown')):
            if skill.get(source) is not None:
                values = per_level(skill[source], 'Element' if source == 'Element' else
                                   'Count' if source == 'HitCount' else
                                   'Size' if source == 'Range' else 'Time')
                entry[target] = values[0] if len(set(map(str, values))) == 1 else values
        for source, target in (('DamageFlags', 'damageFlags'), ('Flags', 'flags')):
            if skill.get(source):
                entry[target] = flags(skill[source])
        requires = skill.get('Requires') or {}
        if requires.get('SpCost') is not None:
            costs = per_level(requires['SpCost'], 'Amount')
            entry['sp'] = costs[0] if len(set(costs)) == 1 else costs
        if requires.get('ApCost') is not None:
            costs = per_level(requires['ApCost'], 'Amount')
            entry['ap'] = costs[0] if len(set(costs)) == 1 else costs
        if requires.get('Weapon'):
            entry['weapons'] = flags(requires['Weapon'])
        if requires.get('Ammo'):
            entry['ammo'] = flags(requires['Ammo'])
        if requires.get('State'):
            entry['state'] = requires['State']
        if requires.get('ItemCost'):
            entry['items'] = sorted({item_ids[cost['Item']] for cost in requires['ItemCost']})
        unit = skill.get('Unit') or {}
        interval, lasts = unit.get('Interval', 0), per_level(skill.get('Duration1', 0), 'Time')
        if unit.get('Flag', {}).get('NoFootSet'):
            entry['noFootSet'] = True
        if 0 < interval < max(lasts):
            entry.update(interval=interval, lasts=lasts[0] if len(set(lasts)) == 1 else lasts)
        out.append(entry)
    return sorted(out, key=lambda entry: entry['id'])


def job_ids():
    """{'Rune_Knight': 4054, ...} from the e_job enum, in the names the YAML databases use."""
    ids = {}
    value = -1
    text = (ROOT / 'src/common/mmo.hpp').read_text(encoding='utf-8')
    enum = text[text.index('enum e_job {'):]
    enum = enum[:enum.index('};')]
    for name, explicit in re.findall(r'^\s*JOB_(\w+)\s*(?:=\s*(\d+))?\s*,', enum, re.M):
        value = int(explicit) if explicit else value + 1
        if name.startswith('MAX'):
            continue
        ids[name.title()] = value
    return ids


def class_maps():
    """The map server's class IDs (map.hpp): each JOB_ name's (pc_jobid2mapid), which eaclass() returns, the JOB_
    names each one maps back to, male first (pc_mapid2jobid), and the EAJ_ script constants."""
    header = (ROOT / 'src/map/map.hpp').read_text(encoding='utf-8')
    values = {name: int(value, 16) for name, value in re.findall(r'^#define ((?:JOBL|MAPID)_\w+) (0x[0-9a-f]+)', header,
                                                                  re.M)}
    enum = header[header.index('enum e_mapid'):]
    enum = enum[enum.index('{') + 1:enum.index('};')]
    value = -1
    for name, expression in re.findall(r'^\s*(MAPID_\w+)\s*(?:=\s*([^,]+))?,', enum, re.M):
        if expression:
            value = 0
            for part in expression.split('|'):
                part = part.strip()
                value |= int(part, 0) if part[0].isdigit() else values[part]
        else:
            value += 1
        values[name] = value
    source = (ROOT / 'src/map/pc.cpp').read_text(encoding='utf-8')
    forward = source[source.index('uint64 pc_jobid2mapid('):]
    forward = forward[:forward.index('\n}\n')]
    mapids = {}
    pending = []
    for job, mapid in re.findall(r'case JOB_(\w+):|return (MAPID_\w+);', forward):
        if job:
            pending.append(job)
        else:
            mapids.update({name: values[mapid] for name in pending})
            pending = []
    backward = source[source.index('int32 pc_mapid2jobid('):]
    backward = backward[:backward.index('\n}\n')]
    names = {}
    for mapid, male, female in re.findall(r'case (MAPID_\w+):\s*return (?:sex\s*\?\s*)?JOB_(\w+)(?:\s*:\s*JOB_(\w+))?;',
                                          backward):
        names[values[mapid]] = [male] + ([female] if female else [])
    constants = (ROOT / 'src/map/script_constants.hpp').read_text(encoding='utf-8')
    eaj = {name: values[source_name] for name, source_name in
           re.findall(r'export_constant2\("(EAJL?_\w+)",\s*(\w+)\)', constants)}
    return values, mapids, names, eaj


def base_hp_sp(job, level, mapid, values):
    """JobDatabase::calc_basehp and calc_basesp (pc.cpp) on renewal, for a level its job_stats table leaves out."""
    hp = 35 + level * job.get('hpIncrease', 500) // 100
    sp = 10 + level * job.get('spIncrease', 100) // 100
    for i in range(2, level + 1):
        hp += int(job.get('hpFactor', 0) / 100 * i + 0.5)
        sp += int(job.get('spFactor', 0) / 100 * i + 0.5)
    first, second = mapid & values['MAPID_FIRSTMASK'], mapid & values['MAPID_SECONDMASK']
    if first == values['MAPID_SUMMONER']:
        hp += int(hp / 2 + 0.5)
        sp += int(sp / 2 + 0.5)
    elif second == values['MAPID_SUPER_NOVICE']:
        hp += 2000 * (level >= 99) + 2000 * (level >= 150)
    if first == values['MAPID_NINJA']:
        sp = sp - 22 if level >= 10 else 11 + 3 * level
    elif first == values['MAPID_GUNSLINGER']:
        sp = sp - 18 if level >= 10 else 9 + 3 * level
    return hp, sp


def jobs():
    ids = {name.upper(): job_id for name, job_id in job_ids().items()}
    stats = {}
    for path in ('db/re/job_stats.yml', 'db/re/job_basepoints.yml', 'db/import/job_stats.yml',
                 'db/import/job_basepoints.yml'):
        for entry in body(ROOT / path):
            for name in flags(entry.get('Jobs')):
                job = stats.setdefault(name, {})
                if entry.get('BonusStats'):
                    job['bonus'] = [{k.lower(): v for k, v in step.items()} for step in entry['BonusStats']]
                for source, target in (('BaseHp', 'hp'), ('BaseSp', 'sp')):
                    if entry.get(source):
                        values = {step['Level']: step[source[4:]] for step in entry[source]}
                        old = job.get(target, [])
                        top = max(values)
                        job[target] = [values.get(level, old[level - 1] if level <= len(old) else 0)
                                       for level in range(1, max(top, len(old)) + 1)]
                for source, target in (('MaxBaseLevel', 'maxBaseLevel'), ('MaxJobLevel', 'maxJobLevel'),
                                       ('HpFactor', 'hpFactor'), ('HpIncrease', 'hpIncrease'),
                                       ('SpFactor', 'spFactor'), ('SpIncrease', 'spIncrease')):
                    if entry.get(source):
                        job[target] = entry[source]
    own = {}
    own_requires = {}
    inherits = {}
    for path in ('db/re/skill_tree.yml', 'db/import/skill_tree.yml'):
        for entry in body(ROOT / path):
            tree = own.setdefault(entry['Job'], {})
            requires = own_requires.setdefault(entry['Job'], {})
            for skill in entry.get('Tree') or []:
                if skill.get('Exclude'):
                    tree.pop(skill['Name'], None)
                    requires.pop(skill['Name'], None)
                else:
                    tree[skill['Name']] = skill.get('MaxLevel', 1)
                    if skill.get('Requires'):
                        requires[skill['Name']] = {need['Name']: need['Level'] for need in skill['Requires']}
            if entry.get('Inherit'):
                inherits[entry['Job']] = flags(entry['Inherit'])
    for name, tree in own.items():
        learnable = {}
        requires = {}
        for parent in inherits.get(name, []):
            learnable.update(own.get(parent, {}))
            requires.update(own_requires.get(parent, {}))
        learnable.update(tree)
        requires.update(own_requires.get(name, {}))
        # The tree alone spells this job without an underscore.
        job = stats.setdefault('Super_Novice' if name == 'Supernovice' else name, {})
        job['skills'] = learnable
        if requires:
            job['requires'] = requires
        if inherits.get(name):
            job['inherits'] = inherits[name]
    for entry in body(ROOT / 'db/re/job_aspd.yml'):
        for name in flags(entry.get('Jobs')):
            stats.setdefault(name, {})['aspd'] = entry['BaseASPD']
    values, mapids, names, _ = class_maps()
    out = []
    for name, job in sorted(stats.items()):
        job_id = ids.get(name.upper())
        mapid = mapids.get(name.upper())
        if job_id is None or mapid is None:
            continue
        # The server fills the levels job_stats leaves out, up to MAX_LEVEL (map.hpp), from the job's factors.
        for target, index in (('hp', 0), ('sp', 1)):
            table = job.get(target, [])
            job[target] = [table[level - 1] if level <= len(table) and table[level - 1]
                           else base_hp_sp(job, level, mapid, values)[index]
                           for level in range(1, max(len(table), 275) + 1)]
        for key in ('hpFactor', 'hpIncrease', 'spFactor', 'spIncrease'):
            job.pop(key, None)
        # BaseJob and BaseClass: the job with the class ID's second or first class part, the one in this job's line
        # where it's a pair such as Bard and Dancer.
        line = {name.upper()} | {parent.upper() for parent in job.get('inherits', [])}
        for key, mask in (('baseJob', 'MAPID_SECONDMASK'), ('baseClass', 'MAPID_FIRSTMASK')):
            choices = names[mapid & values[mask]]
            job[key] = ids[next((choice for choice in choices if choice in line), choices[0])]
        out.append({'id': job_id, 'name': name, 'eaclass': mapid, **job})
    return sorted(out, key=lambda job: job['id'])


def refine():
    out = {}
    for group in body(ROOT / 'db/re/refine.yml'):
        for level in group['Levels']:
            key = f"{group['Group']}{level['Level']}"
            out[key] = [{'bonus': step.get('Bonus', 0), 'random': step.get('RandomBonus', 0)}
                        for step in sorted(level['RefineLevels'], key=lambda step: step['Level'])]
    return out


def size_fix():
    return {entry['Weapon']: [entry.get('Small', 100), entry.get('Medium', 100), entry.get('Large', 100)]
            for entry in merged(['db/size_fix.yml', 'db/re/size_fix.yml', 'db/import/size_fix.yml'], 'Weapon').values()}


def attributes():
    table = {}
    for path in ('db/re/attr_fix.yml', 'db/import/attr_fix.yml'):
        for level in body(ROOT / path):
            rows = table.setdefault(level['Level'], {})
            for attack, row in level.items():
                if attack != 'Level':
                    rows.setdefault(attack, {}).update(row)
    return table


def random_options():
    return {entry['Id']: entry.get('Script', '').strip()
            for entry in merged(['db/re/item_randomopt_db.yml', 'db/import/item_randomopt_db.yml']).values()}


def combos():
    out = []
    for path in ('db/re/item_combos.yml', 'db/import/item_combos.yml'):
        for entry in body(ROOT / path):
            if entry.get('Script'):
                for combo in entry.get('Combos', []):
                    out.append({'items': combo['Combo'], 'script': entry['Script'].strip()})
    return out


def stat_points(key='Points'):
    """The status or trait points a character has by each level."""
    points = {}
    for path in ('db/re/statpoint.yml', 'db/import/statpoint.yml'):
        points.update({entry['Level']: entry.get(key, 0) for entry in body(ROOT / path)})
    return [points[level] for level in sorted(points)]


def battle_settings():
    values = {}
    for path in sorted((ROOT / 'conf/battle').glob('*.conf')) + [ROOT / 'conf/import/battle_conf.txt']:
        if path.exists():
            for name, value in re.findall(r'^(\w+):\s*(\S+)', path.read_text(encoding='utf-8'), re.M):
                values[name] = value
    return {name: int(values[name]) for name in BATTLE_SETTINGS}


def script_settings(path):
    """A script's numeric settings: the arrays and values its OnInit sets."""
    text = (ROOT / path).read_text(encoding='utf-8')
    init = text[text.index('\nOnInit:'):]
    settings = {}
    for name, values in re.findall(r'^\tsetarray \.(\w+),([^;]*);', init, re.M):
        numbers = re.sub(r'//[^\n]*', '', values).replace('\n', ' ').split(',')
        if all(re.fullmatch(r'\s*-?\d+\s*', number) for number in numbers):
            settings[name] = [int(number) for number in numbers]
    for name, value in re.findall(r'^\t\.(\w+) = (-?\d+);', init, re.M):
        settings[name] = int(value)
    return settings, init


def marks():
    """What pays Marks besides the Shard Broker (the bestiary, the card album, the Collector and the card bounties) and
    the album's area sets, each as its regular cards with the monster the card bounties hunt for each."""
    def server_array(path, name):
        text = (ROOT / path).read_text(encoding='utf-8')
        values = re.search(r'setarray \$@%s, ([\d, ]+);|\$@%s = (\d+);' % (name, name), text)
        return [int(value) for value in (values[1] or values[2]).split(',')]

    text = (ROOT / 'npc/custom/album_sets.txt').read_text(encoding='utf-8')
    sets = re.findall(r'callfunc "F_AlbSet", \d+, "[^"]+", "[^"]+", (\d+), \d+, \d+, ([\d,\s]+);', text)
    pairs = [int(n) for n in re.search(r'setarray \.@mob, ([\d,\s]+);', text)[1].split(',')]
    monsters = dict(zip(pairs[::2], pairs[1::2]))
    regulars = [[int(card) for card in cards.split(',')[:int(count)]] for count, cards in sets]
    return {
        'bestiary': {name: server_array('npc/custom/bestiary.txt', variable) for name, variable in (
            ('marks', 'BestMarks'), ('foundAt', 'BestFoundAt'), ('foundMarks', 'BestFoundMarks'),
            ('area', 'BestAreaMarks'))},
        'album': {name: server_array('npc/custom/album.txt', variable) for name, variable in (
            ('card', 'AlbCardMarks'), ('stage', 'AlbStageMarks'), ('tiers', 'AlbMarks'), ('act', 'AlbActMarks'),
            ('spares', 'AlbRankSpares'))},
        'collection': {name: server_array('npc/custom/collections.txt', variable) for name, variable in (
            ('each', 'CollMarks'), ('set', 'CollSetMarks'))},
        'bounties': {name: server_array('npc/custom/card_bounties.txt', variable) for name, variable in (
            ('levels', 'CBMarkLevels'), ('marks', 'CBMarks'), ('killBounties', 'CBElite'),
            ('near', 'CBNear'))},
        # The bounties leave the Rift Collections out, so their cards have no monster here.
        'sets': [[[card, monsters[card]] for card in regular] for regular in regulars if regular[0] in monsters],
    }


def loot(aegis_ids):
    """What the pace simulation reads: loot.txt's settings, the exclusive uniques, each spec.py unique's skills, the
    Refiner's and the Shard Broker's settings, the Venture chase uniques, the Ventures' bosses, and the Cash Shop's
    prices."""
    settings, init = script_settings('npc/custom/loot.txt')
    exclusive = sorted(int(item) for item in re.findall(r'^\t\.Exclusive\[(\d+)\] = [12];', init, re.M))
    spec = importlib.util.spec_from_file_location('unique_spec', ROOT / 'deploy/uniques/spec.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    skills = {unique.id: list(unique.skills) for unique in module.UNIQUES if unique.skills}
    venture_chase = sorted({int(item) for path in ('npc/custom/ventures.txt', 'npc/custom/labyrinth.txt')
                            for item in re.findall(r"'Chase = (\d+);", (ROOT / path).read_text(encoding='utf-8'))})
    # The kind of run whose boss each is, as the clear times are logged ('Daily$): the Labyrinth's, whose boss is picked
    # in the run, isn't listed.
    run_bosses = {}
    for run in re.split(r"(?='Daily\$ = )", (ROOT / 'npc/custom/ventures.txt').read_text(encoding='utf-8'))[1:]:
        kind = re.match(r"'Daily\$ = \"(\w+)\"", run)[1]
        for bosses in re.findall(r"'BossId = (\d+);|setarray 'FinalId, ([\d, ]+);", run):
            run_bosses.update({int(boss): kind for boss in ''.join(bosses).split(',')})
    cash = {}
    for tab in body(ROOT / 'db/import/item_cash.yml'):
        for entry in tab.get('Items') or []:
            if entry['Item'] in aegis_ids:
                cash[aegis_ids[entry['Item']]] = entry['Price']
    return {'settings': settings, 'exclusive': exclusive, 'skills': skills, 'ventureChase': venture_chase,
            'refiner': script_settings('npc/custom/refiner.txt')[0], 'broker': script_settings('npc/custom/marks.txt')[0],
            'marks': marks(), 'cash': cash, 'runBosses': run_bosses}


def spawns():
    """Every permanent spawn in the custom maps: the map, monster, how many and the mean respawn delay in ms."""
    line = re.compile(r'^([a-z0-9_]+),\d+,\d+(?:,\d+,\d+)?\t(?:boss_)?monster\t[^\t]+\t(\d+),(\d+)(?:,(\d+))?(?:,(\d+))?',
                      re.M)
    out = []
    for path in sorted((ROOT / 'npc/custom').glob('*.txt')):
        for map_name, mob, count, delay, variance in line.findall(path.read_text(encoding='utf-8')):
            out.append({'map': map_name, 'mob': int(mob), 'count': int(count),
                        'delay': int(delay or 0) + int(variance or 0) // 2})
    return out


def unique_drops(uniques):
    """The monsters whose drop lists hold each of the uniques, and their raw rates (out of 10000)."""
    aegis = {}
    for item in merged(['db/re/item_db_equip.yml', 'db/import/item_db.yml']).values():
        if item['Id'] in uniques:
            aegis[item['AegisName']] = item['Id']
    out = {}
    for mob in merged(['db/re/mob_db.yml', 'db/import/mob_db.yml']).values():
        for drop in mob.get('Drops') or []:
            if drop['Item'] in aegis:
                out.setdefault(aegis[drop['Item']], []).append({'mob': mob['Id'], 'rate': drop['Rate']})
    return out


def gear_steps():
    """The third-class bands' gear steps, in order: the % each adds to base stats and to uniques' own bonuses, how far
    its affix ranges lie from tier 5's to tier 6's, and what a re-forge into it takes."""
    return [{key.lower(): value for key, value in step.items()} for step in body(ROOT / 'db/gear_steps.yml')]


def material_names(ids):
    """The names of loot's etc items (shards, stones, seals, dust), which items() leaves out."""
    return {item['Id']: item.get('Name', item['AegisName']) for item in merged(['db/re/item_db_etc.yml',
            'db/re/item_db_usable.yml', 'db/import/item_db.yml']).values() if item['Id'] in ids}


def main():
    item_list = items()
    card_ids = {item['aegis']: item['id'] for item in item_list if item['type'] == 'Card'}
    loot_data = loot({item['aegis']: item['id'] for item in item_list})
    item_ids = {item['AegisName']: item['Id'] for item in merged(['db/re/item_db_equip.yml', 'db/re/item_db_etc.yml',
                'db/re/item_db_usable.yml', 'db/import/item_db.yml']).values()}
    settings = loot_data['settings']
    loot_data['drops'] = unique_drops(set(settings['Uniques']))
    loot_data['names'] = material_names(set(settings['Supplies'] + settings['RefineStones'] + settings['BandStones'] +
                                            [settings['SealItem'], 60006]))
    data = {'items': item_list, 'monsters': monsters(card_ids), 'skills': skills(item_ids), 'jobs': jobs(),
            'refine': refine(), 'sizeFix': size_fix(), 'attributes': attributes(), 'options': random_options(),
            'combos': combos(), 'statPoints': stat_points(),
            'traitPoints': stat_points('TraitPoints'), 'battle': battle_settings(), 'loot': loot_data,
            'gearSteps': gear_steps(), 'spawns': spawns(), 'scriptConstants': class_maps()[3]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, separators=(',', ':'), ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Wrote {OUT.relative_to(ROOT)}: ' + ', '.join(f'{len(v)} {k}' for k, v in data.items()))


if __name__ == '__main__':
    main()
