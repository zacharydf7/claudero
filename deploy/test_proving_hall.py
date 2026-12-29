"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

import proving_hall as build
from stars.build import map_cells
from world_root import strings

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = build.SCRIPT.read_text(encoding='utf-8')
LABYRINTH = build.LABYRINTH.read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/hall.md').read_text(encoding='utf-8').split())
MAP = 'a6_prove'
WALKABLE = 0, 3, 6
TRIALS = json.loads(build.render())['trials']


def table(name):
    return [int(n) for n in re.findall(r'-?\d+', re.search(r'setarray %s, (.*?);' % re.escape(name), SCRIPT, re.S)[1])]


def number(name):
    return int(re.search(r'%s = (\d+);' % re.escape(name), SCRIPT)[1])


class ProvingHallTests(unittest.TestCase):
    def assert_open(self, x, y, what):
        width, _, cells = map_cells(MAP)
        self.assertIn(cells[y * width + x], WALKABLE, (what, x, y))

    def test_places_should_be_open_ground_when_given_every_cell_the_trials_use(self):
        for name in ('Arm', 'Post'):
            for x, y in zip(table(f'.{name}X'), table(f'.{name}Y'), strict=True):
                self.assert_open(x, y, name)
        self.assert_open(number('.RingX'), number('.RingY'), 'Ring')
        # The well and the trough are solid, and work from 3 cells away.
        width, _, cells = map_cells(MAP)
        for name in ('Well', 'Trough'):
            x, y = number(f'.{name}X'), number(f'.{name}Y')
            self.assertTrue(any(cells[(y + j) * width + x + i] in WALKABLE for i in range(-3, 4) for j in range(-3, 4)), name)
        # The March's walkers and the Stream's rows come in on the lane.
        for y in range(58, 70):
            self.assert_open(122, y, 'March')
        for y in range(58, 69):
            for x in (117, 103, 92 if y == 59 else 89):
                self.assert_open(x, y, 'Stream')

    def test_doors_should_close_every_way_in_when_all_four_are_shut(self):
        width, height, cells = map_cells(MAP)
        shut = {(x + (i if door < 2 else 0), y + (0 if door < 2 else i))
                for door, (x, y) in enumerate(zip(table('.DoorX'), table('.DoorY'), strict=True)) for i in range(8)}
        seen, todo = {(64, 58)}, [(64, 58)]
        while todo:
            x, y = todo.pop()
            for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if near not in seen and near not in shut and cells[near[1] * width + near[0]] in WALKABLE:
                    seen.add(near)
                    todo.append(near)
        self.assertLess(len(seen), 1500)
        floors = [(number('.RingX'), number('.RingY')), (number('.WellX'), number('.WellY')), (117, 64),
                  (number('.FlagX'), number('.FlagY'))]
        self.assertEqual([floor for floor in floors if floor in seen], [])

    def test_trials_should_have_every_column_when_given_the_table(self):
        self.assertEqual(len(TRIALS), 8)
        for name in ('.Floor', '.Limit', '.Faster', '.Built'):
            self.assertEqual(len(table(name)), 8, name)

    def test_first_doors_should_be_two_floors_when_only_the_built_trials_can_come(self):
        first = {floor for floor, built in zip(table('.Floor'), table('.Built')) if built}
        self.assertGreater(len(first), 1)

    def test_every_god_should_have_a_favor_when_given_the_labyrinths_list(self):
        first = int(re.search(r'\t\.Gods = (\d+);', LABYRINTH)[1])
        families = strings(LABYRINTH, '.FavFamily$')
        self.assertEqual([trial['god'] for trial in TRIALS], families[first:])
        self.assertEqual(len(strings(LABYRINTH, '.FavName$')), first + len(TRIALS))

    def test_page_data_should_be_current_when_given_the_scripts(self):
        self.assertEqual(json.loads(build.OUT.read_text(encoding='utf-8')), json.loads(build.render()))

    def test_favor_text_should_fill_in_the_points_when_given_a_greater_favor(self):
        self.assertIn('takes 15% of the Max HP of the monster nearest', build.favor_text(LABYRINTH, 20, 3))
        self.assertEqual(build.favor_text(LABYRINTH, 27, 3),
                         "You deal 4.5% more damage for each tenth of your HP that's missing.")

    def test_guide_should_match_the_script_when_given_the_trials(self):
        for trial, limit in zip(TRIALS, table('.Limit')):
            self.assertIn(f"- **{trial['name']}** ({limit} seconds):", GUIDE)
            self.assertIn(f"- **{trial['favor']['name']}** ({trial['god']}, {trial['name']}):", GUIDE)
        faster = [f'{n} seconds shorter' for n in table('.Faster') if n]
        self.assertEqual(re.findall(r'\d seconds shorter', GUIDE), faster)
        self.assertIn(f'It costs {table(".ShopCost")[0]} straw', GUIDE)


if __name__ == '__main__':
    unittest.main()
