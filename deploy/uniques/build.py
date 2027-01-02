"""Writes the skill uniques in deploy/uniques/spec.py into the game:
- db/import/item_db.yml: their entries, between DB_START and DB_END, after the hand-written uniques;
- client-patch/SystemEN/itemInfo_C.lua: their client entries, between INFO_START and INFO_END, with the base's lines
  from "Class:" on copied from the translation's;
- npc/custom/uniques.txt: their rolled bonuses (.Rolls$), on-kill code, F_UniqueEvent cases and timer labels, each
  between "<what> written by deploy/uniques/build.py" and "End of <what>" comments;
- npc/custom/loot.txt: their IDs and minimum monster levels at the end of .Uniques and .UniqueMinLevel, and the
  exclusive ones in .Exclusive;
- db/import/item_cash.yml: each but the exclusive ones in the Cash Shop's weapon, armor or accessory tab, among the
  items of its price;
- npc/custom/synergies.txt and portal/src/uniques.json: the pairs of an item that grants a skill and a unique or set piece
  that strengthens it (audit.py's synergies);
- UNIQUES.md: the skills each class can build around and the uniques that support them.
Every unique and set piece, hand-written ones too, gets a tier from its minimum monster level in loot.txt, by the
thresholds in .ChaseTierLevel: its description starts with the tier, and its level requirement is at least the tier's
lowest level. A unique whose own bonuses fall under its tier's BONUS_FLOOR gets a tier bonus that makes up the rest.
Each also opens to every class that could use it and can hold it (audit.py, #293).
Its sets go to the same files: after the hand-written sets in item_db.yml and itemInfo_C.lua, their full-set kills
and timer labels in uniques.txt, their IDs in loot.txt's .SetItems and their entries in the Cash Shop's set tab.

Then it runs deploy/sockets/build.py, which gives every unique and set piece, hand-written ones too, its copies with
more card slots (#50); run deploy/power/build.py after it.

Rerunning it replaces what it wrote before. Run it from anywhere after changing the spec:
python deploy/uniques/build.py
"""
import json
import math
import re
import runpy
import sys
import textwrap
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
sys.path.insert(0, str(ROOT / 'deploy/uniques'))
from translation import translation_files  # noqa: E402
import audit  # noqa: E402
from spec import HAND_WRITTEN, REFORGED, SETS, TARGETS, UNIQUES  # noqa: E402

EQUIP_DB = ROOT / 'db/re/item_db_equip.yml'
SKILL_DB = ROOT / 'db/re/skill_db.yml'
SKILL_TREE = ROOT / 'db/re/skill_tree.yml'
ETC_DB = ROOT / 'db/re/item_db_etc.yml'
ITEM_DB = ROOT / 'db/import/item_db.yml'
MOB_DB = ROOT / 'db/import/mob_db.yml'
OBTAINABLE = ROOT / 'portal/src/obtainable.json'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
UNIQUES_NPC = ROOT / 'npc/custom/uniques.txt'
LOOT = ROOT / 'npc/custom/loot.txt'
CASH = ROOT / 'db/import/item_cash.yml'
DOC = ROOT / 'UNIQUES.md'
SYNERGIES = ROOT / 'npc/custom/synergies.txt'
BROWSER = ROOT / 'portal/src/uniques.json'

DB_START = '\n  # Skill uniques, written by deploy/uniques/build.py from deploy/uniques/spec.py.\n'
DB_END = '  # End of skill uniques.\n'
DB_BEFORE = '\n  # Sets: pieces with small bonuses of their own'
INFO_START = '\t-- Skill uniques, written by deploy/uniques/build.py.\r\n'
INFO_END = '\t-- End of skill uniques.\r\n'
INFO_BEFORE = '\t[62001] = {\r\n'
SET_DB_START = '  # Sets, written by deploy/uniques/build.py from deploy/uniques/spec.py.\n'
SET_DB_END = '  # End of sets.\n'
SET_DB_BEFORE = '\n  # Common cards:'
SET_INFO_START = '\t-- Sets, written by deploy/uniques/build.py.\r\n'
SET_INFO_END = '\t-- End of sets.\r\n'
SET_INFO_BEFORE = '\t[64001] = {\r\n'
U, G, GRAY, E = '^C47A00', '^2E8B57', '^777777', '^000000'
# The tiers' description colors, by tier: green, blue, purple, orange, teal, rose and gold.
TIER_COLORS = [None, '^1E9E1E', '^1E64D2', '^8A2BC2', '^D2691E', '^178C8C', '^C2386B', '^A67C00']

# Random options (db/import/item_randomopt_db.yml) as description lines.
OPTIONS = {1: 'Max HP +%s', 2: 'Max SP +%s', 3: 'STR +%s', 4: 'AGI +%s', 5: 'VIT +%s', 6: 'INT +%s', 7: 'DEX +%s',
           8: 'LUK +%s', 9: 'Max HP +%s%%', 10: 'Max SP +%s%%', 11: 'Natural HP recovery +%s%%',
           12: 'SP recovery +%s%%', 13: 'ATK +%s%%', 14: 'MATK +%s%%', 16: 'ASPD +%s%%', 17: 'ATK +%s', 18: 'HIT +%s',
           19: 'MATK +%s', 20: 'DEF +%s', 21: 'MDEF +%s', 22: 'FLEE +%s', 23: 'Perfect Dodge +%s', 24: 'Critical +%s',
           158: 'Damage against medium monsters +%s%%', 159: 'Damage against large monsters +%s%%',
           164: 'Critical damage +%s%%', 166: 'Ranged physical damage +%s%%', 168: 'Healing skills +%s%%',
           170: 'Cast time -%s%%', 220: 'Melee physical damage taken -%s%%', 222: 'Water magic damage +%s%%',
           242: 'Experience from monsters +%s%%', 243: 'Zeny Find +%s%%', 244: 'Item Find +%s%%'}

# A base item's own bonuses, which its unique keeps, as description lines.
BASE_TEXT = [
    (r'bonus b(Str|Agi|Vit|Int|Dex|Luk),(\d+);', lambda m: '%s +%s' % (m[1].upper(), m[2])),
    (r'bonus bAllStats,(\d+);', lambda m: 'All stats +%s' % m[1]),
    (r'bonus bMatkRate,(\d+);', lambda m: 'MATK +%s%%' % m[1]),
    (r'bonus bMaxHP,(\d+);', lambda m: 'Max HP +%s' % m[1]),
    (r'bonus bMaxSP,(\d+);', lambda m: 'Max SP +%s' % m[1]),
    (r'bonus bMdef,(\d+);', lambda m: 'MDEF +%s' % m[1]),
    (r'bonus bDef,(\d+);', lambda m: 'DEF +%s' % m[1]),
    (r'bonus bAtkEle,Ele_(\w+);', lambda m: 'Attacks are %s element' % m[1]),
    (r'bonus2 bSubEle,Ele_(\w+),(\d+);', lambda m: 'Damage taken from the %s element -%s%%' % (m[1], m[2])),
    (r'bonus bLongAtkRate,(\d+);', lambda m: 'Ranged physical damage +%s%%' % m[1]),
    (r'bonus bSplashRange,(\d+);', lambda m: 'Normal attacks splash %s cell around the target' % m[1]),
    (r'bonus bHit,(-?\d+);', lambda m: 'HIT %+d' % int(m[1])),
    (r'bonus bCritical,(\d+);', lambda m: 'Critical +%s' % m[1]),
    (r'bonus bUnbreakableWeapon;', lambda m: 'Indestructible'),
    (r'bonus2 bAddEff,Eff_(\w+),(\d+);', lambda m: '%d%% chance to cause %s when attacking'
     % (int(m[2]) // 100, m[1].lower())),
    (r'bonus3 bAutoSpell,"(\w+)",(\d+),(\d+);', lambda m: '%s%% chance to cast %s Lv %s when attacking'
     % ('%g' % (int(m[3]) / 10), skill_names()[m[1]], m[2])),
    (r'skill "(\w+)",(\d+);', lambda m: 'Enables %s Lv %s' % (skill_names()[m[1]], m[2])),
]
# Description lines of the base worth keeping, by their label.
STAT_LINES = ('Class:', 'Attack:', 'Defense:', 'Position:', 'Weight:', 'Weapon Level:')
# Stat lines for the item_db fields a unique's stats can replace.
STAT_TEXT = {'Attack': lambda v: 'Attack:^CC0000 %d^000000' % v, 'Defense': lambda v: 'Defense:^0000FF %d^000000' % v,
             'MagicAttack': lambda v: 'MATK:^CC0000 %d^000000' % v,
             'WeaponLevel': lambda v: 'Weapon Level:^009900 %d^000000' % v}
# The minimum base Attack for a weapon, by weapon type and tier (1 to 7): mostly about the median Attack of official
# pre-renewal weapons of that type at the tier's weapon level, set by hand where there are few of them, and never below
# the tier under it. Tier 6's, here and below, are 10% over a Tier 5 one re-forged to Skyfall, and
# Tier 7's 10% over a Tier 6 one re-forged to Selvage. A weapon's level is likewise at least its tier, up to the highest
# there is, 5.
ATTACK_FLOOR = {'Dagger': (39, 73, 114, 114, 130, 215, 285), '1hSword': (39, 85, 120, 140, 160, 265, 350),
                '2hSword': (60, 115, 160, 195, 225, 370, 490), '1hSpear': (44, 102, 160, 160, 185, 305, 405),
                '2hSpear': (52, 104, 165, 170, 195, 320, 425), '1hAxe': (38, 115, 115, 140, 160, 265, 350),
                '2hAxe': (80, 120, 185, 200, 230, 380, 500), 'Mace': (37, 69, 130, 140, 160, 265, 350),
                'Staff': (15, 40, 60, 60, 70, 115, 150), '2hStaff': (15, 40, 60, 120, 140, 230, 305),
                'Bow': (29, 57, 100, 145, 165, 270, 355), 'Knuckle': (30, 57, 83, 120, 140, 230, 305),
                'Musical': (50, 97, 112, 115, 130, 215, 285), 'Whip': (45, 87, 110, 127, 145, 240, 315),
                'Book': (45, 85, 90, 125, 145, 240, 315), 'Katar': (105, 125, 125, 140, 160, 265, 350),
                'Revolver': (30, 57, 68, 68, 80, 130, 170), 'Rifle': (50, 120, 160, 160, 185, 305, 405),
                'Gatling': (30, 50, 75, 75, 85, 140, 185), 'Shotgun': (135, 195, 195, 200, 230, 380, 500),
                'Grenade': (150, 220, 220, 220, 255, 420, 555), 'Huuma': (30, 45, 55, 55, 65, 105, 140)}
# The minimum MATK for a staff, by type and tier, on the scale of renewal's staves.
MAGIC_FLOOR = {'Staff': (50, 110, 145, 170, 195, 320, 420), '2hStaff': (60, 140, 190, 215, 245, 405, 535)}
# The minimum Defense for an armor piece, by slot and tier, on the scale of renewal's armor. Accessories have none.
DEFENSE_FLOOR = {'Armor': (25, 40, 55, 75, 86, 142, 187), 'Left_Hand': (25, 45, 70, 90, 103, 170, 224),
                 'Garment': (10, 14, 18, 24, 28, 46, 61),
                 'Shoes': (8, 12, 17, 22, 25, 41, 54), 'Head': (4, 6, 8, 12, 14, 23, 30)}
# The least power a unique's own bonuses add, by slot kind and tier (1 to 7), scored as npc/custom/power.txt scores them
# (deploy/power): its script plus its rolls at their midpoints, leaving out what its base item gives (own_lines,
# hand_written_own) and the base Attack or Defense set above. Each was set at 10% over the median of the tier below
# (Tiers 2-4 in #48, once that tier's weak uniques were raised, and Tier 5 in #171), or for Tiers 6 and 7 over
# the floor a unique of the tier below reaches at Skyfall's or Selvage's gear step, and they stay put so a new unique
# doesn't shift the others. Set pieces have none: their strength is in the set's bonuses.
BONUS_FLOOR = {'weapon': (0, 136, 151, 166, 438, 578, 699), 'body': (0, 97, 136, 150, 364, 480, 581),
               'shield': (0, 96, 106, 117, 349, 461, 558), 'head': (0, 106, 132, 145, 353, 466, 564),
               'garment': (0, 82, 97, 107, 345, 455, 551), 'shoes': (0, 103, 113, 124, 383, 506, 612),
               'accessory': (0, 75, 143, 157, 397, 524, 634)}
# A unique whose own bonuses add more than twice the next tier's floor belongs in a higher tier: deploy/test_uniques.py
# flags it, to be moved up by raising its level (generated uniques) or minimum monster level (hand-written ones). The
# top tier, with no next one, stops at twice its own floor.
CEILING_FACTOR = 2
# The bonus that raises a unique to its floor, and its description: ATK for weapons (MATK for staves and weapons whose
# own bonuses are magical, MAGIC below), Max HP for armor and all stats for accessories.
TIER_BONUS = {'weapon': ('bAtkRate', 'ATK +%d%%'), 'staff': ('bMatkRate', 'MATK +%d%%'),
              'armor': ('bMaxHPrate', 'Max HP +%d%%'), 'accessory': ('bAllStats', 'All stats +%d')}
TIER_BONUS_MARK = ' // Tier bonus'
EFFECT_MARK = ' // Effect %d'
MAGIC = re.compile(r'\bbonus\s+b(?:MatkRate|Matk|Castrate|VariableCastrate|HealPower)\b', re.I)
TIER_BONUS_TEXT = 'Tier bonus: '
# An endgame unique's lines about refining: the step its effect takes, and its fusion slots (F_Fuse in crafting.txt).
STEP_TEXT = G + 'At +15: %s' + E
TOP_TEXT = G + 'At +20: %s' + E
FUSION_TEXT = GRAY + 'Holds 1 fused bonus, and a second at +20' + E


_skills = None


def skill_names():
    """Each skill's name as the game shows it, by its constant."""
    global _skills
    if _skills is None:
        _skills = {s['Name']: s.get('Description', s['Name'])
                   for s in yaml.safe_load(SKILL_DB.read_text(encoding='utf-8'))['Body']}
    return _skills


def aegis(name):
    return re.sub(r'\W', '', name.replace(' ', '_').replace('-', '_'))


# An endgame unique, by tier, costs about 40 hours of Marks in the bands it's for (PROGRESSION.md, portal/src/calc).
ENDGAME_PRICES = {5: 525, 6: 600, 7: 675}
# A shadow set piece: a set's three pieces take about 40 hours of the band's Marks left for chase items (PROGRESSION.md,
# portal/src/calc/pace.ts shadowSetTimes).
SHADOW_PRICE = 200


def price(level):
    """Marks in the Cash Shop, like the hand-written uniques: 100, and 5 more for each level past 10, up to the tier's
    ENDGAME_PRICES."""
    return min(ENDGAME_PRICES.get(tier(level), ENDGAME_PRICES[5]), max(100, 100 + 5 * (level - 10)))


_tiers = None


def tiers():
    """loot.txt's .ChaseTierLevel and .ChaseName$: each tier's lowest minimum monster level and its name, by tier."""
    global _tiers
    if _tiers is None:
        loot = LOOT.read_text(encoding='utf-8')
        levels = re.search(r'setarray \.ChaseTierLevel, ([\d, ]+);', loot).group(1)
        names = re.search(r'setarray \.ChaseName\$, (.*?);', loot).group(1)
        _tiers = [int(n) for n in levels.split(',')], re.findall(r'"(.*?)"', names)
    return _tiers


def tier(level):
    """The tier of a unique or set that drops from monsters of the given level and up."""
    levels, _ = tiers()
    return max(t for t in range(1, len(levels)) if level >= levels[t])


def floor_stat(item):
    """The stat the tier floors set for item, and the type they go by: ('Attack', weapon type), ('Defense', slot), or
    None."""
    if item['Type'] == 'Weapon':
        return 'Attack', item['SubType']
    if item['Type'] == 'Armor':
        slots = list(item.get('Locations', {}))
        return 'Defense', 'Head' if any(s.startswith('Head') for s in slots) else slots[0]
    return None


def table_floor(stat, t):
    """The floor ATTACK_FLOOR or DEFENSE_FLOOR gives stat (a floor_stat) in tier t."""
    table = ATTACK_FLOOR if stat[0] == 'Attack' else DEFENSE_FLOOR
    return table[stat[1]][t - 1] if stat[1] in table else 0


def lifted(items):
    """The floor of each (floor_stat, tier) among items, a list of (tier, floor_stat, base value): the higher of its
    table floor and the strongest lower-tier item of the same floor_stat, counting that item as already raised to its
    own floor."""
    out, best = {}, {}
    for t, stat, value in sorted(items, key=lambda i: i[0]):
        if (stat, t) not in out:
            strongest_lower = max([v for (s, u), v in best.items() if s == stat and u < t], default=0)
            out[stat, t] = max(table_floor(stat, t), strongest_lower)
        best[stat, t] = max(best.get((stat, t), 0), value, out[stat, t])
    return out


def hand_written_levels():
    """The lowest monster level of each hand-written unique and set piece (in loot.txt's drop arrays but not
    generated), by item ID."""
    loot = LOOT.read_text(encoding='utf-8')
    generated = {u.id for u in UNIQUES} | {p.id for s in SETS for p in s.pieces}
    return {item_id: level for item_id, level in drop_pairs(loot, 'Uniques', 'UniqueMinLevel')
            + drop_pairs(loot, 'SetItems', 'SetItemMinLevel') if item_id not in generated}


def tier_items():
    """Every unique and set piece, as (tier, floor_stat, base value) for lifted(), skipping those without a stat to
    floor. Hand-written ones come from item_db.yml as the last build left them, so a raise written there stays even
    after the item that caused it is weakened or moved: lower such an entry by hand if it should go back down."""
    equip = equip_db()
    items = [({**equip[u.base], **u.stats}, u.level) for u in UNIQUES]
    items += [(equip[p.base], s.level) for s in SETS for p in s.pieces]
    levels = hand_written_levels()
    items += [(i, levels[i['Id']]) for i in yaml.safe_load(ITEM_DB.read_text(encoding='utf-8'))['Body']
              if i['Id'] in levels]
    return [(tier(level), floor_stat(item), item.get(floor_stat(item)[0], 0)) for item, level in items
            if floor_stat(item)]


_lift = None


def foxtail(item):
    """Whether an item is a Foxtail staff made for a Summoner's physical skills, with no MATK."""
    return item.get('SubType') == 'Staff' and 'Summoner' in item.get('Jobs', {}) and not item.get('MagicAttack')


def floors(item, level):
    """The item_db fields of item (an item_db entry, or a base with its replacements) that are under the floors of
    tier(level), with the floors' values. A weapon's level is at least its tier, up to 5; its Attack, or an armor piece's
    Defense, is at least the table floor and at least the strongest lower-tier unique or set piece of its type."""
    global _lift
    if _lift is None:
        _lift = lifted(tier_items())
    t, out, stat = tier(level), {}, floor_stat(item)
    if item['Type'] == 'Weapon' and item.get('WeaponLevel', 1) < min(t, 5):
        out['WeaponLevel'] = min(t, 5)
    if stat and item.get(stat[0], 0) < _lift.get((stat, t), table_floor(stat, t)):
        out[stat[0]] = _lift.get((stat, t), table_floor(stat, t))
    magic = MAGIC_FLOOR[item['SubType']][t - 1] if item.get('SubType') in MAGIC_FLOOR and not foxtail(item) else 0
    if item.get('MagicAttack', 0) < magic:
        out['MagicAttack'] = magic
    return out


def slot_kind(item):
    """The BONUS_FLOOR kind of a weapon or armor item_db entry."""
    if item['Type'] == 'Weapon':
        return 'weapon'
    slots = set(item.get('Locations', {}))
    for kind, names in (('body', {'Armor'}), ('shield', {'Left_Hand'}), ('garment', {'Garment'}), ('shoes', {'Shoes'}),
                        ('head', {'Head_Top', 'Head_Mid', 'Head_Low'})):
        if slots & names:
            return kind
    return 'accessory'


_power = None


def bonus_power(script, rolls, item_id=None):
    """The power of script plus rolls ((option, low, high) triples) at their midpoints, and of item_id's aura if it has
    one, as deploy/power scores them."""
    global _power
    if _power is None:
        _power = runpy.run_path(str(ROOT / 'deploy/power/build.py'))
        _power['per100'], _power['flat'] = _power['options']()
    total = _power['script_power'](script, {}) + _power['aura_power'](item_id)
    for option, low, high in rolls:
        total += (low + high) / 2 * _power['per100'].get(option, 0) / 100 + _power['flat'].get(option, 0)
    return total


def tier_bonus(item, level, script, rolls):
    """The (bonus, value) that raises a unique of tier(level) to its BONUS_FLOOR, or None when it's at or above the
    floor. item is its item_db entry (or its base with replacements) and script is its script without a tier bonus."""
    kind = slot_kind(item)
    short = BONUS_FLOOR[kind][tier(level) - 1] - bonus_power(script, rolls, item.get('Id'))
    if short <= 0:
        return None
    if kind == 'weapon':
        staff = item['SubType'] in ('Staff', '2hStaff') and not foxtail(item)
        kind = 'staff' if staff or MAGIC.search(script) else 'weapon'
    elif kind != 'accessory':
        kind = 'armor'
    bonus = TIER_BONUS[kind][0]
    return bonus, math.ceil(short / _power['WEIGHT'][bonus.lower()])


def bonus_ceiling(item, level):
    """The most power a unique's own bonuses may add in tier(level)."""
    floors = BONUS_FLOOR[slot_kind(item)]
    return CEILING_FACTOR * floors[min(tier(level), len(floors) - 1)]


def tier_bonus_script(bonus):
    return 'bonus %s,%d;%s' % (bonus[0], bonus[1], TIER_BONUS_MARK)


def tier_bonus_text(bonus):
    text = next(text for name, text in TIER_BONUS.values() if name == bonus[0])
    return U + TIER_BONUS_TEXT + text % bonus[1] + E


def unique_stats(u):
    """A unique's replacements for its base's fields: its own stats, raised to its tier's floors."""
    base = equip_db()[u.base]
    return {**u.stats, **floors({**base, **u.stats}, u.level)}


def required_level(level, own):
    """The level requirement of an item of tier(level) whose base requires own (None for none)."""
    return max(own or 1, tiers()[0][tier(level)])


def tier_title(level, what):
    """The description's first line, like "Tier 2 Veteran Unique" in the tier's color."""
    t = tier(level)
    return '%sTier %d %s %s%s' % (TIER_COLORS[t], t, tiers()[1][t], what, E)


def tier_word(level, what):
    """what, like "unique", as "Tier 2 unique" in the tier's color, for the unidentified description."""
    t = tier(level)
    return '%sTier %d %s%s' % (TIER_COLORS[t], t, what, E)


def event_call(item_id, arg):
    return '"{ callfunc \\"F_UniqueEvent\\",%d%s; }"' % (item_id, ',' + arg if arg else '')


def with_events(script, item_id):
    return re.sub(r'\bEVENT(?::(\d+))?', lambda m: event_call(item_id, m[1]), script)


def growing(code, grows):
    """code with each timed bonus (bonus_script) it gives made to grow with what gives it, by the call `grows`, as the
    bonuses in its item script do. One that starts with norefinescale keeps its values."""
    return re.sub(r'bonus_script "\{ (?!norefinescale)(" \+ )?',
                  lambda m: 'bonus_script "{ " + callfunc(%s) + %s' % (grows, '' if m[1] else '"'), code)


def unique_grows(u):
    return '"F_Grows", %d' % u.id


def set_grows(s):
    """The timed bonuses of a set all come from having every piece on."""
    return '"F_SetGrows", %d, %d' % (s.pieces[0].id, s.pieces[-1].id)


def own_lines(u):
    """Spec unique u's script without its base's: what its own power is scored on."""
    lines = []
    for n, (_, script) in enumerate(u.effects, 1):
        if script:
            effect = with_events(script, u.id).split('\n')
            # One effect that several skills set off, each with its own event argument, scores once (deploy/power).
            lines += [line + EFFECT_MARK % n for line in effect] if script.count('EVENT:') > 1 else effect
    assert ('F_UniqueEvent' in '\n'.join(lines)) == bool(u.event), '%s: EVENT and event go together' % u.name
    return lines


def script_lines(u, base):
    return [line for line in base.get('Script', '').splitlines() if line.strip()] + own_lines(u)


def unique_tier_bonus(u, base):
    """The tier bonus of spec unique u. A plain base item has its base's bonuses too, so only u's own count."""
    return tier_bonus({**base, **u.stats, 'Id': u.id}, u.level, '\n'.join(own_lines(u)), u.rolls)


# What the Crazy Quilt does, which every set piece's script has in it, the hand-written ones' (62001 to 62021), too: it
# counts as another piece of the set, or two from +15, and each full set adds to its wearer's damage.
QUILT_COUNTS = '.@n += isequipped(61799) * (getequiprefinerycnt(EQI_GARMENT) >= 15 ? 2 : 1);'
QUILT_ADDS = ('if (.@n >= %d && isequipped(61799)) { norefinescale; bonus2 bAddClass,Class_All,5; '
              'bonus2 bMagicAddClass,Class_All,5; }')
# What ranks past 5 add to a set's bonuses, in every set piece's script as well: 1% for each that all of the pieces that
# count have, and All stats +2 at every fifth from 10 on that the whole set has. Each takes the set's first and last
# piece and how many count.
SET_SCALE = 'refinescale 95 + max(5, wornrank(%d,%d,%d));'
SET_STATS = 'if (.@n >= %d) { bonus bAllStats,max(5, wornrank(%d,%d,%d)) / 5 * 2 - 2; }'


def set_script_lines(s, i):
    """The script of the set's piece i: its own bonuses, then the set's, which only the lowest worn piece adds and which
    grow with the set's ranks, not with the piece's."""
    piece = s.pieces[i]
    lines = [script for _, script in piece.effects]
    ids = [p.id for p in s.pieces]
    lines.append('norefinescale;')
    lines += ['.@n = %s;' % ' + '.join('isequipped(%d)' % n for n in ids), QUILT_COUNTS]
    tiers = [SET_STATS % (len(ids), ids[0], ids[-1], len(ids))]
    tiers += ['if (.@n >= %d) { %s }' % (n, ' '.join([SET_SCALE % (ids[0], ids[-1], n)]
                                                     + [script for _, script in bonuses if script]))
              for n, bonuses in sorted(s.bonuses.items())]
    tiers.append(QUILT_ADDS % len(ids))
    tiers = [with_events(tier, ids[0]) for tier in tiers]
    if i == 0:
        lines += tiers
    else:
        lines.append('if (%s) { %s }' % (' && '.join('!isequipped(%d)' % n for n in ids[:i]), ' '.join(tiers)))
    assert ('F_UniqueEvent' in '\n'.join(lines)) == bool(s.event), '%s: EVENT and event go together' % s.name
    return lines


JOBS = {'all': None, 'nonovice': {'All': True, 'Novice': False, 'SuperNovice': False}, 'alchemist': {'Alchemist': True},
        'supernovice': {'SuperNovice': True}}
JOBS_TEXT = {'all': 'Jobs:^6666CC All^000000', 'nonovice': 'Jobs:^6666CC All except Novice^000000',
             'alchemist': 'Jobs:^6666CC Alchemist^000000', 'supernovice': 'Jobs:^6666CC Super Novice^000000'}
# item_db's jobs, each with its names from level 100 on, when only third classes and the expanded ones are left. It
# counts a third class as its second class.
ITEM_JOBS = {'Novice': [], 'SuperNovice': ['Super Novice'], 'Swordman': [], 'Knight': ['Rune Knight'],
             'Crusader': ['Royal Guard'], 'Mage': [], 'Wizard': ['Warlock'], 'Sage': ['Sorcerer'], 'Archer': [],
             'Hunter': ['Ranger'], 'BardDancer': ['Minstrel', 'Wanderer'], 'Acolyte': [], 'Priest': ['Archbishop'],
             'Monk': ['Sura'], 'Merchant': [], 'Blacksmith': ['Mechanic'], 'Alchemist': ['Genetic'], 'Thief': [],
             'Assassin': ['Guillotine Cross'], 'Rogue': ['Shadow Chaser'], 'Taekwon': [],
             'StarGladiator': ['Star Emperor'], 'SoulLinker': ['Soul Reaper'], 'Gunslinger': [],
             'Rebellion': ['Rebellion'], 'Ninja': [], 'KagerouOboro': ['Kagerou', 'Oboro'], 'Summoner': ['Summoner'],
             'Spirit_Handler': []}
# Those whose names in skill_tree.yml differ.
JOB_NAMES = {'SuperNovice': ['Supernovice'], 'BardDancer': ['Bard', 'Dancer'], 'StarGladiator': ['Star_Gladiator'],
             'SoulLinker': ['Soul_Linker'], 'KagerouOboro': ['Kagerou', 'Oboro']}
# The classes reached only by rebirth, the transcendent one first, with the Classes of an item only they fit.
REBORN = {'Knight': ['Lord_Knight', 'reborn Rune_Knight', 'Dragon_Knight'],
          'Crusader': ['Paladin', 'reborn Royal_Guard', 'Imperial_Guard'],
          'Wizard': ['High_Wizard', 'reborn Warlock', 'Arch_Mage'],
          'Sage': ['Professor', 'reborn Sorcerer', 'Elemental_Master'],
          'Hunter': ['Sniper', 'reborn Ranger', 'Windhawk'],
          'BardDancer': ['Clown', 'Gypsy', 'reborn Minstrel', 'reborn Wanderer', 'Troubadour', 'Trouvere'],
          'Priest': ['High_Priest', 'reborn Archbishop', 'Cardinal'],
          'Monk': ['Champion', 'reborn Sura', 'Inquisitor'],
          'Blacksmith': ['Whitesmith', 'reborn Mechanic', 'Meister'],
          'Alchemist': ['Creator', 'reborn Genetic', 'Biolo'],
          'Assassin': ['Assassin_Cross', 'reborn Guillotine_Cross', 'Shadow_Cross'],
          'Rogue': ['Stalker', 'reborn Shadow_Chaser', 'Abyss_Chaser']}
REBORN_CLASSES = ('Upper', 'Third_Upper', 'Fourth')
# The names from level 200 on, when only fourth classes are left.
FOURTH = {'SuperNovice': 'Hyper Novice', 'Knight': 'Dragon Knight', 'Crusader': 'Imperial Guard', 'Wizard': 'Arch Mage',
          'Sage': 'Elemental Master', 'Hunter': 'Windhawk', 'BardDancer': 'Troubadour and Trouvere', 'Priest': 'Cardinal',
          'Monk': 'Inquisitor', 'Blacksmith': 'Meister', 'Alchemist': 'Biolo', 'Assassin': 'Shadow Cross',
          'Rogue': 'Abyss Chaser', 'StarGladiator': 'Sky Emperor', 'SoulLinker': 'Soul Ascetic', 'Rebellion': 'Night Watch',
          'KagerouOboro': 'Shinkiro and Shiranui', 'Spirit_Handler': 'Spirit Handler'}
FOURTH_BY_GENDER = {'Male': 'Troubadour', 'Female': 'Trouvere'}
# A bonus that strengthens the wearer's own skill or reacts to it, rather than casting one for them.
OWN_SKILL = re.compile(r'bonus2 b\w+,"([A-Z]+_\w+)"|bAutoSpellOnSkill,"(\w+)"|autobonus3 ".*?",\d+,\d+,"(\w+)"')


_learns = {}


def learns(reborn=True):
    """The skills each item_db job can learn, with its earlier classes' and, for a second class, its later ones'. With
    reborn=False, only those it can learn without rebirth."""
    if reborn not in _learns:
        tree = {job['Job']: job for job in yaml.safe_load(SKILL_TREE.read_text(encoding='utf-8'))['Body']}
        line = {name: {name, *(entry.get('Inherit') or {})} for name, entry in tree.items()}
        if not reborn:
            after = {name for names in REBORN.values() for name in names}
            line = {name: classes for name, classes in line.items() if not classes & after}
        _learns[reborn] = {}
        for job, later in ITEM_JOBS.items():
            names = set(JOB_NAMES.get(job, [job]))
            _learns[reborn][job] = {skill['Name'] for name, classes in line.items()
                                    if name in names or later and names & classes
                                    for at in classes for skill in tree[at].get('Tree') or []}
    return _learns[reborn]


def skill_limits(skills, item):
    """The item_db fields that limit an item tied to these skills: Jobs, those of its own (an item_db entry, or a base)
    that can learn at least one of them, and Classes if they can only after rebirth. Empty if it leaves out nobody."""
    own = item.get('Jobs') or {'All': True}
    worn = [job for job in ITEM_JOBS if own.get(job, own.get('All'))]
    able = [job for job in worn if learns()[job] & skills]
    assert able, '%s: none of its jobs learns any of %s' % (item['Name'], sorted(skills))
    jobs = {'Jobs': {job: True for job in sorted(able)}}
    if not any(learns(reborn=False)[job] & skills for job in able):
        return {**jobs, 'Classes': {name: True for name in REBORN_CLASSES}}
    return {} if able == worn else jobs


def own_skills(script, skills=()):
    """The skills an item is tied to: those its script strengthens or reacts to, or else those given, the ones it was
    made for. None of them if it grants one itself, since then anybody can use it."""
    skills = {skill for found in OWN_SKILL.findall(script) for skill in found if skill} or set(skills)
    return set() if skills & set(re.findall(r'\bskill "(\w+)"', script)) else skills


def in_words(names):
    """'A, B and C'."""
    return ' and '.join(filter(None, [', '.join(names[:-1]), *names[-1:]]))


def job_names(limits, level):
    """What the classes in these skill_limits are called at this level."""
    if level >= 200:
        return [FOURTH[job] for job in ITEM_JOBS if job in limits['Jobs'] and job in FOURTH]
    names = [name for job in ITEM_JOBS if job in limits['Jobs']
             for name in (REBORN[job] if 'Classes' in limits else ITEM_JOBS[job] if level >= 100
                          else JOB_NAMES.get(job, [job]))]
    return [{'Supernovice': 'Super Novice'}.get(name, name).replace('_', ' ') for name in names]


def jobs_text(limits, level, gender=None):
    """The Jobs line of an item with these skill_limits, this level and, for an instrument or a whip, this Gender."""
    names = [FOURTH_BY_GENDER[gender]] if gender and level >= 200 else job_names(limits, level)
    return 'Jobs:^6666CC %s^000000' % in_words(names)


def wearers_text(fits, level, novice=False):
    """The Jobs line of an item these of audit.py's JOBS can wear, and Novices or not: a first class and all it leads to go
    by one name, and where few are left out, the line names those instead."""
    def listed(jobs, names=()):
        whole = [name for name, family in audit.FAMILIES.items() if family <= jobs]
        rest = jobs.difference(*(audit.FAMILIES[name] for name in whole))
        return in_words([in_words(whole) + ' classes'] * bool(whole) + [*names, *job_names({'Jobs': rest}, level)])

    left_out = set(audit.JOBS) - fits
    if len(left_out) > 8:
        return 'Jobs:^6666CC %s^000000' % listed(fits, ['Novice'] * novice)
    but = listed(left_out, ['Novice'] * (not novice))
    return 'Jobs:^6666CC All%s^000000' % (but and ' except ' + but)


def unique_limits(u):
    """The skill_limits of a spec unique, or empty where its own jobs or its base's stand."""
    base = equip_db()[u.base]
    skills = not u.jobs and own_skills('\n'.join(script_lines(u, base)), u.skills)
    limits = skill_limits(skills, base) if skills else {}
    if u.level >= 200 and 'Classes' in limits:
        limits['Classes'] = {'Fourth': True}
    return limits


class Literal(str):
    pass


yaml.SafeDumper.add_representer(Literal, lambda dumper, s: dumper.represent_scalar('tag:yaml.org,2002:str', s,
                                                                                    style='|'))


def item_db_block(equip):
    out = []
    for u in UNIQUES:
        base = equip[u.base]
        item = {'Id': u.id, 'AegisName': aegis(u.name), 'Name': u.name}
        for key, value in base.items():
            if key not in ('Id', 'AegisName', 'Name', 'Script', 'Flags', 'EquipLevelMin', 'Trade'):
                item[key] = value
        item['EquipLevelMin'] = u.level
        item['Refineable'] = True  # whatever the base, since refining scales a unique's bonuses (#154)
        if u.jobs:
            item.pop('Jobs', None)
            item.update({'Jobs': JOBS[u.jobs]} if JOBS[u.jobs] else {})
        else:
            item.update(unique_limits(u))
        item.update(unique_stats(u))
        if 'View' in equip.get(u.look, {}):
            item['View'] = equip[u.look]['View']
        item['Flags'] = {'DropEffect': 'RED_PILLAR'}
        lines = script_lines(u, base)
        bonus = unique_tier_bonus(u, base)
        item['Script'] = Literal('\n'.join(lines + ([tier_bonus_script(bonus)] if bonus else [])) + '\n')
        if u.rolls or u.starts:
            item['EquipScript'] = Literal('deltimer "Uniques::OnRollEquipped";\naddtimer 1, "Uniques::OnRollEquipped";\n')
        dumped = yaml.safe_dump([item], sort_keys=False, allow_unicode=True, width=1000)
        out += ['  ' + line for line in dumped.rstrip('\n').split('\n')]
    return DB_START + '\n'.join(out) + '\n' + DB_END


def set_db_block(equip):
    out = []
    for s in SETS:
        for i, piece in enumerate(s.pieces):
            base = equip[piece.base]
            item = {'Id': piece.id, 'AegisName': aegis(piece.name), 'Name': piece.name}
            for key, value in base.items():
                if key == 'Locations' and s.jobs and JOBS[s.jobs]:
                    item['Jobs'] = JOBS[s.jobs]
                if key not in ('Id', 'AegisName', 'Name', 'Script', 'Flags') and not (key == 'Jobs' and s.jobs):
                    item[key] = value
            # The official database spells the type both ways; the builders and the portal read ShadowGear.
            if item.get('Type', '').lower() == 'shadowgear':
                item['Type'] = 'ShadowGear'
            if 'View' in equip.get(piece.look, {}):
                item['View'] = equip[piece.look]['View']
            item.update(floors(item, s.level))
            level = required_level(s.level, item.get('EquipLevelMin'))
            if level > 1:
                item['EquipLevelMin'] = level
            item['Flags'] = {'DropEffect': 'GREEN_PILLAR'}
            item['Script'] = Literal('\n'.join(set_script_lines(s, i)) + '\n')
            dumped = yaml.safe_dump([item], sort_keys=False, allow_unicode=True, width=1000)
            out += ['  ' + line for line in dumped.rstrip('\n').split('\n')]
    return SET_DB_START + '\n'.join(out) + '\n' + SET_DB_END


def base_text(u, base):
    lines = []
    for statement in (s.strip() for s in base.get('Script', '').splitlines() if s.strip()):
        for pattern, text in BASE_TEXT:
            m = re.fullmatch(pattern, statement)
            if m:
                lines.append(text(m))
                break
        else:
            sys.exit("%s: can't describe its base's bonus %s" % (u.name, statement))
    return lines


def lua_string(text):
    assert '"' not in text and '\\' not in text, text
    return '"%s"' % text


# The translation's renewal names for classes and gear types, and this server's.
CLASSIC = (('Swordsman', 'Swordman'), ('Taekwon Boy/Girl', 'Taekwon'), ('All Jobs except', 'All except'),
           ('All classes except', 'All except'))
CLASSIC_TYPES = {'Shoes': 'Footgear', 'Knuckle': 'Claw'}


def classic_lines(lines):
    """A renewal description's stat and requirement lines in the wording this server's own items use."""
    def jobs(text):
        for official, ours in CLASSIC:
            text = text.replace(official, ours)
        return re.sub(r', ([\w ]+) and Druid classes', r' and \1 classes', text)   # Druids can't be played here

    out, required = [], False
    for line in lines:
        m = re.fullmatch(r'\^0000CC(Type|Attack|Defense|Position|Weight|Weapon Level|Requirement):\^000000 ?(.*)', line)
        if not m:
            # Under "Requirement:" come a level, if any, and the jobs.
            out.append('Jobs:^6666CC %s^000000' % jobs(line) if required and not line.startswith('Base Level') else line)
        elif m[1] == 'Requirement':
            required = True
            if m[2]:
                out.append('Jobs:^6666CC %s^000000' % jobs(m[2].replace('None', 'All')))
        else:
            name, color = {'Type': ('Class', '6666CC'), 'Attack': ('Attack', 'CC0000'), 'Position': ('Position', '6666CC'),
                           'Defense': ('Defense', '0000FF')}.get(m[1], (m[1], '009900'))
            out.append('%s:^%s %s^000000' % (name, color, CLASSIC_TYPES.get(m[2], m[2]) if name == 'Class' else m[2]))
    return out


class Official:
    """An item's entry in the official translation's itemInfo.lua: its fields, stat lines and Jobs line."""

    def __init__(self, official, item_id):
        self.entry = re.search(r'\n\t?\[%d\] = \{\r?\n(.*?)\r?\n\t\},' % item_id, official, re.S).group(1)
        description = re.search(r'identifiedDescriptionName = \{(.*?)\}',
                                self.entry.split('\tidentifiedDisplayName')[1], re.S).group(1)
        lines = classic_lines([line.strip().rstrip(',').strip('"') for line in description.splitlines() if line.strip()])
        self.stats = [line for line in lines if line.startswith(STAT_LINES)]
        self.jobs = [line for line in lines if line.startswith('Jobs:')][:1]  # 5214's description lists the Jobs line twice

    def get(self, key):
        return re.search(r'\t%s = ("[^"]*"|\d+)' % key, self.entry).group(1)


def info_entry(item_id, name, kind, color, lines, base, look=None):
    """look, an Official whose sprite and icon the item takes, defaults to base."""
    look = look or base
    return ['\t[%d] = {' % item_id,
            '\t\tunidentifiedDisplayName = "%s",' % kind,
            '\t\tunidentifiedResourceName = %s,' % look.get('unidentifiedResourceName'),
            '\t\tunidentifiedDescriptionName = { "An unidentified %s item.", '
            '"Use a ^6666CCMagnifier^000000 to reveal it." },' % color,
            '\t\tidentifiedDisplayName = %s,' % lua_string(name),
            '\t\tidentifiedResourceName = %s,' % look.get('identifiedResourceName'),
            '\t\tidentifiedDescriptionName = { %s },' % ', '.join(lua_string(line) for line in lines),
            '\t\tslotCount = %s,' % base.get('slotCount'),
            '\t\tClassNum = %s,' % look.get('ClassNum'),
            '\t\tcostume = false',
            '\t},']


def set_info_block(official):
    out = []
    for s in SETS:
        for piece in s.pieces:
            base = Official(official, piece.base)
            lines = [tier_title(s.level, 'Set: ' + s.name), piece.flavor] + [G + text + E for text, _ in piece.effects]
            lines += [GRAY + p.name + E for p in s.pieces]
            lines += [G + '%d pieces: %s' % (n, ', '.join(text for text, _ in bonuses if text)) + E
                      for n, bonuses in sorted(s.bonuses.items())]
            lines += stat_lines(base.stats, floors(equip_db()[piece.base], s.level))
            level = required_level(s.level, equip_db()[piece.base].get('EquipLevelMin'))
            lines += ['Level Requirement:^009900 %d^000000' % level] if level > 1 else []
            lines += [JOBS_TEXT[s.jobs]] if s.jobs else base.jobs
            kind = 'Set %s' % base.get('unidentifiedDisplayName').strip('"').removeprefix('Unidentified ')
            look = Official(official, piece.look) if piece.look else None
            out += info_entry(piece.id, piece.name, kind, tier_word(s.level, 'set'), lines, base, look)
    return SET_INFO_START + '\r\n'.join(out) + '\r\n' + SET_INFO_END


def stat_line(line, stats):
    """The base's stat line, or its replacement when stats changes its field."""
    key = line.split(':')[0].replace(' ', '')
    return STAT_TEXT[key](stats[key]) if key in stats and key in STAT_TEXT else line


def stat_lines(lines, stats):
    """The base's stat lines with stats' fields replaced, plus a line before the Weight line for each of stats' fields
    they lack."""
    out = [stat_line(line, stats) for line in lines]
    have = {line.split(':')[0].replace(' ', '') for line in lines}
    extra = [STAT_TEXT[key](value) for key, value in stats.items() if key in STAT_TEXT and key not in have]
    at = next((i for i, line in enumerate(out) if line.startswith('Weight:')), len(out))
    return out[:at] + extra + out[at:]


def item_info_block(official):
    out = []
    for u in UNIQUES:
        base = Official(official, u.base)
        lines = [tier_title(u.level, 'Unique'), u.flavor]
        # Bonuses for wearing another item (isequipped) get the sets' green to stand out from the unique's effects.
        lines += [(G if script and 'isequipped(' in script else U) + text + E for text, script in u.effects if text]
        lines += [U + OPTIONS[option] % ('%d~%d' % (low, high)) + E for option, low, high in u.rolls]
        lines += [STEP_TEXT % u.step] if u.step else []
        lines += [TOP_TEXT % u.top] if u.top else []
        bonus = unique_tier_bonus(u, equip_db()[u.base])
        lines += [tier_bonus_text(bonus)] if bonus else []
        lines += [FUSION_TEXT] if u.step else []
        lines += base_text(u, equip_db()[u.base]) + stat_lines(base.stats, unique_stats(u))
        lines += [] if base.stats else accessory_stats(equip_db()[u.base])
        lines += ['Level Requirement:^009900 %d^000000' % u.level]
        limits = unique_limits(u)
        lines += ([JOBS_TEXT[u.jobs]] if u.jobs
                  else [jobs_text(limits, u.level, equip_db()[u.base].get('Gender'))] if limits
                  else base_jobs(base, equip_db()[u.base]))
        kind = 'Unique %s' % base.get('unidentifiedDisplayName').strip('"').removeprefix('Unidentified ')
        look = Official(official, u.look) if u.look else None
        out += info_entry(u.id, u.name, kind, tier_word(u.level, 'unique'), lines, base, look)
    return INFO_START + '\r\n'.join(out) + '\r\n' + INFO_END


def accessory_stats(item):
    """Stat lines for an accessory base whose translation has none."""
    assert list(item['Locations']) == ['Both_Accessory'], item['Id']
    return ['Class:^6666CC Accessory^000000', 'Weight:^009900 %g^000000' % (item.get('Weight', 0) / 10)]


def base_jobs(base, item):
    """The base's Jobs line, written from item when the translation's is missing or names a gender the item doesn't
    require."""
    if base.jobs and ('Gender' in item or not re.search('(Male|Female) Only', base.jobs[0])):
        return base.jobs
    for key, text in JOBS_TEXT.items():
        if item.get('Jobs', {'All': True}) == (JOBS[key] or {'All': True}):
            return [text]
    sys.exit('%d: no Jobs line for %s' % (item['Id'], item.get('Jobs')))


_equip = None


def equip_db():
    global _equip
    if _equip is None:
        _equip = {item['Id']: item for item in yaml.safe_load(EQUIP_DB.read_text(encoding='utf-8'))['Body']}
    return _equip


def replace_between(text, start, end, body):
    """Puts body between the start and end lines, which must be there already."""
    i, j = text.index(start) + len(start), text.index(end)
    return text[:i] + body + text[j:]


def indent(code, tabs):
    return ''.join('\t' * tabs + line + '\n' if line else '\n' for line in code.split('\n'))


def shadow_pieces():
    """The set pieces on shadow gear bases, which the Cash Shop and the portal sell at SHADOW_PRICE."""
    return [p for s in SETS for p in s.pieces if equip_db()[p.base]['Type'].lower() == 'shadowgear']


def write_npc():
    text = UNIQUES_NPC.read_text(encoding='utf-8')
    rolls = ''.join('\t.Rolls$[%d] = "%s";\n' % (u.id, ' '.join('%d %d %d' % r for r in u.rolls)) for u in UNIQUES
                    if u.rolls)
    text = replace_between(text, '\t// Skill uniques\' rolls, written by deploy/uniques/build.py.\n',
                           '\t// End of skill uniques\' rolls.\n', rolls)
    marks = ''.join('\t.Marks[%d] = %d;\t// %s\n' % (u.id, price(u.level), u.name) for u in UNIQUES
                    if tier(u.level) >= 5 and not u.exclusive)
    marks += ''.join('\t.Marks[%d] = %d;\t// %s\n' % (p.id, SHADOW_PRICE, p.name) for p in shadow_pieces())
    text = replace_between(text, '\t// The portal\'s prices in Marks, written by deploy/uniques/build.py.\n',
                           '\t// End of the portal\'s prices.\n', marks)
    text = replace_between(text, '\t// by deploy/uniques/build.py.\n', '\t// End of Act uniques that re-forge.\n',
                           '\tsetarray .Reforge, %s;\n' % ', '.join(str(u.id) for u in REFORGED))
    kills = ''.join('\t// %s\n\tif (isequipped(%d)) {\n%s\t}\n'
                    % (u.name, u.id, indent(growing(u.kill, unique_grows(u)), 2)) for u in UNIQUES if u.kill)
    text = replace_between(text, '\t// Skill uniques\' kills, written by deploy/uniques/build.py.\n',
                           '\t// End of skill uniques\' kills.\n', kills)
    # (F_UniqueEvent case, name, event, labels) of the uniques and sets
    scripted = [(u.id, u.name, growing(u.event, unique_grows(u)), growing(u.labels, unique_grows(u))) for u in UNIQUES]
    scripted += [(s.pieces[0].id, s.name, growing(s.event, set_grows(s)), growing(s.labels, set_grows(s)))
                 for s in SETS]
    # An endgame unique's on-skill event runs once a cast, not for every monster the cast hits (@skillcast, set by
    # src/map/skill.cpp). The older uniques are tuned for every hit.
    casts = {u.id for u in UNIQUES if u.step and 'autobonus3' in '\n'.join(own_lines(u))}
    events = ''.join('\tcase %d:\t// %s\n\t\tif (@uniquecast%s)\n\t\t\tbreak;\n%s\t\tbreak;\n'
                     % (case, name, ' || !@skillcast' if case in casts else '', indent(event, 2))
                     for case, name, event, _ in scripted if event)
    text = replace_between(text, '\t// Skill uniques\' events, written by deploy/uniques/build.py.\n',
                           '\t// End of skill uniques\' events.\n', events)
    labels = ''.join(labels + '\n\n' for _, _, _, labels in scripted if labels)
    text = replace_between(text, '// Skill uniques\' labels, written by deploy/uniques/build.py.\n',
                           '// End of skill uniques\' labels.\n', labels)
    kills = ''.join('\t// %s\n\tif (isequipped(%s)) {\n%s\t}\n'
                    % (s.name, ', '.join(str(p.id) for p in s.pieces), indent(growing(s.kill, set_grows(s)), 2))
                    for s in SETS if s.kill)
    text = replace_between(text, '\t// Sets\' kills, written by deploy/uniques/build.py.\n',
                           '\t// End of sets\' kills.\n', kills)
    UNIQUES_NPC.write_text(text, encoding='utf-8', newline='\n')


def rows(values, first, rest, width):
    """The values as setarray rows: <first> on the first line, then <rest> a line, each right-aligned to width."""
    cells = ['%*d' % (width, v) for v in values]
    lines = [', '.join(cells[:first])]
    lines += [', '.join(cells[i:i + rest]) for i in range(first, len(cells), rest)]
    return ',\n\t\t'.join(lines)


def drop_pairs(text, ids_array, levels_array):
    """The [(id, level)] of the two setarrays of item IDs and minimum monster levels."""
    ids = re.search(r'setarray \.%s,\s*(.*?);' % ids_array, text, re.S)
    levels = re.search(r'setarray \.%s,\s*(.*?);' % levels_array, text, re.S)
    return list(zip([int(n) for n in re.findall(r'\d+', ids.group(1))],
                    [int(n) for n in re.findall(r'\d+', levels.group(1))]))


def set_drops(text, ids_array, levels_array, drops):
    """Rewrites the two setarrays of item IDs and minimum monster levels, with drops [(id, level)] at the end."""
    ids = re.search(r'setarray \.%s,\s*(.*?);' % ids_array, text, re.S)
    pairs = drop_pairs(text, ids_array, levels_array)
    ours = {n for n, _ in drops}
    pairs = [p for p in pairs if p[0] not in ours] + drops
    # The IDs line up under the levels: "setarray .Uniques,        " is as long as "setarray .UniqueMinLevel, ".
    label = 'setarray .%-*s ' % (len(levels_array) + 1, ids_array + ',')
    text = text.replace(ids.group(0), label + rows([p[0] for p in pairs], 13, 15, 5) + ';')
    levels = re.search(r'setarray \.%s,\s*(.*?);' % levels_array, text, re.S)
    return text.replace(levels.group(0), 'setarray .%s, ' % levels_array + rows([p[1] for p in pairs], 13, 15, 5) + ';')


# Ordinary monsters drop their own unique at 1 to 10 in 10,000. Mini-bosses and ringleaders, who have no Class: Boss
# either, drop theirs at 70 or more.
ORDINARY_RATE = 10


def write_loot():
    text = LOOT.read_text(encoding='utf-8')
    text = set_drops(text, 'Uniques', 'UniqueMinLevel', [(u.id, u.level) for u in UNIQUES])
    for crafted, arrays in ((False, ('SetItems', 'SetItemMinLevel')), (True, ('CraftedItems', 'CraftedItemLevel'))):
        text = set_drops(text, *arrays, [(p.id, s.level) for s in SETS if s.crafted == crafted for p in s.pieces])
    monsters = yaml.safe_load(MOB_DB.read_text(encoding='utf-8'))['Body']
    common = {drop['Item'] for monster in monsters if monster.get('Class') != 'Boss'
              for drop in monster.get('Drops') or [] if drop['Rate'] <= ORDINARY_RATE}
    exclusive = ''.join('\t.Exclusive[%d] = %d;\t// %s\n' % (u.id, 2 if aegis(u.name) in common else 1, u.name)
                        for u in UNIQUES if u.exclusive)
    text = replace_between(text, '\t// Exclusive uniques, written by deploy/uniques/build.py.\n',
                           '\t// End of exclusive uniques.\n', exclusive)
    LOOT.write_text(text, encoding='utf-8', newline='\n')


def hand_written_rolls():
    """The rolls ((option, low, high) triples) of each hand-written unique in uniques.txt's .Rolls$, by item ID."""
    text = UNIQUES_NPC.read_text(encoding='utf-8')
    out = {}
    for item_id, rolls in re.findall(r'^\t\.Rolls\$\[(\d+)\] = "([^"]*)";', text, re.M):
        values = [int(n) for n in rolls.split()]
        out[int(item_id)] = [tuple(values[i:i + 3]) for i in range(0, len(values), 3)]
    return out


# Most official staves have MATK +15%, their counterpart of a weapon's Attack, so a hand-written staff's own power
# leaves it out, as a spec unique's leaves out its base's script.
STAFF_MATK = 'bonus bMatkRate,15;'


def hand_written_own(item, script):
    """A hand-written unique's script without the MATK +15% that most staves have."""
    lines = script.split('\n')
    if item.get('SubType') in ('Staff', '2hStaff') and STAFF_MATK in (line.strip() for line in lines):
        del lines[[line.strip() for line in lines].index(STAFF_MATK)]
    return '\n'.join(lines)


def with_tier_bonus(entry, item, level, rolls):
    """A hand-written unique's item_db entry with any old tier bonus line replaced by the one it needs now, if any,
    and that bonus (or None)."""
    entry = re.sub(r'^      .*%s\n' % re.escape(TIER_BONUS_MARK), '', entry, flags=re.M)
    if item['Type'] not in ('Weapon', 'Armor') or item['Id'] >= 62000:
        return entry, None
    script = re.search(r'^    Script: \|\n((?:      .*\n)*)', entry, re.M)
    bonus = tier_bonus(item, level, hand_written_own(item, script[1] if script else ''), rolls)
    if not bonus:
        return entry, None
    line = '      %s\n' % tier_bonus_script(bonus)
    if script:
        return entry.replace(script[0], script[0] + line, 1), bonus
    at = entry.index('    EquipScript:') if '    EquipScript:' in entry else len(entry)
    return entry[:at] + '    Script: |\n' + line + entry[at:], bonus


def write_tiers():
    """Gives the hand-written uniques and set pieces their tier, as the generated ones have theirs: a level requirement
    of at least the tier's lowest level, base stats of at least the tier's floors, a tier bonus up to the tier's
    BONUS_FLOOR, and the tier in their descriptions."""
    levels = hand_written_levels()
    rolls = hand_written_rolls()
    required, raised, bonuses = {}, {}, {}

    def db_entry(m):
        item_id = int(m[1])
        if item_id not in levels:
            return m[0]
        item = yaml.safe_load(m[0])[0]
        entry, bonuses[item_id] = with_tier_bonus(m[0], item, levels[item_id], rolls.get(item_id, []))
        raised[item_id] = floors(item, levels[item_id])
        for key, value in raised[item_id].items():
            line = '    %s: %d\n' % (key, value)
            own = re.search(r'^    %s: \d+\n' % key, entry, re.M)
            if own:
                entry = entry.replace(own[0], line)
            else:
                assert '    Weight: ' in entry, item_id
                entry = re.sub(r'^(    Weight: \d+\n)', lambda w: w[1] + line, entry, count=1, flags=re.M)
        own = re.search(r'^    EquipLevelMin: (\d+)\n', entry, re.M)
        required[item_id] = required_level(levels[item_id], own and int(own[1]))
        line = '    EquipLevelMin: %d\n' % required[item_id]
        if own:
            return entry.replace(own[0], line)
        if required[item_id] == 1:
            return entry
        assert '    Flags:\n' in entry, item_id
        return entry.replace('    Flags:\n', line + '    Flags:\n', 1)

    db = ITEM_DB.read_text(encoding='utf-8')
    db = re.sub(r'^  - Id: (\d+)\n(?:    .*\n)*', db_entry, db, flags=re.M)
    assert set(required) == set(levels), set(levels) - set(required)
    ITEM_DB.write_text(db, encoding='utf-8', newline='')

    def info_entry_tier(m):
        item_id = int(m[1])
        if item_id not in levels:
            return m[0]
        entry, level = m[0], levels[item_id]
        is_set = item_id >= 62000
        entry = re.sub(r'"An unidentified .*? item\."', '"An unidentified %s item."'
                       % tier_word(level, 'set' if is_set else 'unique'), entry, count=1)
        first = re.search(r'identifiedDescriptionName = \{ "(.*?)"', entry.split('\tidentifiedDisplayName')[1])[1]
        title = tier_title(level, 'Set: ' + re.search(r'Set(?: item)?: (.*?)\^000000', first)[1] if is_set
                           else 'Unique')
        entry = entry.replace('{ "%s"' % first, '{ "%s"' % title, 1)
        entry = re.sub(r', "[^"]*%s[^"]*"' % re.escape(TIER_BONUS_TEXT), '', entry)
        if bonuses[item_id]:
            at = re.search(r', "(%s)' % '|'.join(STAT_LINES), entry)
            assert at, item_id
            entry = entry[:at.start()] + ', ' + lua_string(tier_bonus_text(bonuses[item_id])) + entry[at.start():]
        for key, value in raised[item_id].items():
            label = STAT_TEXT[key](value).split(':')[0]
            new = lua_string(STAT_TEXT[key](value))
            if re.search(r'"%s:' % label, entry):
                entry = re.sub(r'"%s:[^"]*"' % label, new, entry)
            else:
                entry, n = re.subn(r'(, "Weight:)', lambda w: ', ' + new + w[1], entry)
                assert n, item_id
        line = '"Level Requirement:^009900 %d^000000"' % required[item_id]
        if 'Level Requirement:' in entry:
            entry = re.sub(r'"Level Requirement:\^009900 \d+\^000000"', line, entry)
        elif required[item_id] > 1:
            entry = re.sub(r'(, "Jobs:[^"]*")? \},\r\n\t\tslotCount', lambda j: ', %s%s },\r\n\t\tslotCount'
                           % (line, j[1] or ''), entry, count=1)
        assert line in entry or required[item_id] == 1, item_id
        return entry

    info = ITEM_INFO.read_bytes().decode('cp949')
    info = re.sub(r'\t\[(\d+)\] = \{\r\n.*?\r\n\t\},', info_entry_tier, info, flags=re.S)
    ITEM_INFO.write_bytes(info.encode('cp949'))


def write_cash():
    text = CASH.read_text(encoding='utf-8')
    tabs = {'weapon': '  # Weapons (uniques)\n', 'armor': '  # Armor (uniques)\n',
            'accessory': '  # Accessories (uniques)\n', 'set': '  # Set items\n'}
    items = []
    for u in UNIQUES:
        if u.exclusive:
            continue
        base = equip_db()[u.base]
        tab = 'weapon' if base['Type'] == 'Weapon' else (
            'accessory' if 'Accessory' in ''.join(base['Locations']) else 'armor')
        items.append((aegis(u.name), tab, price(u.level)))
    shadow = shadow_pieces()
    items += [(aegis(p.name), 'set', SHADOW_PRICE if p in shadow else price(s.level)) for s in SETS if not s.crafted
              for p in s.pieces]
    # The entry of every unique and set piece goes, so one that's no longer sold leaves the shop.
    names = {aegis(u.name) for u in UNIQUES} | {aegis(p.name) for s in SETS for p in s.pieces}
    text = re.sub(r'      - Item: (\w+)\n        Price: \d+\n',
                  lambda m: '' if m[1] in names else m[0], text)
    for name, tab, cost in items:
        start = text.index(tabs[tab])
        end = text.index('\n  # ', start + 1) + 1
        section = text[start:end]
        entries = list(re.finditer(r'      - Item: \w+\n        Price: (\d+)\n', section))
        at = max((m.end() for m in entries if int(m[1]) <= cost), default=entries[0].start())
        entry = '      - Item: %s\n        Price: %d\n' % (name, cost)
        text = text[:start + at] + entry + text[start + at:]
    CASH.write_text(text, encoding='utf-8', newline='\n')


def set_parts(item):
    """An item's script as its own bonuses and, for a set piece, those of the whole set."""
    own, of_set, bonuses = item.get('Script', '').partition('.@n = isequipped(')
    return (own, bonuses) if of_set and item['Id'] >= 62000 else (item.get('Script', ''), '')


def grants_skills(items):
    """The entries of the items ({ID: item_db entry}) players can get that let their wearer use a skill, the uniques
    first. Leaves out the copies with more slots, and a card's foil and elite copies. A set that grants one is a single
    entry with all its pieces' slots, named after the set, with its first piece's ID and its pieces' IDs in Set."""
    hidden = set(json.loads(OBTAINABLE.read_text(encoding='utf-8'))['hidden']['items'])
    info, sets, items = ITEM_INFO.read_bytes().decode('cp949'), [], dict(items)
    for item_id, item in list(items.items()):
        own, bonuses = set_parts(item)
        if not bonuses:
            continue
        items[item_id] = {**item, 'Script': own}
        pieces = [int(n) for n in re.findall(r'\d+', bonuses.split(';')[0])]
        grants = [line for line in bonuses.splitlines() if audit.granted(line)]
        if grants and item_id == pieces[0]:
            assert all('.@n >= %d)' % len(pieces) in line for line in grants), '%s: part of its set grants a skill' % item['Name']
            sets.append({**item, 'Script': '\n'.join(grants), 'Set': pieces,
                         'Name': re.search(r'\t\[%d\] = \{.*?Set: (.*?)\^000000' % item_id, info, re.S)[1],
                         'Locations': {at: True for piece in pieces for at in items[piece]['Locations']}})
    found = [item for item in items.values() if item.get('Type') in ('Weapon', 'Armor', 'Card') and 'Original' not in item
             and audit.granted(item.get('Script')) and item['Id'] not in hidden]
    return sorted(found + sets, key=lambda item: (not 61000 <= item['Id'] < 63000, item['Id']))


def weapon_skills():
    """The weapon types each skill that needs one works with."""
    skills = {}
    for path in ('db/re/skill_db.yml', 'db/import/skill_db.yml'):
        for skill in yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))['Body'] or []:
            skills.setdefault(skill['Name'], {}).update(skill)
    return {name: {kind for kind, on in skill['Requires']['Weapon'].items() if on}
            for name, skill in skills.items() if 'Weapon' in skill.get('Requires', {})}


def audited():
    """What the class audit (audit.py) goes by, from the item entries as they are: the uniques and set pieces by ID, with
    only a piece's own bonuses, the items that grant a skill, the skills each job learns, a function for the skills an item
    is tied to, and the weapon types of the skills that need one."""
    items = {}
    for path in (EQUIP_DB, ETC_DB, ITEM_DB):
        for item in yaml.safe_load(path.read_text(encoding='utf-8'))['Body']:
            items.setdefault(item['Id'], {}).update(item)
    made_for = {u.id: u.skills for u in UNIQUES if not u.jobs}
    ids = {**hand_written_levels(), **{u.id: u.level for u in UNIQUES}, **{p.id: s.level for s in SETS for p in s.pieces}}
    return ({item_id: {**items[item_id], 'Script': set_parts(items[item_id])[0]} for item_id in ids}, grants_skills(items),
            learns(),
            lambda item: own_skills(item.get('Script', ''), made_for.get(item['Id'], ())), weapon_skills())


def write_classes():
    """Opens each unique and set piece to the classes the audit finds for it in the item database, and writes the Jobs line
    of each one's description from there."""
    jobs = {}

    def db_entry(m):
        item_id = int(m[1])
        if item_id not in found:
            return m[0]
        item = yaml.safe_load(m[0])[0]
        fits = audit.wearers(item) | set(found[item_id])
        own = item.get('Jobs', {'All': True})
        novice = bool(own.get('Novice', own.get('All')))
        # The line of one that's also limited to reborn classes, or to Bards or Dancers, says more than its jobs do.
        if found[item_id] or not item.keys() & {'Classes', 'Gender'}:
            jobs[item_id] = fits, item.get('EquipLevelMin', 1), novice
        if not found[item_id]:
            return m[0]
        if fits == set(audit.JOBS):
            listed = {'All': True, 'Novice': False}
        else:
            listed = {job: True for job in sorted(fits | {job for job in ('Novice',) if novice})}
        block = '    Jobs:\n' + ''.join('      %s: %s\n' % (job, str(on).lower()) for job, on in listed.items())
        entry = re.sub(r'^    Jobs:\n(?:      .*\n)+', block, m[0], count=1, flags=re.M)
        # One that fits everyone is tied to no skill, so its base's reborn classes aren't a reason to limit it either.
        return re.sub(r'^    Classes:\n(?:      .*\n)+', '', entry, flags=re.M) if 'All' in listed else entry

    found = audit.decide(*audited())
    db = ITEM_DB.read_text(encoding='utf-8')
    ITEM_DB.write_text(re.sub(r'^  - Id: (\d+)\n(?:    .*\n)*', db_entry, db, flags=re.M), encoding='utf-8', newline='')

    def info_line(m):
        item_id = int(m[1])
        if item_id not in jobs or '"Jobs:' not in m[0]:
            return m[0]
        return re.sub(r'"Jobs:[^"]*"', lua_string(wearers_text(*jobs[item_id])), m[0])

    info = ITEM_INFO.read_bytes().decode('cp949')
    info = re.sub(r'\t\[(\d+)\] = \{\r\n.*?\r\n\t\},', info_line, info, flags=re.S)
    ITEM_INFO.write_bytes(info.encode('cp949'))
    return sum(map(bool, found.values()))


def synergy_pairs(items, granters, *rest):
    """The class audit's synergies, from audited(), a list by pair: {'enabler', 'wear' (what to wear for its skill),
    'name', 'item', 'skills', 'jobs'}."""
    pairs = {}
    for enabler, item, skill, jobs in audit.synergies(items, granters, *rest):
        pair = pairs.setdefault((enabler, item), {'skills': [], 'jobs': []})
        pair['skills'].append(skill)
        pair['jobs'] = [job for job in audit.JOBS if job in {*pair['jobs'], *jobs}]
    by_id = {granter['Id']: granter for granter in granters}
    return [{'enabler': enabler, 'wear': by_id[enabler].get('Set', [enabler]), 'name': by_id[enabler]['Name'], 'item': item,
             **pair} for (enabler, item), pair in pairs.items()]


def write_synergies(pairs):
    """synergies.txt's lists: the enablers, what each strengthens, and the rest of what to wear and the name of a set."""
    enablers = {pair['enabler']: pair for pair in pairs}
    lines = fill('\tsetarray $@SynEnabler,', enablers)
    for enabler, pair in enablers.items():
        lines += fill('\tsetarray $@Syn_%d,' % enabler, [p['item'] for p in pairs if p['enabler'] == enabler])
        if len(pair['wear']) > 1:
            lines += fill('\tsetarray $@SynSet_%d,' % enabler, pair['wear'][1:])
            lines.append('\t$@SynName_%d$ = %s;' % (enabler, lua_string(pair['name'])))
    text = SYNERGIES.read_text(encoding='utf-8')
    start, end = ('\t// %s\n' % mark for mark in ('Synergies, written by deploy/uniques/build.py.', 'End of synergies.'))
    SYNERGIES.write_text(text[:text.index(start) + len(start)] + '\n'.join(lines) + '\n' + text[text.index(end):],
                         encoding='utf-8', newline='')


def fill(head, numbers):
    """A script statement with these numbers, as lines."""
    return textwrap.wrap('%s %s;' % (head.strip(), ', '.join(map(str, numbers))), 116, initial_indent='\t',
                         subsequent_indent='\t\t')


def supporters():
    """The names of the uniques that support each skill."""
    db = ITEM_DB.read_text(encoding='utf-8')
    support = {}
    # Hand-written uniques count for the skills their scripts name.
    for block in re.split(r'\n  - Id: ', db):
        m = re.match(r'(61\d{3})\n.*?\n    Name: (.*?)\n', block, re.S)
        if not m or int(m[1]) in {u.id for u in UNIQUES}:
            continue
        for skill in set(re.findall(r'"([A-Z]{2,3}_[A-Z0-9_]+)"', block)):
            support.setdefault(skill, []).append(m[2])
    for skill, names in HAND_WRITTEN.items():
        support.setdefault(skill, []).extend(names)
    for u in UNIQUES:
        for skill in u.skills:
            support.setdefault(skill, []).append(u.name)
    return support


def wearers():
    """The item_db jobs of each unique with a list of its own, by name."""
    return {item['Name']: set(item['Jobs']) for item in yaml.safe_load(ITEM_DB.read_text(encoding='utf-8'))['Body']
            if 61000 <= item['Id'] < 62000 and 'Jobs' in item}


def in_group(job, jobs):
    """Whether a unique worn by jobs belongs with a class of TARGETS. Super Novices and Hyper Novices learn other classes'
    skills, so their gear is kept apart from those classes'."""
    novice = job in ('Super_Novice', 'Hyper_Novice')
    return bool(jobs & {'SuperNovice', 'All'}) if novice else jobs != {'SuperNovice'}


def write_browser(items, pairs):
    """What the portal's unique browser needs beyond the item database, from audited()'s items: each unique's tier, the skills it supports and
    the classes whose skills they are, the classes that can wear it unless all but Novices can, its price in Marks where the
    Cash Shop sells it, and a 1 for an exclusive one; the synergies; and each shadow gear set's name, pieces and the price of
    each piece."""
    called = lambda jobs: [in_words(job_names({'Jobs': {job}}, 1)) for job in audit.JOBS if job in jobs]
    levels = {**hand_written_levels(), **{u.id: u.level for u in UNIQUES}}
    exclusive = {int(n) for n in re.findall(r'^\t\.Exclusive\[(\d+)\] = [12];', LOOT.read_text(encoding='utf-8'), re.M)}
    prices = {name: int(cost) for name, cost in
              re.findall(r'- Item: (\w+)\n        Price: (\d+)\n', CASH.read_text(encoding='utf-8'))}
    names, support, worn, entries = skill_names(), supporters(), wearers(), []
    for m in re.finditer(r'^  - Id: (61\d{3})\n    AegisName: (\w+)\n    Name: (.*)\n',
                         ITEM_DB.read_text(encoding='utf-8'), re.M):
        item_id = int(m[1])
        if item_id not in levels:
            continue
        skills = [skill for skill, uniques in support.items() if m[3].strip('"') in uniques]
        entry = {'id': item_id, 'tier': tier(levels[item_id]), 'skills': sorted(names.get(s, s) for s in skills),
                 'classes': [job.replace('_', ' ') for job, own in TARGETS.items()
                             if set(own) & set(skills) and in_group(job, worn.get(m[3].strip('"'), {'All'}))]}
        if (fits := audit.wearers(items[item_id])) != set(audit.JOBS):
            entry['wearers'] = called(fits)
        if m[2] in prices:
            entry['price'] = prices[m[2]]
        if item_id in exclusive:
            entry['exclusive'] = 1
        entries.append(entry)
    shadow = shadow_pieces()
    data = {'classes': [job.replace('_', ' ') for job in TARGETS], 'uniques': sorted(entries, key=lambda e: e['id']),
            'wearers': called(audit.JOBS),
            'synergies': [{**pair, 'skills': [names[skill] for skill in pair['skills']], 'jobs': called(pair['jobs'])}
                          for pair in pairs],
            'shadowSets': [{'name': s.name, 'items': [p.id for p in s.pieces], 'price': SHADOW_PRICE}
                           for s in SETS if s.pieces[0] in shadow],
            'setTiers': {item_id: tier(level) for arrays in (('SetItems', 'SetItemMinLevel'), ('CraftedItems', 'CraftedItemLevel'))
                         for item_id, level in drop_pairs(LOOT.read_text(encoding='utf-8'), *arrays)}}
    BROWSER.write_text(json.dumps(data, separators=(',', ':')) + '\n', encoding='utf-8', newline='\n')


def write_doc():
    skills, support, worn = skill_names(), supporters(), wearers()
    lines = ['# Uniques by skill', '',
             'Every skill a build can grow around should have a unique that changes how it plays. This lists those '
             'skills', 'by class and the uniques that support each. The skill uniques come from deploy/uniques/spec.py '
             '(see', 'deploy/uniques/build.py); the rest are hand-written in db/import/item_db.yml and '
             'npc/custom/uniques.txt.', '']
    missing = 0
    for job, targets in TARGETS.items():
        lines += ['## %s' % job.replace('_', ' '), '', '| Skill | Uniques |', '| --- | --- |']
        for skill in targets:
            names = [name for name in support.get(skill, []) if in_group(job, worn.get(name, {'All'}))]
            missing += not names
            lines.append('| %s | %s |' % (skills.get(skill, skill), ', '.join(sorted(set(names))) or '-'))
        lines.append('')
    DOC.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    return missing


def main():
    ids = [u.id for u in UNIQUES]
    assert len(set(ids)) == len(ids) and len({u.name for u in UNIQUES}) == len(ids)
    pieces = [p for s in SETS for p in s.pieces]
    assert len({p.id for p in pieces}) == len({p.name for p in pieces}) == len(pieces)
    equip = equip_db()

    text = ITEM_DB.read_text(encoding='utf-8')
    if DB_START in text:
        text = text[:text.index(DB_START)] + text[text.index(DB_END) + len(DB_END):]
    assert not set(ids) & {int(n) for n in re.findall(r'^  - Id: (\d+)$', text, re.M)}, \
        'spec.py reuses a hand-written id'
    at = text.index(DB_BEFORE)
    text = text[:at] + item_db_block(equip) + text[at:]
    if SET_DB_START in text:
        text = text[:text.index(SET_DB_START)] + text[text.index(SET_DB_END) + len(SET_DB_END):]
    at = text.index(SET_DB_BEFORE) + 1
    text = text[:at] + set_db_block(equip) + text[at:]
    ITEM_DB.write_text(text, encoding='utf-8', newline='')

    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']
    info = ITEM_INFO.read_bytes().decode('cp949')
    if INFO_START in info:
        info = info[:info.index(INFO_START)] + info[info.index(INFO_END) + len(INFO_END):]
    at = info.index(INFO_BEFORE)
    info = info[:at] + item_info_block(official.decode('cp949', 'replace')) + info[at:]
    if SET_INFO_START in info:
        info = info[:info.index(SET_INFO_START)] + info[info.index(SET_INFO_END) + len(SET_INFO_END):]
    at = info.index(SET_INFO_BEFORE)
    info = info[:at] + set_info_block(official.decode('cp949', 'replace')) + info[at:]
    ITEM_INFO.write_bytes(info.encode('cp949'))

    write_npc()
    write_loot()
    write_tiers()
    write_classes()
    write_cash()
    items, *rest = audited()
    pairs = synergy_pairs(items, *rest)
    write_synergies(pairs)
    write_browser(items, pairs)
    missing = write_doc()
    print('%d skill uniques and %d sets written; %d tracked skills have no unique yet'
          % (len(UNIQUES), len(SETS), missing))
    runpy.run_path(str(ROOT / 'deploy/sockets/build.py'), run_name='__main__')


if __name__ == '__main__':
    main()
