"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import defaultdict
from itertools import permutations
from pathlib import Path

import yaml

from test_clues import lines
from test_folio import far
from test_forge import number, numbers
from test_long_desk import strings
from test_loose_roots import CLEAR, nearest, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
DRAWER, ACT, TOMBS = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in ('drawer', 'act6', 'tombs'))
SOURCE = {name: int(value) for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / 'src/map/family.hpp').read_text(encoding='utf-8'))}
MAP = 'a6_drawer'
ARRIVAL = (23, 150)
UNCLE, *_, EXECUTOR = range(31934, 31940)
FRONT, WILLS, WHO, FIGHT = re.split("//===== (?:Five Wills|Who's Who|The Executor)", DRAWER)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
THINGS = places(MAP, DRAWER + ACT)
PLACES = list(zip(numbers('.PX', FIGHT), numbers('.PY', FIGHT)))
BOSS = number('.X', FIGHT), number('.Y', FIGHT)


def families():
    """{the cell a family is at home on: the monsters in it}"""
    found = defaultdict(list)
    for x, y, mob, n in re.findall(rf'^{MAP},(\d+),(\d+),4,4\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M):
        found[int(x), int(y)] += [int(mob)] * int(n)
    return found


class DrawerTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        self.assertEqual([who for who, (x, y) in THINGS.items()
                          if not any((x + i, y + j) in found for i in range(-2, 3) for j in range(-2, 3))], [])
        self.assertEqual([at for at in (*families(), *PLACES, BOSS) if at not in found], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who in ('Mothballs#a6', 'Near Enough#a6', 'Whatsername#a6', 'Waypoint#515'):
            self.assertGreater(min(far(THINGS[who], home) for home in families()), 4 + CLEAR, who)

    def test_families_should_have_four_to_six_and_a_spot_of_their_own_when_given_the_map(self):
        """The server knows a family by the cell that its spawn lines share."""
        self.assertGreater(len(families()), 40)
        for home, family in families().items():
            self.assertIn(len(family), range(4, 7), home)
            self.assertTrue(all(MOBS[mob].get('Leaves') for mob in family), home)
        self.assertGreater(nearest(list(families())), 2 * SOURCE['FAMILY_HOME'])

    def test_blotter_should_fit_one_will_when_every_last_page_is_laid_against_it(self):
        """What it has soaked up are the ends of the last lines, with nothing under them, not even a signature."""
        soaked = [re.sub(r'\^[0-9A-F]{6}', '', text)[::-1].strip('.') for text in
                  re.findall(r'"\\"(\^0000FF(?:sgniht|\.enim)[^"]*)\\""', WILLS)]
        self.assertEqual(soaked, ['better at making things', "it isn't mine"])
        last = strings('.Last$', WILLS)
        fits = [i for i, text in enumerate(last) if all(line in text for line in soaked)
                and text.endswith(soaked[1] + '.')]
        self.assertEqual(fits, [4])
        self.assertEqual([len(strings(name, WILLS)) for name in ('.Name$', '.Front$', '.Text$', '.Fits$')], [5, 5, 5, 4])

    def test_quest_log_should_keep_how_each_will_ends_when_a_player_has_read_it(self):
        for i, text in enumerate(strings('.Last$', WILLS)):
            self.assertIn(text, ' '.join(lines(97103 + i)))

    def test_picture_should_have_one_answer_when_given_the_backs_of_the_portraits(self):
        """Five stand in a row, with a hole after the third."""
        says = strings('.Says$', WHO)
        for i, text in enumerate(says):
            self.assertIn(re.sub(r'\^[0-9A-F]{6}', '', text), ' '.join(lines(97109 + i)))
        row = (0, 1, 2, 4, 5)    # 3 is the hole
        answers = []
        for signe, odd, ash, gunnar, stig in permutations(row):
            if (signe == 5 and abs(stig - 3) == 1 and abs(ash - gunnar) == 1 and {ash - 1, ash + 1} <= {*row}
                    and abs(odd - signe) == max(abs(at - signe) for at in row)):
                answers.append([name for _, name in sorted(zip((signe, odd, ash, gunnar, stig),
                                                               ('Signe', 'Odd', 'Grandmother Ash', 'Gunnar', 'Stig')))])
        self.assertEqual(answers, [strings('.Who$', WHO)])

    def test_notes_should_leave_the_quest_log_when_their_quest_is_finished(self):
        self.assertRegex(FRONT, r'completequest 90619;\n\tfor \(\.@k = 97103; \.@k <= 97108; \.@k\+\+\)\n'
                                r'\t\tcallfunc "F_ClueNotes", \.@k, false;')
        self.assertRegex(WHO, r'completequest 99017;\n\tfor \(\.@k = 97109; \.@k <= 97113; \.@k\+\+\)\n'
                              r'\t\tcallfunc "F_ClueNotes", \.@k, false;')

    def test_quest_marks_should_come_back_when_a_player_comes_back_to_the_map(self):
        loads = FRONT[FRONT.index('OnPCLoadMapEvent:'):].partition('end;')[0]
        for marks in ('F_WillMarks', 'F_PortraitMarks'):
            self.assertIn(f'callfunc "{marks}"', loads)

    def test_places_should_be_in_reach_of_each_other_when_the_last_line_goes_to_the_debts(self):
        """The Executor has read out all four lines four seconds before she puts the will down. Whoever stands on the
        debts has two other places close enough to get to by then, and nobody can stand on two at once."""
        lines_read = 4
        left = number('.Reading', FIGHT) - lines_read
        for place in PLACES:
            self.assertGreaterEqual(sum(far(place, other) * .15 < left for other in PLACES if other != place), 2)
        self.assertGreater(nearest(PLACES), 2 * number('.Near', FIGHT))
        self.assertLess(number('.Reading', FIGHT) + number('.Keeps', FIGHT), number('.Cycle', FIGHT))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/drawer')
        [cost] = re.findall(rf'\.Cost{EXECUTOR}, 60832, (\d+)', TOMBS)
        [(delay, spread)] = [tuple(map(int, found)) for found in
                             re.findall(rf'\tboss_monster\t[^\t]+\t{EXECUTOR},1,(\d+),(\d+)', ACT)]
        minutes = int(re.search(r'\.@for = getstatus\(SC_CAMP_CAKE\) \? \d+ : (\d+);', FRONT)[1])
        for told in (f"they hit {SOURCE['FAMILY_HARDER']}% harder and give {SOURCE['FAMILY_EXP']}% more EXP",
                     f"within {SOURCE['FAMILY_FLAME_CELLS']} cells of them, for {SOURCE['FAMILY_FLAME']}% of your Max HP",
                     f"they hit from up to {SOURCE['FAMILY_DISTANCE']} cells away",
                     f"the next {SOURCE['FAMILY_COAT']} hits don't get through",
                     f"within {SOURCE['FAMILY_COAT_CELLS']} cells of it, every {SOURCE['FAMILY_COAT_AGAIN'] // 1000} "
                     f"seconds", f'Take {number(".Letters", FRONT)} Returned Letters to Near Enough',
                     f'For {minutes} minutes whatever you kill leaves its strength to you: you hit '
                     f'{SOURCE["FORGED_HARDER"]}% harder for each, up to '
                     f'{SOURCE["FORGED_HARDER"] * SOURCE["FORGED_MOST"] // SOURCE["FAMILY_OWN"]}%',
                     f'repeats every {number(".Cycle", FIGHT)} seconds',
                     f'You have to be within {number(".Near", FIGHT)} cells of the spot',
                     f'It all lasts {number(".Keeps", FIGHT)} seconds',
                     f'She gets {number(".Heals", FIGHT)}% of her HP back',
                     f'They lose {number(".Owed", FIGHT)}% of their Max HP',
                     f'for {number(".Stamped", FIGHT)}% of the HP of everybody within {number(".Stamp", FIGHT)} cells',
                     'At {}% and {}%'.format(*numbers('.Mark', FIGHT)),
                     f'once {number(".StageFor", FIGHT)} seconds have passed since the fight started',
                     f'For {cost} Returned Letter her gravestone', f'{MOBS[EXECUTOR]["Hp"]:,} HP',
                     f'comes back {delay // 60000} to {(delay + spread) // 60000} minutes'):
            self.assertIn(told, walk)
        for mob_id in range(UNCLE, EXECUTOR + 1):
            self.assertIn('| {Name} | {Level} |'.format(**MOBS[mob_id]), walk)
        for who, at in THINGS.items():
            if re.search(r'#(?:wl|bk|explace)|Blotter|Picture|Mothballs|Near Enough|Whatsername|Waypoint', who):
                self.assertIn('{}, {}'.format(*at), walk, who)

    def test_guide_should_give_the_scripts_numbers_when_given_the_page(self):
        guide = page('guides/vacancy')
        for told in (f"a relative hits {SOURCE['FAMILY_HARDER']}% harder and gives {SOURCE['FAMILY_EXP']}% more EXP",
                     f"within {SOURCE['FAMILY_FLAME_CELLS']} cells burns for {SOURCE['FAMILY_FLAME']}% of their Max HP",
                     f'makes one out of {number(".Letters", FRONT)} Returned Letters',
                     f'Every {number(".Cycle", FIGHT)} seconds she rings her bell',
                     f'They lose {number(".Owed", FIGHT)}% of their HP', f'She gets {number(".Heals", FIGHT)}% of hers',
                     f'It all lasts {number(".Keeps", FIGHT)} seconds', f'Get {number(".Stamp", FIGHT) + 1} cells away'):
            self.assertIn(told, guide)


if __name__ == '__main__':
    unittest.main()
