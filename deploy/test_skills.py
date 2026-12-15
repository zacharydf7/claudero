"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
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
        self.assertIn([143, 1], novice)
        self.assertNotIn([143, 1], swordman_novice)

    def test_render_should_give_each_job_its_bonus_and_cap_when_given_job_stats(self):
        self.assertEqual(self.DATA['jobs']['23']['trees'][-1][0], 23)
        self.assertTrue(self.DATA['jobs']['4008']['bonus'])
        self.assertEqual(self.DATA['jobs']['4023']['statCap'], 80)
        self.assertEqual(self.DATA['jobs']['4008']['statCap'], 99)

    def test_render_should_list_each_skill_in_one_tree_only_when_a_job_relists_an_inherited_skill(self):
        # High Priest's own tree lists Priest's Slow Poison (PR_SLOWPOISON, 71) again.
        trees = dict(self.DATA['jobs']['4009']['trees'])
        self.assertIn(71, [skill for skill, _ in trees[4009]])
        self.assertNotIn(71, [skill for skill, _ in trees[8]])
        for job in self.DATA['jobs'].values():
            skill_ids = [skill for _, tree in job['trees'] for skill, _ in tree]
            self.assertEqual(len(skill_ids), len(set(skill_ids)))

    def test_render_should_match_skills_json_when_called(self):
        self.assertEqual(skills.OUT.read_text(encoding='utf-8'), skills.render(),
                         'portal/src/skills.json is stale: run python deploy/skills/build.py')


if __name__ == '__main__':
    unittest.main()
