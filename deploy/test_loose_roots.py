"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from itertools import combinations
from pathlib import Path

import yaml

from test_forge import number, numbers
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SCRIPT, ACT, HOOKS = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in ('loose_roots', 'act6', 'killhook'))
MAP = 'a6_roots'
HUB = 'a6_camp'
CLEAR = 5   # how far an NPC stands from a spawn box, in cells
SCREEN = 38     # between the middles of two spawn boxes that never put both their monsters on one screen
FOES = range(31759, 31766)


def places(name, text=SCRIPT + ACT):
    """Where that map's NPCs stand, by their full names."""
    return {who: (int(x), int(y)) for x, y, who in
            re.findall(rf'^{name},(\d+),(\d+),\d\t(?:script|duplicate\([^)]*\))\t([^\t]+)\t', text, re.M)
            if (x, y) != ('1', '1')}


def engine(name, header):
    """A number the map server has in that header's text."""
    return int(re.search(rf'{name} = (\d+);', header)[1])


def near(at, cells, steps):
    """Whether a player can stand within so many cells of the spot."""
    return any((at[0] + dx, at[1] + dy) in steps for dx in range(-cells, cells + 1) for dy in range(-cells, cells + 1))


def nearest(spots):
    """The steps between the two closest of the spots."""
    return min(max(abs(x - to_x), abs(y - to_y)) for (x, y), (to_x, to_y) in combinations(spots, 2))


def said(text):
    """A script's text without its colors, quotes and line breaks in the source."""
    return re.sub(r'\^[0-9A-Fa-f]{6}', '', re.sub(r'"\s*\+\s*"', '', re.sub(r'"\s*\n\s*"', '', text)))


class LooseRootsTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_and_boss(self):
        for name, at in ((MAP, (60, 286)), (HUB, (80, 74))):
            found = reachable(name, at)
            spots = set(places(name).values()) | {(int(x), int(y)) for x, y in re.findall(
                rf'^{name},(\d+),(\d+),(?:0\twarp|0,0\tboss_monster)', ACT, re.M)}
            self.assertGreater(len(spots), 20)
            self.assertEqual([spot for spot in spots if not any(
                (spot[0] + dx, spot[1] + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [], name)

    def test_talkers_should_stand_clear_of_the_spawns_when_given_every_box(self):
        boxes = [tuple(map(int, box)) for box in
                 re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster', ACT, re.M)]
        # A snare and a root's end are where creatures walk; whoever talks isn't.
        for who, (x, y) in places(MAP).items():
            if who.startswith(('Waypoint', 'Egg')):
                self.assertEqual([box for box in boxes if abs(x - box[0]) < box[2] + CLEAR
                                  and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_root_knotters_should_be_a_screen_apart_when_given_every_box(self):
        self.assertGreaterEqual(nearest([(int(x), int(y)) for x, y in re.findall(
            rf'^{MAP},(\d+),(\d+),\d+,\d+\tmonster\tRoot Knotter\t', ACT, re.M)]), SCREEN)

    def test_kill_hook_should_run_when_given_the_hook_list(self):
        self.assertIn('"F_LooseKill"', HOOKS)

    def test_monsters_should_be_unfinished_when_given_what_first_touch_reads(self):
        mobs = {mob['Id']: mob for mob in
                yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
        self.assertEqual([foe for foe in FOES if not mobs[foe].get('Unfinished')], [])
        for low, high in re.findall(r'UMOB_MOBID\] < (\d+) \|\| .@mob\[UMOB_MOBID\] > (\d+)', SCRIPT):
            self.assertTrue(int(low) <= FOES[0] and int(high) >= FOES[-1], (low, high))

    def test_nest_snares_should_be_inside_the_nest_when_given_the_boss_fight(self):
        x, y, reach = (number(f'.{name}', SCRIPT.split('BeakFight')[2]) for name in ('X', 'Y', 'Range'))
        near = [who for who, at in places(MAP).items() if who.startswith('Root Snare')
                and max(abs(at[0] - x), abs(at[1] - y)) <= reach]
        self.assertEqual([int(who.split('#sn')[1]) for who in near], list(range(number('.Nest', SCRIPT), 28)))

    def test_selvage_should_show_what_it_grew_when_given_every_name_in_the_list(self):
        grown = re.findall(r'"([^"]+)"', re.search(r'setarray \$@Grown\$, (.*?);', SCRIPT, re.S)[1])
        self.assertEqual(len(grown), len(numbers('$@GrownBit', SCRIPT)))
        there = places(HUB, SCRIPT + ''.join((NPC / f'{name}.txt').read_text(encoding='utf-8')
                                             for name in ('standing_sea', 'tarry', 'splash', 'backwater', 'last_second')))
        self.assertEqual([name for name in grown if name not in there], [])

    def test_christmas_should_have_its_own_slot_when_given_the_unmades(self):
        christmas = (NPC / 'christmas.txt').read_text(encoding='utf-8')
        self.assertIn('$@A9Maps$', christmas)
        self.assertNotIn('$@A6', christmas)

    def test_guides_should_give_the_scripts_numbers_when_given_the_guide_and_the_walkthrough(self):
        guide, page = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{file}.md').read_text(encoding='utf-8'))
                       for file in ('guides/unmade', 'wiki/unmade'))
        kills, reach, rest, again = (number(name, SCRIPT) for name in ('$@OutwardKills', '.Reach', '.Rest', '.NestRest'))
        self.assertIn(f'defeat {kills} creatures that you touched first, and {kills} that something else did', page)
        self.assertIn(f'untouched within {reach} cells. A snare is ready again after {rest} seconds', guide)
        self.assertIn(f'Those four snares take {again} seconds', guide)
        self.assertIn(f'That snare then needs {again} seconds', page)
        self.assertIn(f"At the {number('.Knocks', SCRIPT)}th knock", page)
        packs, price, stones = (number(name, SCRIPT) for name in ('.Packs', '.Price', '.Stones'))
        self.assertIn(f'sells {packs} Handfuls of Gravel for {price:,} zeny, and trades a Stitched Feather for {stones} '
                      'Selvage', guide)
        marks = numbers('.Mark', SCRIPT.split('BeakFight')[2])[:3]
        self.assertIn('At {}%, {}% and {}% HP'.format(*marks), guide)
        for who, at in places(MAP).items():
            if who.startswith("Root's End"):
                self.assertIn('At {}, {} '.format(*at), page)

    def test_quest_log_should_keep_what_embla_says_when_given_her_lesson(self):
        text = (ROOT / 'deploy/client/quests.lua').read_bytes().decode('cp949')
        entry = re.search(r'\[97067\] = \{(.*?)\n\t\}', text, re.S)[1]
        facts = ['It hardens against the first thing that touches it.', 'about a sixth off your damage', "it's a third."]
        for fact in facts:
            with self.subTest(fact=fact):
                self.assertIn(fact, said(SCRIPT))
                self.assertIn(fact, said(entry))
