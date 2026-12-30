"""Checks the bestiary's list (deploy/bestiary/build.py), the counts it gives scarce monsters and the cards' drop rates."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'deploy'), str(ROOT / 'deploy/hunt')]
import build as hunt  # noqa: E402
from mobs import update  # noqa: E402

bestiary = hunt.bestiary
SPAWNS = (ROOT / 'npc/custom/bestiary_spawns.txt').read_text(encoding='utf-8')
SCARCE = {int(mob): int(step) for mob, step in re.findall(r'\$@BestScarce\[(\d+)\] = (\d);', SPAWNS)}
ITEMS, IDS = hunt.item_table()
MOBS = bestiary.monsters()


def bonuses(script):
    """{bonus: amounts} for a card's bonuses, each amount by its size, or below zero for what something's divided by."""
    return {re.sub(r'-?\b\d+\b', '#', call): [-int(n) if by else abs(int(n))
                                              for by, n in re.findall(r'(/?)(-?\b\d+\b)', call)]
            for call in re.findall(r'\b((?:auto)?bonus\d? .*?);', script)}


class BestiaryTests(unittest.TestCase):
    def test_update_should_add_drops_or_take_their_place_when_a_later_entry_has_some(self):
        mob = {'Id': 1, 'Hp': 5, 'Drops': [{'Item': 'A', 'Rate': 1}, {'Item': 'B', 'Rate': 20}]}

        update(mob, {'Id': 1, 'Hp': 9, 'Drops': [{'Index': 1, 'Item': 'B', 'Rate': 1}, {'Item': 'C', 'Rate': 3}]})

        self.assertEqual((mob['Hp'], [(drop['Item'], drop['Rate']) for drop in mob['Drops']]),
                         (9, [('A', 1), ('B', 1), ('C', 3)]))

    def test_scarce_should_go_by_the_best_map_when_given_a_monsters_shares(self):
        steps = [bestiary.scarce(shares) for shares in ([], [.5], [.01, .1], [.099], [.05], [.04, .01], [.025], [.024])]

        self.assertEqual(steps, [0, 0, 0, 1, 1, 2, 2, 3])

    def test_keep_should_leave_a_monsters_step_alone_when_its_maps_change(self):
        known = bestiary.known_steps('\t$@BestMaps$[1] = " a1_rift ";\n\t$@BestMaps$[2] = " gef_fild00 a1_rift001 ";\n'
                                     '\t$@BestScarce[2] = 3;\n\t$@BestMaps$[3] = " a6_desk ";\n'
                                     '\t$@BestMaps$[4] = " nif_fild01 ";\n')

        self.assertEqual(known, {1: 0, 2: 3, 3: 0})   # 4 isn't on a map of ours yet
        self.assertEqual(bestiary.keep({1: 2, 2: 0, 3: 1, 4: 2}, known, {3}), {1: 0, 2: 3, 3: 1, 4: 2})

    def test_ringleaders_should_take_the_fewest_kills_when_only_a_few_share_a_map(self):
        ringleaders = [i for i, mob in MOBS.items() if mob['AegisName'].startswith('C3_') and f'$@BestMaps$[{i}]' in SPAWNS
                       and any(map_name.startswith('a') and '_rift' in map_name
                               for map_name in re.search(rf'\$@BestMaps\$\[{i}\] = "(.*?)"', SPAWNS)[1].split())]

        self.assertEqual(len(ringleaders), 61)
        self.assertEqual({i for i in ringleaders if not any(drop['Item'].endswith('_Leader_Card')
                                                            for drop in MOBS[i].get('Drops') or [])},
                         {2658, 2766, 2875})    # the ones without a card of their own (CARDS.md)
        self.assertEqual({SCARCE.get(i) for i in ringleaders}, {3})
        self.assertEqual({MOBS[i]['Name'] for i in SCARCE if bestiary.is_boss(MOBS[i])}, set())


class CardTests(unittest.TestCase):
    def test_cards_should_drop_at_one_rate_when_from_any_ordinary_monster(self):
        for i, mob in MOBS.items():
            if mob.get('Class') in ('Boss', 'Guardian', 'Event') or mob.get('MvpExp'):
                continue
            gang = re.match(r'C[1-5]_', mob['AegisName'])
            for drop in mob.get('Drops') or []:
                if ITEMS.get(IDS.get(drop['Item']), {}).get('Type') == 'Card':
                    with self.subTest(mob['Name'], card=drop['Item'], id=i):
                        self.assertEqual(drop['Rate'], 5 if gang else 1)

    def test_ringleaders_cards_should_beat_their_kinds_when_they_share_a_bonus(self):
        leaders = {ITEMS[i]['AegisName']: ITEMS[i] for i in range(63463, 63521)}
        dropped = [drop['Item'] for mob in MOBS.values() for drop in mob.get('Drops') or [] if drop['Item'] in leaders]

        self.assertEqual((len(leaders), sorted(dropped)), (58, sorted(leaders)))
        for name, leader in leaders.items():
            base = ITEMS[IDS[name.replace('_Leader_Card', '_Card')]]
            with self.subTest(name):
                self.assertEqual(leader['Locations'], base['Locations'])
                better, usual = bonuses(leader['Script']), bonuses(base.get('Script', ''))
                self.assertEqual({bonus for bonus, amounts in usual.items() if bonus not in better
                                  or any(more < amount for more, amount in zip(better[bonus], amounts))}, set())
                self.assertNotEqual(better, usual)


if __name__ == '__main__':
    unittest.main()
