"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

NPC = Path(__file__).resolve().parents[1] / 'npc/custom'
ANCIENT, LOOT, CRAFTING = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                           for name in ('ancient', 'loot', 'crafting'))


class AncientTests(unittest.TestCase):
    def test_drops_should_each_have_a_chance_when_a_monster_leaves_a_unique(self):
        """Each place that rolls a drop's bonuses makes one in 20 Ancient, tells its finder and gives it its params."""
        drops = LOOT.split('callfunc "F_RollUnique"')[1:]
        self.assertEqual(len(drops), 2)
        for drop in drops:
            made, given, told = (drop.index(call) for call in
                                 ('"F_MakeAncient", ', '.@uparam, true, .@owner', '"F_AncientFound", '))
            self.assertLess(made, given)
            self.assertLess(given, told)
        self.assertEqual(LOOT.count('deletearray .@uparam;'), 2)

    def test_bonus_should_come_from_these_levels_step_when_given_the_steps(self):
        make = ANCIENT[ANCIENT.index('F_MakeAncient\t{'):]
        self.assertIn('for (.@step = 0; getgearstep(.@step + 1, "Level") && getgearstep(.@step + 1, "Level") <= getarg(1); '
                      '.@step++);', make)
        self.assertRegex(make, r'callfunc "F_AddBonuses", [^;]*, \.@step;')

    def test_essence_should_replace_the_extra_bonus_when_the_unique_is_ancient(self):
        camp = CRAFTING[CRAFTING.index('.@ancient = getancient(.@slot, ROA_ID);'):]
        self.assertRegex(camp, r'if \(\.@ancient\)\n\t\tsetancient \.@slot, ')


if __name__ == '__main__':
    unittest.main()
