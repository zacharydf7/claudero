"""Writes npc/custom/area_power.txt (#69 on the request board): each hunting map's recommended power, worked out
from its monsters' real stats, and what npc/custom/power.txt needs to put a character on the same scale.

Beating a monster takes two things: the damage a second that kills it in KILL_SECONDS (attack) and the damage a
character must be able to take to last SURVIVE_SECONDS against its attacks (defense: its middle hit at its attack
speed, raised for damaging skills, and none for a monster that never attacks). A typical monster of each level splits
the two in a set way (RefSplit, fitted over the act maps' monsters), so each side becomes a raw strength as if the
other matched that split. A map needs, on each side, the lowest within the strongest TOP_SHARE of its regular spawns,
MVPs left out, since a player meets those however many weak ones share the map. Its recommended power is the higher
side, so a character whose attack and defense both reach it can handle the map.

Raw strength grows much faster than level, so power shows it as 20 times the level of a typical area that strong:
the act maps' needs, fitted against their monsters' average level, give the curve. So an act map shows about 20
power per level, and a map with monsters strong for their level (most rifts in the later acts) shows more. Each map's
biggest hit, the highest ATK among its regular monsters however few, is used to warn players who'd die to one swing.

A character's attack and defense are worked out in power.txt the same way, from their permanent stats against a
typical monster of their level (REF_LEVELS), whose HIT, FLEE, DEF, MDEF and ATK come from fits over the act maps'
monsters, and their power is the average of the two.

The dummies of the Training Grounds (#188) copy the act maps' monsters more closely than those fits do: each level's numbers
(typical) are an average of the monsters that fight within about NEAR levels of it.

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
# A normal swing that Flee can't dodge (the danger pass, PROGRESSION.md): it replaces a swing, so it adds no damage.
GUIDED_ATTACK = 172
# A monster's damage per second grows by SKILL_BOOST times the share of its turns it spends on damaging skills, up to
# SKILL_MOST more.
SKILL_BOOST = 4
SKILL_MOST = 2
TOP_SHARE = 0.1
# Past every level a player, a map or a Waystone can have (F_WayScale): one not in the tables reads 0.
CURVE_LEVELS = 500
# Rooms with nothing but an MVP in them, and the map each is reached from, whose power goes for them, too
BOSS_ROOMS = {'a6_end': 'a6_anvil'}
REF_LEVELS = CURVE_LEVELS
NEAR = 3
ACT_MAP = re.compile(r'^a\d_(?!rift)')
# Gloamhaven Manor's floors, twice over: six maps of the same few levels would bend the curve, and with it every
# Waystone's monsters, for one dungeon. They only read their power from it.
NOT_FITTED = re.compile(r'^a1_man\d[lr]$')
SPAWN = re.compile(r'^([\w@-]+),\d+,\d+(?:,\d+,\d+)?\t(?:boss_)?monster\t[^\t]*\t(\d+),(\d+)', re.M)


def load(path):
    return yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))['Body'] or []


def skill_uses(skills, paths=('db/re/mob_skill_db.txt', 'db/import/mob_skill_db.txt')):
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
                    and skill.get('Type') in ('Weapon', 'Magic', 'Misc') and skill['Id'] != GUIDED_ATTACK):
                uses[int(cols[0])] += int(cols[5]) / 10000
    return uses


def swing(mob, percent=100):
    """A normal attack's damage before DEF in renewal (status_base_atk and status_weapon_atk): level and STR, plus its
    ATK, which rolls from 80 to 120 <percent>."""
    return mob.get('Level', 1) + mob.get('Str', 1) + mob.get('Attack', 0) * percent / 100


def needs(mob, skill_use):
    """The damage a second that kills the monster in KILL_SECONDS and the damage to take to last SURVIVE_SECONDS. A
    monster of AI type 06, the default (plants, mushrooms, Pupa), never attacks, so it needs no damage taken."""
    kill = mob.get('Hp', 1) / KILL_SECONDS
    if int(mob.get('Ai', 6)) == 6:
        return kill, 0
    # The server attacks no faster than the animation lasts (mob.cpp).
    delay = max(mob.get('AttackDelay') or 1500, mob.get('AttackMotion') or 0)
    per_second = swing(mob) * 1000 / delay * (1 + min(SKILL_MOST, skill_use * SKILL_BOOST))
    return kill, per_second * SURVIVE_SECONDS


def map_sides(sides, split):
    """A map's attack and defense needs in raw strength, from its regular monsters' (kill, take, level, count):
    the lowest within the top TOP_SHARE of each, each counted as if the other side matched that of a typical monster
    of its level (split(level) is the square root of take over kill for such a monster)."""
    attack = top_share([(kill * split(level), n) for kill, _, level, n in sides])
    defense = top_share([(take / split(level), n) for _, take, level, n in sides])
    return attack, defense


def top_share(values):
    """The lowest value within the top TOP_SHARE of (value, count) pairs, weighted by count."""
    total = sum(n for _, n in values)
    seen = 0
    for value, n in sorted(values, key=lambda v: -v[0]):
        seen += n
        if seen >= TOP_SHARE * total:
            return value


def fit_line(points):
    """Least squares a + b * x over (x, y, weight)."""
    w = sum(p[2] for p in points)
    mx = sum(p[0] * p[2] for p in points) / w
    my = sum(p[1] * p[2] for p in points) / w
    b = sum((p[0] - mx) * (p[1] - my) * p[2] for p in points) / sum((p[0] - mx) ** 2 * p[2] for p in points)
    return my - b * mx, b


def typical(points, level, log):
    """The average y of (level, y, weight) points, counted less the further they are from <level>: at NEAR levels, 60%. It's
    the average of log(y) if <log>. Past the last point it grows as the line fitted over all of them does."""
    near = min(level, max(p[0] for p in points))
    shares = [(math.log(y) if log else y, n * math.exp(-((x - near) / NEAR) ** 2 / 2)) for x, y, n in points]
    average = sum(y * share for y, share in shares) / sum(share for _, share in shares)
    if log:
        return math.exp(average) * (level / near) ** fit_line([(math.log(x), math.log(y), n) for x, y, n in points])[1]
    return average + (level - near) * fit_line(points)[1]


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


def monsters():
    """The merged monster table, each monster's damaging skill uses, and each map's spawns as (monster, count) pairs."""
    mobs = {}
    for db in ('db/re/mob_db.yml', 'db/import/mob_db.yml'):
        for mob in load(db):
            mobs.setdefault(mob['Id'], {}).update(mob)   # an import entry may change only a few fields
    skills = {s['Name']: s for s in load('db/re/skill_db.yml')}
    uses = skill_uses(skills)
    spawns = defaultdict(list)
    for path in sorted((ROOT / 'npc/custom').glob('*.txt')):
        for m in SPAWN.finditer(path.read_text(encoding='utf-8', errors='replace')):
            spawns[m.group(1)].append((int(m.group(2)), int(m.group(3))))
    return mobs, uses, spawns


def main():
    mobs, uses, spawns = monsters()
    maps = {}
    ref = defaultdict(list)
    fighters = defaultdict(list)
    for name, lines in spawns.items():
        sides = []
        count = levels = hit = 0
        for mob_id, n in lines:
            mob = mobs.get(mob_id)
            if not mob or mob.get('MvpExp') or n <= 0:
                continue
            level = mob.get('Level', 1)
            sides.append(needs(mob, uses[mob_id]) + (level, n))
            hit = max(hit, round(swing(mob, 120)))
            count += n
            levels += level * n
            if ACT_MAP.match(name):
                kill, take = sides[-1][:2]
                if take > 0:
                    ref['split'].append((math.log(level), math.log(take / kill) / 2, n))
                    for key, value in (('Hit', level + mob.get('Dex', 0) + 150), ('Flee', level + mob.get('Agi', 0) + 100),
                                       ('Def', mob.get('Defense', 0)), ('Mdef', mob.get('MagicDefense', 0)),
                                       ('Hp', mob.get('Hp', 1)), ('Atk', swing(mob)), ('Dps', take / SURVIVE_SECONDS)):
                        fighters[key].append((level, value, n))
                ref['hit'].append((level, level + mob.get('Dex', 0) + 150, n))
                ref['flee'].append((level, level + mob.get('Agi', 0) + 100, n))
                ref['def'].append((level, mob.get('Defense', 0), n))
                ref['mdef'].append((level, mob.get('MagicDefense', 0), n))
                ref['atk'].append((math.log(level), math.log(swing(mob)), n))
        if count:
            maps[name] = (levels / count, hit, sides)
    fits = {key: fit_line(points) for key, points in ref.items()}

    def split(level):
        a, b = fits['split']
        return math.exp(a) * level ** b

    needed = {name: map_sides(sides, split) for name, (_, _, sides) in maps.items()}
    acts = [(math.log(level), math.log(max(needed[name])), 1) for name, (level, _, _) in maps.items()
            if ACT_MAP.match(name) and not NOT_FITTED.match(name)]
    log_c, p = fit_line(acts)
    for room, before in BOSS_ROOMS.items():
        maps[room], needed[room] = maps[before], needed[before]
    curve = [0] + [round(math.exp(log_c) * level ** p) for level in range(1, CURVE_LEVELS + 1)]

    def shown(raw):
        return round(20 * (raw / math.exp(log_c)) ** (1 / p))

    def at(key, level):
        a, b = fits[key]
        if key == 'atk':
            return round(math.exp(a) * level ** b)
        if key == 'split':
            return round(100 * split(level))
        return max(0, round(a + b * level))

    lines = ['//===== Area power =========================================',
             "//= Written by deploy/power/areas.py (#69): each hunting map's recommended power from its monsters'",
             '//= real stats, the curve that turns raw strength into power, and a typical monster of each level for',
             "//= power.txt. Don't edit it; rerun the script after changing monsters or spawns.",
             '//============================================================', '',
             '-\tscript\tArea Power\t-1,{', '\tend;', '', 'OnInit:',
             '\t// The raw strength of a typical area of each level from 1 to %d (curve: %.4f * level ^ %.3f). Power'
             % (CURVE_LEVELS, math.exp(log_c), p),
             '\t// shows 20 times the level whose strength a character or map matches.']
    lines += wrapped('setarray $@PowerCurve[1], ', curve[1:]) + ['\t$@PowerLast = %d;' % CURVE_LEVELS]
    lines += ['\t// A typical act-map monster of each level from 1 to %d: its HIT, FLEE, DEF, MDEF and middle ATK, and'
              % REF_LEVELS,
              '\t// the square root of the damage to take to outlast it over the damage a second to kill it, in',
              '\t// hundredths.']
    for key, var in (('hit', 'RefHit'), ('flee', 'RefFlee'), ('def', 'RefDef'), ('mdef', 'RefMdef'),
                     ('atk', 'RefAtk'), ('split', 'RefSplit')):
        lines += wrapped('setarray $@%s[1], ' % var, [at(key, level) for level in range(1, REF_LEVELS + 1)])
    lines += ['\t// The dummies of the Training Grounds, from the act maps\' monsters around each level: those numbers again, HP',
              '\t// and the damage they deal a second.']
    for key, points in fighters.items():
        values = [round(typical(points, level, key in ('Hp', 'Atk', 'Dps'))) for level in range(1, REF_LEVELS + 1)]
        lines += wrapped('setarray $@Typical%s[1], ' % key, values)
    lines.append('\t// Each hunting map\'s recommended power (F_MapPower in acts.txt), the higher of the attack and')
    lines.append('\t// defense it takes; those two, for F_AreaPower\'s hint; and its biggest hit (F_HitWarning).')
    for name in sorted(maps):
        attack, defense = (shown(raw) for raw in needed[name])
        lines.append('\t$@MapPower_%s = %d;' % (name, max(attack, defense)))
        lines.append('\t$@MapAttack_%s = %d;' % (name, attack))
        lines.append('\t$@MapDefense_%s = %d;' % (name, defense))
        lines.append('\t$@MapHit_%s = %d;' % (name, maps[name][1]))
    lines += ['\tend;', '}', '']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('%d maps; curve %.4f * level ^ %.3f' % (len(maps), math.exp(log_c), p))


if __name__ == '__main__':
    main()
