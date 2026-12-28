"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from acts.build import lua_quests
from test_forge import number, numbers
from test_loose_roots import CLEAR, places, said
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SEA, TARRY, STILL, ACT, HOOKS, TOMBS = (
    (NPC / f'{name}.txt').read_text(encoding='utf-8')
    for name in ('standing_sea', 'tarry', 'standstill', 'act6', 'killhook', 'tombs'))
STOPPED = (ROOT / 'src/map/stopped.hpp').read_text(encoding='utf-8')
MAP = 'a6_sea'
ARRIVAL = (18, 200)
FOES = range(31866, 31871)
LANDFALL = 31871
LIVES, FIGHT = STILL[STILL.index('//===== What lives here'):], SEA[SEA.index('//===== Landfall'):]
MOBS = {mob['Id']: mob for mob in
        yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)', ACT, re.M)]
THINGS = places(MAP, SEA + TARRY + ACT)


def held(name):
    """One of src/map/stopped.hpp's constants."""
    return int(re.search(rf'\b{name} = (\d+);', STOPPED)[1])


class StandingSeaTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_sea(self):
        found = reachable(MAP, ARRIVAL)
        self.assertGreater(len(THINGS), 10)
        self.assertEqual([who for who, (x, y) in THINGS.items() if (x, y) not in found], [])
        self.assertGreater(len(BOXES), 200)
        self.assertEqual([box for box in BOXES if box[:2] not in found], [])
        [boss] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        boss = tuple(map(int, boss))
        self.assertIn(boss, found)
        self.assertEqual((number('.X', FIGHT), number('.Y', FIGHT)), boss)

    def test_talkers_should_stand_clear_of_spawns_when_given_every_one(self):
        for who, (x, y) in THINGS.items():
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_marks_should_show_the_storys_four_things_and_the_barrel_when_given_the_script(self):
        [names] = re.findall(r'setarray \.@name\$, ([^;]+);\n\t\.@left', SEA)
        self.assertEqual(set(re.findall(r'"([^"]+)"', names)), {who for who in THINGS if re.search(r'#sea\d$', who)} | {'#barrel'})
        self.assertIn('#barrel', THINGS)

    def test_landfall_should_have_his_ground_to_himself_when_given_the_other_spawns(self):
        x, y, reach = (number(name, FIGHT) for name in ('.X', '.Y', '.Range'))
        lane = [box for box in BOXES if abs(box[0] - x) <= reach and abs(box[1] - y) <= reach]
        self.assertEqual(lane, [])

    def test_markers_should_match_the_slots_when_given_what_lives_here(self):
        markers = re.findall(rf'^{MAP},1,1,0\tduplicate\(#ldstamp\)\t#ss(\d+)_(\d)\t', SEA, re.M)
        self.assertEqual(sorted((int(slot), int(part)) for slot, part in markers),
                         [(slot, part) for slot in range(number('.Slots', LIVES)) for part in range(3)])
        self.assertEqual({box[4] for box in BOXES}, set(FOES))

    def test_elites_should_go_on_for_good_when_named_early(self):
        naming = STILL[STILL.index('"F_EliteName"'):]
        # The other way around, the short guard that ends a stop would replace the lasting one
        self.assertLess(naming.index('sc_end SC_STOPPED'), naming.index('sc_start SC_GOING, INFINITE_TICK'))
        self.assertIn('"F_StillKill"', HOOKS)

    def test_landfall_should_stop_again_when_he_only_just_went_on(self):
        # He charges again before the guard that ends a stop runs out, and it would keep him from stopping
        self.assertLess(FIGHT.index('sc_end SC_GOING, .Boss'), FIGHT.index('sc_start SC_STOPPED, .StopFor'))

    def test_stop_should_end_a_walk_when_it_starts(self):
        source = (ROOT / 'src/map/status.cpp').read_text(encoding='utf-8')
        started = source.split('case SC_STOPPED:')[1].split('break;')[0]
        self.assertIn('unit_stop_walking(', started)

    def test_quest_log_should_keep_each_letter_when_given_the_bottles(self):
        letters = re.split(r'case \d:|default:', said(SEA[SEA.index('F_BottleLetter\t{'):]))[1:6]
        for quest, letter in zip(range(97073, 97078), letters, strict=True):
            lines = [line.replace('\\"', '') for line in re.findall(r'mes (.*?);\n', letter)]
            self.assertEqual(len(lines), 2, quest)
            self.assertEqual([line for line in lines if line.strip('"') not in lua_quests()[quest][0]], [])

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/standstill')
        [cost] = re.findall(rf'\.Cost{LANDFALL}, 60778, (\d+)', TOMBS)
        for told in (f'Have {number("$@SlackStops", STILL)} creatures stopped', f'Let {number("$@SlackPiles", STILL)} fall',
                     f'from level {number(".Level", STILL)}', f'for {number(".Stones", STILL)} Standstill Tempering Stones',
                     f'About every {number(".Every", LIVES)} seconds', f'within {number(".Reach", LIVES)} cells',
                     f'does {number(".Hauled", LIVES)}% of their HP', f'for {number(".Trampled", LIVES)}% of your HP',
                     f'within {number(".Deep", LIVES)} cells of that is stopped',
                     f'Every {number(".Cycle", FIGHT)} seconds', f'line loses {number(".Ridden", FIGHT)}% of their HP',
                     f'he stops for {number(".StopFor", FIGHT)} seconds',
                     f'within {number(".Stamp", FIGHT)} cells loses {number(".Stamped", FIGHT)}% of their HP',
                     f'calls {number(".Brood", FIGHT)} small Whitecaps',
                     f'in the first {number(".StageFor", FIGHT)} seconds',
                     f'At {numbers(".Mark", FIGHT)[0]}% and {numbers(".Mark", FIGHT)[1]}% of his HP',
                     f'For {cost} Still Water, his gravestone', f'{MOBS[LANDFALL]["Hp"]:,} HP'):
            self.assertIn(told, walk)
        for foe in FOES:
            self.assertIn(f'| {MOBS[foe]["Name"]} | {MOBS[foe]["Level"]} |', walk)
        self.assertEqual([who for who, (x, y) in THINGS.items() if not who.startswith('#')
                          and f'{x}, {y}' not in walk], [])

    def test_guide_should_give_the_servers_numbers_when_given_the_page(self):
        guide = page('guides/standstill')
        for told in (f'{re.search(rf"{MAP}.mapflag.standstill.([0-9]+)", SEA)[1]} cells of you stops too',
                     f'for up to {held("STOPPED_HOLD") // 1000} seconds', f'gives {held("STOPPED_EXP")}% more EXP',
                     f"can't stop it again for {held('STOPPED_GOING') // 1000} seconds",
                     f'within {number("$@EarlyReach", STILL)} cells of it stops for {number("$@EarlyStop", STILL) // 1000} '
                     'seconds'):
            self.assertIn(told, guide)
        self.assertEqual((held('STOPPED_STILL'), held('STOPPED_PLAYER')), (500, 50))   # "half a second", "half of it"


if __name__ == '__main__':
    unittest.main()
