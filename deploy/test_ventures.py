"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from stars.build import map_cells, walk_steps
from test_fields import LONGEST_WALK
from test_loose_roots import places

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = (ROOT / 'npc/custom/ventures.txt').read_text(encoding='utf-8')
INSTANCES = (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8')
FEAST, MINES, HOARD, TOURNAMENT, CARAVAN, TEMPLE, ABBEY = MAPS = (
    ('a1_feast', 1), ('a4_mines', 2), ('dra_hoard', 4), ('tou_ring', 5), ('a2_caravan', 6), ('a3_temple', 7),
    ('a5_abbey', 8))


def setup(venture, *names):
    """What F_VenSetup gives a Venture's variables: a cell of two numbers, or the cells of two lists."""
    case = SCRIPT.split('F_VenSetup\t{')[1].split(f'\tcase {venture}:')[1]
    values = [[int(n) for n in re.search(rf"'{name}(?:,| =) ([\d,\s]+);", case)[1].split(',')] for name in names]
    return [*zip(*values, strict=True)]


class VentureMonstersTest(unittest.TestCase):
    def test_venture_monsters_should_take_damage_from_every_element_when_called(self):
        # ENDGAME.md's immunity rule. Normal Venture runs spawn their monsters (VEN_ in db/import/mob_db.yml) as the
        # database has them; only Empowered runs go through F_WayScale (npc/custom/waystones.txt), which caps elements.
        table = {}
        for path in ('db/re/attr_fix.yml', 'db/import/attr_fix.yml'):
            for entry in yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))['Body']:
                for attack, row in entry.items():
                    if attack != 'Level':
                        for defense, rate in row.items():
                            table.setdefault((defense, entry['Level']), {})[attack] = rate
        mobs = yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
        for mob in mobs:
            if str(mob.get('AegisName', '')).startswith('VEN_'):
                with self.subTest(mob=mob['Name']):
                    rates = table[(mob.get('Element', 'Neutral'), mob.get('ElementLevel', 1))]
                    self.assertEqual([attack for attack, rate in rates.items() if rate <= 0], [])


class VentureMapsTest(unittest.TestCase):
    """Seven Ventures stand on maps of our own (#306), which have to fit every stage of their runs."""

    def reach(self, name):
        x, y = (int(n) for n in re.search(rf'Map: {name}\s+X: (\d+)\s+Y: (\d+)', INSTANCES).groups())
        return walk_steps(name, (x, y))

    def check_room(self, reach, cells, r, least):
        """How much of the square of r cells around each spot players can walk to."""
        for x, y in cells:
            around = range(-r, r + 1)
            room = sum((x + i, y + j) in reach for i in around for j in around) / len(around) ** 2
            self.assertIn((x, y), reach)
            self.assertGreaterEqual(room, least, (x, y))

    def test_maps_should_have_no_ground_out_of_reach_when_given_the_way_in(self):
        # A monster in a pocket nobody can walk to would hold up a run that waits for its kill (#303).
        for name, _ in {*MAPS} - {HOARD}:    # the Hoard's nest has a test of its own
            with self.subTest(name):
                self.assertEqual(sum(cell in (0, 3, 6) for cell in map_cells(name)[2]), len(self.reach(name)))

    def test_people_and_finds_should_be_within_reach_when_given_each_map(self):
        # The other end of the nest's ledges, and the challenger up in the stands, who jumps down by himself.
        apart = {'Tunnel Ledge#204', 'Masked Challenger#205'}
        for name, _ in MAPS:
            with self.subTest(name):
                reach, people = self.reach(name), places(name, SCRIPT)
                out = {who for who, (x, y) in people.items()
                       if not any((x + i, y + j) in reach for i in (-1, 0, 1) for j in (-1, 0, 1))}
                self.assertEqual(out, {who for who in people if who in apart or who.startswith('Spectator')})

    def test_the_feast_should_have_room_for_its_packs_clutches_and_king_when_given_mossbrook(self):
        reach = self.reach(FEAST[0])
        self.check_room(reach, setup(FEAST[1], 'PackX', 'PackY'), 5, .7)
        self.check_room(reach, setup(FEAST[1], 'NestX', 'NestY'), 3, .7)
        self.check_room(reach, setup(FEAST[1], 'BossX', 'BossY'), 9, .85)

    def test_the_mines_should_have_room_around_every_drill_when_given_the_five_chambers(self):
        chambers = setup(MINES[1], 'ChamberX', 'ChamberY')
        self.assertEqual(len(chambers), 5)
        self.check_room(self.reach(MINES[0]), chambers, 8, .85)

    def test_the_nest_should_be_shut_off_and_found_by_its_box_when_given_the_hoard(self):
        x0, x1 = (int(n) for n in re.search(r'\.@x > (\d+) && \.@x < (\d+)\)\t// in the nest', SCRIPT).groups())
        y0 = int(re.search(r'\.@y > (\d+) && [^\n]*// in the nest', SCRIPT)[1])
        tunnels, nest = self.reach(HOARD[0]), walk_steps(HOARD[0], setup(HOARD[1], 'BossX', 'BossY')[0])
        self.assertFalse({*tunnels} & {*nest})
        self.assertFalse([cell for cell in tunnels if x0 < cell[0] < x1 and cell[1] > y0])
        self.assertFalse([cell for cell in nest if not (x0 < cell[0] < x1 and cell[1] > y0)])
        self.assertEqual(sum(cell in (0, 3, 6) for cell in map_cells(HOARD[0])[2]), len(tunnels) + len(nest))
        piles = [at for who, at in places(HOARD[0], SCRIPT).items()
                 if who.startswith(('Treasure Pile', 'Gilded Hoard'))]
        self.assertEqual(len(piles), 16)
        self.check_room(tunnels, piles, 4, .75)

    def test_the_ledges_should_lead_across_when_the_shadow_wakes(self):
        tunnels, nest = self.reach(HOARD[0]), walk_steps(HOARD[0], setup(HOARD[1], 'BossX', 'BossY')[0])
        for ledge, here, there in (('Nest Ledge', tunnels, nest), ('Tunnel Ledge', nest, tunnels)):
            x, y = re.search(rf"\t{ledge}#204\t.*?warp instance_mapname\('Map\$\), (\d+), (\d+);", SCRIPT,
                             re.S).groups()
            self.assertIn(places(HOARD[0], SCRIPT)[f'{ledge}#204'], here)
            self.assertIn((int(x), int(y)), there)

    def test_the_ring_should_be_open_and_its_whole_crowd_should_cheer_when_given_the_tournament(self):
        reach = self.reach(TOURNAMENT[0])
        self.check_room(reach, setup(TOURNAMENT[1], 'RingX', 'RingY'), 13, .95)
        self.check_room(reach, setup(TOURNAMENT[1], 'GateX', 'GateY'), 2, .9)
        crowd = [who for who in places(TOURNAMENT[0], SCRIPT) if who.startswith('Spectator')]
        self.assertEqual(len(crowd), int(re.search(r'F_TourCheer\t\{\s+for \(\.@i = 0; \.@i < (\d+);', SCRIPT)[1]))

    def test_the_camel_should_reach_every_waypoint_in_one_walk_when_given_the_road(self):
        road = setup(CARAVAN[1], 'RoadX', 'RoadY')
        self.assertIn(road[0], [at for who, at in places(CARAVAN[0], SCRIPT).items() if who.startswith('Pack Camel')])
        for at, to in zip(road, road[1:]):
            self.assertLessEqual(walk_steps(CARAVAN[0], at).get(to, 99), LONGEST_WALK, (at, to))
        [ends], [at] = ([row for row in zip(*setup(CARAVAN[1], name))] for name in ('RoadEnd', 'AmbushAt'))
        self.assertEqual(ends[-1], len(road) - 1)
        self.assertFalse(set(at) & set(ends))    # an ambush there would spring on the next stage

    def test_ambushes_wagons_and_ashur_should_have_room_when_given_the_road(self):
        reach = self.reach(CARAVAN[0])
        self.assertEqual(len(setup(CARAVAN[1], 'AmbushX', 'AmbushY')), 2 * len(setup(CARAVAN[1], 'AmbushAt')))
        self.check_room(reach, setup(CARAVAN[1], 'AmbushX', 'AmbushY'), 2, .9)
        self.check_room(reach, setup(CARAVAN[1], 'NestX', 'NestY'), 3, .6)
        self.check_room(reach, setup(CARAVAN[1], 'BossX', 'BossY'), 9, .8)

    def test_ambushers_should_reach_the_camel_in_one_walk_when_they_spring_up(self):
        # A monster sent farther than it can walk in one go stays where it is.
        road, ambushes = setup(CARAVAN[1], 'RoadX', 'RoadY'), setup(CARAVAN[1], 'AmbushX', 'AmbushY')
        for i, (x, y) in enumerate(ambushes):
            steps = walk_steps(CARAVAN[0], road[setup(CARAVAN[1], 'AmbushAt')[i // 2][0]])
            far = max(steps.get((x + a, y + b), 0) for a in range(-2, 3) for b in range(-2, 3))
            self.assertLessEqual(far, LONGEST_WALK, (x, y))

    def test_the_temple_should_have_room_for_each_stage_when_given_the_moons_court(self):
        reach = self.reach(TEMPLE[0])
        self.check_room(reach, setup(TEMPLE[1], 'WheelX', 'WheelY'), 4, .5)    # where its guard has to stay
        self.check_room(reach, setup(TEMPLE[1], 'PackX', 'PackY'), 5, .9)
        self.check_room(reach, setup(TEMPLE[1], 'SurfX', 'SurfY'), 4, .7)
        self.check_room(reach, setup(TEMPLE[1], 'CrystalX', 'CrystalY'), 1, 1)

    def test_acolytes_should_reach_their_wheel_in_one_walk_when_they_climb_out(self):
        rush = [*zip(*([int(n) for n in re.search(rf"'Rush{axis}, ([\d, ]+);", SCRIPT)[1].split(',')] for axis in 'XY'))]
        wheels = setup(TEMPLE[1], 'WheelX', 'WheelY')
        self.assertEqual(len(rush), 3 * len(wheels))
        for i, (x, y) in enumerate(rush):
            steps = walk_steps(TEMPLE[0], wheels[i // 3])
            far = max(steps.get((x + a, y + b), 99) for a in range(-1, 2) for b in range(-1, 2))
            self.assertLessEqual(far, LONGEST_WALK, (x, y))

    def test_the_treasury_should_be_shut_off_when_its_door_is_closed(self):
        x, y, size = (int(n) for n in re.search(
            r'setwall instance_mapname\("a3_temple"\), (\d+), (\d+), (\d+), 6,', SCRIPT).groups())
        wall, people = {(x + i, y) for i in range(size)}, places(TEMPLE[0], SCRIPT)
        self.assertIn(people['Treasury Door#207'], wall)
        self.assertLessEqual(wall, set(self.reach(TEMPLE[0])))    # setwall does nothing when its first cell is blocked
        self.assertNotIn(people['Reliquary#207'], walk_steps(TEMPLE[0], people['Diver Talo#207'], wall))

    def test_the_monastery_should_have_room_for_each_stage_when_given_its_courts(self):
        reach = self.reach(ABBEY[0])
        self.check_room(reach, setup(ABBEY[1], 'PackX', 'PackY'), 6, .9)
        self.check_room(reach, setup(ABBEY[1], 'MasterX', 'MasterY'), 10, .9)
        self.check_room(reach, setup(ABBEY[1], 'BossX', 'BossY'), 9, .85)


if __name__ == '__main__':
    unittest.main()
