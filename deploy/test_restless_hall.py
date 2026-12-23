"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_forge import ACT, GUIDE, MOBS, number, numbers
from test_skyfall import reachable

SCRIPT = (Path(__file__).resolve().parents[1] / 'npc/custom/restless_hall.txt').read_text(encoding='utf-8')
MAP = 'a5_beds'
ENTRY = (150, 24)
PLAYER_STEP = 0.15    # seconds a cell at a player's usual speed


def strings(name):
    listed = re.search(r'setarray %s,(.*?);\n' % re.escape(name), SCRIPT, re.S)[1]
    # A string split over two lines is "one " + "string".
    return re.findall(r'"((?:[^"\\]|\\.)*)"', re.sub(r'" \+\s*"', '', listed))


class RestlessHallTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_seat_and_boss(self):
        moved = r'script\t#|duplicate\((?:#|Hall(?:Weapon|Trap))'    # NPCs that a script puts where they're needed
        places = [(int(x), int(y)) for x, y in
                  re.findall(rf'^a5_beds,(\d+),(\d+),[0-9]\t(?!{moved})', SCRIPT, re.M)]
        places += [(int(x), int(y)) for x, y in
                   re.findall(r'^a5_beds,(\d+),(\d+),(?:0\twarp|\d\tduplicate\(Waypoint|0,0\tboss_monster)', ACT, re.M)]
        places += list(zip(numbers('.AtX', SCRIPT), numbers('.AtY', SCRIPT), strict=True))
        self.assertGreater(len(places), 25)
        found = reachable(MAP, ENTRY)
        # A bed or a cup can stand in furniture: what counts is that a player can stand next to it.
        self.assertEqual([(x, y) for x, y in places
                          if not any((x + dx, y + dy) in found for dx in range(-2, 3) for dy in range(-2, 3))], [])

    def test_guests_should_have_three_tales_each_when_given_the_names(self):
        self.assertEqual(len(strings('.Tale$')), 3 * len(strings('.Who$')))
        self.assertEqual(len(strings('.NameTale$')), 3 * len(strings('.Name$')))
        self.assertEqual(len(strings('.Was$')), len(strings('.Name$')))

    def test_heard_tales_should_fit_the_variable_when_given_two_bits_a_guest(self):
        self.assertLess(2 * (len(strings('.Who$')) + len(strings('.Name$'))), 31)

    def test_weapons_should_match_the_slain_when_given_their_order(self):
        slain = [strings(name) for name in ('$@HallSlain$', '$@HallKnown$', '$@HallSkill$')]
        self.assertEqual({len(each) for each in slain}, {6})
        # Seconds: the skill commands take no milliseconds.
        self.assertEqual([0 <= cast <= 3 for cast in numbers('$@HallCast', SCRIPT)], [True] * 6)
        for i, name in enumerate(slain[0]):
            self.assertRegex(MOBS, rf'- Id: {31649 + i}\n    AegisName: \w+\n    Name: Slain {name}\n')

    def test_guide_should_say_what_the_hall_does_when_given_its_numbers(self):
        self.assertEqual((number('.For', SCRIPT), number('.Every', SCRIPT)), (240, 3600))
        self.assertIn('for 4 minutes nobody in the Restless Hall fights', GUIDE)
        self.assertIn('poured once an hour', GUIDE)
        self.assertIn(f'they need {number(".Stand", SCRIPT)} seconds to find their weapons', GUIDE)
        self.assertIn(f'within {number(".Near", SCRIPT)} cells of him', GUIDE)
        self.assertIn(f'Only one of them can fall every {number(".FallsEvery", SCRIPT)} seconds', GUIDE)
        run = int(re.search(r'@CupsEnd = gettimetick\(2\) \+ (\d+);', SCRIPT)[1])
        self.assertIn(f'to the high table in {run} seconds', GUIDE)


if __name__ == '__main__':
    unittest.main()
