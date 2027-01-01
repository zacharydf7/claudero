"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import re
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('acts_build', Path(__file__).resolve().parent / 'acts' / 'build.py')
acts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(acts)


class ZoneTests(unittest.TestCase):
    # An act map's spawn line: the map, place, monster and the random extra on its respawn delay. The Memory
    # Rifts keep official Ragnarok's spawns.
    ZONE = re.compile(r'^(a\d_(?!rift)\w+),(\d+),(\d+),\d+,\d+\t(?:miniboss_)?monster\t([^\t]+)\t\d+,\d+'
                      r'(?:,\d+(?:,(\d+))?)?', re.M)

    def test_zones_should_respawn_one_by_one_when_given_act_maps(self):
        zones = [zone for act in range(1, acts.ACTS + 1) for zone in self.ZONE.findall(
            (acts.ROOT / f'npc/custom/act{act}.txt').read_text(encoding='utf-8')) if (zone[1], zone[2]) != ('0', '0')]
        self.assertGreater(len(zones), 500)
        self.assertEqual([zone for zone in zones if not int(zone[4] or 0)], [])
        # Without its second bit, the server drops the random extra from every monster that isn't a boss.
        settings = (acts.ROOT / 'conf/import/battle_conf.txt').read_text(encoding='utf-8')
        self.assertRegex(settings, r'(?m)^mob_spawn_variance: [23]$')


class ActQuestTests(unittest.TestCase):
    SCRIPTS = acts.npcs(1)

    def test_giver_should_find_every_act_quests_giver_when_given_quest_db(self):
        db = (acts.ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8')
        ids = {int(i) for i in re.findall(r'^  - Id: (\d+)$', db, re.M)}
        for act in range(1, acts.ACTS + 1):
            scripts = acts.npcs(act)
            for qid in (i for i in [*acts.main_ids(act), *acts.side_ids(act)] if i in ids - {*acts.gone()}):
                self.assertIsNotNone(acts.giver(scripts, act, qid), qid)

    def test_giver_should_name_the_npc_whose_marker_waits_for_the_quest_when_given_a_side_quest(self):
        self.assertEqual(acts.giver(self.SCRIPTS, 1, 91003), ('Caravan Hand', 'a1_fild01'))

    def test_giver_should_name_the_npc_that_starts_the_quest_when_given_a_storys_later_part(self):
        scripts = acts.npcs(2)
        self.assertEqual(acts.giver(scripts, 2, 92065), ('Bashir', 'a2_dun01'))
        self.assertEqual(acts.giver(scripts, 2, 92066), ('Scorch Mark', 'a2_dun01'))

    def test_giver_should_name_the_acts_copy_when_given_a_quest_of_a_shared_script(self):
        self.assertEqual(acts.giver(self.SCRIPTS, 1, 91005), ('Bounty Board', 'a1_camp'))
        self.assertEqual(acts.giver(acts.npcs(2), 2, 92006), ('Spring Stone', 'a2_fild04'))

    def test_fetch_items_should_read_each_item_the_hand_in_marker_checks_when_given_a_fetch_quest(self):
        self.assertEqual(acts.fetch_items(self.SCRIPTS, 91019), [[60178, 10], [60401, 15]])

    def test_fetch_items_should_find_none_when_given_a_kill_quest(self):
        self.assertEqual(acts.fetch_items(self.SCRIPTS, 91073), [])

    def test_counters_should_count_the_hand_in_markers_bits_when_given_a_collection_quest(self):
        self.assertEqual(acts.counters(self.SCRIPTS, 1, 91003), [{'var': 'A1Crates', 'count': 4, 'label': 'crates',
                                                                     'bits': True}])

    def test_counters_should_only_read_bits_when_given_a_variable_whose_bits_are_set(self):
        # 93053's marker says A3RuinBoss >= 3 and 93063's A3Buyer == 3, but A3RuinBoss has a bit for each of two bosses,
        # and A3Buyer is a step from 0 to 3.
        for quest, count, bits in ((93053, 2, True), (93063, 3, False), (93071, 10, False), (93072, 3, False),
                                   (93073, 6, False)):
            with self.subTest(quest):
                self.assertEqual([(c['count'], c['bits']) for c in acts.counters(acts.npcs(3), 3, quest)], [(count, bits)])

    def test_counters_should_list_a_counter_once_when_two_npcs_can_end_the_quest(self):
        self.assertEqual([c['var'] for c in acts.counters(acts.npcs(2), 2, 92022)], ['A2Brakk'])

    def test_counters_should_match_the_bounty_boards_marker_when_given_an_acts_bounty(self):
        script = (acts.ROOT / 'npc/custom/act1_side.txt').read_text(encoding='utf-8')
        self.assertIn('"%s >= %d"' % acts.BOUNTY, script)
        self.assertEqual(acts.counters(acts.npcs(2), 2, 92005), [{'var': 'A2Elites', 'count': 5, 'label': 'elites',
                                                                             'bits': False}])

    def test_respawns_should_list_the_acts_slow_spawns_when_given_an_acts_map_prefix(self):
        found = {(r['map'], r['mob']): r for r in acts.respawns('a1_', {'a1_fild04': 'Haunted Wood'})}
        self.assertEqual(found[('a1_fild04', 31114)], {'map': 'a1_fild04', 'place': 'Haunted Wood', 'mob': 31114,
                                                       'amount': 1, 'minutes': [30, 45]})
        self.assertEqual(found[('a1_fild04', 31113)]['minutes'], [30, 45])
        self.assertNotIn(('a1_fild04', 31110), found)
        self.assertEqual(found[('a1_rift119', 1120)]['minutes'], [15, 20])
        self.assertFalse([key for key in found if not key[0].startswith('a1_')])

    def test_giver_should_name_santa_when_given_a_christmas_quest(self):
        self.assertEqual(acts.giver(acts.script_npcs(('christmas.txt',)), None, 90504), ('Santa Claus', 'xm_town'))

    def test_album_set_should_split_regular_and_boss_cards_when_given_the_christmas_set(self):
        found = acts.album_set('Christmas')
        self.assertEqual((len(found['regular']), found['boss']), (10, [63863, 63864]))

    def test_card_ranges_should_pair_each_first_card_with_its_last_when_called(self):
        self.assertEqual(acts.card_ranges(), [[4001, 4999], [63001, 63999], [27001, 27999], [300001, 300999], [64201, 64699]])

    def test_written_file_should_match_the_scripts_when_called(self):
        self.assertEqual(acts.JSON_OUT.read_text(encoding='utf-8'), acts.render(),
                         'rerun python deploy/acts/build.py')
        self.assertEqual(acts.EVENTS_OUT.read_text(encoding='utf-8'), acts.render_events(),
                         'rerun python deploy/acts/build.py')


if __name__ == '__main__':
    unittest.main()
