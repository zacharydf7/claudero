"""Writes portal/src/atlas.json from npc/custom/atlas.txt, for the portal's Atlas tree page (portal/src/atlas.ts): the
branches, each node's name and text, what a point takes, the most points, and the Marks a node costs to give back.

Rerun it after changing the tree in atlas.txt, or the band guardians in waystones.txt, from anywhere:
python deploy/atlas/build.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'npc/custom/atlas.txt'
WAYSTONES = ROOT / 'npc/custom/waystones.txt'
OUT = ROOT / 'portal/src/atlas.json'


def texts(script, name):
    """The strings of a script's string array, with those the script joins with + put together."""
    body = re.search(r'setarray \$@%s\$(?:\[\d+\])?,(.*?);\n' % name, script, re.S).group(1)
    return re.findall(r'"([^"]*)"', re.sub(r'" \+\s*"', '', body))


def render():
    """The text of atlas.json."""
    script = SCRIPT.read_text(encoding='utf-8')

    def number(name):
        return int(re.search(r'\$@Atlas%s = (\d+);' % name, script).group(1))

    branches, names, lines = (texts(script, 'Atlas' + name) for name in ('Branch', 'Node', 'Text'))
    assert len(names) == len(lines) == 5 * len(branches), 'every branch needs five nodes'
    data = {
        'stars': number('Stars'),
        'tiers': number('Tiers'),
        'most': number('Most'),
        'drop': number('Drop'),
        'reach': number('Reach'),
        'guardians': texts(WAYSTONES.read_text(encoding='utf-8'), 'WayGuardVar'),
        'branches': branches,
        'nodes': [{'name': name, 'text': text} for name, text in zip(names, lines)],
    }
    return json.dumps(data, ensure_ascii=False, indent=1) + '\n'


def main():
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print(f'Wrote {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
