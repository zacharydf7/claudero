"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('hunt_build', Path(__file__).resolve().parent / 'hunt' / 'build.py')
hunt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hunt)


class DropRateTests(unittest.TestCase):
    SETTINGS = hunt.battle_settings()
    CARD = {'Type': 'Card'}

    def test_drop_rate_should_scale_by_the_monsters_kind_when_given_a_card(self):
        rates = [hunt.drop_rate(1, self.CARD, mob, False, self.SETTINGS)
                 for mob in ({}, {'Class': 'Boss'}, {'Modes': {'Mvp': True}})]
        expected = [self.SETTINGS['item_rate_card%s' % suffix] // 100 for suffix in ('', '_boss', '_mvp')]
        self.assertEqual(rates, expected)

    def test_drop_rate_should_scale_as_a_normal_monster_when_given_a_crowd(self):
        crowd = {'Class': 'Boss', 'Modes': {'Crowd': True}}
        self.assertEqual(hunt.drop_rate(1, self.CARD, crowd, False, self.SETTINGS),
                         self.SETTINGS['item_rate_card'] // 100)

    def test_drop_rate_should_use_the_mvp_prize_setting_when_given_an_mvp_prize(self):
        settings = dict(self.SETTINGS, item_rate_mvp=300, item_rate_equip_mvp=700)
        self.assertEqual(hunt.drop_rate(100, {'Type': 'Armor'}, {'Modes': {'Mvp': True}}, True, settings), 300)
        self.assertEqual(hunt.drop_rate(100, {'Type': 'Armor'}, {'Modes': {'Mvp': True}}, False, settings), 700)

    def test_drop_rate_should_stop_at_the_maximum_when_given_a_rate_that_scales_past_it(self):
        self.assertEqual(hunt.drop_rate(10000, self.CARD, {}, False, self.SETTINGS),
                         self.SETTINGS['item_drop_card_max'])


class CrowdTests(unittest.TestCase):
    def test_monsters_should_be_crowds_when_boss_class_and_spawned_in_numbers_or_soon(self):
        # A boss-class monster, not an MVP, that a spawn line brings back within 5 minutes, or 4 or more of it on a
        # map, drops like a normal monster (Crowd in db/import/mob_db.yml); every other one doesn't.
        mobs = hunt.bestiary.monsters()
        bosses = {i for i, mob in mobs.items() if mob.get('Class') == 'Boss' and not mob.get('MvpExp')}
        crowds, counts = set(), {}
        for path in hunt.bestiary.loaded_files('npc/scripts_custom.conf', set()):
            for line in (hunt.ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
                m = hunt.bestiary.SPAWN.match(line)
                if m and int(m[2]) in bosses:
                    counts[m[1], int(m[2])] = counts.get((m[1], int(m[2])), 0) + int(m[3])
                    if int(m[4] or 0) < 300000:
                        crowds.add(int(m[2]))
        crowds |= {mob for (_map, mob), count in counts.items() if count >= 4}
        marked = {i for i, mob in mobs.items() if (mob.get('Modes') or {}).get('Crowd')}
        self.assertEqual(sorted(marked), sorted(crowds))


class RollMapsTests(unittest.TestCase):
    REGULARS = {'half': [(10, 5), (50, 5)], 'under': [(10, 6), (50, 4)], 'all': [(20, 3)]}

    def test_roll_maps_should_keep_maps_with_enough_monsters_in_range_when_given_a_level_range(self):
        self.assertEqual(hunt.roll_maps(self.REGULARS, 1, 30), ['half', 'under', 'all'])
        self.assertEqual(hunt.roll_maps(self.REGULARS, 40, 60), ['half'])

    def test_event_maps_should_read_the_christmas_maps_when_called(self):
        self.assertIn('xm_fild01', hunt.event_maps())

    def test_hunt_json_should_send_only_shadow_set_pieces_to_elites_when_built(self):
        # loot.txt drops shadow set pieces from elites, bosses and MVPs only; unique charms (shadow gear too) drop from
        # any monster.
        items = json.loads((hunt.ROOT / 'portal/src/hunt.json').read_text(encoding='utf-8'))['items']
        elite = {item['id'] for item in items if item.get('roll', {}).get('elite')}

        self.assertEqual(elite, set(range(62047, 62059)))


if __name__ == '__main__':
    unittest.main()
