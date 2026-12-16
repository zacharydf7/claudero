"""Writes npc/custom/market_data.txt: what the Market Square's stalls (npc/custom/market.txt, #153) can stock, with
each item's price. Every 3 hours the stalls draw their stock from these pools.

The pools come from the portal's database (portal/src/database.json), so they hold only what regular monsters drop:
- gear: weapons, armor and accessories that a monster other than a boss drops, leaving out costumes, uniques, set
  items, mythics and everything else crafting.json gives a fixed power, each with the kind of card it takes;
- cards: the ones only monsters other than bosses drop, so no boss or MVP card is ever for sale;
- materials: the miscellaneous items that monsters other than bosses drop on the acts' maps, leaving out the Artisan's
  shards, dust, essences, stones, seal and catalysts;
- supplies: the potions and cures in SUPPLIES, and the ammunition that has a buy price, leaving out what the Armory
  (npc/custom/armory.txt) sells only from a Marksman rank or trial on (#86).
Gear, materials and supplies cost 75% of what the camp Tool Dealer (npc/custom/starter_camp.txt), the Alchemy Supplier
(npc/custom/market.txt) or the Armory charges for them, or of the item's buy price when none sells it, at least 1
zeny; items without a buy price are left out.
A card costs by the level of the weakest monster that drops it (CARD_BASE plus CARD_PER_LEVEL a level). Items
obtainable.json hides or ties to an event are left out, and so is the Emperium, which founds guilds.

Rerun it after deploy/database/build.py or deploy/obtainable/build.py, from anywhere: python deploy/market/build.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'portal/src'
OUT = ROOT / 'npc/custom/market_data.txt'
CARD_BASE = 2000
CARD_PER_LEVEL = 1500
# The Apothecary's stock: the server's own Health and Mana Potions, and the cures. The potions Alchemists brew are left
# out, so brewing stays worth it (#140).
SUPPLIES = [60010, 60011, 60012, 60013, 60014, 60015, 506, 511, 525, 526, 522]
# Which card each gear slot takes, as market.txt's card pools number them.
CARD_KINDS = [('Right_Hand', 'Both_Hand'), ('Left_Hand',), ('Armor',), ('Garment',), ('Shoes',),
              ('Head_Top', 'Head_Mid', 'Head_Low'), ('Both_Accessory', 'Right_Accessory', 'Left_Accessory')]
ACT_MAP = re.compile(r'a[1-5]_(?!rift)')
EMPERIUM = 714
SHOPS = re.compile(r'\tshop\t(?:Tool Dealer#camp|Alchemy Supplier#mk)\t[^,]+,(.*)')
ARMORY_AMMO = re.compile(r'callsub S_Ammo, (\d+), (\d+), (-?\d+), (\d+)')


def shops(npcs, armory):
    """What the camp Tool Dealer and the Alchemy Supplier (both in <npcs>) and the Armory charge, by item (None where
    the item's buy price applies), and the ammo the Armory sells only from a Marksman rank above 1 or a trial on."""
    prices, gated = {}, set()
    for stock in SHOPS.findall(npcs):
        for entry in stock.split(','):
            item, cost = map(int, entry.split(':'))
            prices[item] = cost if cost >= 0 else None
    for item, rank, trial, cost in ARMORY_AMMO.findall(armory):
        prices[int(item)] = int(cost)
        if int(rank) > 1 or int(trial) >= 0:
            gated.add(int(item))
    return prices, gated


def price(item, prices):
    return max(1, (prices.get(item['id']) or item['buy']) * 3 // 4)


def card_kind(locations):
    """The card pool for gear worn in locations, or -1 for none (a card's own locations list every pool it fits)."""
    return next((k for k, names in enumerate(CARD_KINDS) if set(names) & set(locations)), -1)


def pools(database, obtainable, crafting, prices, gated):
    mobs = {m['id']: m for m in database['monsters']}
    hidden = set(obtainable['hidden']['items']) | {i for event in obtainable['events'].values() for i in event['items']}
    fixed = crafting['fixedPower']
    artisan = set(crafting['materials']['shards'] + crafting['materials']['essences'] + crafting['materials']['stones'])
    artisan |= {crafting['materials']['dust'], crafting['materials']['seal']} | {c[0] for c in crafting['catalysts']}

    def regular(item):
        return [mobs[m] for m, _ in item.get('drops', []) if m in mobs and mobs[m]['kind'] == 'normal']

    def only_regular(item):
        return item.get('drops') and all(m in mobs and mobs[m]['kind'] == 'normal' for m, _ in item['drops'])

    gear, cards, materials, ammo = [], [], [], []
    for item in database['items']:
        i = item['id']
        if i in hidden or i == EMPERIUM or any(low <= i <= high for low, high in fixed):
            continue
        if item['type'] in ('Weapon', 'Armor') and item.get('buy') and regular(item):
            kind = card_kind(item.get('locations', []))
            if kind >= 0 and not any(loc.startswith('Costume') for loc in item['locations']):
                gear.append((i, price(item, prices), kind, item.get('slots', 0)))
        elif item['type'] == 'Card' and only_regular(item):
            level = min(m['level'] for m in regular(item))
            kinds = {card_kind([loc]) for loc in item.get('locations', [])} - {-1}
            cards.append((i, round(CARD_BASE + CARD_PER_LEVEL * level, -2), sorted(kinds)))
        elif item['type'] == 'Etc' and item.get('buy') and i not in artisan and any(
                ACT_MAP.match(name) for m in regular(item) for name, _ in m.get('maps', [])):
            materials.append((i, price(item, prices)))
        elif item['type'] == 'Ammo' and item.get('buy') and i not in gated:
            ammo.append((i, price(item, prices)))
    by_id = {item['id']: item for item in database['items']}
    supplies = [(i, price(by_id[i], prices)) for i in SUPPLIES]
    return gear, cards, materials, supplies, ammo


def setarray(name, values):
    """A setarray statement, wrapped to fit 120 columns."""
    lines, line = [], '\tsetarray %s, ' % name
    for n, value in enumerate(values):
        text = str(value) + (', ' if n < len(values) - 1 else ';')
        if len(line.expandtabs(4)) + len(text.rstrip()) > 120:
            lines.append(line.rstrip())
            line = '\t\t'
        line += text
    return '\n'.join(lines + [line])


def render(database, obtainable, crafting, prices, gated):
    gear, cards, materials, supplies, ammo = pools(database, obtainable, crafting, prices, gated)
    body = [setarray('$@MkGear', [g[0] for g in gear]), setarray('$@MkGearPrice', [g[1] for g in gear]),
            setarray('$@MkGearKind', [g[2] for g in gear]), setarray('$@MkGearSlots', [g[3] for g in gear]),
            setarray('$@MkCard', [c[0] for c in cards]), setarray('$@MkCardPrice', [c[1] for c in cards])]
    for kind in range(len(CARD_KINDS)):
        body.append(setarray('$@MkCardFor%d' % kind, [n for n, c in enumerate(cards) if kind in c[2]]))
    for name, pool in (('Material', materials), ('Supply', supplies), ('Ammo', ammo)):
        body += [setarray('$@Mk%s' % name, [p[0] for p in pool]), setarray('$@Mk%sPrice' % name, [p[1] for p in pool])]
    return ('//===== Market Square stock =================================\n'
            '//= What the Market Square\'s stalls (market.txt) can stock, and the prices. Written by\n'
            '//= deploy/market/build.py from the portal\'s database: rerun it rather than editing this file.\n'
            '//= $@MkGearKind is the card pool ($@MkCardFor<kind>, indexes into $@MkCard) for each piece of gear.\n'
            '//============================================================\n\n'
            '-\tscript\tMarketData\t-1,{\nOnInit:\n' + '\n'.join(body) + '\n\tend;\n}\n')


def read_shops():
    npc = ROOT / 'npc/custom'
    read = lambda name: (npc / name).read_text(encoding='utf-8')  # noqa: E731
    return shops(read('starter_camp.txt') + read('market.txt'), read('armory.txt'))


def main():
    load = lambda name: json.loads((SRC / name).read_text(encoding='utf-8'))  # noqa: E731
    text = render(load('database.json'), load('obtainable.json'), load('crafting.json'), *read_shops())
    OUT.write_text(text, encoding='utf-8', newline='\n')
    print('Wrote %s' % OUT.relative_to(ROOT))


if __name__ == '__main__':
    main()
