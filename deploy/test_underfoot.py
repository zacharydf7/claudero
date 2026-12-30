"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import math
import re
import unittest
from itertools import combinations
from pathlib import Path

import yaml

from test_clues import lines
from test_folio import far
from test_forge import number, numbers
from test_long_desk import strings
from test_loose_roots import CLEAR, nearest, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
UNDER, VACANCY, ACT, TOMBS = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                              for name in ('underfoot', 'vacancy', 'act6', 'tombs'))
SOURCE = {name: int(value) for file in ('thread', 'bolt', 'followed', 'mob') for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / f'src/map/{file}.hpp').read_text(encoding='utf-8'))}
MAP = 'a6_under'
ARRIVAL = (32, 238)
SOCK, BUNNY, PINS, RUMMAGER, CHANGE, LOOSE_END = range(31928, 31934)
LANDING, LOST, CRADLE, _, FIGHT = re.split(
    "//===== (?:What Did He Lose|Cat's Cradle|The Other Sock|The Loose End)", UNDER)
WORK = VACANCY[VACANCY.index('//===== What lives here'):]
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
THINGS = places(MAP, UNDER + ACT)
HOLES = [tuple(map(int, at)) for at in re.findall(r'mobhole getarg\(0\),(\d+),(\d+);', UNDER)]
NEEDLES = list(zip(numbers('.NX', FIGHT), numbers('.NY', FIGHT)))
BOSS = number('.X', FIGHT), number('.Y', FIGHT)
PIN_CELLS = list(zip(numbers('.X[1]', CRADLE), numbers('.Y[1]', CRADLE)))


def crosses(a, b, c, d):
    """Whether the lines from a to b and from c to d meet, for lines that don't share an end."""
    def side(p, q, r):
        turn = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return (turn > 0) - (turn < 0)
    return side(a, b, c) != side(a, b, d) and side(c, d, a) != side(c, d, b)


class UnderfootTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        # Pins, and the things in the dust, are part of the map, and players click them from beside them.
        self.assertEqual([who for who, (x, y) in THINGS.items()
                          if not any((x + i, y + j) in found for i in range(-2, 3) for j in range(-2, 3))], [])
        self.assertGreater(len(BOXES), 220)
        self.assertEqual([at for at in (*(box[:2] for box in BOXES), *HOLES, *NEEDLES, BOSS) if at not in found], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who in ('Keepers#a6', 'Finders#a6', 'Fidget#a6', 'Weepers#a6', 'Waypoint#514'):
            x, y = THINGS[who]
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_lost_things_should_be_told_apart_when_a_player_looks_at_them(self):
        """One of them is his, and it's the only one with the holes that Toggle has told them about."""
        what, short, no = (strings(name, LOST) for name in ('.What$', '.Short$', '.No$'))
        spots = [at for who, at in THINGS.items() if who.startswith('Something in the Dust#lt')]
        his = number('.His', LOST)
        self.assertEqual([len(texts) for texts in (what, short, no, spots)], [14] * 4)
        self.assertEqual(len(set(short)), 14)
        self.assertEqual([i for i, text in enumerate(what) if 'four holes' in text], [his])
        self.assertEqual([i for i, text in enumerate(no) if not text], [his])
        self.assertGreater(nearest(spots), 30)

    def test_pins_should_stand_in_a_grid_when_given_the_map(self):
        """The script takes the length of a line from their columns, their rows and .Gap."""
        gap = number('.Gap', CRADLE)
        self.assertEqual([THINGS[f'Pin#pn{i}'] for i in range(1, 10)], PIN_CELLS)
        x, y = PIN_CELLS[0]
        for at, column, row in zip(PIN_CELLS, numbers('.Column[1]', CRADLE), numbers('.Row[1]', CRADLE)):
            self.assertLessEqual(far(at, (x + column * gap, y - row * gap)), 1)

    def test_cradle_should_hold_when_the_walkthroughs_way_is_taken(self):
        [way] = re.findall(r'\*\*(\d(?: \d){9})\*\*', page('wiki/underfoot'))
        pins = [divmod(int(n) - 1, 3) for n in way.split()]
        threads = list(zip(pins, pins[1:]))
        self.assertEqual((len(set(pins)), pins[0]), (9, pins[-1]))
        for a, b in threads:
            self.assertTrue((a[0] - b[0]) % 2 or (a[1] - b[1]) % 2, 'a pin in the way')
        for (i, one), (j, other) in combinations(enumerate(threads), 2):
            if j - i not in (1, 8):
                self.assertFalse(crosses(*one, *other), (one, other))
        long = number('.Gap', CRADLE) * sum(math.dist(a, b) for a, b in threads)
        self.assertLessEqual(long, number('.Long', CRADLE))

    def test_needles_should_be_in_reach_when_she_throws_a_line(self):
        """From anywhere on her floor the second nearest is within the seven seconds that a line gives: the nearest is
        blunt when it has cut the line before."""
        reach = number('.Range', FIGHT)
        for x in range(BOSS[0] - reach, BOSS[0] + reach + 1):
            for y in range(BOSS[1] - reach, BOSS[1] + reach + 1):
                self.assertLess(sorted(far((x, y), needle) for needle in NEEDLES)[1] * .15, 6)
        self.assertGreater(nearest(NEEDLES), 2 * number('.Cuts', FIGHT))

    def test_socks_should_have_something_to_swap_with_when_they_spawn(self):
        socks = [box for box in BOXES if box[4] == SOCK]
        self.assertGreater(len(socks), 30)
        for sock in socks:
            self.assertTrue(any(box[4] != SOCK and far(sock, box) <= SOURCE['FOLLOWED_CALL'] for box in BOXES), sock)

    def test_thieves_should_have_a_run_to_make_when_they_spawn(self):
        for box in BOXES:
            if box[4] == RUMMAGER:
                run = min(far(box, hole) for hole in HOLES)
                self.assertTrue(10 < run < 100, box)

    def test_quest_marks_should_come_back_when_a_player_comes_back_to_the_map(self):
        loads = LOST[LOST.index('OnPCLoadMapEvent:'):].partition('end;')[0]
        for marks in ('F_LostMarks', 'F_SockMarks'):
            self.assertIn(f'callfunc "{marks}"', loads)

    def test_socks_whereabouts_should_be_in_the_quest_log_when_somebody_has_let_them_slip(self):
        for i, who in enumerate(('Finders', 'Keepers', 'Fidget')):
            self.assertIn(who, ' '.join(lines(97099 + i)))
        self.assertIn('slipper', ' '.join(lines(97102)))
        self.assertRegex(UNDER, r'completequest 99016;\n[^\n]*\n\tfor \(\.@k = 0; \.@k < 4; \.@k\+\+\)\n'
                                r'\t\tcallfunc "F_ClueNotes", 97099 \+ \.@k, false;')

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/underfoot')
        [cost] = re.findall(rf'\.Cost{LOOSE_END}, 60826, (\d+)', TOMBS)
        [(delay, spread)] = [tuple(map(int, found)) for found in
                             re.findall(rf'\tboss_monster\t[^\t]+\t{LOOSE_END},1,(\d+),(\d+)', ACT)]
        hold, lasts = map(int, re.search(r'looseend\((\d+), (\d+)\)', LANDING).groups())
        for told in (f"it's in your hand for {hold // 1000} seconds", f'Then it holds for {lasts // 1000} seconds',
                     f'takes {SOURCE["THREAD_SHARE"]}% of the same hit',
                     f'back {int(re.search(r"OnTimer(\d+):", LANDING)[1]) // 1000} seconds later',
                     f'out of {number(".Lint", LANDING)} Ball of Lint',
                     f'one every {SOURCE["BOLT_SPILLS"] / 1000} seconds, and {SOURCE["BOLT_PURSE"]} in all',
                     f"It's gone {SOURCE['BOLT_ROLLS'] // 1000} seconds after the first hit",
                     f'There are only {number(".Long", CRADLE)} cells of it. The pins are {number(".Gap", CRADLE)} '
                     f'cells apart', f'costs you {MOBS[PINS]["Pricks"]}% of your Max HP',
                     f'and beyond, up to {number(".Thrust", WORK)} cells away, for {number(".Thrusted", WORK)}% of '
                     f'their HP',
                     f'repeats every {number(".Cycle", FIGHT)} seconds',
                     f'Get within {number(".Cuts", FIGHT)} cells of one of the four needles within 7 seconds',
                     f'next to her for {number(".Reeled", FIGHT)}% of your HP',
                     f'within {number(".Slam", FIGHT)} cells of herself, for another {number(".Slammed", FIGHT)}%',
                     f'For {number(".TiedFor", FIGHT) // 1000} seconds she takes half damage',
                     'At {}% and {}%'.format(*numbers('.Mark', FIGHT)),
                     f'once {number(".StageFor", FIGHT)} seconds have passed since the fight started',
                     f'For {cost} Ball of Lint her gravestone', f'{MOBS[LOOSE_END]["Hp"]:,} HP',
                     f'comes back {delay // 60000} to {(delay + spread) // 60000} minutes'):
            self.assertIn(told, walk)
        self.assertEqual(number('.Wound', FIGHT), 50)
        for mob_id in range(SOCK, LOOSE_END + 1):
            self.assertIn('| {Name} | {Level} |'.format(**MOBS[mob_id]), walk)
        for at in (*(THINGS[who] for who in ('Finders#a6', 'Fidget#a6', 'Weepers#a6', 'The Other Sock#a6',
                                             f'Something in the Dust#lt{number(".His", LOST)}')),
                   *HOLES, *NEEDLES, BOSS):
            self.assertIn('{}, {}'.format(*at), walk)

    def test_guide_should_give_the_scripts_numbers_when_given_the_page(self):
        guide = page('guides/vacancy')
        for told in (f'makes one out of {number(".Lint", LANDING)} Ball of Lint',
                     f'up to {SOURCE["BOLT_PURSE"]}, and {SOURCE["BOLT_ROLLS"] // 1000} seconds after the first one',
                     f'for {MOBS[PINS]["Pricks"]}% of your Max HP',
                     f'reels you in for {number(".Reeled", FIGHT)}% of your HP, and comes down on everybody near her '
                     f'for another {number(".Slammed", FIGHT)}%'):
            self.assertIn(told, guide)


if __name__ == '__main__':
    unittest.main()
