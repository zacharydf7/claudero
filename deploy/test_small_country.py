"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import Counter
from pathlib import Path

import yaml

from test_folio import far
from test_forge import number, numbers
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SMALL, ACT, TOMBS = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in ('small_country', 'act6', 'tombs'))
SOURCE = {name: int(value) for file in ('scenery', 'toys', 'struck') for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / f'src/map/{file}.hpp').read_text(encoding='utf-8'))}
MAP = 'a6_small'
STUFFING, SOLDIER, BALL, CITIZEN, RAT, MOUSER = range(31978, 31984)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
THINGS = places(MAP, SMALL + ACT)
PIECES = {(int(x), int(y)): (name, int(kind), int(look)) for x, y, name, kind, look in re.findall(
    rf'^{MAP},(\d+),(\d+),4\tduplicate\(SmallPiece\)\t(\w+)#(\d)-\d+\t(\d+)$', SMALL, re.M)}
SCENES = ('Tiny Wolf#k0', 'Tiny Captain#k1', 'Tiny Smith#k2', 'Tiny Girl#k3', 'Tiny Desk#k4')
# What each scene goes by, and how it stands up for a 1, as wolfrun_hills, cloudbreak_coil, forges_heart, last_second and
# inkwell.txt keep it
LEFT = [('WolfChoice', "The wolf's up, and on her way out"), ('A5Side', 'The giants come'),
        ('A5Queen', "The raven's out where she can see it"), ('A6Liv', "She's off to light the lamps"),
        ('#A6Pen', "She's holding the pen")]
PEOPLE = ('Mind Your Feet#sc', 'Harbard#sc', 'Tuppence#sc', 'Farthing#sc', 'Tiny Door#p0', 'Tiny Door#p1', 'Waypoint#519')
SPAWNS = [(int(x), int(y), int(mob), int(n)) for x, y, mob, n in
          re.findall(rf'^{MAP},(\d+),(\d+),\d,\d\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
FIGHT = SMALL[SMALL.index('//===== Mouser ='):]
RING = tuple(number(name, FIGHT) for name in ('.X', '.Y'))
GROUND = reachable(MAP, (22, 200))


class SmallCountryTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        self.assertEqual([who for who, (x, y) in THINGS.items() if (x, y) not in GROUND], [])
        self.assertEqual([at for at in PIECES if at not in GROUND], [])
        self.assertEqual([(x, y) for x, y, *_ in SPAWNS if any(
            (x + i, y + j) not in GROUND for i in range(-3, 4) for j in range(-3, 4))], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who in (*SCENES, *PEOPLE):
            self.assertGreater(min(far(THINGS[who], (x, y)) for x, y, *_ in SPAWNS), 4, who)
        self.assertGreater(min(far(THINGS['Waypoint#519'], (x, y)) for x, y, *_ in SPAWNS), 4 + CLEAR)

    def test_packs_should_leave_the_ring_to_the_cat_when_given_the_spawns(self):
        packs = Counter()
        for x, y, _, n in SPAWNS:
            packs[x, y] += n
        self.assertGreater(min(far(RING, at) for at in packs), 27 - 4)
        self.assertGreater(min(packs.values()), 2)
        self.assertEqual(len(re.findall(rf'^{MAP},{RING[0]},{RING[1]},\d+,\d+\tmonster\tKickball\t{BALL},', ACT, re.M)), 1)

    def test_pieces_should_be_every_kind_with_a_look_of_its_own_when_given_the_script(self):
        kinds = {'Mountain': 1, 'Wood': 2, 'Pyramid': 3, 'Lighthouse': 4, 'Graveyard': 5}
        self.assertEqual({(name, kind, look) for name, kind, look in PIECES.values()},
                         {(name, kind, 31674 + kind * 2) for name, kind in kinds.items()})
        self.assertGreater(min(Counter(name for name, *_ in PIECES.values()).values()), 5)
        shown = {31674 + kind * 2 + up for kind in kinds.values() for up in (0, 1)}
        self.assertLessEqual(shown, set(MOBS))

    def test_soldiers_should_all_reach_each_other_when_a_line_of_them_spawns(self):
        areas = re.findall(rf'^{MAP},\d+,\d+,(\d),(\d)\tmonster\tTin Soldier\t{SOLDIER},', ACT, re.M)
        self.assertEqual(len(areas), sum(mob == SOLDIER for *_, mob, _ in SPAWNS))
        # The server moves each one's middle by up to one cell less than its area (randomize_center_cell), and then the
        # soldier by as much again. It stays there until it's attacked.
        self.assertGreaterEqual(SOURCE['TOY_NEXT'], 4 * (max(int(size) for area in areas for size in area) - 1))
        self.assertTrue(MOBS[SOLDIER]['Modes']['NoRandomWalk'])

    def test_monsters_should_each_be_a_toy_of_their_own_when_given_who_lives_here(self):
        self.assertEqual([MOBS[mob].get('Toy') for mob in range(STUFFING, MOUSER + 1)],
                         ['Colors', 'Topples', 'Flies', 'Mends', None, None])

    def test_scenes_should_stand_up_as_the_choices_were_written_down_when_given_the_script(self):
        names = re.findall(r'"(#?\w+)"', re.search(r'\$@KneeVar\$, ([^;]+);', SMALL)[1])
        firsts = re.findall(r'callfunc "F_KneeScene", \d,\n(?:\t+"[^\n]*" \+\n)*\t+"[^\n]*",\n\t+"([^"]+)", "', SMALL)
        self.assertEqual(list(zip(names, firsts)), LEFT)

    def test_marks_should_come_back_when_a_player_comes_back_to_the_map(self):
        self.assertRegex(SMALL, r'OnPCLoadMapEvent:\n\tcallfunc "F_SmallMarks";')
        self.assertIn(f'{MAP}\tmapflag\tloadevent', SMALL)

    def test_a_player_should_be_able_to_step_out_of_her_jump_and_her_mountains_when_they_are_marked(self):
        for warns in (number('.Warns', FIGHT), SOURCE['PIECE_AIMED']):
            self.assertGreater(warns, (number('.Cells', FIGHT) + 1) * 150 + 300)
        self.assertGreater(number('.Sated', FIGHT), number('.Plays', FIGHT))    # she can't be kept busy all the time

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/small-country')
        for who in (*SCENES, *PEOPLE):
            self.assertIn('%d, %d' % THINGS[who], walk, who)
        [cost] = re.findall(rf'\.Cost{MOUSER}, 60857, (\d+)', TOMBS)
        [splinters] = re.findall(r'\.Splinters = (\d+);', SMALL)
        for said in (f'For {cost} Painted Splinters', f'from {splinters} Painted Splinters', f'within {SOURCE["PIECE_THROWN"]} cells',
                     f'for {SOURCE["PIECE_STAYS"] // 1000} seconds', f'{MOBS[MOUSER]["Hp"]:,} HP', f'{SOURCE["TOY_MENDED"]}% of its HP',
                     f'plays with it for {number(".Plays", FIGHT) // 2} seconds', f'for {number(".Sated", FIGHT) // 2} seconds',
                     f'Every {number(".Jumps", FIGHT) // 2} seconds', f'one every {number(".Throws", FIGHT) // 2} seconds',
                     f'{number(".Hurts", FIGHT)}% of Max HP'):
            self.assertIn(said, walk)
        self.assertEqual(len(PIECES), 34)
        self.assertIn('There are 34 pieces', walk)


if __name__ == '__main__':
    unittest.main()
