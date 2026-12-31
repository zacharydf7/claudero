"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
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
MILL, ACT, TOMBS = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in ('hammermill', 'act6', 'tombs'))
SOURCE = {name: int(value) for file in ('struck', 'current') for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / f'src/map/{file}.hpp').read_text(encoding='utf-8'))}
MAP = 'a6_mill'
ARRIVAL = (176, 312)
GRIST, DOUGH, CROAKER, PINCH, OX, FENJA, MENJA = range(31968, 31975)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
THINGS = places(MAP, MILL + ACT)
CLUES = ('Scales#ml', 'Tally#ml', 'Footprints#ml', 'Chewed Hole#ml', 'Empty Sack#ml')
IRONS = [f'{thing}#{side}' for thing in ('Feeding Stone', 'The Pool') for side in 'nes']
SPAWNS = [(int(x), int(y), int(mob), int(n)) for x, y, mob, n in
          re.findall(rf'^{MAP},(\d+),(\d+),\d+,\d+\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
RACE = [tuple(map(int, band.split(','))) for band in re.findall(r'setcurrent strnpcinfo\(4\), ([\d, -]+);', MILL)]
FIGHT = MILL[MILL.index('//===== Fenja and Menja ='):]
HAMMERS = [*zip(*(numbers(name, MILL) for name in ('.X', '.Y')), ((1, 0), (0, -1), (-1, 0)))]
GROUND = reachable(MAP, ARRIVAL)
WALK = 150    # an unhurried player's milliseconds for a cell


def band(at):
    """The band of the race that a cell lies in."""
    return next((it for it in RACE if it[0] <= at[0] <= it[2] and it[1] <= at[1] <= it[3]), None)


def bed(at):
    """The hammer that a cell lies under."""
    return next((k for k, (x, y, _) in enumerate(HAMMERS) if far((x, y), at) <= number('.Cells', MILL)), None)


def carried(at):
    """Where the water takes something from a cell, along a wall where there is one, as path_blownpos does."""
    _, _, _, _, dx, dy, cells, _ = band(at)
    for _ in range(cells):
        at = next((to for to in ((at[0] + dx, at[1] + dy), (at[0] + dx, at[1]), (at[0], at[1] + dy)) if to in GROUND), at)
    return at


class HammermillTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        self.assertEqual([who for who, (x, y) in THINGS.items() if who != 'MillRace'
                          and not any((x + i, y + j) in GROUND for i in range(-2, 3) for j in range(-2, 3))], [])
        self.assertEqual([(x, y) for x, y, *_ in SPAWNS if (x, y) not in GROUND], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who in ('One More#ml', 'Hob Groat#ml', 'Waypoint#518', *CLUES, *IRONS):
            self.assertGreater(min(far(THINGS[who], (x, y)) for x, y, *_ in SPAWNS), 4 + CLEAR, who)

    def test_packs_should_live_on_dry_ground_when_given_the_spawns(self):
        """They come back up to 3 cells from the middle of their pack."""
        self.assertEqual([(x, y) for x, y, *_ in SPAWNS if any(
            band((x + i, y + j)) and (x + i, y + j) in GROUND for i in range(-3, 4) for j in range(-3, 4))], [])

    def test_packs_should_have_friends_for_a_blow_to_land_on_when_given_the_spawns(self):
        packs = Counter()
        for x, y, _, n in SPAWNS:
            packs[x, y] += n
        self.assertGreater(len(packs), 90)
        self.assertGreater(min(packs.values()), 2)

    def test_race_should_carry_whatever_is_in_it_to_the_pond_when_it_gets_in_at_the_sluice(self):
        """The water only stands still in the hammers' beds, and each blow washes on from there."""
        x0, y0, _, y1, *_ = RACE[0]
        for y in range(y0, y1 + 1):
            at, under = (x0, y), []
            with self.subTest(at):
                while (k := bed(at)) is not None or band(at):
                    if k is None:
                        at = carried(at)
                        continue
                    under.append(k)
                    (dx, dy), out = HAMMERS[k][2], number('.Out', MILL)
                    at = at[0] + dx * out, at[1] + dy * out
                    self.assertIn(at, GROUND)
                self.assertEqual(under, [0, 1, 2])

    def test_hammers_should_be_past_the_stepping_stones_when_somebody_comes_down_the_chute(self):
        """The chute's walls have a gap there, one on each side, and whoever sees the mark has the time to climb out."""
        cells = number('.Cells', MILL)
        for x, y, (dx, dy) in HAMMERS:
            before = band((x - dx * (cells + 2), y - dy * (cells + 2)))
            self.assertEqual((before[4:6], before[6]), ((dx, dy), 1), (x, y))
            x0, y0, x1, y1 = before[:4]
            for beside in ([(at, y0 - 1) for at in range(x0, x1 + 1)], [(at, y1 + 1) for at in range(x0, x1 + 1)]) \
                    if dx else ([(x0 - 1, at) for at in range(y0, y1 + 1)], [(x1 + 1, at) for at in range(y0, y1 + 1)]):
                self.assertGreater(len(GROUND.intersection(beside)), 2, (x, y))
            wide, long = (y1 - y0 + 1, x1 - x0 + 1) if dx else (x1 - x0 + 1, y1 - y0 + 1)
            out = (wide // 2 + 1) * WALK    # from the middle of the race onto the bank
            self.assertLess(out, number('.Warns', MILL))
            self.assertLess(out / (before[7] * SOURCE['CURRENT_BEAT']) * before[6], long)

    def test_blows_should_be_avoidable_when_somebody_walks_out_at_once(self):
        [(alone, both)] = re.findall(r'getarg\(0\) \? (\d+) : (\d+), \.Hurts', FIGHT)
        [(cells, warns)] = re.findall(r'\.@x, \.@y, (\d+), (\d+), \.Hurts', FIGHT)
        for cells, warns in ((int(cells), int(warns)), (2, int(both)), (2, int(alone))):
            self.assertLess((cells + 1) * WALK * 1.5, warns)

    def test_monsters_should_each_have_their_own_way_with_the_water_when_given_who_lives_here(self):
        self.assertEqual([MOBS[mob].get('Current') for mob in range(GRIST, MENJA + 1)],
                         ['Light', 'Swells', 'Reels', 'Grips', 'Wades', 'Wades', 'Wades'])

    def test_iron_should_need_its_hammers_in_order_when_given_the_steps(self):
        pieces, hammers = numbers('$@IronPiece', MILL), numbers('$@IronHammer', MILL)
        self.assertEqual([*zip(pieces, hammers)], [(0, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)])
        self.assertEqual([*(pieces.index(piece) for piece in range(3)), len(pieces)], numbers('$@IronFirst', MILL))
        self.assertEqual(len(re.findall(r'\.@no\$,\n(.*?);', MILL, re.S)[0].split('",')), 9)

    def test_marks_should_come_back_when_a_player_comes_back_to_the_map(self):
        self.assertIn('callfunc "F_MillMarks"', MILL[MILL.index('OnPCLoadMapEvent:'):].partition('\n}')[0])

    def test_sisters_should_both_live_here_when_looked_up(self):
        """Only Menja has a spawn line. SCRIPT_BOSSES (deploy/bestiary/build.py) has the other."""
        maps = {mob['id']: mob['maps'] for mob in json.loads(
            (ROOT / 'portal/src/bestiary.json').read_text(encoding='utf-8'))['monsters']}
        self.assertEqual((maps[FENJA], maps[MENJA]), ([MAP], [MAP]))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/hammermill')
        [cost] = re.findall(rf'\.Cost{MENJA}, 60853, (\d+)', TOMBS)
        [(delay, spread)] = [tuple(map(int, found)) for found in
                             re.findall(rf'\tboss_monster\t[^\t]+\t{MENJA},1,(\d+),(\d+)', ACT)]
        for told in (f"It takes {SOURCE['HALLMARK_HURTS']}% of your", f"is Struck for {SOURCE['STRUCK_LASTS'] // 1000} seconds",
                     f"{SOURCE['STRUCK_EXP']}% more EXP", f"Pulls you up to {SOURCE['DRIFT_REEL_CELLS']} cells closer",
                     f"hold you where you are for {SOURCE['DRIFT_GRIP_LASTS'] // 1000} seconds",
                     f"from up to {MOBS[CROAKER]['AttackRange']} cells away",
                     f'for {number(".Flour", MILL)} Bolted Flour. Pour it out',
                     f"for {SOURCE['CURRENT_POUR_LASTS'] // 1000} seconds water runs",
                     f"{SOURCE['CURRENT_POUR_WIDE'] * 2 + 1} cells wide and {SOURCE['CURRENT_POUR_LONG']} long",
                     f"Each has {MOBS[MENJA]['Hp']:,} HP", f'{delay // 60000} to {(delay + spread) // 60000} minutes after Menja',
                     f'For {cost} Bolted Flour her gravestone', f'It takes {number(".Hurts", FIGHT)}% of your Max HP',
                     f'At {number(".Kneels", FIGHT)}% of her HP a sister sits down',
                     f'within {number(".Pulls", FIGHT)} seconds, she pulls her sister up again, with '
                     f'{number(".Back", FIGHT)}% of her HP'):
            self.assertIn(told, walk)
        for mob_id in range(GRIST, MENJA + 1):
            self.assertIn('| {Name} | {Level} |'.format(**MOBS[mob_id]), walk)
        for who in ('One More#ml', 'Hob Groat#ml', 'Waypoint#518', *CLUES, *IRONS):
            self.assertIn('{}, {}'.format(*THINGS[who]), walk, who)


if __name__ == '__main__':
    unittest.main()
