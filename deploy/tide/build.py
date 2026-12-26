"""Writes npc/custom/throne_tide.txt: how far each part of the Tyrant's Throne (a3_dun03) lies from the throne, which
the tide of npc/custom/tyrants_throne.txt rises by.

python deploy/tide/build.py

A row for every four cells from south to north, and in it a digit for every four cells from west to east: 1, 2 or 3 for
the stage of the tide that floods them, by the steps to the throne (STAGES), and 0 where it never comes.
"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from stars.build import walk_steps  # noqa: E402

OUT = ROOT / 'npc/custom/throne_tide.txt'
MAP, THRONE, SIZE, BLOCK = 'a3_dun03', (99, 93), 200, 4
STAGES = 60, 110, 160


def rows():
    """The digits, south to north."""
    blocks = {}
    for (x, y), steps in walk_steps(MAP, THRONE).items():
        stage = next((number for number, far in enumerate(STAGES, 1) if steps <= far), 0)
        blocks.setdefault((x // BLOCK, y // BLOCK), Counter())[stage] += 1
    across = range(SIZE // BLOCK)
    return [''.join(str(blocks[x, y].most_common(1)[0][0]) if (x, y) in blocks else '0' for x in across) for y in across]


def render():
    lines = ',\n'.join(f'\t\t"{row}"' for row in rows())
    return ("// Written by deploy/tide/build.py. Don't edit it.\n"
            '// $@Tide$[]: the stage of the tide that floods each part of the Tyrant\'s Throne (tyrants_throne.txt).\n'
            f'-\tscript\tThroneTide\t-1,{{\nOnInit:\n\tsetarray $@Tide$,\n{lines};\n\tend;\n}}\n')


if __name__ == '__main__':
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print(f'Wrote {OUT.relative_to(ROOT)}')
