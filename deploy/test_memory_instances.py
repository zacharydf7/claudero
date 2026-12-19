"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / 'npc/custom/memory_instances.txt'


def tables():
    """The script's per-instance arrays (from setarray $@MemName$ to $@MemRewardN), each value as a string."""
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
        hook = SCRIPT.read_text(encoding='utf-8').split('script	F_MemKill')[1]
        steps = ['if (#MemCleared & (1 << .@i))', 'continue;', '#MemCleared |= 1 << .@i;', 'getitem $@MemReward[.@i]']

        self.assertEqual(sorted(steps, key=hook.index), steps)


if __name__ == '__main__':
    unittest.main()
