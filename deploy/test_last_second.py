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
LAST, STILL, ACT, TOMBS, TARRY = (
    (NPC / f'{name}.txt').read_text(encoding='utf-8')
    for name in ('last_second', 'standstill', 'act6', 'tombs', 'tarry'))
GOBACK = {name: int(value) for name, value in re.findall(
    r'(GOBACK_\w+) = (\d+);', ''.join((ROOT / f'src/map/goback.{kind}').read_text(encoding='utf-8')
                                      for kind in ('hpp', 'cpp')))}
MAP = 'a6_last'
ARRIVAL = (120, 24)
TICKER, RATCHET, WINDER, MAINSPRING, ESCAPEMENT = range(31898, 31903)
LIVES, FIGHT = LAST.split('//===== The Escapement')
FIGHT, STORY = FIGHT.split('//===== The Clock')
MIDDLE = number('.X', FIGHT), number('.Y', FIGHT)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)', ACT, re.M)]
THINGS = places(MAP, LAST + ACT)
PILLARS = dict(zip(re.findall(r'"(\w+)"', re.search(r'\.Season\$, ([^;]+);', FIGHT)[1]),
                   zip(numbers('.PillarX', FIGHT), numbers('.PillarY', FIGHT))))


class LastSecondTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        self.assertEqual([who for who, at in THINGS.items() if at not in found], [])
        self.assertGreater(len(BOXES), 100)
        self.assertEqual([box for box in BOXES if box[:2] not in found], [])
        [boss] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        self.assertEqual(MIDDLE, tuple(map(int, boss)))

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who, (x, y) in THINGS.items():
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_middle_should_be_empty_when_the_escapement_fights_there(self):
        x, y = MIDDLE
        self.assertEqual([box for box in BOXES if ((box[0] - x) ** 2 + (box[1] - y) ** 2) ** .5 - box[2]
                          < number('.Range', FIGHT)], [])

    def test_hands_should_be_the_only_way_to_the_middle_when_coming_from_the_rings(self):
        x, y = MIDDLE
        gap = [at for at in reachable(MAP, ARRIVAL)
               if 36 < ((at[0] - x) ** 2 + (at[1] - y) ** 2) ** .5 < 45]
        self.assertTrue(gap)
        self.assertEqual([at for at in gap if abs(at[0] - x) > 10 or at[1] < y], [])

    def test_hours_should_have_a_floor_to_mark_when_the_hand_goes_around(self):
        found = reachable(MAP, ARRIVAL)
        east, north = (map(int, re.search(rf'setarray \.{name}, ([^;]+);', FIGHT)[1].split(','))
                       for name in ('Dx', 'Dy'))
        marks = [(MIDDLE[0] + int(dx * out / 10), MIDDLE[1] + int(dy * out / 10))
                 for dx, dy in zip(east, north) for out in numbers('.Out', FIGHT)]
        self.assertEqual(len(marks), 36)
        self.assertEqual([at for at in marks if at not in found], [])

    def test_pillars_should_stand_where_the_fight_says_when_given_their_seasons(self):
        found = reachable(MAP, ARRIVAL)
        self.assertEqual({season: ('north' if y > MIDDLE[1] else 'south') + ('east' if x > MIDDLE[0] else 'west')
                          for season, (x, y) in PILLARS.items()},
                         {'Spring': 'northeast', 'Summer': 'southeast', 'Fall': 'southwest', 'Winter': 'northwest'})
        for i, (season, at) in enumerate(PILLARS.items()):
            self.assertIn(at, found)
            self.assertLess(max(abs(at[0] - MIDDLE[0]), abs(at[1] - MIDDLE[1])), number('.Range', FIGHT))
            self.assertEqual(MOBS[number('.Pillar', FIGHT) + i]['Name'], f'{season} Pillar')

    def test_monsters_should_go_back_when_the_script_counts_on_it(self):
        self.assertEqual({mob_id for mob_id, mob in MOBS.items() if mob.get('GoesBack')}, {WINDER, MAINSPRING})
        self.assertEqual((number('.Winder', LIVES), number('.Spring', LIVES), number('$@Ratchet', LIVES)),
                         (WINDER, MAINSPRING, RATCHET))

    def test_markers_should_be_there_when_the_fight_moves_them(self):
        markers = set(re.findall(rf'^{MAP},1,1,0\tduplicate\(#escmark\)\t(#\w+)\t', FIGHT, re.M))
        self.assertEqual(markers, {f'#esc{i}' for i in range(2 * len(numbers('.Out', FIGHT)) + 1)})

    def test_quest_log_should_keep_what_was_found_when_given_the_three_things(self):
        for clue, who in enumerate(('Stepladder', 'Ruled Page', 'Stuck Wheel')):
            said = STORY[STORY.index(f'\t{who}::#'):]
            said = said[:said.index('F_LastFound')].replace(r'\"', '``')
            said = re.sub(r'\^[0-9A-F]{6}', '', ''.join(re.findall(r'"([^"]*)"', said)))
            for told in lines(97086 + clue):
                for part in re.split(r'(?<=[.?]) (?=\\"|[A-Z])', told):
                    self.assertIn(part.replace(r'\"', '``'), said)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/last-second')
        [cost] = re.findall(rf'\.Cost{ESCAPEMENT}, 60798, (\d+)', TOMBS)
        half, freeze = numbers('.Half', FIGHT), [number(name, FIGHT) // 1000 for name in ('.Freeze', '.Winter')]
        pillar = MOBS[number('.Pillar', FIGHT)]['Hp']
        for told in (f'level {number("$@LastLevel", LIVES)} or higher',
                     f'everything within {number("$@StrikeReach", LIVES)} cells of you stops for '
                     f'{number("$@StrikeStop", LIVES) // 1000} seconds',
                     f'within {number(".Reach", LIVES)} cells that still has an image, every '
                     f'{number(".Every", LIVES)} seconds',
                     f'every second it fights, for {number(".Tightest", LIVES) // number(".Wound", LIVES)} seconds',
                     f'{number(".Step", FIGHT)} seconds later everybody in that hour loses '
                     f'{number(".HandHurt", FIGHT)}% of their HP',
                     f'everybody within {number(".Bell", FIGHT)} cells of the middle loses '
                     f'{number(".BellHurt", FIGHT)}%', f'It says which {2 * number(".Step", FIGHT)} seconds ahead',
                     f'At {half[0]}% it takes back the last {number(".Back", FIGHT)} seconds',
                     f'spring for {half[0]}%, summer for {half[1]}%, fall for {half[2]}%',
                     f'The pillars have {pillar:,} HP each. They stand around the middle: spring {{}} of it, summer '
                     f'{{}}, fall {{}} and winter {{}}.'.format(*(
                         ('south', 'north')[y > number('.Y', FIGHT)] + ('west', 'east')[x > number('.X', FIGHT)]
                         for x, y in PILLARS.values())),
                     f'takes {number(".Cracked", FIGHT)}% damage',
                     f'At {half[3]}% it stops for {freeze[0]} seconds, or for {freeze[1]} if winter is broken',
                     f'back {GOBACK["GOBACK_SECONDS"]} seconds instead',
                     f"If that was less than {GOBACK['GOBACK_LEAST_HP']}%, you get {GOBACK['GOBACK_LEAST_HP']}%",
                     f'For {GOBACK["GOBACK_SAFE"] / 1000} seconds after that',
                     f'or past it within {GOBACK["GOBACK_THROUGH"]} cell', f'{MOBS[ESCAPEMENT]["Hp"]:,} HP',
                     f'For {cost} Wound Spring, its gravestone', f'back for {cost} Wound Spring',
                     f'for {number(".Stones", TARRY)} Standstill Tempering Stones'):
            self.assertIn(told, walk)
        self.assertEqual(number('$@Strikes', LIVES), 12)    # "Every twelfth Ticker"
        self.assertEqual(GOBACK['GOBACK_PART'], 3)  # "a third of its HP"
        for mob_id in (TICKER, RATCHET, WINDER, MAINSPRING):
            self.assertIn('| {Name} | {Level} |'.format(**MOBS[mob_id]), walk)
        for who in ('Stepladder::#ltspot0', 'Ruled Page::#ltspot1', 'Stuck Wheel::#ltspot2'):
            self.assertIn('{}, {}'.format(*THINGS[who]), walk)

    def test_guides_should_give_the_scripts_numbers_when_given_the_pages(self):
        guide = page('guides/standstill')
        for told in (f'(from level {number("$@LastLevel", LIVES)})',
                     f'where you were {GOBACK["GOBACK_SECONDS"]} seconds ago, with the HP you had then, and at least '
                     f'{GOBACK["GOBACK_LEAST_HP"]}%',
                     f'every creature within {number("$@StrikeReach", LIVES)} cells of you stops for '
                     f'{number("$@StrikeStop", LIVES) // 1000} seconds',
                     f"every {number('.Every', LIVES)} seconds it winds back whatever's most hurt within "
                     f"{number('.Reach', LIVES)} cells",
                     f'for up to {number(".Tightest", LIVES) // number(".Wound", LIVES)} seconds',
                     f'Every {number(".Step", FIGHT)} seconds it hits one of the twelve hours',
                     f'puts everything back {number(".Back", FIGHT)} seconds'):
            self.assertIn(told, guide)
        self.assertEqual(re.search(rf'^{MAP}\tmapflag\tgoback\t(\d+)', LAST, re.M)[1], '60')  # "once a minute"
        self.assertIn(f'back where you were {GOBACK["GOBACK_SECONDS"]} seconds ago instead', page('guides/camp'))


if __name__ == '__main__':
    unittest.main()
