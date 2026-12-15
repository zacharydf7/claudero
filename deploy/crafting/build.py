"""Writes portal/src/crafting.json for the portal's Crafting page (#117): the materials the Artisan, the Refiner and
their helpers use, the bonus families shards roll and their weights in each gear pool, the catalysts' groups, the
offering of zeny and the refining table. It reads:
- npc/custom/bonuses.txt: the Affixes NPC's S_Family, S_Skill and S_Charm calls (the families, their weights in the
  eleven pools of F_AffixPool and their value range at each tier) and F_ItemTier's shop prices;
- npc/custom/crafting.txt: the Artificer's shards and offering, the Salvager's Shard Dust and the Essences;
- npc/custom/refiner.txt: the chances, stone tiers, stones, fee and Warding Seal.
A catalyst's group is built in a loop in crafting.txt's OnInit, which catalyst_groups() follows: it stops with an
error when the loop changes.

Rerun it after changing any of those scripts, from anywhere: python deploy/crafting/build.py
"""
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'portal/src/crafting.json'
CUSTOM = ROOT / 'npc/custom'
FAMILY = re.compile(r'callsub S_Family, ("[\d ]*"|\.SkillIds\$), "([\d ]+)", "([\d ]+)"(, 1)?;(?:\t// (.*))?')
COMMENT = re.compile(r'^\t// (.*)$')
ISSUE = re.compile(r' \(#\d+\)')
SKILL = re.compile(r'callsub S_Skill, "([\d ]+)"')
CHARM = re.compile(r'callsub S_Charm, (\d+), "([\d ]+)";')
CATALYST_LOOP = '''\tfor (.@i = 0; .@i < 10; .@i++) {
\t\t.CatalystItem[.@i] = 60186 + .@i;
\t\t.Group$[.@i] = (97 + .@i) + " " + (107 + .@i) + " " + (87 + .@i);
\t\t.CatalystItem[10 + .@i] = 60196 + .@i;
\t\t.Group$[10 + .@i] = (37 + 2 * .@i) + " " + (57 + 2 * .@i) + " " + (25 + .@i)
\t\t\t+ (.@i ? " " + (221 + .@i) + " " + (175 + .@i) : "");
\t}'''


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The items builder, for its setarray reader and its NPC splitter
items_build = _module('items_build', 'deploy/items/build.py')
array, bodies = items_build.array, items_build.bodies


def numbers(text):
    return [int(n) for n in text.split()]


def families():
    """Each family as bonuses.txt adds it: its name (the comment on its line, or on the line before; the skill power
    family's is the first sentence of the comment before its S_Skill calls), its options, its weight in each pool, its
    range at each tier (low and high for tiers 1 to 4), whether an item rolls at most one of its options, and whether
    it's the skill power family, whose options roll only for their class line."""
    body = (CUSTOM / 'bonuses.txt').read_text(encoding='utf-8')
    pools = int(re.search(r'\.Pools = (\d+);', body)[1])
    charm_weight = int(re.search(r'^S_Charm:.*?\] = (\d+);', body, re.S | re.M)[1])
    skills = [n for found in SKILL.findall(body) for n in numbers(found)]
    lines = body.splitlines()
    found = []
    for number, line in enumerate(lines):
        match = FAMILY.search(line)
        if not match:
            continue
        options, weights, ranges, exclusive, name = match.groups()
        skill = options == '.SkillIds$'
        if skill:
            start = next(i for i, text in enumerate(lines) if 'callsub S_Skill' in text)
            name = COMMENT.match(lines[start - 2])[1].split(':')[0]
        elif not name:
            name = COMMENT.match(lines[number - 1])[1]
        found.append({'name': ISSUE.sub('', name), 'options': skills if skill else numbers(options.strip('"')),
                      'weights': numbers(weights) + [0] * (pools - len(numbers(weights))), 'ranges': numbers(ranges),
                      'exclusive': bool(exclusive), 'skill': skill})
    family_of = {option: family for family in found for option in family['options']}
    for pool, options in CHARM.findall(body):
        for option in numbers(options):
            family_of[option]['weights'][int(pool)] = charm_weight
    return found


def tier_prices():
    """The shop prices F_ItemTier starts tiers 4, 3 and 2 at, lowest first."""
    body = (CUSTOM / 'bonuses.txt').read_text(encoding='utf-8')
    tier = re.search(r'function\tscript\tF_ItemTier\t\{(.*?)\n\}', body, re.S)[1]
    return sorted(int(n) for n in re.findall(r'\.@buy >= (\d+)', tier))


def catalyst_groups():
    """[catalyst item, its group's options] in item order, as crafting.txt's OnInit builds them: damage and magic
    damage against a race and resistance to it, then an element's damage, magic damage and resistance, with magic
    skill damage of the element and the weapon element for every element but Neutral."""
    if CATALYST_LOOP not in (CUSTOM / 'crafting.txt').read_text(encoding='utf-8'):
        raise SystemExit("crafting.txt's catalyst loop changed: update catalyst_groups() and CATALYST_LOOP to match")
    groups = [[60186 + i, [97 + i, 107 + i, 87 + i]] for i in range(10)]
    groups += [[60196 + i, [37 + 2 * i, 57 + 2 * i, 25 + i] + ([221 + i, 175 + i] if i else [])] for i in range(10)]
    return groups


def render():
    crafting = bodies('crafting.txt')
    refiner = bodies('refiner.txt')['Refiner#camp']
    salvager, essences = crafting['Salvager#camp'], crafting['Essences#camp']
    artificer = crafting['Artificer#camp']
    shards = array(artificer, '@shards')
    data = {
        'materials': {'shards': shards, 'dust': int(re.search(r'\.Dust = (\d+);', salvager)[1]),
                      'essences': array(essences, 'Essence'), 'stones': array(refiner, 'Stones'),
                      'seal': int(re.search(r'\.Seal = (\d+);', refiner)[1])},
        'families': families(),
        'tierPrices': tier_prices(),
        'catalysts': catalyst_groups(),
        'offering': {'options': numbers(re.search(r'\.Group\$\[20\] = "([\d ]+)";', artificer)[1]),
                     'prices': array(artificer, 'OfferPrice')[1:]},
        'refine': {'chance': array(refiner, 'Chance'), 'stoneTier': array(refiner, 'StoneTier'),
                   'fee': int(re.search(r'\.Fee = (\d+);', refiner)[1]),
                   'safe': int(re.search(r'\.Safe = (\d+);', refiner)[1])},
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
