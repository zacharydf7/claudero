"""Writes portal/src/hall.json, what the site's Proving Hall tab needs from npc/custom/proving_hall.txt and
npc/custom/labyrinth.txt: each trial with its god, rule and feat, and the Favor the feat adds, as it is when it's first
picked.

Rerun it after changing any of these there, from anywhere:
python deploy/proving_hall.py
"""
import json
import re
from pathlib import Path

from world_root import strings

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'npc/custom/proving_hall.txt'
LABYRINTH = ROOT / 'npc/custom/labyrinth.txt'
OUT = ROOT / 'portal/src/hall.json'
PICK = 2  # the points a Favor starts with


def favor_text(labyrinth, favor, points=PICK):
    """What F_LabFavText says about a Favor with that many points."""
    says = re.search(r'\tcase %d: return (.*?);\n' % favor, labyrinth, re.S)[1]
    says = re.sub(r'callfunc\("F_LabTenths", (\d+) \* \.@p\)', lambda m: '"%g"' % (int(m[1]) * points / 10), says)
    says = re.sub(r'\((\d+) ([*+]) \.@p\)', lambda m: '"%d"' % (
        int(m[1]) * points if m[2] == '*' else int(m[1]) + points), says).replace('.@p', '"%d"' % points)
    return ''.join(json.loads(text) for text in re.findall(r'"(?:[^"\\]|\\.)*"', says))


def render():
    """hall.json's text."""
    script, labyrinth = (path.read_text(encoding='utf-8') for path in (SCRIPT, LABYRINTH))
    favors = strings(labyrinth, '.FavName$')
    first = int(re.search(r'\t\.Gods = (\d+);', labyrinth)[1])
    trials = [{'name': name, 'god': god, 'rule': rule, 'feat': feat,
               'favor': {'name': favors[first + i], 'text': favor_text(labyrinth, first + i)}}
              for i, (name, god, rule, feat) in enumerate(zip(
                  *(strings(script, name) for name in ('.Name$', '.God$', '.Rule$', '.Feat$')), strict=True))]
    return json.dumps({'trials': trials}, indent=1, ensure_ascii=False) + '\n'


if __name__ == '__main__':
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print('%d trials' % len(json.loads(render())['trials']))
