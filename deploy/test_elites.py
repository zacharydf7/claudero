"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRAILS = (ROOT / 'npc/custom/elite_trails.txt').read_text(encoding='utf-8')
ACT_3 = (ROOT / 'npc/custom/act3_elites.txt').read_text(encoding='utf-8')


def listed(name, text):
    return re.findall(r'"(\w+)"', re.search(r'setarray %s, ([^;]+);' % re.escape(name), text)[1])


class EliteTests(unittest.TestCase):
    def test_trail_spots_should_stand_on_their_map_when_numbered(self):
        suns, tides = listed('$@SunMaps$', TRAILS), listed('$@TideMaps$', TRAILS)
        each = int(re.search(r'\.Spots = (\d+);', TRAILS)[1])
        spots = re.findall(r'^(\w+),1,1,0\t.*\t((?:Scorched Ground|Seawater)#\d+)\t4_', TRAILS, re.M)
        self.assertEqual(spots, [(place, f'{"Scorched Ground" if n < len(suns) else "Seawater"}#{n * each + k}')
                                 for n, place in enumerate(suns + tides) for k in range(each)])

    def test_rustles_should_stand_on_their_map_when_numbered(self):
        self.assertEqual(re.findall(r'^(\w+),1,1,0\t.*\tRustle#jb(\d+)\t', ACT_3, re.M),
                         [(place, str(n)) for n, place in enumerate(listed('$@JungleMaps$', ACT_3))])

    def test_every_map_should_have_a_material_when_an_act_3_elite_dies(self):
        for region, text in (('Jungle', ACT_3), ('Tide', TRAILS)):
            goods = re.search(rf'setarray \$@{region}Goods, ([^;]+);', text)[1].split(',')
            self.assertEqual(len(goods), len(listed(f'$@{region}Maps$', text)), region)


if __name__ == '__main__':
    unittest.main()
