"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import re
import sys
import tempfile
import unittest
from pathlib import Path

POWER = Path(__file__).resolve().parent / 'power'
sys.path.insert(0, str(POWER))
_spec = importlib.util.spec_from_file_location('power_build', POWER / 'build.py')
power = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(power)
MECHANIC = power.DEFAULT_MECHANIC
_spec = importlib.util.spec_from_file_location('power_areas', POWER / 'areas.py')
areas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(areas)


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

    def test_script_power_should_weigh_each_point_when_given_skill_bonus(self):
        score = self.score('bonus2 bSkillAtk,"MG_FIREBOLT",50;')

        self.assertEqual(score, (50 * power.WEIGHT2['bskillatk']['*'], {}))

    def test_script_power_should_count_mechanic_when_given_skill_bonus_with_no_weight(self):
        self.assertEqual(self.score('bonus2 bSkillUseSPrate,"MG_FIREBOLT",30;'), (MECHANIC, {}))

    def test_script_power_should_count_one_mechanic_when_given_effect_set_off_by_several_skills(self):
        script = ('autobonus3 "{}",1000,1,"SA_VOLCANO","{ callfunc \\"F_UniqueEvent\\",61139,1; }"; // Effect 2\n'
                  'autobonus3 "{}",1000,1,"SA_DELUGE","{ callfunc \\"F_UniqueEvent\\",61139,2; }"; // Effect 2')

        self.assertEqual(self.score(script), (MECHANIC, {}))

    def test_script_power_should_count_each_mechanic_when_given_separate_effects_sharing_event(self):
        script = ('autobonus3 "{}",1000,1,"AL_BLESSING","{ callfunc \\"F_UniqueEvent\\",61110,1; }";\n'
                  'autobonus3 "{}",1000,1,"AL_INCAGI","{ callfunc \\"F_UniqueEvent\\",61110,2; }";')

        self.assertEqual(self.score(script), (2 * MECHANIC, {}))

    def test_script_power_should_count_each_mechanic_when_given_autobonuses_with_different_rates(self):
        script = ('autobonus3 "{}",1000,1,"SA_VOLCANO","{ callfunc \\"F_UniqueEvent\\",61139; }";\n'
                  'autobonus3 "{}",500,1,"SA_DELUGE","{ callfunc \\"F_UniqueEvent\\",61139; }";')

        self.assertEqual(self.score(script), (2 * MECHANIC, {}))

    def test_aura_power_should_count_mechanic_only_when_given_unique_with_aura(self):
        self.assertEqual((power.aura_power(61069), power.aura_power(61001)), (MECHANIC, 0))


class OptionsTests(unittest.TestCase):
    def test_options_should_score_negated_option_as_gain_when_given_cast_time_reduction(self):
        per100, _ = power.options()

        self.assertEqual(per100[170], round(-power.WEIGHT['bvariablecastrate'] * 100))

    def test_options_should_give_flat_power_when_given_weapon_element_option(self):
        per100, flat = power.options()

        self.assertNotIn(176, per100)
        self.assertEqual(flat[176], MECHANIC)

    def test_options_should_score_skill_power_when_given_quoted_skill_name(self):
        per100, _ = power.options()

        self.assertEqual(per100[36], round(power.WEIGHT2['bskillatk']['*'] * 100))
        self.assertEqual(per100[192], round(power.WEIGHT2['bskillheal']['*'] * 100))

    def test_options_should_score_percent_of_base_time_when_given_skill_cooldown_option(self):
        per100, _ = power.options()

        self.assertEqual(per100[260], round(-power.SKILL_WEIGHT['bskillcooldown'] * 100))


class AreaPowerTests(unittest.TestCase):
    MOB = {'Level': 6, 'Hp': 1000, 'Str': 4, 'Attack': 90, 'Attack2': 500, 'AttackDelay': 1000, 'Ai': 2}

    def test_needs_should_cap_skill_boost_when_given_skill_heavy_monster(self):
        capped = areas.needs(self.MOB, 5)
        most = areas.needs(self.MOB, areas.SKILL_MOST / areas.SKILL_BOOST)

        self.assertEqual(capped, most)
        self.assertAlmostEqual(capped[1], 2000 * (1 + areas.SKILL_MOST))

    def test_needs_should_take_no_damage_when_given_plant(self):
        plant = {'Hp': 10, 'Attack': 1, 'AttackDelay': 1}

        self.assertEqual(areas.needs(plant, 0), (1, 0))

    def test_map_sides_should_match_attack_and_defense_when_given_typical_monster(self):
        # take / kill = 4, so split = 2: both sides come out at sqrt(kill * take).
        attack, defense = areas.map_sides([(100, 400, 50, 10)], lambda level: 2)

        self.assertEqual((attack, defense), (200, 200))

    def test_map_sides_should_raise_defense_over_attack_when_given_hard_hitter_for_its_hp(self):
        attack, defense = areas.map_sides([(100, 400, 50, 9), (50, 3200, 60, 1)], lambda level: 2)

        self.assertEqual((attack, defense), (200, 1600))

    def test_top_share_should_pick_strongest_tenth_when_given_many_weak_monsters(self):
        self.assertEqual(areas.top_share([(10, 50), (90, 35), (60, 25)]), 90)

    def test_top_share_should_reach_past_rare_monster_when_given_one_strong_straggler(self):
        self.assertEqual(areas.top_share([(500, 1), (40, 60), (20, 39)]), 40)

    def test_needs_should_give_kill_and_survive_damage_when_given_plain_monster(self):
        # 100 damage a second to kill in 10 s, 100 * 20 to take for 20 s.
        self.assertEqual(areas.needs(self.MOB, 0), (100, 2000))

    def test_skill_uses_should_drop_official_skills_when_given_clear_line(self):
        skills = {'NPC_FIREATTACK': {'Id': 186, 'TargetType': 'Attack', 'Type': 'Weapon'}}
        line = '{},@,attack,NPC_FIREATTACK,1,{},0,5000,yes,target,always,0,,,,,,'
        with tempfile.TemporaryDirectory() as folder:
            official, custom = Path(folder, 'official.txt'), Path(folder, 'custom.txt')
            official.write_text(line.format(1001, 2000) + '\n' + line.format(1002, 1000) + '\n', encoding='utf-8')
            custom.write_text('1001,clear,,,,,,,,,,,,,,,,,\n' + line.format(1001, 500) + '\n', encoding='utf-8')

            uses = areas.skill_uses(skills, (official, custom))

        self.assertAlmostEqual(uses[1001], 0.05)
        self.assertAlmostEqual(uses[1002], 0.1)

    def test_skill_uses_should_leave_guided_attack_out_when_given_one(self):
        skills = {'NPC_GUIDEDATTACK': {'Id': areas.GUIDED_ATTACK, 'TargetType': 'Attack', 'Type': 'Weapon'}}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, 'skills.txt')
            path.write_text(f'1001,@,attack,{areas.GUIDED_ATTACK},1,5000,0,5000,no,target,always,0,,,,,,\n',
                            encoding='utf-8')

            self.assertEqual(areas.skill_uses(skills, (path,)), {})

    def test_fit_line_should_find_weighted_line_when_given_points_on_it(self):
        a, b = areas.fit_line([(1, 5, 1), (2, 7, 3), (4, 11, 2)])

        self.assertAlmostEqual(a, 3)
        self.assertAlmostEqual(b, 2)

    def test_wrapped_should_keep_lines_within_120_columns_when_given_long_array(self):
        lines = areas.wrapped('setarray $@X[1], ', list(range(1000, 1200)))

        self.assertTrue(all(len(line.expandtabs(4)) <= 120 for line in lines))
        self.assertTrue(lines[-1].endswith('1199;'))

    def test_area_power_should_cover_every_act_map_when_given_the_spawn_lines(self):
        spawned = set()
        for path in (areas.ROOT / 'npc/custom').glob('*.txt'):
            spawned.update(m.group(1) for m in areas.SPAWN.finditer(path.read_text(encoding='utf-8', errors='replace'))
                           if areas.ACT_MAP.match(m.group(1)))
        written = areas.OUT.read_text(encoding='utf-8')

        missing = sorted(name for name in spawned if f'$@MapPower_{name} =' not in written)
        self.assertEqual(missing, [], 'rerun python deploy/power/areas.py')

    def test_area_power_should_fit_its_monsters_level_when_given_each_act_map(self):
        """A few monsters far above a map's level, once they pass TOP_SHARE of its spawns, set its power by
        themselves. Most maps have about 20 power a level; the lowest and the highest ones have more by nature. Every
        new area moves them all a little, and Hangman's Grove (a1_fild09) is the closest to the limit, at 30."""
        mobs, _, spawns = areas.monsters()
        written = areas.OUT.read_text(encoding='utf-8')
        checked = 0
        for name, lines in spawns.items():
            level = sum(mobs[mob]['Level'] * n for mob, n in lines) / sum(n for _, n in lines)
            if not areas.ACT_MAP.match(name) or not 20 <= level < 200:
                continue
            checked += 1
            with self.subTest(name, level=round(level)):
                power = int(re.search(rf'\$@MapPower_{name} = (\d+)', written)[1])
                self.assertLess(power, 31 * level)
        self.assertGreater(checked, 40)

    def test_area_power_should_reach_every_players_and_monsters_level_when_one_is_looked_up(self):
        most = int(re.search(r'#define MAX_LEVEL (\d+)', (areas.ROOT / 'src/map/map.hpp').read_text(encoding='utf-8'))[1])
        mobs, _, _ = areas.monsters()

        self.assertGreaterEqual(areas.CURVE_LEVELS, max(most, *(mob.get('Level', 1) for mob in mobs.values())))


if __name__ == '__main__':
    unittest.main()
