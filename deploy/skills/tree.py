"""Writes what the character page's skill tree (#130) takes from the game client:
- portal/src/skilltree.json: by the class ID whose tree it is, each skill's cell in the skill window's grid of
  7 columns (TREE_COLUMNS in portal/src/skills.ts), counted row by row from 0. The client's skilltreeview.lub places each job's skills; a skill
  the server's tree has and the client's doesn't place (or a tree the client has no layout for) goes in the first
  free cells after the placed ones;
- deploy/generated/images/skill/<skill ID>.png: each skill's icon. deploy/database/publish.sh uploads them with the
  other pictures.

It reads the skill trees from portal/src/skills.json, so run deploy/skills/build.py first. It needs the game client:
python deploy/skills/tree.py [client folder, default c:/Games/ClaudeRO]
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'portal/src/skilltree.json'
ICONS = ROOT / 'deploy/generated/images/skill'
TREE_VIEW = 'data\\luafiles514\\lua files\\skillinfoz\\skilltreeview.lub'
ICON = 'data\\texture\\유저인터페이스\\item\\%s.bmp'
# The client's JT_ names that differ from enum e_job's JOB_ names.
ALIASES = {'MAGICIAN': 'MAGE', 'SUPERNOVICE': 'SUPER_NOVICE', 'STAR': 'STAR_GLADIATOR', 'LINKER': 'SOUL_LINKER',
           'KNIGHT_H': 'LORD_KNIGHT', 'PRIEST_H': 'HIGH_PRIEST', 'WIZARD_H': 'HIGH_WIZARD',
           'BLACKSMITH_H': 'WHITESMITH', 'HUNTER_H': 'SNIPER', 'ASSASSIN_H': 'ASSASSIN_CROSS', 'CRUSADER_H': 'PALADIN',
           'MONK_H': 'CHAMPION', 'SAGE_H': 'PROFESSOR', 'ROGUE_H': 'STALKER', 'ALCHEMIST_H': 'CREATOR',
           'BARD_H': 'CLOWN', 'DANCER_H': 'GYPSY'}


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def client_layouts(text):
    """{JT_ name without the prefix: {skill name: cell}} from skilltreeview.lub's SKILL_TREEVIEW_FOR_JOB."""
    table = text[text.index('SKILL_TREEVIEW_FOR_JOB'):]
    table = table[:table.index('\n}')]
    return {job: {skill: int(cell) for cell, skill in re.findall(r'\[(\d+)\]\s*=\s*SKID\.(\w+)', cells)}
            for job, cells in re.findall(r'\[JOBID\.JT_(\w+)\]\s*=\s*\{(.*?)\}', table, re.S)}


def layout_for(job, layouts):
    """The client's layout for enum e_job's JOB_ name `job`: its own, else its unmounted or grown-up class's."""
    by_job = {ALIASES.get(name, name): cells for name, cells in layouts.items()}
    for name in (job, job.removesuffix('2'), job.removeprefix('BABY_'), job.removeprefix('BABY_').removesuffix('2'),
                 'SUPER_NOVICE' if job == 'SUPER_BABY' else '', 'NOVICE' if job in ('NOVICE_HIGH', 'BABY') else ''):
        if name in by_job:
            return by_job[name]
    return {}


def main():
    client = _module('client', 'deploy/database/client.py').Client(sys.argv[1] if len(sys.argv) > 1
                                                                    else 'c:/Games/ClaudeRO')
    build = _module('skills_build', 'deploy/skills/build.py')
    job_names = {class_id: name for name, class_id
                 in build.class_ids((ROOT / 'src/common/mmo.hpp').read_text(encoding='utf-8')).items()}
    skill_ids = {entry['Name']: entry['Id'] for entry in build.body(ROOT / 'db/pre-re/skill_db.yml',
                                                                    ROOT / 'db/import/skill_db.yml')}
    skill_names = {skill_id: name for name, skill_id in skill_ids.items()}
    layouts = client_layouts(client.read(TREE_VIEW).decode('cp949'))
    # Each tree's skills, in the order the server lists them, from every job that has the tree.
    trees = {}
    for job in json.loads((ROOT / 'portal/src/skills.json').read_text(encoding='utf-8'))['jobs'].values():
        for class_id, skills in job['trees']:
            tree = trees.setdefault(class_id, [])
            tree.extend(skill for skill, *_ in skills if skill not in tree)
    cells = {}
    for class_id, skills in sorted(trees.items()):
        placed = {skill_ids[name]: cell for name, cell in layout_for(job_names[class_id], layouts).items()
                  if skill_ids.get(name) in skills}
        free = (cell for cell in range(max(placed.values(), default=-1) + 1, 10 ** 4))
        cells[class_id] = {skill: placed[skill] if skill in placed else next(free) for skill in skills}
    OUT.write_text(json.dumps(cells, separators=(',', ':')) + '\n', encoding='utf-8', newline='\n')
    ICONS.mkdir(parents=True, exist_ok=True)
    missing = []
    for skill in sorted({skill for skills in trees.values() for skill in skills}):
        icon = client.bitmap(ICON % skill_names[skill].lower())
        if icon is None:
            missing.append(skill_names[skill])
        else:
            icon.save(ICONS / ('%d.png' % skill), optimize=True)
    print('Wrote %s for %d trees; no icon for %s' % (OUT.relative_to(ROOT), len(cells), ', '.join(missing) or 'none'))


if __name__ == '__main__':
    main()
