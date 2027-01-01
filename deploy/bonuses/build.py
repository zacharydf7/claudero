"""Writes portal/src/bonuses.json for the portal's Bonuses page (#122, portal/src/bonuses.ts): the texts the account's
lasting bonuses are described with, read from the scripts that grant them.
It reads:
- npc/custom/legacy.txt: the cycle's bonus at each level's last digit, the stats levels 2 and 8 raise in turn, and the
  milestones at every tenth level;
- npc/custom/mastery.txt: each class line's name, the Keeper's order, the bonus a rank gives and how much, and the
  perk of the fourth rank;
- npc/custom/honors_data.txt: each Honor's name, bonus and how to earn it;
- npc/custom/collections.txt and loot.txt: how many uniques and set items the Collector logs, and in how many sets;
- npc/custom/boons.txt and db/import/quest_db.yml: the quests whose reward is a lasting bonus or stat points, with
  their titles;
- npc/custom/training.txt: each first class's job bonus stats and the bonus in its flavor, for full training;
- npc/custom/armory.txt: the Marksman XP and title of each rank;
- npc/custom/album.txt, album_sets.txt, album_cards.txt and album_bonuses.txt: the card album's sets with their cards
  and bonuses, the acts' bonuses, each card's element, size and MVP mark, each card's own bonus at each rank, and the
  settings of the element, size, MVP and card count bonuses.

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
        first, texts = re.search(r'setarray \$@%s\$\[(\d+)\], (.*);' % name, script).groups()
        return {int(first) + k: text for k, text in enumerate(re.findall(r'"([^"]*)"', texts))}
    names, bonus, how = column('HonorName'), column('HonorText'), column('HonorHow')
    return [{'id': i, 'name': names[i], 'bonus': bonus[i], 'how': how[i]} for i in sorted(names) if names[i]]


# The bonuses boons.txt's OnPCStatCalcEvent gives for a finished quest, by bonus type.
BOON_TEXT = {'bAddMaxWeight': 'Weight limit +{}', 'bMaxHPrate': 'Max HP +{}%', 'bMaxSPrate': 'Max SP +{}%',
             'bAllStats': 'All stats +{}'}


def boons(script, quests):
    """Each quest whose reward lasts, in the script's order: its ID, title and reward, first the bonuses of
    OnPCStatCalcEvent, then F_QuestPoints' stat points."""
    titles = {quest['Id']: quest['Title'] for quest in yaml.safe_load(quests)['Body']}
    calc = re.findall(r'checkquest\((\d+)\) == 2\)\s+bonus (\w+), (\d+);', script.split('OnPCStatCalcEvent:')[1])
    points = re.findall(r'(\d+) \* \(checkquest\((\d+)\) == 2\)',
                        re.search(r'function\tscript\tF_QuestPoints\t\{(.*?)\n\}', script, re.S)[1])
    # bAddMaxWeight counts in tenths
    return ([{'quest': int(q), 'title': titles[int(q)],
              'reward': BOON_TEXT[kind].format(int(v) // 10 if kind == 'bAddMaxWeight' else v)} for q, kind, v in calc]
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


def album_sets(script):
    """Each set an F_AlbSet call adds: its act (0 for the Christmas set), name, title, regular cards and boss cards."""
    found = []
    for act, name, title, regular, cards in re.findall(
            r'callfunc "F_AlbSet", (\d+), "([^"]*)", "([^"]*)", (\d+), \d+, \d+, ([\d,\s]+);', script):
        cards = [int(card) for card in cards.split(',')]
        found.append({'act': int(act), 'name': name, 'title': title, 'regular': cards[:int(regular)],
                      'bosses': cards[int(regular):]})
    return found


def album(base, sets_script, cards_script, bonuses_script):
    """The card album (album.txt), for the account's album bonuses (its OnPCStatCalcEvent and F_AlbRecount)."""
    sets = album_sets(base) + album_sets(sets_script)
    # The area sets' bonuses (album_sets.txt), from the second set on: when full, and with the boss cards too.
    for kind, key, suffix in (('Full', 'full', ''), ('Complete', 'complete', ' instead')):
        for i, text in re.findall(r'\$@Alb%s\$\[\.@first \+ (\d+)\] = "([^"]*)%s\.";' % (kind, suffix), sets_script):
            sets[int(i) + 1][key] = text
    acts = list(zip(texts(sets_script, '$@AlbActName$[1]'), texts(sets_script, '$@AlbActTitle$[1]'),
                    texts(sets_script, '$@AlbActText$[1]')))
    kinds = [{'div': int(div), 'less': less == '1', 'group': int(group), 'text': text, 'unit': unit}
             for div, less, group, text, unit in re.findall(
                 r'callsub S_Kind, \d+, \w+, [\w-]+, (\d+), (\d), (\d), "([^"]*)", "([^"]*)";', bonuses_script)]
    own = {}
    for card, values in re.findall(r'callsub S_Card, (\d+), ([-\d,\s]+);', bonuses_script):
        values = [int(v) for v in values.split(',')]
        own[card] = [values[i:i + 6] for i in range(0, len(values), 6)]
    def setting(name):
        return int(re.search(r'\$@%s = (\d+);' % name, base)[1])
    return {
        'sets': sets,
        'acts': [{'name': name, 'title': title, 'bonuses': re.split(r', | and ', text.rstrip('.'))}
                 for name, title, text in acts],
        # The headings after the acts, for the sets in no act.
        'groups': texts(sets_script, '$@AlbActName$[%d]' % (len(acts) + 1)),
        # Each card the album takes: its monster's element + 10 * its size, + 30 if an MVP drops it.
        'cards': {card: int(v) - 1 for card, v in re.findall(r'\$@AlbCard\[(\d+)\] = (\d+);', cards_script)},
        'kinds': kinds, 'own': own, 'elements': texts(base, '$@AlbElement$'),
        'elementBonus': setting('AlbElementBonus'), 'sizeBonus': setting('AlbSizeBonus'),
        'sizeCards': setting('AlbSizeCards'), 'mvpCards': setting('AlbMvpCards'), 'step': setting('AlbStep'),
        'cap': setting('AlbBonCap'), 'rankSpares': numbers(base, '$@AlbRankSpares'), 'trade': setting('AlbTrade'),
        'eliteOffsets': numbers(base, '$@AlbEliteOffset'),
    }


def render():
    legacy = (CUSTOM / 'legacy.txt').read_text(encoding='utf-8')
    mastery = (CUSTOM / 'mastery.txt').read_text(encoding='utf-8')
    collections = (CUSTOM / 'collections.txt').read_text(encoding='utf-8')
    loot = (CUSTOM / 'loot.txt').read_text(encoding='utf-8')
    armory = (CUSTOM / 'armory.txt').read_text(encoding='utf-8')
    set_first = numbers(collections, '$@CollSetFirst')
    data = {
        'legacy': {'slots': texts(legacy, '$@LegacySlot$'), 'stats': texts(legacy, '$@LegacyStat$'),
                   'milestones': texts(legacy, '$@LegacyMilestone$'), 'high': texts(legacy, '$@LegacyHigh$'),
                   'highMilestones': texts(legacy, '$@LegacyHighMilestone$'),
                   'classes': [{'at': at, 'xp': xp} for at, xp in zip(texts(legacy, '$@LegacyClassAt$'),
                                                                      numbers(legacy, '$@LegacyClass'))]},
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
        'album': album(*[(CUSTOM / name).read_text(encoding='utf-8') for name in
                         ('album.txt', 'album_sets.txt', 'album_cards.txt', 'album_bonuses.txt')]),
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
