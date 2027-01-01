"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from collections import Counter
from pathlib import Path

import yaml

_spec = importlib.util.spec_from_file_location('items_build', Path(__file__).resolve().parent / 'items' / 'build.py')
items = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(items)


class ItemUseTests(unittest.TestCase):
    DATA = json.loads(items.OUT.read_text(encoding='utf-8'))
    DATABASE = json.loads((items.ROOT / 'portal/src/database.json').read_text(encoding='utf-8'))['items']

    def rows(self, kind, item):
        return self.DATA[kind].get(str(item), [])

    def test_array_should_read_strings_numbers_and_a_start_index_when_given_setarray_lines(self):
        body = 'setarray .Mats$, "1,2", // a note\n\t"3,4";\nsetarray .Cost[2], 5, -6;'
        self.assertEqual(items.array(body, 'Mats$'), ['1,2', '3,4'])
        self.assertEqual(items.array(body, 'Cost'), [None, None, 5, -6])

    def test_places_should_say_every_camp_when_given_all_six_camps_and_another_map(self):
        maps = ['a1_camp', 'a2_camp', 'a3_camp', 'a4_camp', 'a5_camp', 'a6_camp', 'xm_town']
        self.assertEqual(items.places({'xm_town': 'Lutie'}, maps), 'Every camp, Lutie')

    def test_trade_should_add_a_use_for_each_item_it_takes_and_a_source_for_what_it_gives_when_called(self):
        tables = items.Tables()
        tables.trade('Hatter', 'Act 1 camp', [[919, 30], [914, 50]], 5147, zeny=20000)
        self.assertEqual(tables.uses[919], [{'how': 'Hatter', 'where': 'Act 1 camp', 'item': 5147, 'amount': 30,
                                             'cost': [[914, 50]], 'zeny': 20000}])
        self.assertEqual(tables.sources[5147], [{'how': 'Hatter', 'where': 'Act 1 camp',
                                                 'cost': [[919, 30], [914, 50]], 'zeny': 20000}])

    def test_written_file_should_list_the_hatters_hat_both_ways_when_given_the_baseball_cap(self):
        self.assertIn({'how': 'Hatter', 'where': 'Act 1 camp', 'cost': [[919, 30], [914, 50], [1025, 20]],
                       'zeny': 20000}, self.rows('sources', 5147))
        self.assertIn({'how': 'Hatter', 'where': 'Every camp', 'item': 60137, 'amount': 1, 'zeny': 20000,
                       'note': 'turns the hat into its costume'}, self.rows('uses', 5147))

    def test_hatter_should_know_everything_about_each_hat_when_given_his_lists(self):
        hatter = (items.ROOT / 'npc/custom/hatter.txt').read_text(encoding='utf-8')
        hats = len(items.array(hatter, 'Hats'))
        for name in ('Where$', 'Mats$', 'Zeny', 'Costume'):
            self.assertEqual(len(items.array(hatter, name)), hats, name)

    def test_written_file_should_list_a_crafters_gear_and_moonlit_work_when_given_ilses_mail(self):
        mail = {'how': 'Ilse', 'where': 'Moonlit Hollows F1', 'cost': [[60424, 30], [60427, 10]]}
        self.assertIn(mail, self.rows('sources', 60441))
        self.assertIn({'how': 'Ilse', 'where': 'Moonlit Hollows F1', 'item': 60441, 'amount': 30,
                       'cost': [[60427, 10]]}, self.rows('uses', 60424))
        self.assertIn({'how': 'Ilse', 'where': 'Moonlit Hollows F1', 'cost': [[60441, 1], [60437, 5]]},
                      self.rows('sources', 60444))
        self.assertIn({'how': 'Quartermaster', 'where': 'Wolfrun Hills', 'cost': [[60376, 30]]},
                      self.rows('sources', 60391))

    def test_written_file_should_list_how_many_a_recipe_makes_when_given_brood_salve(self):
        self.assertIn({'how': 'Salve-Maker', 'where': 'Rotwood Den', 'amount': 5, 'cost': [[60481, 3]]},
                      self.rows('sources', 60488))

    def test_written_file_should_list_quest_hand_ins_and_rewards_when_given_quest_items(self):
        self.assertIn({'how': 'Quest', 'where': "Camp Cook, Hunter's Rest", 'name': 'Spoiled Rations', 'amount': 10},
                      self.rows('uses', 6249))
        self.assertIn({'how': 'Quest', 'where': "Camp Elder, Hunter's Rest", 'name': 'The Road Out', 'amount': 10},
                      self.rows('sources', 60010))

    def test_written_file_should_leave_exclusive_uniques_out_of_monster_loot_when_given_a_bosss_unique(self):
        self.assertFalse(any(r['how'] == 'Monsters' for r in self.rows('sources', 61173)))
        self.assertTrue(any(r['how'] == 'Monsters' for r in self.rows('sources', 61001)))

    def test_written_file_should_list_every_band_stone_for_each_level_past_ten_when_given_the_refiner(self):
        levels = [f'refining to +{level}' for level in range(11, 21)]
        for stone in (60420, 60421, 60422, 60538, 60556, 60578, 60728, 60782, 60815, 60850):
            self.assertEqual([r['name'] for r in self.rows('uses', stone) if r['how'] == 'Refiner'], levels)
        self.assertIn({'how': 'Artisan', 'where': 'Every camp', 'name': 're-forging gear into Glassfall', 'amount': 6},
                      self.rows('uses', 60421))
        self.assertIn('refining to +10', [r['name'] for r in self.rows('uses', 60055)])
        self.assertNotIn('refining to +11', [r['name'] for r in self.rows('uses', 60055)])
        self.assertEqual([r['note'] for r in self.rows('sources', 60538) if r['how'] == 'Monsters'],
                         ['0.73% from monsters level 140 to 159; far more from mini-bosses and MVPs'])

    def test_written_file_should_leave_out_shops_a_script_fills_when_given_the_armorys_arrow(self):
        self.assertEqual([r['name'] for r in self.rows('sources', 1750) if r['how'] == 'Shop'], ['Tool Dealer'])

    def test_written_file_should_list_each_bountys_rewards_when_given_its_shards(self):
        self.assertIn({'how': 'Quest', 'where': "Bounty Board, Hunter's Rest", 'name': 'Wanted: Elites', 'amount': 2,
                       'note': 'each bounty after the first'}, self.rows('sources', 60001))
        self.assertIn({'how': 'Quest', 'where': "Bounty Board, Hunter's Rest", 'name': 'Wanted: Elites',
                       'note': 'the first bounty only'}, self.rows('sources', 60004))

    def test_written_file_should_list_the_star_keys_both_ways_when_given_the_gold_key(self):
        self.assertIn({'how': 'Star Atlas', 'where': 'Star Atlas, Market Square', 'cost': [[60023, 3]]},
                      self.rows('sources', 60024))
        self.assertIn('Treasure Chest', [r['how'] for r in self.rows('uses', 60024)])

    def test_written_file_should_list_monsters_of_its_race_when_given_a_catalyst(self):
        self.assertIn({'how': 'Monsters', 'where': 'Any map', 'note': '0.3% from any Formless monster, far more from '
                       'bosses'}, self.rows('sources', 60186))

    def test_written_file_should_name_the_trial_and_the_quivers_rank_when_given_armory_ammunition(self):
        self.assertEqual(self.rows('sources', 1752)[0]['note'], 'from Marksman rank 2 after the Ember Hunt trial')
        self.assertEqual(self.rows('sources', 12004)[0]['note'], 'from Marksman rank 2')

    def test_written_file_should_list_what_players_use_up_when_given_materials(self):
        # Blue Gemstone (twice), Empty Bottle and Pet Food
        for item, how in ((717, 'Skills'), (717, 'Arrow Crafting'), (713, 'Prepare Potion'), (537, 'Pet food')):
            self.assertIn(how, [use['how'] for use in self.rows('uses', item)])

    def test_own_materials_should_have_a_known_use_when_they_arent_only_for_selling(self):
        # Without one, the site's clean up page calls a material useless and offers to sell it (#341). When this fails for
        # a new material, have deploy/items/build.py read what takes it, or add it here if nothing does.
        keepsakes = {60414, 60472, 60561, 60568, 60569, 60570, 60571, 60572}
        lockers = (items.ROOT / 'npc/custom/lockers.txt').read_text(encoding='utf-8')
        valuables = set(items.array(lockers, '$@LockerValuable'))
        unused = {item['id'] for item in self.DATABASE if 60000 <= item['id'] < 70000 and item['type'] == 'Etc'
                  and item.get('sell') and not self.rows('uses', item['id'])}
        self.assertEqual(unused - valuables, keepsakes)

    def test_items_scripts_take_should_have_a_known_use_when_given_their_ids(self):
        loot = {item['id'] for item in self.DATABASE if item['type'] == 'Etc' and item.get('sell')}
        for script in items.loaded_scripts():
            text = re.sub(r'//[^\n]*', '', (items.ROOT / script).read_text(encoding='utf-8', errors='replace'))
            taken = re.findall(r'\b(?:F_Take|F_Have|countitem|delitem)["\s,(]+(\d{3,7})\b', text)
            for item in {int(n) for n in taken} & loot:
                self.assertTrue(self.rows('uses', item), f'{item} in {script}')

    def test_written_file_should_match_the_scripts_when_called(self):
        self.assertEqual(items.OUT.read_text(encoding='utf-8'), items.render(), 'rerun python deploy/items/build.py')


class ItemDbTests(unittest.TestCase):
    ROOT = Path(__file__).resolve().parent.parent

    def test_import_item_db_should_use_only_keys_the_server_reads_when_given_every_entry(self):
        # The server skips a key it doesn't know without a warning, so a misspelled key is silently dropped.
        loader = (self.ROOT / 'src/map/itemdb.cpp').read_text(encoding='utf-8')
        parser = loader[loader.index('uint64 ItemDatabase::parseBodyNode'):]
        parser = parser[:parser.index('void ItemDatabase::loadingFinished')]
        parents = dict(re.findall(r'const [\w:]+& (\w+) = node\["(\w+)"\]', parser), node=None)
        read = {}
        for node, key in re.findall(r'nodeExists\(\s*(\w+),\s*"(\w+)"', parser):
            read.setdefault(parents[node], set()).add(key)
        unread, parent = set(), None
        entries = (self.ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        for indent, key in re.findall(r'^( {4}| {6})(\w+):', entries, re.M):
            if len(indent) == 4:
                parent = key
                if key not in read[None]:
                    unread.add(key)
            # Jobs and Classes are read by walking their children, not by name.
            elif parent in read and parent not in ('Jobs', 'Classes') and key not in read[parent]:
                unread.add('%s.%s' % (parent, key))
        self.assertEqual(unread, set())

    def test_item_db_should_let_only_classes_with_a_speed_for_its_type_wield_a_weapon_when_players_can_get_it(self):
        # A class with no speed for a weapon type attacks with it at 3 ASPD (#246). A second class's later jobs have at
        # least its weapon types, so it stands for them.
        def body(name):
            return yaml.load((self.ROOT / 'db' / name).read_text(encoding='utf-8'), yaml.CSafeLoader)['Body']
        types = {}
        for entry in body('re/job_aspd.yml'):
            for job in entry['Jobs']:
                types.setdefault(job.replace('_', ''), set()).update(entry['BaseASPD'])
        # No weapon type is every class's.
        types.update({'BardDancer': types['Bard'] | types['Dancer'], 'KagerouOboro': types['Kagerou'], 'All': set()})
        weapons = {}
        for entry in body('re/item_db_equip.yml') + body('import/item_db.yml'):
            weapons.setdefault(entry['Id'], {}).update(entry)
        hidden = json.loads((self.ROOT / 'portal/src/obtainable.json').read_text(encoding='utf-8'))['hidden']['items']
        wrong = {}
        for item in set(weapons) - set(hidden):
            weapon = weapons[item]
            if weapon.get('Type') != 'Weapon':
                continue
            unable = {job for job, wields in weapon.get('Jobs', {'All': True}).items()
                      if wields and weapon['SubType'] not in types[job.replace('_', '')]}
            if unable:
                wrong[item] = unable
        self.assertEqual(wrong, {})

    def test_client_should_show_every_card_as_a_card_when_its_in_a_bag(self):
        # A card's own picture (num2cardillustnametable.txt) isn't an icon: the bag shows a pink box for it.
        entries = (self.ROOT / 'client-patch/SystemEN/itemInfo_C.lua').read_text(encoding='cp949')
        cards = [entry for entry in entries.split('\n\t},\n') if 'Class:^6666CC Card^000000' in entry]
        icon = '\uc774\ub984\uc5c6\ub294\uce74\ub4dc'

        self.assertGreater(len(cards), 3000)
        self.assertEqual([entry for entry in cards
                          if set(re.findall(r'dentifiedResourceName = "(.*?)"', entry)) != {icon}], [])

    def test_items_should_have_an_icon_when_players_can_get_them(self):
        # deploy/database/build.py leaves the icon out when the client doesn't have the picture its item table names.
        own = set(map(int, re.findall(r'^  - Id: (\d+)$', (self.ROOT / 'db/import/item_db.yml').read_text(
            encoding='utf-8'), re.M)))
        hidden = json.loads((self.ROOT / 'portal/src/obtainable.json').read_text(encoding='utf-8'))['hidden']['items']
        items = json.loads((self.ROOT / 'portal/src/database.json').read_text(encoding='utf-8'))['items']
        self.assertEqual([item['name'] for item in items
                          if item['id'] in own.difference(hidden) and 'icon' not in item], [])

    def test_import_item_db_should_define_each_id_once_when_given_the_import_item_db(self):
        # A second entry with the same ID replaces the first one.
        text = (self.ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        ids = re.findall(r'^  - Id: (\d+)$', text, re.M)
        self.assertEqual([item for item, count in Counter(ids).items() if count > 1], [])

    def test_import_item_db_should_give_each_aegis_name_one_id_when_given_every_item_db(self):
        # The server skips an item whose AegisName another id already has, and its drops then give that other item.
        owners, clashes = {}, set()
        for name in ('re/item_db_equip', 're/item_db_etc', 're/item_db_usable', 'import/item_db'):
            text = (self.ROOT / 'db' / (name + '.yml')).read_text(encoding='utf-8')
            for item, aegis in re.findall(r'^  - Id: (\d+)\n    AegisName: (\S+)$', text, re.M):
                if owners.setdefault(aegis.lower(), item) != item:
                    clashes.add('%s (%s, %s)' % (aegis, owners[aegis.lower()], item))
        self.assertEqual(clashes, set())


if __name__ == '__main__':
    unittest.main()
