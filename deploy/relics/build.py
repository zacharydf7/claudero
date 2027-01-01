"""Writes portal/src/relics.json for the portal's relic exchange and the pace simulation (#193): for each Memory
Instance, its relics, what its guide trades them for, and how many of each a clear brings a player alone. It reads:
- npc/custom/relics.txt: the relics, their Shard Dust, the rewards and their prices;
- npc/custom/temporal_boots.txt: Old Glast Heim's upgrades for the Temporal Boots and their prices;
- npc/custom/memory_instances.txt: what a clear and the boss's chest pay, and the camp that opens each instance;
- npc/custom/instances.txt, npc/custom/act6.txt and deploy/maps.py: that camp's guide and name;
- npc/custom/hatter.txt: the Nurse Cap's price, so the page can show every use of a relic;
- db/re/mob_db.yml, db/import/mob_db.yml and conf/import/battle_conf.txt: what the bosses drop, at the server's rates.

Rerun it after changing any of those, from anywhere, and then portal/src/calc/paceReport.ts:
python deploy/relics/build.py
"""
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location('hunt_build', ROOT / 'deploy/hunt/build.py')
hunt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hunt)
OUT = ROOT / 'portal/src/relics.json'
# Each instance's bosses that drop relics once a run: the last one, with Bangungot, whose Pillar of Spirit ends his, and
# Old Glast Heim's Corrupted Soul. The Culvert's last boss is either of its two Coelacanths, at random ($@MemBossAlt),
# and only Celine Kimi of the toy factory's pair leaves loot.
BOSSES = ((1984,), (1956,), (1929,), (2022,), (2317, 2327), (2475, 2476), (2319,), (2189, 2190), (2996,),
          (3029,), (3473,), (3097,), (20668,), (21317,), (31811,), (31854,), (31907,), (31908,),
          (20785,), (31947,), (31955,), (30955,), (30965,))
# The relics the official scripts hand every player on the way: an Ashes of Darkness at the tower's 25th, 50th, 75th and
# 99th floors, Varmundt's and Hugin's pay in Old Glast Heim with the seven cracks of its treasure room, Vrid's token
# on the Isle of Bios, and the Sky Fortress's Key Keepers: one always, and eight that each come a fifth of the time.
# And what our own Bagot Laboratory pays for its stars, on average.
HANDED = ({}, {6000: 4}, {}, {}, {}, {6607: 2, 6608: 9}, {}, {}, {}, {6684: 1}, {6960: 2.6}, {}, {}, {}, {}, {}, {}, {}, {},
          {}, {}, {}, {60868: 1})
# The Hatter's hats made from relics: the instance whose relics they take and the act whose camp sells them.
HATS = {2277: (4, '1')}


def array(text, name):
    """A setarray's values, as numbers or strings."""
    values = re.search(r'setarray %s,\s([^;]*);' % re.escape(name), re.sub(r'//[^\n]*', '', text))[1]
    return [word if word else int(number) for word, number in re.findall(r'"([^"]*)"|(-?\d+)', values)]


def price(text):
    """"relic,amount,..." as pairs."""
    numbers = [int(n) for n in text.split(',')]
    return list(zip(numbers[::2], numbers[1::2]))


def drops(bosses, mobs, items, ids, settings):
    """How many of each item a run's bosses drop on average, by item ID."""
    found = {}
    for mob in mobs:
        if mob['Id'] in bosses:
            for drop in mob.get('Drops', []):
                item = ids[drop['Item']]
                rate = hunt.drop_rate(drop['Rate'], items[item], mob, False, settings)
                found[item] = found.get(item, 0) + rate / 10000
    return found


def boots(text):
    """The Temporal Boots' ladder. Crystals and spells are the relics F_BootsRung takes for the first two rungs and the
    last two."""
    crystal, spell = map(int, re.search(r'@bootsrelic = \.@rung < 3 \? (\d+) : (\d+);', text).groups())
    one = {name: int(re.search(r'\.%s = (\d+);' % name, text)[1]) for name in
           ('Plain', 'FormPrice', 'SwapPrice', 'SlotPrice', 'FinalPrice')}
    return {
        'base': one['Plain'], 'forms': array(text, '.Forms'), 'slotted': array(text, '.Slotted'),
        'stats': array(text, '.Stat$'), 'formPrice': [crystal, one['FormPrice']],
        'swapPrice': [crystal, one['SwapPrice']], 'slotPrice': [crystal, one['SlotPrice']],
        'kinds': array(text, '.Kind$'), 'enchants': array(text, '.Enchants'),
        'enchantPrices': [[spell, n] for n in array(text, '.EnchantPrice')],
        'finals': array(text, '.Finals'), 'finalPrice': [spell, one['FinalPrice']],
    }


def render():
    relics, instances, hatter, guides, ladder, unmade = (
        (ROOT / 'npc/custom' / name).read_text(encoding='utf-8') for name in
        ('relics.txt', 'memory_instances.txt', 'hatter.txt', 'instances.txt', 'temporal_boots.txt', 'act6.txt'))
    boots_of = int(re.search(r'\.BootsOf = (\d+);', relics)[1])
    guide = dict(re.findall(r'"F_(?:GuideMenu|MemInst)", (\d), "([^"]+)"', guides + unmade))
    camp = dict(re.findall(r'"a(\d)_camp", "\w+", "([^"]+)"', (ROOT / 'deploy/maps.py').read_text(encoding='utf-8')))
    table = {name: array(instances, f'$@Mem{name}') for name in ('Label$', 'Act', 'Boss', 'BossAlt', 'BossLv', 'Relic',
                                                                 'RelicN', 'ChestN')}
    items, ids = hunt.item_table()
    mobs, settings = hunt.bestiary.monsters().values(), hunt.battle_settings()
    hats = {hat: {'id': hat, 'price': price(mats), 'zeny': zeny} for hat, mats, zeny in
            zip(array(hatter, '.Hats'), array(hatter, '.Mats$'), array(hatter, '.Zeny'))}
    data = []
    for index, name in enumerate(table['Label$']):
        act = str(table['Act'][index])
        paid, pays = table['Relic'][index], table['RelicN'][index]
        brings = drops(BOSSES[index], mobs, items, ids, settings)
        if table['BossAlt'][index]:
            brings = {item: amount / len(BOSSES[index]) for item, amount in brings.items()}
        for item, amount in [(paid, pays), *HANDED[index].items()]:
            brings[item] = brings.get(item, 0) + amount
        data.append({
            'instance': name, 'guide': f'{guide[act]} in {camp[act]}', 'boss': table['Boss'][index],
            'bossLevel': table['BossLv'][index], 'run': f'Mem{index}', 'pays': [paid, pays],
            'chest': table['ChestN'][index],
            'relics': [{'id': item, 'dust': dust, 'perClear': round(brings[item], 2)}
                       for item, of, dust in zip(array(relics, '.Relics'), array(relics, '.RelicOf'),
                                                 array(relics, '.Dust')) if of == index],
            'rewards': [{'id': item, 'price': price(cost), **({'base': base} if base else {})}
                        for item, of, cost, base in zip(array(relics, '.Rewards'), array(relics, '.RewardOf'),
                                                        array(relics, '.Price$'), array(relics, '.Base'))
                        if of == index],
            'hats': [{**hats[hat], 'camp': camp[sold]} for hat, (of, sold) in HATS.items() if of == index],
            **({'boots': boots(ladder)} if index == boots_of else {}),
        })
    return data


def main():
    data = render()
    OUT.write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8')
    print(f'Wrote {OUT.relative_to(ROOT)}: {len(data)} instances, {sum(len(i["rewards"]) for i in data)} rewards')


if __name__ == '__main__':
    main()
