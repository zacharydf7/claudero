"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import subprocess
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('skills_build', Path(__file__).resolve().parent / 'skills' / 'build.py')
skills = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(skills)


class SkillsTests(unittest.TestCase):
    DATA = json.loads(skills.render())

    def test_class_ids_should_count_on_from_the_last_given_value_when_given_enum_e_job(self):
        ids = skills.class_ids('enum e_job {\n\tJOB_NOVICE,\n\tJOB_SWORDMAN,\n\tJOB_NOVICE_HIGH = 4001,\n'
                               '\tJOB_SWORDMAN_HIGH,\n};')
        self.assertEqual(ids, {'NOVICE': 0, 'SWORDMAN': 1, 'NOVICE_HIGH': 4001, 'SWORDMAN_HIGH': 4002})

    def test_render_should_leave_out_excluded_skills_when_given_an_inherited_tree(self):
        # Novice's Trick Dead (NV_TRICKDEAD, 143) is only for Novices.
        novice = dict(self.DATA['jobs']['0']['trees'])[0]
        swordman_novice = dict(self.DATA['jobs']['1']['trees'])[0]
        self.assertIn(143, [skill for skill, *_ in novice])
        self.assertNotIn(143, [skill for skill, *_ in swordman_novice])

    def test_render_should_give_each_job_its_bonus_and_cap_when_given_job_stats(self):
        self.assertEqual(self.DATA['jobs']['23']['trees'][-1][0], 23)
        self.assertTrue(self.DATA['jobs']['4008']['bonus'])
        self.assertEqual(self.DATA['jobs']['4023']['statCap'], 80)
        self.assertEqual(self.DATA['jobs']['4008']['statCap'], 99)

    def test_render_should_list_each_skill_in_one_tree_only_when_a_job_relists_an_inherited_skill(self):
        # High Priest's own tree lists Priest's Slow Poison (PR_SLOWPOISON, 71) again.
        trees = dict(self.DATA['jobs']['4009']['trees'])
        self.assertIn(71, [skill for skill, *_ in trees[4009]])
        self.assertNotIn(71, [skill for skill, *_ in trees[8]])
        for job in self.DATA['jobs'].values():
            skill_ids = [skill for _, tree in job['trees'] for skill, *_ in tree]
            self.assertEqual(len(skill_ids), len(set(skill_ids)))

    def test_render_should_give_each_skill_what_learning_it_needs_when_given_requirements(self):
        # Lord Knight inherits Knight's Pierce (KN_PIERCE, 56), which needs Spear Mastery (KN_SPEARMASTERY, 55) at 1,
        # and its own Berserk (LK_BERSERK, 359) needs job level 50.
        trees = {tree: {skill[0]: skill for skill in skills} for tree, skills in self.DATA['jobs']['4008']['trees']}
        self.assertEqual(trees[7][56], [56, 10, [[55, 1]], 0])
        self.assertEqual(trees[4008][359], [359, 1, [], 50])

    def test_render_should_leave_quest_skills_out_of_spent_points_when_given_skill_flags(self):
        # First Aid (NV_FIRSTAID, 142) is a quest skill; Bash (SM_BASH, 5) isn't.
        self.assertIn(142, self.DATA['unspent'])
        self.assertNotIn(5, self.DATA['unspent'])

    def test_render_should_list_the_skills_no_point_teaches_when_given_skill_flags(self):
        # Call Baby (WE_CALLBABY, 410) is a wedding skill, One-Hand Quicken (KN_ONEHAND, 495) a spirit skill and First
        # Aid (142) a quest skill; Bash (5) is learned with points.
        self.assertTrue({410, 495, 142} <= set(self.DATA['unlearnable']))
        self.assertNotIn(5, self.DATA['unlearnable'])

    def test_render_should_give_the_job_masters_reset_price_when_given_jobmaster_txt(self):
        self.assertEqual(self.DATA['resetCost'], 500)

    def test_render_should_give_each_job_its_max_job_level_when_given_job_exp(self):
        self.assertEqual([self.DATA['jobs'][job]['maxJobLevel'] for job in ('0', '1', '7', '23')], [10, 50, 50, 99])

    def test_render_should_give_each_job_its_exp_tables_when_given_job_exp(self):
        tables, novice, swordman = self.DATA['expTables'], self.DATA['jobs']['0'], self.DATA['jobs']['1']
        # A novice's base level 1 takes 548 EXP and job level 1 takes 10; a first class's job level 1 takes 60.
        self.assertEqual(tables[novice['baseExp']][:3], [548, 894, 1486])
        self.assertEqual(tables[novice['jobExp']][:2], [10, 18])
        self.assertEqual(tables[swordman['jobExp']][0], 60)
        self.assertEqual(novice['baseExp'], swordman['baseExp'])
        self.assertEqual(len(tables), len({tuple(table) for table in tables}))

    def test_render_should_give_fourth_classes_the_servers_exp_when_given_job_stats(self):
        # From level 200, 1.1 billion and 6% more for each level (#237). Dragon Knight (4252) up to Spirit Handler.
        for job in ('4252', '4306', '4308'):
            exp = self.DATA['expTables'][self.DATA['jobs'][job]['baseExp']]
            self.assertEqual(exp[199:274], [round(1100 * 1.06 ** n) * 10 ** 6 for n in range(75)], job)
            self.assertLess(exp[198], exp[199])

    def test_import_databases_should_be_tracked_when_they_have_entries(self):
        # .gitignore leaves db/import out but for the files it names, so a new one would never reach the server.
        db = Path(__file__).resolve().parents[1] / 'db/import'
        tracked = subprocess.run(['git', 'ls-files', '.'], cwd=db, capture_output=True, text=True, check=True).stdout
        untracked = [path.name for path in db.glob('*.yml') if path.name not in tracked.split()]
        self.assertEqual([name for name in untracked if re.search(r'^Body:', (db / name).read_text('utf-8'), re.M)], [])

    def test_gym_passes_should_add_the_same_weight_everywhere_when_given_each_text_that_names_it(self):
        def read(path, encoding='utf-8'):
            return (Path(__file__).resolve().parents[1] / path).read_bytes().decode(encoding).replace('\r\n', '\n')
        script = read('npc/custom/marks.txt').split('F_GymPass\t{')[1].split('\n}\n')[0]
        most = re.search(r'gympassmemory >= (\d+)', script)[1]
        weight = re.search(r'gympassmemory \* (\d+)', script)[1]

        # Weights in the engine are in tenths.
        self.assertIn('sd->max_weight += %s0 * std::max<int32>(skill, static_cast<int32>(pc_readreg2(sd, "gympassmemory")))'
                      % weight, read('src/map/status.cpp'))
        skill = read('client-patch/data/luafiles514/lua files/skillinfoz/skilldescript.lub', 'cp949')
        skill = skill.split('[SKID.ALL_INCCARRY]')[1].split('\n\t}')[0]
        self.assertEqual(re.findall(r'Maximum Weight \+(\d+)', skill), [str(int(weight) * n) for n in range(1, 11)])
        self.assertIn('(+%s), up to Lv %s.' % (weight, most), skill)
        item = read('client-patch/SystemEN/itemInfo_C.lua', 'cp949').split('\n\t[7776] = ')[1].split('\n\t}')[0]
        self.assertEqual(item.count('up to level %s. Each level past 10 takes two passes.' % most), 2)
        self.assertEqual(item.count('weight limit by ^0000FF%s^000000' % weight), 2)
        guide = ' '.join(read('portal/src/guides/marks.md').split())
        self.assertIn('(+%s weight limit), up to level %s. Each level past 10 takes two passes.' % (weight, most), guide)

    def test_gym_passes_should_keep_the_skill_at_its_own_most_when_past_level_10(self):
        for path in ('npc/custom/marks.txt', 'npc/other/gympass.txt'):
            script = (Path(__file__).resolve().parents[1] / path).read_text(encoding='utf-8')
            given = re.findall(r'skill "ALL_INCCARRY", ?(.+?), ?SKILL_PERM_GRANT;', script)
            self.assertIn('min(10, gympassmemory)', given)
            self.assertNotIn('gympassmemory', given)

    def test_render_should_match_skills_json_when_called(self):
        self.assertEqual(skills.OUT.read_text(encoding='utf-8'), skills.render(),
                         'portal/src/skills.json is stale: run python deploy/skills/build.py')


if __name__ == '__main__':
    unittest.main()
