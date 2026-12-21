"""Writes npc/custom/hall_supplies.txt, the Guild Hall's donation table (npc/custom/hall.txt): what each material is
worth in Supplies and which building it feeds.

A material is an etc item that a monster on our own maps (deploy/maps.py's copies) drops and no NPC shop sells: any
official one, or one of our own that BUILDINGS lists. Its worth comes from its best drop rate on those monsters,
before the server's drop rates: 1 Supply at 10% or more, 5 from 1%, 25 from 0.1%, and 100 below that or when only
bosses drop it. BUILDINGS sorts the materials by building, and the rest go to the Storehouse. Any material can also
go to the Storehouse at half its worth (hall.txt). The weekly request comes from the materials worth 1 or 5 when only
drops on the act maps count, since those maps are always open and most of the Memory Rifts' maps aren't. Rare
monsters' drops don't count either, since they respawn too seldom to farm.

The same tables go to portal/src/hall.json for the portal's Guild Hall page, with the buildings' names, costs and
levels' bonuses and the trophy room's bosses, read from hall.txt, with each boss's race and the damage against it.

Rerun it after changing spawns, monsters' drops or BUILDINGS, from anywhere:
python deploy/hall/build.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import CLONES, RIFTS, rift_name  # noqa: E402

# deploy/bestiary/build.py, which shares this file's name
_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)

OUT = ROOT / 'npc/custom/hall_supplies.txt'
JSON_OUT = ROOT / 'portal/src/hall.json'
HALL = ROOT / 'npc/custom/hall.txt'
FORGE, LAB, BARRACKS, ARCANUM, STOREHOUSE = range(5)
# A shop's items, after its sprite and any discount flag: <item>:<price>, or <item>:<price>:<stock> in a market shop.
SHOP = re.compile(r'[^\t]+\t(?:shop|marketshop)\t[^\t]+\t[^,]+,(?:(?:yes|no),)?(.+)')

# Materials by building, as in the Guild Hall's design: metal and minerals feed the Forge; plants, fluids and bottles
# the Alchemy Lab; hides, bones, scales and claws the Barracks; gems, dust and magic items the Arcanum.
BUILDINGS = {
    FORGE: [
        756, 757, 953, 969, 984, 985, 998, 999, 1002, 1003, 1005, 1010, 1011, 1056, 1065, 1098, 944, 7023, 7043,
        7049, 7067, 7069, 7072, 7096, 7098, 7120, 7208, 7209, 7210, 7221, 7345, 7753, 60332, 60350,
        60424, 60426, 60427, 60429,
    ],
    LAB: [
        703, 705, 706, 707, 709, 710, 711, 712, 713, 748, 749, 902, 905, 907, 908, 921, 924, 937, 938, 939, 945,
        970, 971, 972, 1019, 1032, 1033, 1066, 1067, 1068, 7012, 7033, 7068, 7154, 7158, 7182, 7186, 7193, 7194,
        7198, 7220, 7222, 7326, 7510, 7565, 60039, 60042, 60330, 60347,
        60423, 60425, 60430, 60432,
    ],
    BARRACKS: [
        903, 904, 906, 917, 918, 919, 920, 926, 929, 932, 935, 936, 940, 943, 948, 949, 954, 955, 958, 962, 967, 1012,
        1013, 1014, 1020, 1021, 1031, 1034, 1035, 1036, 1037, 1038, 1039, 1042, 1096, 7003, 7005, 7006, 7009, 7010,
        7053, 7063, 7064, 7070, 7106, 7107, 7115, 7116, 7122, 7123, 7125, 7155, 7159, 7171, 7172, 7316, 7752,
        942, 60331, 60348, 60428, 60431, 60434, 60435, 60436,
    ],
    ARCANUM: [
        714, 715, 716, 717, 718, 719, 720, 721, 722, 724, 725, 727, 728, 729, 731, 732, 733, 746, 747, 912, 991,
        992, 993, 994, 995, 996, 997, 1000, 1001, 1009, 7019, 7066, 7097, 7117, 7289, 7446, 7447, 7511, 7561,
        1057, 60025, 60041, 60349, 60352, 60433,
    ],
}


def worth(rate):
    """Supplies for a material whose best drop rate (per 10,000) on a monster other than a boss is <rate>, which is 0
    when only bosses drop it."""
    return 1 if rate >= 1000 else 5 if rate >= 100 else 25 if rate >= 10 else 100


def npc_array(script, name):
    """The values hall.txt's Guild Hall sets with `setarray .<name>, ...;`: strings for a name ending in $, else
    numbers."""
    values = re.search(r'setarray \.%s,(.*?);\n' % re.escape(name), script, re.S).group(1)
    if name.endswith('$'):
        return [text.replace('\\"', '"') for text in re.findall(r'"((?:[^"\\]|\\.)*)"', values)]
    return [int(n) for n in values.split(',')]


def hall_tables(script):
    """The Guild Hall's buildings and trophy room from hall.txt, for the portal: each level's bonuses as
    [<bonus>, <amount>] pairs, a bonus being an index in `bonuses` (the texts, # standing for the amount), and
    `tabBonus` the one that adds the Storehouse's storage tabs, `refineBonus` the refine success one."""
    stats = npc_array(script, 'Stat$')
    levels = {}
    for start, values in re.findall(r'setarray \.Level\$\[(\d+)\],(.*?);\n', script, re.S):
        for i, level in enumerate(re.findall(r'"([^"]*)"', values)):
            levels[int(start) + i] = [[stats.index(part.split()[0]), int(part.split()[1])]
                                      for part in level.split('|')]
    names = npc_array(script, 'Names$')
    assert sorted(levels) == list(range(len(names) * 20)), 'hall.txt: a building is missing levels'
    trophies = npc_array(script, 'Trophy')
    ventures = {int(mob): int(venture)
                for mob, venture in re.findall(r'\.TrophyVen\[inarray\(\.Trophy, (\d+)\)\] = (\d+);', script)}
    return {'names': names, 'costs': npc_array(script, 'Cost'), 'bonuses': npc_array(script, 'Text$'),
            'tabBonus': stats.index('TAB'), 'refineBonus': stats.index('REFINE'),
            'levels': [[levels[b * 20 + i] for i in range(20)] for b in range(len(names))],
            'trophyStep': int(re.search(r'\.TrophyStep = (\d+);', script).group(1)),
            'trophies': [{'mob': mob, 'venture': ventures.get(mob, 0), 'where': where}
                         for mob, where in zip(trophies, npc_array(script, 'TrophyWhere$'), strict=True)]}


def main():
    mobs = bestiary.monsters()
    ours = {clone[0] for clone in CLONES}
    rifts = {rift_name(act, i) for act, sources in RIFTS.items() for i in range(len(sources))}
    spawned = set()
    # monsters on the act maps, which are always open, unlike most of the Memory Rifts' maps. Rare monsters are left
    # out, since they respawn too seldom to farm.
    steady = set()
    sold = set()    # items an NPC shop sells, which zeny could otherwise turn into Supplies
    for path in bestiary.loaded_files('npc/re/scripts_main.conf', set()):
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            m = bestiary.SPAWN.match(line)
            if m and m[1] in ours and int(m[2]) in mobs:
                spawned.add(int(m[2]))
                if m[1] not in rifts and not bestiary.is_rare(m):
                    steady.add(int(m[2]))
            m = SHOP.match(line)
            if m:
                sold.update(int(entry.split(':')[0]) for entry in m[1].split(','))
    listed = {item for items in BUILDINGS.values() for item in items}
    etc = {item['AegisName']: item['Id'] for db in ('db/re/item_db_etc.yml', 'db/import/item_db.yml')
           for item in yaml.safe_load((ROOT / db).read_text(encoding='utf-8'))['Body']
           if 'AegisName' in item and item.get('Type', 'Etc') == 'Etc' and (db.startswith('db/re')
                                                                             or item['Id'] in listed)}
    best = {}   # item ID: its best drop rate on a monster other than a boss
    best_steady = {}    # the same, on the act maps
    for mob_id in spawned:
        mob = mobs[mob_id]
        boss = mob.get('Class') in ('Boss', 'Guardian') or mob.get('MvpExp', 0) > 0
        for drop in mob.get('Drops') or []:
            if drop['Item'] in etc:
                item = etc[drop['Item']]
                best[item] = max(best.get(item, 0), 0 if boss else drop['Rate'])
                if mob_id in steady:
                    best_steady[item] = max(best_steady.get(item, 0), 0 if boss else drop['Rate'])
    for item in sold:
        best.pop(item, None)
    building = {item: b for b, items in BUILDINGS.items() for item in items}
    unknown = sorted(set(building) - set(best) - sold)
    assert not unknown, 'BUILDINGS lists items no monster on our maps drops: %s' % unknown

    lines = ['//===== Guild Hall supplies ==================================',
             '//= Written by deploy/hall/build.py: what each material is worth in Supplies and which building it feeds',
             "//= (npc/custom/hall.txt). Don't edit it; rerun the script after changing spawns, drops or BUILDINGS.",
             '//============================================================', '',
             '-\tscript\tHall Supplies\t-1,{', '\tend;', '', 'OnInit:',
             '\t// $@HallBuilding[<item>]: 0 Forge, 1 Alchemy Lab, 2 Barracks, 3 Arcanum, 4 Storehouse.',
             '\t// $@HallValue[<item>]: Supplies for one. $@HallMats: every material, by item ID.',
             '\t// $@HallWeekly: the weekly requests, the materials worth 1 or 5 when only drops on the act maps',
             "\t// count, since the Memory Rifts open only a few of their maps a week. Rare monsters' drops don't",
             '\t// count either, since they respawn too seldom to farm.']
    ids = sorted(best)
    rows = [', '.join(str(i) for i in ids[k:k + 14]) for k in range(0, len(ids), 14)]
    lines.append('\tsetarray $@HallMats, ' + ',\n\t\t'.join(rows) + ';')
    weekly = [i for i in ids if i in best_steady and worth(best_steady[i]) <= 5]
    rows = [', '.join(str(i) for i in weekly[k:k + 14]) for k in range(0, len(weekly), 14)]
    lines.append('\tsetarray $@HallWeekly, ' + ',\n\t\t'.join(rows) + ';')
    for item in ids:
        lines.append('\t$@HallBuilding[%d] = %d;\t$@HallValue[%d] = %d;'
                     % (item, building.get(item, STOREHOUSE), item, worth(best[item])))
    lines += ['\tend;', '}', '']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    data = hall_tables(HALL.read_text(encoding='utf-8'))
    # Each trophy's boss's race, and the damage against that race it gives: 2% for an MVP, else 1% (F_TrophyPct).
    for trophy in data['trophies']:
        mob = mobs[trophy['mob']]
        trophy['race'] = mob.get('Race', 'Formless')
        trophy['pct'] = 2 if mob.get('MvpExp', 0) > 0 else 1
    data['materials'] = [[item, building.get(item, STOREHOUSE), worth(best[item])] for item in ids]
    data['weekly'] = weekly
    JSON_OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8',
                        newline='\n')
    counts = [sum(building.get(i, STOREHOUSE) == b for i in ids) for b in range(5)]
    print('%d materials written (Forge %d, Alchemy Lab %d, Barracks %d, Arcanum %d, Storehouse %d)'
          % (len(ids), *counts))


if __name__ == '__main__':
    main()
