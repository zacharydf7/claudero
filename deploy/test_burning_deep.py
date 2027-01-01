"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, places  # noqa: E402

MINE, FORGE = 'a4_fire01', 'a4_fire02'
SCRIPTS = {map_: (ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
           for map_, name in ((MINE, 'burning_mine'), (FORGE, 'burning_forge'))}
BLOWS = (ROOT / 'npc/custom/act4_blows.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/deep.md').read_text(encoding='utf-8'))
WALK = re.sub(r'\s+', ' ', (ROOT / 'portal/src/wiki/deep.md').read_text(encoding='utf-8'))
PLACES = {map_: places(map_, script) for map_, script in SCRIPTS.items()}
STEPS = {map_: walk_steps(map_, tuple(map(int, re.search(rf'\twarp\t[^\t]+\t1,1,{map_},(\d+,\d+)$', ACT, re.M)[1]
                                          .split(',')))) for map_ in SCRIPTS}
COLOSSUS, WYRM, EMBERLORD = 31410, 31411, 31032
LINE = list(zip(numbers('.X', SCRIPTS[MINE]), numbers('.Y', SCRIPTS[MINE]), strict=True))
RING, FORK, END = (number(name, SCRIPTS[MINE]) for name in ('.Ring', '.Fork', '.End'))


def spawns(map_):
    """The map's zones: (monster, x, y, half the width, half the height)."""
    return [(int(mob), *map(int, box.split(','))) for box, mob in
            re.findall(rf'^{map_},([1-9]\d*,\d+,\d+,\d+)\tmonster\t[^\t]+\t(\d+),', ACT, re.M)]


def boss(mob):
    return tuple(map(int, re.search(rf'^a4_fire0\d,(\d+),(\d+)\tboss_monster\t[^\t]+\t{mob},', ACT, re.M).groups()))


def apart(one, other):
    return max(abs(one[0] - other[0]), abs(one[1] - other[1]))


def legs():
    """Each leg of the line: around the ring, and down the spur."""
    ring = [(LINE[k], LINE[(k + 1) % RING]) for k in range(RING)]
    return [*ring, (LINE[FORK], LINE[RING]), *((LINE[k], LINE[k + 1]) for k in range(RING, END))]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        bosses = {MINE: [COLOSSUS], FORGE: [WYRM, EMBERLORD]}
        for map_, where in PLACES.items():
            for name, at in {**where, **{f'boss {mob}': boss(mob) for mob in bosses[map_]}}.items():
                if at != (1, 1):        # what a script moves
                    with self.subTest(f'{map_}, {name}'):
                        self.assertIn(at, STEPS[map_])

    def test_places_should_be_clear_of_the_zones_when_given_every_spawn_box(self):
        for map_, people in ((MINE, ('Sister Ilse#bm1', 'Gritt')), (FORGE, ('Sister Ilse#bf1', 'Bram'))):
            where = {name: PLACES[map_][name] for name in people}
            where |= {warp: (int(x), int(y)) for warp, x, y in
                      re.findall(rf'\twarp\t([^\t]+)\t1,1,{map_},(\d+),(\d+)', ACT)}
            for name, at in where.items():
                for mob, x, y, w, h in spawns(map_):
                    with self.subTest(f'{name}, {mob}'):
                        self.assertGreaterEqual(max(abs(at[0] - x) - w, abs(at[1] - y) - h), CLEAR)

    def test_bosses_should_be_called_back_to_their_places_when_a_quest_wants_them(self):
        calls = {int(mob): (int(x), int(y)) for script in SCRIPTS.values() for mob, x, y in
                 re.findall(r'callfunc "F_CallBoss", (\d+), (\d+), (\d+)', script)}
        self.assertEqual(calls, {mob: boss(mob) for mob in (COLOSSUS, WYRM, EMBERLORD)})


class OreLineTests(unittest.TestCase):
    def test_rails_should_be_open_floor_when_a_cart_follows_them(self):
        self.assertEqual(len(LINE), END + 1)
        for one, other in legs():
            steps = apart(one, other)
            # unitwalk refuses what's further than that without a clear line
            self.assertTrue(0 < steps <= 14, (one, other))
            for k in range(steps + 1):
                at = tuple(round(a + (b - a) * k / steps) for a, b in zip(one, other))
                self.assertIn(at, STEPS[MINE])

    def test_rails_should_spark_where_the_carts_go_when_one_is_coming(self):
        self.assertEqual([PLACES[MINE][f'#bmrail{k}'] for k in range(END + 1)], LINE)

    def test_carts_should_wait_beside_their_stops_when_empty(self):
        stops = numbers('$@StopAt', SCRIPTS[MINE])
        carts = [PLACES[MINE][f'Empty Cart#bm{k}'] for k in range(len(stops))]
        for stop, cart in zip(stops, carts, strict=True):
            self.assertLessEqual(apart(LINE[stop], cart), 4)
            self.assertGreater(min(apart(at, cart) for at in LINE), 1)

    def test_spur_should_end_in_reach_of_the_colossus_when_he_is_in_his_pit(self):
        self.assertLessEqual(apart(LINE[END], boss(COLOSSUS)), number('.Pit', SCRIPTS[MINE]))

    def test_lap_should_be_survivable_when_hounds_wait_at_every_stop(self):
        stops = len(numbers('$@StopAt', SCRIPTS[MINE]))
        self.assertLess(stops * 2 * number('.Bite', SCRIPTS[MINE]), 100)

    def test_orders_should_be_as_many_as_sister_ilse_wants_when_read(self):
        orders = re.search(r'setarray \$@DeepOrders\$, (.*?);\n', SCRIPTS[MINE], re.S)[1]
        self.assertEqual(len(re.findall(r'"(?:[^"\\]|\\.)*"', orders)), 5)


class ForgeTests(unittest.TestCase):
    def test_mass_should_cost_more_than_its_sprites_when_it_gives_exp(self):
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        pay = [int(re.search(rf'- Id: {mob}\n.*?\n    BaseExp: (\d+)', mobs, re.S)[1]) /
               int(re.search(rf'- Id: {mob}\n.*?\n    Hp: (\d+)', mobs, re.S)[1]) for mob in (31819, 31375)]
        self.assertLess(pay[0], pay[1])

    def test_blade_should_take_as_long_as_its_bar_when_he_forges(self):
        self.assertIn(f'progressbar_npc "0xFF8040", {number(".ForgeFor", SCRIPTS[FORGE])};', SCRIPTS[FORGE])


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        mine, forge = SCRIPTS.values()
        reach, soon = (numbers(f'$@Blow{name}', BLOWS) for name in ('Reach', 'In'))
        hit = {mob: (reach[k] + 1, 'a second' if soon[k] == 1000 else f'{soon[k] / 1000} seconds')
               for k, mob in enumerate(numbers('$@BlowMob', BLOWS))}
        near = '| Get {} cells away within {}'.format
        for text in (
                f'takes {number(".Hurt", mine)}% of your Max HP and throws you {number(".Shove", mine)} cells',
                f'lies there for {number(".LieFor", mine)} seconds, and leaves {number("$@OreSpilled", mine)}',
                f'from the lift {number(".NewIn", mine)} seconds later',
                f'takes {number(".Bite", mine)}% of your Max HP as you pass, up to {number(".Hounds", mine)} of them',
                f'from {number(".Smell", mine)} cells away', f'At most {number(".Pack", mine)} come after you',
                f'Every {number(".SlamEvery", mine)} seconds he lifts both fists',
                f'within {number(".SlamReach", mine)} cells loses {number(".SlamHurt", mine)}% of',
                f'for {number(".CrackFor", mine)} seconds there\'s fire',
                f'every {number(".TearEvery", mine)} seconds and throws it, for {number(".TearHurt", mine)}%',
                f'costs him {number("$@OreSmash", mine)}% of his HP',
                f'within {number(".Touch", forge)} cells of each other, they glow for {number(".GlowFor", forge)} seconds',
                f'within {number(".HeatReach", forge)} cells of it for {number(".Heat", forge)}% of their Max HP',
                f'For {number(".CoolFor", forge)} seconds those can\'t fuse',
                f'Every {number(".DiveEvery", forge)} seconds she dives',
                f'within {number(".DiveReach", forge)} cells loses {number(".DiveHurt", forge)}% of',
                f'takes {number(".ShellTakes", forge) - 100}% more damage',
                f'Every {number(".SparkEvery", forge)} seconds he strikes the anvil',
                f'for {number(".SparkHurt", forge)}%', f'from {number(".BellowsAt", forge)}% of his HP',
                f'Every {number(".BellowsEvery", forge)} seconds he blows {number(".Blown", forge)} Magma Sprites',
                f'They can\'t glow for the first {number(".CalledCool", forge)} seconds',
                f'after {number(".CalledCool", forge)} seconds they can glow',
                f'once it\'s {number(".MassFeeds", forge)} seconds old, it can heal him by {number(".MassHeals", forge)}%',
                f'from {number(".ForgeAt", forge)}%.',
                f'you have {number(".ForgeFor", forge)} seconds to stop him: with {number("$@ForgeStop", forge)}% of',
                f'hits {number(".Armed", forge) - 100}% harder', f'again {number(".ForgeEvery", forge)} seconds later',
                near(*hit[31027]), near(*hit[31029]),
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        mine, forge = SCRIPTS.values()
        most, far = (number(name, forge) for name in ('$@FusionMost', '$@FusionFar'))
        for text in (f'Put out {most} Magma Sprites while there\'s no Molten Mass within {far} cells',
                     f'Gritt needs {number(".Quota", mine)} Spilled Ore',
                     f'costs him {number("$@OreSmash", mine)}% of his HP',
                     f'first slam comes {number(".SlamFirst", mine)} seconds into the fight',
                     f'first dive comes {number(".DiveFirst", forge)} seconds into the fight',
                     f'{number("$@ForgeStop", forge)}% of his HP, about 53,000, in {number(".ForgeFor", forge)} seconds'):
            with self.subTest(text):
                self.assertIn(text, WALK)


if __name__ == '__main__':
    unittest.main()
