"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from test_forge import number, numbers
from test_loose_roots import places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/thanatos_tower.txt').read_text(encoding='utf-8')
OPENS = (ROOT / 'npc/custom/memory_instances.txt').read_text(encoding='utf-8')
WALK = page('wiki/tower')
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
        if 20784 <= mob['Id'] <= 20800 and 'Hp' in mob}
FLOOR = '{}@thts'.format
MEMORIES = ['Hatred', 'Agony', 'Sorrow', 'Despair', 'Anger']


def spots(name):
    """The (x, y) of each place in the script's .NameX and .NameY."""
    return list(zip(numbers(f'.{name}X', SCRIPT), numbers(f'.{name}Y', SCRIPT), strict=True))


def beside(found, spot, away=1):
    near = range(-away, away + 1)
    return any((spot[0] + dx, spot[1] + dy) in found for dx in near for dy in near)


def arrivals():
    """The cell each floor is entered at, and the start of each flight of stairs, both in the order of their numbers."""
    stair_x, stair_y, floor_x, floor_y = (list(map(int, found.split(','))) for found in
                                          re.findall(r'setarray \.@[xy], (0, [\d, ]+);', SCRIPT))
    return list(zip(floor_x, floor_y, strict=True)), list(zip(stair_x, stair_y, strict=True))


class ThanatosTowerTests(unittest.TestCase):
    def test_climb_should_be_walkable_when_going_from_each_arrival_to_the_next_door(self):
        floors, stairs = arrivals()
        flights = [(74, 371), *stairs[1:]]
        for start, door in zip(flights, spots('Up'), strict=True):
            self.assertIn(door, reachable(FLOOR(1), start))
        self.assertIn(places(FLOOR(2), SCRIPT)['#ttout0'], reachable(FLOOR(2), floors[2]))
        pairs = [(x + k, y) for x, y in spots('Pair') for k in (0, 1)]
        for memory, (door, piece) in enumerate(zip(spots('Out'), spots('Piece'), strict=True)):
            found = reachable(FLOOR(3 + memory), floors[3 + memory])
            for spot in [door, piece, *(pairs if memory == 0 else [])]:
                self.assertIn(spot, found, MEMORIES[memory])
        found = reachable(FLOOR(7), floors[7])
        self.assertEqual([spot for spot in spots('Statue') if not beside(found, spot, 3)], [])
        self.assertIn(places(FLOOR(7), SCRIPT)['#ttout5'], found)

    def test_last_room_should_be_reachable_when_coming_up_from_anger(self):
        [start] = set(re.findall(r'warp instance_mapname\("8@thts"\), (\d+), (\d+);', SCRIPT))
        found = reachable(FLOOR(8), tuple(map(int, start)))
        chest = re.search(r'^8@thts,(\d+),(\d+),', OPENS, re.M)
        listed = [*spots('Arm'), (number('.CX', SCRIPT), number('.CY', SCRIPT)), tuple(map(int, chest.groups())),
                  *(spot for spot in places(FLOOR(8), SCRIPT).values() if spot != (1, 1))]
        self.assertEqual([spot for spot in listed if not beside(found, spot)], [])

    def test_npcs_should_stand_where_the_lists_say_when_given_each_memory(self):
        doors, up = places(FLOOR(1), SCRIPT), [f'#ttup{i}' for i in range(6)]
        self.assertEqual([doors[name] for name in up], spots('Up'))
        self.assertEqual([places(FLOOR(3 + i), SCRIPT)[f'#ttout{i + 1}'] for i in range(4)], spots('Out'))
        anger, last = places(FLOOR(7), SCRIPT), places(FLOOR(8), SCRIPT)
        self.assertEqual([anger[f'Statue of {name}#tta{i}'] for i, name in enumerate(MEMORIES[:4])], spots('Statue'))
        self.assertEqual([last[f'{name}#tts{i}'] for i, name in enumerate(MEMORIES)], spots('Arm'))

    def test_monsters_should_have_stats_when_the_script_calls_them(self):
        called = [number('.Watch', SCRIPT), number('.Boss', SCRIPT), number('.Broken', SCRIPT), *numbers('.Pair', SCRIPT),
                  *numbers('.Angel', SCRIPT)[1:], *numbers('.Piece', SCRIPT), *numbers('.Woken', SCRIPT)]
        self.assertEqual(sorted(called), sorted(MOBS))
        boss, broken = MOBS[number('.Boss', SCRIPT)], MOBS[number('.Broken', SCRIPT)]
        self.assertEqual((boss['Hp'], boss['Level']), (broken['Hp'], broken['Level']))

    def test_angels_should_count_as_kills_when_they_carry_the_runs_event(self):
        spawns = re.findall(r'\t(?:area)?monster [^;]*"::OnFoe";(.*?)return;', SCRIPT, re.S)
        self.assertEqual(['UMOB_KILLEVENT, 1;' in after for after in spawns], [True, True])

    def test_thanatos_should_not_die_before_he_breaks_when_a_blow_would_pass_it(self):
        fight = SCRIPT.split('\nOnFight:')[1].split('\n\tend;\n\n')[0]
        self.assertIn("setunitdata 'Boss, UMOB_HPMARK, .@mob[UMOB_MAXHP] / 100 * .Breaks;", fight)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        names = re.search(r'setarray \$@MemName\$, (.*?);', OPENS, re.S)[1].split(',')
        [level] = [lv for name, lv in zip(names, numbers('$@MemMinLv', OPENS), strict=True) if 'Thanatos Tower' in name]
        boss, piece = MOBS[number('.Boss', SCRIPT)], MOBS[numbers('.Piece', SCRIPT)[0]]
        self.assertEqual({MOBS[mob]['Hp'] for name in ('.Piece', '.Woken') for mob in numbers(name, SCRIPT)}, {piece['Hp']})
        takes = numbers('.Takes', SCRIPT)
        self.assertEqual((takes[0], len(numbers('.PairX', SCRIPT))), (100, 10))
        weak = re.search(r"'Weak = 'Tick \+ (\d+);", SCRIPT)[1]
        quake = re.search(r"F_Burst\", \.@map\$, .*?, (\d+), (\d+),", SCRIPT)
        sword = re.search(r"F_Burst\", 'Map\$\[8\], .*?, (\d+), (\d+),", SCRIPT)
        for told in (f'You need level {level} and The Clock finished',
                     f'level {boss["Level"]} and {boss["Element"]}, with {boss["Hp"]:,} HP',
                     f'Each piece has {piece["Hp"]:,} HP', 'the next ones at {}, {} and {}% of his HP'.format(*takes[1:4]),
                     f'Anger at {takes[4]}%', f'At {number(".Breaks", SCRIPT)}% he breaks', f'takes double damage for {weak} seconds',
                     f'takes {quake[2]}% of your HP. Step {int(quake[1]) + 1} cells away',
                     f'Get {int(sword[1]) + 1} cells away from him within 3 seconds, or lose {sword[2]}% of your HP',
                     'in ten pairs'):
            self.assertIn(told, WALK)
        for mob, name in zip(numbers('.Piece', SCRIPT), ('Odium', 'Dolor', 'Maero', 'Despero'), strict=True):
            self.assertIn(f'{name} ({MOBS[mob]["Element"]})', WALK)
        for (x, y), mob in zip(spots('Statue'), numbers('.Woken', SCRIPT), strict=True):
            self.assertIn(f'at {x}, {y}: {MOBS[mob]["Name"]} ({MOBS[mob]["Element"]})', WALK)
        for memory, count in re.findall(r'callsub S_Foes, (\d), [\d, ]+, \.Angel\[\d\], (\d+); break;', SCRIPT):
            angel = MOBS[numbers('.Angel', SCRIPT)[int(memory) - 3]]
            self.assertIn(f'{count} {angel["Name"]}s ({angel["Element"]})', WALK)


if __name__ == '__main__':
    unittest.main()
