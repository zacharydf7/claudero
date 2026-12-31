"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))
from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import places  # noqa: E402
from test_raising_ground import page, spots  # noqa: E402
from test_supper import words as words_in  # noqa: E402

SCRIPT = (ROOT / 'npc/custom/bagot_lab.txt').read_text(encoding='utf-8')
MAP = '1@jorlab'
NPCS = places(MAP, SCRIPT)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOSS = MOBS[number('.Boss', SCRIPT)]
ENTER = next(instance['Enter'] for instance in yaml.safe_load(
    (ROOT / 'db/re/instance_db.yml').read_text(encoding='utf-8'))['Body'] if instance['Name'] == 'Bagot Laboratory')
TICK = number('.Tick', SCRIPT) / 1000
WIKI = page('wiki/bagot')
SHELF = [(x, number('.ShelfY', SCRIPT)) for x in numbers('.ShelfX', SCRIPT)]
HATCH = number('.X', SCRIPT), number('.Y', SCRIPT)
SPOTS = spots('.SpotX', '.SpotY', SCRIPT)
HEARTS = spots('.HeartX', '.HeartY', SCRIPT)
FLOOR = walk_steps(MAP, (ENTER['X'], ENTER['Y']))
# What a monster of level 2 of each element is weakest to (db/re/attr_fix.yml), as the site calls it
WEAK = {'Water': 'Wind', 'Fire': 'Water', 'Wind': 'Earth', 'Earth': 'Fire', 'Ghost': 'Ghost', 'Holy': 'Shadow',
        'Shadow': 'Holy'}


def words(name):
    return words_in(name, SCRIPT)


WHAT, DOES, BUT, STARS = words('What'), words('Does'), words('But'), numbers('.Stars', SCRIPT)
EVERY = numbers('.Every', SCRIPT)


def apart(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class BagotTests(unittest.TestCase):
    def test_places_should_be_reachable_when_walking_in(self):
        pots = spots('.PotX', '.PotY', SCRIPT)
        listed = list(NPCS.values()) + SHELF + pots + [HATCH] + SPOTS + HEARTS
        self.assertEqual([spot for spot in listed if spot not in FLOOR], [])

    def test_every_ingredient_should_have_all_of_its_lines_when_it_is_delivered(self):
        self.assertEqual([who for who in NPCS if re.search(r'#bl\d', who)], [f'{what}#bl{i}' for i, what in enumerate(WHAT)])
        for name in ('First', 'Last', 'Label', 'Does', 'But', 'Element'):
            self.assertEqual(len(words(name)), len(WHAT), name)
        for name in ('.Stars', '.Body', '.Every'):
            self.assertEqual(len(numbers(name, SCRIPT)), len(WHAT), name)
        for of, what in enumerate(('.Quick', '.Damp', '.Stone', '.Spawn', '.Cap', '.Twice', '.Lead', '.Shell', '.Flash',
                                   '.Heart')):
            self.assertEqual(number(what, SCRIPT), of)
        for case, what in re.findall(r'case (\d+):\t// (.+)', SCRIPT):
            self.assertEqual(WHAT[int(case)], what)

    def test_names_should_fit_when_two_go_together(self):
        """A monster's name is cut after 23 letters."""
        self.assertLessEqual(max(map(len, words('First'))) + 1 + max(map(len, words('Last'))), 23)

    def test_quicksilver_should_get_far_when_it_goes(self):
        for spot in [HATCH] + SPOTS:
            self.assertTrue(any(apart(spot, other) >= 8 for other in SPOTS), spot)

    def test_the_other_half_should_be_out_of_reach_when_a_creature_hatches(self):
        """Lodestone never walks, so with the heart in the pot as well it stays as far away as it hatched."""
        for spot in HEARTS:
            self.assertGreaterEqual(apart(spot, HATCH), 8, spot)

    def test_labels_should_give_the_scripts_numbers_when_something_happens(self):
        for i, every in enumerate(EVERY):
            if every:
                self.assertIn(f'Every {every * TICK:.0f} seconds', DOES[i])
        later, look = number('.Later', SCRIPT) * TICK, number('.Look', SCRIPT) * TICK
        self.assertIn(f'{later:.0f} seconds later', DOES[1])
        self.assertIn(f'{later:.0f} seconds later', DOES[4])
        self.assertIn(f'{later:.0f} seconds apart', DOES[5])
        self.assertGreaterEqual(min(later, look), 1.5)
        self.assertIn(f"every {number('.Beat', SCRIPT) * TICK:.0f} seconds", DOES[9])
        self.assertIn(f"It takes {number('.Lost', SCRIPT) * TICK:.0f} seconds", BUT[0])
        self.assertIn(f"Every {number('.Nod', SCRIPT) * TICK:.0f} seconds it nods off for {number('.Nap', SCRIPT) * TICK:.0f}",
                      BUT[4])
        self.assertIn(f"Struck for {number('.Broken', SCRIPT) * TICK:.0f} seconds", BUT[7])
        self.assertIn(f"for {number('.Blind', SCRIPT) * TICK:.0f} seconds", BUT[8])
        for told, text in (("'Map$, .@x, .@y, 4, 35,", DOES[1]), ("[UMOB_Y], 1, 25,", DOES[4]), ('.@k], 30, ', DOES[8])):
            self.assertIn(told, SCRIPT)
            self.assertIn(f"{told.rstrip(', ').split()[-1]}% of", text)
        for part, sign, percent, text in ((8, 5, 60, BUT[0]), (3, 2, 50, BUT[4]), (5, 4, 25, BUT[5]), (7, 5, 40, BUT[9])):
            self.assertIn(f'.@part * {part} / {sign};', SCRIPT)
            self.assertEqual(100 * part // sign - 100, percent)
            self.assertIn(f'takes {percent}% more damage', text)
        self.assertIn('.@part * 3 / 5;', SCRIPT)
        self.assertIn('40% less damage', DOES[6])

    def test_creature_should_start_afresh_when_the_one_before_it_left_something(self):
        taken = SCRIPT.split('\nS_Taken:')[1].split('return;')[0]
        states = set(re.findall(r"'[A-Z]\w*", taken)) - {"'Map", "'Mob", "'Clock"}
        self.assertTrue(states)
        self.assertLessEqual(states, set(re.findall(r"'\w+", re.search(r"^\t('Ins = .*) = 0;$", SCRIPT, re.M)[1])))

    def test_mushroom_should_stay_until_it_goes_off_when_somebody_hits_it(self):
        self.assertIn(".Item + .Cap, 1;\n\t\t\tsetunitdata $@mobid[0], UMOB_DMGIMMUNE, 1;", SCRIPT)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        for i, what in enumerate(WHAT):
            row = [cell.strip() for cell in re.search(rf'\| {what} \|((?: [^|]+ \|){{4}})', WIKI)[1].strip(' |').split('|')]
            self.assertEqual(int(row[2]), STARS[i], what)
            self.assertEqual(row[3], WEAK[words('Element')[i]], what)
            for text, told in ((row[0], DOES[i]), (row[1], BUT[i])):
                self.assertLessEqual(set(re.findall(r'\d+', text)), set(re.findall(r'\d+', told)), what)
        few, many = numbers('.Bonus', SCRIPT)
        for text in (f"It's level {BOSS['Level']} and has {BOSS['Hp']:,} HP",
                     f'1 more with {few} or {many - 1} stars in The Remainder, and 2 more with {many}'):
            self.assertIn(text, WIKI)


if __name__ == '__main__':
    unittest.main()
