"""Writes the Adventure Board's list of Ventures (INSTANCES.md section 14) from their scripts:
- portal/src/adventures.json: everything, for the portal's Adventures page (portal/src/adventures.ts);
- npc/custom/adventure_data.txt: the same in short, for @adventure and the Adventure Boards (npc/custom/adventure.txt).

From the scripts: each Venture's name and uniques (F_VenSetup in npc/custom/ventures.txt, the Labyrinth's in
npc/custom/labyrinth.txt), where its entrance NPC stands, the levels that NPC offers a Normal run for, and its stars
(F_VenStarText), and the waypoint the entrance asks the account to have found first. ENTRANCES and WAYPOINTS hold
what the scripts can't say. A Normal run's recommended power is the entrance's own
figure (F_RecPower in npc/custom/acts.txt), and a place's name comes from the client's mapnametable.

Rerun it after adding a Venture or changing one's uniques, entrance or stars, from anywhere:
python deploy/adventure/build.py
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
import maps  # noqa: E402

JSON_OUT = ROOT / 'portal/src/adventures.json'
NPC_OUT = ROOT / 'npc/custom/adventure_data.txt'

# By Venture number: its entrance NPC, how long a run takes, what it's known for and its play style.
ENTRANCES = {
    1: ('Farmer Hetty', 'About 10 minutes', "Act 1 leveling, and the Poring King's uniques",
        'Crowds, then one boss'),
    2: ('Prospector Wyn', 'About 15 to 25 minutes',
        'Tempering Stones, shards or gear bases, by the vein you mine', 'Holding a spot against crowds'),
    3: ('Labyrinth Warden', 'About 20 to 30 minutes', 'Paragon XP, Threads and gear, with Favors for the run',
        'A bit of everything, room by room'),
    4: ('Hoard Seeker', 'About 15 to 30 minutes',
        'Treasure: zeny, Gold Keys, Old Violet Boxes, and Radiant and Socket Shards', 'Moving fast, then one boss'),
    5: ('Tournament Herald', 'About 20 minutes', 'Class uniques: the final champion leaves the one for its class',
        'Single targets'),
    6: ('Merchant Zafir', 'About 15 minutes',
        "Act 2 leveling, a share of the cargo for every crate delivered, and Ashur's uniques",
        'Guarding a moving target'),
    7: ('Sister Maren', 'About 15 minutes',
        "Act 3 leveling, Act 3 materials, armor with Water resistance, and Bakonawa's uniques",
        'Hitting hard between dives'),
    8: ('Brother Anselm', 'About 20 minutes',
        "Act 5 leveling, Act 5 materials, a piece of gear (sometimes a Masterwork found nowhere else), and the Spirit "
        "of the Abbey's uniques",
        'Breaking spirit orbs before Asura Strike'),
}
# By Venture number: the name of the waypoint its entrance asks for, when it asks for one.
WAYPOINTS = {1: 'Wolfrun Hills', 2: 'the Burning Deep', 6: 'the Mirage Oasis', 7: 'the Rootdeep',
             8: 'Rimeholt'}
# The Labyrinth picks each floor's boss as the run goes; the Memory Eater ends it. The others name theirs in their
# setup ('BossId, or the Tournament's masked champion).
BOSSES = {3: 31440}
# Places whose mapnametable name reads wrong after "in".
PLACE_NAMES = {'guild_hall': 'the Guild Hall'}

STRING = r'"(?:[^"\\]|\\.)*"'


def strings(text):
    """The script string values in a list of arguments, with "a" + "b" joined into one."""
    values, joined = [], None
    for token in re.findall(STRING + r'|\+|,', text):
        if token == ',':
            if joined is not None:
                values.append(joined)
            joined = None
        elif token != '+':
            joined = (joined or '') + token[1:-1].replace('\\"', '"')
    if joined is not None:
        values.append(joined)
    return values


def numbers(text):
    return [int(n) for n in re.findall(r'\d+', text)]


def setup_blocks(ventures, labyrinth):
    """{venture: the script that sets its run up}: F_VenSetup's case, or the Labyrinth's OnInstanceInit."""
    body = ventures[ventures.index('function\tscript\tF_VenSetup'):]
    body = body[:body.index('\n}\n')]
    blocks = {int(m.group(1)): m.group(2) for m in re.finditer(r'\tcase (\d+):(.*?)\tbreak;', body, re.S)}
    blocks[3] = labyrinth[labyrinth.index("\t'Venture = 3;"):]
    return blocks


def field(block, name):
    match = re.search(r"\t'%s = (%s);" % (re.escape(name), STRING), block)
    return strings(match.group(1))[0]


def star_texts(ventures):
    """{venture: its five stars' texts}, as F_VenStarText gives them."""
    body = ventures[ventures.index('function\tscript\tF_VenStarText'):]
    body = body[:body.index('\n}\n')]
    first = strings(re.search(r'if \(getarg\(1\) == 0\)\s*return (%s);' % STRING, body).group(1))[0]
    default = strings(re.search(r'\.@text\$\[3\] == ""\)\s*return (%s);' % STRING, body).group(1))[0]
    stars = {}
    for m in re.finditer(r'\tcase (\d+):(.*?)\tbreak;', body, re.S):
        texts = [first, '', '', '', '']
        for assign in re.finditer(r'(?:setarray )?\.@text\$\[(\d)\](?:,| =)(.*?);', m.group(2), re.S):
            for i, text in enumerate(strings(assign.group(2))):
                texts[int(assign.group(1)) + i] = text
        texts[3] = texts[3] or default
        stars[int(m.group(1))] = texts
    return stars


def entrance(scripts, npc):
    """(map, x, y, body) of the NPC named <npc>: where it stands and its script."""
    match = re.search(r'^([a-z0-9_]+),(\d+),(\d+),\d\tscript\t%s\t[^,]+,\{(.*?)\n\}' % re.escape(npc), scripts,
                      re.M | re.S)
    return match.group(1), int(match.group(2)), int(match.group(3)), match.group(4)


def items():
    data = yaml.safe_load((ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8'))
    return {item['Id']: item['Name'] for item in data['Body'] if 'Name' in item}


def ventures():
    """The Ventures, in their numbers' order, as the portal's JSON has them."""
    venture_script = (ROOT / 'npc/custom/ventures.txt').read_text(encoding='utf-8')
    labyrinth = (ROOT / 'npc/custom/labyrinth.txt').read_text(encoding='utf-8')
    scripts = venture_script + labyrinth
    blocks = setup_blocks(venture_script, labyrinth)
    stars = star_texts(venture_script)
    names = {key.removesuffix('.rsw'): name for key, name in maps.read_table('mapnametable.txt').items()}
    item_names = items()
    out = []
    for v, (npc, length, known, style) in sorted(ENTRANCES.items()):
        block = blocks[v]
        name = field(block, "Name$")
        map_name, x, y, body = entrance(scripts, npc)
        offer = re.search(r'callfunc "F_VenOffer", %d, %s, %s, (\d+), (\d+),' % (v, STRING, STRING), body)
        levels = [int(offer.group(1)), int(offer.group(2))] if offer else None
        act = re.fullmatch(r'a(\d)_camp', map_name)
        found = re.search(r'if \(!\((#A\dWaypoints) & \(1 << (\d+)\)\)\)', body)
        uniques = numbers(re.search(r"setarray 'Uniques, ([\d, ]+);", block).group(1))
        chase = int(re.search(r"'Chase = (\d+);", block).group(1))
        boss = re.search(r"'(?:BossId|MaskedId) = (\d+);", block)
        out.append({
            'id': v, 'name': name[0].upper() + name[1:], 'npc': npc, 'map': map_name, 'x': x, 'y': y,
            'place': PLACE_NAMES.get(map_name, names[map_name]), 'act': int(act.group(1)) if act else None,
            'levels': levels,
            'waypoint': {'var': found.group(1), 'bit': int(found.group(2)), 'name': WAYPOINTS[v]} if found else None,
            # F_RecPower in npc/custom/acts.txt
            'power': (levels[0] + levels[1]) * 10 if levels else None,
            'length': length, 'knownFor': known, 'style': style,
            'uniques': [{'id': u, 'name': item_names[u]} for u in uniques],
            'chase': {'id': chase, 'name': item_names[chase]}, 'stars': stars[v],
            'boss': int(boss.group(1)) if boss else BOSSES[v],
        })
    return out


def quoted(text):
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'


def npc_text(entries):
    """adventure_data.txt's text."""
    lines = [
        '//===== Adventure data =======================================',
        '//= Written by deploy/adventure/build.py: for @adventure and the Adventure Boards (adventure.txt), each',
        "//= Venture's entrance and what it's like, by its number. Don't edit it; rerun the script.",
        '//============================================================',
        '',
        '-\tscript\tAdventure Data\t-1,{',
        '\tend;',
        '',
        'OnInit:',
        '\t$@AdvCount = %d;' % len(entries),
    ]
    for e in entries:
        v = e['id']
        low, high = e['levels'] or (0, 0)
        waypoint = e['waypoint'] or {'var': '', 'bit': 0, 'name': ''}
        uniques = ', '.join(u['name'] for u in e['uniques'])
        lines.append('\t// %s' % e['name'])
        for name, value in (('$@AdvName$', e['name']), ('$@AdvNpc$', e['npc']), ('$@AdvMap$', e['map']),
                            ('$@AdvX', e['x']), ('$@AdvY', e['y']), ('$@AdvPlace$', e['place']), ('$@AdvLow', low),
                            ('$@AdvHigh', high), ('$@AdvWayVar$', waypoint['var']), ('$@AdvWayBit', waypoint['bit']),
                            ('$@AdvWayName$', waypoint['name']), ('$@AdvLength$', e['length']),
                            ('$@AdvKnown$', e['knownFor']), ('$@AdvStyle$', e['style']), ('$@AdvUniques$', uniques),
                            ('$@AdvChase$', e['chase']['name'])):
            lines.append('\t%s[%d] = %s;' % (name, v, quoted(value) if isinstance(value, str) else value))
    lines += ['\tend;', '}', '']
    return '\n'.join(lines)


def main():
    entries = ventures()
    JSON_OUT.write_text(json.dumps({'ventures': entries}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8',
                        newline='\n')
    NPC_OUT.write_text(npc_text(entries), encoding='utf-8', newline='\n')
    print('%d Ventures written' % len(entries))


if __name__ == '__main__':
    main()
