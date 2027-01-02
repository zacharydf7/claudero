"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, near, places  # noqa: E402
from test_roost import apart  # noqa: E402

ACT, BRANDR, ROAD, HOLLOW, CRATER, PEOPLE, ELITES, TOMBS = (
    (ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8') for name in
    ('act1', 'emberfall', 'ember_road', 'ember_hollow', 'ember_crater', 'ember_people', 'ember_elites', 'tombs'))
GUIDE, WALK = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{page}/ember.md').read_text(encoding='utf-8'))
               for page in ('guides', 'wiki'))
ENTRIES = {'a1_ember01': (43, 290), 'a1_ember02': (374, 201), 'a1_ember03': (37, 34)}
PLACES = {at: places(at, BRANDR + ROAD + HOLLOW + CRATER + PEOPLE + ACT) for at in ENTRIES}
STEPS = {at: walk_steps(at, entry) for at, entry in ENTRIES.items()}
# Where each boss lives, and the map it's on
HOMES = {31499: ('a1_ember01', number('.NestX', ROAD), number('.NestY', ROAD)),
         31498: ('a1_ember01', number('.WallowX', ROAD), number('.WallowY', ROAD)),
         31502: ('a1_ember02', number('.HomeX', HOLLOW), number('.HomeY', HOLLOW)),
         31503: ('a1_ember03', number('.HeartX', CRATER), number('.HeartY', CRATER))}


def boxes(at):
    """The zones of that map's spawns."""
    return [tuple(map(int, box)) for box in
            re.findall(rf'^{at},([1-9]\d*),(\d+),(\d+),(\d+)\tmonster\t', ACT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for at, spots in PLACES.items():
            for name, cell in spots.items():
                with self.subTest(name):
                    self.assertTrue(near(cell, 2, STEPS[at]))

    def test_places_should_be_clear_of_the_zones_when_only_talking_happens_there(self):
        for at, spots in PLACES.items():
            for name, cell in spots.items():
                if re.match('#|Spoke|Cold Vent', name):     # part of the fights around them
                    continue
                for x, y, w, h in boxes(at):
                    with self.subTest(f'{name}, {x}, {y}'):
                        self.assertGreaterEqual(max(abs(cell[0] - x) - w, abs(cell[1] - y) - h), CLEAR)

    def test_bosses_should_live_where_the_scripts_say_when_given_their_spawns(self):
        for boss, (at, *home) in HOMES.items():
            with self.subTest(boss):
                spawn = re.search(rf'^{at},(\d+),(\d+),\d+,\d+\tboss_monster\t[^\t]+\t{boss},', ACT, re.M)
                self.assertEqual(list(map(int, spawn.groups())), home)
                self.assertIn(tuple(home), STEPS[at])

    def test_bosses_should_come_back_to_where_they_live_when_called(self):
        called = {int(boss): (int(x), int(y)) for boss, x, y in
                  re.findall(r'callfunc "F_CallBoss", (\d+), (\d+), (\d+),', PEOPLE + CRATER)}
        rim = [divmod(at, 1000) for at in numbers('.Rim', CRATER)]
        self.assertIn(called.pop(31501), rim)
        self.assertEqual(called, {boss: tuple(HOMES[boss][1:]) for boss in called})


class RoadTests(unittest.TestCase):
    def test_homes_should_be_where_a_kind_spawns_when_given_the_welded_monsters(self):
        kinds = re.search(r'setarray \.Kind, ([\d, ]+);', ROAD)[1].split(', ')
        homes = {axis: {int(at) // 5: row.split(', ') for at, row in re.findall(
            r'setarray \.Home%s\[(\d+)\], ([\d, ]+);' % axis, ROAD)} for axis in 'XY'}
        spawned = {}
        for x, y, mob in re.findall(r'^a1_ember01,([1-9]\d*),(\d+),\d+,\d+\tmonster\t[^\t]+\t(\d+),', ACT, re.M):
            spawned.setdefault(mob, []).append((x, y))
        self.assertEqual({kinds[k]: list(zip(xs, homes['Y'][k])) for k, xs in homes['X'].items()}, spawned)

    def test_wildfires_should_start_on_the_floor_when_given_every_seam(self):
        for seam in zip(numbers('.SeamX', ROAD), numbers('.SeamY', ROAD), strict=True):
            self.assertIn(seam, STEPS['a1_ember01'])

    def test_seam_should_be_within_the_tuskers_reach_when_he_is_led_to_a_wildfire(self):
        _, x, y = HOMES[31498]
        self.assertTrue(any(apart(seam, (x, y)) <= number('.Strays', ROAD)
                            for seam in zip(numbers('.SeamX', ROAD), numbers('.SeamY', ROAD), strict=True)))

    def test_trail_should_be_walkable_in_time_when_somebody_has_no_speed_bonus(self):
        shards = [PLACES['a1_ember01'][f'Star-Iron Shard#et{k}'] for k in range(6)]
        steps = sum(walk_steps('a1_ember01', a)[b] for a, b in zip(shards, shards[1:]))
        self.assertLessEqual(steps * 0.15, 90 * 0.75)


class HollowTests(unittest.TestCase):
    def test_walking_fire_should_go_round_on_walkable_cells_when_given_its_path(self):
        path = [divmod(at, 1000) for at in numbers('.Path', HOLLOW)]
        for (x, y), (next_x, next_y) in zip(path, path[1:] + path[:1]):
            self.assertIn((x, y), STEPS['a1_ember02'])
            self.assertLessEqual(max(abs(next_x - x), abs(next_y - y)), 7, (x, y))

    def test_dim_pools_should_be_where_the_script_lights_them_when_somebody_has_three_lights(self):
        pools = list(zip(numbers('.DimX', HOLLOW), numbers('.DimY', HOLLOW), strict=True))
        self.assertEqual([PLACES['a1_ember02'][f'Dim Pool#eh{k}'] for k in range(4)], pools)

    def test_perrin_should_be_home_when_he_gets_to_the_camp(self):
        camp = number('.CampX', HOLLOW), number('.CampY', HOLLOW)
        self.assertEqual(PLACES['a1_ember02']['Perrin#eh1'], camp)
        self.assertEqual(re.search(r'A1PerrinAt = (\d{4,});', PEOPLE)[1],
                         '%d%03d' % PLACES['a1_ember02']['Perrin#eh0'])


class CraterTests(unittest.TestCase):
    def test_cold_vents_should_be_in_reach_of_the_warning_when_given_any_cell_the_breath_hits(self):
        vents = [cell for name, cell in PLACES['a1_ember03'].items() if name.startswith('Cold Vent')]
        ways = [walk_steps('a1_ember03', vent) for vent in vents]
        safe = [tuple(map(int, area)) for area in re.findall(
            r'distance\(getarg\(0\), getarg\(1\), (\d+), (\d+)\) <= (\d+)', CRATER)]
        safe.append((number('.HeartX', CRATER), number('.HeartY', CRATER), number('.Chamber', CRATER)))
        self.assertEqual(len(safe), 2)      # the way in and the Heartfire's chamber
        exposed = [cell for cell in STEPS['a1_ember03']
                   if all(apart(cell, (x, y)) > reach for x, y, reach in safe)]
        # A player walks a cell in 0.15 seconds without any speed bonus, and a vent covers 4 cells around it.
        farthest = max(min(way[cell] for way in ways) for cell in exposed)
        self.assertLessEqual((farthest - 4) * 0.15, number('.BreathWarns', CRATER))

    def test_rim_should_be_walkable_when_the_ashwing_flies_around_it(self):
        rim = [divmod(at, 1000) for at in numbers('.Rim', CRATER)]
        for a, b in zip(rim, rim[1:]):
            self.assertIn(b, STEPS['a1_ember03'])
            self.assertLessEqual(walk_steps('a1_ember03', a)[b], 14, (a, b))    # the longest walk that starts

    def test_basins_should_be_where_the_script_keeps_it_cool_when_the_chamber_burns(self):
        basins = list(zip(numbers('.BasinX', CRATER), numbers('.BasinY', CRATER), strict=True))
        self.assertEqual([PLACES['a1_ember03'][f'Quench Basin#ec{k}'] for k in range(4)], basins)
        for basin in basins:
            self.assertLessEqual(apart(basin, HOMES[31503][1:]), number('.Chamber', CRATER))


class TextTests(unittest.TestCase):
    def test_quest_log_should_name_real_places_when_called(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        known = {tuple(home) for _, *home in HOMES.values()}
        known |= {cell for spots in PLACES.values() for cell in spots.values()}
        known |= {(int(x), int(y)) for x, y in re.findall(r'^a1_ember\d\d,(\d+),(\d+),0\t', ACT, re.M)}
        for quest in range(91121, 91133):
            entry = re.search(rf'\[{quest}\] = \{{.*?\n\t\}}', log, re.S)[0]
            for x, y in {(int(x), int(y)) for x, y in re.findall(r'\((\d+), (\d+)\)', entry)} - known:
                with self.subTest(f'{quest}: {x}, {y}'):    # where many of them live
                    self.assertTrue(any(abs(x - at_x) <= w and abs(y - at_y) <= h
                                        for at in PLACES for at_x, at_y, w, h in boxes(at)))

    def test_walkthrough_should_say_what_a_gravestone_wants_when_called(self):
        for boss, text in ((31499, 'call her for {} Smoldering Hides'), (31498, 'call him for {} Slag Chitin'),
                           (31502, 'call her for {} Blazeroot Fiber'), (31501, 'call it for {} Kindled Wings'),
                           (31503, 'call it for {} Forge Heartcoal')):
            with self.subTest(boss):
                self.assertIn(text.format(re.search(rf'setarray \.Cost{boss}, \d+, (\d+);', TOMBS)[1]), WALK)

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        road, hollow, crater = (lambda name, script=script: number(name, script) for script in (ROAD, HOLLOW, CRATER))
        for text in (
                f'fight you side by side for {road(".WeldAfter")} seconds',
                f'two of a kind melt together in {road(".MeltAfter")} seconds',
                f'close to whoever\'s around, every {road(".FireEvery")} seconds. One grows to '
                f'{road(".FireReach")} cells',
                f'you lose {road(".FireHurts")}% of your HP a second. Whatever fights you in it loses '
                f'{road(".FireBurns")}% a second',
                f'hits {road(".BlazeMore")}% harder for {road(".BlazeStays")} seconds',
                f'She draws a thread** every {road(".WebEvery")} seconds',
                f'They stay for {road(".WebStays")} seconds',
                f'for {road(".ArmorOff")} seconds he takes all of it',
                f'He rears up** every {road(".TremorEvery")} seconds',
                f'Without light you see about {hollow(".Sees")} cells',
                f'it takes {hollow(".CharredTakes") - 100}% more damage and drops '
                f'{hollow(".CharredDrops") - 100}% more',
                f'Coal Roaches** hit {hollow(".FromTheDark")}% harder',
                f'She opens her hands** every {hollow(".BloomEvery")} seconds',
                f'She breathes in** every {hollow(".DrinkEvery")} seconds',
                f'it\'s dark for {hollow(".DrinkStays")} seconds',
                f'or after {hollow(".ShapesStay")} seconds',
                f'The heart beats** every {crater(".BeatEvery")} seconds',
                f'They get {crater(".GrowsBy")}% more HP and hit {crater(".GrowsBy")}% harder',
                f'lose {crater(".BeatHurts")}% of your HP',
                f'and {crater(".BreathWarns")} seconds later fire fills the tunnels. It takes '
                f'{crater(".BreathHurts")}% of your HP, and {crater(".BreathBurns")}% from every monster',
                f'within {crater(".VentReach")} cells of one they hiss',
                f'take {crater(".WetTakes") - 100}% more damage for {crater(".WetFor")} seconds',
                f'within {crater(".Hovers")} cells of it for {crater(".Waits")} seconds',
                f'it sweeps ash** every {crater(".AshEvery")} seconds',
                f'It beats,** every {crater(".RingEvery")} seconds',
                f'for {crater(".RingHurts")}% of your HP. Stand in the gap',
                f'get within {crater(".StoneReach")} cells of the Heartfire. The stone goes in by itself, and the Heartfire '
                f'takes {crater(".StoneTakes") - 100}% more damage for {crater(".StoneFor")} seconds',
                f'climb out of the slag every {crater(".RaisesEvery")} seconds',
                f'beats every {crater(".FastEvery")} seconds, and its rings come every {crater(".FastRing")}',
                f'stays cool for {crater(".CoolStays")} seconds',
                f'you lose {crater(".HotHurts")}% a second',
                f'you have {crater(".WakesFor") // 60} minutes before it falls asleep',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
