"""Which classes each unique and set piece fits (#293), for deploy/uniques/build.py, and the audit's record of why.

A class fits an item when it passes two tests:
- it could make use of it. A skill unique (build.py's own_skills) needs a class that learns one of its skills, or that can
  wear another item or card, in another slot, that grants one. Anything else, from an element or a race to plain stats,
  works for every class;
- it can hold it: a weapon needs a class with the sprite for its type (HOLDERS), and gun classes, whose guns take both
  hands, can't use a shield or a card that goes in one. Nothing else has a limit.
An item never closes to a class it was already open to. CLASS_ONLY has the items that need a class's own mechanic."""
import re

# item_db's jobs a unique can be opened to. Novices stay out: a first class is 10 job levels away.
JOBS = ('SuperNovice', 'Swordman', 'Knight', 'Crusader', 'Mage', 'Wizard', 'Sage', 'Archer', 'Hunter', 'BardDancer',
        'Acolyte', 'Priest', 'Monk', 'Merchant', 'Blacksmith', 'Alchemist', 'Thief', 'Assassin', 'Rogue', 'Taekwon',
        'StarGladiator', 'SoulLinker', 'Gunslinger', 'Rebellion', 'Ninja', 'KagerouOboro', 'Summoner', 'Spirit_Handler')
GUNS = {'Gunslinger', 'Rebellion'}
_SWORD = {'Swordman', 'Knight', 'Crusader'}
_SMITH = {'Merchant', 'Blacksmith', 'Alchemist'}
_THIEF = {'Thief', 'Assassin', 'Rogue'}
_PRIEST = {'Acolyte', 'Priest', 'Monk'}
_MAGE = {'Mage', 'Wizard', 'Sage'}
_ARCHER = {'Archer', 'Hunter', 'BardDancer'}
_TAEKWON = {'Taekwon', 'StarGladiator', 'SoulLinker'}
_NINJA = {'Ninja', 'KagerouOboro'}
# Each first class with the classes it leads to, by the name an item's Jobs line gives them together.
FAMILIES = {'Swordman': _SWORD, 'Mage': _MAGE, 'Archer': _ARCHER, 'Acolyte': _PRIEST, 'Merchant': _SMITH, 'Thief': _THIEF,
            'Taekwon': _TAEKWON, 'Gunslinger': GUNS, 'Ninja': _NINJA, 'Summoner': {'Summoner', 'Spirit_Handler'}}
# The classes that hold each weapon type: those official RO gives the type to that also have the client's sprite for it.
# Official RO has Rebellions with daggers, Star Gladiators with books and Priests with knuckles too, but no sprite shows
# them. Summoners hold no type: official RO gives them only the foxtails, which are staves made for them.
HOLDERS = {
    'Dagger': {'SuperNovice', 'SoulLinker'} | _NINJA | _SWORD | _SMITH | _THIEF | _MAGE | _ARCHER,
    '1hSword': {'SuperNovice'} | _SWORD | _SMITH | _THIEF,
    '2hSword': _SWORD,
    '1hSpear': _SWORD,
    '2hSpear': _SWORD,
    '1hAxe': {'SuperNovice', 'Assassin'} | _SWORD | _SMITH,
    '2hAxe': _SWORD | _SMITH,
    'Mace': {'SuperNovice'} | _SWORD | _SMITH | _PRIEST,
    'Staff': {'SuperNovice', 'SoulLinker'} | _MAGE | _PRIEST,
    '2hStaff': {'SuperNovice', 'SoulLinker'} | _MAGE | _PRIEST,
    'Bow': {'Thief', 'Rogue'} | _ARCHER,
    'Book': {'Sage', 'Priest'},
    'Knuckle': {'Monk'},
    'Katar': {'Assassin'},
    'Musical': {'BardDancer'},
    'Whip': {'BardDancer'},
    'Huuma': _NINJA,
    **{gun: GUNS for gun in ('Revolver', 'Rifle', 'Gatling', 'Shotgun', 'Grenade')},
}


def wearers(item):
    """The JOBS an item_db entry fits."""
    jobs = item.get('Jobs') or {'All': True}
    return {job for job in JOBS if jobs.get(job, jobs.get('All'))}


def holders(item):
    """The JOBS that can hold the item, or use the card, whatever its own list says."""
    if item['Type'] == 'Weapon':
        return HOLDERS[item['SubType']]
    return set(JOBS) - (GUNS if 'Left_Hand' in item.get('Locations', {}) else set())


def slots(item):
    """Where the item goes: its equip slots, or none for a card, which goes in any of them."""
    return set() if item['Type'] == 'Card' else set(item.get('Locations', {}))


def together(a, b):
    """Whether one character can wear both items: a weapon can't join another, or a shield (or its card) a two-handed
    one."""
    worn = slots(a) | slots(b)
    if 'Both_Hand' in worn and ('Right_Hand' in worn or any('Left_Hand' in item['Locations'] for item in (a, b))):
        return False
    return not (slots(a) & slots(b) - {'Both_Accessory'})


def granted(script):
    """The skills a script lets its wearer use."""
    return set(re.findall(r'\bskill "?(\w+)"?,', script or ''))


# Items that stay with the classes they were made for, and why.
CLASS_ONLY = {
    61501: 'only an Alchemist has a homunculus',
    61502: 'only an Alchemist has a homunculus',
    **{item: "one of the Super Novice's own endgame uniques; the other classes have their own for these skills"
       for item in (61560, 61561, 61562, 61605, 61649)},
}
# Uniques made for a skill that they cast by themselves, so it works for everyone.
SELF_CAST = {61162, 61863}


def usable(job, skill, worn, needs):
    """Whether the job can use the skill with these items on, given the weapon types each skill needs (needs, for those
    that need one)."""
    if skill not in needs:
        return True
    held = {item['SubType'] for item in worn if item['Type'] == 'Weapon'} or {kind for kind in HOLDERS if job in HOLDERS[kind]}
    return bool(held & needs[skill])


def decide(items, granters, learns, own_skills, needs):
    """{item ID: {job: why it fits}} for every job each of items ({ID: item_db entry}) is opened to: ('shared',),
    ('native', skill) or ('granted', skill, the granting item's ID). granters are the item_db entries of everything
    players can get that grants a skill, learns the skills each job learns, own_skills gives the skills an item is tied
    to, and needs the weapon types of the skills that need one. An item it opens can grant its skill to its new wearers in turn, so it goes on until nothing changes."""
    fits = {item_id: wearers(item) for item_id, item in {**{g['Id']: g for g in granters}, **items}.items()}
    opened = {item_id: {} for item_id in items}

    def route(item, tied, job):
        if not tied:
            return ('shared',)
        if native := sorted(tied & learns[job]):
            return 'native', native[0]
        return next((('granted', skill, granter['Id']) for granter in granters
                     for skill in sorted(tied & granted(granter['Script']))
                     if granter['Id'] != item['Id'] and job in fits[granter['Id']] & holders(granter) and together(item, granter)
                     and usable(job, skill, (item, granter), needs)), None)

    before = -1
    while before != (before := sum(map(len, opened.values()))):
        for item_id, item in items.items():
            if item_id in CLASS_ONLY:
                continue
            tied = set() if item_id in SELF_CAST else own_skills(item)
            for job in sorted(holders(item) - fits[item_id]):
                if why := route(item, tied, job):
                    opened[item_id][job] = why
                    fits[item_id].add(job)
    return opened


def synergies(items, granters, learns, own_skills, needs):
    """[(enabler ID, item ID, skill, jobs)]: each pair of an item (of items) and one that grants a skill it strengthens,
    with the jobs that can wear both, use the skill and don't learn it themselves. items' entries have the audit's jobs
    already. A bonus to healing strengthens Heal as much as one to Heal itself."""
    found = []
    for item in items.values():
        strengthened = (own_skills(item) | ({'AL_HEAL'} if 'bHealPower,' in item.get('Script', '') else set()))
        for granter in granters:
            if granter['Id'] == item['Id'] or not together(item, granter):
                continue
            for skill in sorted(strengthened & granted(granter['Script']) - granted(item.get('Script'))):
                if jobs := [job for job in JOBS if job in wearers(item) & wearers(granter) & holders(granter)
                            and skill not in learns[job] and usable(job, skill, (item, granter), needs)]:
                    found.append((granter['Id'], item['Id'], skill, jobs))
    return found
