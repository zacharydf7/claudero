"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import re
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('skill_affixes_build',
                                               Path(__file__).resolve().parent / 'skill_affixes' / 'build.py')
skill_affixes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(skill_affixes)


class SkillAffixTests(unittest.TestCase):
    DB = skill_affixes.skill_db()

    def test_kinds_should_roll_only_what_the_skill_does_when_given_skill_db(self):
        # Cart Boost is a buff with no cooldown; Crazy Weed attacks and has a 5 s cooldown; Highness Heal heals.
        self.assertEqual(set(skill_affixes.kinds('GN_CARTBOOST', self.DB['GN_CARTBOOST'])), {'cast', 'delay', 'sp'})
        crazy_weed = skill_affixes.kinds('GN_CRAZYWEED', self.DB['GN_CRAZYWEED'])
        self.assertEqual(crazy_weed['cooldown'], 5000)
        self.assertIn('damage', crazy_weed)
        heal = skill_affixes.kinds('AB_HIGHNESSHEAL', self.DB['AB_HIGHNESSHEAL'])
        self.assertIn('healing', heal)
        self.assertNotIn('damage', heal)

    def test_at_top_should_read_the_last_level_when_given_a_per_level_field(self):
        entry = '\n    Cooldown:\n      - Level: 1\n        Time: 3000\n      - Level: 5\n        Time: 1000\n'
        self.assertEqual(skill_affixes.at_top(entry, 'Cooldown'), 1000)
        self.assertEqual(skill_affixes.at_top('\n    Cooldown: 700\n', 'Cooldown'), 700)
        self.assertEqual(skill_affixes.at_top('\n    Name: X\n', 'Cooldown'), 0)

    def test_kinds_should_leave_out_healing_when_given_heal_the_engine_gives_no_bonus(self):
        self.assertNotIn('healing', skill_affixes.kinds('AB_CHEAL', self.DB['AB_CHEAL']))
        self.assertNotIn('healing', skill_affixes.kinds('SU_TUNABELLY', self.DB['SU_TUNABELLY']))

    def test_kinds_should_roll_damage_when_given_skill_that_hits_through_helper_skill(self):
        self.assertIn('damage', skill_affixes.kinds('WM_SEVERE_RAINSTORM', self.DB['WM_SEVERE_RAINSTORM']))

    def test_element_should_follow_the_attack_when_given_skill_db(self):
        names = {skill: skill_affixes.element(skill, self.DB) for skill in
                 ('WL_CRIMSONROCK', 'WL_CHAINLIGHTNING', 'WL_COMET', 'RK_SONICWAVE', 'AB_HIGHNESSHEAL', 'GN_CARTBOOST')}
        # Chain Lightning's helper skill has its element; Comet names none, so it's Neutral; Sonic Wave takes the
        # weapon's, and Cart Boost neither attacks nor heals.
        self.assertEqual(names, {'WL_CRIMSONROCK': 3, 'WL_CHAINLIGHTNING': 4, 'WL_COMET': 0, 'RK_SONICWAVE': None,
                                 'AB_HIGHNESSHEAL': 6, 'GN_CARTBOOST': None})

    def test_name_table_should_add_class_line_when_given_skills_sharing_a_name(self):
        table = skill_affixes.NAME_TABLE.read_text(encoding='utf-8')

        self.assertIn('"Cross Slash (Kagerou and Oboro) damage +%d%%"', table)
        self.assertIn('"Cross Slash (Shadow Cross) damage +%d%%"', table)

    def test_generated_files_should_agree_with_ids_txt_when_called(self):
        held = [line.split() for line in skill_affixes.IDS.read_text(encoding='utf-8').splitlines()
                if line and not line.startswith('#')]
        ids = [int(option) for option, _, _ in held]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreater(min(ids), skill_affixes.OFFICIAL_LAST)
        options = dict(re.findall(r'- Id: (\d+)\n    Option: (VAR_(?:SKILL|TRAIT|WAYMAP)_\w+)',
                                  skill_affixes.OPTION_DB.read_text(encoding='utf-8')))
        enum = dict(re.findall(r'(VAR_(?:SKILL|TRAIT|WAYMAP)_\w+) = \{ (\d+), 0 \}',
                               skill_affixes.ENUM.read_text(encoding='utf-8')))
        names = set(re.findall(r'EnumVAR\.(VAR_(?:SKILL|TRAIT|WAYMAP)_\w+)\[1\]',
                               skill_affixes.NAME_TABLE.read_text(encoding='utf-8')))
        ledger = {str(option): 'VAR_%s_%s' % (skill, kind.upper()) if skill in ('TRAIT', 'WAYMAP') else
                  'VAR_SKILL_%s_%s' % (kind.upper(), skill) for option, skill, kind in held}
        for option, name in options.items():
            self.assertEqual(ledger[option], name)
            self.assertEqual(enum[name], option)
            self.assertIn(name, names)
        # The Limbo, Oblivion and Ragnarok Waystones' maps aren't rolled (waystones.txt).
        rolled = {option for option, name in options.items() if not name.startswith('VAR_WAYMAP_')}
        # Every rolled option appears in an S_ClassSkill call, so it rolls only for its class line, or in the S_Trait
        # call, so it rolls only for fourth classes.
        bonuses = skill_affixes.BONUSES.read_text(encoding='utf-8')
        calls = {n for found in re.findall(r'callsub S_ClassSkill, \w+, ([\d, ]+);', bonuses)
                 for n in found.split(', ') if n != '0'}
        traits = set(re.search(r'callsub S_Trait, "([\d ]+)";', bonuses)[1].split())
        self.assertEqual(calls | traits, rolled)
        self.assertEqual(traits, {option for option, name in options.items() if name.startswith('VAR_TRAIT_')})

    def test_enum_should_keep_every_official_id_when_called(self):
        enum = re.findall(r'\n\t(\w+) = \{ (\d+), (-?\d+) \},', skill_affixes.ENUM.read_text(encoding='utf-8'))
        official = [int(number) for name, number, _ in enum if not name.startswith(('VAR_SKILL_', 'VAR_TRAIT_', 'VAR_WAYMAP_'))]
        self.assertEqual(official, list(range(1, skill_affixes.OFFICIAL_LAST)))
        last = re.search(r'EnumVAR_LAST = \{ (\d+), 0 \}', skill_affixes.ENUM.read_text(encoding='utf-8'))
        self.assertEqual(int(last[1]), max(int(number) for _, number, _ in enum) + 1)


if __name__ == '__main__':
    unittest.main()
