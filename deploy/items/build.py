"""Writes portal/src/items.json for the item pages of the portal's database: for each item, what in the game asks for
it ("Used for") and where it comes from besides the monsters' drop lists ("Obtained from"). It reads:
- portal/src/acts.json and events.json (deploy/acts/build.py): the items fetch quests take;
- portal/src/relics.json (deploy/relics/build.py): the relic exchange;
- portal/src/adventures.json and database.json: the Ventures' names, map names and shop prices;
- the scripts npc/scripts_custom.conf loads: quest rewards (the bounties and wave events too), the Hatter, the Artisan's
  jobs (crafting.txt, refiner.txt, marks.txt), the Armory, the Camp Cooks, the card album, Christmas, the Woods Hermit,
  Soulfall's Ferryman, the Mirage Oasis's Ayla, Map Stars' keys and chests, the Star Atlas's Waystone work, @magnify,
  the NPC shops, loot.txt's extra monster loot and the branches;
- db/import/item_cash.yml: the Cash Shop;
- db/re/skill_db.yml, produce_db.txt and pet_db.yml, db/create_arrow_db.yml and portal/src/skills.json: what players'
  skills cost, what players brew, forge, cook and make arrows from, and what pets eat and evolve with.
Random rewards (what chests, Ventures, delves and boxes hold, and quests' random uniques and gear) aren't
lists of items, so they're left out.

Each entry is a row: `how` (the NPC or system), `where`, and as it applies `name` (a quest, set or job), `item` (the
other item: what this one makes, or what it's made from), `amount` (of this item), `cost` ([item, amount] pairs of
what else it takes), `zeny`, `marks` and `note`.

Rerun it after changing any of those scripts or rerunning the builds above, from anywhere:
python deploy/items/build.py
"""
import importlib.util
import json
import re
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'portal/src'
CUSTOM = ROOT / 'npc/custom'
OUT = SRC / 'items.json'



def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The acts' builder for its script splitter and shared quests, and the hunt planner's for its item table
acts_build = _module('acts_build', 'deploy/acts/build.py')
hunt = _module('hunt_build', 'deploy/hunt/build.py')
# The Waystones' builder, for each catalyst's race or element as the client names it
waystones = _module('waystones', 'deploy/waystones.py')

EVERY_CAMP = 'Every camp'
CAMPS = [f'a{act}_camp' for act in range(1, acts_build.ACTS + 1)]
LUTIE = 'Lutie, in December'
ALBUM = 'Album Keeper, every camp'
DUST = 60006  # Shard Dust
GETITEM = re.compile(r'getitem (\d+), (\d+);')


def row(how, where, **rest):
    """A row of a table, without the parts that don't apply."""
    return dict(how=how, where=where, **{key: value for key, value in rest.items() if value not in (None, [], '')})


def array(body, name):
    """The values a script sets with `setarray .<name>, ...;` (or `.<name>[<n>]`, from index n; a global name, from
    $, has no dot): strings for a name ending in $, else numbers, with None before index n."""
    scope = '' if name.startswith('$') else r'\.'
    found = re.search(r'setarray %s%s(?:\[(\d+)\])?,(.*?);' % (scope, re.escape(name)), body, re.S)
    values = re.sub(r'//[^\n]*', '', found[2])
    if name.endswith('$'):
        items = [text.replace('\\"', '"') for text in re.findall(r'"((?:[^"\\]|\\.)*)"', values)]
    else:
        items = [int(n) for n in re.findall(r'-?\d+', values)]
    return [None] * int(found[1] or 0) + items


def pairs(text, separator=','):
    """[item, amount] pairs from "item,amount,item,amount,..."."""
    numbers = [int(n) for n in text.split(separator)]
    return [[numbers[i], numbers[i + 1]] for i in range(0, len(numbers), 2)]


def others(cost, item):
    """The pairs of <cost> for items other than <item>."""
    return [pair for pair in cost if pair[0] != item]


def bodies(*files):
    """{NPC name: its script} for the NPCs in <files> of npc/custom."""
    return {name: body for _, name, _, body in acts_build.script_npcs(files)}


def section(body, label):
    """The part of a script from <label>: to the next label or the end."""
    start = re.search(r'^%s:$' % label, body, re.M).end()
    following = re.search(r'^[A-Za-z_]+:$', body[start:], re.M)
    return body[start:start + following.start()] if following else body[start:]


def loaded_scripts():
    """The scripts that npc/scripts_custom.conf loads, as paths from the repository's root."""
    return list(acts_build.bestiary.loaded_files('npc/scripts_custom.conf', set()))


def place_name(names, map_name):
    return names.get(map_name, map_name)


def places(names, maps):
    """Where an NPC with copies on <maps> stands: "Every camp" when it's in all five, then the other maps' names."""
    maps = list(dict.fromkeys(maps))
    camps = all(camp in maps for camp in CAMPS)
    rest = [place_name(names, m) for m in maps if not (camps and m in CAMPS)]
    return ', '.join(([EVERY_CAMP] if camps else []) + rest)


class Tables:
    """The rows for every item, as the readers below add them."""

    def __init__(self):
        self.uses = defaultdict(list)
        self.sources = defaultdict(list)

    def trade(self, how, where, cost, gives, amount=1, zeny=None, name=None, note=None):
        """A trade of the [item, amount] pairs <cost> (and <zeny>) for <amount> of the item <gives>."""
        for item, n in cost:
            self.uses[item].append(row(how, where, item=gives, amount=n, cost=others(cost, item), zeny=zeny,
                                       name=name, note=note))
        self.sources[gives].append(row(how, where, amount=amount if amount > 1 else None, cost=cost, zeny=zeny,
                                       name=name, note=note))


def cases(body):
    """{case number: its script} for the switch of a script's S_Reward."""
    found = re.findall(r'case (\d+):(.*?)(?=\n\tcase \d+:|\n\t}\n)', section(body, 'S_Reward'), re.S)
    return {int(number): text for number, text in found}


def quests(tables, quest_list):
    """The items fetch quests take, and the items quests give: main quests' S_Reward cases (by their index in the
    giver's .@quests), each side quest's script from its completequest to the dialog's end, and the shared bounty's and
    wave event's rewards for each act."""
    by_id = {quest['id']: quest for quest in quest_list}

    def where(quest):
        return f"{quest['giver']}, {quest['place']}"

    for quest in quest_list:
        for item, n in quest['items']:
            tables.uses[item].append(row('Quest', where(quest), name=quest['title'], amount=n))

    def reward(qid, found, note=None):
        quest = by_id.get(qid)
        if quest:
            for item, n in found:
                tables.sources[int(item)].append(row('Quest', where(quest), name=quest['title'],
                                                     amount=int(n) if int(n) > 1 else None, note=note))

    # moonlit_hollows.txt has Act 1's last main quests, the Moonlit Vigil's: Sister Avel's S_Reward and the ranger
    # captain's finale.
    files = [f'act{act}_{kind}.txt' for act in range(1, 6) for kind in ('quests', 'side')] + ['christmas.txt',
                                                                                         'moonlit_hollows.txt']
    npcs = bodies(*files)
    for body in npcs.values():
        if 'S_Reward:' in body and 'setarray .@quests' in body:
            ids = array(body, '@quests')
            for index, text in cases(body).items():
                reward(ids[index], GETITEM.findall(text))
        for qid, text in re.findall(r'completequest (\d+);(.*?)(?:close|end|return);', body, re.S):
            reward(int(qid), GETITEM.findall(text))

    # The scripts every act's copy runs (acts_build.SHARED), by the quest's number among the act's side quests.
    shared = {script: number for number, script in acts_build.SHARED.items()}
    bounty, wave = npcs['BountyBoard'], npcs['WaveEvent']
    first = re.search(r'if \(!getd\(\.@day\$\)\) \{(.*?)\} else \{(.*?)\}', bounty, re.S)
    daily = re.findall(r'getitem (\d+), \.(\w+)\[\.@act\];', first[2])
    waves = cases(wave)
    for act in range(1, acts_build.ACTS + 1):
        board = acts_build.side_base(act) + shared['BountyBoard']
        reward(board, GETITEM.findall(first[1]), note='the first bounty only')
        reward(board, [(item, array(bounty, key)[act]) for item, key in daily], note='each bounty after the first')
        if act in waves:
            reward(acts_build.side_base(act) + shared['WaveEvent'], GETITEM.findall(waves[act]))


def hatter(tables, ventures):
    body = bodies('hatter.txt')['Hatter#camp']
    for hat, act, mats, zeny, costume in zip(array(body, 'Hats'), array(body, 'Where$'), array(body, 'Mats$'),
                                             array(body, 'Zeny'), array(body, 'Costume')):
        tables.trade('Hatter', 'Selvage' if act == 'Act 6' else f'{act} camp', pairs(mats), hat, zeny=zeny)
        tables.trade('Hatter', EVERY_CAMP, [[hat, 1]], costume, zeny=zeny, note='turns the hat into its costume')
    for venture, costume in enumerate(array(body, 'VenCostume')):
        if costume:
            tables.sources[costume].append(row('Hatter', EVERY_CAMP,
                                               note=f'free for all five stars in {ventures[venture]}'))
    album = int(re.search(r'\.AlbumCostume = (\d+);', body)[1])
    tables.sources[album].append(row('Hatter', EVERY_CAMP, note='free once every album set of all five acts is full'))


def boots_upgrades(tables, guide, boots):
    """Old Glast Heim's upgrades for the Temporal Boots: a stat, a card slot, then enchants and a power."""
    for form, slotted in zip(boots['forms'], boots['slotted']):
        tables.trade('Relics', guide, [boots['formPrice'], [boots['base'], 1]], form)
        tables.trade('Relics', guide, [boots['slotPrice'], [form, 1]], slotted)
    note = 'set in a worn pair of Temporal Boots'
    for at, enchant in enumerate(boots['enchants']):
        tables.trade('Relics', guide, [boots['enchantPrices'][at % len(boots['enchantPrices'])]], enchant, note=note)
    for power in boots['finals']:
        tables.trade('Relics', guide, [boots['finalPrice']], power, note=note)


def relics(tables, data):
    """The relic exchange (deploy/relics/build.py), and what each clear and chest pays."""
    for run in data:
        guide = run['guide'].replace(' in ', ', ')
        for reward in run['rewards']:
            base = [[reward['base'], 1]] if 'base' in reward else []
            tables.trade('Relics', guide, reward['price'] + base, reward['id'])
        for relic in run['relics']:
            tables.trade('Relics', guide, [[relic['id'], 1]], DUST, amount=relic['dust'])
        if 'boots' in run:
            boots_upgrades(tables, guide, run['boots'])
        paid, amount = run['pays']
        tables.sources[paid].append(row(run['instance'], 'Every clear', amount=amount, note='for each player inside'))
        tables.sources[paid].append(row(run['instance'], 'The locked chest', amount=run['chest'],
                                        note='for a Fortune charge'))


def christmas(tables):
    npcs = bodies('christmas.txt')
    santa = npcs['Santa Claus#xm']
    shop = section(santa, 'S_Shop')
    uniques = array(santa, 'Uniques')
    candy = int(re.search(r'F_Have\((\d+)\);', shop)[1])
    tables.trade('Santa Claus', 'Lutie, January to November', [[candy, 1]], DUST,
                 amount=int(re.search(r'\$@CaneDust = (\d+);', npcs['Christmas'])[1]))
    for item, cost in zip(array(shop, '@items'), array(shop, '@costs')):
        if item:
            tables.trade('Santa Claus', LUTIE, [[candy, cost]], item)
            continue
        # 0 is a random one of the uniques: one row for the candy canes, and one on each unique.
        tables.uses[candy].append(row('Santa Claus', LUTIE, name='a random Christmas unique', amount=cost))
        for unique in uniques:
            tables.sources[unique].append(row('Santa Claus', LUTIE, cost=[[candy, cost]],
                                              note='a random one of the Christmas uniques'))
    present = re.search(r'#XmasPresent = gettime\(DT_YYYYMMDD\);(.*?)mes', santa, re.S)[1]
    for item, n in GETITEM.findall(present):
        tables.sources[int(item)].append(row('Santa Claus', LUTIE, name="the day's present", amount=int(n),
                                             note="one a day for each account"))
    horns = section(santa, 'S_Horns')
    take = re.search(r'F_Take\((\d+), (\d+)\);', horns)
    bell = int(re.search(r'F_GetUnique", (\d+);', horns)[1])
    tables.trade('Santa Claus', LUTIE, [[int(take[1]), int(take[2])]], bell)
    elf = npcs['Workshop Elf#xm']
    for item, amount, mats, zeny in zip(array(elf, 'Items'), array(elf, 'Amount'), array(elf, 'Mats$'),
                                        array(elf, 'Zeny')):
        tables.trade('Workshop Elf', LUTIE, pairs(mats), item, amount=amount, zeny=zeny)


def catalysts():
    """The catalysts' items, by race and then by element (the Artificer's OnInit in crafting.txt)."""
    artificer = bodies('crafting.txt')['Artificer#camp']
    count = int(re.search(r'for \(\.@i = 0; \.@i < (\d+); \.@i\+\+\) \{\s*\.CatalystItem', artificer)[1])
    bases = re.findall(r'\.CatalystItem\[(?:10 \+ )?\.@i\] = (\d+) \+ \.@i;', artificer)
    return [[int(base) + i for i in range(count)] for base in bases]


def skill_catalysts():
    """The Skill Catalysts' items (#183), which the Artificer's OnInit sets after the race and element catalysts."""
    artificer = bodies('crafting.txt')['Artificer#camp']
    return [int(n) for n in re.search(r'setarray \.CatalystItem\[\d+\], ([\d, ]+);', artificer)[1].split(', ')]


def artisan(tables):
    npcs = bodies('crafting.txt', 'refiner.txt', 'marks.txt')
    artificer = npcs['Artificer#camp']
    for shard in array(artificer, '@shards'):
        tables.uses[shard].append(row('Artificer', EVERY_CAMP, name='crafting bonuses onto gear', amount=1))
    for item in sum(catalysts(), []):
        tables.uses[item].append(row('Artificer', EVERY_CAMP, name='tipping a crafted bonus toward a race or element',
                                     amount=1))
    for item in skill_catalysts():
        tables.uses[item].append(row('Artificer', EVERY_CAMP, name="tipping a crafted bonus toward your class line's "
                                     'skills', amount=1))

    salvager = npcs['Salvager#camp']
    dust = int(re.search(r'\.Dust = (\d+);', salvager)[1])
    tables.sources[dust].append(row('Salvager', EVERY_CAMP, note='from salvaging loot gear'))
    for shard, price in zip(array(salvager, 'Shards'), array(salvager, 'ShardPrice')):
        tables.trade('Salvager', EVERY_CAMP, [[dust, price]], shard)

    exchange = npcs['Shard Exchange#camp']
    line, cost = array(exchange, 'Line'), int(re.search(r'\.Cost = (\d+);', exchange)[1])
    for low, high in zip(line, line[1:]):
        tables.trade('Shard Exchange', EVERY_CAMP, [[low, cost]], high)

    essences = npcs['Essences#camp']
    cost = list(map(list, zip(array(essences, 'Cost'), array(essences, 'CostAmount'))))
    for essence, into in zip(array(essences, 'Essence'), array(essences, 'Into$')):
        tables.trade('Essence Crafter', EVERY_CAMP, cost, essence)
        tables.uses[essence].append(row('Essence Crafter', EVERY_CAMP, name=f'a bonus for {into}', amount=1))

    refiner = npcs['Refiner#camp']
    stones, tiers, counts = array(refiner, 'Stones'), array(refiner, 'StoneTier'), array(refiner, 'StoneCount')
    band_tier = int(re.search(r'\.BandTier = (\d+);', refiner)[1])
    for tier, (stone, price) in enumerate(zip(stones, array(refiner, 'DustPrice'))):
        # A row for each level, since each takes its own number of stones (#142). From .BandTier on, any stone does.
        for level, t in enumerate(tiers):
            if t == min(tier, band_tier) and level > 0:
                tables.uses[stone].append(row('Refiner', EVERY_CAMP, name=f'refining to +{level}',
                                              amount=counts[level]))
        tables.trade('Refiner', EVERY_CAMP, [[dust, price]], stone)
    for step in yaml.safe_load((ROOT / 'db/gear_steps.yml').read_text(encoding='utf-8'))['Body']:
        tables.uses[step['Stone']].append(row('Artisan', EVERY_CAMP, name=f"re-forging gear into {step['Name']}",
                                              amount=step['Stones']))
    seal = int(re.search(r'\.Seal = (\d+);', refiner)[1])
    tables.uses[seal].append(row('Refiner', EVERY_CAMP, name='keeping the level when a refine fails',
                                 amount=1))
    tables.trade('Refiner', EVERY_CAMP, [[dust, int(re.search(r'\.SealDust = (\d+);', refiner)[1])]], seal)

    broker = npcs['Shard Broker#camp']
    for shard, count, marks in zip(array(broker, 'Shards'), array(broker, 'Count'), array(broker, 'Marks')):
        tables.uses[shard].append(row('Shard Broker', EVERY_CAMP, name=f'{marks} Mark{"s" if marks > 1 else ""}',
                                      amount=count))


def armory(tables):
    body = bodies('armory.txt')
    armory_npc = next(text for text in body.values() if 'callsub S_Trial' in text)
    where = 'Every camp and the Market Square'
    trials = re.findall(r'callsub S_Trial, "([^"]+)", \d+, \d+, \d+, [^,]+, [^,]+, (\d+), (\d+),', armory_npc)
    for name, item, amount in trials:
        if int(item):
            tables.uses[int(item)].append(row('Armory', where, name=f'the {name} trial', amount=int(amount)))
    # Ammunition from its Marksman rank, after its trial (an index into the trials, -1 for none), and its quiver from
    # rank 2 (S_Stock).
    for ammo, rank, trial, price, quiver in re.findall(r'callsub S_Ammo, (\d+), (\d+), (-?\d+), (\d+), (\d+);',
                                                       armory_npc):
        after = f' after the {trials[int(trial)][0]} trial' if int(trial) >= 0 else ''
        tables.sources[int(ammo)].append(row('Armory', where, zeny=int(price),
                                             note=f'from Marksman rank {rank}{after}'))
        if int(quiver):
            tables.sources[int(quiver)].append(row('Armory', where, zeny=int(price) * 500,
                                                   note=f'from Marksman rank {max(int(rank), 2)}{after}'))
    master = int(re.search(r'\.MasterQuiver = (\d+);', armory_npc)[1])
    tables.sources[master].append(row('Armory', where, note='at Marksman rank 5'))
    # Donations: ranges of materials for one amount of Marksman experience, then single items with their own.
    ranges = array(armory_npc, '@ranges')
    each = int(re.search(r'\.DonateXP\[\.@i\] = (\d+);', armory_npc)[1])
    donated = [(item, each) for low, high in zip(ranges[::2], ranges[1::2]) for item in range(low, high + 1)]
    items, xp = (re.search(r'setarray \.%s\[\.@i\], ([\d, ]+);' % name, armory_npc)[1].split(', ')
                 for name in ('Donate', 'DonateXP'))
    for item, points in donated + list(zip(map(int, items), map(int, xp))):
        tables.uses[item].append(row('Armory', where, name=f'{points} Marksman XP', amount=1))


def meals(tables):
    body = bodies('meals.txt')['F_CampMeal']
    # The rare ingredient ('@rare') was only the feast's, retired in #138.
    for key, name in (('@ingA', 'meals'), ('@ingB', 'meals')):
        for act, item in enumerate(array(body, key)):
            if act:
                tables.uses[item].append(row('Camp Cook', 'Every camp', name=name,
                                             note=f"while Act {act}'s camp is the furthest you've opened; "
                                                  'the amount depends on the dish'))
    # Emberfall's two dishes, two drops each, from Act 1's cook once the Valkyrie Queen is beaten.
    for i, item in enumerate(array(body, '@ember')):
        dish = ('the forgefire roast', 'the ashcap broth')[i // 2]
        tables.uses[item].append(row('Camp Cook', 'Act 1 camp', name=dish, amount=5,
                                     note='after beating the Valkyrie Queen'))
    # The Glassfall's two, the same way from Act 2's cook.
    for i, item in enumerate(array(body, '@glass')):
        dish = ('the glasshide stew', 'the stormglass tea')[i // 2]
        tables.uses[item].append(row('Camp Cook', 'Act 2 camp', name=dish, amount=5,
                                     note='after beating the Valkyrie Queen'))
    # The Tidefall's two, the same way from Act 3's cook.
    for i, item in enumerate(array(body, '@tide')):
        dish = ('the stormkelp salad', 'the pearl chowder')[i // 2]
        tables.uses[item].append(row('Camp Cook', 'Act 3 camp', name=dish, amount=5,
                                     note='after beating the Valkyrie Queen'))
    # Soulfall's two, the same way from Act 4's cook.
    for i, item in enumerate(array(body, '@soul')):
        dish = ('the marrow soup', 'the light-heart pretzels')[i // 2]
        tables.uses[item].append(row('Camp Cook', 'Act 4 camp', name=dish, amount=5,
                                     note='after beating the Valkyrie Queen'))
    # Skyfall's two, the same way from Act 5's cook.
    for i, item in enumerate(array(body, '@sky')):
        dish = ('the windproof stew', 'the cloudberry tart')[i // 2]
        tables.uses[item].append(row('Camp Cook', 'Act 5 camp', name=dish, amount=5,
                                     note='after beating the Valkyrie Queen'))
    # The Forge's Heart's two, from the same cook.
    for i, item in enumerate(array(body, '@works')):
        dish = ('the ashproof broth', 'the hearth loaf')[i // 2]
        tables.uses[item].append(row('Camp Cook', 'Act 5 camp', name=dish, amount=5, note='after Down the Line'))


def album(tables):
    text = ''.join((CUSTOM / name).read_text(encoding='utf-8') for name in ('album_sets.txt', 'album.txt'))
    for name, full, complete, cards in re.findall(
            r'callfunc "F_AlbSet", \d+, "([^"]+)", "[^"]*", \d+, (\d+), (\d+),([\d,\s]+);', text):
        for card in re.findall(r'\d+', cards):
            tables.uses[int(card)].append(row('Card Album', ALBUM, name=f'the {name} set',
                                              amount=1))
        for item, note in ((full, f'for every regular card of the {name} set'),
                           (complete, f'for every card of the {name} set, boss cards included')):
            if int(item):
                tables.sources[int(item)].append(row('Card Album', ALBUM, note=note))
    # The card albums (#158): Album Pages bind into a Worn Album, and the Album Keeper sells every album for Marks.
    page, worn, collector, regional, more = array(text, '$@AlbBook')
    room = int(re.search(r'\$@AlbBookRoom = (\d+);', text)[1])
    pages = int(re.search(r'\$@AlbPages = (\d+);', text)[1])
    worn_marks, regional_marks, collector_marks = array(text, '$@AlbBookMarks')
    tables.uses[page].append(row('Card Album', ALBUM, item=worn, amount=pages))
    chance = int(re.search(r'\.AlbumPageChance = (\d+);', bodies('loot.txt')['Loot'])[1])
    tables.sources[page].append(row('Monsters', 'Act maps', note=f'{chance / 100:g}% from any monster in the five acts'))
    tables.sources[worn] += [row('Card Album', ALBUM, cost=[[page, pages]]), row('Card Album', ALBUM, marks=worn_marks)]
    tables.sources[collector].append(row('Card Album', ALBUM, marks=collector_marks))
    areas = len(re.findall(r'callfunc "F_AlbSet", [1-9]', text))
    for item in [*range(regional, regional + min(areas, room)), *range(more, more + areas - room)]:
        tables.sources[item].append(row('Card Album', ALBUM, marks=regional_marks,
                                        note='once your album holds a card of its set'))


def crafters(tables, names):
    """What each NPC makes with F_TradeFor (fetch.txt), its .Gear or another of its lists at its .Recipe$ prices and its
    .Goods at its .Price$ ones, and the work of one that calls F_WornWork, which turns a worn piece into a better version
    for so many of a material."""
    files = [Path(script).name for script in loaded_scripts() if script.startswith('npc/custom/')]
    for map_name, name, _, body in acts_build.script_npcs(files):
        how, where = name.split('#')[0], place_name(names, map_name)
        trades = re.findall(r'"F_TradeFor", "[^"]*", \.(@?\w+), \.(@?\w+\$)(?:, (\d+))?\)', body)
        for made, prices, amount in trades:
            # An NPC that opens its .Gear step by step offers what's open as .@gear, and one whose prices change copies
            # its .Recipe$ first.
            made = 'Gear' if made == '@gear' else made
            if f'setarray .{prices},' not in body:
                prices = 'Recipe$'
            if f'setarray .{made},' not in body or f'setarray .{prices},' not in body:
                continue
            for gear, recipe in zip(array(body, made), array(body, prices)):
                tables.trade(how, where, pairs(recipe, ' '), gear, amount=int(amount or 1))
        if not trades:
            continue
        if work := re.search(r'"F_WornWork", "[^"]*", \.(\w+), \.(\w+), (\d+), (\d+)\)', body):
            for base, better in zip(array(body, work[1]), array(body, work[2])):
                tables.trade(how, where, [[base, 1], [int(work[3]), int(work[4])]], better)


def listed(names, most=3):
    """The first few of some names, without repeats, and how many more there are."""
    names = list(dict.fromkeys(names))
    shown, more = names[:most], len(names) - most
    if more > 0:
        return f'{", ".join(shown)} and {more} more'
    return ' and '.join([', '.join(shown[:-1]), shown[-1]] if shown[1:] else shown)


def hand_ins(tables, names):
    """What an NPC or a place takes outside quests, recipes and the trades above."""
    for item, how, map_name, amount, note in (
            (60470, 'Fox-Sealed Door', 'a1_dun04', 1, None),
            (60525, 'The Gallows', 'a1_fild09', 3, 'with 5 Decomposed Ropes, to call the Hangman'),
            (60640, 'Captain Rourke', 'a2_fild04', 1, 'bait for what lives in the oasis'),
            (60718, 'Font', 'a3_dun02', 1, 'to clean it'),
            (60723, 'Egg', 'a6_roots', 10, 'for the quest Something in Here'),
            (60724, "Root's End", 'a6_roots', 3, 'with 3 Bent Stitches, to tie it'),
            (60725, "Root's End", 'a6_roots', 3, 'with 3 Loose Strands, to tie it'),
            (60941, 'Anvil', 'a5_forge', 1, 'for an edge on your weapon, or to break it for Break the Anvils')):
        tables.uses[item].append(row(how, place_name(names, map_name), amount=amount, note=note))
    hall, tove = bodies('proving_hall.txt')['ProvingHall'], bodies('loose_roots.txt')['Ropemaker Tove#a6']
    for item, cost in zip(array(hall, 'ShopItem'), array(hall, 'ShopCost')):
        tables.trade('Goll', place_name(names, 'a6_prove'), [[60810, cost]], item)
    tables.trade('Ropemaker Tove', place_name(names, 'a6_camp'), [[60726, 1]], 60728,
                 amount=int(re.search(r'\.Stones = (\d+);', tove)[1]))


def gravestones(tables):
    """What summons each monster at its gravestone (tombs.txt), and one without a gravestone in the Reckoning Ring
    (reckoning.txt)."""
    mobs, ring = acts_build.bestiary.monsters(), bodies('reckoning.txt')['Reckoning']
    times = int(re.search(r'\.CostMult = (\d+);', ring)[1])
    for body, how, where, many in ((bodies('tombs.txt')['TombSummon'], 'Gravestone', 'Where it fell', 1),
                                   (ring, 'Reckoner', 'The Reckoning Ring', times)):
        for mob, cost in re.findall(r'setarray \.Cost(\d+), ([\d, ]+);', body):
            for item, amount in pairs(cost):
                tables.uses[item].append(row(how, where, name=mobs[int(mob)]['Name'], amount=amount * many,
                                             note='to call it back'))


def players_own(tables):
    """What players use up by themselves: their skills' costs, what they brew, forge, cook and make arrows from, and their
    pets' food and what those need to evolve."""
    items, ids = hunt.item_table()
    skills = json.loads((SRC / 'skills.json').read_text(encoding='utf-8'))['skills']
    mobs = {mob['AegisName']: mob['Name'] for path in ('db/re/mob_db.yml', 'db/import/mob_db.yml')
            for mob in hunt.load(path) if 'AegisName' in mob and 'Name' in mob}
    uses = defaultdict(lambda: defaultdict(list))   # {item ID: {what uses it: [names]}}
    for skill in hunt.load('db/re/skill_db.yml'):
        if name := skills.get(str(skill['Id'])):
            for cost in skill.get('Requires', {}).get('ItemCost', []):
                uses[ids[cost['Item']]]['Skills'].append(name)
    for line in (ROOT / 'db/re/produce_db.txt').read_text(encoding='utf-8').splitlines():
        if re.match(r'\d+,', line):
            _, made, level, skill, _, *materials = [int(n) for n in line.split('//')[0].split(',') if n.strip()]
            # Without a skill it's for a cooking kit, except level 30: nothing gives the kit for that.
            how = skills.get(str(skill), 'Cooking kits' if level < 30 else None)
            for material in materials[::2] if how else []:
                uses[material][how].append(items[made]['Name'])
    for entry in hunt.load('db/create_arrow_db.yml') + hunt.load('db/import/create_arrow_db.yml'):
        uses[ids[entry['Source']]][skills['147']] += [items[ids[made['Item']]]['Name'] for made in entry['Make']]
    for pet in hunt.load('db/re/pet_db.yml'):
        if 'FoodItem' in pet:
            uses[ids[pet['FoodItem']]]['Pet food'].append(mobs[pet['Mob']])
        for form in pet.get('Evolution', []):
            for needed in form['ItemRequirements']:
                uses[ids[needed['Item']]]['Pet evolution'].append(mobs[form['Target']])
    for item, hows in uses.items():
        for how, names in hows.items():
            tables.uses[item].append(row(how, 'Anywhere', name=listed(names)))


def woods_hermit(tables, names):
    hermit = bodies('haunted_woods.txt')['Woods Hermit']
    where = place_name(names, 'a1_fild04')
    tokens = section(hermit, 'S_Tokens')
    token = int(re.search(r'F_Have\((\d+)\) < \.@costs', tokens)[1])
    for item, cost in zip(array(tokens, '@items'), array(tokens, '@costs')):
        tables.trade('Woods Hermit', where, [[token, cost]], item)


def soulfall_ferryman(tables, names):
    ferryman = bodies('soulfall.txt')['Soulfall Ferryman']
    where = '%s and %s' % (place_name(names, 'a4_soul02'), place_name(names, 'a4_soul03'))
    penny = int(re.search(r'F_Have\((\d+)\)', ferryman)[1])
    tables.sources[penny].append(row('Monsters', 'Soulfall', note='for laying the risen to rest on the Wakeful Heath, '
                                     'souls down in the Burdened Fields, long chains of kills on the Listening Shore, and holding '
                                     'bargains or keeping the scales level in the Pale Crypt'))
    for item, cost in zip(array(ferryman, 'Sells'), array(ferryman, 'Costs')):
        tables.trade('Ferryman of the Dead', where, [[penny, cost]], item)


def ayla(tables, names):
    """Trademistress Ayla's trades for Sun Coins (mirage_oasis.txt)."""
    trader = bodies('mirage_oasis.txt')['Trademistress Ayla']
    where = place_name(names, 'a2_fild04')
    coin = int(re.search(r'F_Have\((\d+)\)', trader)[1])
    tables.sources[coin].append(row('Monsters', 'Act 2', note='from Sunscorched elites'))
    tables.sources[coin].append(row('Bounty Board', where, name='Three Bounties'))
    for item, amount, cost in zip(array(trader, 'Items'), array(trader, 'Amounts'), array(trader, 'Costs')):
        # Her converters are 12114 on, one for each element, and item 0 is any one of .Goods.
        for given in range(item, item + 4) if item == 12114 else [item] if item else array(trader, 'Goods'):
            tables.trade('Trademistress Ayla', where, [[coin, cost]], given, amount=amount)


def winkle(tables, names):
    """What Winkle takes Illusion Stones for (tale.txt)."""
    text = (CUSTOM / 'tale.txt').read_text(encoding='utf-8')
    where = place_name(names, 'a6_sea')
    stone = int(re.search(r'\$@TaleStone = (\d+);', text)[1])
    for piece in array(text, 'Piece'):
        tables.trade('Winkle', where, [[stone, int(re.search(r'\.Price = (\d+);', text)[1])]], piece)
        tables.sources[piece].append(row('Winkle', where, marks=int(re.search(r'\.Marks = (\d+);', text)[1])))
    again = re.search(r'setarray \.@price, (\d+), (\d+), (\d+);', text)
    tables.uses[stone].append(row('Winkle', where, amount=int(again[1]), note=f'then {again[2]}, then {again[3]}',
                                  name="telling a piece of Morrigane's again, for a bonus of your choice"))


def crypt(tables, names):
    """The canopic jars (embalmers_crypt.txt): their drops, and Brother Halim's swaps for them."""
    text = (ROOT / 'npc/custom/embalmers_crypt.txt').read_text(encoding='utf-8')
    where = place_name(names, 'a2_crypt')
    jars = array(text, '$@CryptJar')
    chance = re.search(r'\.@mob == 31075 .*rand\(100\) < (\d+)\)', text)[1]
    for jar in jars:
        tables.sources[jar] += [row('Monsters', where, note=f'{chance}% from a Bound Servant, any of the four'),
                                row('Monsters', where, note='from an Embalmed elite, any of the four')]
        for paid in array(text, 'Pay'):
            if paid != jar:
                tables.trade('Brother Halim', where, [[paid, 2 if paid in jars else 1]], jar)


def stars(tables):
    """Map Stars' keys: the chests they open, the Star Atlas's trade of three for one of the next tier, the
    monsters that drop them (F_StarKeys), and the Star Atlas's work on Waystones with shards and catalysts."""
    text = (CUSTOM / 'stars.txt').read_text(encoding='utf-8')
    keys, levels, odds = (array(text, name)[1:] for name in ('$@StarKey', '$@StarKeyLevel', '$@StarKeyChance'))
    elite = int(re.search(r'\$@StarEliteKey = (\d+);', text)[1])
    atlas = 'Star Atlas, Market Square'
    for tier, (key, level, chance) in enumerate(zip(keys, levels, odds)):
        tables.uses[key].append(row('Treasure Chest', 'Maps with Map Stars', name="opening a chest that takes it",
                                    amount=1))
        whom = 'any monster' if level <= 1 else f'monsters level {level} and up'
        tables.sources[key].append(row('Monsters', 'Any map', note=f'{chance / 1000:g}% from {whom}'))
        if tier:
            tables.trade('Star Atlas', atlas, [[keys[tier - 1], 3]], key)
            # An elite's key is a tier above its map's chests, or above its level's tier off Map Star maps.
            tables.sources[key].append(row('Monsters', 'Any map', note=f"{elite}% from an elite, which drops a key one "
                                           "tier above its map's chests (off Map Star maps, above the best key its "
                                           "level can drop), Gold at most"))
    tables.sources[keys[-1]].append(row('Monsters', 'Any map', note='always from an MVP'))

    work = section((CUSTOM / 'waystones.txt').read_text(encoding='utf-8'), 'S_Work')
    # Each shard's amount, or how many it takes for each of the Waystone's tiers (`2 * .@tier`).
    amounts = re.search(r'setarray \.@cost, (.*?);', work)[1].split(', ')
    for shard, does, amount in zip(array(work, '@shard'), array(work, '@does$'), amounts):
        per_tier = re.fullmatch(r'(\d+) \* \.@tier', amount)
        tables.uses[shard].append(row('Star Atlas', atlas, name=f'working a Waystone to {does}',
                                      amount=None if per_tier else int(amount),
                                      note=per_tier and f"{per_tier[1]} for each of the Waystone's tiers"))
    for item in sum(catalysts(), []):
        tables.uses[item].append(row('Star Atlas', atlas, name="working a Waystone to bring in monsters of the "
                                     "catalyst's race or element", amount=1))


def magnifier(tables):
    """@magnify and the camp Kafras identify everything with Magnifiers (F_Magnify in commands.txt)."""
    magnify = bodies('commands.txt')['F_Magnify']
    item = int(re.search(r'countitem\((\d+)\)', magnify)[1])
    tables.uses[item].append(row('Identifying', '@magnify, or a Kafra in every camp', name='loot gear', amount=1))


def shops(tables, names, buy):
    """Each NPC shop's items, at its price or the item's own (-1), with every map a copy of the shop stands on. A
    shop with no place opens from the NPC of the same name before the #. A shop a script fills for each player
    (npcshopattach, like the Armory's) is left to that script's reader."""
    lines, maps, placed, filled = [], defaultdict(list), {}, set()
    for script in loaded_scripts():
        text = (ROOT / script).read_text(encoding='utf-8')
        filled.update(re.findall(r'npcshopattach "([^"]+)"', text))
        for place, kind, copied, name, rest in re.findall(
                r'^(\S+)\t(shop|script|duplicate\(([^)]*)\))\t([^\t]+)\t([^\n]*)', text, re.M):
            map_name = place.split(',')[0]
            if kind == 'shop':
                lines.append((name, rest))
            if map_name != '-':
                maps[copied or name].append(map_name)
                placed.setdefault(name.split('#')[0], map_name)
    for name, rest in (line for line in lines if line[0] not in filled):
        where = places(names, maps[name] or [placed[name.split('#')[0]]])
        for item, price in re.findall(r',(\d+):(-?\d+)', rest):
            zeny = int(price) if int(price) >= 0 else buy.get(int(item))
            tables.sources[int(item)].append(row('Shop', where, name=name.split('#')[0], zeny=zeny))


def loot(tables):
    body = bodies('loot.txt')['Loot']

    def chance(per_10000):
        return f'{per_10000 / 100:g}%'

    def levels(low, high):
        if high >= 999:
            return 'any monster' if low <= 1 else f'monsters level {low} and up'
        return f'monsters level {low} to {high}'

    for item, low, high, odds in zip(array(body, 'Supplies'), array(body, 'SupplyMinLevel'),
                                     array(body, 'SupplyMaxLevel'), array(body, 'SupplyChance')):
        tables.sources[item].append(row('Monsters', 'Any map', note=f'{chance(odds)} from {levels(low, high)}'))
    def scalar(name):
        return int(re.search(r'\.%s = (\d+);' % name, body)[1])

    rates, seal_rates = array(body, 'MaterialRate'), array(body, 'SealRate')
    from_levels = array(body, 'MaterialLevel')
    for band, stone in enumerate(array(body, 'BandStones')):
        if stone:
            high = from_levels[band + 1] - 1 if band + 1 < len(from_levels) else 999
            odds = chance(scalar('BandStoneChance') * rates[band] // 100)
            tables.sources[stone].append(row('Monsters', 'Any map', note=f'{odds} from {levels(from_levels[band], high)}; far '
                                             'more from mini-bosses and MVPs'))
    for i, (stone, odds) in enumerate(zip(array(body, 'RefineStones'), array(body, 'RefineStoneChance'))):
        after = '; from any monster once you have beaten the Valkyrie Queen' if i else ''
        tables.sources[stone].append(row('Monsters', 'Any map', note=f'{chance(odds * min(rates[i:]) // 100)} to '
                                         f'{chance(odds * max(rates) // 100)} from {levels(from_levels[i], 999)}, '
                                         f"depending on the monster's level{after}"))
    odds = scalar('SealChance')
    low, high = chance(odds * min(seal_rates) // 100), chance(odds * max(seal_rates) // 100)
    tables.sources[scalar('SealItem')].append(row('Monsters', 'Any map', note=f'{low} to {high} from any monster, '
                                                  'depending on its level; far more from elites and bosses'))
    shown = [name for *_, name in waystones.CATALYSTS]
    for name, item in zip(shown, sum(catalysts(), [])):
        tables.sources[item].append(row('Monsters', 'Any map', note=f'{chance(scalar("CatalystChance"))} from any '
                                        f'{name} monster, far more from bosses'))
    for item in skill_catalysts():
        tables.sources[item].append(row('Monsters', 'Any map', note='from elites, mini-bosses and MVPs only'))
    treasure_levels = array(body, 'TreasureLevel')
    for kind, odds in zip(('Treasures', 'GrandTreasures'), array(body, 'TreasureChance'), strict=True):
        for item, low, after in zip(array(body, kind), treasure_levels, [*treasure_levels[1:], 1000], strict=True):
            tables.sources[item].append(row('Monsters', 'Any map', note=f'{odds / 10000:g}% from {levels(low, after - 1)}'))
    exclusive = {int(n) for n in re.findall(r'\.Exclusive\[(\d+)\] = [12];', body)}
    items, _ = hunt.item_table()
    elite, boss, mvp = (chance(odds // 100) for odds in array(body, 'ShadowChance'))
    for kind in ('Unique', 'SetItem'):
        for item, low in zip(array(body, kind + 's'), array(body, kind + 'MinLevel')):
            if item in exclusive:
                continue
            note = f'a rare drop from {levels(low, 999)}'
            if kind == 'SetItem' and items[item].get('Type') == 'ShadowGear':
                note = (f'{elite} from elites, {boss} from mini-bosses and {mvp} from MVPs among {levels(low, 999)}; '
                        'never from other monsters')
            tables.sources[item].append(row('Monsters', 'Any map', note=note))


def branches(tables):
    body = bodies('branches.txt')['Branches']
    for item, chance, kind in zip(array(body, '$@BranchItem'), array(body, '$@BranchChance'),
                                  ('ordinary monster', 'elite', 'MVP'), strict=True):
        tables.sources[item].append(row('Monsters', 'Any map', note=f'{chance / 100:g}% from any {kind}, outside '
                                        'instances and events'))


def trades(tables, names):
    """Each crafting trade's rich spots, materials crate (trades.txt) and the Memory Instances whose clears pay it, and the
    trades for the portal's crate card."""
    body = bodies('trades.txt')['Trades']
    shown = array(body, '$@TradeName$')
    spots = list(zip(*(array(body, name) for name in ('$@RichMap$', '$@RichTrade', '$@RichChance'))))
    memories = bodies('memory_instances.txt')['MemoryInstances']
    clears = list(zip(array(memories, '$@MemLabel$'), array(memories, '$@MemTrade'), strict=True))
    for trade, trade_name in enumerate(shown[1:], start=1):
        items, odds = (array(body, f'$@{name}_{trade}') for name in ('TradeItem', 'TradeOdds'))
        for item, weight in zip(items, odds, strict=True):
            for map_name, _, chance in (spot for spot in spots if spot[1] == trade):
                tables.sources[item].append(row('Monsters', place_name(names, map_name),
                                                note=f'{chance * weight / sum(odds):.2g}% from any monster there'))
            tables.sources[item].append(row('Materials crate', 'Act instances, Ventures and Waystone runs',
                                            note=f'in the crate for {trade_name.lower()}'))
            for instance in (label for label, paid in clears if paid == trade):
                tables.sources[item].append(row(instance, 'Every clear',
                                                note=f'may be among the materials for {trade_name.lower()}'))
    return [{'name': name, 'for': uses} for name, uses in zip(shown[1:], array(body, '$@TradeFor$')[1:], strict=True)]


def garden(tables):
    """What the garden's plants grow (deploy/garden/plants.yml). Only Fennel's own are named: the others are for players to
    find."""
    for plant in json.loads((SRC / 'garden.json').read_text(encoding='utf-8'))['plants']:
        what = plant['name'] if plant['from'] == 'Fennel' else 'harvest of a wild plant' if 'clue' in plant else \
            'harvest of a cross'
        for item, amount in plant['harvest']:
            tables.sources[item].append(row('Gathering Garden', 'Fennel, Market Square',
                                            note=f'about {amount:g} from a perfect {what} at level 200; opens with The '
                                                 'Under-Gardener'))


def gathering_hats(tables):
    """What Fennel wants for each trade's gathering hat (gathering.txt), and where its deposits' card comes from. The
    herbs' own pages leave it out: nothing announces the hats."""
    body = bodies('gathering.txt')['Gathering']
    for trade, (hat, level) in enumerate(zip(array(body, '$@GatherHat')[1:], array(body, '$@GatherLevel')[1:]), start=1):
        cost = array(body, f'$@GatherCost_{trade}')
        tables.sources[hat].append(row('Fennel', 'Market Square', cost=list(zip(cost[::2], cost[1::2])),
                                       note=f'for an Alchemist with a garden, from level {level}'))
        card, spot = array(body, '$@GatherCard')[trade], array(body, '$@GatherSpot$')[trade]
        tables.sources[card].append(row(spot, 'Rich spots', note='from a motherlode, with a gathering hat on'))


def cash_shop(tables):
    _, ids = hunt.item_table()
    shop = yaml.safe_load((ROOT / 'db/import/item_cash.yml').read_text(encoding='utf-8'))
    for tab in shop.get('Body') or []:
        for entry in tab['Items']:
            tables.sources[ids[entry['Item']]].append(row('Cash Shop', 'Anywhere', marks=entry['Price']))


def render():
    def load(name):
        return json.loads((SRC / name).read_text(encoding='utf-8'))

    database = load('database.json')
    names, buy = database['mapNames'], {item['id']: item['buy'] for item in database['items'] if 'buy' in item}
    quest_list = [quest for act in load('acts.json')['acts'] for quest in act['quests']]
    quest_list += [quest for event in load('events.json')['events'] for quest in event['quests']]
    ventures = {venture['id']: venture['name'] for venture in load('adventures.json')['ventures']}

    tables = Tables()
    quests(tables, quest_list)
    hatter(tables, ventures)
    christmas(tables)
    relics(tables, load('relics.json'))
    artisan(tables)
    armory(tables)
    meals(tables)
    album(tables)
    crafters(tables, names)
    hand_ins(tables, names)
    gravestones(tables)
    players_own(tables)
    woods_hermit(tables, names)
    soulfall_ferryman(tables, names)
    ayla(tables, names)
    winkle(tables, names)
    crypt(tables, names)
    stars(tables)
    magnifier(tables)
    shops(tables, names, buy)
    loot(tables)
    branches(tables)
    crates = trades(tables, names)
    garden(tables)
    gathering_hats(tables)
    cash_shop(tables)
    data = {'uses': {str(k): v for k, v in sorted(tables.uses.items())},
            'sources': {str(k): v for k, v in sorted(tables.sources.items())}, 'trades': crates}
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'


def main():
    OUT.write_text(render(), encoding='utf-8')
    print(f'Wrote {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
