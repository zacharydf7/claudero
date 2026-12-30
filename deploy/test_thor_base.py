"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))
from stars.build import map_cells, walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import places  # noqa: E402
from test_raising_ground import page, spots  # noqa: E402

SCRIPT = (ROOT / 'npc/custom/thor_base.txt').read_text(encoding='utf-8')
MAP = '1@tcamp'
NPCS = places(MAP, SCRIPT)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
GENERAL = MOBS[number('.General', SCRIPT)]
ENTER = next(instance['Enter'] for instance in yaml.safe_load(
    (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8'))['Body'] if instance['Enter']['Map'] == MAP)
OPEN = walk_steps(MAP, (ENTER['X'], ENTER['Y']))
WIDTH, _, CELLS = map_cells(MAP)
TICK = number('.Tick', SCRIPT) / 1000
WIKI = (ROOT / 'portal/src/wiki/thor.md').read_text(encoding='utf-8')


def words(name):
    return re.findall(r'"([^"]*)"', re.search(rf'setarray \.{name}\$(?:\[\d+\])?, (.*?);', SCRIPT, re.S)[1])


def seconds(name):
    return round(number(name, SCRIPT) * TICK)


def table(head):
    """The rows of the walkthrough's table with that first heading."""
    rows = WIKI[WIKI.index(f'| {head} |'):].split('\n\n')[0].splitlines()[2:]
    return [[cell.strip() for cell in row.strip('|').split('|')] for row in rows]


BEDS = dict(enumerate(spots('.BedX[1]', '.BedY[1]', SCRIPT), 1))
ROWS = dict(enumerate(numbers('.Row[1]', SCRIPT), 1))
FITS = [{bed for bed in BEDS if bits >> bed & 1} for bits in numbers('.Fits', SCRIPT)]
LO, HI = numbers('.ThingLo', SCRIPT), numbers('.ThingHi', SCRIPT)
FOUL, SMELLED = number('.Foul', SCRIPT), number('.Smelled', SCRIPT)
ENDS = numbers('.EndX', SCRIPT)
LANES = list(zip(ENDS[::2], ENDS[1::2], numbers('.LaneY', SCRIPT)))
CART = number('.CartX', SCRIPT), number('.CartY', SCRIPT)
PIPE = spots('.PipeX', '.PipeY', SCRIPT)
VALVES = spots('.AtX', '.AtY', SCRIPT)
MIC, STAND, PIPES, MIDDLE, DOOR = ((number(f'.{name}X', SCRIPT), number(f'.{name}Y', SCRIPT))
                                   for name in ('Mic', 'Flag', 'Pipes', 'Mid', 'Door'))


def apart(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def line(a, b):
    """The cells from a to b, diagonally first, both included."""
    cells = [a]
    while cells[-1] != b:
        x, y = cells[-1]
        cells.append((x + (b[0] > x) - (b[0] < x), y + (b[1] > y) - (b[1] < y)))
    return cells


@lru_cache(None)
def spoiled(taste, shelf):
    """Whether putting in the biggest thing that's safe always spoils the stew before the cook smells it."""
    if taste >= FOUL:
        return taste < SMELLED
    safe = [i for i in shelf if taste + HI[i] < SMELLED]
    return bool(safe) and all(spoiled(taste + more, shelf - {max(safe)})
                              for more in range(LO[max(safe)], HI[max(safe)] + 1))


class Sentry:
    """S_Sentries for one of them, who was set down on one end of his lane at tick 0. He only turns with the other."""
    def __init__(self, number_):
        self.ends, self.y = LANES[number_][:2], LANES[number_][2]
        self.x, self.to, self.wait, self.goes, self.turns = self.ends[number_], 1 - number_, STOP, False, False

    def waits(self, now):
        return self.turns and now >= self.wait

    def tick(self, now, turn):
        if self.goes:
            step = number('.Tick', SCRIPT) / 250    # npcspeed in OnInstanceInit
            self.x = min(self.x + step, self.ends[1]) if self.to else max(self.x - step, self.ends[0])
            if self.x == self.ends[self.to]:
                self.goes, self.turns, self.wait = False, True, now + STOP
        elif now >= self.wait and (turn or not self.turns):
            self.to, self.turns, self.goes = 1 - self.to if self.turns else self.to, False, True

    def sees(self, spot):
        """S_Carry's rule: a quarter circle, SEES cells ahead and nothing in between."""
        ahead = (spot[0] - round(self.x)) * (1 if self.to else -1)
        if not 1 <= ahead <= SEES or abs(spot[1] - self.y) > ahead:
            return False
        dx, dy = spot[0] - round(self.x), spot[1] - self.y
        far = max(abs(dx), abs(dy))
        return not any(CELLS[(self.y + int(dy * s / far)) * WIDTH + round(self.x) + int(dx * s / far)] == 1
                       for s in range(1, far))


STOP, SEES = number('.Stop', SCRIPT), number('.Sees', SCRIPT)
WAIT, CORNER = (149, 107), (171, 108)    # where the walkthrough waits for the first sentry, and for the second


def patrol(sentries, now):
    turn = all(sentry.waits(now) for sentry in sentries)
    for sentry in sentries:
        sentry.tick(now, turn)


def carried(delay, begins=0):
    """Whether the walkthrough's way gets the flag to the cart unseen by somebody without a speed bonus, who begins at
    that tick and takes that many ticks to notice that a sentry has gone by."""
    sentries, spot, way, legs = [Sentry(0), Sentry(1)], WAIT, [], 0
    first, second = sentries
    noticed = None
    for now in range(begins):
        patrol(sentries, now)
    for now in range(begins, begins + 400):
        patrol(sentries, now)
        for _ in range(2):    # cells a tick, at 150 ms each
            spot = way.pop(0) if way else spot
        if any(sentry.sees(spot) for sentry in sentries):
            return False
        if apart(spot, CART) <= 2:
            return True
        if way:
            continue
        passed = second.to and 0 <= second.x - spot[0] <= 3 if legs else not first.to and 1 <= spot[0] - first.x <= 3
        if passed and noticed is None:
            noticed = now
        if noticed is not None and now >= noticed + delay:
            way = [line(WAIT, (WAIT[0], 101)) + line((WAIT[0], 101), (167, 101)) + line((167, 101), CORNER),
                   line(CORNER, (171, 103)) + line((171, 103), CART)][legs]
            legs, noticed = legs + 1, None
    return False


def toward(at, to):
    """S_Toward: the cell somebody is sent to on the way from one point to another."""
    (x, y), (to_x, to_y) = at, to
    level = 92 < y < 101
    west = x < 47 or (x < 53 and level)
    if x > 61 and to_y < 89:
        to_x, to_y = 58, 91
    elif west != (to_x < 48 or (to_x < 53 and 92 < to_y < 101)):
        if west:
            to_x = 46 if x < 45 or level else 55
        else:
            to_x = 55 if x > 56 or level else 46
        to_y = 103 if y > 96 else 90
    dx, dy = to_x - x, to_y - y
    far = max(abs(dx), abs(dy))
    if far > 10:
        dx, dy = int(dx * 10 / far), int(dy * 10 / far)
    return x + dx, y + dy


@lru_cache(None)
def steps_from(spot):
    return walk_steps(MAP, spot)


def arrives(at, to):
    """Whether S_Toward's legs get somebody within two cells of the point. No monster walks over 14 steps at once."""
    for _ in range(12):
        if apart(at, to) <= 2:
            return True
        leg = toward(at, to)
        if steps_from(at).get(leg, 99) > 14:
            return False
        at = leg
    return False


class ThorBaseTests(unittest.TestCase):
    def test_places_should_be_reachable_when_walking_in(self):
        listed = {**{who: spot for who, spot in NPCS.items() if '#tbshell' not in who},
                  **{f'pipe {spot}': spot for spot in PIPE + VALVES}, 'cart': CART, 'door': DOOR,
                  **{f'lane {spot}': spot for west, east, y in LANES for spot in line((west, y), (east, y))}}
        self.assertEqual([who for who, spot in listed.items() if spot not in OPEN], [])
        for name, spot in (('Bed 1#tbbed1', BEDS[1]), ('Bed 8#tbbed8', BEDS[8]), ('Laundry Cart#tb', CART),
                           ('Microphone#tb', MIC), ('The Flag#tbroom', STAND), ('Steam Pipe#tb', PIPES),
                           ('General Muster#tb', MIDDLE), ('Steam#tbpuff', PIPE[0])):
            self.assertEqual(NPCS[name], spot)

    def test_whoever_comes_should_be_within_reach_when_put_near_a_spot(self):
        """areamonster takes any cell that can be stood on, so none of those may be behind a wall."""
        near = [(spot, 3) for spot in BEDS.values()] + [(NPCS['Stew Pot#tb'], 4), (DOOR, 3), (MIDDLE, 3)]
        near += [((x, number('.SquadY', SCRIPT)), 4) for x in numbers('.SquadX', SCRIPT)]
        near += [((x, y), 1) for west, east, y in LANES for x in range(west, east + 1)]
        self.assertEqual([(x, y) for (at_x, at_y), far in near for x in range(at_x - far, at_x + far + 1)
                          for y in range(at_y - far, at_y + far + 1)
                          if CELLS[y * WIDTH + x] in (0, 3, 6) and (x, y) not in OPEN], [])

    def test_clues_should_say_what_the_beds_are_when_given_the_map(self):
        west = min(x for x, _ in BEDS.values())
        north = max(y for _, y in BEDS.values())
        rows = sorted({y for _, y in BEDS.values()}, reverse=True)
        self.assertEqual({bed: rows.index(y) + 1 for bed, (_, y) in BEDS.items()}, ROWS)
        self.assertEqual(FITS, [{bed for bed in BEDS if rule(bed)} for rule in (
            lambda bed: BEDS[bed][1] == north, lambda bed: BEDS[bed][0] == west, lambda bed: bed % 2 == 0,
            lambda bed: bed > 4, lambda bed: ROWS[bed] in (2, 3), lambda bed: ROWS[bed] < 3,
            lambda bed: 3 <= bed <= 6)])
        self.assertEqual((len(words('Yes')), len(words('No')), number('.SameRow', SCRIPT)), (8, 8, 7))

    def test_clues_should_leave_the_doctors_bed_when_everybody_has_been_asked(self):
        """The last clue goes by the row of whoever says it. Bed 8 is alone in its row, so nobody in it says that."""
        self.assertIn('if (.@clue[8] == .SameRow)', SCRIPT)
        for doctor in BEDS:
            for speaker in range(1, 8):
                row = {bed for bed in BEDS if ROWS[bed] == ROWS[speaker]}
                told = [fits if doctor in fits else {*BEDS} - fits for fits in [*FITS, row]]
                with self.subTest(doctor=doctor, speaker=speaker):
                    self.assertEqual(set.intersection(*told), {doctor})
                    self.assertGreater(min(map(len, told)), 1)

    def test_stew_should_be_spoiled_when_the_biggest_safe_thing_goes_in(self):
        """From an empty pot, and from the half that's left of any that was smelled."""
        self.assertGreaterEqual(sum(LO), FOUL)
        for start in (0, *range(SMELLED // 2, (FOUL - 1 + max(HI)) // 2 + 1)):
            self.assertTrue(spoiled(start, frozenset(range(len(LO)))), start)
        self.assertEqual([(name.lower(), adds) for name, adds in table('What')],
                         [(name, f'{lo} to {hi}') for name, lo, hi in zip(words('Thing'), LO, HI, strict=True)])
        self.assertIn(f'From {FOUL} to {SMELLED - 1}', WIKI)

    def test_flag_should_get_past_both_sentries_when_carried_the_walkthroughs_way(self):
        self.assertIn('npcspeed 250', SCRIPT)
        self.assertIn('{}, {}'.format(*CORNER), WIKI)
        # What Sentry copies of S_Sentries and S_Carry
        for told in ("'Turns[0] && 'Turns[1] && 'Clock >= 'Wait[0] && 'Clock >= 'Wait[1];",
                     "'Clock < 'Wait[.@i] || ('Turns[.@i] && !.@turn)", "'To[.@i] ? .@x - .@sx : .@sx - .@x;",
                     '.@ahead < 1 || .@ahead > .Sees || .@side > .@ahead'):
            self.assertIn(told, SCRIPT)
        # For the first seven minutes, which is how long lanes a cell apart in length would take to be in step again
        self.assertEqual([(delay, begins) for delay in (0, 2, 4, 7) for begins in range(0, 1500, 11)
                          if not carried(delay, begins)], [])

    def test_steam_should_pass_every_valve_when_it_runs_its_way(self):
        run = [spot for start, to in zip(PIPE, PIPE[1:]) for spot in line(start, to)]
        self.assertEqual([valve for valve in VALVES if valve not in run], [])
        self.assertEqual([who for who, spot in NPCS.items() if who.startswith('Valve') and
                          apart(spot, VALVES[int(who[-1])]) > 2], [])
        self.assertLess(len(run) * max(numbers('.Speed', SCRIPT)) / 1000, number('.Puff', SCRIPT) * TICK)
        self.assertEqual(len(numbers('.Speed', SCRIPT)), len(VALVES))

    def test_last_fights_should_have_two_extras_when_any_two_jobs_are_done(self):
        jobs = range(len(words('Jobs')))
        self.assertIn("'Left = 15 - 'Done;", SCRIPT)
        self.assertEqual(len(set(words('Leaves'))), len(jobs))
        fight = SCRIPT[SCRIPT.index('\nS_Meet:'):SCRIPT.index('\n//----- The microphone')]
        self.assertEqual({int(bit) for bit in re.findall(r"'Left & (\d)", fight)}, {1 << job for job in jobs})
        self.assertEqual([row[0] for row in table('You left')], [f'The {job}' for job in words('Jobs')])

    def test_microphone_should_match_the_walkthrough_when_given_its_table(self):
        percent = number('.MostShells', SCRIPT)
        self.assertEqual([(order, int(cost)) for order, cost, _ in table('Order')],
                         [*zip(words('Order'), numbers('.Cost', SCRIPT), strict=True)])
        does = [row[2] for row in table('Order')]
        self.assertIn(f'{percent}% at most', does[0])
        self.assertIn(f"{seconds('.Ease')} seconds and takes {number('.EaseHurts', SCRIPT)}% more damage", does[1])
        self.assertIn(f"for {seconds('.Off')} seconds", does[2])
        self.assertIn(f"He rests for {seconds('.Ease')} seconds", words('Does'))
        # Whoever opens it in a fight answers with one click: three orders, and nothing else.
        menu = SCRIPT[SCRIPT.index('\tscript\tMicrophone#tb'):SCRIPT.index('\nOnStripes:')]
        self.assertEqual((menu.count('select('), menu.count('next;')), (1, 0))

    def test_general_should_reach_the_microphone_and_the_flag_when_he_is_anywhere_in_the_room(self):
        # What toward() copies of S_Toward
        for told in ('.@level = .@y > 92 && .@y < 101;', '.@west = .@x < 47 || (.@x < 53 && .@level);',
                     '.@x > 61 && .@ty < 89', '(.@tx < 48 || (.@tx < 53 && .@ty > 92 && .@ty < 101))',
                     '.@tx = .@x < 45 || .@level ? 46 : 55;', '.@tx = .@x > 56 || .@level ? 55 : 46;',
                     '.@ty = .@y > 96 ? 103 : 90;', '.@tx = 58;', '.@ty = 91;', '.@far > 10', '* 10 / .@far;'):
            self.assertIn(told, SCRIPT)
        # From every fourth cell, because each takes a walk over the whole map
        room = [(x, y) for x, y in OPEN if 28 <= x <= 63 and 79 <= y <= 116][::4]
        for to in ((MIC[0] - 1, MIC[1]), (STAND[0], STAND[1] - 1)):
            stuck = [at for at in room if not arrives(at, to)]
            self.assertLess(len(stuck), len(room) / 100, (to, stuck))
        self.assertLess(len([at for at in room if not arrives(DOOR, at)]), len(room) / 100)

    def test_hits_should_be_fair_when_they_come_down(self):
        self.assertLessEqual(max(number(name, SCRIPT) for name in ('.Hurt', '.Scald', '.Steam')), 35)
        self.assertGreaterEqual(number('.Warn', SCRIPT) * TICK, 1.5)
        self.assertLess(number('.Stand', SCRIPT), number('.Breath', SCRIPT))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/thor')
        for told in (f"He's level {GENERAL['Level']} and has {GENERAL['Hp']:,} HP",
                     f"{number('.Squad', SCRIPT)} soldiers each",
                     f"a puff of steam comes along the pipes every {seconds('.Puff')} seconds",
                     f"costs you {number('.Scald', SCRIPT)}% of your HP", f"he stops for {seconds('.Talk')} seconds",
                     f"Every {seconds('.SaluteEvery')} seconds he salutes",
                     f"marked {seconds('.Warn')} seconds before, and each takes {number('.Hurt', SCRIPT)}% of your HP",
                     f"Every {seconds('.RowEvery')} seconds three soldiers come in",
                     f"up to {number('.Most', SCRIPT)}.", f"with {seconds('.Echo')} seconds between two orders",
                     f"From {number('.ChargeFrom', SCRIPT)}% of his HP on",
                     f"Every {seconds('.ChargeEvery')} seconds he walks to it",
                     f"which takes at least {seconds('.Testing')} seconds from his first step",
                     f"for {seconds('.ChargeFor')} seconds every soldier runs and hits "
                     f"{number('.ChargeHits', SCRIPT)}% harder",
                     f"Below {number('.CalmFrom', SCRIPT)}%", f"{number('.GuardOf', SCRIPT)} guards",
                     f"patched up once after {seconds('.Patch')} seconds",
                     f"Every {seconds('.BowlEvery')} seconds the cook",
                     f"heals {number('.BowlHeals', SCRIPT)}% of his HP, and he hits {number('.BowlHits', SCRIPT)}% "
                     f"harder for {seconds('.BowlFor')} seconds",
                     f"within {number('.FlagNear', SCRIPT)} cells of it",
                     f"Every {seconds('.FlagEvery')} seconds he goes there",
                     f"Every {seconds('.HornEvery')} seconds it calls",
                     f"for {seconds('.Stand')} of the {seconds('.Breath')} seconds",
                     f"costs you {number('.Steam', SCRIPT)}% of your HP"):
            self.assertIn(told, walk)
        self.assertEqual((number('.RowOf', SCRIPT), number('.Shells', SCRIPT)), (3, 4))
        for who in ('Private Dozer#tb', 'Clipboard#tb', 'Stew Pot#tb', 'The Flag#tb', 'Laundry Cart#tb',
                    'General Muster#tb', 'Microphone#tb', 'The Flag#tbroom', 'Steam Pipe#tb', 'Valve 2#tbvalve1'):
            self.assertIn('{}, {}'.format(*NPCS[who]), walk, who)

    def test_map_should_have_a_name_and_a_minimap_when_the_client_opens_it(self):
        names = (ROOT / 'client-patch/data/mapnametable.txt').read_text(encoding='cp949')
        self.assertIn(f'\n{MAP}.rsw#Thor Military Base#\n', names)
        self.assertTrue((ROOT / f'client-patch/data/texture/유저인터페이스/map/{MAP}.bmp').is_file())


if __name__ == '__main__':
    unittest.main()
