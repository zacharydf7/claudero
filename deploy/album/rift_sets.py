"""Which cards go in which of the card album's Rift Collections (board #331): every card that drops in a Memory Rift
(deploy/maps.py's RIFTS) is in exactly one of these sets, unless an area set (sets.py's AREAS) holds it already. sets.py
has each set's title and bonus, and calls placed().

The rules, in order:
1. A monster of one of the families in FAMILIES goes to its family, wherever it lives.
2. Any other goes to the set in PLACES whose maps have the most of it, an MVP or a mini-boss too.
3. MOVED has the judgment calls, each with its reason: a monster whose home has no set, or one two homes share.
A Swift, Solid, Furious or Elusive monster or a Ringleader goes with the monster it's a kind of (base_of), and its card
is one of the set's rare ones, as is a boss's, an MVP's and that of a monster no rift map has FEW of. The rest are
regular: they fill the set.

A card keeps the set rift_sets.md has it in, so a new rift moves nothing that is already placed, unless FAMILIES or
MOVED names it. write() writes that file, the master list. The build stops when a card fits no set or a set is too
small.
"""
import re
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import BAND_RIFTS, RIFTS, rift_name  # noqa: E402

LIST = Path(__file__).parent / 'rift_sets.md'
SPAWN = re.compile(r'^([\w@-]+)(?:,\d+)*\t(?:boss_)?monster\t[^\t]*\t(\d+),(\d+)', re.M)
FEW = 5
LEAST, LEAST_REGULAR = 6, 5    # a set's cards, and its regular ones

# Families, by their cards' names.
FAMILIES = {
    'Poring Family': [
        'Poring', 'Novice Poring', 'Drops', 'Poporing', 'Marin', 'Metaling', 'Heavy Metaling', 'Magmaring', 'Stapo',
        'Jejeling', 'Ashring', 'Mastering', 'Angeling', 'Arc Angeling', 'Ghostring'],
    'Orc Horde': [
        'Orc Warrior', 'Orc Lady', 'Orc Archer', 'Orc Baby', 'High Orc', 'Orc Zombie', 'Orc Skeleton', 'Zenorc',
        'Orc Hero', 'Orc Lord'],
    'Goblins and Kobolds': [
        'Goblin', 'Goblin Archer', 'Goblin Steamrider', 'Panzer Goblin', 'Goblin Leader', 'Rotar Zairo', 'Kobold',
        'Kobold Archer', 'Kobold Leader', 'Dark Hammer Kobold'],
    'Rattling Bones': [
        'Skeleton', 'Soldier Skeleton', 'Archer Skeleton', 'Skeleton Worker', 'Skeleton Prisoner', 'Pirate Skeleton',
        'Skeleton General', 'Sailor Skeleton', 'Drake'],
    'Shambling Dead': [
        'Zombie', 'Ghoul', 'Zombie Prisoner', 'Zombie Master', 'Ragged Zombie', 'Zombie Slaughter'],
    'Serpents and Scales': [
        'Snake', 'Sidewinder', 'Anacondaq', 'Frilldora', 'Alligator', 'Grove', 'Driller', 'Earth Petite', 'Sky Petite',
        'Roda Frog', 'Thara Frog', 'Toad'],
    'Of a Feather': [
        'Picky', 'Picky Egg', 'Peco Peco Egg', 'Peco Peco', 'Grand Peco', 'Condor', 'Raggler', 'Hill Wind', 'Harpy',
        'Gryphon'],
    'Fur and Claw': [
        'Lunatic', 'Savage Babe', 'Savage', 'Caramel', 'Smokie', 'Coco', 'Yoyo', 'Choco', 'Martin', 'Bigfoot', 'Goat',
        'Roween', 'Galion', 'Eclipse'],
    'Wolf Pack': [
        'Wolf', 'Baby Desert Wolf', 'Desert Wolf', 'Grey Wolf', 'Phantom Wolf', 'Frozen Wolf', 'Vagabond Wolf',
        'Atroce'],
    'On the Wing': [
        'Chonchon', 'Steel Chonchon', 'Hornet', 'Creamy', 'Dustiness', 'Hunter Fly', 'Dragon Tail', 'Anopheles',
        'Dragon Fly', 'Mistress'],
    'Things That Crawl': [
        'Pupa', 'Fabre', 'Rocker', 'Vocal', 'Ambernite', 'Stainer', 'Horn', 'Beetle King', 'Metaller', 'Mantis',
        'Andre Egg', 'Andre', 'Vitata', 'Maya'],
    'Too Many Legs': [
        'Argos', 'Argiope', 'Giant Spider', 'Scorpion', 'Tri Joint', 'Porcellio', 'Arclouze', 'Ungoliant'],
    'Root and Stem': [
        'Willow', 'Elder Willow', 'Wormtail', 'Spore', 'Poison Spore', 'Mandragora', 'Muka', 'Flora', 'Magnolia',
        'Geographer', 'Stem Worm', 'Rafflesia', 'Demon Pungus', 'Drosera', 'Muscipular'],
    'Living Stone': ['Golem', 'Stalactic Golem', 'Megalith', 'Sleeper', 'Sandman', 'Bradium Golem'],
    'Dragonkin': [
        'Yellow Novus', 'Red Novus', 'Dragon Egg', 'Draco Egg', 'Draco', 'Red Ferus', 'Green Ferus', 'Gold Acidus',
        'Blue Acidus', 'Hydrolancer', 'Detardeurus'],
}
# Places, by the official maps their monsters live on.
PLACES = {
    'Prontera Culverts': r'prt_sewb\d',
    'Byalan Island': r'iz_dun\d+|treasure\d+',
    'Pyramid and Sands': r'moc_pryd\d+|moc_fild(1[67]|2\d)',
    'Sphinx': r'in_sphinx\d',
    'Payon': r'pay_dun\d+|pay_fild1[01]',
    'Geffen and Geffenia': r'gef_dun\d+|gefenia\d+',
    'Glast Heim Castle': r'gl_(cas0[12]|knt\d+|in01)',
    'Under Glast Heim': r'gl_(church|chyard_?|dun\d+|prison1?|sew\d+|step)',
    'Polluted Glast Heim': r'gl_cas0[12]_',
    'Clock Tower': r'c_tower\d_?|alde_dun\d+',
    'Amatsu': r'ama_\w+',
    'Kunlun': r'gon_\w+',
    'Louyang': r'lou_\w+',
    'Ayothaya and Malaya': r'(ayo|ma)_\w+',
    'Moscovia': r'mosk_\w+',
    'Turtle Island': r'tur_dun\d+',
    "Comodo's Shores": r'cmd_fild\d+|beach_dun\d?|hu_fild06',
    'Umbala': r'um_\w+',
    'Winter Lands': r'xmas_\w+|ice_dun\d+',
    'Nogg Road and Thor': r'mag_dun\d+|thor_v\d+',
    "Einbroch's Smoke": r'ein_fild\d+|ein_dun0[12]|lhz_fild\d+',
    'Beneath Einbech': r'ein_dun03|amicitia\d',
    'Somatology Lab F1-F2': r'lhz_dun0[12]',
    'Somatology Lab F3-F4': r'lhz_dun0[34]',
    'Thanatos Tower': r'tha_t\d+',
    'Fallen Temples': r'odin_tem\d+|abbey\d+|nameless_n',
    'Rachel Sanctuary': r'ra_san\d+|arug_dun\d+',
    'Kiel and Juperos': r'kh_\w+|juperos_\d+|jupe_core|schg_dun\d+',
    'Manuk and El Dicastes': r'man_fild\d+|dic_\w+',
    'Splendide and Bifrost': r'(spl|bif|ecl)_fild\d+|nyd_dun\d+',
    'Niflheim': r'nif_\w+|niflheim',
    'Guild Dungeons': r'gld2?_\w+',
    'Rudus': r'sp_\w+',
    "Varmundt's Mansion": r'ba_(2whs\d+|bath|lost|maison)',
    "Varmundt's Power Plant": r'ba_pw\d+',
    'Verus': r'verus\d+|un_bunker',
    'Outlaws and Jailers': r'rockmi\d|prt_prison',
    'Gray Wolf Forest and Oz': r'gw_fild\d+|oz_dun\d+',
    'Forgotten Time Zone': r'for_dun\d+',
}
# The judgment calls: {card: (its set, why)}.
MOVED = {
    'Giearth': ("Einbroch's Smoke", 'one of the miners; its own mines have no set'),
    'Myst': ("Einbroch's Smoke", 'gas from a mine, like the Noxious and the Venomous'),
    'Bapho Jr.': ('Geffen and Geffenia', 'a small demon of the same kind; its maze has no set'),
    'Baphomet': ('Geffen and Geffenia', 'three maps have one, so it goes with its son'),
    'Abysmal Knight': ('Glast Heim Castle', 'one of its knights, though more of them stand in Geffenia'),
    'Drainliar': ('Sphinx', 'as many there as under the Clock Tower, and the smaller of the two sets'),
}


class Card(NamedTuple):
    """A card's place: its ID, name, first monster, whether it's a regular card of its set, the rule that placed it, and
    the rifts it drops in."""
    id: int
    name: str
    mob: int
    regular: bool
    rule: str
    rifts: tuple


def base_of(mob, by_aegis):
    """The monster <mob> is a Swift, Solid, Furious or Elusive kind or a Ringleader of, or None."""
    return by_aegis[mob['AegisName'][3:]] if re.match(r'C[1-5]_', mob['AegisName']) else None


def living():
    """How many of each monster live on each of the rifts' maps, by the original map: {monster ID: Counter}, and the
    rifts each lives in, as RIFTS' keys: {monster ID: set}."""
    source = {rift_name(rift, i): (name, rift) for rift, names in RIFTS.items() for i, name in enumerate(names)}
    counts, rifts = {}, {}
    for name, mob, count in SPAWN.findall((ROOT / 'npc/custom/rift_maps.txt').read_text(encoding='utf-8')):
        counts.setdefault(int(mob), Counter())[source[name][0]] += int(count)
        rifts.setdefault(int(mob), set()).add(source[name][1])
    return counts, rifts


def listed():
    """{card ID: its set} in the master list."""
    out, name = {}, None
    for line in LIST.read_text(encoding='utf-8').splitlines() if LIST.exists() else []:
        if line.startswith('## '):
            name = line[3:]
        elif m := re.match(r'\| (\d+) \|', line):
            out[int(m[1])] = name
    return out


def placed(mobs, cards, names, elsewhere, is_boss):
    """{set: [Card]} for every set of FAMILIES and PLACES, its regular cards first, each part by level. mobs: the
    monster database by ID; cards: card item IDs by AegisName; names: item names by ID; elsewhere: the cards an area set
    holds."""
    counts, rifts = living()
    before = listed()
    by_aegis = {mob['AegisName']: mob for mob in mobs.values()}
    family = {name: key for key, members in FAMILIES.items() for name in members}

    def card_of(mob):
        return next((cards[drop['Item']] for drop in mob.get('Drops') or [] if drop['Item'] in cards), None)

    def called(mob):
        """What FAMILIES and MOVED call <mob>: its card's name, or its own when it has none."""
        card = card_of(mob)
        return names[card].removesuffix(' Card') if card is not None else mob['Name']

    dropped = {}
    for mob_id in sorted(counts, key=lambda mob_id: base_of(mobs[mob_id], by_aegis) is not None):    # kinds follow
        card = card_of(mobs[mob_id])
        if card is not None and card not in elsewhere:
            dropped.setdefault(card, []).append(mobs[mob_id])

    out = {name: [] for name in [*FAMILIES, *PLACES]}
    found_in = {}
    for card, droppers in dropped.items():
        own = [mob for mob in droppers if base_of(mob, by_aegis) is None]
        first = min(own or droppers, key=lambda mob: (mob.get('Level', 1), mob['Id']))
        base = first if own else base_of(first, by_aegis)
        name = called(base)
        kin = None if own else found_in.get(card_of(base))
        homes = Counter()
        for mob in own or [base]:
            homes += counts.get(mob['Id'], counts[first['Id']])
        if kin is not None:
            place, rule = kin
        elif name in family:
            place, rule = family[name], 'family'
        elif name in MOVED:
            place, rule = MOVED[name]
        else:
            most = {key: sum(n for home, n in homes.items() if re.fullmatch(maps, home))
                    for key, maps in PLACES.items()}
            place, rule = max(most, key=most.get), 'home'
            if card in before and before[card] in out:
                place = before[card]
            elif not most[place]:
                raise SystemExit('%s fits no set of rift_sets.py: it lives on %s' % (names[card], dict(homes)))
        found_in[card] = place, rule
        regular = bool(own) and not all(map(is_boss, own)) and max(homes.values()) >= FEW
        if not own:
            rule = 'a kind of %s: %s' % (base['Name'], rule)
        where = tuple(sorted(set().union(*(rifts[mob['Id']] for mob in droppers))))
        out[place].append(Card(card, names[card], first['Id'], regular, rule, where))
    for name, found in out.items():
        # The regular cards by level, then the bosses' and the scarce ones, then the kinds'.
        found.sort(key=lambda card: (not card.regular, card.rule.startswith('a kind of'),
                                     mobs[card.mob].get('Level', 1), card.id))
        if len(found) < LEAST or sum(card.regular for card in found) < LEAST_REGULAR:
            raise SystemExit('%s has too few cards for a set: %d' % (name, len(found)))
    return out


def write(sets, mobs):
    """Writes the master list: each set of <sets> (placed) with its cards."""
    cards = [card for found in sets.values() for card in found]
    lines = ['# Rift Collections', '',
             "The card album's sets for the Memory Rifts (#331): every card that drops in a rift, except those an area",
             'set holds already, is in exactly one. [build.py](build.py) writes this from the rules in',
             '[rift_sets.py](rift_sets.py), and reads it back so that a card keeps its set when the maps of the rifts '
             'change.', '',
             '%d sets hold %d cards, %d of them regular. A set is full with its regular cards; the rare ones raise its '
             'bonus.'
             % (len(sets), len(cards), sum(card.regular for card in cards)), '',
             '| Set | Regular | Rare |', '|---|---|---|']
    lines += ['| %s | %d | %d |' % (name, sum(card.regular for card in found), sum(not card.regular for card in found))
              for name, found in sets.items()]
    for name, found in sets.items():
        lines += ['', '## ' + name, '', '| ID | Card | Monster | Level | Part | Placed by | Rifts |',
                  '|---|---|---|---|---|---|---|']
        lines += ['| %d | %s | %s | %d | %s | %s | %s |' % (
            card.id, card.name.removesuffix(' Card'), mobs[card.mob]['Name'], mobs[card.mob].get('Level', 1),
            'regular' if card.regular else 'rare', card.rule,
            ', '.join(BAND_RIFTS[rift][1] if rift in BAND_RIFTS else 'Act %d' % rift for rift in card.rifts))
            for card in found]
    LIST.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
