"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

import yaml

from test_forge import number, numbers
from test_loose_roots import places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/house_rules.txt').read_text(encoding='utf-8')
MAP = 'a6_house'
NPCS = places(MAP, SCRIPT)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
HOUSE = MOBS[number('.House', SCRIPT)]
LAST = number('.Last', SCRIPT)
TICK = number('.Tick', SCRIPT) / 1000
WALK = 0.15     # seconds a cell takes somebody without anything faster


def words(name):
    return re.findall(r'"([^"]*)"', re.search(rf'setarray \{name}\$(?:\[\d+\])?, (.*?);', SCRIPT, re.S)[1])


def cells(name):
    """{1: (x, y), ...} of an array whose first is number 1."""
    xs, ys = ([int(n) for n in re.search(rf'setarray \.{name}{axis}\[1\], (.*?);', SCRIPT, re.S)[1].split(',')]
              for axis in 'XY')
    return dict(enumerate(zip(xs, ys, strict=True), 1))


SQUARES, FIELDS = cells(''), cells('Field')
KINDS = dict(enumerate(map(int, re.search(r'setarray \.Kind\[2\], (.*?);', SCRIPT, re.S)[1].split(',')), 2))
NAMES = words('.Kind')
LADDERS = {int(a): int(b) for a, b in re.findall(r'setarray \.Up\[(\d+)\], (\d+);', SCRIPT)}
WIKI = (ROOT / 'portal/src/wiki/house.md').read_text(encoding='utf-8')


def seconds(name):
    return number(name, SCRIPT) * TICK


class HouseRulesTests(unittest.TestCase):
    def test_squares_should_follow_each_other_when_given_the_spiral(self):
        self.assertEqual(sorted(SQUARES), [*range(1, LAST + 1)])
        self.assertEqual({abs(SQUARES[n][0] - SQUARES[n + 1][0]) + abs(SQUARES[n][1] - SQUARES[n + 1][1])
                          for n in range(1, LAST)}, {8})
        self.assertEqual(len({*SQUARES.values()}), LAST)
        self.assertEqual((sorted(KINDS), LADDERS), ([*range(2, LAST + 1)], {5: 9, 11: 15, 17: 21}))
        self.assertEqual({NAMES[KINDS[n]] for n in LADDERS}, {'ladder'})

    def test_places_should_be_reachable_when_walking_in(self):
        found = reachable(MAP, START)
        listed = {**{f'square {n}': spot for n, spot in SQUARES.items()},
                  **{f'field {n}': spot for n, spot in FIELDS.items()},
                  **{who: spot for who, spot in NPCS.items() if spot != (1, 1)}}
        self.assertEqual([who for who, (x, y) in listed.items() if not any(
            (x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])
        # The House's piece stands beside the middle of a square, and the two dice south of it.
        self.assertEqual([n for n, (x, y) in SQUARES.items()
                          if not {(x + 2, y + 2), (x - 2, y - 2), (x + 1, y - 2)} <= found], [])

    def test_fields_should_fill_the_middle_when_put_side_by_side(self):
        side = [(x + dx, y + dy) for x, y in FIELDS.values() for dx in range(-4, 4) for dy in range(-6, 6)]
        reach = number('.Gold', SCRIPT)
        middle = number('.MidX', SCRIPT), number('.MidY', SCRIPT)
        self.assertEqual(sorted(side), sorted((x, y) for x in range(middle[0] - reach, middle[0] + reach)
                                              for y in range(middle[1] - reach, middle[1] + reach)))

    def test_safe_field_should_be_in_reach_when_the_die_has_fallen(self):
        """From any cell of the middle to the nearest one of any field, at a plain walk."""
        farthest = max(max(abs(x - fx) - 4, abs(y - fy) - 6, 0) for x in range(58, 82) for y in range(58, 82)
                       for fx, fy in FIELDS.values())
        self.assertLess(farthest * WALK + 1.5, seconds('.Lead'))
        self.assertLess(number('.Lead', SCRIPT), number('.Every', SCRIPT))

    def test_everything_drawn_should_do_something_when_its_number_comes_up(self):
        for name, start in (('Card', 'S_Card:'), ('Offer', 'OnOffer:')):
            body = SCRIPT[SCRIPT.index(f'\n{start}'):]
            body = body[:body.index('\n\n')]
            self.assertEqual([int(n) for n in re.findall(r'\tcase (\d+):', body)],
                             [*range(len(words(f'.{name}')))], name)
        self.assertEqual(len(words('.Card')), len(words('.CardDoes')))
        self.assertEqual(len(words('.Ow')), 4)

    def test_dice_should_have_a_look_for_each_number_when_given_the_sprites(self):
        die = number('.Die', SCRIPT)
        for n in range(1, 7):
            thing = json.loads((ROOT / f'deploy/sprites/die_{n}.json').read_text(encoding='utf-8'))
            self.assertEqual((thing['id'], thing['top']), (die + n, n))
            self.assertIn(die + n, MOBS)

    def test_wrong_call_should_cost_what_a_right_one_pays_when_somebody_only_guesses(self):
        call = SCRIPT.split('\nOnCall:')[1].split('\n\tend;')[0]
        right, wrong = call.split('\n\t} else {')
        self.assertEqual([re.findall(r'callsub\(S_Back, (.+?)\)', half) for half in (right, wrong)],
                         [['1, .Back'], ['0, .Back']])
        self.assertLess(number('.Cheats', SCRIPT), 50)

    def test_squares_should_match_the_scripts_when_given_the_walkthroughs_table(self):
        listed = {kind: [int(n) for n in squares.split(', ')]
                  for kind, squares in re.findall(r'^\| (\w+) \| (\d[\d, ]*) \|', WIKI, re.M)}
        self.assertEqual(listed, {name.capitalize(): [n for n, kind in KINDS.items() if NAMES[kind] == name]
                                  for name in NAMES[1:]})

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/house')
        for told in (f"It's level {HOUSE['Level']} and has {HOUSE['Hp']:,} HP",
                     f'{number(".Pieces", SCRIPT)} Spare Pieces',
                     f'You have {seconds(".Call"):.0f} seconds after it stops',
                     f'stands still for {seconds(".DuelFor"):.0f} seconds',
                     f'in the middle of the square for {seconds(".LockFor"):.0f} seconds',
                     f"1% of the House's HP, up to {number('.MostLead', SCRIPT)}%",
                     f'Every {seconds(".Every"):.0f} seconds, a die falls', f'{seconds(".Lead"):.0f} seconds later',
                     f'loses {number(".Hurt", SCRIPT)}% of their HP',
                     f'Down to {number(".LiesFrom", SCRIPT)}% of its HP',
                     'At {}% and at {}%'.format(*numbers('.BetAt', SCRIPT)),
                     f'an even number within {seconds(".BetFor"):.0f} seconds',
                     f'the House loses {number(".BetPays", SCRIPT)}% of its HP'):
            self.assertIn(told, walk)
        self.assertEqual((number('.Cheats', SCRIPT), number('.Back', SCRIPT)), (40, 3))
        self.assertGreater(number('.Lies', SCRIPT), 50)
        for spot in ((number('.MidX', SCRIPT), number('.MidY', SCRIPT)), NPCS['Fair Play#hr']):
            self.assertIn('{}, {}'.format(*spot), walk)


START = tuple(next(mob['Enter'][axis] for mob in yaml.safe_load(
    (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8'))['Body'] if mob['Id'] == 154) for axis in 'XY')

if __name__ == '__main__':
    unittest.main()
