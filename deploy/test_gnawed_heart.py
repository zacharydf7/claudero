"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from acts.build import lua_quests
from test_forge import number, numbers
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SCRIPT, ACT, HOOKS, ROOTS, DRAFTS, TOMBS = (
    (NPC / f'{name}.txt').read_text(encoding='utf-8')
    for name in ('gnawed_heart', 'act6', 'killhook', 'loose_roots', 'first_drafts', 'tombs'))
MAP = 'a6_gnawed'
ARRIVAL = (150, 54)
FOES = range(31793, 31801)
GNAWER, CRUMB = 31799, 31800
BITES, FIGHT = SCRIPT.split('//===== The Gnawer')
HALL_FROM = number('$@BiteHall', BITES)
SPOTS = [(int(x), int(y)) for x, y, _ in sorted(
    re.findall(rf'^{MAP},(\d+),(\d+),0\t\S+\t#bite(\d+)\t', SCRIPT, re.M), key=lambda spot: int(spot[2]))]
MOBS = {mob['Id']: mob for mob in
        yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
ITEMS = {item['Id']: item for item in
         yaml.safe_load((ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)', ACT, re.M)]


class GnawedHeartTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_bite_and_the_boss(self):
        found = reachable(MAP, ARRIVAL)
        listed = {who: spot for who, spot in places(MAP, SCRIPT + ACT).items() if not who.startswith('#gnaw')}
        self.assertGreater(len(listed), 100)
        self.assertEqual([who for who, (x, y) in listed.items() if not any(
            (x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])
        # A monster whose cell is blocked appears somewhere else on the map
        [boss] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        boss = tuple(map(int, boss))
        self.assertIn(boss, found)
        self.assertEqual((number('.X', FIGHT), number('.Y', FIGHT)), boss)

    def test_talkers_should_stand_clear_of_spawns_and_bites_when_given_every_one(self):
        self.assertGreater(len(BOXES), 100)
        self.assertGreater(len(SPOTS), HALL_FROM)
        for who, (x, y) in places(MAP, SCRIPT + ACT).items():
            if who.startswith('#') or who == 'Something Small#gh':    # that one's in the hall, once the fight is over
                continue
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)
            self.assertEqual([spot for spot in SPOTS if max(abs(x - spot[0]), abs(y - spot[1])) <= 2], [], who)

    def test_hall_should_be_whole_tiles_of_each_quarter_when_given_every_spot(self):
        inside = re.search(r'getarg\(0\) >= (\d+) && getarg\(0\) <= (\d+) && getarg\(1\) >= (\d+)', BITES)
        west, east, south = map(int, inside.groups())
        # Whoever is in the hall is in one of two squares side by side
        half, reach = number('.HalfY', FIGHT), number('.HalfRange', FIGHT)
        self.assertEqual([edge for x in numbers('.HalfX', FIGHT) for edge in (x - reach, x + reach)],
                         [west, 150, 151, east])
        self.assertEqual(half - reach, south)
        halls = [west <= x <= east and y >= south for x, y in SPOTS]
        self.assertEqual(halls, [k >= HALL_FROM for k in range(len(SPOTS))])
        # A Root Bulb finds one of them from anywhere in the hall
        bulb = number('.@best', BITES)
        self.assertEqual([(x, y) for x, y in reachable(MAP, ARRIVAL) if west <= x <= east and y >= south and not any(
            max(abs(x - to_x), abs(y - to_y)) < bulb for to_x, to_y in SPOTS[HALL_FROM:])], [])
        # A tile across the line between two quarters would show floor where there's a hole
        ends = numbers('$@HallTo', BITES)
        quarters = [[sum(edge >= end for end in ends) for edge in (x - 2, x + 2)] for x, _ in SPOTS[HALL_FROM:]]
        self.assertEqual({left for left, _ in quarters}, set(range(4)))
        self.assertEqual([pair for pair in quarters if pair[0] != pair[1]], [])

    def test_monsters_should_soften_and_carry_bulbs_when_given_their_ids(self):
        self.assertEqual([foe for foe in FOES if not MOBS[foe].get('Unfinished')], [])
        [high] = re.findall(r'UMOB_MOBID\] > (\d+)', ROOTS)
        self.assertGreaterEqual(int(high), FOES[-1])
        self.assertEqual([foe for foe in FOES if foe != GNAWER and 'Root_Bulb' not in
                          {drop['Item'] for drop in MOBS[foe]['Drops']}], [])
        self.assertIn('"F_GnawKill"', HOOKS)
        # The Reckoning Ring calls the Gnawer back too, and a kill there isn't the story's.
        self.assertIn(f'getarg(0) != {GNAWER} || strcharinfo(3) != "{MAP}")', SCRIPT)
        self.assertEqual(number('.Mob', FIGHT), GNAWER)
        self.assertIn(f'{CRUMB}, .Crumbs', FIGHT)

    def test_small_thing_should_be_told_what_the_notes_say_when_given_the_quest_log(self):
        notes = re.search(r'setarray \.Note\$,(.*?);\n', DRAFTS, re.S)[1]
        told = [''.join(re.findall(r'"([^"]*)"', note)) for note in re.split(r'(?<="),\n', notes)]
        log = lua_quests()[90607][0]
        self.assertGreaterEqual(len([note for note in told if f'"{note}"' in log]), 2)

    def test_food_should_be_what_ordinary_creatures_drop_when_given_the_twelve(self):
        food, hard, shape = (numbers(name, FIGHT) for name in ('.Food', '.Hard', '.Shape'))
        self.assertEqual((len(food), len(set(food)), len(hard), len(shape)), (12, 12, 12, 12))
        spawned = {int(mob) for mob in re.findall(r'^a6_\w+,\d+,\d+,\d+,\d+\tmonster\t[^\t]+\t(\d+)', ACT, re.M)}
        dropped = {drop['Item'] for mob in spawned for drop in MOBS[mob].get('Drops', [])}
        self.assertEqual([ITEMS[item]['Name'] for item in food if ITEMS[item]['AegisName'] not in dropped
                          and ITEMS[item]['Name'] not in ('Fair Page', 'Handful of Gravel')], [])
        walk = page('wiki/gnawed')
        for title, kind in (('Soft', 0), ('Hard', 1)):
            cells = [', '.join(ITEMS[item]['Name'] for item, h, s in zip(food, hard, shape) if (h, s) == (kind, form))
                     for form in range(3)]
            self.assertIn(f'| **{title}** | {" | ".join(cells)} |', walk)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/gnawed')
        [grown] = re.findall(r'F_BiteSet", \.@spot, 3, (\d+)', BITES)
        [cost] = re.findall(rf'\.Cost{GNAWER}, 60739, (\d+)', TOMBS)
        for told in (f'every {number(".Every", BITES)} seconds or so', f'within {number(".Reach", BITES)} cells',
                     f'costs you {number(".Cost", BITES)}% of your HP and SP',
                     f'gives you {number(".Heal", BITES)}% of your HP', f'For {grown} seconds that floor',
                     f'come around every {number(".Beats", FIGHT)} seconds',
                     f'soft for {number(".Chipped", FIGHT)} seconds', f'For {cost} Root Bulbs, its gravestone',
                     f'for {number(".ToothStones", ROOTS)} Selvage Tempering Stones'):
            self.assertIn(told, walk)
        for foe in FOES[:-2]:
            self.assertIn(f'| {MOBS[foe]["Name"]} | {MOBS[foe]["Level"]} |', walk)
        self.assertEqual([who for who, (x, y) in places(MAP, SCRIPT + ACT).items()
                          if not who.startswith('#') and f'{x}, {y}' not in walk], [])


if __name__ == '__main__':
    unittest.main()
