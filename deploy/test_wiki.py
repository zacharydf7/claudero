"""Tests for the wiki's pictures (deploy/wiki). Run from the repo root: python -m unittest discover -s deploy"""
import json
import re
import struct
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'deploy'), str(ROOT / 'deploy/wiki')]
from garden import build as garden  # noqa: E402
import pictures  # noqa: E402
import scene  # noqa: E402
import test_manor  # noqa: E402

PAGE = ' '.join((ROOT / 'portal/src/wiki/garden.md').read_text(encoding='utf-8').split())
RULES = garden.rules()
PLANTS = json.loads((ROOT / 'portal/src/garden.json').read_text(encoding='utf-8'))['plants']


def chests():
    """{map: the (x, y) spots its treasure chests move between} from npc/custom/stars_maps.txt."""
    found, name = {}, None
    for line in (ROOT / 'npc/custom/stars_maps.txt').read_text(encoding='utf-8').splitlines():
        if named := re.search(r'\$@StarMaps\$\[\d+\] = "(\w+)"', line):
            name = named[1]
        elif spots := re.search(r'StarSpotX\[\d+\], ([\d, ]+); setarray \$@StarSpotY\[\d+\], ([\d, ]+);', line):
            found.setdefault(name, []).extend(zip(spots[1].split(', '), spots[2].split(', ')))
    return found


CHESTS = chests()
# The elements a player can hit with, and what the pages call them
ELEMENTS = {name: name for name in ('Water', 'Earth', 'Fire', 'Wind', 'Poison', 'Holy', 'Ghost')} | {'Dark': 'Shadow'}


class PictureTests(unittest.TestCase):
    def test_pictures_should_be_the_ones_the_pages_show_when_called(self):
        pages = '\n'.join(path.read_text(encoding='utf-8') for path in (ROOT / 'portal/src/wiki').glob('*.md'))
        shown = set(re.findall(r'/img/wiki/([\w-]+)\.webp', pages))
        self.assertEqual(shown | {f'wild-{plant["id"]}' for plant in PLANTS if 'spot' in plant},
                         set(pictures.pictures()))

    def test_captions_should_say_where_they_stand_when_given_a_walkthroughs_places(self):
        pages = '\n'.join(path.read_text(encoding='utf-8') for path in (ROOT / 'portal/src/wiki').glob('*.md'))
        for name, (script, person) in pictures.PLACES.items():
            _, x, y, _ = pictures.npcs(script)[person]
            with self.subTest(name):
                self.assertRegex(pages, rf'!\[[^\]]*at {x}, {y}\.\]\(/img/wiki/{name}\.webp\)')

    def test_pages_should_give_only_places_from_the_scripts_when_given_a_maps_walkthrough(self):
        # A walkthrough also sends players to the other maps of its act, so a place on any of them will do. Mouse holes
        # get their map from whoever calls F_MouseHoles.
        scripts = [line for path in (ROOT / 'npc/custom').glob('*.txt')
                   for line in path.read_text(encoding='utf-8', errors='replace').splitlines()]
        for page in (ROOT / 'portal/src/wiki').glob('*.md'):
            text = page.read_text(encoding='utf-8')
            maps = re.search(r'^Maps: (a\d_)', text, re.M)
            if not maps:
                continue
            placed = {tuple(at) for line in scripts if maps[1] in line or 'mobhole' in line
                      for at in re.findall(r'(?<=,)(\d+),\s?(\d+)', line)}
            placed |= {at for name, spots in CHESTS.items() if name.startswith(maps[1]) for at in spots}
            if page.stem == 'gloamhaven':
                placed |= {(str(x), str(y)) for x, y in test_manor.spots()}
            self.assertEqual({at for at in re.findall(r'\b(\d{1,3}), (\d{1,3})\b', text)} - placed, set(), page.stem)

    def test_pages_should_give_every_spot_a_treasure_chest_moves_between_when_given_a_maps_walkthrough(self):
        for page in (ROOT / 'portal/src/wiki').glob('*.md'):
            text = page.read_text(encoding='utf-8')
            maps = re.search(r'^Maps: (.+)$', text, re.M)
            for name in maps[1].strip().split(', ') if maps else []:
                with self.subTest(page.stem, map=name):
                    self.assertEqual([at for at in CHESTS[name] if ', '.join(at) not in text], [])

    def test_tables_should_give_what_a_monster_is_weak_to_when_given_a_walkthrough(self):
        """They don't have to name every element, but only ones that work, and "Nothing" only when none does."""
        # An entry without an element is only a look.
        mobs = {(mob.get('Name'), str(mob.get('Level'))): mob for mob in
                yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body'] if 'Element' in mob}
        damage = {}
        for table in yaml.safe_load((ROOT / 'db/re/attr_fix.yml').read_text(encoding='utf-8'))['Body']:
            for element, targets in table.items():
                for target, percent in (targets.items() if element != 'Level' else ()):
                    damage[target, table['Level'], element] = percent
        checked = 0
        for page in (ROOT / 'portal/src/wiki').glob('*.md'):
            head = []
            for line in page.read_text(encoding='utf-8').splitlines():
                cells = [cell.strip() for cell in line.split('|')[1:-1]]
                if 'Weak to' in cells:
                    head = cells
                elif not cells:
                    head = []
                elif head and cells[head.index('Weak to')].startswith('It depends'):
                    continue    # its script gives it another element as it goes
                elif head and (mob := mobs.get((cells[0], cells[1]))):
                    weak = {element for element in ELEMENTS if damage.get((mob['Element'], mob['ElementLevel'],
                                                                           element), 100) >= 125}
                    said = {name for name in ELEMENTS if re.search(rf'\b{ELEMENTS[name]}\b(?! does less)',
                                                                   cells[head.index('Weak to')])}
                    checked += 1
                    with self.subTest(page.stem, monster=cells[0]):
                        self.assertLessEqual(said, weak)
                        self.assertEqual(bool(said), bool(weak))
        self.assertGreater(checked, 60)

    def test_page_should_say_where_they_stand_when_given_bryony_and_fennel(self):
        for person in (pictures.npcs('mossgate')['Groundskeeper Bryony'], pictures.GARDEN['Fennel']):
            self.assertIn(f'at {person[1]}, {person[2]}.', PAGE)


class GardenPageTests(unittest.TestCase):
    def test_page_should_say_the_rules_when_called(self):
        words = {3: 'three', 4: 'four'}
        for text in (f"takes {RULES['grow']} hours to ripen, and a cross takes {RULES['cross']}",
                     f"{RULES['base']}% of a full harvest", f"{RULES['water']}% more if you watered it",
                     f"{RULES['like']}% more for each of its three likes", f"already gives {RULES['tierMore'][2]}% more",
                     f"starts at {RULES['crossFirst']}%, and every miss adds {RULES['crossMore']}%",
                     f"starts at {RULES['giantFirst'] // 100}% and goes up by {RULES['giantMore'] / 100}%",
                     f"the {RULES['giantSure']}th is always one", f"starts at {RULES['sprinklerTiers']} tiers",
                     f"It holds {RULES['barrowTank']}", f"gives {RULES['loamMore']}% more from every harvest",
                     f"and {RULES['plotTiers'] * (RULES['plotWest'] - 3)} tiers, something starts moving",
                     f"gives {words[RULES['giantTimes']]} times as much", f"counts as {words[RULES['giantTimes']]} harvests",
                     f"you have {words[RULES['barrowPlants']]} plants at Mastery II",
                     f"Wait {words[RULES['showHours'] // 24]} days", f"is empty for {words[RULES['potDays']]} days"):
            self.assertIn(text, PAGE)

    def test_page_should_say_what_a_bigger_wheelbarrow_costs_when_called(self):
        script = (ROOT / 'npc/custom/garden_barrow.txt').read_text(encoding='utf-8')
        names = {'998': 'Iron', '999': 'Steel', '984': 'Oridecon'}
        plots = re.search(r'BarrowSize, (.+);', script)[1].split(', ')[1:]
        zeny = re.search(r'BarrowZeny\[1\], (.+);', script)[1].split(', ')
        parts = re.findall(r'"(\d+) (\d+) (\d+) (\d+)"', script)
        self.assertEqual(len(parts), 2)
        for size, price, (first, some, second, more) in zip(plots, zeny, parts):
            self.assertIn(f'{size} plots cost {int(price):,} zeny, {some} {names[first]} and {more} {names[second]}', PAGE)

    def test_page_should_give_each_saucer_what_it_takes_when_called(self):
        script = (ROOT / 'npc/custom/lodgers.txt').read_text(encoding='utf-8')
        composts = json.loads((ROOT / 'portal/src/garden.json').read_text(encoding='utf-8'))['composts']
        for i, kind in enumerate(re.search(r'LodgerEats, (.+);', script)[1].split(', ')):
            _, x, y, _ = pictures.GARDEN[f'Saucer#lodger{i}']
            self.assertRegex(PAGE, rf'\({x}, {y}\)[^:]+: \*\*{composts[int(kind) - 1]}\*\*')


class SceneTests(unittest.TestCase):
    def test_apply_should_scale_before_it_moves_when_given_a_move_times_a_scale(self):
        both = scene.times(scene.moved(10, 20, 30), scene.scaled(2, 2, 2))
        self.assertEqual(scene.apply(both, (1, 2, 3)), (12, 24, 36))

    def test_turned_should_turn_x_to_y_when_given_a_quarter_turn_around_z(self):
        point = scene.apply(scene.turned(scene.math.pi / 2, 0, 0, 1), (1, 0, 0))
        self.assertEqual([round(v, 6) for v in point], [0, 1, 0])

    def test_model_should_stand_above_the_ground_when_given_a_newer_model(self):
        name = lambda text: struct.pack('<i', len(text)) + text
        for minor in (2, 3):
            data = b'GRSM' + struct.pack('<2B2iBf', 2, minor, 0, 0, 255, 30)
            data += (struct.pack('<i', 1) + name(b'bark.bmp') if minor == 2 else b'') + struct.pack('<i', 1) + name(b'tree')
            data += struct.pack('<i', 1) + name(b'tree') + name(b'')
            data += struct.pack('<2i', 1, 0) if minor == 2 else struct.pack('<i', 1) + name(b'bark.bmp')
            data += struct.pack('<9f3f', 1, 0, 0, 0, 1, 0, 0, 0, 1, 5, 0, 0)
            data += struct.pack('<i9f', 3, 0, 0, 0, 1, 0, 0, 0, 40, 0)
            data += struct.pack('<i', 1) + struct.pack('<4B2f', 0, 0, 0, 0, .5, .25)
            data += struct.pack('<2i8H2i', 1, 24, 0, 1, 2, 0, 0, 0, 0, 0, 1, 0)
            data += struct.pack('<4i', 0, 0, 0, 0)
            [(texture, both, points, uvs)] = scene.Model(data).faces
            self.assertEqual((texture, both, points[2], uvs[0][-2:]), ('bark.bmp', 1, (5, -40, 0), (.5, .25)))

    def test_model_should_turn_its_corners_around_when_given_an_older_one(self):
        # A deck, from above: one face with only its upper side to show.
        name = lambda text: text.ljust(40, b'\0')
        data = b'GRSM' + struct.pack('<2B2iB', 1, 4, 0, 0, 255) + bytes(16)
        data += struct.pack('<i', 1) + name(b'deck.bmp') + name(b'deck') + struct.pack('<i', 1) + name(b'deck') + name(b'')
        data += struct.pack('<2i', 1, 0) + struct.pack('<9f', 1, 0, 0, 0, 1, 0, 0, 0, 1) + bytes(24)
        data += struct.pack('<4f3f', 0, 0, 1, 0, 1, 1, 1)
        data += struct.pack('<i9f', 3, -5, 0, -5, 5, 0, -5, 5, 0, 5)
        data += struct.pack('<i', 3) + b''.join(struct.pack('<4B2f', 0, 0, 0, 0, u, v) for u, v in ((0, 1), (1, 1), (1, 0)))
        data += struct.pack('<i8H2i', 1, 0, 1, 2, 0, 1, 2, 0, 0, 0, 0) + struct.pack('<i', 0)
        [(_, both, points, uvs)] = scene.Model(data).faces
        self.assertEqual((both, points, uvs), (0, [(5, 0, 5), (5, 0, -5), (-5, 0, -5)], [(1, 0), (1, 1), (0, 1)]))

    def test_world_should_find_its_models_when_given_each_version(self):
        for minor, build, extra in ((1, 0, 0), (5, 271, 0), (6, 197, 1), (7, 227, 5)):
            data = b'GRSW' + struct.pack('<2B', 2, minor) + (struct.pack('<i', build) if minor >= 5 else b'')
            data += bytes(161 if minor >= 2 else 160) + (struct.pack('<fi3fi', 7, 3, 0, 0, 0, 0) if minor < 6 else b'')
            data += struct.pack('<2i6f', 45, 45, *[1] * 6) + bytes(20)
            data += struct.pack('<3i', 2, 8, 9) if minor >= 7 else b''
            data += struct.pack('<2i', 1, 1) + bytes(52 + extra) + b'tree.rsm'.ljust(80, b'\0') + bytes(80)
            data += struct.pack('<9f', *range(1, 10))
            world = scene.World(data)
            self.assertEqual(world.models, [('tree.rsm', tuple(range(1, 10)))], (minor, build))
            self.assertEqual(world.water, 7 if minor < 6 else None)

    def test_ground_should_hold_each_zones_water_when_given_a_newer_one(self):
        zones = {8: struct.pack('<2f', 5, -4), 9: struct.pack('<fi3fifi3fi', 5, 1, 0, 0, 0, 0, -4, 2, 0, 0, 0, 0)}
        for minor, water in ((7, None), (8, (2, 1, [(5, 3), (-4, 3)])), (9, (2, 1, [(5, 1), (-4, 2)]))):
            data = b'GRGN' + struct.pack('<2B2if', 1, minor, 1, 1, 10) + struct.pack('<2i', 0, 80)
            data += struct.pack('<4i', 0, 8, 8, 1) + struct.pack('<i', 0) + struct.pack('<4f3i', 0, 0, 0, 0, -1, -1, -1)
            data += struct.pack('<fi3f3i', 7, 3, 1, 2, 50, 3, 2, 1) + zones[minor] if water else b''
            self.assertEqual(scene.Ground(data).water, water)

    def test_readers_should_name_the_version_when_they_cannot_read_it(self):
        for reader, data in ((scene.World, b'GRSW\x01\x09'), (scene.Ground, b'GRGN\x01\x05'),
                             (scene.Model, b'GRSM\x01\x03')):
            with self.assertRaisesRegex(ValueError, r'version \d\.\d'):
                reader(data)


if __name__ == '__main__':
    unittest.main()
