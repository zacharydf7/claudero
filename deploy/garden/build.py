"""Writes the Gathering Garden's data (#242): the plants of plants.yml, the showpieces of showpieces.yml, and what each
monster drop is worth as compost.

npc/custom/garden_data.txt has it for the scripts, and portal/src/garden.json for the site, with the garden's rules from
npc/custom/garden.txt and the gathering hats (#322) from npc/custom/gathering.txt.

Compost: an etc item that a monster on our own maps (deploy/maps.py's copies) drops, that no NPC shop sells and that no
plant grows. Its points come from its best drop rate on those monsters, before the server's drop rates: 1 point at 10%
or more, 5 from 1%, 25 from 0.1%, and 100 below that or when only bosses drop it. KINDS sorts the drops, and the rest
are scraps.

Rerun it after changing plants.yml, showpieces.yml, garden.txt's rules, gathering.txt, trades.txt, spawns, monsters'
drops or KINDS, from anywhere:
python deploy/garden/build.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import CLONES  # noqa: E402

# deploy/bestiary/build.py, which shares this file's name
_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)

OUT = ROOT / 'npc/custom/garden_data.txt'
JSON_OUT = ROOT / 'portal/src/garden.json'
# A shop's items, after its sprite and any discount flag: <item>:<price>, or <item>:<price>:<stock> in a market shop.
SHOP = re.compile(r'[^\t]+\t(?:shop|marketshop)\t[^\t]+\t[^,]+,(?:(?:yes|no),)?(.+)')

COMPOSTS = ('metal', 'plant', 'bone', 'magic', 'scraps')
# The drops of the first four kinds: ore and scrap iron; plants, fluids and bottles; hides, bones, scales and claws; and
# gems, dust and magic items.
KINDS = {
    'metal': [
        756, 757, 944, 953, 1005, 1010, 1011, 1056, 1098, 7023, 7043, 7049, 7067, 7072, 7096, 7098, 7120, 7208,
        7209, 7345, 7753, 60332, 60350, 60424, 60426, 60427, 60429,
    ],
    'plant': [
        703, 705, 706, 707, 710, 711, 749, 907, 908, 921, 924, 938, 945, 1019, 1032, 1033, 1066, 1067, 1068,
        7012, 7068, 7158, 7182, 7186, 7193, 7194, 7198, 7220, 7222, 7326, 7510, 7565, 60039, 60042, 60330,
        60347, 60423, 60425, 60430, 60432,
    ],
    'bone': [
        903, 904, 906, 917, 918, 920, 926, 932, 935, 936, 940, 942, 943, 948, 949, 954, 955, 958, 962, 967,
        1012, 1013, 1014, 1020, 1021, 1031, 1036, 1037, 1038, 1039, 1042, 7003, 7005, 7006, 7009, 7010, 7053,
        7063, 7064, 7070, 7107, 7115, 7116, 7122, 7125, 7155, 7159, 7171, 7172, 7316, 7752, 60331, 60348, 60428,
        60431, 60434, 60435, 60436,
    ],
    'magic': [
        724, 725, 727, 731, 732, 733, 1009, 1057, 7019, 7066, 7117, 7446, 7447, 7511, 7561, 60025, 60041, 60349,
        60352, 60433,
    ],
}


# The rules in garden.txt that the site needs, by their names in garden.json
SINGLE_RULES = {'grow': 'GardenGrow', 'cross': 'GardenCross', 'crossFirst': 'CrossFirst', 'crossMore': 'CrossMore',
                'giantFirst': 'GiantFirst', 'giantMore': 'GiantMore', 'giantSure': 'GiantSure', 'giantTimes': 'GiantTimes',
                'sprinklerTiers': 'SprinklerTiers', 'barrowEvery': 'BarrowEvery', 'barrowTank': 'BarrowTank',
                'barrowPlants': 'BarrowPlants', 'base': 'GardenBase', 'water': 'GardenWater', 'like': 'GardenLike',
                'plotTiers': 'PlotTiers', 'plotZeny': 'PlotZeny', 'plotWest': 'PlotWest', 'plotLoam': 'PlotLoam',
                'loamMore': 'LoamMore', 'plotDeep': 'PlotDeep', 'deepTimes': 'DeepTimes', 'showPlot': 'ShowPlot',
                'showHours': 'ShowHours', 'hearthMore': 'HearthMore', 'rindTimes': 'RindTimes',
                'potDays': 'PotDays', 'slateMost': 'SlateMost'}
LIST_RULES = {'plotX': 'PlotX', 'plotY': 'PlotY', 'tierNames': 'TierName$', 'tierPerfect': 'TierPerfect',
              'tierMore': 'TierMore', 'tierSave': 'TierSave', 'compostNeed': 'CompostNeed',
              'doors': 'DoorName$', 'remarks': 'Remark$'}


def points(rate):
    """The compost points of a drop whose best rate (per 10,000) on a monster other than a boss is <rate>, which is 0
    when only bosses drop it."""
    return 1 if rate >= 1000 else 5 if rate >= 100 else 25 if rate >= 10 else 100


def plants():
    """plants.yml's plants, by Id."""
    listed = yaml.safe_load((ROOT / 'deploy/garden/plants.yml').read_text(encoding='utf-8'))
    return {plant['Id']: plant for plant in listed}


def showpieces():
    """showpieces.yml's showpieces, by Id."""
    listed = yaml.safe_load((ROOT / 'deploy/garden/showpieces.yml').read_text(encoding='utf-8'))
    return {show['Id']: show for show in listed}


def trades():
    """The crafting trades' names, in the order trades.txt numbers them from 1."""
    script = (ROOT / 'npc/custom/trades.txt').read_text(encoding='utf-8')
    return re.findall(r'"([^"]+)"', re.search(r'setarray \$@TradeName\$\[1\], (.+?);', script, re.S)[1])


def rules():
    """The garden's rules as garden.txt sets them, with its arrays from index 0 (so a list that starts at 1 opens with a
    null)."""
    script = ''.join((ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
                     for name in ('garden', 'garden_barrow', 'showpieces', 'visiting'))
    single = {key: int(re.search(r'\$@%s = (\d+);' % name, script)[1]) for key, name in SINGLE_RULES.items()}
    lists = {}
    for key, name in LIST_RULES.items():
        found = re.search(r'setarray \$@%s(?:\[(\d+)\])?, (.+?);' % re.escape(name), script, re.S)
        lists[key] = [None] * int(found[1] or 0) + json.loads(f'[{found[2]}]')
    return single | lists


def compost():
    """{item: (its kind, an index of COMPOSTS, and its points)} for every drop that makes compost."""
    mobs = bestiary.monsters()
    ours = {clone[0] for clone in CLONES}
    spawned, sold = set(), set()
    for path in bestiary.loaded_files('npc/re/scripts_main.conf', set()):
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            m = bestiary.SPAWN.match(line)
            if m and m[1] in ours and int(m[2]) in mobs:
                spawned.add(int(m[2]))
            m = SHOP.match(line)
            if m:
                sold.update(int(entry.split(':')[0]) for entry in m[1].split(','))
    kind = {item: COMPOSTS.index(name) for name, items in KINDS.items() for item in items}
    etc = {item['AegisName']: item['Id'] for db in ('db/re/item_db_etc.yml', 'db/import/item_db.yml')
           for item in yaml.load((ROOT / db).read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)['Body']
           if 'AegisName' in item and item.get('Type', 'Etc') == 'Etc'
           and (db.startswith('db/re') or item['Id'] in kind)}
    best = {}   # item ID: its best drop rate on a monster other than a boss
    for mob in (mobs[mob_id] for mob_id in spawned):
        boss = mob.get('Class') in ('Boss', 'Guardian') or mob.get('MvpExp', 0) > 0
        for drop in mob.get('Drops') or []:
            if drop['Item'] in etc:
                item = etc[drop['Item']]
                best[item] = max(best.get(item, 0), 0 if boss else drop['Rate'])
    grown = {row['Item'] for plant in plants().values() for row in plant['Harvest']}
    made = {item: (kind.get(item, COMPOSTS.index('scraps')), points(rate)) for item, rate in sorted(best.items())
            if item not in sold | grown}
    unknown = sorted(set(kind) - set(made))
    assert not unknown, f"KINDS lists items that don't make compost: {unknown}"
    return made


def rows(values, width=16):
    """Script array values, <width> to a line."""
    return ',\n\t\t'.join(', '.join(map(str, values[k:k + width])) for k in range(0, len(values), width))


def render_script(listed, shows, drops):
    """garden_data.txt's text."""
    names, by_name = trades(), {plant['Name']: plant['Id'] for plant in listed.values()}
    lines = ['//===== The Gathering Garden\'s data ===========================',
             "//= Written by deploy/garden/build.py from its plants.yml and showpieces.yml and the monsters' drops (#242). Don't",
             "//= edit it; rerun the script after changing any of them.",
             '//============================================================', '',
             '-\tscript\tGarden Data\t-1,{', '\tend;', '', 'OnInit:',
             '\t// By plant, from 1: its name, its trade (trades.txt), what it can be harvested for and how many tenths of',
             '\t// each a perfect harvest gives at level 200, what it likes (a trade beside it, a compost from 1, and the hours',
             "\t// it wants to rest once it's ripe), and a cross's parents.",
             '\t$@Plants = %d;' % len(listed)]
    for key, plant in listed.items():
        likes, cross = plant['Likes'], isinstance(plant['From'], list)
        lines += [f'\t$@Plant$[{key}] = "{plant["Name"]}";',
                  f'\t$@PlantTrade[{key}] = {names.index(plant["Trade"]) + 1};',
                  f'\tsetarray $@PlantItem_{key}[0], {rows([row["Item"] for row in plant["Harvest"]])};',
                  f'\tsetarray $@PlantGives_{key}[0], {rows([round(row["Amount"] * 10) for row in plant["Harvest"]])};',
                  f'\tsetarray $@PlantLikes_{key}[0], {names.index(likes["Neighbor"]) + 1}, '
                  f'{COMPOSTS.index(likes["Compost"]) + 1}, {likes["Rest"]};']
        if cross:
            lines.append(f'\tsetarray $@PlantFrom_{key}[0], {rows([by_name[name] for name in plant["From"]])};')
    crosses = [key for key, plant in listed.items() if isinstance(plant['From'], list)]
    wild = [key for key, plant in listed.items() if plant['From'] != 'Fennel' and key not in crosses]
    lines += ["\t// By showpiece, from 1: its name, the trades of its parents, its costume, what it does and Fennel's line. It's",
              f"\t// also plant {rules()['showPlot']} and its number, while it grows (npc/custom/showpieces.txt)."]
    for key, show in shows.items():
        first, second = (names.index(trade) + 1 for trade in show['Trades'])
        lines += [f'\t$@Show$[{key}] = $@Plant$[{rules()["showPlot"] + key}] = {json.dumps(show["Name"])};',
                  f'\t$@ShowFirst[{key}] = {first};', f'\t$@ShowSecond[{key}] = {second};',
                  f'\t$@ShowCostume[{key}] = {show["Costume"]};', f'\t$@ShowAura$[{key}] = {json.dumps(show["Aura"])};',
                  f'\t$@ShowLine$[{key}] = {json.dumps(show["Line"])};']
    lines += ['\t// The wild plants and the crosses',
              f'\tsetarray $@WildPlants[0], {rows(wild)};', f'\tsetarray $@Crosses[0], {rows(crosses)};',
              f'\tsetarray $@Compost$[1], {", ".join(json.dumps(name.capitalize()) for name in COMPOSTS)};',
              '\t// The drops that make compost, and by item, its kind and its points.',
              f'\tsetarray $@CompostItems[0], {rows(list(drops))};']
    lines += [f'\t$@CompostKind[{item}] = {kind + 1};\t$@CompostPoints[{item}] = {worth};'
              for item, (kind, worth) in drops.items()]
    return '\n'.join([*lines, '\tend;', '}', ''])


def spots():
    """{wild plant: [its map, x, y]}, from garden_finds.txt."""
    script = (ROOT / 'npc/custom/garden_finds.txt').read_text(encoding='utf-8')
    return {int(plant): [place, int(x), int(y)] for place, x, y, plant in
            re.findall(r'^(\w+),(\d+),(\d+),\d+\tduplicate\(Wild Plant\)\t.+?#wild(\d+)\t', script, re.M)}


def gathering():
    """The gathering hats, by trade: each one's deposit, the rich spots it grows on, the kills one takes at most, its
    motherlodes' card and how many of them that takes at most, and what the hat looks for, as (item, how many at a time,
    what it becomes at +7 or 0)."""
    script, richness = ((ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
                        for name in ('gathering', 'trades'))

    def array(name, text=script):
        found = re.search(r'setarray \$@%s(?:\[\d+\])?,\s*(.+?);' % re.escape(name), text, re.S)
        return json.loads(f'[{found[1]}]')

    spots, of = array('RichMap$', richness), array('RichTrade', richness)
    return [{'trade': trade, 'hat': hat, 'deposit': deposit, 'card': card,
             'sure': int(re.search(r'\$@GatherSure = (\d+);', script)[1]),
             'cardSure': int(re.search(r'\$@GatherCardSure = (\d+);', script)[1]),
             'spots': [spot for spot, its in zip(spots, of) if its == trade],
             'finds': list(zip(*(array(f'Gather{name}_{trade}') for name in ('Item', 'Many', 'Made'))))}
            for trade, (hat, deposit, card) in enumerate(zip(array('GatherHat'), array('GatherSpot$'), array('GatherCard')), 1)]


def render_json(listed, shows, drops):
    """garden.json's text."""
    where = spots()
    names, by_name = trades(), {plant['Name']: plant['Id'] for plant in listed.values()}
    data = {'trades': names, 'composts': list(COMPOSTS), 'plants': [
        {'id': key, 'name': plant['Name'], 'trade': names.index(plant['Trade']) + 1,
         'from': [by_name[name] for name in plant['From']] if isinstance(plant['From'], list) else plant['From'],
         'harvest': [[row['Item'], row['Amount']] for row in plant['Harvest']],
         'likes': [names.index(plant['Likes']['Neighbor']) + 1, COMPOSTS.index(plant['Likes']['Compost']) + 1,
                   plant['Likes']['Rest']],
         'line': plant['Line'], **{key.lower(): plant[key] for key in ('Clue', 'Hint') if key in plant},
         **({'spot': where[key]} if key in where else {})}
        for key, plant in listed.items()],
        'shows': [{'id': key, 'name': show['Name'], 'trades': [names.index(trade) + 1 for trade in show['Trades']],
                   'aura': show['Aura'], 'line': show['Line']} for key, show in shows.items()],
        'feeds': [[item, kind + 1, worth] for item, (kind, worth) in drops.items()],
        'gathering': gathering(), 'rules': rules()}
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'


def main():
    listed, shows, drops = plants(), showpieces(), compost()
    OUT.write_text(render_script(listed, shows, drops), encoding='utf-8', newline='\n')
    JSON_OUT.write_text(render_json(listed, shows, drops), encoding='utf-8', newline='\n')
    print(f'{len(listed)} plants, {len(shows)} showpieces and {len(drops)} drops for compost written')


if __name__ == '__main__':
    main()
