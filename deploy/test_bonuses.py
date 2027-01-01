"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import unittest
from pathlib import Path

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
        self.assertEqual(len(legacy['milestones']), 10)
        self.assertEqual(legacy['classes'][2], {'at': 'job level 60 in its fourth class', 'xp': 1000000})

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
        self.assertEqual(collections['sets'], 26)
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
