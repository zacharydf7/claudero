"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from stars.build import map_cells
from test_folio import far
from test_forge import number, numbers
from test_long_desk import strings
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable, walk_steps

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
HILL, ACT, TOMBS, SMITHY = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                            for name in ('last_anvil', 'act6', 'tombs', 'smithy'))
QUESTS = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
SOURCE = {name: int(value) for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / 'src/map/ending.hpp').read_text(encoding='utf-8'))}
BOSS_PART = int(re.search(r'STRUCK_BOSS_PART = (\d+);', (ROOT / 'src/map/struck.hpp').read_text(encoding='utf-8'))[1])
MAP, FACE = 'a6_anvil', 'a6_end'
DEAD_END, CLIFFHANGER, BITTER_END, CONTINUED, FINISH, HAPPY, THE_END = range(31990, 31997)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
THINGS = places(MAP, HILL + ACT)
NAILS = [THINGS[f'Bent Nail#{k}'] for k in range(3)]
SPAWNS = [(int(x), int(y), int(mob), int(n)) for x, y, mob, n in
          re.findall(rf'^{MAP},(\d+),(\d+),\d,\d\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
HAMMER = HILL[HILL.index('//===== The great hammer ='):HILL.index('//===== Word of Mouth =')]
NAIL = HILL[HILL.index('//===== One Last Thing ='):HILL.index('//===== The End =')]
FIGHT = HILL[HILL.index('//===== The End ='):]
SPOT = tuple(number(name, FIGHT) for name in ('.X', '.Y'))
GROUND, TOP = reachable(MAP, (120, 29)), reachable(FACE, (112, 25))
WATER = 3  # in the map cache
STEP = 150  # milliseconds that a player without any speed bonus takes for a cell


class LastAnvilTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        # The way in is over the chimney's flue, and the hammer hangs over the anvil until it's called.
        self.assertEqual([who for who, (x, y) in THINGS.items() if 'Hammer' not in who and not any(
            (x + i, y + j) in GROUND for i in (-1, 0, 1) for j in (-1, 0, 1))], [])
        self.assertEqual([(x, y) for x, y, *_ in SPAWNS if (x, y) not in GROUND], [])
        self.assertIn(SPOT, TOP)

    def test_the_way_in_should_stand_clear_of_spawns_when_given_the_map(self):
        for who in ('One Last Thing#an', 'Waypoint#521', 'Chalkboard#an'):
            self.assertGreater(min(far(THINGS[who], (x, y)) for x, y, *_ in SPAWNS), 4 + CLEAR, who)

    def test_every_monster_should_live_on_the_hill_when_given_the_spawns(self):
        self.assertEqual({mob for *_, mob, _ in SPAWNS}, set(range(DEAD_END, HAPPY)))
        self.assertRegex(ACT, rf'(?m)^{MAP},0,0\tmonster\tHappy Ending\t{HAPPY},\d+,')
        self.assertIn(f'{FACE},%d,%d,0,0\tboss_monster\tThe End\t{THE_END},1,' % SPOT, ACT)

    def test_the_end_should_tell_players_when_it_goes_out_of_sight(self):
        self.assertEqual(re.findall(r'UMOB_SCOPTION.*\n.*', FIGHT), [
            'UMOB_SCOPTION, getarg(0);\n\tsetunitdata .Boss, UMOB_MODE, getmonsterinfo(.Mob, MOB_MODE);'])

    def test_monsters_should_run_or_stay_when_they_are_supposed_to(self):
        self.assertFalse(MOBS[HAPPY]['Modes']['CanAttack'])
        self.assertEqual([MOBS[mob].get('Ending') for mob in (DEAD_END, FINISH, CONTINUED)], ['Blocks', 'Bursts', None])
        self.assertEqual(MOBS[CLIFFHANGER]['Evening'], 'Climbs')

    def test_a_player_should_get_out_from_under_the_hammer_when_it_is_marked(self):
        self.assertGreater(number('.Warns', HAMMER) * 500, (number('.Cells', HAMMER) + 1) * STEP * 1.5)

    def test_each_nail_should_have_monsters_near_it_when_the_hammer_has_to_be_brought_there(self):
        for nail in NAILS:
            self.assertGreater(sum(n for x, y, _, n in SPAWNS if far(nail, (x, y)) <= 14), 2, nail)
            around = [(x, y) for x, y in GROUND if far(nail, (x, y)) <= number('.Near', NAIL)]
            self.assertGreater(len(around), 40, nail)

    def test_guests_should_each_have_all_their_lines_and_a_note_when_given_the_script(self):
        for name in ('Name', 'Reads', 'Says', 'Comes', 'From', 'Short', 'Who', 'All', 'Some'):
            self.assertEqual(len(strings(f'$@Word{name}$[0]', HILL)), 5, name)
        for k, name in enumerate(strings('$@WordName$[0]', HILL)):
            act = (NPC / f'act{k + 1}_quests.txt').read_text(encoding='utf-8')
            self.assertRegex(act, rf'mes "\[{name}\]";\n\tcallfunc "F_WordGuest", {k};')
            self.assertIn(f'!(A6Word & {1 << k})', act)
            self.assertIn(f'QuestInfoList[{97133 + k}] = {{', QUESTS)

    def test_the_iron_door_should_open_when_the_supper_is_over(self):
        self.assertRegex(SMITHY, r'Iron Door#sm\t[^\n]*\n\tif \(checkquest\(90628\) != 2\) \{')
        self.assertIn(f'warp "{MAP}", 120, 29;', SMITHY)

    def test_fire_should_find_water_when_the_boss_is_led_to_the_big_hole(self):
        x0, y0, x1, y1 = numbers('.Pool[0]', FIGHT)
        width, _, cells = map_cells(FACE)
        wet = {(i % width, i // width) for i, cell in enumerate(cells) if cell == WATER}
        self.assertEqual({(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)} & TOP, wet & TOP)
        # At its own pace it gets there and leaves half of the time to spare.
        steps = min(walk_steps(FACE, SPOT)[at] for at in wet & TOP)
        self.assertLess(steps * MOBS[THE_END]['WalkSpeed'], numbers('.Lasts[0]', FIGHT)[0] * 500 / 2)

    def test_the_water_should_cross_the_whole_anvil_twice_when_it_all_ends_in_a_flood(self):
        rolls, lasts, east = number('.Rolls', FIGHT), numbers('.Lasts[0]', FIGHT)[1], number('.East', FIGHT)
        front = 11 - rolls * 6
        self.assertLess(front + rolls * lasts // 2 - 2 * rolls, east + 2 * rolls)
        self.assertGreater(front + rolls * lasts // 2, east)
        pieces = re.findall(rf'^{FACE},\d+,(\d+),4\tduplicate\(EndSurf\)\tSurf#(\d+)\t', FIGHT, re.M)
        self.assertEqual([(int(y), int(k)) for y, k in pieces],
                         [(19 + 3 * k, k) for k in range(number('.Pieces', FIGHT))])
        for gap in numbers('.Gaps[0]', FIGHT):
            self.assertTrue(all((x, gap) in TOP for x in range(45, 125, 5)), gap)

    def test_the_edge_should_hurt_once_when_the_water_gets_there(self):
        rolls, east = number('.Rolls', FIGHT), number('.East', FIGHT)
        to, before, after = (int(re.search(pattern, FIGHT)[1]) for pattern in (
            r'min\(\.Front \+ (\d+), \.East \+ 3\)', r'BL_PC, \.Map\$, \.Front - (\d+),',
            r'BL_PC, [^;]*\.Front \+ (\d+), 99,'))
        beats = range(11 - rolls * 6 + rolls, east + 1, rolls)
        self.assertIn('if (.Front + .Rolls > .East) {', FIGHT)
        # Whoever the water has carried is still in it on that last beat.
        self.assertTrue(beats[-1] - before <= min(beats[-2] + to, east + 3) <= beats[-1] + after)

    def test_only_the_hammer_should_take_the_last_of_the_boss_when_hits_stop_at_its_mark(self):
        self.assertEqual(number('.Takes', HAMMER) // BOSS_PART, number('.Holds', FIGHT))
        self.assertIn('setunitdata .Boss, UMOB_HPMARK, .@mob[UMOB_MAXHP] / 100 * .Holds;', FIGHT)

    def test_great_hammer_should_keep_its_number_when_its_look_changes(self):
        # It's in its name, and setnpcdisplay with a name in between would take that one instead.
        self.assertIn(".@k = atoi(strnpcinfo(2));", HAMMER)
        falls = HAMMER[HAMMER.index('OnTimer500:'):HAMMER.index('Great Hammer#0')]
        self.assertEqual(set(re.findall(r'setnpcdisplay (.+);', falls)),
                         {'strnpcinfo(3), .Hangs', 'strnpcinfo(3), .Lies'})

    def test_an_ending_should_leave_nothing_behind_when_it_stops(self):
        stop = FIGHT[FIGHT.index('\nS_Stop:'):FIGHT.index('\n// S_Wave:')]
        for changed in ('S_Sight, 0', 'enablenpc "a6_end_anvil"', 'UMOB_RES, getmonsterinfo',
                        'UMOB_MRES, getmonsterinfo', 'removemapflag .Map$, MF_SHADOWS', 'cloakonnpc "Surf#"'):
            self.assertIn(changed, stop)
        # Nobody's left standing on the hole when it opens again.
        x, y, wide, high = map(int, re.search(rf'^{FACE},(\d+),(\d+),0\twarp\ta6_end_anvil\t(\d+),(\d+),', ACT, re.M).groups())
        self.assertIn(f'.Map$, {x - wide}, {y - high}, {x + wide}, {y + high}, .@aids);', stop[:stop.index('enablenpc')])
        self.assertLessEqual({(at, 25) for at in range(x - wide, x + wide + 1)}, TOP)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = re.sub(r'\s+', ' ', page('wiki/last-anvil'))
        for who in ('Bent Nail#0', 'Bent Nail#1', 'Bent Nail#2', 'One Last Thing#an', 'Waypoint#521'):
            self.assertIn('%d, %d' % THINGS[who], walk, who)
        [cost] = re.findall(rf'\.Cost{THE_END}, 60865, (\d+)', TOMBS)
        lasts = numbers('.Lasts[0]', FIGHT)
        for told in (f'For {cost} Last Straws', f'{MOBS[THE_END]["Hp"]:,} HP',
                     f'gives you {number(".Stones", NAIL)} Anvil', f'Every {number(".Every", HAMMER) // 2} seconds',
                     f'last {number(".Within", HAMMER) // 1000} seconds',
                     f'reaches {number(".Cells", HAMMER)} cells', f'lose {number(".Takes", HAMMER)}% of their Max HP',
                     f'bosses {number(".Takes", HAMMER) // BOSS_PART}%',
                     f'Struck for {number(".Lasts", HAMMER) // 1000} seconds',
                     f'within {number(".Near", NAIL)} cells of the nail', f'For {lasts[0] // 2} seconds',
                     f'Twice in {lasts[1] // 2} seconds', f'{number(".Scorch", FIGHT)}% of Max HP',
                     f'for {number(".Wave", FIGHT)}% every half second, and {number(".Edge", FIGHT)}% at the edge',
                     f'every 3 seconds: {number(".Ice", FIGHT)}%', f'for {number(".Thaws", FIGHT) // 2} seconds in all',
                     f'cells of it: {number(".Blow", FIGHT)}%', f'down to {number(".Holds", FIGHT)}% of its HP',
                     f'Struck for {number(".Struck", FIGHT) // 2} seconds',
                     f'{SOURCE["ENDING_BURST_MOB"]}% of Max HP from every monster within '
                     f'{SOURCE["ENDING_BURST_CELLS"]} cells, {SOURCE["ENDING_BURST_PLAYER"]}% of yours',
                     f'{SOURCE["ENDING_BLOCK_HURTS"]}% of your Max HP and Struck',
                     f'more than {SOURCE["ENDING_BLOCK_NEAR"]} cells away from it'):
            self.assertIn(told, walk)


if __name__ == '__main__':
    unittest.main()
