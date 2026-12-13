"""Writes npc/custom/area_power.txt (#69 on the request board): each hunting map's recommended power, worked out
from its monsters' real stats, and what npc/custom/power.txt needs to put a character on the same scale.

A monster's raw strength is the square root of what it takes to beat it: the damage per second that kills it in
KILL_SECONDS, times the damage a character must be able to take to last SURVIVE_SECONDS against its attacks (its
middle ATK at its attack speed, raised for damaging skills). A map's is the average over its regular spawns, MVPs
left out. Raw strength grows much faster than level, so power shows it as 20 times the level of a typical area that
strong: the act maps' strengths, fitted against their monsters' average level, give the curve. So an act map still
shows about 20 power per level, and a map with monsters strong for their level (most rifts in the later acts)
shows more.

A character's raw strength is worked out the same way in power.txt, from their permanent stats against a typical
monster of their level (REF_LEVELS), whose HIT, FLEE, DEF, MDEF and ATK come from fits over the act maps' monsters.

Rerun it after changing monsters or spawns, from anywhere:
python deploy/power/areas.py
"""
import math
import re
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / 'npc/custom/area_power.txt'
KILL_SECONDS = 10
SURVIVE_SECONDS = 20
# A monster's damage per second grows by SKILL_BOOST times the share of its turns it spends on damaging skills, up to
# SKILL_MOST more.
SKILL_BOOST = 4
SKILL_MOST = 2
CURVE_LEVELS = 250
REF_LEVELS = 150
ACT_MAP = re.compile(r'^a\d_(?!rift)')
SPAWN = re.compile(r'^([\w@-]+),\d+,\d+(?:,\d+,\d+)?\t(?:boss_)?monster\t[^\t]*\t(\d+),(\d+)', re.M)


def load(path):
    return yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))['Body'] or []


def skill_uses(skills, paths=('db/pre-re/mob_skill_db.txt', 'db/import/mob_skill_db.txt')):
    """Each monster's damaging skill uses in attack or chase, as the share of its turns (rate / 10000) summed."""
    by_id = {str(s['Id']): s for s in skills.values()}
    uses = defaultdict(float)
    for path in paths:
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            cols = [c.strip() for c in line.split(',')]
            if len(cols) > 1 and cols[0].isdigit() and cols[1] == 'clear':
                uses.pop(int(cols[0]), None)   # the import replaces the monster's official skills
                continue
            if len(cols) < 6 or not cols[0].isdigit():
                continue
            skill = skills.get(cols[3]) or by_id.get(cols[3])
            if (cols[2] in ('attack', 'chase') and skill and skill.get('TargetType') in ('Attack', 'Ground')
                    and skill.get('Type') in ('Weapon', 'Magic', 'Misc')):
                uses[int(cols[0])] += int(cols[5]) / 10000
    return uses


def raw_strength(mob, skill_use):
    atk = (mob.get('Attack', 0) + mob.get('Attack2', mob.get('Attack', 0))) / 2
    per_second = atk * 1000 / (mob.get('AttackDelay') or 1500) * (1 + min(SKILL_MOST, skill_use * SKILL_BOOST))
    return math.sqrt(mob.get('Hp', 1) / KILL_SECONDS * per_second * SURVIVE_SECONDS)


def fit_line(points):
    """Least squares a + b * x over (x, y, weight)."""
    w = sum(p[2] for p in points)
    mx = sum(p[0] * p[2] for p in points) / w
    my = sum(p[1] * p[2] for p in points) / w
    b = sum((p[0] - mx) * (p[1] - my) * p[2] for p in points) / sum((p[0] - mx) ** 2 * p[2] for p in points)
    return my - b * mx, b


def wrapped(first, values, indent='\t'):
    """setarray lines of at most 120 columns, a tab counting as 4."""
    lines, line = [], indent + first
    for i, v in enumerate(values):
        piece = str(v) + (', ' if i < len(values) - 1 else ';')
        if len(line.expandtabs(4)) + len(piece.rstrip()) > 120:
            lines.append(line.rstrip())
            line = indent + '\t'
        line += piece
    lines.append(line)
    return lines


def main():
    mobs = {}
    for db in ('db/pre-re/mob_db.yml', 'db/import/mob_db.yml'):
        for mob in load(db):
            mobs.setdefault(mob['Id'], {}).update(mob)   # an import entry may change only a few fields
    skills = {s['Name']: s for s in load('db/pre-re/skill_db.yml')}
    uses = skill_uses(skills)
    spawns = defaultdict(list)
    for path in sorted((ROOT / 'npc/custom').glob('*.txt')):
        for m in SPAWN.finditer(path.read_text(encoding='utf-8', errors='replace')):
            spawns[m.group(1)].append((int(m.group(2)), int(m.group(3))))
    maps = {}
    ref = defaultdict(list)
    for name, lines in spawns.items():
        total = count = levels = 0
        for mob_id, n in lines:
            mob = mobs.get(mob_id)
            if not mob or mob.get('MvpExp') or n <= 0:
                continue
            level = mob.get('Level', 1)
            total += raw_strength(mob, uses[mob_id]) * n
            count += n
            levels += level * n
            if ACT_MAP.match(name):
                ref['hit'].append((level, level + mob.get('Dex', 0), n))
                ref['flee'].append((level, level + mob.get('Agi', 0), n))
                ref['def'].append((level, mob.get('Defense', 0), n))
                ref['mdef'].append((level, mob.get('MagicDefense', 0), n))
                atk = (mob.get('Attack', 0) + mob.get('Attack2', mob.get('Attack', 0))) / 2
                ref['atk'].append((math.log(level), math.log(max(atk, 1)), n))
        if count:
            maps[name] = (total / count, levels / count)
    acts = [(math.log(level), math.log(raw), 1) for name, (raw, level) in maps.items() if ACT_MAP.match(name)]
    log_c, p = fit_line(acts)
    curve = [0] + [round(math.exp(log_c) * level ** p) for level in range(1, CURVE_LEVELS + 1)]

    def shown(raw):
        return round(20 * (raw / math.exp(log_c)) ** (1 / p))

    fits = {key: fit_line(points) for key, points in ref.items()}

    def at(key, level):
        a, b = fits[key]
        if key == 'atk':
            return round(math.exp(a) * level ** b)
        return max(0, min(99 if key in ('def', 'mdef') else 9999, round(a + b * level)))

    lines = ['//===== Area power =========================================',
             "//= Written by deploy/power/areas.py (#69): each hunting map's recommended power from its monsters'",
             '//= real stats, the curve that turns raw strength into power, and a typical monster of each level for',
             "//= power.txt. Don't edit it; rerun the script after changing monsters or spawns.",
             '//============================================================', '',
             '-\tscript\tArea Power\t-1,{', '\tend;', '', 'OnInit:',
             '\t// The raw strength of a typical area of each level from 1 to %d (curve: %.4f * level ^ %.3f). Power'
             % (CURVE_LEVELS, math.exp(log_c), p),
             '\t// shows 20 times the level whose strength a character or map matches.']
    lines += wrapped('setarray $@PowerCurve[1], ', curve[1:])
    lines += ['\t// A typical act-map monster of each level from 1 to %d: its HIT, FLEE, DEF, MDEF and middle ATK.'
              % REF_LEVELS]
    for key, var in (('hit', 'RefHit'), ('flee', 'RefFlee'), ('def', 'RefDef'), ('mdef', 'RefMdef'),
                     ('atk', 'RefAtk')):
        lines += wrapped('setarray $@%s[1], ' % var, [at(key, level) for level in range(1, REF_LEVELS + 1)])
    lines.append('\t// Each hunting map\'s recommended power (F_MapPower in acts.txt).')
    for name in sorted(maps):
        lines.append('\t$@MapPower_%s = %d;' % (name, shown(maps[name][0])))
    lines += ['\tend;', '}', '']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('%d maps; curve %.4f * level ^ %.3f' % (len(maps), math.exp(log_c), p))


if __name__ == '__main__':
    main()
