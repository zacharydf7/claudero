"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import struct
import unittest
from pathlib import Path

from stars.build import map_cells
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/drowned_isle.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act3.txt').read_text(encoding='utf-8')
MAP = (ROOT / 'client-patch/data/a3_isle.rsw').read_bytes()
CANNON = '아인브로크\\\\대포.rsm'.encode('cp949')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/isle.md').read_text(encoding='utf-8'))


def number(name):
    return int(re.search(rf'\t{re.escape(name)} = (\d+);', SCRIPT)[1])


def cells(name):
    x, y = ([int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name + axis)}, ([\d,\s]+);', SCRIPT)[1])]
            for axis in 'XY')
    return list(zip(x, y, strict=True))


def placed(name=''):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_isle,(\d+),(\d+),4\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        found = reachable('a3_isle', (157, 39))
        places = placed() + cells('$@Aim')
        self.assertEqual(len(places), 4 + 2 + 3 + 2 + 12)
        self.assertEqual([at for at in places if at not in found], [])

    def test_keepsakes_should_lie_where_the_pilgrims_look_when_called(self):
        self.assertEqual(placed('Something Small'), cells('.Lost'))

    def test_gate_aim_should_reach_the_hymnbreaker_when_he_stands_where_he_spawns(self):
        x, y = [int(n) for n in re.search(r'^a3_isle,(\d+),(\d+)\tboss_monster\tThe Hymnbreaker', ACT, re.M).groups()]
        aim_x, aim_y = cells('$@Aim')[5]
        self.assertLessEqual(max(abs(x - aim_x), abs(y - aim_y)), number('.OursReach'))

    def test_shallows_should_be_under_water_when_the_southwest_cannon_aims_at_them(self):
        (x, y), (width, _, kinds) = cells('$@Aim')[8], map_cells('a3_isle')
        self.assertEqual(kinds[y * width + x], 3)

    def test_client_should_open_the_map_with_the_cannons_when_given_its_file_names(self):
        names = (ROOT / 'client-patch/data/resnametable.txt').read_bytes()
        self.assertNotIn(b'a3_isle.rsw#', names)

    def test_guns_should_have_their_model_powder_and_gunners_when_called(self):
        width, height = 300, 300
        models = [(x / 5 + width / 2 - .5, z / 5 + height / 2 - .5) for x, _, z in
                  (struct.unpack_from('<3f', MAP, m.start() + 160) for m in re.finditer(CANNON, MAP))]
        self.assertEqual(len(models), 4)
        for x, y in cells('$@Gun'):
            self.assertLessEqual(min(max(abs(x - model_x), abs(y - model_y)) for model_x, model_y in models), 4)
        gunners = [(int(x), int(y)) for x, y in re.findall(r'^a3_isle,(\d+),(\d+),\d+,\d+\tmonster\tDrowned Gunner\t31323,2,',
                                                         ACT, re.M)]
        self.assertEqual(gunners, cells('$@Gun'))
        for (x, y), (px, py) in zip(cells('$@Gun'), placed('Cannon#'), strict=True):
            self.assertLessEqual(max(abs(x - px), abs(y - py)), 2)


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'fires every {number(".TheirsEvery")} seconds at somebody', f'within {number(".TheirsReach")} cells for '
                     f'{number(".TheirsHurt")}% of their Max HP', f'every {number(".OursEvery")} seconds for '
                     f'{number(".OursFor")} seconds', f'within {number(".OursReach")} cells loses {number(".OursKill")}% of its '
                     f'Max HP, an elite {number(".OursElite")}% and a boss {number(".OursBoss")}%',
                     f'out of powder for {number(".EmptyFor") // 60} minutes', f'every Pilgrim within {number(".HowlReach")} cells',
                     f'comes within {number(".LeapReach")} cells', f'get {number(".HushReach") + 1} cells away within a second, or '
                     f'you can\'t cast for {number(".HushFor")}', f'it shoves you {number(".Shove")} cells',
                     f'Every {number(".HymnEvery")} seconds he raises', f'everybody within {number(".HymnReach")} cells for '
                     f'{number(".HymnHurt")}% of their Max HP, and they can\'t cast for {number(".HymnHush")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_wiki_should_list_the_scripts_recipes_when_given_the_tidebound_set(self):
        items = (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        names = dict(re.findall(r'  - Id: (\d+)\n    AegisName: .+\n    Name: "?([^"\n]+)', items))
        recipes = re.search(r'setarray \.Recipe\$, (.+?);', SCRIPT, re.S)[1]
        made = [[(count, names[item]) for item, count in re.findall(r'(\d+) (\d+)', recipe)]
                for recipe in re.findall(r'"([\d ]+)"', recipes)]
        wiki = (ROOT / 'portal/src/wiki/isle.md').read_text(encoding='utf-8')
        rows = [[(count, name.replace('Teeth', 'Tooth').removesuffix('s')) for count, name in re.findall(r"(\d+) ([\w' ]+)", row)]
                for row in re.findall(r'^\| Tidebound \w+ \| \w+ \| (.+) \|$', wiki, re.M)]
        self.assertEqual(rows, made[1:])    # the first is the Hymnbreaker's mace


if __name__ == '__main__':
    unittest.main()
