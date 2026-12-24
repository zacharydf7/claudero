"""Writes portal/src/paragon.json from npc/custom/paragon.txt, for the portal's Paragon page (portal/src/paragon.ts):
the board's paths, each node's text, step and most points, the keystones, the base levels Paragon levels come from, and
whether resets cost Marks.

Rerun it after changing the board or the levels in paragon.txt, from anywhere:
python deploy/paragon/build.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'npc/custom/paragon.txt'
OUT = ROOT / 'portal/src/paragon.json'


def render():
    """The text of paragon.json."""
    script = SCRIPT.read_text(encoding='utf-8')

    def number(name):
        return int(re.search(r'\$@%s = (\d+);' % name, script).group(1))

    def table(name):
        return [int(n) for n in re.search(r'setarray \$@%s,([\d,\s]+);' % name, script).group(1).split(',')]

    def texts(name):
        return re.findall(r'"([^"]*)"', re.search(r'setarray \$@%s\$,(.*?);' % name, script, re.S).group(1))

    paths, nodes, steps, most = texts('ParagonPath'), texts('ParagonNode'), table('ParagonStep'), table('ParagonMax')
    assert len(nodes) == len(steps) == len(most) == 5 * len(paths), 'every path needs five nodes'
    keys, key_texts, key_at = texts('ParagonKey'), texts('ParagonKeyText'), table('ParagonKeyAt')
    assert len(keys) == len(key_texts) == 2 * len(key_at) * len(paths), 'every path needs two keystones a threshold'
    data = {
        'cap': number('ParagonCap'),
        'from': number('ParagonFrom'),
        'every': number('ParagonEvery'),
        'fees': number('ParagonFees'),
        'paths': paths,
        # The script's %d is the bonus and %% a percent sign (sprintf in F_ParagonValue's callers).
        'nodes': [{'text': text.replace('%%', '%'), 'step': step, 'max': top}
                  for text, step, top in zip(nodes, steps, most)],
        'keyAt': key_at,
        'keyMost': number('ParagonKeyMost'),
        'keystones': [{'name': name, 'text': text} for name, text in zip(keys, key_texts)],
    }
    return json.dumps(data, ensure_ascii=False, indent=1) + '\n'


def main():
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print(f'Wrote {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
