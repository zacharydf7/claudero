"""Writes the cards of the Memory Rifts' Swift, Solid, Furious and Elusive monsters (board #331): each does what its
kin's card does, plus what KINDS gives for its kind, by its level. The Ringleaders' cards, which their kin's don't give
a rule for, are written by hand (CARDS.md). This writes:
- db/import/item_db.yml: the cards, between their markers and before their foil copies, which need them;
- db/import/mob_db.yml: each monster's drop, in place of its kin's card, at the rate every card drops at (#328);
- client-patch/SystemEN/itemInfo_C.lua: their client entries in tbl_custom, with their kin's card's text;
- client-patch/data/num2cardillustnametable.txt and cardprefixnametable.txt: their kin's art, and their kind as the prefix;
- CARDS.md's table of what each kind adds.

Run it from anywhere after a change here or to a kin's card, then deploy/foils/build.py: python deploy/cards/kinds.py
"""
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


foils = _module('foils_build', 'deploy/foils/build.py')
bestiary, hunt, sockets = foils.bestiary_build, foils.hunt_build, foils.sockets_build

MOB_DB = ROOT / 'db/import/mob_db.yml'
CARDS_MD = ROOT / 'CARDS.md'
FIRST = 64201
RATE = 5    # in ten-thousandths
DB_START = '\n  # The kinds\' cards: '
DB_END = '\n  # End of the kinds\' cards.'
INFO_START = "\t-- The kinds' cards, written by deploy/cards/kinds.py.\r\n"
INFO_END = "\t-- End of the kinds' cards.\r\n"
MD_START, MD_END = '| Kind | Up to level 49 |', '\n\n'
# How a card's client text names the slot it goes in, by its Locations, and one that fits any.
SLOTS = {'Right_Hand': 'Weapon', 'Left_Hand': 'Shield', 'Armor': 'Armor', 'Garment': 'Garment', 'Shoes': 'Footgear',
         'Both_Accessory': 'Accessory', 'Right_Accessory': 'Accessory', 'Head_Top': 'Headgear', 'Head_Mid': 'Headgear',
         'Head_Low': 'Headgear'}
ANY = 'Any equipment'
# The levels past which a kind's card gives the next of its amounts.
LEVELS = (49, 99, 149)
# Each kind, by its monsters' AegisName: its name, and what its cards add, as each amount by LEVELS, the script and the text.
KINDS = {
    'C1': ('Swift', [((2, 3, 4, 5), 'bonus bAspdRate,{};', 'ASPD +{}%'),
                     ((5, 5, 5, 5), 'bonus bSpeedRate,{};', 'Movement speed +{}%')]),
    'C2': ('Solid', [((2, 3, 4, 5), 'bonus bMaxHPrate,{};', 'Max HP +{}%'),
                     ((1, 2, 2, 3), 'bonus2 bSubSize,Size_All,{};', 'Damage taken from monsters of every size -{}%')]),
    'C4': ('Furious', [((1, 2, 3, 4), 'bonus bAtkRate,{0}; bonus bMatkRate,{0};', 'ATK and MATK +{}%')]),
    'C5': ('Elusive', [((6, 10, 14, 18), 'bonus bFlee,{};', 'FLEE +{}'),
                       ((2, 3, 4, 5), 'bonus bFlee2,{};', 'Perfect Dodge +{}')]),
}
# The monsters with a card, whose place here numbers it from FIRST: new ones go at the end.
MONSTERS = [
    2603, 2604, 2606, 2607, 2608, 2609, 2611, 2612, 2613, 2614, 2616, 2617, 2618, 2620, 2621, 2622, 2623, 2625, 2626,
    2627, 2628, 2631, 2632, 2634, 2635, 2636, 2637, 2639, 2640, 2641, 2642, 2644, 2645, 2647, 2649, 2650, 2651, 2652,
    2654, 2655, 2656, 2657, 2659, 2660, 2661, 2662, 2664, 2665, 2666, 2667, 2669, 2670, 2671, 2672, 2674, 2675, 2676,
    2677, 2679, 2680, 2681, 2682, 2684, 2685, 2686, 2687, 2690, 2691, 2693, 2694, 2695, 2697, 2698, 2699, 2700, 2702,
    2703, 2704, 2705, 2707, 2708, 2710, 2712, 2713, 2714, 2715, 2717, 2718, 2719, 2720, 2722, 2723, 2724, 2725, 2727,
    2728, 2729, 2730, 2732, 2733, 2734, 2735, 2737, 2738, 2739, 2740, 2742, 2743, 2744, 2745, 2748, 2749, 2750, 2753,
    2754, 2755, 2757, 2758, 2759, 2760, 2762, 2763, 2764, 2765, 2767, 2768, 2769, 2770, 2772, 2773, 2774, 2775, 2777,
    2778, 2779, 2780, 2784, 2785, 2787, 2788, 2789, 2790, 2792, 2793, 2794, 2797, 2798, 2799, 2800, 2802, 2803, 2804,
    2805, 2807, 2808, 2809, 2810, 2812, 2813, 2814, 2815, 2817, 2818, 2819, 2820, 2822, 2823, 2824, 2825, 2827, 2828,
    2829, 2832, 2833, 2834, 2835, 2837, 2838, 2839, 2840, 2842, 2843, 2844, 2846, 2847, 2848, 2849, 2851, 2852, 2853,
    2854, 2856, 2857, 2858, 2859, 2861, 2862, 2863, 2864, 2866, 2868, 2869, 2871, 2872, 2873, 2876, 2877, 2878, 2879,
    2881, 2882, 2883, 2885, 2886, 2887, 2890, 2891, 2892, 2893, 2895, 2896, 2899, 2901, 2902, 2904, 2905, 2907, 2909,
    2910, 2911, 2912
]
# Monsters whose kin has no card: the AegisName of the card theirs builds on, with its art.
KIN = {'SAILOR_SKELETON': 'Pirate_Skel_Card', 'NG_WRAITH_DEAD': 'Wraith_Dead_Card', 'NG_WANDER_MAN': 'Wander_Man_Card',
       'GLD_KOBOLD_2': 'Kobold_Card', 'GLD_DARK_SHADOW': 'Dark_Frame_Card', 'CONSTANT': 'Aliot_Card',
       'TIYANAK': 'Wakwak_Card'}
# And whose kin's would be too strong: the card whose art and slot theirs has, its script and its text.
OWN = {'MOROCC_1': ('MinionOfMorocc_Card', ['bonus bBaseAtk,50;', 'bonus bMatk,50;'], ['ATK +50', 'MATK +50'])}


def kin(mob, mobs):
    """The monster <mob> is a kind of."""
    return mobs[mob['AegisName'][3:]]


def kin_card(mob, mobs, items, aegis):
    """The AegisName of the card <mob>'s builds on: its kin's, or KIN's or OWN's."""
    name = mob['AegisName'][3:]
    if name in OWN:
        return OWN[name][0]
    if name in KIN:
        return KIN[name]
    return next(drop['Item'] for drop in kin(mob, mobs)['Drops'] if items[aegis[drop['Item']]].get('Type') == 'Card')


def added(mob):
    """What <mob>'s kind adds: [(amount, script, text)], the last two with {} for the amount."""
    at = sum(mob['Level'] > level for level in LEVELS)
    return [(amounts[at], script, text) for amounts, script, text in KINDS[mob['AegisName'][:2]][1]]


def description(entry):
    """What a card's client <entry> says it does: its lines without its sets', and those about the card itself."""
    lines = re.findall(r'"((?:[^"\\]|\\.)*)"', re.search(r'\tidentifiedDescriptionName = \{(.*?)\}', entry, re.S)[1])
    out, in_set = [], False
    for line in lines:
        in_set = line.startswith(('When equipped with ', '^2E8B57')) or in_set and not line.startswith('___')
        if not in_set and not re.match(r'(\^0000CC)?(Class|Compound on|Type|Insert into|Weight|Jobs):', line):
            out.append(line)
    # A divider separated the lines left out, so none ends the text and no two follow each other.
    out = [line for i, line in enumerate(out) if not (line.startswith('___') and (i + 1 == len(out) or out[i + 1].startswith('___')))]
    return out


def joined(added, script, text):
    """A card's script and text lines with what its kind adds in front, so that no amount reads as part of what they give only
    at some refine. An amount they already give is raised where it stands."""
    def place(template, lines):
        """Which of <lines> gives an amount as <template> does, and how much."""
        before, after = map(re.escape, template.split('{}', 1)) if '{}' in template else ('(?!)', '')
        return next(((i, int(m[1])) for i, line in enumerate(lines) if (m := re.fullmatch(before + r'(\d+)' + after, line))),
                    None)
    front = []
    for amount, code, shown in added:
        old, said = place(code, script), place(shown, text)
        if old and said and old[1] == said[1]:
            script[old[0]], text[said[0]] = code.format(old[1] + amount), shown.format(old[1] + amount)
        else:
            front.append((code.format(amount), shown.format(amount)))
    return [code for code, _ in front] + script, [shown for _, shown in front] + text


def cards(items, aegis):
    """[(ID, item entry, text lines, the card its art is from, its monster)] for each card."""
    mobs = {mob['AegisName']: mob for mob in bestiary.monsters().values()}
    by_id = {mob['Id']: mob for mob in mobs.values()}
    official = foils.translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua'].decode(
        'cp949', 'replace')
    info = foils.ITEM_INFO.read_bytes().decode('cp949')
    out = []
    for card, mob in enumerate((by_id[mob_id] for mob_id in MONSTERS), FIRST):
        source = items[aegis[kin_card(mob, mobs, items, aegis)]]
        kind = KINDS[mob['AegisName'][:2]][0]
        own = OWN.get(mob['AegisName'][3:])
        if own:
            script, text = list(own[1]), list(own[2])
        else:
            script = source.get('Script', '').rstrip('\n').split('\n')
            entry = sockets.client_entry(info if re.search(r'\n\t?\[%d\] = \{' % source['Id'], info) else official, source['Id'])
            text = description(entry)
            # The translation leaves out what a few chances are.
            if chance := re.search(r'\bb(?:AddEff|AddMonsterDropItem),\w+,(\d+)', '\n'.join(script)):
                text = [line.replace('Random chance', '%g%% chance' % (int(chance[1]) / 100)) for line in text]
        script, text = joined(added(mob), script, text)
        item = {'Id': card, 'AegisName': '%s_%s_Card' % (kind, mob['AegisName'][3:].title()),
                'Name': '%s %s Card' % (kind, kin(mob, mobs)['Name']), 'Type': 'Card', 'Buy': 40, 'Weight': 10}
        if 'Locations' in source:
            item['Locations'] = source['Locations']
        item['Flags'] = {'BuyingStore': True}
        item['Script'] = sockets.Literal('\n'.join(script) + '\n')
        for key in ('EquipScript', 'UnEquipScript'):
            if key in source:
                item[key] = sockets.Literal(source[key])
        out.append((card, item, text, source['Id'], mob))
    return out


def item_db_block(found):
    out = ['', "  # The kinds' cards: the cards of the Memory Rifts' Swift, Solid, Furious and Elusive monsters (board #331).",
           '  # Written by deploy/cards/kinds.py; their client entries are in tbl_custom in itemInfo_C.lua.']
    for _, item, *_ in found:
        dumped = foils.yaml.safe_dump([item], sort_keys=False, allow_unicode=True, width=1000)
        out += ['  ' + line for line in dumped.rstrip('\n').split('\n')]
    return '\n'.join(out) + DB_END


def item_info_block(found):
    out = [INFO_START]
    for card, item, text, *_ in found:
        slots = {SLOTS[slot] for slot in item.get('Locations', {}) if slot in SLOTS}
        lines = text + ['Class:^6666CC Card^000000',
                        'Compound on:^6666CC %s^000000' % (slots.pop() if len(slots) == 1 else ANY),
                        'Weight:^009900 1^000000']
        shown = ', '.join('"%s"' % line for line in lines)
        out.append('\t[%d] = {' % card)
        for state in ('unidentified', 'identified'):
            out += ['\t\t%sDisplayName = "%s",' % (state, item['Name']), '\t\t%sResourceName = "이름없는카드",' % state,
                    '\t\t%sDescriptionName = { %s },' % (state, shown)]
        out += ['\t\tslotCount = 0,', '\t\tClassNum = 0,', '\t\tcostume = false', '\t},']
    return out[0] + '\r\n'.join(out[1:]) + '\r\n' + INFO_END


def with_drops(text, found, items, aegis):
    """db/import/mob_db.yml's <text> with each monster dropping its own card, in place of its kin's if it drops that."""
    for _, item, _, _, mob in found:
        drop = 'Item: %s\n' % item['AegisName']
        m = re.search(r'\n  - Id: %d\b.*?(?=\n  - Id: |\n  # |\Z)' % mob['Id'], text, re.S)
        if m and re.search(r'Item: \w+_Card\n', m[0]):
            text = text[:m.start()] + re.sub(r'Item: \w+_Card\n', drop, m[0]) + text[m.end():]
            continue
        if m:
            raise SystemExit('%d has an entry without a card: give it one by hand' % mob['Id'])
        # The official database's drop of a card, to replace.
        at = next((i for i, old in enumerate(mob['Drops']) if items.get(aegis.get(old['Item']), {}).get('Type') == 'Card'), None)
        lines = [drop.strip(), 'Rate: %d' % RATE, 'StealProtected: true']
        entry = '      - ' + '\n        '.join(lines if at is None else ['Index: %d' % at] + lines)
        # Before the entry of the next monster, so they stay in order.
        after = min(int(n) for n in re.findall(r'\n  - Id: (\d+)  # ', text) if int(n) > mob['Id'])
        at = text.index('\n  - Id: %d  # ' % after)
        text = text[:at] + '\n  - Id: %d  # %s\n    Drops:\n%s' % (mob['Id'], mob['Name'], entry) + text[at:]
    return text


def with_table(text):
    """CARDS.md's <text> with what each kind's cards add."""
    rows = [MD_START + ' 50 to 99 | 100 to 149 | From 150 |', '|---|---|---|---|---|']
    for kind, amounts in KINDS.values():
        rows.append('| %s | %s |' % (kind, ' | '.join('; '.join(shown.format(values[i]) for values, _, shown in amounts)
                                                    for i in range(len(LEVELS) + 1))))
    at = text.index(MD_START)
    return text[:at] + '\n'.join(rows) + text[text.index(MD_END, at):]


def main():
    items, aegis = hunt.item_table()
    found = cards(items, aegis)
    text = foils.ITEM_DB.read_text(encoding='utf-8')
    text = sockets.put_block(text, DB_START, DB_END, item_db_block(found), text.index(foils.FOIL.markers()[0]))
    foils.ITEM_DB.write_text(text, encoding='utf-8', newline='')
    MOB_DB.write_text(with_drops(MOB_DB.read_text(encoding='utf-8'), found, items, aegis), encoding='utf-8', newline='')
    info = foils.ITEM_INFO.read_bytes().decode('cp949')
    info = sockets.put_block(info, INFO_START, INFO_END, item_info_block(found),
                             info.index('}\r\n\r\n-- Table for Official Overrides'))
    foils.ITEM_INFO.write_bytes(info.encode('cp949'))
    foils.card_table(foils.ILLUST, [(card, art) for card, _, _, art, _ in found])
    prefixes = {card: '%d#%s#' % (card, KINDS[mob['AegisName'][:2]][0]) for card, *_, mob in found}
    lines = [line for line in foils.PREFIX.read_bytes().decode('cp949').rstrip('\r\n').split('\r\n')
             if line not in prefixes.values()]
    foils.PREFIX.write_bytes(('\r\n'.join(lines + list(prefixes.values())) + '\r\n').encode('cp949'))
    CARDS_MD.write_text(with_table(CARDS_MD.read_text(encoding='utf-8')), encoding='utf-8', newline='\n')
    print("%d kinds' cards written" % len(found))


if __name__ == '__main__':
    main()
