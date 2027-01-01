"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, places  # noqa: E402

MAP = 'a4_fild01'
SCRIPT = (ROOT / 'npc/custom/gallows_heath.txt').read_text(encoding='utf-8')
BLOWS = (ROOT / 'npc/custom/act4_blows.txt').read_text(encoding='utf-8')
ELITES = (ROOT / 'npc/custom/act4_elites.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/heath.md').read_text(encoding='utf-8'))
WALK = re.sub(r'\s+', ' ', (ROOT / 'portal/src/wiki/heath.md').read_text(encoding='utf-8'))
DOOR = 376, 235     # where players come in from Lanternhold
NPCS = places(MAP, SCRIPT)
# The spawn boxes, by monster: (x, y, half the width, half the height)
BOXES = {}
for box, mob in re.findall(rf'^{MAP},([1-9]\d*,\d+,\d+,\d+)\tmonster\t[^\t]+\t(\d+),', ACT, re.M):
    BOXES.setdefault(int(mob), []).append(tuple(map(int, box.split(','))))
TREE, KNIGHT = 31022, 31023


def away(at, box):
    """How many cells a place is outside a spawn box, 0 inside it."""
    return max(abs(at[0] - box[0]) - box[2], abs(at[1] - box[1]) - box[3], 0)


SACK = list(zip(numbers('.SackX', SCRIPT), numbers('.SackY', SCRIPT), strict=True))
WATCHERS = zip(numbers('.WatchX', SCRIPT), numbers('.WatchY', SCRIPT), strict=True)
KING = tuple(map(int, re.search(r'monster \.Map\$, (\d+), (\d+), "--ja--", 31400', SCRIPT).groups()))
RIDER = number('.HillX', SCRIPT), number('.HillY', SCRIPT) - 5


class PlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.steps = walk_steps(MAP, DOOR)

    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        spots = {**NPCS, 'King': KING, 'Rider': RIDER, **{f'sack {i}': at for i, at in enumerate(SACK)},
                 **{f'watcher {i}': at for i, at in enumerate(WATCHERS)}}
        self.assertEqual(len(NPCS), 24)
        self.assertEqual([who for who, at in spots.items() if at not in self.steps], [])

    def test_npcs_should_stand_clear_of_the_zones_when_they_arent_what_the_zone_guards(self):
        # The gibbets hang among the trees on purpose: that's what makes them a job.
        for who, at in NPCS.items():
            if not who.startswith('Gibbet'):
                with self.subTest(who):
                    self.assertGreaterEqual(min(away(at, box) for boxes in BOXES.values() for box in boxes), CLEAR)

    def test_gibbets_should_hang_within_a_trees_reach_when_given_the_trees_zones(self):
        for who, at in NPCS.items():
            if who.startswith('Gibbet'):
                self.assertLessEqual(min(away(at, box) for box in BOXES[TREE]), numbers('$@BlowReach', BLOWS)[0], who)

    def test_sack_should_go_on_legs_a_monster_can_walk_when_given_its_whole_way(self):
        for at, to in zip(SACK, SACK[1:]):
            self.assertLessEqual(walk_steps(MAP, at)[to], 14, (at, to))

    def test_sack_should_keep_away_from_the_knights_when_given_its_whole_way(self):
        self.assertGreaterEqual(min(away(at, box) for at in SACK for box in BOXES[KNIGHT]), CLEAR)

    def test_run_should_be_as_long_as_the_guide_says_when_the_head_goes_from_barrow_to_coffin(self):
        steps = walk_steps(MAP, NPCS['Great Barrow'])[NPCS["Rider's Coffin"]]
        self.assertAlmostEqual(steps, 400, delta=10)
        self.assertIn("That's about 400 steps.", GUIDE)

    def test_hill_should_be_where_the_coffin_is_when_called(self):
        self.assertEqual((number('.HillX', SCRIPT), number('.HillY', SCRIPT)), NPCS["Rider's Coffin"])

    def test_chapel_should_have_room_for_the_lads_when_given_its_walls(self):
        x0, y0, x1, y1 = numbers('.Chapel', SCRIPT)
        self.assertGreater(sum((x, y) in self.steps for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)), 100)


class EliteTests(unittest.TestCase):
    def test_goods_should_drop_on_their_map_when_given_each_of_act_4s(self):
        names = {item['Id']: item.get('AegisName') for item in
                 yaml.safe_load((ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8'))['Body']}
        drops = {mob['Id']: {drop['Item'] for drop in mob.get('Drops', ())} for mob in
                 yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
        maps = re.findall(r'"(\w+)"', re.search(r'setarray \$@GraveMaps\$, (.*?);', ELITES, re.S)[1])
        for name, good in zip(maps, numbers('$@GraveGoods', ELITES), strict=True):
            mobs = {int(mob) for mob in re.findall(rf'^{name},[^\t]+\tmonster\t[^\t]+\t(\d+),', ACT, re.M)}
            with self.subTest(name):
                self.assertTrue(any(names[good] in drops.get(mob, ()) for mob in mobs))


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        reach, hurt, soon = (numbers(f'$@Blow{name}', BLOWS) for name in ('Reach', 'Hurt', 'In'))
        first, second, _ = numbers('.RiderMark', SCRIPT)
        for text in (
                f'every {number("$@BlowRest", BLOWS)} seconds, or every {number("$@BlowRunRest", BLOWS)} with',
                f'Get {reach[0] + 1} cells away within {soon[0] / 1000} seconds',
                f'It takes {hurt[2]}% of your Max HP',
                f'within {reach[0]} cells. Close up',
                f'turn on you within {number(".RobberSees", SCRIPT)} cells',
                f'Every {number(".CrownEvery", SCRIPT)} seconds** he raises',
                f'every {number(".StonesEvery", SCRIPT)} seconds, on up to three',
                f'each takes {number(".StonesHurt", SCRIPT)}% of your Max HP',
                f'answers again {number("$@HeathKingRest", SCRIPT) // 60} minutes',
                f'stands open for {number("$@HeathOpenFor", SCRIPT) // 60} minutes',
                f'makes you {number(".HeadSlow", SCRIPT)}% slower',
                f'he takes {number(".CaughtHurt", SCRIPT)}% of your Max HP',
                f'Down to {first}% of his HP',
                f'Every {number(".ChargeEvery", SCRIPT)} seconds it stamps',
                f'for {number(".ChargeHurt", SCRIPT)}% of your Max HP',
                f'Down to {second}%**',
                f'Every {number(".ReachEvery", SCRIPT)} seconds he stops and reaches for the coffin for '
                f'{number(".ReachLasts", SCRIPT)} seconds. Hit him for {number(".ReachBreak", SCRIPT)}% of his HP',
                f'he gets {number(".ReachHeal", SCRIPT)}% of it back',
                f'every {number(".AxeEvery", SCRIPT)} seconds the axe',
                f'it takes {number(".AxeHurt", SCRIPT)}% of your Max HP',
                f'{number("$@HeathRiderRest", SCRIPT) // 60} minutes later, or at once for 15 Cleaver Shards',
                f'within {number("$@GraveReach", ELITES)} cells of it dies',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_name_each_mounds_goods_when_given_the_scripts_order(self):
        goods = re.findall(r'"([^"]+)"', re.search(r'setarray \$@HeathGoods\$, (.*?);', SCRIPT)[1])
        for i, good in enumerate(goods):
            x, y = NPCS[f'Old Mound#gh{i}']
            self.assertIn(f'The {good}: the mound at {x}, {y}.', WALK)


if __name__ == '__main__':
    unittest.main()
