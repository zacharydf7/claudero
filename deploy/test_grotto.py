"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import walk_steps
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/grotto.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act3.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/grotto.md').read_text(encoding='utf-8'))
GATE = (254, 244)


def number(name):
    return int(re.search(rf'\t\.{name} = (\d+);', SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name)}, ([\d,\s]+);', SCRIPT)[1])]


def cells(name):
    return list(zip(numbers(name + 'X'), numbers(name + 'Y'), strict=True))


def placed(name):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_nest,(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


def wall(k):
    """The cells the Grandweaver webs shut: 9 of them, to the east or to the north."""
    x, y = cells('.Mouth')[k]
    return {(x, y + i) if k else (x + i, y) for i in range(9)}


class PlaceTests(unittest.TestCase):
    def setUp(self):
        self.found = reachable('a3_nest', GATE)

    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        chests = placed('Silk-Bound Chest#')
        people = placed('Squire Dalla#') + placed('Eskil#')
        places = cells('$@Captive') + cells('$@Dig') + cells('$@EggWalk') + cells('.End') + cells('.Egg')
        places += chests + people
        self.assertEqual(len(places), 8 + 3 + 2 + 2 + 4 + 2 + 2)
        for x, y in places:
            with self.subTest((x, y)):
                self.assertTrue(any((x + dx, y + dy) in self.found for dx in (-1, 0, 1) for dy in (-1, 0, 1)))

    def test_cavern_should_have_a_way_out_when_either_of_its_mouths_is_shut(self):
        south = (154, 25)
        for k in range(2):
            with self.subTest(k):
                self.assertIn(cells('.Mid')[k], wall(k))
                open_cells = {at for at in self.found if at not in wall(k)}
                seen, queue = {GATE}, [GATE]
                for x, y in queue:
                    for at in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if at in open_cells and at not in seen:
                            seen.add(at)
                            queue.append(at)
                self.assertTrue(any(abs(x - south[0]) <= 3 and abs(y - south[1]) <= 3 for x, y in seen))

    def test_cavern_should_lie_within_the_fights_bounds_when_both_its_mouths_are_shut(self):
        home = tuple(int(n) for n in re.search(r'^a3_nest,(\d+),(\d+)\tboss_monster\tGrandweaver', ACT, re.M).groups())
        bounds = re.search(r'\.MouthTill\[1\]\) && (.+?) &&\s*!isequipped', SCRIPT, re.S)[1]
        bounds = re.sub(r'\s+', ' ', bounds.replace('.@', '').replace('&&', 'and').replace('||', 'or'))
        cavern = walk_steps('a3_nest', home, wall(0) | wall(1))
        self.assertGreater(len(cavern), 1000)
        self.assertEqual([(x, y) for x, y in cavern if not eval(bounds, {'x': x, 'y': y})], [])
        areas = [[int(n) for n in area] for area in re.findall(r'"F_Living", \.Map\$, (\d+), (\d+), (\d+)\)', SCRIPT)]
        self.assertEqual(len(areas), 2)
        for x, y, reach in areas:
            self.assertEqual([at for at in cavern if max(abs(at[0] - x), abs(at[1] - y)) > reach], [])

    def test_moments_should_stand_where_the_minimap_marks_them_when_called(self):
        self.assertEqual(placed('Cocoon#'), cells('$@Captive'))
        self.assertEqual(placed(r"Digger's \w+#"), cells('$@Dig'))


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        kinds = numbers('$@CaptiveKind')
        homes = [[f'{x},{y}' for (x, y), k in zip(cells('$@Captive'), kinds, strict=True) if k == kind] for kind in range(3)]
        homes = [' and '.join(', '.join(home).rsplit(', ', 1)) for home in homes]
        rolls, stages = numbers('.RollMark'), numbers('.WeaverMark')
        for text in (f'The swordsmen are at {homes[0]}, the archers at {homes[1]}, and the priests at {homes[2]}.',
                     f'heal you for {number("PriestHeals")}% of your Max HP', f'after {number("Rest") // 60} minutes',
                     f'come within {number("HornetWakes")} cells, and are twice as fast '
                     f'for {number("HornetDash")} seconds',
                     f'Every {number("SpitEvery")} seconds it rears up',
                     f'along a line of {number("SpitFar")} cells for {number("SpitHurt")}% of your Max HP',
                     f'At {rolls[0]}% and at {rolls[1]}% of its HP', f'rolls up to {number("RollFar")} cells',
                     f'for {number("RollHurt")}% of your Max HP if',
                     f'on its back for {number("OpenFor")} seconds and takes {number("OpenTakes") - 100}% more damage',
                     f'To {stages[0]}% HP', f'To {stages[1]}% HP',
                     f'every {number("ShutEvery")} seconds she webs one of the two ways in shut, '
                     f'for up to {number("ShutFor")} seconds',
                     f'Every {number("WebEvery")} seconds she spits',
                     f'is held in place for {number("HeldFor")} seconds',
                     f'Every {number("EggEvery")} seconds the next one hatches into {number("EggHolds")} small spiders',
                     f'every {number("DropEvery")} seconds she goes up',
                     f'for {number("DropHurt")}% of your Max HP within 2 cells',
                     f'takes {number("DownTakes") - 100}% more damage for {number("DownFor")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
