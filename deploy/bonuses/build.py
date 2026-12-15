"""Writes portal/src/bonuses.json for the portal's Bonuses page (#122, portal/src/bonuses.ts): the texts the account's
lasting bonuses are described with, read from the scripts that grant them.
It reads:
- npc/custom/legacy.txt: the cycle's bonus at each level's last digit, the stats levels 2 and 8 raise in turn, and the
  milestones at every tenth level;
- npc/custom/mastery.txt: each class line's name, the Keeper's order, the bonus a rank gives and how much, and the
  perk of the third rank;
- npc/custom/honors_data.txt: each Honor's name, bonus and how to earn it.

Rerun it after changing any of those tables, from anywhere: python deploy/bonuses/build.py
"""
import json
import re
from pathlib import Path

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


def render():
    legacy = (CUSTOM / 'legacy.txt').read_text(encoding='utf-8')
    mastery = (CUSTOM / 'mastery.txt').read_text(encoding='utf-8')
    data = {
        'legacy': {'slots': texts(legacy, '$@LegacySlot$'), 'stats': texts(legacy, '$@LegacyStat$'),
                   'milestones': texts(legacy, '$@LegacyMilestone$')},
        # The script's bonuses are sprintf formats: %d is the amount and %% a percent sign.
        'mastery': {'names': texts(mastery, '.Name$'), 'order': numbers(mastery, '.Order'),
                    'bonuses': [text.replace('%%', '%') for text in texts(mastery, '.Bonus$')],
                    'per': numbers(mastery, '.Per'), 'perks': texts(mastery, '.Perk$')},
        'honors': honors((CUSTOM / 'honors_data.txt').read_text(encoding='utf-8')),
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
