"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from test_forge import number
from test_loose_roots import CLEAR, places, said
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SCRIPT, ACT, HOOKS, ROOTS = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                             for name in ('two_vales', 'act6', 'killhook', 'loose_roots'))
MAPS = ('a6_vale1', 'a6_vale2')
ARRIVAL = (155, 25)
FOES = range(31766, 31776)


def page(name):
    return re.sub(r'\s+', ' ', (ROOT / f'portal/src/{name}.md').read_text(encoding='utf-8'))


def warps(name):
    """That map's warps as (x, y) to (map, x, y)."""
    return {(int(x), int(y)): (to, int(tx), int(ty)) for x, y, to, tx, ty in re.findall(
        rf'^{name},(\d+),(\d+),0\twarp\t\S+\t\d,\d,(\w+),(\d+),(\d+)', SCRIPT + ACT, re.M)}


class TwoValesTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_and_boss(self):
        for name in MAPS:
            found = reachable(name, ARRIVAL)
            spots = set(places(name, SCRIPT + ACT).values()) | set(warps(name)) | {
                (int(x), int(y)) for x, y in re.findall(r'^\w+,(\d+),(\d+),0,0\tboss_monster\tTwain', ACT, re.M)}
            self.assertGreater(len(spots), 20)
            self.assertEqual([spot for spot in spots if not any(
                (spot[0] + dx, spot[1] + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [], name)

    def test_talkers_should_stand_clear_of_the_spawns_when_given_every_box(self):
        for name in MAPS:
            boxes = [tuple(map(int, box)) for box in
                     re.findall(rf'^{name},(\d+),(\d+),(\d+),(\d+)\tmonster', ACT, re.M)]
            self.assertGreater(len(boxes), 30)
            for who, (x, y) in places(name, SCRIPT + ACT).items():
                self.assertEqual([box for box in boxes if abs(x - box[0]) < box[2] + CLEAR
                                  and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_seams_should_lead_to_the_same_spot_when_given_both_vales(self):
        day, dusk = ({at: to for at, to in warps(name).items() if to[0] in MAPS} for name in MAPS)
        self.assertEqual(set(day), set(dusk))
        self.assertEqual(len(day), 8)
        for other, seams in ((MAPS[1], day), (MAPS[0], dusk)):
            found = reachable(other, ARRIVAL)
            for (x, y), to in seams.items():
                self.assertEqual(to, (other, x, y - 4))
                self.assertIn((x, y - 4), found)

    def test_crossings_should_land_beside_their_other_end_when_given_all_twelve(self):
        ends = {who.split('#cr')[1]: (name, at) for name in MAPS
                for who, at in places(name, SCRIPT).items() if '#cr' in who}
        beside = [int(step) for step in re.search(r'setarray \.Beside, (.*?);', SCRIPT)[1].split(',')]
        self.assertEqual(len(ends), len(beside))
        for key, (name, (x, y)) in ends.items():
            with self.subTest(end=key):
                self.assertEqual(name, ends[key[0] + '0'][0])
                step = beside[int(key[0]) * 2 + int(key[1])]
                self.assertGreater(abs(step), 2, 'a landing inside its own touch area would bounce')
                self.assertIn((x, y + step), reachable(name, ARRIVAL))

    def test_way_should_open_a_crossing_in_the_other_vale_when_given_all_six(self):
        for name, other in (MAPS, MAPS[::-1]):
            ways = {who.split('#way')[1] for who in places(name, SCRIPT) if '#way' in who}
            crossings = {who.split('#cr')[1][0] for who in places(other, SCRIPT) if '#cr' in who}
            self.assertEqual(len(ways), 3)
            self.assertEqual(ways, crossings)

    def test_monsters_should_soften_when_given_the_ids_first_touch_and_copies_use(self):
        mobs = {mob['Id']: mob for mob in
                yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
        self.assertEqual([foe for foe in FOES if not mobs[foe].get('Unfinished')], [])
        [high] = re.findall(r'UMOB_MOBID\] > (\d+)', ROOTS)
        self.assertGreaterEqual(int(high), FOES[-1])
        self.assertEqual((number('.Mob', SCRIPT), number('.Dusk', SCRIPT)), tuple(FOES)[-2:])
        self.assertIn(f'getarg(0) < {FOES[0]} || getarg(0) > {FOES[-3]}', SCRIPT)
        self.assertFalse({'BaseExp', 'Drops'} & {key for key, value in mobs[FOES[-1]].items() if value})
        self.assertIn('"F_ValeKill"', HOOKS)

    def test_quest_log_should_keep_the_clues_when_given_the_traces_and_the_stones(self):
        text = (ROOT / 'deploy/client/quests.lua').read_bytes().decode('cp949')
        log = {quest: said(re.search(rf'\[{quest}\] = \{{(.*?)\n\t\}}', text, re.S)[1]).replace('\\"', '"')
               for quest in range(97068, 97072)}
        stones = re.findall(r'"([^"]+)"', re.search(r'setarray \.Says\$, (.*?);', SCRIPT, re.S)[1])
        for k, half in enumerate(stones):
            self.assertIn(f'"{half}"', log[97068 + k % 3])
        traces = re.search(r'-\tscript\tTrace\t.*?setarray \.See\$,(.*?);\n\tend;', SCRIPT, re.S)[1]
        for seen in re.findall(r'\^777777(.*?)\^000000', re.sub(r'" \+\s*"', '', traces), re.S):
            self.assertIn(seen.replace('\\"', '"'), log[97071])

    def test_guides_should_give_the_scripts_numbers_when_given_the_guide_and_the_walkthrough(self):
        guide, walk = page('guides/unmade'), page('wiki/vales')
        copies, beads = number('$@ValeCopies', SCRIPT), number('$@WayBeads', SCRIPT)
        self.assertIn(f'Up to {copies} wait on each side', guide)
        self.assertIn(f'Up to {copies} wait on each side', walk)
        self.assertIn(f'at a cost of {beads} beads from the other', guide)
        self.assertEqual(walk.count(f'| {beads} Beads of '), 6)
        over, cycle, miss = (number(f'.{name}', SCRIPT) for name in ('Over', 'Cycle', 'Miss'))
        self.assertIn(f'At {over}% HP it goes over to the dusk', guide)
        self.assertIn(f'until it\'s at {over}% HP', walk)
        self.assertIn(f'Every {cycle} seconds it raises a hand', walk)
        for text in (guide, walk):
            self.assertRegex(text, f'(MRES|soft) for {miss} seconds')
        stall = ROOTS.split('Empty Stall#gr\t')[1]
        self.assertIn(f"trades Half a Shadow for {number('.Stones', stall)} Selvage", walk)

    def test_walkthrough_should_give_every_place_when_given_the_ways_traces_stones_and_odd_things(self):
        walk = page('wiki/vales')
        listed = {who: at for name in MAPS for who, at in places(name, SCRIPT).items()
                  if re.search(r'#(way|cr|tr|ms|od)\d', who)}
        self.assertEqual(len(listed), 6 + 12 + 4 + 6 + 12)
        self.assertEqual([who for who, (x, y) in listed.items() if f'{x}, {y}' not in walk], [])


if __name__ == '__main__':
    unittest.main()
