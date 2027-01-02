"""The danger pass (PROGRESSION.md): common melee monsters on every field map have a swing that Flee can't dodge.
Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import re
import unittest
from collections import Counter, defaultdict
from pathlib import Path


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bestiary = _module('bestiary_build', 'bestiary/build.py')
calculator = _module('calc_build', 'calc/build.py')

ROOT = Path(__file__).resolve().parent.parent
GUIDED_ATTACK = '172'
# Levels 1 to 12, where a new character learns to play.
STARTER_MAPS = ('a1_fild01',)
# A spawn that takes this long to come back is a rare.
RARE_DELAY = 60000
SPAWN = re.compile(r'^(a\d_\w+),\d+,\d+\S*\tmonster\t[^\t]+\t(\d+),(\d+)(?:,(\d+))?', re.M)
# The monster AI type that stays "angry" until it's hit (MD_ANGRY, src/map/mob.hpp), when only "angry" skills work.
ANGRY_AI = 4
MELEE_RANGE = 3


def field_maps():
    """{map: Counter of its monsters} for the acts' field maps, rares and the starter maps left out."""
    maps = defaultdict(Counter)
    for path in (ROOT / 'npc/custom').glob('act[1-6].txt'):
        for name, mob, count, delay in SPAWN.findall(path.read_text(encoding='utf-8')):
            if name not in STARTER_MAPS and int(delay or 0) < RARE_DELAY:
                maps[name][int(mob)] += int(count)
    maps['a5_dun04'][31046] += 10  # the Knights at the Queen's table, whom hall_of_the_slain.txt calls
    return maps


def guided_rows():
    """{monster: its Guided Attack lines, each split into its fields}"""
    rows = defaultdict(list)
    for line in (ROOT / 'db/import/mob_skill_db.txt').read_text(encoding='utf-8').splitlines():
        fields = line.split(',')
        if not line.startswith('//') and len(fields) > 3 and fields[3] == GUIDED_ATTACK:
            rows[int(fields[0])].append(fields)
    return rows


class DropTests(unittest.TestCase):
    def test_monsters_should_have_no_more_drops_than_the_server_reads_when_called(self):
        most = int(re.search(r'#define MAX_MOB_DROP (\d+)', (ROOT / 'src/map/mob.hpp').read_text(encoding='utf-8'))[1])
        over = [mob for mob, data in bestiary.monsters().items() if len(data.get('Drops', [])) > most]
        self.assertEqual(over, [])


class DangerPassTests(unittest.TestCase):
    def test_field_maps_should_have_two_to_four_monsters_flee_cannot_stop_when_called(self):
        guided = guided_rows()
        maps = field_maps()
        self.assertGreater(len(maps), 60)
        for name, monsters in maps.items():
            with self.subTest(map=name):
                found = [mob for mob in monsters if mob in guided]
                self.assertIn(len(found), range(2, 5))
                self.assertGreaterEqual(sum(monsters[mob] for mob in found), monsters.total() / 4)

    def test_guided_attacks_should_come_from_melee_monsters_in_every_fighting_state_when_called(self):
        mobs = bestiary.monsters()
        for mob, rows in guided_rows().items():
            with self.subTest(monster=mobs[mob]['Name']):
                self.assertLessEqual(mobs[mob].get('AttackRange', 1), MELEE_RANGE)
                states = ['attack', 'angry'] if mobs[mob].get('Ai') == ANGRY_AI else ['attack']
                self.assertEqual([row[2] for row in rows], states)
                self.assertEqual(len({row[7] for row in rows}), 1)

    def test_guided_attacks_should_wait_at_least_five_seconds_and_have_no_cast_time_when_called(self):
        for mob, rows in guided_rows().items():
            for row in rows:
                with self.subTest(monster=mob, state=row[2]):
                    self.assertEqual(row[6], '0')
                    self.assertGreaterEqual(int(row[7]), 5000)

    def test_attack_skills_should_be_known_to_the_calculator_when_a_field_monster_uses_them(self):
        # It raises at one that isn't, and then the site's calculator keeps its old data
        self.assertTrue(calculator.field_attacks())


if __name__ == '__main__':
    unittest.main()
