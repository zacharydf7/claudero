"""Writes portal/src/bonuses.json for the portal's Bonuses page (#122, portal/src/bonuses.ts): the texts the account's
lasting bonuses are described with, read from the scripts that grant them.
It reads:
- npc/custom/legacy.txt: the cycle's bonus at each level's last digit, the stats levels 2 and 8 raise in turn, and the
  milestones at every tenth level;
- npc/custom/mastery.txt: each class line's name, the Keeper's order, the bonus a rank gives and how much, and the
  perk of the third rank;
- npc/custom/honors_data.txt: each Honor's name, bonus and how to earn it;
- npc/custom/collections.txt and loot.txt: how many uniques and set items the Collector logs, and in how many sets;
- npc/custom/boons.txt and db/import/quest_db.yml: the quests whose reward is a lasting bonus or stat points, with
  their titles;
- npc/custom/training.txt: each first class's job bonus stats and the bonus in its flavor, for full training;
- npc/custom/armory.txt: the Marksman XP and title of each rank.

Rerun it after changing any of those tables, from anywhere: python deploy/bonuses/build.py
"""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CUSTOM = ROOT / 'npc/custom'
OUT = ROOT / 'portal/src/bonuses.json'


def texts(script, name):
    """A setarray of strings, from its first index."""
    return re.findall(r'"([^"]*)"', re.search(r'setarray %s,(.*?);\n' % re.escape(name), script, re.S)[1])


def numbers(script, name):
    return [int(n) for n in re.search(r'setarray %s,([\d,\s]+);' % re.escape(name), script)[1].split(',')]


def honors(script):
    """Each Honor's name, bonus and how to earn it, by ID from 1 (setarray $@Honor...$[<id>], ...)."""
    def column(name):
        return {int(i): text for i, text in re.findall(r'setarray \$@%s\$\[(\d+)\], "([^"]*)";' % name, script)}
    names, bonus, how = column('HonorName'), column('HonorText'), column('HonorHow')
    return [{'id': i, 'name': names[i], 'bonus': bonus[i], 'how': how[i]} for i in sorted(names) if names[i]]


# The bonuses boons.txt's OnPCStatCalcEvent gives for a finished quest, by bonus type.
BOON_TEXT = {'bMaxHPrate': 'Max HP +{}%', 'bMaxSPrate': 'Max SP +{}%', 'bAllStats': 'All stats +{}'}


def boons(script, quests):
    """Each quest whose reward lasts, in the script's order: its ID, title and reward, first the bonuses of
    OnPCStatCalcEvent, then F_QuestPoints' stat points."""
    titles = {quest['Id']: quest['Title'] for quest in yaml.safe_load(quests)['Body']}
    calc = re.findall(r'checkquest\((\d+)\) == 2\)\s+bonus (\w+), (\d+);', script.split('OnPCStatCalcEvent:')[1])
    points = re.findall(r'(\d+) \* \(checkquest\((\d+)\) == 2\)',
                        re.search(r'function\tscript\tF_QuestPoints\t\{(.*?)\n\}', script, re.S)[1])
    return ([{'quest': int(q), 'title': titles[int(q)], 'reward': BOON_TEXT[kind].format(v)} for q, kind, v in calc]
            + [{'quest': int(q), 'title': titles[int(q)], 'reward': f'{n} stat points'} for n, q in points])


def training(script):
    """Each first class from Swordman (EAJ_SWORDMAN, 1): its name, job bonus stats (STR to LUK) and flavor bonus."""
    # Each row ends in a comment naming the class, the last one after the semicolon.
    rows = re.findall(r'((?:\d+, ){5}\d+)[,;]\s*// (\w+)',
                      re.search(r'setarray \$@TrainStat\[6\],.*?;[^\n]*', script, re.S)[0])
    flavor = texts(script, '$@TrainBonus$[1]')
    assert len(rows) == len(flavor), 'every first class needs its stats and a flavor bonus'
    return [{'name': name, 'stats': [int(n) for n in stats.split(', ')], 'bonus': bonus}
            for (stats, name), bonus in zip(rows, flavor)]


def render():
    legacy = (CUSTOM / 'legacy.txt').read_text(encoding='utf-8')
    mastery = (CUSTOM / 'mastery.txt').read_text(encoding='utf-8')
    collections = (CUSTOM / 'collections.txt').read_text(encoding='utf-8')
    loot = (CUSTOM / 'loot.txt').read_text(encoding='utf-8')
    armory = (CUSTOM / 'armory.txt').read_text(encoding='utf-8')
    set_first = numbers(collections, '$@CollSetFirst')
    data = {
        'legacy': {'slots': texts(legacy, '$@LegacySlot$'), 'stats': texts(legacy, '$@LegacyStat$'),
                   'milestones': texts(legacy, '$@LegacyMilestone$')},
        # The script's bonuses are sprintf formats: %d is the amount and %% a percent sign.
        'mastery': {'names': texts(mastery, '.Name$'), 'order': numbers(mastery, '.Order'),
                    'bonuses': [text.replace('%%', '%') for text in texts(mastery, '.Bonus$')],
                    'per': numbers(mastery, '.Per'), 'perks': texts(mastery, '.Perk$')},
        'honors': honors((CUSTOM / 'honors_data.txt').read_text(encoding='utf-8')),
        # The Collector's log: the uniques Loot's .Uniques lists, and the set items, which run on from the first set's.
        'collections': {'uniques': len(numbers(loot, '.Uniques')), 'setItems': set_first[-1] - set_first[0],
                        'sets': len(set_first) - 1},
        'boons': boons((CUSTOM / 'boons.txt').read_text(encoding='utf-8'),
                       (ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8')),
        'training': training((CUSTOM / 'training.txt').read_text(encoding='utf-8')),
        # From rank 1: the Marksman XP each rank needs and its title.
        'marksman': {'need': numbers(armory, '$@MarkNeed')[1:], 'titles': texts(armory, '.Title$')[1:]},
    }
    lines = data['mastery']
    assert len(lines['names']) == len(lines['bonuses']) == len(lines['per']) == len(lines['perks']), \
        'every class line needs a bonus, an amount and a perk'
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'


def main():
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print(f'Wrote {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
