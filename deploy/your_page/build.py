"""Writes portal/src/yourPage.json from npc/custom/your_page.txt, for the portal's Your Page (portal/src/yourPage.ts):
the level it opens at, each class's two keystones, the runes, how many a page holds, how many are open from the start and
which trial's feat in the Proving Hall (proving_hall.txt) opens each of the others.

Rerun it after changing the keystones, the runes or the hall's trials, from anywhere:
python deploy/your_page/build.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'npc/custom/your_page.txt'
HALL = ROOT / 'npc/custom/proving_hall.txt'
CLASSES = ROOT / 'portal/src/jobs.ts'
OUT = ROOT / 'portal/src/yourPage.json'


def array(script, name):
    """What's in a script's setarray, without the array's name."""
    return re.search(r'setarray %s(?:\[\d+\])?,(.*?);\n' % re.escape(name), script, re.S).group(1)


def texts(script, name):
    """The strings of a string array, with those the script joins with + put together."""
    return re.findall(r'"([^"]*)"', re.sub(r'" \+\s*"', '', array(script, name)))


def number(script, name):
    return int(re.search(r'%s = (\d+);' % re.escape(name), script).group(1))


def class_names():
    """What the portal calls each class (jobs.ts), by its script constant's name."""
    names = re.findall(r'\d: "([^"]+)"', CLASSES.read_text(encoding='utf-8'))
    return {'JOB_' + name.upper().replace('È', 'E').replace(' ', '_'): name for name in names}


def render():
    """The text of yourPage.json."""
    script, hall = SCRIPT.read_text(encoding='utf-8'), HALL.read_text(encoding='utf-8')
    jobs = [job.strip() for job in array(script, '$@PageJob').split(',')]
    keys, key_texts = texts(script, '$@PageKey$'), texts(script, '$@PageKeyText$')
    runes, rune_texts = texts(script, '$@PageRune$'), texts(script, '$@PageRuneText$')
    first = number(script, '$@PageFirstRunes')
    feats = [int(n) for n in array(script, '$@PageRuneFeat').split(',')]
    assert len(keys) == len(key_texts) == 2 * len(jobs), 'every class needs two keystones'
    assert len(runes) == len(rune_texts) == first + len(feats), 'every later rune needs a feat'
    names, trials, gods, deeds = class_names(), texts(hall, '.Name$'), texts(hall, '.God$'), texts(hall, '.Feat$')
    data = {
        'level': number(script, '$@PageLevel'),
        'most': number(script, '$@PageRuneMost'),
        'classes': [names[job] for job in jobs],
        'keystones': [{'name': name, 'text': text} for name, text in zip(keys, key_texts)],
        'runes': [{'name': name, 'text': text} | ({} if i < first else {'favor': feats[i - first], 'trial': trials[
            feats[i - first]], 'god': gods[feats[i - first]], 'feat': deeds[feats[i - first]]})
                  for i, (name, text) in enumerate(zip(runes, rune_texts))],
    }
    return json.dumps(data, ensure_ascii=False, indent=1) + '\n'


def main():
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print(f'Wrote {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
