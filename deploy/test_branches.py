"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

from bestiary import build as bestiary

ROOT = Path(__file__).resolve().parent.parent
CUSTOM = ROOT / 'npc/custom'
# The Hollow King walks a whole hunting map rather than a room of his own.
OPEN_MVPS = {'a1_fild04'}


def script(name):
    return (CUSTOM / name).read_text(encoding='utf-8')


class BranchTests(unittest.TestCase):
    """What the branches (npc/custom/branches.txt, #294) call up, who drops them and where they work."""

    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'portal/src/bestiary.json').read_text(encoding='utf-8'))
        cls.monsters = {monster['id']: monster for monster in cls.data['monsters']}
        cls.mobs = bestiary.monsters()
        cls.flags = {}
        for name in bestiary.loaded_files('npc/re/scripts_main.conf', set()):
            text = (ROOT / name).read_text(encoding='utf-8', errors='replace')
            for where, flag in re.findall(r'(?m)^([\w@-]+)\tmapflag\t(\w+)', text):
                cls.flags.setdefault(flag, set()).add(where)

    def pool(self, branch):
        return [monster for monster in self.monsters.values() if monster.get('branch') == branch]

    def test_pools_should_hold_only_what_players_can_hunt_when_given_every_monster(self):
        for monster in self.pool('normal') + self.pool('mvp'):
            with self.subTest(monster['id']):
                self.assertTrue(any(re.match(r'a\d_', name) for name in monster['maps']))
                self.assertNotIn('event', monster)
                self.assertEqual(monster['branch'] == 'mvp', self.mobs[monster['id']].get('MvpExp', 0) > 0)
                self.assertNotEqual(str(self.mobs[monster['id']].get('Ai')).zfill(2), '06')
                self.assertIsNot(self.mobs[monster['id']].get('Modes', {}).get('CanAttack'), False)
        self.assertFalse([monster for monster in self.pool('normal') if monster['kind'] != 'normal'])

    def test_pools_should_leave_no_level_without_a_monster_when_given_the_branches_levels(self):
        for branch, kind in (('normal', 0), ('mvp', 2)):
            with self.subTest(branch):
                levels = [self.mobs[monster['id']].get('Level', 1) for monster in self.pool(branch)]
                band = self.data['branches'][kind]['levels']
                # F_Branch takes the first and last as the pool's lowest and highest.
                self.assertEqual(levels, sorted(levels))
                self.assertEqual([level for level in range(levels[0], levels[-1])
                                  if min(abs(level - at) for at in levels) > band], [])

    def test_branch_hooks_should_be_among_the_kill_hooks_when_given_the_kill_hook(self):
        hooks, branch = (re.findall(r'"(\w+)"', re.search(r'setarray \.%s\$, ([^;]+);' % name, script('killhook.txt'))[1])
                         for name in ('Hooks', 'Branch'))

        self.assertTrue(branch)
        self.assertEqual(branch, [hook for hook in hooks if hook in branch])
        # What opens the next act, a quest or a bounty has to be the monster that lives there, and a branch drops none.
        self.assertFalse({'F_BranchKill', 'F_ActBossKill', 'F_RebirthBossKill', 'F_BestEcho', 'F_BountyKill',
                          'F_A2BountyKill', 'F_SoulKill', 'F_CryptKill'} & set(branch))

    def test_branches_should_not_work_when_the_map_is_a_town_or_an_mvps_room(self):
        homes = {name for monster in self.pool('mvp') if monster['id'] >= 31000 for name in monster['maps']}

        self.assertEqual(sorted(self.flags['town'] - self.flags['nobranch']), [])
        self.assertEqual(homes - self.flags['nobranch'], OPEN_MVPS)

    def test_items_should_call_up_their_own_kind_when_given_the_item_database(self):
        items = (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        for kind, branch in enumerate(self.data['branches']):
            with self.subTest(branch['item']):
                entry = re.search(r'(?ms)^  - Id: %d\n.*?(?=^  - Id: |\Z)' % branch['item'], items)[0]
                self.assertIn('callfunc "F_Branch", %d;' % kind, entry)


if __name__ == '__main__':
    unittest.main()
