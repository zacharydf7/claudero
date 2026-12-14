"""Brings renewal's monsters and items to this pre-renewal server (#108). The client already has their art and item
text, so only the server needs them. It writes:

- db/import/mob_db_renewal.yml: every monster in db/re/mob_db.yml that pre-renewal lacks, with its stats converted
  to pre-renewal's scale. Its level is capped at 99, and each stat is a typical pre-renewal monster's at that level
  times the monster's stat over a typical renewal monster's at its own level, normal monsters against normal ones
  and MVPs against MVPs, so a boss stays a boss and fodder stays fodder. Element, race, size, speed, AI and
  modes are kept. No drops: content that uses one gives it its own stats and loot in db/import/mob_db.yml.
- db/import/item_db_renewal.yml: every item in db/re/item_db_*.yml that pre-renewal lacks, as written but for its
  level requirement, capped at 99, and its weapon or armor level and DEF, capped at pre-renewal's highest. Nothing
  drops them.
- The renewal monsters' skills in db/import/mob_skill_db.txt, between the BEGIN and END lines below, for the skills
  pre-renewal has.

db/mob_db.yml and db/item_db.yml load the two files before db/import's own, so a monster or item of ours with the same
number wins; ours are left out here too, as are renewal entries whose AegisName one of ours already uses. The portal's
Database and Hunt planner read only db/pre-re and db/import's own files, so these stay off them until content uses
one (copy it into db/import/mob_db.yml or item_db.yml then).

Rerun it after updating db/re, from anywhere:
python deploy/renewal/build.py
"""
import re
import statistics
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
MOB_OUT = ROOT / 'db/import/mob_db_renewal.yml'
ITEM_OUT = ROOT / 'db/import/item_db_renewal.yml'
SKILL_FILE = ROOT / 'db/import/mob_skill_db.txt'
BEGIN = '// BEGIN renewal monsters: written by deploy/renewal/build.py (#108). Don\'t edit; rerun the script.'
END = '// END renewal monsters'

LEVEL_CAP = 99
# Pre-renewal's top weapon and armor levels, and its largest item DEF (DEFTYPE_MAX in src/config/const.hpp).
ITEM_CAPS = {'WeaponLevel': 4, 'ArmorLevel': 1, 'Defense': 127}
DEFENSE_CAP = 90    # pre-renewal DEF and MDEF are percentages: 99 shrugs off nearly everything
STAT_CAP = 200
RATIO_RANGE = (0.2, 5)    # how far one stat may stray from its group's typical value
# How many levels either side a typical monster's stats are taken over, by group.
SPAN = {'normal': 4, 'mvp': 15}
MIN_NEAR = 10       # how many monsters those levels need for a typical one
# What the server gives a stat a monster's entry leaves out (mob.cpp); any other is 0.
DEFAULTS = dict.fromkeys(('Hp', 'Str', 'Agi', 'Vit', 'Int', 'Dex', 'Luk'), 1)
SCALED = ('Hp', 'Attack', 'Defense', 'MagicDefense', 'Str', 'Agi', 'Vit', 'Int', 'Dex', 'Luk', 'BaseExp', 'JobExp')
# Kept as renewal has them; anything not listed, such as SP and drops, is left out.
KEPT = ('AttackRange', 'SkillRange', 'ChaseRange', 'Size', 'Race', 'RaceGroups', 'Element', 'ElementLevel',
        'WalkSpeed', 'AttackDelay', 'AttackMotion', 'ClientAttackMotion', 'DamageMotion', 'DamageTaken', 'Ai', 'Class',
        'Modes')
ITEM_DBS = ('item_db_equip.yml', 'item_db_usable.yml', 'item_db_etc.yml')


def body(path):
    return (yaml.safe_load((ROOT / path).read_text(encoding='utf-8')) or {}).get('Body') or []


def by_id(paths):
    return {entry['Id']: entry for path in paths for entry in body(path)}


def group(mob):
    """MVPs, or everything else. Other bosses are measured against normal monsters: pre-renewal's near level 99 are
    mostly event and quest bosses, too strong to set a typical boss by."""
    return 'mvp' if mob.get('Modes', {}).get('Mvp') else 'normal'


def typical(mobs):
    """{(group, key): {level: the median of that stat among the group's monsters within SPAN levels}}, from MVPs and
    from monsters that aren't bosses, that give EXP (event and siege monsters don't). Levels with fewer than MIN_NEAR
    such monsters are left out, and at() takes the nearest level instead: pre-renewal has too few above level 89."""
    values = {}
    for mob in mobs:
        if (mob.get('Hp', 0) > 1 and (mob.get('BaseExp') or 0) > 0
                and (group(mob) == 'mvp' or mob.get('Class', 'Normal') == 'Normal')):
            for key in SCALED + ('Attack2',):
                levels = values.setdefault((group(mob), key), {})
                levels.setdefault(mob.get('Level', 1), []).append(mob.get(key, 0) or 0)
    table = {}
    for (kind, key), levels in values.items():
        span = SPAN[kind]
        table[kind, key] = {}
        for level in range(1, max(levels) + 1):
            near = [v for lv in range(level - span, level + span + 1) for v in levels.get(lv, [])]
            if len(near) >= MIN_NEAR:
                table[kind, key][level] = statistics.median(near)
    return table


def at(table, level):
    return table[min(table, key=lambda lv: abs(lv - level))]


def convert(mob, pre, ren):
    """The renewal monster as a pre-renewal one, as the module's docstring says."""
    kind, level = group(mob), min(mob.get('Level', 1), LEVEL_CAP)
    out = {'Id': mob['Id'], 'AegisName': mob['AegisName'], 'Name': mob['Name'], 'Level': level}
    for key in SCALED:
        theirs, usual = mob.get(key, DEFAULTS.get(key, 0)), at(ren[kind, key], mob.get('Level', 1)) or 1
        ratio = min(max(theirs / usual, RATIO_RANGE[0]), RATIO_RANGE[1])
        out[key] = max(1, round(at(pre[kind, key], level) * ratio)) if theirs else 0   # such as a slave's EXP
    # Renewal's Attack2 is MATK; pre-renewal's is the top of the ATK range, as wide as a typical monster's.
    spread = at(pre[kind, 'Attack2'], level) / max(at(pre[kind, 'Attack'], level), 1)
    out['Attack2'] = max(out['Attack'], round(out['Attack'] * spread))
    for key in ('Defense', 'MagicDefense'):
        out[key] = min(out[key], DEFENSE_CAP)
    for key in ('Str', 'Agi', 'Vit', 'Int', 'Dex', 'Luk'):
        out[key] = min(out[key], STAT_CAP)
    if mob.get('Modes', {}).get('Mvp'):
        out['MvpExp'] = out['BaseExp'] // 2
    out.update((key, mob[key]) for key in KEPT if key in mob)
    if isinstance(out.get('Ai'), int):
        out['Ai'] = '%02d' % out['Ai']   # yaml reads "04" as 4, and the server knows AIs by their two digits
    return out


class Dumper(yaml.SafeDumper):
    """Indents a list under its key, as rAthena's databases do, and writes item scripts as literal blocks."""

    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


Dumper.add_representer(str, lambda dumper, text: dumper.represent_scalar(
    'tag:yaml.org,2002:str', text, style='|' if '\n' in text else None))


def write_db(path, kind, version, entries, about):
    text = yaml.dump({'Body': entries}, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=1000, indent=2)
    header = ('# Written by deploy/renewal/build.py (#108): %s\n# Don\'t edit it; rerun the script.\n\nHeader:\n'
              '  Type: %s\n  Version: %d\n\n' % (about, kind, version))
    path.write_text(header + text, encoding='utf-8', newline='\n')


def main():
    pre_mobs = by_id(['db/pre-re/mob_db.yml'])
    ren_mobs = by_id(['db/re/mob_db.yml'])
    ours = body('db/import/mob_db.yml')
    our_ids = {mob['Id'] for mob in ours}
    taken = {mob['AegisName'] for mob in pre_mobs.values()} | {mob['AegisName'] for mob in ours if 'AegisName' in mob}
    new_mobs = [mob for i, mob in sorted(ren_mobs.items())
                if i not in pre_mobs and i not in our_ids and mob['AegisName'] not in taken]
    pre, ren = typical(pre_mobs.values()), typical(ren_mobs.values())
    mobs = [convert(mob, pre, ren) for mob in new_mobs]
    write_db(MOB_OUT, 'MOB_DB', 5, mobs, 'renewal-only monsters with pre-renewal stats.')

    pre_items = by_id(['db/pre-re/' + name for name in ITEM_DBS])
    ren_items = by_id(['db/re/' + name for name in ITEM_DBS])
    ours = body('db/import/item_db.yml')
    our_ids = {item['Id'] for item in ours}
    taken = {item['AegisName'] for item in pre_items.values()} | {item['AegisName'] for item in ours
                                                                 if 'AegisName' in item}
    items = []
    for i, item in sorted(ren_items.items()):
        if i in pre_items or i in our_ids or item['AegisName'] in taken:
            continue
        if item.get('EquipLevelMin', 0) > LEVEL_CAP:
            item['EquipLevelMin'] = LEVEL_CAP
        for key, cap in ITEM_CAPS.items():
            if item.get(key, 0) > cap:
                item[key] = cap
        items.append(item)
    write_db(ITEM_OUT, 'ITEM_DB', 3, items, 'renewal-only items, with level requirements capped at 99.')

    skills = {skill['Id'] for path in ('db/pre-re/skill_db.yml', 'db/import/skill_db.yml') for skill in body(path)}
    names = {mob['Id'] for mob in mobs}
    rows = []
    for line in (ROOT / 'db/re/mob_skill_db.txt').read_text(encoding='utf-8', errors='replace').splitlines():
        fields = line.split(',')
        if (len(fields) >= 19 and not line.startswith('//') and fields[0].strip().isdigit()
                and int(fields[0]) in names and fields[3].strip().isdigit() and int(fields[3]) in skills):
            rows.append(line)
    text = SKILL_FILE.read_text(encoding='utf-8')
    text = re.sub(r'\n?' + re.escape(BEGIN) + r'.*?' + re.escape(END) + r'\n', '\n', text, flags=re.S)
    text = text.rstrip('\n') + '\n\n' + '\n'.join([BEGIN] + rows + [END]) + '\n'
    SKILL_FILE.write_text(text, encoding='utf-8', newline='\n')
    print('%d monsters, %d items, %d skill lines' % (len(mobs), len(items), len(rows)))


if __name__ == '__main__':
    main()
