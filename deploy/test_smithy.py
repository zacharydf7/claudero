"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from stars.build import map_cells
from test_folio import far
from test_forge import number, numbers
from test_long_desk import strings
from test_loose_roots import CLEAR, places, said
from test_raising_ground import page
from test_skyfall import reachable, walk_steps

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SMITHY, ACT, TOMBS = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in ('smithy', 'act6', 'tombs'))
QUESTS = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
SOURCE = {name: int(value) for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / 'src/map/temper.hpp').read_text(encoding='utf-8'))}
MAP = 'a6_smith'
FIREDOG, FILINGS, TONGS, LIGHT, FORGE, ODDS = range(31984, 31990)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
THINGS = places(MAP, SMITHY + ACT)
HEARTHS, ANVILS, SHELVES, DRAWINGS = ([at for who, at in THINGS.items() if who.startswith(f'{name}#')]
                                      for name in ('Hearth', 'Anvil', 'Shelf', 'Drawing'))
PEOPLE = ('Harbard#sm', "That'll Do#sm", 'Waypoint#520')
SPAWNS = [(int(x), int(y), int(mob), int(n)) for x, y, mob, n in
          re.findall(rf'^{MAP},(\d+),(\d+),\d,\d\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
FIGHT = SMITHY[SMITHY.index('//===== Odds and Ends ='):]
SPOT = tuple(number(name, FIGHT) for name in ('.X', '.Y'))
GROUND = reachable(MAP, (24, 48))
WATER = 3  # in the map cache
STEP = 150  # milliseconds that a player without any speed bonus takes for a cell


class SmithyTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        self.assertEqual([who for who, (x, y) in THINGS.items() if not any(
            (x + i, y + j) in GROUND for i in (-1, 0, 1) for j in (-1, 0, 1))], [])
        self.assertEqual([(x, y) for x, y, *_ in SPAWNS if (x, y) not in GROUND], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who in PEOPLE:
            self.assertGreater(min(far(THINGS[who], (x, y)) for x, y, *_ in SPAWNS), 4 + CLEAR, who)

    def test_every_hearth_should_have_an_anvil_that_a_glowing_player_can_reach_when_given_the_map(self):
        self.assertEqual((len(HEARTHS), len(ANVILS)), (8, 8))
        for hearth in HEARTHS:
            steps = walk_steps(MAP, hearth)
            away = min(steps.get((x + i, y + j), 999) for x, y in ANVILS for i in range(-2, 3) for j in range(-2, 3))
            self.assertLess(away * STEP, SOURCE['TEMPER_GLOWS'] / 2, hearth)

    def test_monsters_should_each_do_something_else_with_the_fire_when_given_who_lives_here(self):
        self.assertEqual([MOBS[mob].get('Smithy') for mob in range(FIREDOG, ODDS + 1)],
                         ['Burns', 'Clings', 'Feeds', 'Lights', 'Hard', None])
        self.assertEqual({mob for *_, mob, _ in SPAWNS}, set(range(FIREDOG, ODDS)))

    def test_drawings_should_each_have_a_shelf_and_a_note_when_given_the_script(self):
        self.assertEqual(sorted(numbers('.Of[0]', SMITHY)), list(range(5)))
        self.assertEqual((len(DRAWINGS), len(SHELVES)), (5, 5))
        drawn, short, became, meant = (strings(f'$@{name}$[0]', SMITHY)
                                        for name in ('DrawnOn', 'DrawnShort', 'Became', 'Meant'))
        self.assertEqual([len(texts) for texts in (drawn, short, became, meant)], [5] * 4)
        for k, title in enumerate(short):
            note = re.search(rf'QuestInfoList\[{97128 + k}\] = \{{.*?\n\}}', QUESTS, re.S)[0]
            self.assertIn(f'{title.upper()}.', said(drawn[k]))
            self.assertIn(f'{title.upper()}.', note)

    def test_the_boss_should_have_fire_and_water_in_reach_when_it_stands_where_it_spawns(self):
        self.assertIn(f'{MAP},%d,%d,0,0\tboss_monster\tOdds and Ends\t{ODDS},1,' % SPOT, ACT)
        reach = number('.Range', FIGHT)
        self.assertLessEqual(min(far(SPOT, hearth) for hearth in HEARTHS), reach - SOURCE['HEARTH_REACH'])
        width, _, cells = map_cells(MAP)
        self.assertLessEqual(min(far(SPOT, (i % width, i // width)) for i, cell in enumerate(cells) if cell == WATER),
                             reach)

    def test_a_part_should_come_off_with_one_hit_when_the_boss_is_brittle(self):
        # The engine counts them: a look at the boss every half second would miss some.
        self.assertRegex(FIGHT, r'\.@broken = gettemperbreaks\(\.Boss\);[^;]*\.@off = \.@broken > \.Broken \|\|')

    def test_parts_should_take_their_share_of_what_the_boss_started_with_when_it_may_be_struck(self):
        # Struck, it has no RES and MRES to read, and what's written stays.
        self.assertEqual(set(re.findall(r'UMOB_M?RES, (\w+)', FIGHT)), {'getmonsterinfo'})

    def test_a_player_should_be_able_to_step_out_of_every_blow_when_it_is_marked(self):
        for cells in numbers('.Cells[1]', FIGHT):
            self.assertGreater(number('.Lands', FIGHT), (cells + 1) * STEP * 1.5)

    def test_marks_should_come_back_when_a_player_comes_back_to_the_map(self):
        self.assertRegex(SMITHY, rf'OnPCLoadMapEvent:\n\tif \(strcharinfo\(3\) == "{MAP}"\)\n\t\tcallfunc "F_SmithMarks";')
        self.assertIn(f'{MAP}\tmapflag\tloadevent', SMITHY)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = re.sub(r'\s+', ' ', page('wiki/smithy'))
        for who, at in THINGS.items():
            if who.split('#')[0] in ('Drawing', 'Shelf', *(name.split('#')[0] for name in PEOPLE)):
                self.assertIn('%d, %d' % at, walk, who)
        self.assertIn('%d, %d' % HEARTHS[0], walk)
        self.assertIn('%d, %d' % ANVILS[0], walk)
        [cost] = re.findall(rf'\.Cost{ODDS}, 60862, (\d+)', TOMBS)
        hurts = numbers('.Hurts[1]', FIGHT)
        for told in (f'For {cost} Unfinished Nails', f'{MOBS[ODDS]["Hp"]:,} HP', f'gives you {number(".Stones", SMITHY)} Anvil',
                     f'{SOURCE["TEMPER_SOFT"]}% more damage, for {SOURCE["TEMPER_GLOWS"] // 1000} seconds',
                     f'{SOURCE["TEMPER_LESS"]}% less damage for {SOURCE["TEMPER_HOLDS"] // 1000} seconds',
                     f'{SOURCE["TEMPER_BREAKS"]}% of its Max HP on top, {SOURCE["TEMPER_BREAKS_BOSS"]}% from a boss',
                     f'within {SOURCE["HEARTH_REACH"]} cells of a burning hearth', f'the others within {SOURCE["SMITH_CLING_REACH"]} cells',
                     f'once every {SOURCE["SMITH_CLING_EVERY"] // 1000} seconds', f'up to {SOURCE["SMITH_FEED_CELLS"]} cells toward',
                     f'within {SOURCE["SMITH_LIGHT_REACH"]} cells of it in {SOURCE["SMITH_LIGHT_TAKES"] // 1000} seconds',
                     f'one of its five parts for {number(".Uses", FIGHT) // 2} seconds', f'lost {number(".Breaks", FIGHT)}% of its Max HP',
                     f'takes {number(".Loses", FIGHT)} RES and {number(".Loses", FIGHT)} MRES', f'{hurts[0]}% of Max HP',
                     f'within {numbers(".Cells[1]", FIGHT)[1]} cells of it: {hurts[1]}%', f'for {hurts[2]}%', f'{hurts[3]}% each'):
            self.assertIn(told, walk)


if __name__ == '__main__':
    unittest.main()
