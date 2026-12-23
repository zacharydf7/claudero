"""Checks the Gathering Garden (npc/custom/garden.txt, #231): its places, its harvests and its guide's numbers.
Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from items import build as items
from stars.build import walk_steps

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/garden.txt').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/garden.md').read_text(encoding='utf-8').split())
MAX_WALK = 17  # max_walk_path in conf/battle/client.conf: a monster refuses to be sent farther


def number(name):
    return int(re.search(r'\.%s = (\d+);' % name, SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.search(r'setarray \.%s, ([\d, ]+);' % name, SCRIPT)[1].split(',')]


class GardenTests(unittest.TestCase):
    def test_beds_should_stand_where_the_script_says_when_placed(self):
        placed = re.findall(r'^garden,(\d+),(\d+),\d\t.*?Planting Bed#(\d)\t4_SOIL', SCRIPT, re.M)
        self.assertEqual([(int(x), int(y), int(bed)) for x, y, bed in placed],
                         [(x, y, bed) for bed, (x, y) in enumerate(zip(numbers('BedX'), numbers('BedY')))])

    def test_beds_should_be_in_walking_reach_when_given_their_holes_and_the_entrance(self):
        beds, holes = (list(zip(numbers(f'{kind}X'), numbers(f'{kind}Y'))) for kind in ('Bed', 'Hole'))
        self.assertEqual(len(holes), 2 * len(beds))
        entrance = next(entry['Enter'] for entry in yaml.safe_load(
            (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8'))['Body'] if entry['Enter']['Map'] == 'garden')
        for bed, place in enumerate(beds):
            walk = walk_steps('garden', place)
            self.assertIn((entrance['X'], entrance['Y']), walk)
            for hole in holes[2 * bed:2 * bed + 2]:
                self.assertLessEqual(walk.get(hole, 999), MAX_WALK, (bed, hole))

    def test_beds_should_never_share_a_kill_when_it_feeds_one(self):
        beds = list(zip(numbers('BedX'), numbers('BedY')))
        for i, (x, y) in enumerate(beds):
            for other in beds[:i]:
                self.assertGreater(max(abs(x - other[0]), abs(y - other[1])), 2 * number('Reach'))

    def test_ripe_harvests_should_sell_for_little_when_given_every_material_at_level_160(self):
        script, (known, _) = items.bodies('trades.txt')['Trades'], items.hunt.item_table()
        for trade in range(1, len(items.array(script, '$@TradeName$'))):
            materials, grown = (items.array(script, f'$@{name}_{trade}') for name in ('TradeItem', 'TradeGrow'))
            self.assertEqual(len(materials), len(grown))
            for item, harvest in zip(materials, grown):
                sell = known[item].get('Sell', known[item].get('Buy', 0) // 2)
                self.assertLessEqual(sell * harvest, 8000, known[item]['Name'])

    def test_guide_should_give_the_scripts_numbers_when_it_explains_the_garden(self):
        words = {3: 'three', 6: 'six', 10: 'ten'}
        low = int(re.search(r'\$@GardenLow = (\d+);', SCRIPT)[1])
        glutton = int(re.search(r"'FellMob == 31601 \? (\d+) : 1", SCRIPT)[1])
        first, extra = map(int, re.search(r'\.@crowd = (\d+) \+ (\d+) \* ', SCRIPT).groups())
        meals = -(-1000 // number('Meal'))
        self.assertEqual(meals, first)
        for text in (f'level {low} or higher', f"within {number('Reach')} cells", f'{words[meals]} make it ripe',
                     f'counts as {words[glutton]}', f'about {words[extra]} more for every extra player',
                     f"{number('Escape')} seconds to beat it"):
            self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
