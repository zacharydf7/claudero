"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'album'))
import bonuses  # noqa: E402

SKILLS = {s['Name']: s for s in bonuses.load('db/pre-re/skill_db.yml')}


def parse(script, rank=1):
    return bonuses.parse(script, SKILLS, rank)


class ParseTests(unittest.TestCase):
    def test_parse_should_round_a_tenth_up_when_given_small_bonus(self):
        self.assertEqual(parse('bonus bStr,2; bonus bMaxHP,300;'), {('bStr', None): 1, ('bMaxHP', None): 30})

    def test_parse_should_drop_drawbacks_when_given_negative_bonus(self):
        self.assertEqual(parse('bonus bMaxHPrate,-10; bonus bAtkRate,5;'), {('bAtkRate', None): 1})

    def test_parse_should_keep_reductions_when_given_bonus_better_negative(self):
        self.assertEqual(parse('bonus bCastrate,-25;'), {('bCastrate', None): -3})

    def test_parse_should_keep_best_branch_when_given_if_and_else(self):
        script = ('if (getrefine() >= 9) { bonus2 bSubEle,Ele_Neutral,20; bonus bFlee,25; }'
                  ' else { bonus2 bSubEle,Ele_Neutral,15; bonus bFlee,20; }')

        self.assertEqual(parse(script), {('bSubEle', 'Ele_Neutral'): 2, ('bFlee', None): 3})

    def test_parse_should_count_refine_as_zero_when_given_refine_scaled_bonus(self):
        self.assertEqual(parse('bonus bStr,5+getrefine();'), {('bStr', None): 1})

    def test_parse_should_count_job_level_as_fifty_when_given_job_level_scaled_bonus(self):
        self.assertEqual(parse('bonus bBaseAtk,JobLevel/5;'), {('bBaseAtk', None): 1})

    def test_parse_should_stop_the_build_when_given_unreadable_value(self):
        with self.assertRaises(SystemExit):
            parse('bonus bStr,.@x;')

    def test_parse_should_give_element_magic_when_given_elemental_autospell(self):
        self.assertEqual(parse('bonus3 bAutoSpell,"MG_FIREBOLT",5,80;'), {('bMagicAtkEle', 'Ele_Fire'): 1})

    def test_parse_should_give_smallest_step_when_given_autobonus(self):
        script = 'bonus bAgi,4; autobonus "{ bonus bAspdRate,25; }",50,5000,BF_WEAPON,"{ specialeffect2 EF_HIT1; }";'

        self.assertEqual(parse(script), {('bAgi', None): 1, ('bAspdRate', None): 1})

    def test_parse_should_skip_status_on_self_when_given_addeff_with_atf_self(self):
        self.assertEqual(parse('bonus bStr,1; bonus3 bAddEff,Eff_Stun,500,ATF_SELF;'), {('bStr', None): 1})

    def test_parse_should_give_item_find_when_given_drop_bonus(self):
        self.assertEqual(parse('bonus2 bAddMonsterDropItem,60016,300;'), {('ItemFind', None): 1})

    def test_parse_should_give_two_and_three_tenths_when_given_ranks_two_and_three(self):
        self.assertEqual([parse('bonus bMaxHP,300;', rank) for rank in (2, 3)],
                         [{('bMaxHP', None): 60}, {('bMaxHP', None): 90}])

    def test_parse_should_add_a_step_but_stop_at_socket_value_when_given_small_bonus_at_higher_ranks(self):
        self.assertEqual([parse('bonus bStr,2;', rank) for rank in (1, 2, 3)],
                         [{('bStr', None): 1}, {('bStr', None): 2}, {('bStr', None): 2}])

    def test_parse_should_multiply_close_match_by_rank_when_given_flag_at_rank_three(self):
        self.assertEqual(parse('bonus bNoKnockback;', 3), {('bDef', None): 3})


if __name__ == '__main__':
    unittest.main()
