"""Writes portal/src/skills.json for the character page's stats and skills (#123, portal/src/skills.ts).
It reads:
- src/common/mmo.hpp: each job's class ID (enum e_job), to match the databases' job names to the game's class IDs;
- db/pre-re/skill_tree.yml and db/import/skill_tree.yml: each job's skill trees, its own and those it inherits, with
  each skill's max level, a skill going to the job's own tree before an inherited one and to the last parent that
  passes it on (pc.cpp's SkillTreeDatabase::loadingFinished);
- db/pre-re/skill_db.yml and db/import/skill_db.yml: each skill's name;
- db/pre-re/job_stats.yml and db/import/job_stats.yml: the stats each job level adds (the job bonus);
- conf/battle/player.conf and conf/import/battle_conf.txt: the highest a stat can be raised to, for baby,
  transcendent and other classes (as pc.cpp's job database load sets it; no job in job_stats.yml sets its own
  MaxStats).

Rerun it after changing any of those, from anywhere: python deploy/skills/build.py
"""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'portal/src/skills.json'
STATS = ['Str', 'Agi', 'Vit', 'Int', 'Dex', 'Luk']
# The databases' job names that differ from enum e_job's JOB_ names.
ALIASES = {'SUPERNOVICE': 'SUPER_NOVICE'}


def class_ids(mmo):
    """Each JOB_ name of enum e_job, without the prefix, with its class ID: counting on from the last given value."""
    ids, value = {}, -1
    body = re.search(r'enum e_job\s*\{(.*?)\};', mmo, re.S)[1]
    for name, given in re.findall(r'^\s*JOB_(\w+)\s*(?:=\s*(\d+))?\s*,', body, re.M):
        value = int(given) if given else value + 1
        ids[name] = value
    return ids


def body(*files):
    """The Body entries of a database file and its import file, the import's last."""
    return [entry for file in files if file.exists() for entry in (yaml.safe_load(file.read_text(encoding='utf-8'))
                                                                  or {}).get('Body') or []]


def render():
    ids = class_ids((ROOT / 'src/common/mmo.hpp').read_text(encoding='utf-8'))
    job_id = lambda name: ids[ALIASES.get(name.upper(), name.upper())]
    names = {entry['Name']: (entry['Id'], entry.get('Description', entry['Name']))
             for entry in body(ROOT / 'db/pre-re/skill_db.yml', ROOT / 'db/import/skill_db.yml')}
    # Each job's own tree: each skill's max level (0 takes away an inherited one) and whether the job passes it on. An
    # entry that leaves out Exclude keeps the earlier value.
    own = {}
    inherits = {}
    for entry in body(ROOT / 'db/pre-re/skill_tree.yml', ROOT / 'db/import/skill_tree.yml'):
        tree = own.setdefault(entry['Job'], {})
        for skill in entry.get('Tree') or []:
            passed = not skill['Exclude'] if 'Exclude' in skill else tree.get(skill['Name'], (0, True))[1]
            tree[skill['Name']] = (skill['MaxLevel'], passed)
        inherits.setdefault(entry['Job'], {}).update(entry.get('Inherit') or {})
    settings = ''.join((ROOT / path).read_text(encoding='utf-8') for path in ('conf/battle/player.conf',
                                                                             'conf/import/battle_conf.txt'))
    # The import's setting, read last, wins.
    cap = lambda key: int(re.findall(r'^%s:\s*(\d+)' % key, settings, re.M)[-1])
    jobs = {}
    for job, tree in own.items():
        # A skill goes in the job's own tree if that lists it (at level 0, taking it away), else in the last parent's
        # that passes it on.
        taken = set(tree)
        trees = [[job_id(job), [[names[skill][0], level] for skill, (level, _) in tree.items() if level]]]
        for parent in reversed([parent for parent, on in inherits[job].items() if on]):
            # A parent's level 0 takes the skill away from earlier parents too.
            passed_on = [skill for skill, (_, on) in own[parent].items() if on]
            trees.insert(0, [job_id(parent), [[names[skill][0], own[parent][skill][0]] for skill in passed_on
                                              if skill not in taken and own[parent][skill][0]]])
            taken.update(passed_on)
        # Babies first, as pc.cpp's job database load checks them; the pre-renewal transcendent classes are 4001 to
        # 4022.
        stat_cap = cap('max_baby_parameter') if job.startswith(('Baby', 'Super_Baby')) \
            else cap('max_trans_parameter') if 4001 <= job_id(job) <= 4022 else cap('max_parameter')
        jobs[job_id(job)] = {'trees': [t for t in trees if t[1]], 'bonus': [], 'statCap': stat_cap}
    for entry in body(ROOT / 'db/pre-re/job_stats.yml', ROOT / 'db/import/job_stats.yml'):
        if 'BonusStats' not in entry:
            continue
        bonus = [[step['Level'], STATS.index(stat)] for step in entry['BonusStats'] for stat in STATS
                 for _ in range(step.get(stat, 0))]
        for job, on in entry['Jobs'].items():
            if on:
                jobs[job_id(job)]['bonus'] = bonus
    data = {
        'skills': dict(sorted(names.values())),
        'jobs': jobs,
    }
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'


def main():
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print(f'Wrote {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
