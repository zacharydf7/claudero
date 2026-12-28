"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from stars.build import walk_steps
from test_forge import number, numbers
from test_loose_roots import places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/lantern_rise.txt').read_text(encoding='utf-8')
TARRY = (ROOT / 'npc/custom/tarry.txt').read_text(encoding='utf-8')
MAP = 'a6_street'
NPCS = places(MAP, SCRIPT)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
LATE = MOBS[number('.Late', SCRIPT)]
# The groups of each wave: who, how many, the seconds after the group before, and whether they come by the mill gate
WAVES = [list(zip(*(numbers(f'.{name}{wave}', SCRIPT) for name in ('Foe', 'Many', 'After', 'Gate')), strict=True))
         for wave in range(3)]


def spots(name, first=''):
    """The (x, y) of each place in the script's .<name>X and .<name>Y."""
    return list(zip(numbers(f'.{name}X{first}', SCRIPT), numbers(f'.{name}Y{first}', SCRIPT), strict=True))


def words(name):
    """The strings in the script's list of that name."""
    return re.findall(r'"((?:[^"\\]|\\.)*)"', re.search(rf'setarray {re.escape(name)},(.*?);\n', SCRIPT, re.S)[1])


def apart(one, other):
    return max(abs(one[0] - other[0]), abs(one[1] - other[1]))


PEOPLE, WAY = words('.Who$'), spots('Way')
TOWN = numbers('.Town', SCRIPT)


def town(name):
    """What Tarry's list of that name has for each of the people here."""
    listed = re.search(rf'setarray {re.escape(name)}\[1\],(.*?);\n', TARRY, re.S)[1]
    values = re.findall(r'"[^"]*"|[\w.]+', listed)
    return [values[one - 1].strip('"') for one in TOWN]


class LanternRiseTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_street(self):
        found = reachable(MAP, (62, 47))
        listed = {**NPCS, **{f'way {i}': spot for i, spot in enumerate(WAY)}, 'green': (
            number('.GreenX', SCRIPT), number('.GreenY', SCRIPT))}
        self.assertGreater(len(listed), 70)
        self.assertEqual([who for who, (x, y) in listed.items() if not any(
            (x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])

    def test_lists_should_be_where_things_stand_when_given_the_scripts_npcs(self):
        circles, chairs = spots('Circle', '[1]'), spots('Chair')
        self.assertEqual(circles, [NPCS[f'Chalk Circle#pc{i}'] for i in range(1, len(circles) + 1)])
        self.assertEqual(chairs, [NPCS[f'Chair#plchair{i}'] for i in range(len(chairs))])
        self.assertEqual(sum(who.startswith('Lantern#ql') for who in NPCS), number('.Lanterns', SCRIPT))
        self.assertEqual([NPCS[who] for who in PEOPLE], [(47 + 3 * i, 39) for i in range(len(PEOPLE))])
        for i in range(len(PEOPLE)):
            for mark in range(3):
                self.assertIn(f')\t#pl{i}_{mark}\t', SCRIPT)

    def test_people_should_do_what_they_do_in_tarry_when_placed(self):
        self.assertEqual([who.split('#')[0] for who in PEOPLE], [who.split('#')[0] for who in town('$@TownNpc$')])
        self.assertEqual(['#%' in can for can in words('.Can$')], [hurt != '0' for hurt in town('$@TownHurt')])
        self.assertEqual({len(numbers(f'.{name}', SCRIPT)) for name in ('Town', 'Far')}, {len(PEOPLE)})

    def test_way_should_have_no_leg_too_long_to_walk_when_creatures_follow_it(self):
        quay, mill, joins = (number(f'.{name}', SCRIPT) for name in ('Quay', 'Mill', 'MillJoins'))
        self.assertEqual(quay + 1, mill)
        legs = [*zip(WAY[:quay], WAY[1:mill]), *zip(WAY[mill:], [*WAY[mill + 1:], WAY[joins]])]
        # A creature sets off for the next point from up to 3 cells away, and walks 17 cells at most.
        self.assertLessEqual(max(walk_steps(MAP, one)[other] for one, other in legs), number('.Leg', SCRIPT))

    def test_circles_should_reach_the_way_when_the_shortest_arm_stands_on_them(self):
        shortest = min(numbers('.Far', SCRIPT))
        steps = [(round(a[0] + (b[0] - a[0]) * k / 10), round(a[1] + (b[1] - a[1]) * k / 10))
                 for a, b in zip(WAY, WAY[1:]) for k in range(11)]
        for circle, line in zip(spots('Circle', '[1]'), spots('Line', '[1]'), strict=True):
            self.assertLessEqual(min(apart(spot, step) for spot in (circle, line) for step in steps), shortest, circle)

    def test_waves_should_only_have_the_standstills_creatures_when_given_every_group(self):
        for wave in WAVES:
            self.assertEqual(wave[0][2:], (0, 0))
            for foe, many, after, gate in wave:
                self.assertTrue(215 <= MOBS[foe]['Level'] <= 235 and MOBS[foe].get('Class') != 'Boss' and many, foe)
                self.assertIn(gate, (0, 1))
        everyone = {foe for wave in WAVES for foe, *_ in wave}
        self.assertLessEqual({*numbers('.Heavy', SCRIPT), number('.Shusher', SCRIPT)}, everyone)

    def test_chairs_should_be_enough_when_a_full_party_plays(self):
        [most] = map(int, re.findall(r"'Chairs = max\(1, min\((\d+), getmapusers\('Map\$\)\)\) \+ ", SCRIPT))
        self.assertLess(most + 1, len(spots('Chair')))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/places')
        reach, hurt = numbers('.Far', SCRIPT), town('$@TownHurt')
        rows = {row[0]: row for row in re.findall(
            r'\| ([\w -]+) \| (the start|after wave \d) \| ([^|]+) \| (\d+) cells', walk)}
        for i, who in enumerate(PEOPLE):
            name, since, does, far = rows[who.split('#')[0]]
            when = 'the start' if i < 4 else f'after wave {(i - 1) // 3}'
            self.assertEqual((since, int(far)), (when, reach[i]), name)
            self.assertTrue(hurt[i] == '0' or f'{hurt[i]}%' in does, name)
        for i, wave in enumerate(WAVES):
            self.assertRegex(walk, rf'\| {i + 1} \| {sum(many for _, many, *_ in wave)} ')
        tough = numbers('.Tough', SCRIPT)
        for told in (f'{LATE["Hp"]:,} HP', f'level {LATE["Level"]}',
                     f'go again {number(".Rest", SCRIPT)} seconds later',
                     f"The nearest person within {number('.Near', SCRIPT)} cells",
                     f'hits {number(".Link", SCRIPT)}% harder',
                     f'You can hold {number(".Spares", SCRIPT)} between you',
                     f'nobody within {number(".Shush", SCRIPT)} cells of it goes for the next '
                     f'{number(".Hushed", SCRIPT)}',
                     f'He fights for {number(".Fight", SCRIPT)} seconds',
                     f'loses {number(".Left", SCRIPT)}% of their HP',
                     f'double damage for {number(".Out", SCRIPT)} seconds'):
            self.assertIn(told, walk)
        self.assertEqual((tough[0], tough[-1]), (200, 300))
        circles = spots('Circle', '[1]')
        setup = walk[walk.index('**For wave 1:**'):walk.index('## The Latecomer')]
        told = {(int(x), int(y)) for x, y in re.findall(r'at (\d+), (\d+)', setup)}
        self.assertEqual((len(told), told - set(circles)), (8, set()))


if __name__ == '__main__':
    unittest.main()
