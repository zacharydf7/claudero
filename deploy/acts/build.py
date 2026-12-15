"""Writes portal/src/acts.json, the acts' quests for the portal's Acts page (portal/src/acts.ts), from the game's data:
- db/import/quest_db.yml: each act's main quests (90001 for Act 1, 90101 for Act 2 and so on) and side quests (91001
  for Act 1, 92001 for Act 2), with their titles and the kills they count;
- deploy/client/quests.lua: each quest's description and the area its Summary names;
- npc/custom/act<N>_quests.txt and act<N>_side.txt: who gives each quest and where they stand (the NPC whose "!"
  marker waits for the quest), the items a fetch quest takes (its "?" marker's F_Have checks) and the counters other
  quests keep in character variables (the marker's other checks, such as A1Crates == 15);
- the spawn lines npc/scripts_custom.conf loads: each act map's slow spawns, whose respawn times the map server keeps
  in respawn_timer (src/map/mob.cpp, #116), its Memory Rift's maps included (the portal shows those while open).
Each act's bounty (Wanted: Elites) and wave event are one script for every act, so SHARED names them. The bounty is
daily, and BOUNTY holds its counter, which its marker builds at run time.

Rerun it after adding or changing an act quest, from anywhere:
python deploy/acts/build.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
import maps  # noqa: E402

_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)

JSON_OUT = ROOT / 'portal/src/acts.json'
ACTS = 5
HEADER = re.compile(r'^(\S+)\t(?:script|duplicate\(([^)]*)\))\t([^\t]+)\t', re.M)
# Side quests that every act's copy of one script gives, by their number within the act's side quests: that script,
# whose copy for act <N> has a name ending in #a<N>.
SHARED = {5: 'BountyBoard', 6: 'WaveEvent'}
DAILY = 5
# The bounty's counter, A<act>Elites, and the elites it asks for (BountyBoard in npc/custom/act1_side.txt).
BOUNTY = ('Elites', 5)
# Spawns that wait at least this long to come back get a respawn_timer row while dead (RESPAWN_LISTED_DELAY, mob.hpp).
RESPAWN_LISTED = 300000


def main_ids(act):
    return range(90001 + (act - 1) * 100, 90100 + (act - 1) * 100)


def side_ids(act):
    return range((90 + act) * 1000 + 1, (90 + act) * 1000 + 1000)


def lua_quests():
    """Each quest's description and Summary, by id, from the client's quest list."""
    text = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
    found = {}
    for qid, body in re.findall(r'QuestInfoList\[(\d+)\] = \{(.*?)\n\}', text, re.S):
        description = re.search(r'Description = \{\s*"(.*?)"\s*\}', body, re.S)
        summary = re.search(r'Summary = "(.*?)"', body)
        found[int(qid)] = (description[1].replace('\\"', '"') if description else '', summary[1] if summary else '')
    return found


def npcs(act):
    """The act's quest scripts as (map, name, copied script, body) for each NPC, the map None for one with no place."""
    found = []
    for name in (f'act{act}_quests.txt', f'act{act}_side.txt'):
        text = (ROOT / 'npc/custom' / name).read_text(encoding='utf-8')
        heads = list(HEADER.finditer(text))
        for i, head in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            place = head[1]
            found.append((place.split(',')[0] if place not in ('-', 'function') else None, head[3], head[2],
                          text[head.start():end]))
    return found


def statements(body, kind):
    """The text of each `questinfo <kind>, ...;` statement in an NPC's script, its string pieces joined."""
    return [''.join(re.findall(r'"([^"]*)"', s)) for s in re.findall(r'questinfo %s,(.*?);' % kind, body, re.S)]


def giver(scripts, act, qid):
    """
    The (name, map) of the NPC that gives quest <qid>: the act's copy of its SHARED script, else the one whose "!"
    waits for it.
    """
    shared = SHARED.get(qid - (90 + act) * 1000)
    tests = (lambda name, copied, body: shared and copied == shared and name.endswith(f'#a{act}'),
             lambda name, copied, body: any(f'checkquest({qid}) == -1' in s for s in statements(body, 'QTYPE_QUEST')))
    for test in tests:
        for place, name, copied, body in scripts:
            if place and test(name, copied, body):
                return name.split('#')[0], place
    return None


def fetch_items(scripts, qid):
    """The items quest <qid> takes, as [item id, amount], from its "?" marker's F_Have checks."""
    for _place, _name, _copied, body in scripts:
        for text in statements(body, 'QTYPE_QUEST2'):
            clause = re.search(rf'checkquest\({qid}\) == 1 && ((?:F_Have\(\d+\) >= \d+(?: && )?)+)', text)
            if clause:
                return [[int(item), int(amount)] for item, amount in re.findall(r'F_Have\((\d+)\) >= (\d+)', clause[1])]
    return []


def counters(scripts, act, qid):
    """
    The counters quest <qid> keeps in character variables, as {var, count, label, bits}, from its "?" marker's checks,
    or BOUNTY's for the act's bounty. A1Elites >= 5 counts 5 elites; A1Crates == 15 keeps one bit per crate found, so
    it counts 4 crates and bits is true.
    """
    if qid == (90 + act) * 1000 + DAILY:
        found = [(f'A{act}{BOUNTY[0]}', '>', BOUNTY[1])]
    else:
        found = [(var, op, int(count)) for _place, _name, _copied, body in scripts
                 for text in statements(body, 'QTYPE_QUEST2')
                 for var, op, count in re.findall(rf'checkquest\({qid}\) == 1 && (A{act}[A-Za-z]+) ([=>])= (\d+)', text)]
    return [{'var': var, 'count': count.bit_count() if op == '=' else count,
             'label': var.removeprefix(f'A{act}').lower(), 'bits': op == '='} for var, op, count in found]


def respawns(act, names):
    """
    The act's slow spawns, as {map, place, mob, amount, minutes: [shortest, longest]}, in the order the scripts load
    them. The portal matches the map server's timers to them by map and monster, so lines with both the same add up.
    """
    found = {}
    for path in bestiary.loaded_files('npc/scripts_custom.conf', set()):
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            m = bestiary.SPAWN.match(line)
            if not m or not m[1].startswith(f'a{act}_') or int(m[4] or 0) < RESPAWN_LISTED:
                continue
            low, high = int(m[4]) // 60000, (int(m[4]) + int(m[5] or 0)) // 60000
            entry = found.setdefault((m[1], int(m[2])), {'map': m[1], 'place': names.get(m[1], m[1]),
                                                         'mob': int(m[2]), 'amount': 0, 'minutes': [low, high]})
            entry['amount'] += int(m[3])
            entry['minutes'] = [min(entry['minutes'][0], low), max(entry['minutes'][1], high)]
    return list(found.values())


def target(entry, names, mob_ids):
    """A kill target as the portal reads it: how many, and the monster or the map they count on."""
    found = {'count': entry['Count']}
    if 'Mob' in entry:
        found['mob'] = mob_ids[entry['Mob']]
    if 'Location' in entry:
        found['map'] = names.get(entry['Location'], entry['Location'])
    return found


def render():
    """acts.json's text, as the scripts and quest data make it now."""
    db = {entry['Id']: entry for entry in yaml.safe_load((ROOT / 'db/import/quest_db.yml').read_text(
        encoding='utf-8'))['Body']}
    text = lua_quests()
    names = {key.removesuffix('.rsw'): name for key, name in maps.read_table('mapnametable.txt').items()}
    mob_ids = {mob['AegisName']: mob_id for mob_id, mob in bestiary.monsters().items()}
    acts = []
    for act in range(1, ACTS + 1):
        scripts = npcs(act)
        quests = []
        for kind, ids in (('main', main_ids(act)), ('side', side_ids(act))):
            for qid in (i for i in ids if i in db):
                description, summary = text.get(qid, ('', ''))
                who = giver(scripts, act, qid)
                if not who:
                    raise SystemExit(f'No NPC gives quest {qid}: give it a "!" marker, or add its script to SHARED.')
                quests.append({'id': qid, 'title': db[qid]['Title'], 'kind': kind,
                               'daily': qid == (90 + act) * 1000 + DAILY, 'giver': who[0],
                               'place': names.get(who[1], who[1]), 'area': summary, 'description': description,
                               'targets': [target(t, names, mob_ids) for t in db[qid].get('Targets', [])],
                               'items': fetch_items(scripts, qid), 'counters': counters(scripts, act, qid)})
        acts.append({'act': act, 'quests': quests, 'respawns': respawns(act, names)})
    return json.dumps({'acts': acts}, indent=1, ensure_ascii=False) + '\n'


def main():
    JSON_OUT.write_text(render(), encoding='utf-8')


if __name__ == '__main__':
    main()
