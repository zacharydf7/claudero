"""Checks the troves (npc/custom/troves.txt, #335): what they hold against an hour's hunting, their looks and lights,
and the site's guide."""
import importlib.util
import json
import re
import unittest
from pathlib import Path

import test_zeny

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('trove_lights', ROOT / 'deploy/troves/lights.py')
lights = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lights)

SCRIPT = (ROOT / 'npc/custom/troves.txt').read_text(encoding='utf-8')
GUIDE = (ROOT / 'portal/src/guides/troves.md').read_text(encoding='utf-8')
ITEMS = test_zeny.ZenyTests.ITEMS
KILLS = 850  # an hour's, about the middle of what pace.ts expects in each band


def table(name):
    """A setarray of the script, as numbers where they are numbers."""
    values = re.search(r'setarray \$@%s\$?(?:\[1\])?, ([^;]+);' % name, SCRIPT)[1]
    return [json.loads(v) if v[0] in '"0123456789' and not v.startswith('0x') else v
            for v in re.findall(r'"[^"]*"|[^\s,]+', values)]


def setting(name):
    return int(re.search(r'\$@%s = (\d+);' % name, SCRIPT)[1])


def ten_minutes(level):
    """What F_TroveZeny gives."""
    levels, zeny = table('TroveLevel'), table('TroveZeny')
    i = max(n for n, low in enumerate(levels) if low <= level)
    if i == len(levels) - 1:
        return zeny[i]
    return zeny[i] + (zeny[i + 1] - zeny[i]) * (level - levels[i]) // (levels[i + 1] - levels[i])


class TroveTests(unittest.TestCase):
    KINDS = table('TroveKind')

    def test_pots_should_hold_about_ten_minutes_of_the_zeny_map_when_given_each_bands_level(self):
        pays = test_zeny.ZenyTests().pays()
        for low, maps in test_zeny.ZENY_MAPS.items():
            level, zeny = pays[maps[0]]
            with self.subTest(maps[0]):
                self.assertTrue(0.7 < ten_minutes(level) / (zeny * KILLS / 6) < 1.35)

    def test_zeny_from_troves_should_be_about_a_tenth_of_the_zeny_maps_when_given_an_hour(self):
        an_hour = dict(zip(self.KINDS, (3600 * odds / 1080000 for odds in table('TroveOdds'))))
        self.assertAlmostEqual(sum(an_hour.values()), 1, delta=0.1)
        pots = an_hour['Coin Pot'] + an_hour["King's Hoard"] * (
            setting('TroveHoardPots') + setting('TroveRush') / setting('TroveBursts'))
        self.assertTrue(0.08 < pots / 6 < 0.13)

    def test_guide_should_give_the_scripts_chances_when_given_each_kind(self):
        rows = re.findall(r'^\| ([^|]+) \| (\w+) \| (\d+) hours', GUIDE, re.M)
        colors = {effect: color.capitalize() for color, (effect, _, _) in lights.LIGHTS.items()}
        self.assertEqual(rows, [(kind, colors[light], str(1080000 // odds // 3600)) for kind, light, odds
                                in zip(self.KINDS, table('TroveLight'), table('TroveOdds'))])

    def test_guide_should_give_every_taps_shards_when_given_the_script(self):
        taps = list(zip(table('TroveShard'), table('TroveShards'), table('TroveHolds')))
        text = ' '.join(GUIDE.split())
        for item, many, holds in taps[1:]:
            self.assertIn('%d %ss (%d%%)' % (many, ITEMS[item]['Name'], holds), text)
        self.assertIn('gives %d %ss' % (taps[0][1], ITEMS[taps[0][0]]['Name']), text)
        self.assertEqual(taps[0][2], 100)

    def test_site_should_name_the_kinds_in_the_scripts_order_when_it_counts_them(self):
        site = (ROOT / 'portal/src/troves.ts').read_text(encoding='utf-8')
        self.assertEqual(re.findall(r'"([^"]+)"', re.search(r'KINDS = \[([^]]+)]', site)[1]), self.KINDS)

    def test_parcels_should_hold_cash_shop_goods_when_opened(self):
        self.assertEqual([ITEMS[i]['Name'] for i in dict.fromkeys(table('TroveParcel'))],
                         ['Battle Manual', 'JOB Battle Manual', 'Bubble Gum'])
        self.assertEqual([ITEMS[i]['AegisName'][3:] for i in table('TroveFood')], ['_Dish10_'] * 6)

    def test_troves_should_have_their_looks_and_lights_when_called(self):
        looks = [json.loads(p.read_text(encoding='utf-8')) for p in (ROOT / 'deploy/sprites').glob('trove_*.json')]
        self.assertEqual(sorted(look['id'] for look in looks), table('TroveLook'))
        self.assertEqual({effect for effect, _, _ in lights.LIGHTS.values()}, set(table('TroveLight')))
        for _, file, _ in lights.LIGHTS.values():
            self.assertTrue((ROOT / 'client-patch/data/texture/effect' / file).is_file(), file)

    def test_lights_should_be_no_items_effect_when_our_files_take_their_place(self):
        effects = {effect for effect, _, _ in lights.LIGHTS.values()}
        for path in [*(ROOT / 'db/re').glob('item_db*.yml'), *(ROOT / 'db/import').glob('item_db*.yml')]:
            used = set(re.findall(r'\bHAT_EF_\w+', path.read_text(encoding='utf-8')))
            self.assertEqual({effect for effect in used if effect.upper() in effects}, set(), path.name)

    def test_boss_class_crowds_should_count_as_normal_monsters_when_a_boss_keeps_troves_away(self):
        tools = (ROOT / 'npc/custom/area_tools.txt').read_text(encoding='utf-8')
        near = tools.split('\tF_BossNear\t')[1].split('\n}')[0]
        self.assertIn('& (MD_STATUSIMMUNE | MD_CROWD)) == MD_STATUSIMMUNE', near)
        self.assertIn('callfunc("F_BossNear")', SCRIPT)

    def test_kills_should_roll_for_a_trove_when_a_map_isnt_an_events(self):
        hooks = (ROOT / 'npc/custom/killhook.txt').read_text(encoding='utf-8')
        self.assertIn('"F_TroveKill"', re.search(r'setarray \.Hooks\$, ([^;]+);', hooks)[1])
        self.assertIn('callfunc("F_XmasMap", .@map$)', SCRIPT)


if __name__ == '__main__':
    unittest.main()
