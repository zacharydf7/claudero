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

    def test_render_should_match_skills_json_when_called(self):
        self.assertEqual(skills.OUT.read_text(encoding='utf-8'), skills.render(),
                         'portal/src/skills.json is stale: run python deploy/skills/build.py')


if __name__ == '__main__':
    unittest.main()
