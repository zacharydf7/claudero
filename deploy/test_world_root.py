"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

import yaml

import world_root as build
from stars.build import map_cells

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = build.SCRIPT.read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/root.md').read_text(encoding='utf-8').split())
MAPS = build.strings(SCRIPT, '$@RootMap$')
WALKABLE = 0, 3, 6
GROUNDS = len(MAPS) - 1  # the last one is the Other End
CAVES = 3 * GROUNDS


def table(name):
    return [int(n) for n in re.findall(r'-?\d+', re.sub(r'//.*', '', re.search(r'setarray %s, (.*?);' % re.escape(name), SCRIPT, re.S)[1]))]


def number(name):
    return int(re.search(r'%s = (\d+);' % re.escape(name), SCRIPT)[1])


class WorldRootTests(unittest.TestCase):
    def assert_open(self, name, x, y):
        width, _, cells = map_cells(name)
        self.assertIn(cells[y * width + x], WALKABLE, (name, x, y))

    def test_places_should_be_open_ground_when_given_every_cell_of_the_caves(self):
        for name, each in (('Tip', 4), ('Nook', 3), ('Jar', number('$@RootJars'))):
            xs, ys = table(f'$@Root{name}X'), table(f'$@Root{name}Y')
            self.assertEqual((len(xs), len(ys)), (CAVES * each, CAVES * each), name)
            for i, (x, y) in enumerate(zip(xs, ys)):
                self.assert_open(MAPS[i // each // 3], x, y)
        for name in ('Ring', 'Land'):
            for ground, (x, y) in enumerate(zip(table(f'$@Root{name}X'), table(f'$@Root{name}Y'))):
                self.assert_open(MAPS[ground], x, y)
        self.assert_open(MAPS[-1], *table('$@RootOther'))
        self.assert_open('a6_camp', *table('$@RootTop'))

    def test_the_root_should_grow_from_one_stop_to_the_next_when_given_the_ways_between_them(self):
        stops = list(zip(table('$@RootTipX'), table('$@RootTipY')))
        ways = [[tuple(map(int, cell.split(','))) for cell in way.split()]
                for way in build.strings(SCRIPT, '$@RootLeg$')]
        self.assertEqual(len(ways), CAVES * 3)
        for i, way in enumerate(ways):
            cave, leg = divmod(i, 3)
            self.assertEqual((way[0], way[-1]), (stops[cave * 4 + leg], stops[cave * 4 + leg + 1]))

    def test_a_bosss_chest_should_never_give_fewer_stones_when_the_floor_is_deeper(self):
        top = int(re.search(r"\$@WayStones\[min\('WayTier, (\d+)\)\]", SCRIPT)[1])
        least = int(re.search(r"'WayTier = max\((\d+),", SCRIPT)[1])
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        given = re.search(r'setarray \$@WayStones\[11\], ([\d,\s]+);', stones)[1].split(',')
        chest = [int(given[tier - 11]) for tier in range(least, top + 1)]
        self.assertEqual(chest, sorted(chest))

    def test_every_ground_should_have_its_npcs_when_a_floor_moves_them(self):
        named = re.findall(r'^(root_\w+),\d+,\d+,\d\t(?:duplicate\(\w+\)|script)\t([^\t]+)', SCRIPT, re.M)
        per_map = {name: [npc for place, npc in named if place == name] for name in MAPS}
        for ground, name in enumerate(MAPS):
            self.assertIn(f'The Root#tip{ground}', per_map[name])
            self.assertIn(f'Chest#root{ground}', per_map[name])
            self.assertIn(f'#wash{ground}', per_map[name])
            self.assertIn(f'#stuck{ground}', per_map[name])
            if ground == GROUNDS:
                continue
            for npc, count in (('#arch', 12), ('Windfall#w', 3), ('Jar#jar', 7)):
                self.assertEqual([n for n in per_map[name] if n.startswith(f'{npc}{ground}_')],
                                 [f'{npc}{ground}_{k}' for k in range(count)], name)
            for npc in ('The Root', 'Basket', 'String'):
                self.assertIn(f'{npc}#land{ground}', per_map[name])

    def test_a_floor_should_lift_the_loop_guard_when_it_is_filled_for_a_party(self):
        floor = SCRIPT.split('function\tscript\tF_RootFloor\t{')[1].split('\n}')[0]
        self.assertLess(floor.index('\tfreeloop(1);'), floor.index('"F_RootFill"'))

    def test_monsters_should_exist_when_a_floor_calls_them(self):
        mobs = {m['Id']: m for m in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
        self.assertEqual(number('$@RootGrounds'), GROUNDS)
        self.assertEqual(len(table('$@RootMob')), GROUNDS * number('$@RootKinds'))
        self.assertEqual(len(table('$@RootKnock')), GROUNDS)
        self.assertEqual(len(table('$@RootBoss')), GROUNDS * number('$@RootBosses'))
        for mob in table('$@RootMob') + table('$@RootKnock') + table('$@RootBoss') + [31856]:
            self.assertIn(mob, mobs)

    def test_bosses_should_not_stop_when_a_second_sticks(self):
        mobs = {m['Id']: m for m in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
        stuck = SCRIPT.split('function\tscript\tF_RootStuck\t{')[1].split('\n}')[0]
        for mob in table('$@RootBoss') + [31856]:
            self.assertTrue(mobs[mob].get('Class') == 'Boss' or "sc_end SC_STOPPED, 'Boss;" in stuck, mob)

    def test_windfalls_should_each_have_odds_and_an_effect_when_found(self):
        items = {i['Id']: i for i in yaml.safe_load((ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8'))['Body']}
        effects = SCRIPT.split('function\tscript\tF_Windfall\t{')[1].split('\n}')[0]
        odds = table('$@WindOdds')
        self.assertEqual(sum(odds), 100)
        for item in range(60770, 60770 + len(odds)):
            self.assertIn(f'F_Windfall", {item}', items[item]['Script'])
            self.assertIn(f'case {item}:', effects)
            self.assertIn(f"**{items[item]['Name']}:**", GUIDE)

    def test_letters_should_fit_their_bits_when_each_is_kept(self):
        letters = build.strings(SCRIPT, '$@RootLetter$[1]')
        self.assertLess(len(letters), 31)
        self.assertEqual(len(set(letters)), len(letters))

    def test_the_sites_data_should_match_the_script_when_built(self):
        self.assertEqual(build.OUT.read_text(encoding='utf-8'), build.render())

    def test_guide_should_give_the_scripts_numbers_when_it_explains_the_root(self):
        for text in (f"within {number('$@RootNear')} cells of it feeds it", f"After {number('$@RootNeed')} it grows",
                     f"feed the root {number('$@RootGrab')} times", f"can't move for {number('$@RootHold')} seconds",
                     f"within {number('$@RootStuckNear')} cells stop for {number('$@RootStuck')} seconds",
                     f"you stop too, for {number('$@RootStuckSelf')} seconds", 'You have three lanterns',
                     'You can carry three', 'one more for every 25 floors', 'add a level up to %d' % number('$@RootCap')):
            self.assertIn(text, GUIDE)
        self.assertEqual((number('$@RootLanterns'), number('$@RootCarry')), (3, 3))
        knots = json.loads((ROOT / 'portal/src/crafting.json').read_text(encoding='utf-8'))['rankKnots']
        self.assertIn(f'{knots[1]} times its tier, times its new rank', GUIDE)
        self.assertIn(f'a Tier 7 unique takes {knots[1] * 7}', GUIDE)


if __name__ == '__main__':
    unittest.main()
