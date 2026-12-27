"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells, walk_steps
from test_fields import LONGEST_WALK

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/instances.txt').read_text(encoding='utf-8')
INSTANCES = (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8')
ACTS = range(1, 6)


def npcs(act, kind):
    """[(x, y)] of the act's duplicates of one of the runs' NPCs."""
    return [(int(x), int(y)) for x, y in re.findall(
        r'^a%d_deep,(\d+),(\d+),\d+\tduplicate\(%s\)' % (act, kind), SCRIPT, re.M)]


def setup(act, name):
    """The numbers F_DeepSetup gives one of the act's variables."""
    case = SCRIPT.split('F_DeepSetup\t{')[1].split('\tcase %d:' % act)[1]
    return [int(n) for n in re.search(r"'%s(?:,| =) ([\d, ]+);" % name, case)[1].split(', ')]


def entrance(act):
    return tuple(int(n) for n in re.search(r'Map: a%d_deep\s+X: (\d+)\s+Y: (\d+)' % act, INSTANCES).groups())


class ActInstancesTest(unittest.TestCase):
    """The acts' instances stand on maps of our own, which have to fit every objective a run can draw."""

    def room(self, reach, x, y, r):
        """How much of the square of r cells around a spot players can walk to, from 0 to 1."""
        around = range(-r, r + 1)
        return sum((x + i, y + j) in reach for i in around for j in around) / len(around) ** 2

    def test_maps_should_have_ground_for_every_objective_when_given_each_act(self):
        for act in ACTS:
            with self.subTest(act=act):
                reach = walk_steps(f'a{act}_deep', entrance(act))
                # A monster in a pocket nobody can walk to would hold up a run that waits for its kill (#303).
                self.assertEqual(sum(cell in (0, 3, 6) for cell in map_cells(f'a{act}_deep')[2]), len(reach))
                [guide], [ward], relics, braziers = (npcs(act, kind) for kind in (
                    'DeepGuide', 'DeepWard', 'DeepRelic', 'DeepBrazier'))
                self.assertEqual((len(relics), len(braziers)), (10, 4))
                # F_DeepSpawn puts monsters within 4 cells of a relic, a brazier and, for Totems and Champions, a relic.
                for spot in (guide, ward, *relics, *braziers):
                    self.assertIn(spot, reach)
                    self.assertGreaterEqual(self.room(reach, *spot, 4), 0.6, spot)
                self.assertEqual(self.room(reach, *setup(act, 'BossX'), *setup(act, 'BossY'), 5), 1)
                for dx, dy in ((0, 6), (6, 0), (0, -6), (-6, 0)):    # where the last stand's packs come from
                    self.assertGreaterEqual(self.room(reach, guide[0] + dx, guide[1] + dy, 4), 0.6, (dx, dy))
                x0, y0, x1, y1 = setup(act, 'Roam')
                inside = sum(x0 <= x <= x1 and y0 <= y <= y1 for x, y in reach)
                self.assertGreaterEqual(inside / ((x1 - x0 + 1) * (y1 - y0 + 1)), 0.5)

    def test_escorts_should_reach_every_stop_in_one_walk_when_given_each_act(self):
        for act in ACTS:
            with self.subTest(act=act):
                road = [*zip(setup(act, 'EscX'), setup(act, 'EscY'), strict=True)]
                road = [*npcs(act, 'DeepGuide'), *road, (*setup(act, 'BossX'), *setup(act, 'BossY'))]
                for at, to in zip(road, road[1:]):
                    self.assertLessEqual(walk_steps(f'a{act}_deep', at).get(to, 99), LONGEST_WALK, (at, to))


if __name__ == '__main__':
    unittest.main()
