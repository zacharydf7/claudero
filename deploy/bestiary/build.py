"""Writes npc/custom/bestiary_spawns.txt, the bestiary's list of monsters (npc/custom/bestiary.txt): every monster that
spawns in the NPC files the map server loads, plus our own (db/import/mob_db.yml), that gives experience, ordered by
level, with the maps each spawns on, whether it's a boss or a rare spawn (one that only spawns on a respawn
delay of RARE_DELAY or more on the maps players can reach, or is listed in RARE_ANYWAY), whether it's a calendar
event's boss (EVENTS), and how scarce it is (SCARCE); all of these take fewer kills for each tier. A script can't list
spawns itself, since monsters on maps nobody is on aren't spawned (dynamic_mobs). The branches' pools (branches.txt)
come from the same list. The list goes to portal/src/bestiary.json too, for the portal's Journal, with the tiers,
bonuses and milestones from bestiary.txt, each monster's group for the Journal's filters of the monsters outside the
acts (GROUPS), and which pool it's in.

Rerun it after adding spawns or monsters, from anywhere: python deploy/bestiary/build.py
A monster keeps how scarce it is once it's on one of our maps (keep). Give the IDs of those to work out again, for one that isn't
live yet or with a catch-up for the accounts that have killed it, as #BestEvV 3's in bestiary.txt.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from mobs import update  # noqa: E402

OUT = ROOT / 'npc/custom/bestiary_spawns.txt'
JSON_OUT = ROOT / 'portal/src/bestiary.json'
SCRIPT = ROOT / 'npc/custom/bestiary.txt'
BRANCHES = ROOT / 'npc/custom/branches.txt'
# A spawn line's map, monster, amount, and respawn delay and its random extra, if it has them.
SPAWN = re.compile(r'^([\w@-]+),\d+,\d+(?:,\d+,\d+)?\t(?:boss_|miniboss_)?monster\t[^\t]*\t(\d+),(\d+)'
                   r'(?:,(\d+)(?:,(\d+))?)?')
# A monster whose every spawn waits at least this long (in milliseconds) to respawn is a rare spawn.
RARE_DELAY = 600000
# Rare spawns that come back sooner: the Christmas event's Wicked Snowman and Patchwork Bear (christmas.txt).
RARE_ANYWAY = {31166, 31167}
# How scarce a monster is ($@BestScarce, #327), from 0 to 3, is how many of these it stays below with its share of the
# monsters on the map that has the largest part of it. Each step about halves the kills its tiers take, so mastering it
# takes some 5,000 to 10,000 kills of whatever that map has; the last has the boss counts. A map with fewer than CROWD
# monsters counts as having that many, since they fall faster than they come back.
SCARCE = (.1, .05, .025)
CROWD = 120
# Bosses that a script brings up, with no spawn line, by map.
# The Thornmother (mossgate.txt), the Hangman (hangmans_grove.txt), Spirewing (whistling_spires.txt), the Tomb Guardian
# and the Embalmer (embalmers_crypt.txt), the Chirring Elder (canyon.txt),
# the Tempest Drake (wastes.txt), the Oasis Leviathan (mirage_oasis.txt), Deepdrinker (bitter_wells.txt), the
# Tomb Hierophant (valley_of_kings.txt), Fenja (hammermill.txt), and the Deep Sea Kraken and Witch (tale.txt)
SCRIPT_BOSSES = {'a1_fild06': [31555], 'a1_fild09': [31566], 'a2_fild06': [31700], 'a2_crypt': [31189, 31003],
                 'a2_fild02': [31199], 'a2_fild03': [31219], 'a2_fild04': [31230], 'a2_fild05': [31240],
                 'a2_fild07': [31704], 'a3_fild01': [31721], 'a4_fild01': [31030, 31400], 'a4_fild02': [31401, 31402],
                 'a4_shore': [31404], 'a6_mill': [31973],
                 'a6_tale': [30992, 30993]}
# Copies the bestiary leaves out: the Spirit of the Abbey's first life in an Empowered run (ventures.txt, F_AbbRise),
# which gives no kill events, so it could never be discovered.
UNLISTED = {31486}
# The Journal's groups of the monsters outside the acts (#134), by the script that spawns them, the first that matches;
# a monster in none of them has no group. Each calendar event needs its own entry, keyed as in portal/src/events.ts's
# CALENDAR, and each key here a filter in portal/src/journalViews.ts's elsewhereGroups. A script that spawns monsters
# only on maps of its own, rather than with a spawn line, names them by ID.
GROUPS = [('christmas', r'christmas'), ('ventures', r'ventures'), ('instances', r'instances'),
          ('labyrinth', r'labyrinth.*'), ('side', r'act\d_side')]
# The GROUPS keys of the calendar events. Their bosses come back slowly and only for a few weeks, so the bestiary gives
# them its shortest counts ($@BestEventTier, #149).
EVENTS = {'christmas'}


def number(script, name):
    """The value a script sets with `$@<name> = <n>;`."""
    return int(re.search(r'\$@%s = (\d+);' % name, script).group(1))


def table(script, name):
    """The numbers a script sets with `setarray $@<name>, ...;`."""
    return [int(n) for n in re.search(r'setarray \$@%s,([\d,\s]+);' % name, script).group(1).split(',')]


def texts(script, name):
    """The strings a script sets with `setarray $@<name>$, ...;`."""
    return re.findall(r'"([^"]*)"', re.search(r'setarray \$@%s\$,(.*?);' % name, script, re.S).group(1))


def loaded_files(conf, seen):
    """The NPC files a scripts .conf loads, following its imports."""
    for line in (ROOT / conf).read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r'\s*(npc|import):\s*(\S+)', line)
        if not m or m[2] in seen:
            continue
        seen.add(m[2])
        if m[1] == 'import':
            yield from loaded_files(m[2], seen)
        elif (ROOT / m[2]).exists():
            yield m[2]


def monsters():
    mobs = {}
    for db in ('db/re/mob_db.yml', 'db/import/mob_db.yml'):
        for mob in yaml.safe_load((ROOT / db).read_text(encoding='utf-8'))['Body']:
            update(mobs.setdefault(mob['Id'], {}), mob)
    return mobs


def is_rare(spawn):
    """Whether a SPAWN match waits RARE_DELAY or more to respawn, or is one of RARE_ANYWAY."""
    return int(spawn[4] or 0) >= RARE_DELAY or int(spawn[2]) in RARE_ANYWAY


def scarce(shares):
    """How scarce a monster is, by its share of each of its maps' monsters. One that only scripts bring up isn't."""
    return sum(max(shares) < step for step in SCARCE) if shares else 0


def known_steps(text):
    """How scarce each monster is in bestiary_spawns.txt's `text`, of those that are on our own maps already."""
    placed = re.findall(r'\$@BestMaps\$\[(\d+)\] = "[^"]* a\d_', text)
    return dict.fromkeys(map(int, placed), 0) | {
        int(mob): int(step) for mob, step in re.findall(r'\$@BestScarce\[(\d+)\] = (\d);', text)}


def keep(steps, known, again):
    """`steps`, how scarce each monster is, but with the step a monster already has (`known`) unless it's in `again`.
    Players have tiers from the counts it came out with, so a change to its maps mustn't move it to others."""
    kept = {i: known[i] if i in known and i not in again else step for i, step in steps.items()}
    for i in kept:
        if kept[i] != steps[i]:
            print('%d keeps its step, %d, though its maps say %d now' % (i, kept[i], steps[i]))
    return kept


def branch(mob, kind, maps):
    """The kind of branch (npc/custom/branches.txt) that can call the monster up: 'mvp', 'normal' or None. It has to spawn
    on an act's map or in a Memory Rift, and be able to attack: egg sacs, mines and totems only make sense where they
    are."""
    if not any(re.match(r'a\d_', name) for name in maps):
        return None
    if mob.get('MvpExp', 0) > 0:
        return 'mvp'
    # Mode 06 of the AI types (doc/mob_db_mode_list.txt) can neither move nor attack.
    can_attack = str(mob.get('Ai', '06')).zfill(2) != '06' and (mob.get('Modes') or {}).get('CanAttack', True)
    return 'normal' if kind == 'normal' and can_attack else None


def is_boss(mob):
    return mob.get('Class') in ('Boss', 'Guardian') or mob.get('MvpExp', 0) > 0


def group(scripts):
    """The GROUPS key of the first group any of `scripts` (file names without .txt) belongs to, or None."""
    return next((key for key, name in GROUPS if any(re.fullmatch(name, script) for script in scripts)), None)


def main():
    mobs = monsters()
    ours = {mob['Id'] for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
            if 'AegisName' in mob}   # new monsters, not changes to official ones
    maps, spawned_by = {}, {}
    # Whether each spawn of a monster is rare, in our scripts and in the official ones, whose maps nobody can reach.
    rare, official = {}, {}
    amounts, totals = {}, Counter()   # the monsters on our maps that come back at the usual pace
    scripts = {}
    for path in loaded_files('npc/re/scripts_main.conf', set()):
        text = scripts[Path(path).stem] = (ROOT / path).read_text(encoding='utf-8', errors='replace')
        for line in text.splitlines():
            m = SPAWN.match(line)
            if m and int(m[2]) in mobs:
                maps.setdefault(int(m[2]), []).append(m[1])
                (rare if path.startswith('npc/custom/') else official).setdefault(int(m[2]), set()).add(is_rare(m))
                spawned_by.setdefault(int(m[2]), set()).add(Path(path).stem)
                if path.startswith('npc/custom/') and not is_rare(m):
                    amounts.setdefault(int(m[2]), Counter())[m[1]] += int(m[3])
                    totals[m[1]] += int(m[3])
    for map_name, bosses in SCRIPT_BOSSES.items():
        for mob_id in bosses:
            maps.setdefault(mob_id, []).append(map_name)
            rare.setdefault(mob_id, set()).add(True)
    listed = [i for i in (set(maps) | ours) - UNLISTED if mobs[i].get('BaseExp', 0) > 0]
    listed.sort(key=lambda i: (mobs[i].get('Level', 1), i))
    lines = ['//===== Bestiary spawns ======================================',
             '//= Written by deploy/bestiary/build.py: the monsters the bestiary (bestiary.txt) lists, by level, with the',
             "//= maps each spawns on, the bosses and the rare spawns, and the monsters the branches (branches.txt) can",
             "//= call up. Don't edit it; rerun the script after adding",
             '//= spawns or monsters.',
             '//============================================================', '',
             '-\tscript\tBestiary Spawns\t-1,{', '\tend;', '', 'OnInit:']
    def setarray(name, ids):
        rows = [', '.join(map(str, ids[i:i + 14])) for i in range(0, len(ids), 14)]
        lines.append('\tsetarray $@%s, ' % name + ',\n\t\t'.join(rows) + ';')

    kind = lambda i: ('boss' if is_boss(mobs[i]) else
                      'rare' if rare.get(i, official.get(i)) == {True} else 'normal')
    branches = {i: branch(mobs[i], kind(i), maps.get(i, [])) for i in listed}
    shares = lambda i: [n / max(totals[name], CROWD) for name, n in amounts.get(i, {}).items()]
    steps = {i: scarce(shares(i)) for i in listed if kind(i) == 'normal'}
    few = keep(steps, known_steps(OUT.read_text(encoding='utf-8')), set(map(int, sys.argv[1:])))
    setarray('BestMobs', listed)
    setarray('BranchMobs', [i for i in listed if branches[i] == 'normal'])
    setarray('BranchMvps', [i for i in listed if branches[i] == 'mvp'])
    # The scripts that name a monster without a spawn line, by its ID.
    naming = lambda i: {name for name, text in scripts.items() if re.search(r'(?<![\d.])%d(?!\d)' % i, text)}
    groups = {i: group(spawned_by.get(i) or naming(i)) for i in listed}
    event = lambda i: kind(i) == 'boss' and groups[i] in EVENTS
    for i in listed:
        on = list(dict.fromkeys(maps.get(i, [])))
        if on:
            # Spaces around every name, so a script can look for " <map> ".
            lines.append('\t$@BestMaps$[%d] = " %s ";' % (i, ' '.join(on)))
        if kind(i) != 'normal':
            lines.append('\t$@Best%s[%d] = 1;' % (kind(i).capitalize(), i))
        if event(i):
            lines.append('\t$@BestEvent[%d] = 1;' % i)
        if few.get(i):
            lines.append('\t$@BestScarce[%d] = %d;' % (i, few[i]))
    lines += ['\tend;', '}', '']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    script, branch_script = SCRIPT.read_text(encoding='utf-8'), BRANCHES.read_text(encoding='utf-8')
    data = {
        'tiers': table(script, 'BestTier'),
        'halfTiers': table(script, 'BestHalfTier'),
        'quarterTiers': table(script, 'BestQuarterTier'),
        'bossTiers': table(script, 'BestBossTier'),
        'eventTiers': table(script, 'BestEventTier'),
        # The script's name for tier 0 is empty.
        'tierNames': ['Undiscovered'] + texts(script, 'BestTierName')[1:],
        'bonuses': {key.lower(): table(script, 'Best' + key) for key in ('Drop', 'Damage', 'Defense', 'Exp', 'Elite')},
        'foundAt': table(script, 'BestFoundAt'),
        'foundMarks': table(script, 'BestFoundMarks'),
        # One elite in this many calls up an Echo on an Exalted map (#99, F_BestEcho).
        'echoChance': number(script, 'BestEchoChance'),
        # The branches' items, their chances out of 10000 and how far from the user's level they reach (#294).
        'branches': [dict(zip(('item', 'chance', 'levels'), kind)) for kind in
                     zip(*(table(branch_script, 'Branch' + key) for key in ('Item', 'Chance', 'Levels')))],
        'monsters': [dict({'id': i, 'kind': kind(i), 'maps': list(dict.fromkeys(maps.get(i, [])))},
                          **({'group': groups[i]} if groups[i] else {}), **({'event': True} if event(i) else {}),
                          **({'scarce': few[i]} if few.get(i) else {}),
                          **({'branch': branches[i]} if branches[i] else {}))
                     for i in listed],
    }
    JSON_OUT.write_text(json.dumps(data, separators=(',', ':')) + '\n', encoding='utf-8', newline='\n')
    print('%d monsters written' % len(listed))


if __name__ == '__main__':
    main()
