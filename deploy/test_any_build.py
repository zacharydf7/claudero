"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_forge import number

ROOT = Path(__file__).resolve().parents[1]
LOG = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')


def script(name):
    return (ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')


def entry(quest):
    return re.search(rf'^QuestInfoList\[{quest}\] = \{{(.*?)^\}}', LOG, re.M | re.S)[1]


class WindowTests(unittest.TestCase):
    """Quests that give a kill only so long, which damage over time and summons have to make as well (MAPS.md)."""

    def test_windows_should_be_ten_seconds_and_in_the_quest_log_when_a_kill_is_timed(self):
        for quest, seconds in ((94032, number('$@WillowIn', script('weeping_fields'))),
                               (94051, number('.SaintIn', script('ashen_cathedral'))),
                               (94076, number('$@KeenIn', script('pale_throne')))):
            with self.subTest(quest):
                self.assertGreaterEqual(seconds, 10)
                self.assertIn(f' {seconds} seconds', entry(quest))

    def test_reach_should_be_the_quest_logs_when_an_egg_or_a_seal_breaks_beside_somebody(self):
        egg = re.search(r'getareaunits\(BL_PC, "a3_nest", \.@x - (\d+), .*\.@near\)', script('grotto'))[1]
        seal = re.search(r'\.@sealX\[\.@k\], \.@sealY\[\.@k\]\) > (\d+);', script('rimeholt_asunder'))[1]
        self.assertIn(f'within {egg} cells of you', entry(93049))
        self.assertIn(f'within {seal} cells of it', entry(95013))


if __name__ == '__main__':
    unittest.main()
