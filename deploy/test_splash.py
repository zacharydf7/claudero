"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from test_clues import lines
from test_forge import number, numbers
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SPLASH, STILL, ACT, TOMBS, MEALS, TARRY = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                                           for name in ('splash', 'standstill', 'act6', 'tombs', 'meals', 'tarry'))
MAP = 'a6_splash'
ARRIVAL = (22, 190)
TALKS = 14      # how many cells away a player can talk to somebody (area_size in conf/battle/client.conf)
FOES = range(31878, 31883)
AFTERSHOCK = 31883
AGAIN, DROP = SPLASH.split('//===== Let It Drop')
DROP, FIGHT = DROP.split('//===== Aftershock')
FIGHT, STORY = FIGHT.split('//===== Markers')
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)', ACT, re.M)]
THINGS = places(MAP, SPLASH + ACT)
MOMENTS = re.findall(r'"([^"]+)"', re.search(r'setarray \$@MomentNpc\$, ([^;]+);', STORY)[1])
KNOTS = re.findall(r'"([^"]+)"', re.search(r'setarray \$@MomentKnot\$, ([^;]+);', STORY)[1])


class SplashTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        # The cow is over her hole, and the nearest you get to her is its edge
        x, y = THINGS['The Cow#spl4']
        self.assertLess(min(max(abs(i - x), abs(j - y)) for i, j in found), TALKS)
        self.assertEqual([who for who, at in THINGS.items() if at not in found], ['The Cow#spl4'])
        self.assertGreater(len(BOXES), 200)
        self.assertEqual([box for box in BOXES if box[:2] not in found], [])
        [boss] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        boss = tuple(map(int, boss))
        self.assertIn(boss, found)
        self.assertEqual((number('.X', FIGHT), number('.Y', FIGHT)), boss)

    def test_people_and_quest_places_should_stand_clear_of_spawns_when_given_the_map(self):
        for who, (x, y) in THINGS.items():
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_nothing_should_live_in_the_crater_when_the_boss_fights_there(self):
        x, y = number('.X', FIGHT), number('.Y', FIGHT)
        self.assertEqual([box for box in BOXES if max(abs(box[0] - x) - box[2], abs(box[1] - y) - box[3])
                          < number('.Range', FIGHT)], [])

    def test_markers_should_be_there_when_a_trick_moves_them(self):
        markers = set(re.findall(rf'^{MAP},1,1,0\tduplicate\(#spmark\)\t(#\w+)\t', SPLASH, re.M))
        slots = number('.Slots', STILL)
        maps = re.search(r'setarray \$@StillMaps\$, ([^;]+);', STILL)[1].split(', ')
        first = maps.index(f'"{MAP}"') * slots
        needed = {f'#again{i}' for i in range(number('$@Agains', AGAIN))} | {f'#shock{i}' for i in range(6)}
        needed |= {f'#ss{slot}_{part}' for slot in range(first, first + slots) for part in range(3)}
        self.assertEqual(markers, needed)
        wrecks = set(re.findall(r'\t(Wreck#spl\d+)\t', DROP))
        self.assertEqual(wrecks, {f'Wreck#spl{i}' for i in range(number('$@Wrecks', DROP))})

    def test_scripts_echo_should_keep_the_engines_time_when_something_lands(self):
        engine = (ROOT / 'src/map/echo.hpp').read_text(encoding='utf-8')
        after = int(re.search(r'ECHO_AFTER = (\d+);', engine)[1]) // 1000
        self.assertEqual(number('$@AgainAfter', AGAIN), after)
        self.assertIn(f'same spot, {after} seconds later', page('guides/standstill'))
        self.assertIn('ECHO_REACH = 1;', engine)    # "within a cell", in the guide and the walkthrough

    def test_moments_should_have_a_place_a_text_and_a_note_when_liv_asks_for_six(self):
        self.assertEqual((len(MOMENTS), len(KNOTS)), (6, 6))
        self.assertEqual([who for who in MOMENTS if who not in THINGS], [])
        for i, who in enumerate(MOMENTS):
            self.assertTrue(who.endswith(f'#spl{i}'), who)      # the NPC's number is the moment's
        self.assertEqual(sorted(numbers('.@list', STORY)), list(range(6)))
        self.assertNotEqual(numbers('.@list', STORY), list(range(6)))   # the menu would give the order away

    def test_quest_log_should_keep_each_moment_word_for_word_when_given_the_six(self):
        said = re.sub(r'"\s*\+\s*"|\^[0-9A-F]{6}', '', re.search(r'setarray \$@MomentSay\$,(.*?);\n', STORY, re.S)[1])
        self.assertEqual([lines(97078 + i) for i in range(6)], [[say] for say in re.findall(r'"([^"]+)"', said)])

    def test_landing_should_free_its_place_last_when_its_blast_can_throw_something(self):
        lands = AGAIN[AGAIN.index('\nS_Land:'):]
        self.assertLess(lands.index('"F_MobBlast"'), lands.index('$@AgainAt[.@s] ='))

    def test_echo_should_remember_the_whole_blow_when_a_keystone_puts_half_of_it_off(self):
        source = (ROOT / 'src/map/battle.cpp').read_text(encoding='utf-8')
        self.assertLess(source.index('echo_blow('), source.index('keystone_bleed('))

    def test_echo_should_skip_what_a_thread_passes_on_when_echoing_monsters_are_tied(self):
        # An echo pulls at the thread again, so without this the two feed each other for as long as the monsters live.
        source = (ROOT / 'src/map/battle.cpp').read_text(encoding='utf-8')
        self.assertIn('&& !thread_is_pulling())', source[:source.index('echo_blow(')][-200:])

    def test_wrong_order_should_undo_nothing_when_told_to_liv(self):
        wrong = STORY[STORY.index('if (.@right < 6)'):STORY.index('So it got light')]
        self.assertNotRegex(wrong, r'A6Splash|A6Echo|erasequest|setquest')

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/splash')
        [cost] = re.findall(rf'\.Cost{AFTERSHOCK}, 60789, (\d+)', TOMBS)
        burst = re.search(r'getarg\(1\), getarg\(2\), (\d+), (\d+),\s+"A Stray Spark[^"]+", (\d+), (\d+);', AGAIN)
        cells, hurt, first, blast = burst.groups()
        for told in (f'level {number("$@SplashLevel", STORY)} or higher',
                     f'let {number("$@SplashEchoes", STORY)} creatures',
                     f'Each takes {number(".Timber = $@StepTimber", STORY)} Hanging Timber and '
                     f'{number(".Cinders = $@StepCinders", STORY)} Star Cinder',
                     f'when {number(".Burrs", STILL)} of them', f'goes off {first} seconds after it falls',
                     f'{hurt}% of the HP of everybody within {cells} cells, and {blast}% of every creature',
                     f'throws a clod there: {number(".Thrown", STILL)}% within {number(".Clod", STILL)} cells',
                     f'pitchfork down: {number(".Pitched", STILL)}% within 1 cell',
                     f'sticks for {number(".StuckFor", STILL)} seconds',
                     f'takes {number(".Down", STILL)}% of what you do to him, and otherwise {MOBS[31881]["DamageTaken"]}%',
                     f'swings around itself: {number(".Swung", STILL)}% within {number(".Barn", STILL)} cells',
                     f'For {number("$@DropFor", DROP) // 60} minutes, every {number(".Every", DROP)} seconds, a piece',
                     f"takes {number('.Hurt', DROP)}% of your HP and {number('.Blast', DROP)}% of a creature's",
                     f'up to {number("$@Wrecks", DROP)} in all', f'gone {number(".WreckFor", DROP) // 60} minutes',
                     f'He takes {number(".Hard", FIGHT)}% of what you do', f'Every {number(".Cycle", FIGHT)} seconds',
                     f'within {number(".Cells", FIGHT)} cells loses {number(".Landed", FIGHT)}% of their HP',
                     f'At {numbers(".Mark", FIGHT)[0]}% and {numbers(".Mark", FIGHT)[1]}% of his HP',
                     f'sits down for {number(".TiredFor", FIGHT)} seconds, and takes {number(".Soft", FIGHT)}%',
                     f'first {number(".StageFor", FIGHT)} seconds', f'For {cost} Star Cinder, his gravestone',
                     f'{MOBS[AFTERSHOCK]["Hp"]:,} HP', f'for {number(".Stones", TARRY)} Standstill Tempering Stones'):
            self.assertIn(told, walk)
        for foe in FOES:
            self.assertIn(f'| {MOBS[foe]["Name"]} | {MOBS[foe]["Level"]} |', walk)
        for who in MOMENTS:
            self.assertIn('| {} | {}, {}'.format(who.split('#')[0], *THINGS[who]), walk)
        spoken = re.findall(r' \d\. \*\*([^*]+)\.\*\*', walk[walk.index(':::spoiler The right order'):])
        self.assertEqual(spoken[:6], KNOTS)
        for who in ('Hanging Apple#spl', 'Step#spl'):
            for i in range(3):
                self.assertIn('at {}, {}'.format(*THINGS[f'{who}{i}']), walk)

    def test_guides_should_give_the_scripts_numbers_when_given_the_pages(self):
        guide, camp = page('guides/standstill'), page('guides/camp')
        for told in (f'For {number("$@DropFor", DROP) // 60} minutes the farm',
                     f'takes {number(".Hurt", DROP)}% of your HP',
                     f"{number('.Blast', DROP)}% of a creature's", f'from level {number("$@SplashLevel", STORY)}',
                     f'For {number(".TiredFor", FIGHT)} seconds he takes',
                     f'shrugs off {100 - number(".Hard", FIGHT)}%'):
            self.assertIn(told, guide)
        self.assertEqual(number('$@DropRest', DROP), 3600)      # "once an hour"
        self.assertIn(f'has a {number(".@again", MEALS)}% chance to land again', camp)


if __name__ == '__main__':
    unittest.main()
