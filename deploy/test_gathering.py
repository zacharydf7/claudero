"""Checks the gathering hats (npc/custom/gathering.txt, #322): what they find in an hour, what it sells for, the monsters
a motherlode calls, and the guide."""
import json
import re
import unittest
from pathlib import Path

import test_zeny
from items import build as items

ROOT = Path(__file__).resolve().parent.parent
HATS = json.loads((ROOT / 'portal/src/garden.json').read_text(encoding='utf-8'))['gathering']
SCRIPT = items.bodies('gathering.txt')['Gathering']
GUIDE = (ROOT / 'portal/src/guides/gathering.md').read_text(encoding='utf-8')
KILLS = 600  # an hour


def setting(name):
    return int(re.search(rf'\$@Gather{name} = (\d+);', SCRIPT)[1])


def hour(trade):
    """[(item, what it becomes at +7 or 0, how many kills drop in an hour on a rich spot, how many deposits hold)] for
    everything the trade's hat tracks, without refining it."""
    odds = setting('SpotOdds') / 1000
    deposits = KILLS * odds / (1 - (1 - odds) ** setting('Sure'))
    lists = [items.array(SCRIPT, f'$@Gather{name}_{trade}') for name in ('Item', 'Made', 'Odds', 'Many', 'Held', 'Lode')]
    return [(item, made, KILLS * chance / 100 * many,
             deposits * (held + setting('LodeOdds') / 100 * setting('LodeMobs') * lode / 10))
            for item, made, chance, many, held, lode in zip(*lists, strict=True)]


class GatheringTests(unittest.TestCase):
    def test_hats_should_only_track_their_trades_materials_when_called(self):
        trades = items.bodies('trades.txt')['Trades']
        for hat in HATS:
            with self.subTest(hat['hat']):
                self.assertLessEqual({item for item, _, _ in hat['finds']},
                                     set(items.array(trades, f"$@TradeItem_{hat['trade']}")))

    def test_brewing_should_give_an_hours_target_with_40_percent_from_deposits_when_hunting_on_a_rich_spot(self):
        for item, _, dropped, held in hour(1):
            target = 100 if item in (11621, 11622, 11623, 11624, 656, 6217) else 900
            with self.subTest(item):
                self.assertAlmostEqual((dropped + held) / target, 1, delta=0.05)
                self.assertAlmostEqual(held / (dropped + held), 0.4, delta=0.02)

    def test_hauls_should_sell_for_less_than_half_of_what_the_first_zeny_map_pays_when_given_an_hour(self):
        zeny = test_zeny.ZenyTests()
        sells = {item: zeny.sells(row) for item, row in zeny.ITEMS.items()} | {0: 0}
        pays = zeny.pays()
        least = min(pays[name][1] * KILLS for names in test_zeny.ZENY_MAPS.values() for name in names)
        for hat in HATS:
            for item, made, dropped, held in hour(hat['trade']):
                with self.subTest(zeny.ITEMS[item]['Name']):
                    each = max(sells[item], 0.75 * sells[item] + 0.25 * sells[made])
                    self.assertLess((dropped + held) * each, least / 2)

    def test_motherlodes_should_call_ordinary_monsters_of_the_map_when_on_a_rich_spot(self):
        stars = (ROOT / 'npc/custom/stars_maps.txt').read_text(encoding='utf-8')
        called = dict(re.findall(r'\$@StarMaps\$\[\d+\] = "(\w+)";.*?\$@StarMobs\$\[\d+\] = " ([\d ]+) ";', stars, re.S))
        for spot in {spot for hat in HATS for spot in hat['spots']}:
            with self.subTest(spot):
                mobs = [test_zeny.ZenyTests.MOBS[int(mob)] for mob in called[spot].split()]
                self.assertEqual([mob['Name'] for mob in mobs if mob.get('Class') == 'Boss'], [])

    def test_guide_should_list_every_find_and_rich_spot_when_given_the_script(self):
        hat, known = HATS[0], test_zeny.ZenyTests.ITEMS
        names = json.loads((ROOT / 'portal/src/database.json').read_text(encoding='utf-8'))['mapNames']
        for item, _, made in hat['finds']:
            with self.subTest(known[item]['Name']):
                self.assertRegex(GUIDE, re.escape(known[item]['Name']) if not made
                                 else rf"\| {re.escape(known[item]['Name'])} \| {re.escape(known[made]['Name'])} \|")
        self.assertEqual(re.findall(r'^- (.+), at level ', GUIDE, re.M), [names[spot] for spot in hat['spots']])


if __name__ == '__main__':
    unittest.main()
