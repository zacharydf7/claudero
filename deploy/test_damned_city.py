"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import map_cells, walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, places  # noqa: E402

GATE, COURT, PIT = 'a4_dun01', 'a4_dun02', 'a4_dun03'
SCRIPTS = {map_: (ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
           for map_, name in ((GATE, 'damned_gate'), (COURT, 'damned_court'), (PIT, 'damned_pit'))}
BLOWS = (ROOT / 'npc/custom/act4_blows.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/city.md').read_text(encoding='utf-8'))
WALK = re.sub(r'\s+', ' ', (ROOT / 'portal/src/wiki/city.md').read_text(encoding='utf-8'))
PLACES = {map_: places(map_, script) for map_, script in SCRIPTS.items()}
STEPS = {map_: walk_steps(map_, tuple(map(int, re.search(rf'\twarp\t[^\t]+\t1,1,{map_},(\d+,\d+)$', ACT, re.M)[1]
                                          .split(',')))) for map_ in SCRIPTS}
COURTIER, FAN, DUELIST, BEAST, HOUND = 31813, 31815, 31369, 31816, 31367
TURNKEY, DUCHESS, CHAMPION = 31407, 31408, 31409
CELLS, HALL, BARRACKS, KENNELS, LODGE = range(5)


def spawns(map_):
    """The map's zones: (monster, x, y, half the width, half the height)."""
    return [(int(mob), *map(int, box.split(','))) for box, mob in
            re.findall(rf'^{map_},([1-9]\d*,\d+,\d+,\d+)\tmonster\t[^\t]+\t(\d+),', ACT, re.M)]


def boss(mob):
    return tuple(map(int, re.search(rf'^a4_dun0\d,(\d+),(\d+)\tboss_monster\t[^\t]+\t{mob},', ACT, re.M).groups()))


def apart(one, other):
    return max(abs(one[0] - other[0]), abs(one[1] - other[1]))


def walls():
    """The cells under each of the Gate's portcullises."""
    return [[(x, y + k) if not way else (x + k, y) for k in range(long)] for x, y, long, way in
            zip(*(numbers(name, SCRIPTS[GATE]) for name in ('.GateX', '.GateY', '.GateLong', '.GateDir')), strict=True)]


def section(at):
    boxes = zip(*(numbers(name, SCRIPTS[GATE]) for name in ('.BoxX1', '.BoxY1', '.BoxX2', '.BoxY2', '.BoxOf')),
                strict=True)
    return next((of for x1, y1, x2, y2, of in boxes if x1 <= at[0] <= x2 and y1 <= at[1] <= y2), -1)


def chains():
    """What each section's chain raises, as a bit for each portcullis."""
    values = re.search(r'setarray \.Chains, ([^;]+);', SCRIPTS[GATE])[1].split(',')
    return [sum(map(int, value.split('|'))) for value in values]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for map_, where in PLACES.items():
            for name, at in {**where, 'its boss': boss({GATE: TURNKEY, COURT: DUCHESS, PIT: CHAMPION}[map_])}.items():
                if at != (1, 1) and not name.startswith('Bars#'):       # what a script moves, and the portcullises
                    with self.subTest(f'{map_}, {name}'):
                        self.assertIn(at, STEPS[map_])

    def test_places_should_be_clear_of_the_zones_when_given_every_spawn_box(self):
        side = (ROOT / 'npc/custom/act4_side.txt').read_text(encoding='utf-8')
        for map_, people in ((GATE, ('Sister Ilse#dg1', 'Pettigrew')), (COURT, ('Sister Ilse#dc1', 'Fennick')),
                             (PIT, ('Sister Ilse#dp1', 'Ysolde the Unbeaten'))):
            where = {name: PLACES[map_][name] for name in people} | places(map_, side)
            where |= {warp: (int(x), int(y)) for warp, x, y in
                      re.findall(rf'\twarp\t([^\t]+)\t1,1,{map_},(\d+),(\d+)', ACT)}
            for name, at in where.items():
                for mob, x, y, w, h in spawns(map_):
                    with self.subTest(f'{name}, {mob}'):
                        self.assertGreaterEqual(max(abs(at[0] - x) - w, abs(at[1] - y) - h), CLEAR)

    def test_hounds_should_still_be_down_when_he_whistles_a_minute_into_the_fight(self):
        kennels = [(x, y) for mob, x, y, *_ in spawns(GATE) if mob == HOUND]
        from_lodge = walk_steps(GATE, boss(TURNKEY))
        self.assertLess(max(from_lodge[at] for at in kennels) * .15 + 60, number('.HoundRest', SCRIPTS[GATE]))

    def test_bosses_should_be_called_back_to_their_places_when_a_quest_wants_them(self):
        calls = {int(mob): (int(x), int(y)) for script in SCRIPTS.values() for mob, x, y in
                 re.findall(r'callfunc "F_CallBoss", (\d+), (\d+), (\d+)', script)}
        self.assertEqual(calls, {mob: boss(mob) for mob in (TURNKEY, DUCHESS, CHAMPION)})


class LockdownTests(unittest.TestCase):
    def test_sections_should_be_cut_off_from_each_other_when_every_portcullis_is_down(self):
        down = {cell for wall in walls() for cell in wall}
        for name, at in (('Gate Chain#dg0', CELLS), ('Gate Chain#dg1', HALL), ('Gate Chain#dg2', BARRACKS),
                         ('Gate Chain#dg3', KENNELS), ('Lodge Door', LODGE)):
            with self.subTest(name):
                inside = walk_steps(GATE, PLACES[GATE][name], down)
                self.assertEqual({section(cell) for cell in inside}, {at})

    def test_floor_should_be_in_a_section_when_it_isnt_a_doorway(self):
        down = {cell for wall in walls() for cell in wall}
        self.assertEqual({cell for cell in STEPS[GATE] if section(cell) < 0} - down, set())

    def test_chain_should_raise_every_portcullis_of_its_section_when_pulled(self):
        sides = [{section((x + dx, y + dy)) for x, y in wall for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))} - {-1}
                 for wall in walls()]
        for of, raises in enumerate(chains()):
            self.assertEqual(raises, sum(1 << gate for gate, near in enumerate(sides) if of in near))

    def test_portcullises_should_close_their_doorways_when_they_come_down(self):
        for gate, wall in enumerate(walls()):
            with self.subTest(gate):
                self.assertTrue(set(wall) & set(STEPS[GATE]))

    def test_four_chains_should_fit_in_one_lockdown_when_walking(self):
        stops = [PLACES[GATE][f'Gate Chain#dg{k}'] for k in range(4)]
        steps = sum(min(steps for cell, steps in walk_steps(GATE, one).items() if apart(cell, other) <= 2)
                    for one, other in zip(stops, stops[1:]))
        # a step takes 150 ms, or 210 on the diagonal, and a chain 2 seconds
        self.assertLess(steps * .21 + 4 * 2, number('.ShutFor', SCRIPTS[GATE]))


class CourtTests(unittest.TestCase):
    def test_dance_should_fit_in_its_mask_when_somebody_keeps_time(self):
        kills, gap = (number(name, SCRIPTS[COURT]) for name in ('$@DanceKills', '$@DanceGap'))
        self.assertLess((kills - 1) * gap, number('.MaskFor', SCRIPTS[COURT]))
        self.assertLess(number('.Warn', SCRIPTS[COURT]), number('.MaskFor', SCRIPTS[COURT]))

    def test_duchess_should_start_with_the_ghosts_element_when_her_first_face_is_one(self):
        self.assertEqual(re.search(r'setarray \.Face, (\w+),', SCRIPTS[COURT])[1], 'Ele_Ghost')
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        self.assertEqual(re.search(rf'- Id: {DUCHESS}\n.*?\n    Element: (\w+)', mobs, re.S)[1], 'Ghost')


class PitTests(unittest.TestCase):
    def test_rings_should_have_fires_when_a_duel_starts(self):
        for duel in range(number('.Duels', SCRIPTS[PIT])):
            for fire in range(8):
                self.assertIn(f'\tRing Fire#dp{duel}{fire}\t', SCRIPTS[PIT])

    def test_champions_ring_should_be_open_ground_when_he_fights(self):
        x, y, radius = (number(name, SCRIPTS[PIT]) for name in ('.X', '.Y', '.Radius'))
        self.assertEqual((x, y), boss(CHAMPION))
        cells = [(i, j) for i in range(x - radius, x + radius + 1) for j in range(y - radius, y + radius + 1)]
        self.assertGreater(sum(cell in STEPS[PIT] for cell in cells), .8 * len(cells))

    def test_beasts_should_have_room_when_they_are_let_into_the_ring(self):
        self.assertIn((number('.X', SCRIPTS[PIT]), number('.Y', SCRIPTS[PIT]) - number('.Radius', SCRIPTS[PIT]) + 4),
                      STEPS[PIT])


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        gate, court, pit = SCRIPTS.values()
        reach, soon = (numbers(f'$@Blow{name}', BLOWS) for name in ('Reach', 'In'))
        hit = {mob: (reach[k] + 1, 'a second' if soon[k] == 1000 else f'{soon[k] / 1000} seconds')
               for k, mob in enumerate(numbers('$@BlowMob', BLOWS))}
        near = '| Get {} cells away within {}'.format
        renown, lasts = number('$@PitRenown', pit), number('$@PitRenownFor', pit) // 60
        for text in (
                f'Every {number(".HornEvery", gate) // 60} minutes', f'{number(".HornIn", gate)} seconds later',
                f'for {number(".ShutFor", gate)} seconds', f'for {number(".LodgeFor", gate)} seconds',
                f'whistles for {number("$@HoundMost", gate)} Gate Hounds',
                f'killed in the last {number(".HoundRest", gate) // 60} minutes',
                f'Every {number(".MaskFor", court) // 60} minutes', f'{number(".Warn", court)} seconds before',
                f'Every {number(".TwirlEvery", court)} seconds she holds out both hands',
                f'within {number(".TwirlReach", court)} cells of her loses {number(".TwirlHurt", court)}% of',
                f'{renown}% more damage and Max HP for {lasts} minutes, up to {number("$@PitRenownMost", pit)}',
                f'hits {number(".Cheer", pit)}% harder', f'up to {number(".CheerMost", pit)} of them',
                f'at most {number(".DuelFor", pit)} seconds', f'You need {number("$@PitWants", pit)} Renown',
                f'Every {number(".LeapEvery", pit)} seconds he crouches',
                f'within {number(".LeapReach", pit)} cells of where he lands loses {number(".LeapHurt", pit)}% of',
                f'from {number(".CrowdAt", pit)}% of his HP', f'from {number(".BeastsAt", pit)}%',
                near(*hit[31026]), near(*hit[31028]), near(*hit[COURTIER]), near(*hit[31368]), near(*hit[DUELIST]),
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        kills, gap = (number(name, SCRIPTS[COURT]) for name in ('$@DanceKills', '$@DanceGap'))
        for text in (f'{kills} of the court under each of the four masks, with at most {gap} seconds between two kills',
                     f'{number("$@PitDuels", SCRIPTS[PIT])} duels',
                     f'{number("$@ProxyCheer", SCRIPTS[PIT])} Crowd Shades'):
            with self.subTest(text):
                self.assertIn(text, WALK)


if __name__ == '__main__':
    unittest.main()
