"""Writes db/homunculus_rates.yml: how much more a homunculus's hits and skills do to monsters, by its owner's level
(#324). Monsters' HP grows far faster after level 99 than a homunculus's stats do, so this makes up the difference:

- Its own hits kill an ordinary monster of its owner's area in about 10 seconds, or sooner where the area before had
  tougher monsters. That's 5% to 10% of what a well-geared owner does.
- From level 200, one cast of an attack skill takes about a tenth of that monster's HP. Below that, casts take more than
  that by themselves.

It goes by the calculator's areas (portal/src/calc/bands.json) and their benchmark builds. deploy/test_homunculus.py
fails when an area, a monster or a homunculus changed and this wasn't run again: python deploy/homunculus.py
"""
import json
import re
from pathlib import Path
from statistics import fmean as mean

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'db/homunculus_rates.yml'
SECONDS = 10			# to kill an ordinary monster with its own hits
CASTS = 10				# to kill one with an attack skill
SKILLS_FROM = 200		# the owner's level its skills need help from
MUTATES = 99			# the level it grows as a Homunculus S from
SWINGS = 10				# a second, which every Homunculus S gets to
PASSIVES = {'batk': 4, 'matk_min': 3}		# how many skills of theirs add each, in status_calc_homunculus_
STATS = ('Str', 'Agi', 'Vit', 'Int', 'Dex', 'Luk')

HEADER = f'''# How much of its damage to monsters a homunculus does, in %, by its owner's base level
# (HomunculusRateDatabase in src/map/homunculus.cpp). Written by deploy/homunculus.py from each area's monsters: don't
# edit it.
#
# - Level     The owner's. Levels between two rows get what lies between them, and levels past the last row what it has.
#   Hits      Its own hits: they kill an ordinary monster of the area in about {SECONDS} seconds.
#   Skills    Its attack skills: from level {SKILLS_FROM}, about {CASTS} casts kill one.

Header:
  Type: HOMUNCULUS_RATE_DB
  Version: 1

Body:
'''


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def load(name):
    return yaml.load(read(name), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))['Body']


def setting(name):
    return int(re.search(rf'^{name}: (\d+)', read('conf/import/battle_conf.txt'), re.M)[1])


def growth(homunculus, stat):
    """What it gains a level on average, in tenths of a point: the server drops each roll's last digit."""
    rolls = next(row for row in homunculus['Status'] if row['Type'] == stat)
    return mean(roll // 10 * 10 for roll in range(rolls['GrowthMinimum'], rolls['GrowthMaximum'] + 1))


def base(homunculus, stat, kind=''):
    row = next(row for row in homunculus['Status'] if row['Type'] == stat)
    return mean(row[f'{kind}{end}'] for end in ('Minimum', 'Maximum')) if kind else row['Base']


def stats(classes, forms, level):
    """The mean stats of these Homunculus S forms with average growth (hom_grow and status_hom_grown)."""
    raised = [row for row in classes if 'EvolutionClass' in row]
    rate = setting('homunculus_growth_rate') / 100
    found = {}
    for stat in STATS:
        young = mean(base(row, stat) * 10 + (MUTATES - 1) * growth(row, stat) + base(row, stat, 'Evolution') * 10
                     for row in raised)
        saved = young + (level - MUTATES) * mean(growth(row, stat) for row in forms)
        born = mean(base(row, stat) * 10 for row in forms)
        found[stat] = (born + (saved - born) * rate) / 10
    return found


def passive(forms, level, bonus):
    """The mean ATK (batk) or MATK (matk_min) these forms' skills add at their highest level."""
    adds = {skill: (int(first), int(each)) for skill, first, each in re.findall(
        rf'hom_checkskill\(hd, (MH_\w+)\)\) > 0\) \{{[^}}]*?status->{bonus} \+= (\d+) \+ (\d+)\* skill_lv',
        read('src/map/status.cpp'))}
    if len(adds) != PASSIVES[bonus]:
        raise ValueError(f'{len(adds)} skills that add {bonus} in status_calc_homunculus_, not {PASSIVES[bonus]}')
    total = 0
    for skill in (skill for row in forms for skill in row['SkillTree']):
        if skill['Skill'] in adds and level >= skill.get('RequiredLevel', 0):
            first, each = adds[skill['Skill']]
            total += first + each * skill['MaxLevel']
    return total / len(forms)


def owner_attack(build, weapon):
    """The base and weapon ATK of the area's benchmark build, before refining."""
    of = build['stats']
    return of['str'] + of['dex'] / 5 + of['luk'] / 3 + build['baseLevel'] / 4 + 5 * of['pow'] + weapon


def resisted(resistance):
    return 1 - resistance / (resistance + 400) * 0.8


def hit(classes, level, owner, monster):
    """One hit of the average Homunculus S, as battle_calc_weapon_attack works it out."""
    forms = [row for row in classes if 'EvolutionClass' not in row]
    own = stats(classes, forms, level)
    attack = (mean(((own['Str'] + own['Dex']) / 5, (own['Luk'] + own['Str'] + own['Dex']) / 3)) + 2 * level + own['Str']
              + passive(forms, level, 'batk') + owner * setting('homunculus_owner_share') / 100)
    defense = monster.get('Defense', 0)
    return (attack * resisted(monster.get('Resistance', 0)) * (4000 + defense) / (4000 + 10 * defense)
            - (monster['Level'] + monster.get('Vit', 1)) / 2)


def cast(classes, level, monster):
    """One of Eira's Eraser Cutters at its highest level (SkillEraserCutter), the plainest of the attack skills."""
    eira = [row for row in classes if row['Class'] == 'Eira']
    own = stats(classes, eira, level)
    matk = own['Int'] + level + (own['Luk'] + own['Int'] + own['Dex']) / 3 + passive(eira, level, 'matk_min')
    return matk * (4500 * level / 100 + own['Int']) / 100 * resisted(monster.get('MagicResistance', 0))


def rates():
    """Each row's level, and the % its hits and its skills do."""
    classes = load('db/re/homunculus_db.yml')
    monsters = {row['Id']: row for row in load('db/import/mob_db.yml')}
    bands = [band for band in json.loads(read('portal/src/calc/bands.json'))['bands'] if band['minLevel'] > MUTATES]
    builds = {(row['band'], row['job']): row['build']
              for row in json.loads(read('portal/src/calc/benchmarks.json')) if row['kind'] == 'invested'}
    items = read('db/re/item_db_equip.yml')
    rows = [(MUTATES, 100, 100)]
    for band, after in zip(bands, bands[1:] + [None]):
        build = builds.get((band['key'], 'Biolo')) or builds[band['key'], 'Genetic']
        weapon = next(piece['item'] for piece in build['equipment'] if piece['slot'] == 'EQI_HAND_R')
        attack = int(re.search(rf'- Id: {weapon}\n(?:(?!  - Id: ).*\n)*?    Attack: (\d+)', items)[1])
        for level, which in ((band['minLevel'], 'entry'), (monsters[band['reference']]['Level'], 'reference')):
            if level == rows[-1][0]:		# the area's first monster is also its usual one
                continue
            monster = monsters[band[which]]
            hits = monster['Hp'] / SECONDS / SWINGS / hit(classes, level, owner_attack(build, attack), monster) * 100
            skills = monster['Hp'] / CASTS / cast(classes, level, monster) * 100 if level >= SKILLS_FROM else 100
            # Some areas' monsters have less HP than the one's before, but no level makes a homunculus weaker.
            rows.append((level, max(rows[-1][1], round(hits, -1)), max(rows[-1][2], round(skills, -1))))
        if after and rows[-1][0] < after['minLevel'] - 1:
            rows.append((after['minLevel'] - 1, *rows[-1][1:]))		# the next area's monsters are another matter
    return [(level, int(hits), int(skills)) for level, hits, skills in rows]


def text(rows):
    return HEADER + ''.join(f'  - Level: {level}\n    Hits: {hits}\n    Skills: {skills}\n'
                            for level, hits, skills in rows)


if __name__ == '__main__':
    OUT.write_text(text(rates()), encoding='utf-8', newline='\n')
