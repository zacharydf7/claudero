"""Writes portal/src/skills.json for the character page's stats and skills (#123, portal/src/skills.ts).
It reads:
- src/common/mmo.hpp: each job's class ID (enum e_job), to match the databases' job names to the game's class IDs;
- db/re/skill_tree.yml and db/import/skill_tree.yml: each job's skill trees, its own and those it inherits, with
  each skill's max level and what learning it needs (other skills' levels and a job level), a skill going to the
  job's own tree before an inherited one and to the last parent that passes it on (pc.cpp's
  SkillTreeDatabase::loadingFinished);
- db/re/skill_db.yml and db/import/skill_db.yml: each skill's name, which skills a character's spent skill
  points leave out (quest skills, and wedding skills other than the Soul Linker's spirits, as pc.cpp's
  pc_calc_skillpoint counts), and which no skill point can teach from level 0 (quest skills, which come with the
  class, and wedding and spirit skills, as pc_calc_skilltree has it);
- db/re/job_exp.yml and db/import/job_stats.yml: each job's max job level, and the EXP each base and job level takes to
  the next (each distinct table once, in expTables);
- db/re/job_stats.yml and db/import/job_stats.yml: the stats each job level adds (the job bonus);
- conf/battle/player.conf and conf/import/battle_conf.txt: the highest a stat can be raised to, for baby,
  transcendent and other classes (as pc.cpp's job database load sets it; no job in job_stats.yml sets its own
  MaxStats), and whether quest skills are learned with skill points like the others (quest_skill_learn);
- npc/custom/jobmaster.txt: the Job Master's price for a stat or skill reset, per base level (.ResetCost).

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
# The baby third classes' IDs: the six lines' and their mounted forms, then Super Baby, Star Emperor and Soul Reaper.
BABY_THIRD = {*range(4096, 4113), 4191, 4241, 4242, 4244}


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
    skill_db = body(ROOT / 'db/re/skill_db.yml', ROOT / 'db/import/skill_db.yml')
    names = {entry['Name']: (entry['Id'], entry.get('Description', entry['Name'])) for entry in skill_db}
    settings = ''.join((ROOT / path).read_text(encoding='utf-8') for path in ('conf/battle/player.conf',
                                                                             'conf/import/battle_conf.txt'))
    # The import's setting, read last, wins.
    setting = lambda key: re.findall(r'^%s:\s*(\w+)' % key, settings, re.M)[-1]
    quests_apart = setting('quest_skill_learn') not in ('yes', 'on', '1')
    flags = {entry['Id']: entry.get('Flags') or {} for entry in skill_db}
    unspent = sorted(skill for skill, flag in flags.items() if quests_apart and flag.get('IsQuest')
                     or flag.get('IsWedding') and not flag.get('IsSpirit'))
    unlearnable = sorted(skill for skill, flag in flags.items() if quests_apart and flag.get('IsQuest')
                         or flag.get('IsWedding') or flag.get('IsSpirit'))
    # Each job's own tree: each skill's max level (0 takes away an inherited one), whether the job passes it on, the
    # skill levels it needs and the job level. An entry that leaves out Exclude, Requires or JobLevel keeps the earlier
    # value, and a required level of 0 takes that requirement away.
    own = {}
    inherits = {}
    for entry in body(ROOT / 'db/re/skill_tree.yml', ROOT / 'db/import/skill_tree.yml'):
        tree = own.setdefault(entry['Job'], {})
        for skill in entry.get('Tree') or []:
            level, passed, needs, job_level = tree.get(skill['Name'], (0, True, {}, 0))
            needs = dict(needs, **{need['Name']: need['Level'] for need in skill.get('Requires') or []})
            tree[skill['Name']] = (skill['MaxLevel'], not skill['Exclude'] if 'Exclude' in skill else passed,
                                   {name: lv for name, lv in needs.items() if lv}, skill.get('JobLevel', job_level))
        inherits.setdefault(entry['Job'], {}).update(entry.get('Inherit') or {})
    cap = lambda key: int(setting(key))
    # A tree's skill as [skill, max level, [[skill it needs, level]...], job level].
    node = lambda tree, skill: [names[skill][0], tree[skill][0], [[names[need][0], level] for need, level
                                                                  in tree[skill][2].items()], tree[skill][3]]
    jobs = {}
    for job, tree in own.items():
        # A skill goes in the job's own tree if that lists it (at level 0, taking it away), else in the last parent's
        # that passes it on.
        taken = set(tree)
        trees = [[job_id(job), [node(tree, skill) for skill, (level, *_) in tree.items() if level]]]
        for parent in reversed([parent for parent, on in inherits[job].items() if on]):
            # A parent's level 0 takes the skill away from earlier parents too.
            passed_on = [skill for skill, (_, on, *_) in own[parent].items() if on]
            trees.insert(0, [job_id(parent), [node(own[parent], skill) for skill in passed_on
                                              if skill not in taken and own[parent][skill][0]]])
            taken.update(passed_on)
        # Babies first, as pc.cpp's job database load checks them. The transcendent classes are 4001 to 4022, and the
        # third classes, 4054 on, share their cap with the extended, Doram and fourth classes after them.
        if job.startswith(('Baby', 'Super_Baby')):
            stat_cap = cap('max_baby_third_parameter' if job_id(job) in BABY_THIRD else 'max_baby_parameter')
        else:
            stat_cap = cap('max_third_parameter' if job_id(job) >= 4054 else
                           'max_trans_parameter' if 4001 <= job_id(job) <= 4022 else 'max_parameter')
        jobs[job_id(job)] = {'trees': [t for t in trees if t[1]], 'bonus': [], 'statCap': stat_cap,
                             'maxJobLevel': 0}
    tables = []

    def table(steps, old):
        """The index in tables of the EXP each level takes to the next, from level 1, adding it if it's new. The steps
        change single levels of the job's old table, if it has one."""
        levels = dict(enumerate(tables[old], 1)) if old is not None else {}
        levels |= {step['Level']: step['Exp'] for step in steps}
        exp = [levels[level] for level in sorted(levels)]
        if exp not in tables:
            tables.append(exp)
        return tables.index(exp)
    for entry in body(ROOT / 'db/re/job_exp.yml', ROOT / 'db/import/job_stats.yml'):
        for job, on in entry['Jobs'].items():
            if not on or job_id(job) not in jobs:
                continue
            if 'MaxJobLevel' in entry:
                jobs[job_id(job)]['maxJobLevel'] = entry['MaxJobLevel']
            for field, key in (('BaseExp', 'baseExp'), ('JobExp', 'jobExp')):
                if field in entry:
                    jobs[job_id(job)][key] = table(entry[field], jobs[job_id(job)].get(key))
    for entry in body(ROOT / 'db/re/job_stats.yml', ROOT / 'db/import/job_stats.yml'):
        if 'BonusStats' not in entry:
            continue
        bonus = [[step['Level'], STATS.index(stat)] for step in entry['BonusStats'] for stat in STATS
                 for _ in range(step.get(stat, 0))]
        for job, on in entry['Jobs'].items():
            if on:
                jobs[job_id(job)]['bonus'] = bonus
    # An import entry leaves behind the tables it changed.
    used = sorted({job[key] for job in jobs.values() for key in ('baseExp', 'jobExp') if key in job})
    for job in jobs.values():
        job.update({key: used.index(job[key]) for key in ('baseExp', 'jobExp') if key in job})
    data = {
        'skills': dict(sorted(names.values())),
        'unspent': unspent,
        'unlearnable': unlearnable,
        'resetCost': int(re.search(r'^\s*\.ResetCost = (\d+);', (ROOT / 'npc/custom/jobmaster.txt')
                                   .read_text(encoding='utf-8'), re.M)[1]),
        'traitCap': cap('max_trait_parameter'),
        'jobs': jobs,
        'expTables': [tables[i] for i in used],
    }
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'


def main():
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print(f'Wrote {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
