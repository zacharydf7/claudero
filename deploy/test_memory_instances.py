"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'npc/custom/memory_instances.txt'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


relics = module('relics_build', 'deploy/relics/build.py')
clears = module('clears', 'deploy/calc/clears.py')


def tables():
    """The script's per-instance arrays (from setarray $@MemName$ to $@MemChestN), each value as a string."""
    text = SCRIPT.read_text(encoding='utf-8')
    arrays = re.findall(r'setarray \$@(Mem\w+\$?),([^;]+);', text)
    return {name: [a or b for a, b in re.findall(r'"([^"]*)"|(-?\d+)', values)]
            for name, values in arrays if not name.startswith('MemBack')}


class MemoryInstanceTests(unittest.TestCase):
    def test_tables_should_have_one_value_per_instance_when_called(self):
        lengths = {name: len(values) for name, values in tables().items()}

        self.assertEqual(set(lengths.values()), {len(tables()['MemName$'])}, lengths)

    def test_bangungot_should_pay_its_reward_when_first_cleared(self):
        table = tables()
        bangungot = table['MemName$'].index('Bangungot Hospital 2F')

        self.assertEqual((table['MemReward'][bangungot], table['MemRewardN'][bangungot]), ('6499', '7'))
        # 9223 is the nurse's reward quest: set on entry, it marked the reward as already paid.
        self.assertNotIn('9223', table['MemSet$'][bangungot].split(','))
        self.assertNotEqual(table['MemCool'][bangungot], '9223')

    def test_kill_hook_should_pay_the_reward_once_when_the_account_is_marked_cleared(self):
        clear = SCRIPT.read_text(encoding='utf-8').split('script	F_MemClear')[1]
        steps = ['if (#MemCleared & (1 << .@i))\n\t\t\tcontinue;', '#MemCleared |= 1 << .@i;',
                 'callsub S_Give, $@MemReward[.@i]']

        self.assertEqual(sorted(steps, key=clear.index), steps)

    def test_clear_should_count_once_a_run_when_it_pays_relics(self):
        clear = SCRIPT.read_text(encoding='utf-8').split('script	F_MemClear')[1]
        steps = ["if (getinstancevar('MemDone, .@run))", "setinstancevar 'MemDone, 1", 'callsub S_Give, $@MemRelic[.@i]']

        self.assertEqual(sorted(steps, key=clear.index), steps)


class RelicTests(unittest.TestCase):
    DATA = relics.render()
    IDS = {relic['id'] for relic in DATA['relics']}

    def test_relics_should_each_have_a_shard_dust_exit_when_called(self):
        self.assertGreater(min(relic['dust'] for relic in self.DATA['relics']), 0)
        self.assertIn(self.DATA['pays'][0], self.IDS)

    def test_prices_should_take_only_relics_that_drop_when_given_each_reward(self):
        for reward in [*self.DATA['rewards'], self.DATA['hat']]:
            self.assertLessEqual({item for item, _ in reward['price']}, self.IDS, reward['id'])
        self.assertGreater(min(relic['perClear'] for relic in self.DATA['relics']), 0)

    def test_portal_should_have_the_scripts_prices_when_given_relics_json(self):
        saved = json.loads((ROOT / 'portal/src/relics.json').read_text(encoding='utf-8'))

        self.assertEqual(saved, json.loads(json.dumps(self.DATA)))

    def test_revived_bangungot_should_leave_nothing_when_his_pillar_is_left_standing(self):
        script = (ROOT / 'npc/re/instances/BangungotHospital.txt').read_text(encoding='utf-8')

        self.assertIn("if ('BossFell)\n\t\tsetunitdata $@mobid[0], UMOB_DROPRATE, 0;", script)
        self.assertIn("'BossFell = 1;", script)

    def test_pillar_should_break_to_one_players_hits_when_they_come_alone(self):
        script = (ROOT / 'npc/re/instances/BangungotHospital.txt').read_text(encoding='utf-8')
        most, each = map(int, re.search(r"\.@hp = min\((\d+), (\d+) \* max\(1, getmapusers\('map_name\$\)\)\);",
                                        script).groups())

        # The slowest plain attacks in the level 99+ benchmarks, 0.94 a second, with 8 of its 30 seconds to reach it.
        self.assertLessEqual(each, 0.94 * 22)
        self.assertIn('setunitdata $@mobid[0], UMOB_FLEE, 1;', script)
        self.assertEqual(most, 250)
        self.assertRegex(script, r'UMOB_HP, \.@hp;\n\tsetunitdata \$@mobid\[0\], UMOB_MAXHP, \.@hp;')

    def test_pillar_should_run_the_kill_hooks_when_it_spawns(self):
        script = (ROOT / 'npc/re/instances/BangungotHospital.txt').read_text(encoding='utf-8')

        # Without them the map server drops its unique unrolled (mob.cpp), and nothing clears the run.
        self.assertRegex(script, r'"Pillar of Spirit",2327,1,[^\n]*\n\tsetunitdata \$@mobid\[0\], UMOB_KILLEVENT, 1;')
        self.assertEqual(tables()['MemBoss'][tables()['MemName$'].index('Bangungot Hospital 2F')], '2327')


class ClearTests(unittest.TestCase):
    def test_clears_should_list_each_kinds_seconds_when_given_a_dump(self):
        dump = ("INSERT INTO `npclog` VALUES (1,'2026-12-18',1,2,'A','map','Run cleared: V2Mines F_VenKill, 2 inside at "
                "the start, top level 120, 371 s'),(2,'2026-12-18',1,2,'A','map','Run cleared: Mem4 F_MemClear, 1 "
                "inside at the end, 870 s'),(3,'2026-12-18',1,2,'A','map','Relic trade: 1 Doll for 5 Shard Dust'),"
                "(4,'2026-12-19',1,2,'A','map','Run cleared: Mem4 F_MemClear, 1 inside at the end, 600 s');")

        self.assertEqual(clears.clears(dump), {'Mem4': [870, 600], 'V2Mines': [371]})


if __name__ == '__main__':
    unittest.main()
