"""Writes portal/src/relics.json for the portal's relic exchange and the pace simulation (#193): the relics, what the
guide trades them for, and how many of each a clear brings a player alone. It reads:
- npc/custom/relics.txt: the relics, their Shard Dust, the rewards and their prices;
- npc/custom/memory_instances.txt: what a clear and the boss's chest pay;
- npc/custom/hatter.txt: the Nurse Cap's price, so the page can show every use of a relic;
- db/re/mob_db.yml and conf/import/battle_conf.txt: what the boss and his pillar drop, at the server's rates.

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
INSTANCE = 'Bangungot Hospital 2F'
BOSSES = (2317, 2327)  # Bangungot, who drops only once a run, and his Pillar of Spirit
HAT = 2277


def array(text, name):
    """A setarray's values, as numbers or strings."""
    values = re.search(r'setarray %s,\s([^;]*);' % re.escape(name), re.sub(r'//[^\n]*', '', text))[1]
    return [word if word else int(number) for word, number in re.findall(r'"([^"]*)"|(-?\d+)', values)]


def price(text):
    """"relic,amount,..." as pairs."""
    numbers = [int(n) for n in text.split(',')]
    return list(zip(numbers[::2], numbers[1::2]))


def drops(items, ids):
    """How many of each item a run's bosses drop on average, by item ID, for a player near their level."""
    settings = hunt.battle_settings()
    found = {}
    for mob in hunt.load('db/re/mob_db.yml'):
        if mob['Id'] in BOSSES:
            for drop in mob['Drops']:
                item = ids[drop['Item']]
                rate = hunt.drop_rate(drop['Rate'], items[item], mob, False, settings)
                found[item] = found.get(item, 0) + rate / 10000
    return found


def render():
    relics = (ROOT / 'npc/custom/relics.txt').read_text(encoding='utf-8')
    instances = (ROOT / 'npc/custom/memory_instances.txt').read_text(encoding='utf-8')
    hatter = (ROOT / 'npc/custom/hatter.txt').read_text(encoding='utf-8')
    index = array(instances, '$@MemName$').index(INSTANCE)
    paid = array(instances, '$@MemRelic')[index]
    pays = array(instances, '$@MemRelicN')[index]
    dropped = drops(*hunt.item_table())
    hat = array(hatter, '.Hats').index(HAT)
    return {
        'instance': array(instances, '$@MemLabel$')[index], 'bossLevel': array(instances, '$@MemBossLv')[index],
        'run': f'Mem{index}', 'pays': [paid, pays], 'chest': array(instances, '$@MemChestN')[index],
        'relics': [{'id': item, 'dust': dust,
                    'perClear': round(dropped[item] + (pays if item == paid else 0), 2)}
                   for item, dust in zip(array(relics, '.Relics'), array(relics, '.Dust'))],
        'rewards': [{'id': item, 'price': price(cost), **({'base': base} if base else {})}
                    for item, cost, base in zip(array(relics, '.Rewards'), array(relics, '.Price$'),
                                                array(relics, '.Base'))],
        'hat': {'id': HAT, 'price': price(array(hatter, '.Mats$')[hat]), 'zeny': array(hatter, '.Zeny')[hat]},
    }


def main():
    data = render()
    OUT.write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8')
    print(f'Wrote {OUT.relative_to(ROOT)}: {len(data["relics"])} relics, {len(data["rewards"])} rewards')


if __name__ == '__main__':
    main()
