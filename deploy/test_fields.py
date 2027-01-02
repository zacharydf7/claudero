"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from items.build import array
from stars.build import act_areas, walk_steps
from test_skyfall import reachable

CUSTOM = Path(__file__).resolve().parents[1] / 'npc/custom'
SCRIPTS = '\n'.join(path.read_text(encoding='utf-8') for path in sorted(CUSTOM.rglob('*.txt')))
OURS = (r'a1_(?:(?:fild|dun|ember)0\d|den)|a2_(?:fild0[1-8]|crypt|(?:hive|dun|glass)0\d|sealed)|'
        r'a3_(?:(?:fild|root|dun|tide)0\d|cove|isle|lib|nest|shrine|wreck)|'
        r'a4_(?:(?:fild|abbey|dun|fire|soul|crypt)0\d|shore)|'
        r'a5_(?:(?:fild|wyrm|ice|tem|dun|vault)0\d|forge|isles|coil|rime|works|beds|heart)|'
        r'a6_(?:roots|vale[12]|ground|draft|gnawed)')
WAYPOINTS = {name: waypoint for name, _, _, waypoint in act_areas() if re.fullmatch(OURS, name)}
NOWHERE = {(0, 0), (1, 1), (2, 2)}    # anywhere on the map, and where scripts keep the NPCs they move into place
# Clicked from next to them: the Heart itself, over the fire, two of Windscar's anchor posts, in a bridge's rails, the
# Great Nest, the Needle's pillar, and the Allfather's chair.
HANGING = {'a5_heart': {(160, 195)}, 'a5_fild01': {(197, 137), (203, 137), (354, 331)}, 'a5_fild02': {(218, 222)},
           'a5_tem03': {(221, 190)}}
LONGEST_WALK = 14  # what a monster walks around a corner (OFFICIAL_WALKPATH, src/map/unit.cpp)
# The spots each area's own script keeps apart from the map's name
SPOTS = {'a1_fild01': ('greenwood', ['.Sign']), 'a1_fild02': ('spore_hollow', ['.Swarm']),
         'a1_fild03': ('wolfrun_hills', ['.RouteA', '.RouteB']), 'a1_fild04': ('haunted_woods', ['.Route']),
         'a1_fild05': ('fallowfield', ['.Cart', '.Way', '.Stop']),
         'a1_fild07': ('adderstone', ['$@GulchWarm', '$@GulchFire']),
         'a1_fild08': ('mirefen', ['.Drum', '.Route', '.Ambush']),
         'a1_dun03': ('moonlit_hollows', ['.Route']), 'a1_dun04': ('moonlit_hollows', ['.Lantern']),
         'a1_ember01': ('ember_road', ['.Home']),
         'a2_fild01': ('sunscorch', ['.Glint']), 'a2_hive02': ('burrow', ['.Water']), 'a2_glass01': ('glassfall', ['.']),
         'a3_root01': ('rootdeep', ['$@RootHole', '$@RootFree']), 'a3_root02': ('rootdeep', ['.Vein']),
         'a3_nest': ('grotto', ['$@Captive', '$@Dig', '$@EggWalk', '.Egg', '.End', '.Mid', '.Mouth']),
         'a3_cove': ('cove', ['$@Rack', '.Home', '.Quiet']), 'a3_isle': ('drowned_isle', ['$@Aim', '.Lost']),
         'a3_dun01': ('drowned_temple', ['.Lead']), 'a3_dun02': ('drowned_temple', ['$@Font']),
         'a3_dun03': ('tyrants_throne', ['.Stone']), 'a3_lib': ('archive', ['$@Lectern', '$@Psalm']),
         'a3_wreck': ('shipgraveyard', ['.Flood', '.Out']),
         'a5_isles': ('windscar_adrift', ['$@Fly', '.Stop']), 'a5_coil': ('cloudbreak_coil', ['.To', '$@March']),
         'a5_rime': ('rimeholt_asunder', ['.Start', '.Mark', '.Step']), 'a5_vault01': ('allfathers_vault', ['$@Hall'])}


def places(script, name):
    """[(x, y)] of the arrays <name>X and <name>Y in one of npc/custom's files."""
    text = (CUSTOM / f'{script}.txt').read_text(encoding='utf-8')
    xs, ys = ([int(n) for part in re.findall(r'setarray %s(?:\[\d+\])?,([\d,\s]+);' % re.escape(name + axis), text)
               for n in part.split(',')] for axis in 'XY')
    assert xs, (script, name)
    return list(zip(xs, ys, strict=True))


def reached(name, waypoint):
    """Every cell players get to from the waypoint, on foot, by the area's own warps and through the crypt's doors."""
    over = {(int(x), int(y)): (int(to_x), int(to_y)) for x, y, to_x, to_y in re.findall(
        rf'^{name},(\d+),(\d+),0\twarp\t[^\t]+\t\d+,\d+,{name},(\d+),(\d+)', SCRIPTS, re.M)}
    if name == 'a2_crypt':
        over |= {(door + 1, 212): (door + 2, 224) for door in array(SCRIPTS, '$@CryptDoorX')}
    return reachable(name, waypoint, over)


class FieldsTests(unittest.TestCase):
    """These fields and dungeons stand on maps of our own, so nothing official vouches for their cells."""

    def test_field_spots_should_be_reachable_when_players_start_at_the_waypoint(self):
        self.assertEqual(len(WAYPOINTS), 97)
        for name, waypoint in WAYPOINTS.items():
            with self.subTest(name):
                steps = reached(name, waypoint)
                # F_MapPower takes the map's levels and getareaunits an area's corners, not a spot.
                spots = {(int(x), int(y)) for x, y in re.findall(
                    rf'(?<!F_MapPower", ")\b{name}"?, ?(\d+), ?(\d+)(?!, ?\d+, ?\d+|\d)', SCRIPTS)}
                if name in SPOTS:
                    script, arrays = SPOTS[name]
                    spots.update(*(places(script, array) for array in arrays))
                    text = (CUSTOM / f'{script}.txt').read_text(encoding='utf-8')
                    spots.update((int(x), int(y)) for x, y in re.findall(r'movenpc [^;]*?, (\d+), (\d+);', text))
                self.assertGreater(len(spots), 5)
                self.assertEqual(sorted(spots - NOWHERE - HANGING.get(name, set()) - set(steps)), [])

    def test_loops_should_be_short_enough_to_walk_when_given_every_leg(self):
        for name, script, array in (('a1_fild03', 'wolfrun_hills', '.RouteA'), ('a1_fild03', 'wolfrun_hills', '.RouteB'),
                                    ('a1_fild04', 'haunted_woods', '.Route')):
            points = places(script, array)
            for a, b in zip(points, points[1:] + points[:1]):
                with self.subTest(script=script, array=array, a=a, b=b):
                    self.assertLessEqual(walk_steps(name, a).get(b, 99), LONGEST_WALK)

    def test_herald_should_reach_the_shrine_door_when_given_every_leg(self):
        points = places('moonlit_hollows', '.Route')
        for a, b in zip(points, points[1:]):
            with self.subTest(a=a, b=b):
                self.assertLessEqual(walk_steps('a1_dun03', a).get(b, 99), LONGEST_WALK)

    def test_spawns_should_have_room_when_given_each_box(self):
        for name, waypoint in WAYPOINTS.items():
            steps = reached(name, waypoint)
            for x, y, xs, ys, amount in re.findall(
                    rf'^{name},(\d+),(\d+),(\d+),(\d+)\t(?:boss_)?monster\t[^\t]+\t\d+,(\d+)', SCRIPTS, re.M):
                x, y, xs, ys = map(int, (x, y, xs, ys))
                if xs:
                    cells = [(i, j) in steps for i in range(x - xs + 1, x + xs) for j in range(y - ys + 1, y + ys)]
                    self.assertGreaterEqual(sum(cells), 5 * int(amount), (name, x, y))
                    # mob_spawn tries eight of these cells, then the middle one, and then the whole map
                    self.assertTrue((x, y) in steps or (1 - sum(cells) / len(cells)) ** 8 < .001, (name, x, y))


if __name__ == '__main__':
    unittest.main()
