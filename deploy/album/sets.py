"""Writes npc/custom/album_sets.txt, the card album's area sets (board #97): one set for each field and named area of
the acts, a dungeon's floors sharing one, with the cards of the monsters that spawn there. A monster that spawns in
several areas belongs to the first one in AREAS, the order players meet them. Bosses' cards are a set's boss cards.
The Memory Rifts' cards have sets of their own, the Rift Collections (#331), which rift_sets.py fills. The Christmas set
stays in album.txt.

A set full gives its bonus and title, and its boss cards raise the bonus by half. Every set of an act full gives the
act's title and bonus (ACTS). build.py calls write() before it checks the sets' cards, from anywhere:
python deploy/album/build.py
"""
import importlib.util
from pathlib import Path

import rift_sets

ROOT = Path(__file__).resolve().parents[2]
# Loaded by path: other builders are modules named build too.
_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)

OUT = ROOT / 'npc/custom/album_sets.txt'

# Each area: its act (past the acts, its heading in GROUPS), its set's name and title, its maps (None for a Rift
# Collection, whose cards rift_sets.py lists), and the bonus its set gives when full (a kind of BONUSES and a value).
AREAS = [
    (1, 'Greenwood Road', 'Roadwarden', ['a1_fild01'], ('race', 'Insect', 4)),
    (1, 'Spore Hollow', 'Sporecaller', ['a1_fild02'], ('race', 'Plant', 4)),
    (1, 'Rotwood Den', 'Broodbane', ['a1_den'], ('res', 'Poison', 20)),
    (1, 'Wolfrun Hills', 'Packrunner', ['a1_fild03'], ('race', 'Brute', 4)),
    (1, 'Haunted Woods', 'Ghostwalker', ['a1_fild04'], ('subele', 'Ghost', 4)),
    (1, 'Moonlit Waters', 'Fenwader', ['a1_dun01'], ('race', 'Fish', 4)),
    (1, 'Moonlit Hollows', 'Moonwarden', ['a1_dun02', 'a1_dun03', 'a1_dun04'], ('ele', 'Undead', 4)),
    (2, 'Sunscorch Flats', 'Sunscorched', ['a2_fild01'], ('subele', 'Fire', 4)),
    (2, "Embalmer's Crypt", "Embalmer's Bane", ['a2_crypt'], ('res', 'Curse', 20)),
    (2, 'Chittering Canyon', 'Canyon Stalker', ['a2_fild02'], ('subrace', 'Insect', 4)),
    (2, 'The Burrow', 'Hive Mind', ['a2_hive01', 'a2_hive02'], ('weight', None, 500)),
    (2, 'Windswept Wastes', 'Galerider', ['a2_fild03'], ('subele', 'Wind', 4)),
    (2, 'Mirage Oasis', 'Mirage Seeker', ['a2_fild04'], ('subele', 'Water', 4)),
    (2, 'Valley of Kings', 'Tomb Raider', ['a2_fild05'], ('race', 'Undead', 4)),
    (2, "Sun King's Descent", 'Kingslayer', ['a2_dun01', 'a2_dun02', 'a2_dun03', 'a2_dun04'], ('ele', 'Fire', 4)),
    (3, "Strangler's Path", 'Pathfinder', ['a3_fild01'], ('subele', 'Earth', 4)),
    (3, 'The Rootdeep', 'Rootdelver', ['a3_root01', 'a3_root02'], ('maxhp', None, 2)),
    (3, 'Deep Jungle', 'Totem Breaker', ['a3_fild02'], ('race', 'DemiHuman', 4)),
    (3, 'Webwood', 'Silkcutter', ['a3_fild03'], ('ele', 'Poison', 4)),
    (3, 'Spider Grotto', 'Spiderbane', ['a3_nest'], ('subele', 'Poison', 4)),
    (3, 'Overgrown Ruins', 'Ruin Seeker', ['a3_fild04'], ('race', 'Formless', 4)),
    (3, "Wreckers' Coast", 'Wreckhunter', ['a3_fild05'], ('flee', None, 4)),
    (3, "Smugglers' Cove", 'Seafarer', ['a3_cove'], ('hit', None, 4)),
    (3, 'Drowned Isle', 'Isle Pilgrim', ['a3_isle'], ('res', 'Silence', 20)),
    (3, 'Drowned Temple', 'Tidebreaker', ['a3_dun01', 'a3_dun02', 'a3_dun03'], ('subele', 'Dark', 4)),
    (4, 'Gallows Heath', 'Gallows Walker', ['a4_fild01'], ('subrace', 'Undead', 4)),
    (4, 'Weeping Fields', "Mourners' Friend", ['a4_fild02'], ('maxsp', None, 2)),
    (4, 'Nameless Shore', 'Shorewalker', ['a4_shore'], ('res', 'Freeze', 20)),
    (4, 'Ashen Cathedral', 'Exorcist', ['a4_abbey01', 'a4_abbey02'], ('heal', None, 4)),
    (4, 'Damned City', 'Knight of the Abyss', ['a4_dun01', 'a4_dun02', 'a4_dun03'], ('race', 'Demon', 4)),
    (4, 'Burning Deep', 'Flamewalker', ['a4_fire01', 'a4_fire02'], ('aspd', None, 2)),
    (4, 'Pale Throne', 'Throne Breaker', ['a4_dun04'], ('crit', None, 2)),
    (5, 'Storm Peaks', 'Stormchaser', ['a5_fild01', 'a5_fild02'], ('ele', 'Wind', 4)),
    (5, "Wyrm's Roost", 'Wyrmslayer', ['a5_wyrm01', 'a5_wyrm02'], ('race', 'Dragon', 4)),
    (5, 'Rimeholt', 'Frostborn', ['a5_ice01', 'a5_ice02', 'a5_ice03'], ('ele', 'Water', 4)),
    (5, "Allfather's Temple", "Valkyrie's Chosen", ['a5_tem01', 'a5_tem02', 'a5_tem03'], ('race', 'Angel', 4)),
    (5, 'Einherjar Forge', 'Einherjar', ['a5_forge', 'a5_dun04'], ('cast', None, 3)),
    (6, 'Emberfall Road', 'Emberwalker', ['a1_ember01'], ('atk', None, 2)),
    (6, 'Emberfall Hollow', 'Heartfire Hunter', ['a1_ember02', 'a1_ember03'], ('matk', None, 2)),
    (7, 'Glassrain Flats', 'Glasswalker', ['a2_glass01'], ('maxhp', None, 3)),
    (7, 'Glasstorm Wastes', 'Stormrider', ['a2_glass02'], ('aspd', None, 3)),
    (7, 'The Sealed Tomb', 'Sealbreaker', ['a2_sealed'], ('race', 'Undead', 6)),
    # Later areas go last, whatever their act: a set's place here numbers its Regional Album (books.py's
    # regional).
    (1, 'Fallowfield Farms', 'Fieldhand', ['a1_fild05'], ('subrace', 'Brute', 4)),
    (1, 'Mossgate Gardens', 'Gardener', ['a1_fild06'], ('subrace', 'Plant', 4)),
    (1, 'Adderstone Gulch', 'Gulchrunner', ['a1_fild07'], ('ele', 'Water', 4)),
    (1, 'Mirefen', 'Fenstalker', ['a1_fild08'], ('res', 'Stun', 20)),
    (8, 'Rotmire Mangrove', 'Mirewalker', ['a3_tide01'], ('matk', None, 4)),
    (8, 'Stormtide Coast', 'Stormbreaker', ['a3_tide02'], ('atk', None, 4)),
    (8, 'The Coral Sanctum', 'Gorgonbane', ['a3_shrine'], ('race', 'Fish', 8)),
    (1, "Hangman's Grove", 'Gallowsbreaker', ['a1_fild09'], ('subrace', 'Demon', 4)),
    (9, 'Wakeful Heath', 'Laid to Rest', ['a4_soul01'], ('maxhp', None, 4)),
    (9, 'Burdened Fields', 'Soulbearer', ['a4_soul02'], ('race', 'Demon', 8)),
    (9, 'Listening Shore', 'Light Sleeper', ['a4_soul03'], ('aspd', None, 4)),
    (9, 'Pale Crypt F1', 'Never Signed', ['a4_crypt01'], ('subrace', 'Undead', 4)),
    (9, 'Pale Crypt F2', 'Weighed Fairly', ['a4_crypt02'], ('race', 'Angel', 8)),
    (10, 'Windscar Adrift', 'Islander', ['a5_isles'], ('race', 'Brute', 8)),
    (10, 'Cloudbreak Coil', 'Truce-Bearer', ['a5_coil'], ('size', 'Large', 6)),
    (10, 'Rimeholt Asunder', 'Surefooted', ['a5_rime'], ('race', 'Formless', 8)),
    (10, "Allfather's Vault F1", 'Cataloguer', ['a5_vault01'], ('critdmg', None, 5)),
    (10, "Allfather's Vault F2", 'Unbidden', ['a5_vault02'], ('cast', None, 4)),
    (11, 'The Unlit Forge', 'Blank', ['a5_works'], ('subele', 'Fire', 5)),
    (11, 'The Restless Hall', 'Benchmate', ['a5_beds'], ('subrace', 'DemiHuman', 5)),
    (11, "The Forge's Heart", 'Heartbeat', ['a5_heart'], ('maxsp', None, 5)),
    (2, 'Whistling Spires', 'Featherfoot', ['a2_fild06'], ('flee', None, 4)),
    (2, 'The Bitter Wells', 'Well-Wisher', ['a2_fild07'], ('subele', 'Poison', 4)),
    (2, "The Kings' Road", 'Road Warden', ['a2_fild08'], ('subrace', 'Undead', 4)),
    (3, 'The Briarwood', 'Briarwalker', ['a3_fild06'], ('subrace', 'Plant', 4)),
    (3, 'The Sinkmire', 'Bogtreader', ['a3_fild07'], ('subrace', 'Fish', 4)),
    (3, 'The Sunken Archive', 'Lorekeeper', ['a3_lib'], ('subele', 'Ghost', 4)),
    (3, 'The Shipgraveyard', 'Wreckwalker', ['a3_wreck'], ('subele', 'Water', 4)),
    (12, 'The Loose Roots', 'Loose End', ['a6_roots'], ('atk', None, 5)),
    (12, 'The Two Vales', 'Light Sleeper', ['a6_vale1', 'a6_vale2'], ('maxhp', None, 5)),
    (12, 'The Raising Ground', 'On the Crew', ['a6_ground'], ('matk', None, 5)),
    (12, 'First Drafts', 'Fair Copy', ['a6_draft'], ('cast', None, 5)),
    (12, 'The Gnawed Heart', 'Well Fed', ['a6_gnawed'], ('maxhp', None, 5)),
    (12, 'The Standing Sea', 'Slack Water', ['a6_sea'], ('atk', None, 5)),
    (12, 'Tarry', 'Festival Night', ['a6_tarry'], ('matk', None, 5)),
    (12, 'The Splash', 'Harvest Home', ['a6_splash'], ('maxhp', None, 5)),
    (12, 'The Backwater', 'Saved for Later', ['a6_back'], ('maxsp', None, 5)),
    (12, 'The Last Second', 'Once Around', ['a6_last'], ('aspd', None, 2)),
    (12, 'The Long Desk', 'Anybody Could Do It', ['a6_desk'], ('race', 'Angel', 8)),
    (12, 'Folio', 'Whoever Wears the Hat', ['a6_folio'], ('size', 'Small', 8)),
    (12, 'Underfoot', 'Finders Keepers', ['a6_under'], ('race', 'Formless', 8)),
    (12, 'The Bottom Drawer', 'Family Matters', ['a6_drawer'], ('race', 'DemiHuman', 8)),
    (12, 'The Inkwell', 'Order, Order', ['a6_ink'], ('race', 'Angel', 8)),
    # The Rift Collections (#331). New areas go after them, at the end: accounts and Regional Albums know a set by its
    # place.
    (13, 'Poring Family', 'Jelly Friend', None, ('items', None, 10)),
    (13, 'Orc Horde', 'Horde Breaker', None, ('race', 'DemiHuman', 5)),
    (13, 'Goblins and Kobolds', 'Camp Raider', None, ('subrace', 'DemiHuman', 4)),
    (13, 'Rattling Bones', 'Bonesetter', None, ('race', 'Undead', 5)),
    (13, 'Shambling Dead', 'Gravekeeper', None, ('subele', 'Undead', 4)),
    (13, 'Serpents and Scales', 'Snake Charmer', None, ('subele', 'Poison', 4)),
    (13, 'Of a Feather', 'Birdwatcher', None, ('flee', None, 8)),
    (13, 'Fur and Claw', 'Beast Tamer', None, ('race', 'Brute', 5)),
    (13, 'Wolf Pack', 'Lone Wolf', None, ('subrace', 'Brute', 4)),
    (13, 'On the Wing', 'Net Bearer', None, ('ele', 'Wind', 4)),
    (13, 'Things That Crawl', 'Beetle Fancier', None, ('race', 'Insect', 5)),
    (13, 'Too Many Legs', 'Webcutter', None, ('subrace', 'Insect', 4)),
    (13, 'Root and Stem', 'Green Thumb', None, ('race', 'Plant', 5)),
    (13, 'Living Stone', 'Stonebreaker', None, ('maxhp', None, 2)),
    (13, 'Dragonkin', 'Dragonfriend', None, ('race', 'Dragon', 5)),
    (13, 'Prontera Culverts', 'Rat Catcher', None, ('ele', 'Dark', 4)),
    (13, 'Byalan Island', 'Deep Diver', None, ('race', 'Fish', 5)),
    (13, 'Pyramid and Sands', 'Sand Walker', None, ('subele', 'Earth', 4)),
    (13, 'Sphinx', 'Riddle Master', None, ('ele', 'Fire', 4)),
    (13, 'Payon', 'Paper Charm', None, ('subrace', 'Undead', 4)),
    (13, 'Geffen and Geffenia', 'Demon Binder', None, ('race', 'Demon', 5)),
    (13, 'Glast Heim Castle', 'Knight Errant', None, ('size', 'Large', 4)),
    (13, 'Under Glast Heim', 'Jailer', None, ('ele', 'Undead', 4)),
    (13, 'Polluted Glast Heim', 'Untainted', None, ('subrace', 'Demon', 4)),
    (13, 'Clock Tower', 'Clockwinder', None, ('cast', None, 3)),
    (13, 'Amatsu', 'Festival Guest', None, ('res', 'Blind', 20)),
    (13, 'Kunlun', 'Cloud Walker', None, ('maxsp', None, 2)),
    (13, 'Louyang', 'Dragon Dancer', None, ('subele', 'Wind', 4)),
    (13, 'Ayothaya and Malaya', 'Far Traveler', None, ('res', 'Sleep', 20)),
    (13, 'Moscovia', 'Storyteller', None, ('subrace', 'Plant', 4)),
    (13, 'Turtle Island', 'Shell Collector', None, ('weight', None, 500)),
    (13, "Comodo's Shores", 'Beachcomber', None, ('subrace', 'Fish', 4)),
    (13, 'Umbala', 'Bungee Jumper', None, ('ele', 'Earth', 4)),
    (13, 'Winter Lands', 'Snow Angel', None, ('ele', 'Water', 4)),
    (13, 'Nogg Road and Thor', 'Firewalker', None, ('subele', 'Fire', 4)),
    (13, "Einbroch's Smoke", 'Shift Worker', None, ('ele', 'Poison', 4)),
    (13, 'Beneath Einbech', 'Canary', None, ('subrace', 'Formless', 4)),
    (13, 'Somatology Lab F1-F2', 'Test Subject', None, ('heal', None, 4)),
    (13, 'Somatology Lab F3-F4', 'Their Equal', None, ('critdmg', None, 4)),
    (13, 'Thanatos Tower', 'Tower Climber', None, ('ele', 'Ghost', 4)),
    (13, 'Fallen Temples', 'Unbeliever', None, ('race', 'Angel', 5)),
    (13, 'Rachel Sanctuary', 'Pilgrim', None, ('ele', 'Neutral', 4)),
    (13, 'Kiel and Juperos', 'Tinkerer', None, ('race', 'Formless', 5)),
    (13, 'Manuk and El Dicastes', 'Bradium Miner', None, ('atk', None, 2)),
    (13, 'Splendide and Bifrost', 'Fairy Friend', None, ('matk', None, 2)),
    (13, 'Niflheim', 'Half Awake', None, ('subele', 'Dark', 4)),
    (13, 'Guild Dungeons', 'Guildless', None, ('aspd', None, 2)),
    (13, 'Rudus', 'Quarantined', None, ('size', 'Medium', 4)),
    (13, "Varmundt's Mansion", 'Uninvited', None, ('subele', 'Water', 4)),
    (13, "Varmundt's Power Plant", 'Live Wire', None, ('subele', 'Ghost', 4)),
    (13, 'Verus', 'Scrap Dealer', None, ('size', 'Small', 4)),
    (13, 'Outlaws and Jailers', 'Quick Draw', None, ('crit', None, 2)),
    (13, 'Gray Wolf Forest and Oz', 'Yellow Brick', None, ('res', 'Bleeding', 20)),
    (12, 'Evenfall', 'Golden Hour', ['a6_even'], ('race', 'Plant', 8)),
    (12, 'The Hammermill', 'Fresh from the Mill', ['a6_mill'], ('race', 'Formless', 8)),
    (12, 'The Small Country', 'Mind Your Feet', ['a6_small'], ('size', 'Small', 8)),
    (12, 'The Smithy', 'Strike While It\'s Hot', ['a6_smith'], ('size', 'Large', 8)),
    (12, 'The Last Anvil', 'Famous Last Words', ['a6_anvil', 'a6_end'], ('race', 'Demon', 8)),
    (13, 'Forgotten Time Zone', 'Lukewarm', None, ('race', 'Formless', 4)),
    (12, 'Illusion of Underwater', 'Bigger Every Time', ['a6_tale'], ('race', 'Fish', 8)),
    (4, 'Cauldron Moor', 'Too Many Cooks', ['a4_moor'], ('items', None, 10)),
    (4, "Drowner's Ford", 'Exact Change', ['a4_ford'], ('weight', None, 300)),
    (1, 'Gloamhaven Manor', 'Plus One', ['a1_man1l', 'a1_man1r', 'a1_man2l', 'a1_man2r', 'a1_man3l', 'a1_man3r'],
     ('subele', 'Ghost', 4)),
]

# Each act's set, done when every area set of the act is full: its name, title and bonuses.
ACTS = [
    ('Greenwood', 'Warden of the Wilds', [('exp', None, 5), ('maxhp', None, 3)]),
    ('Dunes', 'Dune Strider', [('exp', None, 5), ('maxsp', None, 3)]),
    ('Jungle Coast', 'Jungle Stalker', [('exp', None, 5), ('flee', None, 5)]),
    ('Underworld', 'Lightbringer', [('exp', None, 5), ('subrace', 'Demon', 5), ('subrace', 'Undead', 5)]),
    ('Summit', 'Skybreaker', [('exp', None, 5), ('atk', None, 2), ('matk', None, 2)]),
]

# The headings after the acts, for area sets that belong to no act (numbered on from the last act in AREAS), so their
# sets don't hold back an act's title and bonus: Emberfall (#164), the Glassfall (#191), the Tidefall (#205),
# Soulfall (#205), Skyfall (#236), the Forge's Heart (#237) and the Unmade (#276) open only after Act 5, and the Rift
# Collections take in every rift.
GROUPS = ['Emberfall', 'Glassfall', 'Tidefall', 'Soulfall', 'Skyfall', "The Forge's Heart", 'The Unmade',
          'Rift Collections']

RACES = {'Insect': 'Insects', 'Plant': 'Plants', 'Brute': 'Brutes', 'Fish': 'Fish', 'DemiHuman': 'Demi-Humans',
         'Undead': 'the Undead', 'Demon': 'Demons', 'Formless': 'Formless', 'Dragon': 'Dragons', 'Angel': 'Angels'}

# Each kind of bonus: its text, the bonus commands it gives (form 1 for bonus, 2 for bonus2, the bonus type and its
# argument, with {} for the area's), and what its value is multiplied by in the script (a resistance in hundredths, a
# weight in tenths, a cast time as a reduction).
BONUSES = {
    'race': ('+{v}% damage against {name}', [(2, 'bAddRace', 'RC_{}'), (2, 'bMagicAddRace', 'RC_{}')], 1),
    'size': ('+{v}% damage against {name} monsters', [(2, 'bAddSize', 'Size_{}'), (2, 'bMagicAddSize', 'Size_{}')], 1),
    'subrace': ('-{v}% damage from {name}', [(2, 'bSubRace', 'RC_{}')], 1),
    'ele': ('+{v}% damage against the {name} element', [(2, 'bAddEle', 'Ele_{}'), (2, 'bMagicAddEle', 'Ele_{}')], 1),
    'subele': ('-{v}% damage from the {name} element', [(2, 'bSubEle', 'Ele_{}')], 1),
    'res': ('+{v}% resistance to {name}', [(2, 'bResEff', 'Eff_{}')], 100),
    'exp': ('EXP +{v}%', [(2, 'bExpAddRace', 'RC_All')], 1),
    'maxhp': ('Max HP +{v}%', [(1, 'bMaxHPrate', None)], 1),
    'maxsp': ('Max SP +{v}%', [(1, 'bMaxSPrate', None)], 1),
    'flee': ('FLEE +{v}', [(1, 'bFlee', None)], 1),
    'hit': ('HIT +{v}', [(1, 'bHit', None)], 1),
    'crit': ('Critical +{v}', [(1, 'bCritical', None)], 1),
    'critdmg': ('critical damage +{v}%', [(1, 'bCritAtkRate', None)], 1),
    'aspd': ('ASPD +{v}%', [(1, 'bAspdRate', None)], 1),
    'atk': ('ATK +{v}%', [(1, 'bAtkRate', None)], 1),
    'matk': ('MATK +{v}%', [(1, 'bMatkRate', None)], 1),
    'heal': ('healing skills +{v}%', [(1, 'bHealPower', None)], 1),
    'weight': ('weight limit +{v}', [(1, 'bAddMaxWeight', None)], 10),
    'cast': ('cast time -{v}%', [(1, 'bCastrate', None)], -1),
    'items': ('healing items restore {v}% more', [(1, 'bAddItemHealRate', None), (1, 'bAddItemSPHealRate', None)], 1),
}


def boosted(value):
    """A set's bonus value with its boss cards in, as the script works it out: half again, rounded toward zero."""
    return int(value * 3 / 2)


def describe(bonuses, boost=False):
    texts = []
    for kind, arg, value in bonuses:
        text = BONUSES[kind][0]
        name = RACES.get(arg, arg) if kind in ('race', 'subrace') else arg
        texts.append(text.format(v=boosted(value) if boost else value, name=name))
    text = texts[-1] if len(texts) == 1 else ', '.join(texts[:-1]) + ' and ' + texts[-1]
    return text[0].upper() + text[1:]


def commands(bonuses):
    """The (form, type, argument, value) of each bonus command the bonuses give."""
    out = []
    for kind, arg, value in bonuses:
        _, parts, scale = BONUSES[kind]
        out += [(form, kind_type, kind_arg.format(arg) if kind_arg else '0', value * scale)
                for form, kind_type, kind_arg in parts]
    return out


def area_drops(spawns, mobs, cards):
    """(area index, monster ID, card) for each area's cards, in AREAS order: the first monster on the area's maps whose
    first card is it, each card once. spawns: the monster IDs spawning on each map, in order; mobs: the monster
    database by ID; cards: card item IDs by AegisName."""
    seen = set()
    for i, (_, _, _, maps, _) in enumerate(AREAS):
        for name in maps or []:
            for mob_id in dict.fromkeys(spawns.get(name, [])):
                found = [cards[drop['Item']] for drop in mobs[mob_id].get('Drops') or [] if drop['Item'] in cards]
                if found and found[0] not in seen:
                    seen.add(found[0])
                    yield i, mob_id, found[0]


def area_cards(spawns, mobs, cards):
    """Each area's regular and boss cards, in AREAS order, with none for a Rift Collection (area_drops has the
    arguments)."""
    out = [([], []) for _ in AREAS]
    for i, mob_id, card in area_drops(spawns, mobs, cards):
        out[i][bestiary.is_boss(mobs[mob_id])].append((mobs[mob_id].get('Level', 1), card))
    return [([card for _, card in sorted(regular)], [card for _, card in sorted(bosses)]) for regular, bosses in out]


def spawns_by_map(mobs):
    """The monster IDs spawning on each map, in the order the scripts spawn them."""
    spawns = {}
    for path in bestiary.loaded_files('npc/re/scripts_main.conf', set()):
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            m = bestiary.SPAWN.match(line)
            if m and int(m[2]) in mobs:
                spawns.setdefault(m[1], []).append(int(m[2]))
    for map_name, bosses in bestiary.SCRIPT_BOSSES.items():
        spawns.setdefault(map_name, []).extend(bosses)
    return spawns


def wrap(head, items, indent='\t'):
    """A script statement of head and comma-separated items, wrapped at 120 columns (a tab counts as four)."""
    lines, line = [], indent + head
    for i, item in enumerate(items):
        piece = item + (', ' if i < len(items) - 1 else ';')
        if len(line.expandtabs(4)) + len(piece.rstrip()) > 120:
            lines.append(line.rstrip())
            line = indent + '\t'
        line += piece
    return lines + [line]


def quote(text):
    return '"' + text.replace('"', '\\"') + '"'


def arrays(prefix, groups, first_index):
    """The setarray lines for bonus commands grouped by set or act: where each group's commands start and how many
    there are, then each command's form, type, argument and value."""
    flat, first, count = [], [], []
    for group in groups:
        first.append(str(len(flat)))
        count.append(str(len(group)))
        flat += group
    lines = wrap('setarray %sFirst[%s], ' % (prefix, first_index), first)
    lines += wrap('setarray %sCount[%s], ' % (prefix, first_index), count)
    for name, field in (('Form', 0), ('Type', 1), ('Arg', 2), ('Val', 3)):
        lines += wrap('setarray %s%s, ' % (prefix, name), [str(c[field]) for c in flat])
    return lines


def write(mobs, cards, names):
    """mobs: the monster database by ID; cards: card item IDs by AegisName; names: item names by ID (build.py has all
    three). Returns each set's (regular cards, boss cards), in AREAS order."""
    spawns = spawns_by_map(mobs)
    sets = area_cards(spawns, mobs, cards)
    held = {card for regular, bosses in sets for card in regular + bosses}
    rifts = rift_sets.placed(mobs, cards, names, held, bestiary.is_boss)
    for i, (_, name, _, maps, _) in enumerate(AREAS):
        if maps is None:
            sets[i] = tuple([card.id for card in rifts[name] if card.regular is regular] for regular in (True, False))
    rift_sets.write(rifts, mobs)
    lines = ['//===== Album sets ==========================================',
             '//= Written by deploy/album/sets.py: the card album\'s area sets (album.txt, #97), each with its act,',
             "//= name, title, regular card count and cards, then each set's and each act's bonuses. Don't edit it;",
             '//= rerun deploy/album/build.py.',
             '//============================================================', '',
             '// Called by the Album NPC\'s OnInit after the Christmas set, so the area sets come after it.',
             'function\tscript\tF_AlbAreaSets\t{',
             '\tfreeloop(1);\t// numbering every set\'s cards takes more loop jumps than one script run allows',
             '\t.@first = $@AlbSets;']
    for (act, name, title, maps, _), (regular, bosses) in zip(AREAS, sets):
        if not regular:
            raise SystemExit('%s has no cards' % name)
        lines.append('\t// %s: %s' % (name, ', '.join(maps or ['rift_sets.md'])))
        lines += wrap('callfunc "F_AlbSet", %d, %s, %s, %d, 0, 0, ' % (act, quote(name), quote(title), len(regular)),
                      [str(c) for c in regular + bosses])
        # Each map's set, for the Regional Album a Gold Map Star chest gives (stars.txt).
        lines += ['\tsetd "$@AlbMap_%s", $@AlbSets - 1;' % m for m in maps or []]
    lines.append("\t// What each set gives when full, and with its boss cards (F_AlbStage), from .@first on.")
    for i, ((_, _, _, _, bonus), (_, bosses)) in enumerate(zip(AREAS, sets)):
        lines.append('\t$@AlbFull$[.@first + %d] = %s;' % (i, quote(describe([bonus]) + '.')))
        if bosses:
            lines.append('\t$@AlbComplete$[.@first + %d] = %s;' % (i, quote(describe([bonus], True) + ' instead.')))
    lines += arrays('$@AlbSB', [commands([b]) for *_, b in AREAS], '.@first')
    lines.append("\t// Each regular card and its monster, for the weekly card bounties (card_bounties.txt).")
    pairs = [str(n) for _, mob_id, card in area_drops(spawns, mobs, cards) if not bestiary.is_boss(mobs[mob_id])
             for n in (card, mob_id)]
    lines += wrap('setarray .@mob, ', pairs)
    lines += ['\tfor (.@i = 0; .@i < getarraysize(.@mob); .@i += 2)', '\t\t$@AlbMobOf[.@mob[.@i]] = .@mob[.@i + 1];',
              '\tfreeloop(0);']
    lines.append("\t// Each act's set, from 1: its name, title, bonus text and bonuses.")
    lines += wrap('setarray $@AlbActName$[1], ', [quote(a[0]) for a in ACTS])
    lines += wrap('setarray $@AlbActTitle$[1], ', [quote(a[1]) for a in ACTS])
    lines += wrap('setarray $@AlbActText$[1], ', [quote(describe(a[2]) + '.') for a in ACTS])
    lines += arrays('$@AlbAB', [commands(a[2]) for a in ACTS], '1')
    lines.append("\t// The headings after the acts, whose sets give no act bonus.")
    lines += wrap('setarray $@AlbActName$[%d], ' % (len(ACTS) + 1), [quote(g) for g in GROUPS])
    lines += ['\t$@AlbActs = %d;' % len(ACTS), '\t$@AlbHeadings = %d;' % (len(ACTS) + len(GROUPS)),
              "\t$@AlbRifts = %d;\t// the Rift Collections' heading"
              % (len(ACTS) + 1 + GROUPS.index('Rift Collections')),
              '\treturn;', '}', '']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    return sets
