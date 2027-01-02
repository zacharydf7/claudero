"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('bonuses_build',
                                               Path(__file__).resolve().parent / 'bonuses' / 'build.py')
bonuses = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bonuses)


class BonusesTests(unittest.TestCase):
    DATA = json.loads(bonuses.render())

    def test_render_should_read_legacys_tables_when_given_legacy_txt(self):
        legacy = self.DATA['legacy']
        self.assertEqual(legacy['slots'][:3], ['', 'EXP +1%', '%s +1'])
        self.assertEqual(legacy['stats'], ['STR', 'AGI', 'VIT', 'INT', 'DEX', 'LUK'])
        self.assertEqual(len(legacy['milestones']), 9)
        self.assertEqual(len(legacy['perks']), 9)
        self.assertEqual(legacy['classes'][2], {'at': 'job level 60 in its fourth class', 'xp': 2000000})

    def test_perks_should_start_at_the_levels_they_are_listed_for_when_the_game_checks_them(self):
        perks = {100 + 25 * i: text for i, text in enumerate(self.DATA['legacy']['perks'])}
        server = (ROOT / 'src/map/pc.cpp').read_text(encoding='utf-8')
        script = (ROOT / 'npc/custom/legacy.txt').read_text(encoding='utf-8')
        catch_up = (ROOT / 'npc/custom/alt_exp.txt').read_text(encoding='utf-8')
        for text, pattern, perk in (
                (server, r'LEGACY_WINGS = (\d+)', 'never used up'),
                (server, r'LEGACY_RECOVERY = (\d+)', 'healing items'),
                (server, r'LEGACY_PICKUP = (\d+)', 'your bag'),
                (script, r'#LegacyLv < (\d+) \|\| SecondWindReady', 'Second Wind'),
                (script, r'@high >= (\d+) \? 5 : 0\)', 'Movement speed'),
                (script, r'@high >= (\d+)\)\s+bonus bAddMaxWeight', 'Weight limit'),
                (script, r'@high >= (\d+) && .*\s+skill "AL_TELEPORT"', 'Teleport'),
                (script, r'\+ \(#LegacyLv >= (\d+) \? 25 : 0\)', 'Item Find'),
                (script, r'#LegacyLv >= (\d+) \? 2 : 1', 'count twice'),
                (catch_up, r'#LegacyLv >= (\d+) \? 2 : 1', 'catch-up bonus')):
            self.assertIn(perk, perks[int(re.search(pattern, text)[1])])

    def test_site_should_ask_the_games_xp_when_given_any_level(self):
        script = (ROOT / 'npc/custom/legacy.txt').read_text(encoding='utf-8')
        site = (ROOT / 'portal/src/bonuses.ts').read_text(encoding='utf-8')
        # The script engine's division and sqrt leave out the fraction.
        game = re.search(r'F_LegacyNeed\t\{.*?return (.*?);', script, re.S)[1].replace('.@lv', 'level')
        page = re.search(r'legacyNeed\(level: number\) \{\s+return (.*?);', site)[1].replace('Math.', '')
        for level in range(1, 301):
            self.assertEqual(eval(page, {'floor': int, 'sqrt': math.sqrt, 'max': max, 'level': level}),
                             eval(game.replace('/', '//'), {'sqrt': math.isqrt, 'max': max, 'level': level}), level)

    def test_render_should_read_each_class_line_when_given_mastery_txt(self):
        mastery = self.DATA['mastery']
        self.assertEqual(mastery['names'][0], 'Knight')
        self.assertEqual(mastery['bonuses'][0], 'Max HP +%d%')
        self.assertEqual(mastery['per'][16], 5)
        self.assertEqual(sorted(mastery['order']), list(range(len(mastery['names']))))

    def test_render_should_read_each_honor_when_given_honors_data_txt(self):
        self.assertEqual(self.DATA['honors'][0]['name'], "Dread's Bane")

    def test_render_should_read_the_collectors_log_when_given_collections_txt(self):
        collections = self.DATA['collections']
        self.assertEqual(collections['sets'], 38)
        self.assertGreater(collections['uniques'], 0)
        self.assertGreater(collections['setItems'], collections['sets'])

    def test_render_should_read_each_lasting_quest_reward_when_given_boons_txt(self):
        self.assertIn({'quest': 92001, 'title': 'The Silted Well', 'reward': 'Max HP +3%'}, self.DATA['boons'])
        self.assertIn({'quest': 93008, 'title': 'The Drowned Hymns', 'reward': '5 stat points'}, self.DATA['boons'])

    def test_render_should_read_each_first_class_when_given_training_txt(self):
        training = self.DATA['training']
        self.assertEqual([line['name'] for line in training],
                         ['Swordman', 'Mage', 'Archer', 'Acolyte', 'Merchant', 'Thief', 'Taekwon'])
        self.assertEqual(training[0], {'name': 'Swordman', 'stats': [7, 2, 4, 0, 3, 2], 'bonus': 'Max HP +3%'})

    def test_render_should_read_each_marksman_rank_when_given_armory_txt(self):
        self.assertEqual(self.DATA['marksman']['need'][:2], [0, 2000])
        self.assertEqual(len(self.DATA['marksman']['titles']), len(self.DATA['marksman']['need']))

    def test_render_should_read_every_set_with_its_bonuses_when_given_the_album_scripts(self):
        album = self.DATA['album']
        self.assertEqual(album['sets'][0]['name'], 'Christmas')
        greenwood = album['sets'][1]
        self.assertEqual((greenwood['name'], greenwood['full'], greenwood['complete']),
                         ('Greenwood Road', '+4% damage against Insects', '+6% damage against Insects'))
        self.assertTrue(all('full' in s for s in album['sets'][1:]), 'every area set needs its bonus')
        self.assertEqual(album['acts'][3]['bonuses'],
                         ['EXP +5%', '-5% damage from Demons', '-5% damage from the Undead'])

    def test_render_should_read_each_cards_own_bonus_when_given_album_bonuses_txt(self):
        album = self.DATA['album']
        self.assertEqual(set(album['own']), set(album['cards']))
        self.assertEqual(album['kinds'][0], {'div': 1, 'less': False, 'group': 0, 'text': 'STR', 'unit': ''})
        self.assertEqual(album["rankSpares"], [0, 1, 3, 4, 5])

    def test_written_file_should_match_the_scripts_when_called(self):
        self.assertEqual(bonuses.OUT.read_text(encoding='utf-8'), bonuses.render(),
                         'portal/src/bonuses.json is stale: run python deploy/bonuses/build.py')


if __name__ == '__main__':
    unittest.main()
