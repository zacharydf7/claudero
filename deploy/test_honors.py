"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_build = importlib.util.spec_from_file_location('honors_build', ROOT / 'deploy/honors/build.py')
build = importlib.util.module_from_spec(_build)
_build.loader.exec_module(build)
BUDGET, FEATS, HONORS, MAX_SLOTS, SLOTS = (build.spec.BUDGET, build.spec.FEATS, build.spec.HONORS,
                                           build.spec.MAX_SLOTS, build.spec.SLOTS)
_power = importlib.util.spec_from_file_location('power_build', ROOT / 'deploy/power/build.py')
power = importlib.util.module_from_spec(_power)
_power.loader.exec_module(power)


ACTIVE = [honor for honor in HONORS if not honor.retired]


def honor_power(honor, unknown=None):
    """The power an Honor's bonus adds, scored by deploy/power/build.py, which lists bonus types it can't score in
    <unknown>."""
    return power.script_power(honor.script, {} if unknown is None else unknown)


class HonorTests(unittest.TestCase):
    def test_strongest_honors_should_stay_within_the_budget_when_given_every_slot(self):
        strongest = sorted((honor_power(honor) for honor in ACTIVE), reverse=True)[:MAX_SLOTS]
        self.assertLessEqual(sum(strongest), BUDGET)

    def test_every_honor_should_add_power_and_name_a_feat_when_called(self):
        for honor in ACTIVE:
            with self.subTest(honor=honor.name):
                unknown = {}
                self.assertGreater(honor_power(honor, unknown), 0)
                self.assertEqual(unknown, {})
                self.assertIn(honor.feat, FEATS)

    def test_honors_should_fit_the_starting_slots_when_called(self):
        # Every earned Honor applies until slots are built, so there can't be more Honors than a character slots.
        self.assertLessEqual(len(ACTIVE), SLOTS)

    def test_honor_data_should_match_the_spec_when_called(self):
        self.assertEqual((ROOT / 'npc/custom/honors_data.txt').read_text(encoding='utf-8'), build.render())

    def test_render_should_keep_a_retired_honors_slot_when_given_a_retired_honor(self):
        # Accounts keep #Honor[id], so a retired Honor must leave its ID's slot empty rather than shift the rest.
        honor, feat = HONORS[0], HONORS[0].feat
        honors = [build.spec.Honor(1, 'A', 'a', feat, honor.script),
                  build.spec.Honor(2, 'B', 'b', feat, honor.script, retired=True),
                  build.spec.Honor(3, 'C', 'c', feat, honor.script)]
        with mock.patch.object(build, 'HONORS', honors):
            text = build.render()
        self.assertIn('setarray $@HonorName$[1], "A", "", "C";', text)
        self.assertIn('case 3:', text)
        self.assertNotIn('case 2:', text)


if __name__ == '__main__':
    unittest.main()
