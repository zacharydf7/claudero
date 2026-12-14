"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import re
import unittest
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent
ROOT = DEPLOY.parent
_spec = importlib.util.spec_from_file_location('renewal_build', DEPLOY / 'renewal/build.py')
renewal = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(renewal)


def ids(path):
    """The entry IDs in a database file, and the AegisNames it gives new entries."""
    text = (ROOT / path).read_text(encoding='utf-8')
    return ({int(i) for i in re.findall(r'^  - Id: (\d+)', text, re.M)},
            set(re.findall(r'^  - Id: \d+\n    AegisName: (\S+)', text, re.M)))


class RenewalTests(unittest.TestCase):
    # A typical pre-renewal monster has 100 of everything and an MVP 1000; a renewal one has its level, an MVP ten times.
    PRE = {(kind, key): {level: 100 if kind == 'normal' else 1000 for level in range(1, 200)}
           for kind in ('normal', 'mvp') for key in renewal.SCALED + ('Attack2',)}
    REN = {(kind, key): {level: level if kind == 'normal' else level * 10 for level in range(1, 200)}
           for kind in ('normal', 'mvp') for key in renewal.SCALED + ('Attack2',)}

    def convert(self, **mob):
        return renewal.convert({'Id': 1, 'AegisName': 'A', 'Name': 'A', **mob}, self.PRE, self.REN)

    def test_convert_should_write_the_ai_as_two_digits_when_given_a_one_digit_ai(self):
        self.assertEqual(self.convert(Level=50, Ai=4)['Ai'], '04')

    def test_convert_should_scale_against_typical_monsters_at_its_own_level_when_given_a_high_level_monster(self):
        mob = self.convert(Level=150, Hp=300)
        self.assertEqual((mob['Level'], mob['Hp']), (99, 200))

    def test_convert_should_cap_the_defense_stats_and_ratio_when_given_a_strong_monster(self):
        mob = self.convert(Level=150, Defense=500, Str=500, Hp=100000)
        self.assertEqual((mob['Defense'], mob['Str'], mob['Hp']), (90, 200, 500))

    def test_convert_should_scale_against_mvps_and_give_mvp_exp_when_given_an_mvp(self):
        mob = self.convert(Level=50, Hp=1000, BaseExp=1000, Modes={'Mvp': True})
        self.assertEqual((mob['Hp'], mob['BaseExp'], mob['MvpExp']), (2000, 2000, 1000))

    def test_convert_should_keep_a_stat_at_zero_when_given_a_monster_without_exp(self):
        mob = self.convert(Level=50, Hp=50, BaseExp=0, Modes={'Mvp': True})
        self.assertEqual((mob['BaseExp'], mob['JobExp'], mob['MvpExp']), (0, 0, 0))

    def test_convert_should_scale_the_server_default_when_given_a_monster_without_hp(self):
        self.assertEqual(self.convert(Level=50)['Hp'], 100 * renewal.RATIO_RANGE[0])

    def test_typical_should_skip_levels_with_few_monsters_that_give_exp_when_given_sparse_levels(self):
        mobs = [{'Level': 50, 'Hp': 100, 'BaseExp': 10}] * renewal.MIN_NEAR + [
            {'Level': 99, 'Hp': 5, 'BaseExp': 0}] * renewal.MIN_NEAR + [{'Level': 99, 'Hp': 5, 'BaseExp': 10}]
        self.assertEqual(renewal.at(renewal.typical(mobs)['normal', 'Hp'], 99), 100)

    def test_files_should_leave_out_our_own_entries_when_called(self):
        for kind in ('mob_db', 'item_db'):
            with self.subTest(kind=kind):
                theirs, their_names = ids('db/import/%s_renewal.yml' % kind)
                ours, our_names = ids('db/import/%s.yml' % kind)
                self.assertFalse(theirs & ours, 'rerun python deploy/renewal/build.py')
                self.assertFalse(their_names & our_names, 'rerun python deploy/renewal/build.py')

    def test_databases_should_load_the_files_before_our_own_when_called(self):
        for kind in ('mob_db', 'item_db'):
            with self.subTest(kind=kind):
                text = (ROOT / ('db/%s.yml' % kind)).read_text(encoding='utf-8')
                self.assertRegex(text, r'- Path: db/import/%s_renewal\.yml\n    Mode: Prerenewal\n  - Path: '
                                 r'db/import/%s\.yml' % (kind, kind))

    def test_mob_skill_db_should_hold_skills_only_for_the_renewal_monsters_when_called(self):
        text = (ROOT / 'db/import/mob_skill_db.txt').read_text(encoding='utf-8')
        block = text.split(renewal.BEGIN + '\n')[1].split(renewal.END)[0]
        monsters, _ = ids('db/import/mob_db_renewal.yml')
        self.assertTrue(block)
        self.assertLessEqual({int(line.split(',')[0]) for line in block.splitlines()}, monsters)


if __name__ == '__main__':
    unittest.main()
