"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from itertools import permutations
from pathlib import Path

import yaml

from test_forge import numbers
from test_loose_roots import places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/tomb_of_remorse.txt').read_text(encoding='utf-8')
MAP = '1@spa2'
NPCS = places(MAP, SCRIPT)
WARPS = [((int(x), int(y)), (int(to_x), int(to_y))) for x, y, to_x, to_y in re.findall(
    rf'^{MAP},(\d+),(\d+),0\twarp\t[^\t]+\t1,1,{MAP},(\d+),(\d+)', SCRIPT, re.M)]
FOES = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
        if 31840 <= mob['Id'] <= 31854}


def spots(name):
    """The (x, y) of each place in the script's 'NameX and 'NameY."""
    return list(zip(numbers(f"'{name}X", SCRIPT), numbers(f"'{name}Y", SCRIPT), strict=True))


def words(name):
    """The strings in the script's list of that name."""
    return re.findall(r'"((?:[^"\\]|\\.)*)"', re.search(rf'setarray {re.escape(name)},(.*?);\n', SCRIPT, re.S)[1])


NINE = words('.Name$')


class TombOfRemorseTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_door_and_mark(self):
        found = set().union(*(reachable(MAP, arrival) for arrival in [(51, 197), *(to for _, to in WARPS)]))
        listed = {who: spot for who, spot in NPCS.items() if not who.startswith('#trcut')}
        listed.update({f'door {spot}': spot for spot, _ in WARPS})
        listed.update({f'room {spot}': spot for spot in spots('Room')})
        listed.update({f'mark {x}, {y}': (int(x), int(y)) for x, y in
                       re.findall(r'viewpoint .*? \? 1 : 2, (\d+), (\d+), \d+, 0x', SCRIPT)})
        self.assertGreater(len(listed), 50)
        self.assertEqual([who for who, (x, y) in listed.items() if not any(
            (x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])

    def test_lists_should_be_where_things_stand_when_given_the_scripts_npcs(self):
        for name, people in {'Oath': [f'Oath#tro{i}' for i in range(3)],
                             'Grave': [f'His {who}#trs{i}' for i, who in enumerate(
                                 ('Mother', 'Sister', 'Teacher', 'Friend', 'Horse'))],
                             'Left': [f'{who}#trg{i}' for i, who in enumerate(NINE)],
                             'Light': [f'#trlight{i}' for i in range(4)]}.items():
            with self.subTest(name):
                self.assertEqual(spots(name), [NPCS[person] for person in people])
        self.assertEqual(spots('Grave'), [NPCS[f'#trcandle{i}'] for i in range(5)])

    def test_the_nine_should_each_have_their_words_and_monster_when_called(self):
        for name in ('.Name$', '.Boon$', '.Left$', '.Joins$'):
            self.assertEqual(len(words(name)), 9, name)
        self.assertEqual([FOES[31845 + i]['Name'] for i in range(9)], NINE)
        self.assertEqual([line.split(' : ')[0] for line in words('.Joins$')], NINE)
        self.assertEqual({f'{who}#tra{i}' for i, who in enumerate(NINE)} - set(NPCS), set())

    def test_stones_should_give_one_order_when_given_every_order_and_free_stone(self):
        """What the three kinds of stone say, checked against every order they could be true of."""
        stone = SCRIPT[SCRIPT.index('script\tHis Mother#trs0'):]
        self.assertEqual([f'His {name.split()[1].title()}#trs{i}' for i, name in enumerate(
            re.findall(r'"(his \w+)"', re.search(r'setarray \.@name\$, (.*?);', stone)[1]))],
            [who for who in NPCS if '#trs' in who])
        kinds = [int(kind) for kind in re.search(
            r"'Told\['Order\[\.@i\]\] = \.@i < \.@free \? (\d) : \.@i > \.@free \? (\d) : (\d);", SCRIPT).groups()]
        step = {int(kind): int(sign + '1') for kind, sign in re.findall(
            r"case (\d):\n\t\tmes [^\n]*'Order\[\.@at ([+-]) 1\]", stone)}
        self.assertIn("'Place['Order[.@i]] = .@i;", SCRIPT)
        orders = list(permutations(range(5)))

        def says(order, free, stone):
            at = order.index(stone)
            kind = kinds[0] if at < free else kinds[1] if at > free else kinds[2]
            return (kind, order[at + step[kind]] if kind in step else at)

        def true_of(order, stone, said):
            at = order.index(stone)
            if said[0] not in step:
                return at == said[1]
            return 0 <= at + step[said[0]] < 5 and order[at + step[said[0]]] == said[1]

        for free in range(5):
            stones = [says(orders[0], free, stone) for stone in range(5)]
            self.assertEqual([order for order in orders if all(map(true_of, [order] * 5, range(5), stones))], orders[:1])

    def test_big_attacks_should_be_over_before_the_next_when_ambition_and_patience_change_them(self):
        [cut, dark] = map(int, re.search(r"\.@at == (\d+)\) \{.*?\.@at == 'Half \+ (\d+)\) \{", SCRIPT, re.S).groups())
        # The length of a round changes only as one starts.
        [short, usual] = map(int, re.search(r"if \(!'At\)[^\n]*\n\t\t'Half = [^?]*\? (\d+) : (\d+);", SCRIPT).groups())
        self.assertEqual(SCRIPT.count("'Half = "), 1)
        for half in (short, usual):
            for wait in (2, 3, 4):
                self.assertLess(cut + wait, half + dark)
                self.assertLess(half + dark + wait + 1, 2 * half + cut)

    def test_retribution_should_warn_before_it_watches_when_given_what_it_says(self):
        hands = SCRIPT[SCRIPT.index('\nS_Hands:'):SCRIPT.index('\nS_Won:')]
        warned = hands.index("if (!'Warned)")
        [warn] = map(int, re.findall(r'getarg\(0\) == (\d+)', hands[:warned]))
        [watch, judge] = map(int, re.findall(r'getarg\(0\) == (\d+)', hands[warned:]))
        self.assertLess(hands.index("'Warned = true;"), warned)
        self.assertIn(f'In {watch - warn} seconds, stop hurting Thanatos for {judge - watch} seconds!', hands)

    def test_map_should_have_a_minimap_when_its_marks_need_one(self):
        # The official client has none for this map, and then no mark shows.
        self.assertTrue(list((ROOT / 'client-patch/data/texture').glob(f'*/map/{MAP}.bmp')))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/tomb')
        [cut] = re.findall(r'callsub S_Cut, (\d+)', SCRIPT)
        [dark] = re.findall(r'callsub S_Dark, (\d+)', SCRIPT)
        for told in (f'{FOES[31854]["Hp"]:,} HP', f'level {FOES[31854]["Level"]}', f'{FOES[31845]["Hp"]:,} HP',
                     f'it takes {cut}% of your HP', f'from it loses {dark}% of their HP',
                     *(f'| {who} |' for who in NINE)):
            self.assertIn(told, walk)
        places_told = [NPCS[who] for who in ('Corbin#tra', 'Comfort#tra0', 'Shelter#tra1', 'Ambition#tra4', 'Regret#tra7',
                                             'Thanatos#tr')] + spots('Oath') + spots('Grave')
        self.assertEqual([spot for spot in places_told if '{}, {}'.format(*spot) not in walk], [])
        self.assertEqual({mob['Hp'] for foe, mob in FOES.items() if 31845 <= foe <= 31853}, {FOES[31845]['Hp']})

    def test_the_nine_should_give_nothing_when_defeated(self):
        paying = {foe for foe, mob in FOES.items() if mob.get('BaseExp') or mob.get('Drops') or mob.get('MvpDrops')}
        self.assertEqual((len(FOES), paying), (15, {31840, 31841, 31842, 31843, 31844, 31854}))


if __name__ == '__main__':
    unittest.main()
