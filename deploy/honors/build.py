"""Writes npc/custom/honors_data.txt from the Honors in deploy/honors/spec.py: their names, text and feats, and
F_HonorBonus and F_HonorFeat, which npc/custom/honors.txt calls.

Rerun it after changing spec.py, from anywhere:
python deploy/honors/build.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Loaded under its own name, since deploy/uniques has a spec module too.
_spec = importlib.util.spec_from_file_location('honors_spec', Path(__file__).parent / 'spec.py')
spec = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(spec)
FEATS, HONORS = spec.FEATS, spec.HONORS

OUT = ROOT / 'npc/custom/honors_data.txt'


def quoted(text):
    return '"%s"' % text.replace('"', '\\"')


def render():
    """The text of honors_data.txt."""
    ids = [honor.id for honor in HONORS]
    assert ids == list(range(1, len(HONORS) + 1)), 'Honor IDs must run from 1 without gaps: retire one instead'
    bonus, feat = [], []
    for honor in HONORS:
        if honor.retired:
            continue
        condition, _how = FEATS[honor.feat]
        bonus += [f'\tcase {honor.id}:\t// {honor.name}',
                  *(f'\t\t{line.strip()};' for line in honor.script.split(';') if line.strip()), '\t\tbreak;']
        feat.append(f'\tcase {honor.id}: return {condition};')
    return '\n'.join([
        '//===== Honor data ===========================================',
        '//= Written by deploy/honors/build.py from deploy/honors/spec.py; rerun it rather than editing this.',
        '//= $@HonorName$, $@HonorText$ and $@HonorHow$ are each Honor\'s name, bonus and how to earn it, by ID',
        '//= from 1; a retired Honor\'s are empty, and it has no bonus or feat.',
        '//============================================================',
        '-\tscript\tHonor Data\t-1,{',
        'OnInit:',
        f'\tsetarray $@HonorName$[1], {", ".join(quoted("" if h.retired else h.name) for h in HONORS)};',
        f'\tsetarray $@HonorText$[1], {", ".join(quoted("" if h.retired else h.text) for h in HONORS)};',
        f'\tsetarray $@HonorHow$[1], {", ".join(quoted("" if h.retired else FEATS[h.feat][1]) for h in HONORS)};',
        '\tend;',
        '}',
        '',
        '// F_HonorBonus <honor>: gives the attached character the Honor\'s bonus (OnPCStatCalcEvent).',
        'function\tscript\tF_HonorBonus\t{',
        '\tswitch (getarg(0)) {',
        *bonus,
        '\t}',
        '\treturn;',
        '}',
        '',
        '// callfunc("F_HonorFeat", <honor>): whether the attached account has done the Honor\'s feat.',
        'function\tscript\tF_HonorFeat\t{',
        '\tswitch (getarg(0)) {',
        *feat,
        '\t}',
        '\treturn false;',
        '}',
        ''])


def main():
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print(f'{len(HONORS)} Honors')


if __name__ == '__main__':
    main()
