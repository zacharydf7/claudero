"""Writes portal/src/acts.json, the acts' quests for the portal's Quests page and the slow
spawns for its Acts page (portal/src/acts.ts), from the game's data:
- db/import/quest_db.yml: each act's main quests (90001 for Act 1, 90101 for Act 2 and so on) and side quests (91001
  for Act 1, 92001 for Act 2) and the quests in FEATURES, with their titles and the kills they count;
- deploy/client/quests.lua: each quest's description and the area its Summary names;
- npc/custom/act<N>_quests.txt, act<N>_side.txt and the areas' own scripts in AREA_SCRIPTS: who gives each quest and
  where they stand (the NPC whose "!" marker waits for the quest), the items a fetch quest takes (its "?" marker's
  F_Have checks) and the counters other quests keep in character variables (the marker's other checks, such as
  A1Crates == 15);
- the spawn lines npc/scripts_custom.conf loads: each act map's slow spawns, whose respawn times the map server keeps
  in respawn_timer (src/map/mob.cpp, #116), its Memory Rift's maps included (the portal shows those while open).
It also writes portal/src/events.json, the same for each calendar event in EVENTS from its script, with its album set's
cards and the album's card ranges from npc/custom/album.txt.
Each act's bounty (Wanted: Elites) and wave event are one script for every act, so SHARED names them. The bounty is
daily, and BOUNTY holds its counter, which its marker builds at run time.

Rerun it after adding or changing an act quest, from anywhere:
python deploy/acts/build.py
"""
import importlib.util
import json
import re
import sys
from functools import cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
import maps  # noqa: E402

_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)

JSON_OUT = ROOT / 'portal/src/acts.json'
EVENTS_OUT = ROOT / 'portal/src/events.json'
ACTS = 6    # the sixth is the Unmade, which goes on from all five
HEADER = re.compile(r'^(\S+)\t(?:script|duplicate\(([^)]*)\))\t([^\t]+)\t', re.M)
# Side quests that every act's copy of one script gives, by their number within the act's side quests: that script,
# whose copy for act <N> has a name ending in #a<N>.
SHARED = {5: 'BountyBoard', 6: 'WaveEvent'}
# Givers who share one script with other NPCs, so that its marker can't tell which of them it is, and the
# giver of the Vigil's last step, which starts with the last kill of the one before
GIVERS = {90012: ('Sister Avel', 'a1_dun01'),
          94019: ('Sexton Mabry', 'a4_fild01'), 94021: ('Sexton Mabry', 'a4_fild01'), 94031: ('Keeper Isaura', 'a4_fild02'),
          94038: ('Purser', 'a4_shore'), 94039: ('Namekeeper Ottilie', 'a4_shore'),
          99023: ('Harbard', 'a6_morrow'), 99024: ('Winkle', 'a6_sea')}
DAILY = 5
# The Mirage Oasis's three bounties (npc/custom/mirage_oasis.txt), also taken anew each day.
OASIS_BOARD = 92016
# The quests that open a feature for the whole account (F_FeatureQuests in npc/custom/under_gardener.txt), listed with the
# act they start in: each part's giver and where they stand, and the feature's bit of #Features. They start by themselves.
FEATURES = {1: {98001: ('Groundskeeper Bryony', 'a1_fild06', 1), 98002: ('Groundskeeper Bryony', 'a1_fild06', 1),
                98003: ('Fennel', 'market', 1), 98004: ('Fennel', 'market', 1), 98005: ('Bryony', 'market', 1),
                98006: ('Fennel', 'market', 2), 98007: ('Fennel', 'market', 4),
                98008: ('Fennel', 'market', 8), 98009: ('Fennel', 'market', 8), 98010: ('Fennel', 'market', 8),
                98011: ('Show Bench', 'market', 16), 98012: ('Fennel', 'market', 32),
                98013: ('Drill Master', 'a1_camp', 64), 98014: ('Old Delver', 'a1_camp', 128),
                98015: ('Old Delver', 'a1_camp', 256)}}
WYRM_BOUNTY = 92024
CANYON_CULL = 92034
# The bounty's counter, A<act>Elites, and the elites it asks for (BountyBoard in npc/custom/act1_side.txt).
BOUNTY = ('Elites', 5)
# Spawns that wait at least this long to come back get a respawn_timer row while dead (RESPAWN_LISTED_DELAY, mob.hpp).
RESPAWN_LISTED = 300000


def main_ids(act):
    """F_MainQuest's numbers (npc/custom/acts.txt), which leave 90501 to 90600 to the Christmas event."""
    first = 90000 + (act - (act <= 5)) * 100
    return range(first + 1, first + 100)


def side_base(act):
    """What an act's side quests count on from (F_SideQuest in npc/custom/acts.txt)."""
    return 99000 if act == 6 else (90 + act) * 1000


def side_ids(act):
    return range(side_base(act) + 1, side_base(act) + 1000)


def lua_quests():
    """Each quest's description and Summary, by id, from the client's quest list."""
    text = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
    found = {}
    for qid, body in re.findall(r'QuestInfoList\[(\d+)\] = \{(.*?)\n\}', text, re.S):
        description = re.search(r'Description = \{(.*?)\n\t\}', body, re.S)
        summary = re.search(r'Summary = "(.*?)"', body)
        lines = re.findall(r'"((?:\\"|[^"])*)"', description[1]) if description else []
        found[int(qid)] = (' '.join(lines).replace('\\"', '"'), summary[1] if summary else '')
    return found


# Each calendar event (portal/src/events.ts): its script in npc/custom, the range of its quests' ids, its maps' prefix
# and its album set's name in album.txt.
EVENTS = {'christmas': {'script': 'christmas.txt', 'quests': range(90501, 90600), 'maps': 'xm_', 'album': 'Christmas'}}


# The areas with a script of their own that gives quests, by act
AREA_SCRIPTS = {1: ('greenwood.txt', 'fallowfield.txt', 'mossgate.txt', 'spore_hollow.txt', 'haunted_woods.txt',
                    'wolfrun_hills.txt', 'adderstone.txt', 'mirefen.txt', 'hangmans_grove.txt', 'rotwood_den.txt', 'moonlit_hollows.txt',
                    'emberfall.txt', 'ember_people.txt', 'gloam_debt.txt', 'gloam_people.txt'),
                2: ('mirage_oasis.txt', 'glassfall.txt', 'sunscorch.txt', 'whistling_spires.txt', 'bitter_wells.txt',
                    'embalmers_crypt.txt', 'canyon.txt', 'burrow.txt', 'wastes.txt', 'valley_of_kings.txt',
                    'kings_road.txt', 'descent.txt', 'sanctum.txt', 'into_the_sun.txt'),
                3: ('strangler.txt', 'briarwood.txt', 'rootdeep.txt', 'deep_jungle.txt', 'sinkmire.txt', 'webwood.txt', 'grotto.txt', 'ruins.txt', 'archive.txt', 'wreckers_coast.txt', 'cove.txt', 'shipgraveyard.txt', 'drowned_isle.txt', 'drowned_temple.txt', 'tyrants_throne.txt', 'tidefall.txt'),
                4: ('gallows_heath.txt', 'cauldron_moor.txt', 'weeping_fields.txt', 'nameless_shore.txt',
                    'drowners_ford.txt', 'ashen_cathedral.txt', 'damned_gate.txt', 'damned_court.txt', 'damned_pit.txt',
                    'burning_mine.txt', 'burning_forge.txt', 'pale_throne.txt', 'pale_court.txt', 'the_bearer.txt',
                    'soulfall.txt', 'pale_crypt.txt'),
                5: ('windscar.txt', 'windscar_people.txt', 'cloudbreak.txt', 'cloudbreak_people.txt', 'roost.txt',
                    'roost_people.txt', 'rimeholt_people.txt', 'temple_people.txt', 'einherjar_people.txt',
                    'windscar_adrift.txt', 'cloudbreak_coil.txt', 'rimeholt_asunder.txt', 'allfathers_vault.txt', 'vault_orders.txt',
                    'unlit_forge.txt', 'restless_hall.txt', 'forges_heart.txt'),
                # Nib, in the Forge's Heart, starts the Unmade's first quest.
                6: ('act6.txt', 'loose_roots.txt', 'two_vales.txt', 'raising_ground.txt',
                    'first_drafts.txt', 'gnawed_heart.txt', 'world_root.txt', 'proving_hall.txt',
                    'standstill.txt', 'standing_sea.txt', 'tarry.txt', 'splash.txt', 'tale.txt', 'backwater.txt',
                    'last_second.txt', 'vacancy.txt', 'long_desk.txt', 'folio.txt', 'underfoot.txt', 'drawer.txt',
                    'inkwell.txt', 'your_page.txt', 'anvil.txt', 'evenfall.txt', 'hammermill.txt',
                    'small_country.txt', 'smithy.txt', 'last_anvil.txt', 'last_blow.txt', 'as_meant.txt',
                    'forges_heart.txt')}


def npcs(act):
    """The act's quest scripts as (map, name, copied script, body) for each NPC, the map None for one with no place."""
    own = () if act == 6 else (f'act{act}_quests.txt', f'act{act}_side.txt')    # none for the Unmade
    return script_npcs((*own, *AREA_SCRIPTS.get(act, ())))


def script_npcs(files):
    """The NPCs in the scripts <files> of npc/custom, as npcs gives them."""
    found = []
    for name in files:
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
    The (name, map) of the NPC that gives quest <qid>: the one GIVERS names, else the act's copy of its SHARED script,
    else the one whose "!" waits for it, else the one that starts it, as each part of a story does the next. An event's
    quests have no act.
    """
    if qid in GIVERS:
        return GIVERS[qid]
    shared = act and SHARED.get(qid - side_base(act))
    tests = (lambda name, copied, body: shared and copied == shared and name.endswith(f'#a{act}'),
             lambda name, copied, body: any(f'checkquest({qid}) == -1' in s for s in statements(body, 'QTYPE_QUEST')),
             lambda name, copied, body: f'setquest {qid};' in body)
    templates = {name: body for place, name, _copied, body in scripts if not place}
    for test in tests:
        for place, name, copied, body in scripts:
            if place and test(name, copied, body + templates.get(copied, '')):
                return name.split('#')[0], place
    return None


def fetch_items(scripts, qid):
    """The items quest <qid> takes, as [item id, amount], from its "?" marker's F_Have checks."""
    for _place, _name, _copied, body in scripts:
        for text in statements(body, 'QTYPE_QUEST2'):
            clause = re.search(rf'checkquest\({qid}\) == 1 && ((?:F_Have\(\d+, 1\) >= \d+(?: && )?)+)', text)
            if clause:
                return [[int(item), int(amount)]
                        for item, amount in re.findall(r'F_Have\((\d+), 1\) >= (\d+)', clause[1])]
    return []


def counters(scripts, act, qid):
    """
    The counters quest <qid> keeps in character variables, as {var, count, label, bits}, from its "?" marker's checks,
    or BOUNTY's for the act's bounty. A1Elites >= 5 counts 5 elites. The scripts set A1Crates with |=, one bit per crate
    found, so A1Crates == 15 counts 4 crates and bits is true.
    """
    if qid == side_base(act) + DAILY:
        found = [(f'A{act}{BOUNTY[0]}', BOUNTY[1])]
    else:
        found = [(var, int(count)) for _place, _name, _copied, body in scripts
                 for text in statements(body, 'QTYPE_QUEST2')
                 for var, count in re.findall(rf'checkquest\({qid}\) == 1 && (A{act}[A-Za-z]+) [=>]= (\d+)', text)]
    # Two NPCs can check the same counter, when either of them can end the quest, each for a value of its own (A5March).
    # The lowest is when the quest is ready.
    lowest = {var: min(n for v, n in found if v == var) for var, _ in found}
    return [{'var': var, 'count': count.bit_count() if var in bit_variables() else count,
             'label': var.removeprefix(f'A{act}').lower(), 'bits': var in bit_variables()}
            for var, count in lowest.items()]


@cache
def bit_variables():
    """The character variables a custom script sets bits of."""
    return {name for path in (ROOT / 'npc/custom').glob('*.txt')
            for name in re.findall(r'(?<![#$@\w])(A\d\w+) \|= ', path.read_text(encoding='utf-8'))}


def respawns(prefix, names):
    """
    The slow spawns on the maps whose names start with <prefix>, as {map, place, mob, amount, minutes: [shortest,
    longest]}, in the order the scripts load them. The portal matches the map server's timers to them by map and monster, so lines with both the same add up.
    """
    found = {}
    for path in bestiary.loaded_files('npc/scripts_custom.conf', set()):
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            m = bestiary.SPAWN.match(line)
            if not m or not m[1].startswith(prefix) or int(m[4] or 0) < RESPAWN_LISTED:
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


def album_set(name):
    """An album set's cards from its F_AlbSet call in album.txt, as {regular: [card ids], boss: [card ids]}."""
    text = (ROOT / 'npc/custom/album.txt').read_text(encoding='utf-8')
    call = re.search(r'callfunc "F_AlbSet", \d+, "%s", "[^"]*",(.*?);' % re.escape(name), text, re.S)
    regular, _full, _complete, *cards = (int(arg) for arg in re.findall(r'\d+', call[1]))
    return {'regular': cards[:regular], 'boss': cards[regular:]}


def card_ranges():
    """The album's card ranges, [first, last] each, in the order its bits number them (F_CardBit in album.txt)."""
    text = (ROOT / 'npc/custom/album.txt').read_text(encoding='utf-8')
    first, last = (re.search(r'setarray \$@Card%s, ([\d, ]+);' % which, text)[1].split(',') for which in ('First', 'Last'))
    return [[int(a), int(b)] for a, b in zip(first, last)]


def quest_data():
    """What every quest needs: the quest data, the client's quest text, the maps' names and the monsters' ids."""
    db = {entry['Id']: entry for entry in yaml.safe_load((ROOT / 'db/import/quest_db.yml').read_text(
        encoding='utf-8'))['Body']}
    names = {key.removesuffix('.rsw'): name for key, name in maps.read_table('mapnametable.txt').items()}
    mob_ids = {mob['AegisName']: mob_id for mob_id, mob in bestiary.monsters().items()}
    return db, lua_quests(), names, mob_ids


def day_variable(act, qid):
    """The character variable with the day a daily quest was last taken or paid; None for the rest."""
    if qid == OASIS_BOARD:
        return 'A2OasisDay'
    if qid == WYRM_BOUNTY:
        return 'A2WyrmDay'
    if qid == CANYON_CULL:
        return 'A2CullDay'
    return f'A{act}BountyDay' if act and qid == side_base(act) + DAILY else None


def board_jobs(names):
    """
    Every job the Oasis board can give, [how many, of what], by its number there (F_A2BountyAdd in mirage_oasis.txt,
    which counts from 1).
    """
    text = (ROOT / 'npc/custom/mirage_oasis.txt').read_text(encoding='utf-8')
    return [[0, '']] + [[int(count), f'{job.removeprefix(count + " ")} in {names[where]}'] for count, where, job in
                        re.findall(r'callfunc "F_A2BountyAdd", \d, \d+, (\d+), "(\w+)", "([^"]+)";', text)]


@cache
def written_later():
    """The parts the Ghostwriter writes besides the acts, each with the quest that has to come first if there is one and what
    he asks if it isn't 1,000,000 zeny times its number, and the part of each quest that's in one of those: 0 for one he
    leaves to the player, as he does the daily ones, which have it too."""
    text = (ROOT / 'npc/custom/ghostwriter.txt').read_text(encoding='utf-8')
    numbers = lambda name: [int(n) for n in re.search(rf'setarray \.{name}, ([\d,\s]+);', text)[1].split(',')]
    strings = lambda name: re.findall(r'"([^"]*)"', re.search(rf'setarray \.{name}, ([^;]+);', text)[1])
    camps, after = numbers(r'Camp\[1\]'), dict(enumerate(strings(r'After\$\[11\]'), 11))
    costs = {int(part): int(zeny) for part, zeny in re.findall(r'\.Costs\[(\d+)\] = (\d+);', text)}
    parts = [{'part': part, 'act': camps[part - 1], 'name': name[0].upper() + name[1:],
              **({'after': after[part]} if after.get(part) else {}), **({'cost': costs[part]} if part in costs else {})}
             for part, name in enumerate(strings(r'Area\$\[6\]'), 6)]
    return parts, {**dict.fromkeys(numbers('Leaves'), 0),
                   **{qid: part['part'] for part in parts for qid in numbers(f'Quests{part["part"]}')}}


def quest(data, scripts, act, qid, kind):
    """Quest <qid> as the portal reads it, given by an NPC in <scripts>; <act> is None for an event's."""
    db, text, names, mob_ids = data
    description, summary = text.get(qid, ('', ''))
    feature = FEATURES.get(act, {}).get(qid)
    who = feature[:2] if feature else giver(scripts, act, qid)
    if not who:
        raise SystemExit(f'No NPC gives quest {qid}: give it a "!" marker, or add its script to SHARED.')
    return {'id': qid, 'title': db[qid]['Title'], 'kind': kind, 'daily': day_variable(act, qid),
            'giver': who[0], 'place': names.get(who[1], who[1]), 'area': summary, 'description': description,
            'targets': [target(t, names, mob_ids) for t in db[qid].get('Targets', [])],
            'items': fetch_items(scripts, qid), 'counters': counters(scripts, act, qid) if act else [],
            **({'jobs': board_jobs(names)} if qid == OASIS_BOARD else {}),
            **({'feature': feature[2]} if feature else {}),
            **({'later': written_later()[1][qid]} if qid in written_later()[1] and not day_variable(act, qid) else {})}


def gone():
    """The quests that nobody gives anymore, each with the one it's a part of now, or 0 (QuestsGone in acts.txt)."""
    text = (ROOT / 'npc/custom/acts.txt').read_text(encoding='utf-8')
    calls = [[int(n) for n in call.split(',')] for call in re.findall(r'callsub S_Gone, ([\d,\s]+);', text)]
    return {quest: into for into, *quests in calls for quest in quests}


def render():
    """acts.json's text, as the scripts and quest data make it now."""
    data = quest_data()
    acts = []
    for act in range(1, ACTS + 1):
        scripts = npcs(act)
        quests = [quest(data, scripts, act, qid, kind) for kind, ids in (('main', main_ids(act)), ('side', [*side_ids(act), *FEATURES.get(act, ())]))
                  for qid in ids if qid in data[0] and qid not in gone()]
        acts.append({'act': act, 'quests': quests, 'respawns': respawns(f'a{act}_', data[2])})
    return json.dumps({'acts': acts, 'later': written_later()[0]}, indent=1, ensure_ascii=False) + '\n'


def render_events():
    """events.json's text, as the scripts and quest data make it now."""
    data = quest_data()
    events = []
    for key, event in EVENTS.items():
        scripts = script_npcs((event['script'],))
        events.append({'key': key, 'quests': [quest(data, scripts, None, qid, 'main') for qid in event['quests']
                                              if qid in data[0]],
                       'respawns': respawns(event['maps'], data[2]), 'album': album_set(event['album'])})
    return json.dumps({'events': events, 'cardRanges': card_ranges()}, indent=1, ensure_ascii=False) + '\n'


def main():
    JSON_OUT.write_text(render(), encoding='utf-8')
    EVENTS_OUT.write_text(render_events(), encoding='utf-8')


if __name__ == '__main__':
    main()
