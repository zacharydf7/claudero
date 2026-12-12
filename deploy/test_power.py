"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import sys
import unittest
from pathlib import Path

POWER = Path(__file__).resolve().parent / 'power'
sys.path.insert(0, str(POWER))
_spec = importlib.util.spec_from_file_location('power_build', POWER / 'build.py')
power = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(power)
MECHANIC = power.DEFAULT_MECHANIC


class ScriptPowerTests(unittest.TestCase):
    def score(self, script):
        unknown = {}
        return power.script_power(script, unknown), unknown

    def test_script_power_should_weigh_each_point_when_given_plain_bonus(self):
        self.assertEqual(self.score('bonus bStr,5;'), (5 * power.WEIGHT['bstr'], {}))

    def test_script_power_should_weigh_one_point_when_given_flag_bonus(self):
        self.assertEqual(self.score('bonus bNoCastCancel;'), (power.WEIGHT['bnocastcancel'], {}))

    def test_script_power_should_use_target_weight_or_fallback_when_given_bonus2(self):
        listed = self.score('bonus2 bAddRace,RC_All,10;')[0]
        fallback = self.score('bonus2 bAddRace,RC_Brute,10;')[0]

        self.assertEqual(listed, 10 * power.WEIGHT2['baddrace']['RC_All'])
        self.assertEqual(fallback, 10 * power.WEIGHT2['baddrace']['*'])

    def test_script_power_should_ignore_case_when_given_bonus_name_variants(self):
        self.assertEqual(self.score('bonus bMaxHPrate,10;'), self.score('bonus bMaxHPRate,10;'))

    def test_script_power_should_count_mechanic_when_given_bonus_under_unbraced_if(self):
        score = self.score('if (BaseLevel > 50) bonus bStr,3; bonus bAgi,2;')[0]

        self.assertEqual(score, MECHANIC + 2 * power.WEIGHT['bagi'])

    def test_script_power_should_count_mechanic_when_given_bonuses_in_if_and_else_blocks(self):
        script = 'if (getrefine() > 8) { bonus bStr,1; bonus bAgi,1; } else { bonus bVit,1; } bonus bDex,1;'

        score = self.score(script)[0]

        self.assertEqual(score, 3 * MECHANIC + power.WEIGHT['bdex'])

    def test_script_power_should_count_mechanic_when_given_nested_if_inside_block(self):
        score = self.score('if (a) { if (b) bonus bStr,1; bonus bAgi,1; } bonus bInt,2;')[0]

        self.assertEqual(score, 2 * MECHANIC + 2 * power.WEIGHT['bint'])

    def test_script_power_should_count_one_mechanic_when_given_autobonus_with_quoted_script(self):
        self.assertEqual(self.score('autobonus "{ bonus bStr,5; }",10,1000;'), (MECHANIC, {}))

    def test_script_power_should_report_bonus_when_given_type_with_no_weight(self):
        self.assertEqual(self.score('bonus bNoSuchBonus,3;'), (0, {'bNoSuchBonus': 1}))


class OptionsTests(unittest.TestCase):
    def test_options_should_score_negated_option_as_gain_when_given_cast_time_reduction(self):
        per100, _ = power.options()

        self.assertEqual(per100[170], round(-power.WEIGHT['bvariablecastrate'] * 100))

    def test_options_should_give_flat_power_when_given_weapon_element_option(self):
        per100, flat = power.options()

        self.assertNotIn(176, per100)
        self.assertEqual(flat[176], MECHANIC)


if __name__ == '__main__':
    unittest.main()
