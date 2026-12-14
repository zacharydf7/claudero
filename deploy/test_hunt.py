"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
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

    def test_drop_rate_should_use_the_mvp_prize_setting_when_given_an_mvp_prize(self):
        settings = dict(self.SETTINGS, item_rate_mvp=300, item_rate_equip_mvp=700)
        self.assertEqual(hunt.drop_rate(100, {'Type': 'Armor'}, {'Modes': {'Mvp': True}}, True, settings), 300)
        self.assertEqual(hunt.drop_rate(100, {'Type': 'Armor'}, {'Modes': {'Mvp': True}}, False, settings), 700)

    def test_drop_rate_should_stop_at_the_maximum_when_given_a_rate_that_scales_past_it(self):
        self.assertEqual(hunt.drop_rate(10000, self.CARD, {}, False, self.SETTINGS),
                         self.SETTINGS['item_drop_card_max'])


class RollMapsTests(unittest.TestCase):
    REGULARS = {'half': [(10, 5), (50, 5)], 'under': [(10, 6), (50, 4)], 'all': [(20, 3)]}

    def test_roll_maps_should_keep_maps_with_enough_monsters_in_range_when_given_a_level_range(self):
        self.assertEqual(hunt.roll_maps(self.REGULARS, 1, 30), ['half', 'under', 'all'])
        self.assertEqual(hunt.roll_maps(self.REGULARS, 40, 60), ['half'])

    def test_event_maps_should_read_the_christmas_maps_when_called(self):
        self.assertIn('xm_fild01', hunt.event_maps())


if __name__ == '__main__':
    unittest.main()
