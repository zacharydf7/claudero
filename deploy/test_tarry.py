"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from test_forge import number, numbers
from test_loose_roots import CLEAR, places, said
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
TARRY, STILL, ACT, TOMBS, MEALS = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                                   for name in ('tarry', 'standstill', 'act6', 'tombs', 'meals'))
MAP = 'a6_tarry'
ARRIVAL = (24, 180)
FOES = range(31872, 31877)
FINALE = 31877
TOWN, FIGHT = TARRY.split('//===== The Grand Finale')
FIGHT, STORY = FIGHT.split('//===== What Were They Doing?')
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)', ACT, re.M)]
THINGS = places(MAP, TARRY + ACT)


def town(name):
    """One of the town's arrays of numbers, by the townsperson's number."""
    [row] = re.findall(rf'setarray \$@Town{name}\[1\], ([^;]+);', TOWN)
    return dict(enumerate((int(n) for n in row.split(',')), 1))


def lines(name):
    """One of the town's arrays of texts, by the townsperson's number."""
    [(first, row)] = re.findall(rf'setarray \$@Town{name}\$\[(\d)\],(.*?);\n', said(TOWN), re.S)
    return dict(enumerate(re.findall(r'"([^"]*)"', row), int(first)))


def person(who):
    """A townsperson's name and place."""
    [spot] = [(name.split('#')[0], at) for name, at in THINGS.items() if name.endswith(f'#t{who}')]
    return spot


def chain(first, gone=()):
    """Who goes, one after the other, when the first does and those in gone already have."""
    went = []
    while first and first not in went and first not in gone:
        went.append(first)
        first = town('Next')[first]
    return went


class TarryTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_in_town(self):
        found = reachable(MAP, ARRIVAL)
        self.assertGreater(len(THINGS), 17)
        self.assertEqual([who for who, at in THINGS.items() if at not in found], [])
        self.assertGreater(len(BOXES), 150)
        self.assertEqual([box for box in BOXES if box[:2] not in found], [])
        [boss] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        boss = tuple(map(int, boss))
        self.assertIn(boss, found)
        self.assertEqual((number('.X', FIGHT), number('.Y', FIGHT)), boss)

    def test_liv_and_the_waypoint_should_stand_clear_of_spawns_when_given_the_quay(self):
        for who in ('Liv#a6', 'Waypoint#508'):
            x, y = THINGS[who]
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_markers_should_be_there_when_a_trick_moves_them(self):
        markers = set(re.findall(rf'^{MAP},1,1,0\tduplicate\(#twmark\)\t(#\w+)\t', TARRY, re.M))
        slots = number('.Slots', STILL)
        maps = re.search(r'setarray \$@StillMaps\$, ([^;]+);', STILL)[1].split(', ')
        first = maps.index(f'"{MAP}"') * slots
        needed = {f'#tw{who}_{part}' for who in town('Kind') for part in range(3)}
        needed |= {f'#ss{slot}_{part}' for slot in range(first, first + slots) for part in range(3)}
        needed |= {f'#fnmark{i}' for i in range(number('.Rockets', FIGHT))} | {f'#fnline{i}' for i in range(3)}
        self.assertEqual(markers, needed)

    def test_town_should_have_everything_for_everybody_when_given_its_arrays(self):
        everybody = set(range(1, 15))
        for name in ('Kind', 'X', 'Y', 'ToX', 'ToY', 'Far', 'Hurt', 'Next'):
            self.assertEqual(set(town(name)), everybody, name)
        for name in ('Npc', 'Say', 'Did', 'See'):
            self.assertEqual(set(lines(name)), everybody, name)
        self.assertEqual([name for name in lines('Npc').values() if name not in THINGS], [])
        for who in numbers('$@TownAsk[0]', TOWN):
            self.assertTrue(all(lines(name)[who] for name in ('Guess', 'Wrong1', 'Wrong2')), who)

    def test_chains_should_be_as_long_as_liv_says_when_started_at_either_end(self):
        painter, baker = chain(12), chain(14)
        self.assertEqual((len(painter), len(baker)), (7, 7))   # "Seven! That's my record", and the guide says so too
        both = painter + chain(14, painter)
        self.assertGreaterEqual(len(both), number('$@LongRun', TOWN))
        self.assertGreaterEqual(len(both), number('$@ChainWake', TOWN))
        self.assertLessEqual(number('$@LivChain', STORY), len(painter))

    def test_five_around_the_square_should_reach_the_finale_when_they_go(self):
        x, y = number('.X', FIGHT), number('.Y', FIGHT)
        around = {who for who, kind in town('Kind').items() if kind in (2, 4, 5, 6)
                  and max(abs(town('X')[who] - x), abs(town('Y')[who] - y)) <= town('Far')[who]}
        self.assertEqual(around, {7, 8, 9, 10, 11})
        # Backward, nobody sets off the next one, so each opens it for as long as the last
        order, gone = (8, 7, 11, 9, 10), []
        for who in order:
            self.assertEqual(chain(who, gone), [who])
            gone.append(who)
        self.assertGreater(number('$@TownFor', TOWN), number('.OpenFor', FIGHT) * len(order[1:]))
        self.assertEqual(MOBS[FINALE]['Modes'], {'CanMove': False})     # it would walk out of their reach

    def test_statuses_should_have_no_bonus_script_when_put_on_monsters(self):
        scripted = {entry['Status'].upper() for name in ('db/re/status.yml', 'db/import/status.yml')
                    for entry in yaml.safe_load((ROOT / name).read_text(encoding='utf-8')).get('Body') or []
                    if entry.get('Script')}
        used = set(re.findall(r'sc_start SC_(\w+), [^;]*\.@gids\[\.@i\];', STILL + TARRY))
        self.assertIn('INCREASEAGI', used)
        self.assertEqual(used & scripted, set())    # the server refuses to start those on a monster

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/tarry')
        [cost] = re.findall(rf'\.Cost{FINALE}, 60784, (\d+)', TOMBS)
        for told in (f'You can hold {number("$@SpareMost", TOWN)}', f'out of {number(".Dust", STORY)} Minute Dust',
                     f'She wants to see {number("$@LivChain", STORY)} in a row', f'She wants {number("$@LongRun", TOWN)}.',
                     f'when nobody goes for {number("$@ChainFor", TOWN)} seconds',
                     f'A chain of {number("$@ChainWake", TOWN)} wakes',
                     f'for {number(".Stones", STORY)} Standstill Tempering Stones',
                     f'About every {number(".Every", STILL)} seconds', f'next to it loses {number(".Landed", STILL)}%',
                     f'within {number(".Glow", STILL)} cells of it walks and attacks faster for '
                     f'{number(".Faster", STILL) // 1000} seconds', f"you're stopped for {number('.StopFor', STILL) // 1000}",
                     f'within {number(".Chord", STILL)} cells of it loses {number(".Struck", STILL)}% of their HP',
                     f'it takes {number(".Hard", FIGHT)}% of what you do', f'it takes {number(".Soft", FIGHT)}% for '
                     f'{number(".OpenFor", FIGHT)} seconds', f'Every {number(".Cycle", FIGHT)} seconds it does this',
                     f'within {number(".Blast", FIGHT)} cells loses {number(".Blasted", FIGHT)}% of their HP',
                     f'calls {number(".Moths", FIGHT)} small Minutemoths', f'on it loses {number(".Lit", FIGHT)}% of their HP',
                     f'calls {number(".Fairings", FIGHT)} small Fairings', f'first {number(".StageFor", FIGHT)} seconds',
                     f'At {numbers(".Mark", FIGHT)[0]}% and {numbers(".Mark", FIGHT)[1]}% of its HP',
                     f'For {cost} Minute Dust, its gravestone', f'{MOBS[FINALE]["Hp"]:,} HP'):
            self.assertIn(told, walk)
        for foe in FOES:
            self.assertIn(f'| {MOBS[foe]["Name"]} | {MOBS[foe]["Level"]} |', walk)
        for who in town('Kind'):
            name, (x, y) = person(who)
            after = town('Next')[who]
            self.assertRegex(walk, rf'\| {name} \| {x}, {y} \| [^|]+ \| {person(after)[0] if after else "Nobody"} \|')
        for who in numbers('$@TownAsk[0]', TOWN):
            self.assertIn(f'**The {person(who)[0]}:** {lines("Guess")[who]}.', walk)

    def test_walkthrough_should_say_what_each_trick_does_when_given_the_table(self):
        rows = {name: text for name, text in
                re.findall(r'\| ([\w -]+) \| \d+, \d+ \| ([^|]+) \| [\w -]+ \|', page('wiki/tarry'))}
        for who, kind in town('Kind').items():
            told = rows[person(who)[0]]
            if kind in (1, 2, 5, 6, 7):
                self.assertIn(f'within {town("Far")[who]} cells', told)
            if town('Hurt')[who]:
                self.assertIn(f'{town("Hurt")[who]}%', told)
            if kind == 4:
                self.assertIn({5: 'Five', 8: 'Eight'}[town('ToX')[who]], told)

    def test_guides_should_give_the_scripts_numbers_when_given_the_pages(self):
        guide, camp = page('guides/standstill'), page('guides/camp')
        self.assertEqual((number('$@SpareMoth', TOWN), number('$@SpareOther', TOWN)), (25, 8))  # 1 in 4, 1 in 12
        for told in (f'You can hold {number("$@SpareMost", TOWN)}.', f'out of {number(".Dust", STORY)} Minute Dust',
                     f'within {number("$@ChainFor", TOWN)} seconds', f'until a chain gets to {number("$@ChainWake", TOWN)}.',
                     f'gives you {number(".Stones", STORY)} Standstill Tempering Stones',
                     f'for {number(".OpenFor", FIGHT)} seconds after a townsperson', 'a chain of ten'):
            self.assertIn(told, guide)
        self.assertEqual(number('$@LongRun', TOWN), 10)
        self.assertIn(f'you take {number(".@roll", MEALS)}% less damage from attacks that show', camp)


if __name__ == '__main__':
    unittest.main()
