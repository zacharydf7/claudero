"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/sinkmire.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act3.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/sinkmire.md').read_text(encoding='utf-8'))


def number(name):
    return int(re.search(rf'\t\.{name} = (\d+);', SCRIPT)[1])


def cells(name):
    xs, ys = ([int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name)}{axis}, ([\d,\s]+);', SCRIPT)[1])]
              for axis in 'XY')
    return list(zip(xs, ys, strict=True))


def placed(name):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_fild07,(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        found = reachable('a3_fild07', (26, 272))
        at = re.findall(r'"(\w+)"', re.search(r'setarray \$@A3WaypointMaps\$, (.*?);', ACT, re.S)[1]).index('a3_fild07')
        stone = tuple(int(re.search(rf'setarray \$@A3Waypoint{axis}, (.*?);', ACT)[1].split(', ')[at]) for axis in 'XY')
        places = cells('.Mud') + placed('Benno#') + placed('Good Frog#') + placed('Mudded Chest#') + [stone]
        self.assertEqual(len(places), 26 + 1 + 6 + 2 + 1)
        self.assertEqual([at for at in places if at not in found], [])

    def test_heaps_should_lie_in_their_patches_when_given_every_patch(self):
        mud = cells('.Mud')
        for k, (x, y) in enumerate(mud):
            with self.subTest(k):
                self.assertEqual(placed(f'#smmud{k}[abc]'), [(x - 2, y + 1), (x + 2, y + 1), (x, y - 2)])

    def test_hag_should_have_three_heaps_for_each_of_her_patches_when_called(self):
        own = len(cells('.Mud'))
        for k in range(own, own + number('HagMud')):
            with self.subTest(k):
                self.assertEqual(len(placed(f'#smmud{k}[abc]')), 3)

    def test_mud_should_stay_away_from_the_gate_when_given_every_patch(self):
        gate = [int(n) for n in re.search(r'^a3_fild07,(\d+),(\d+),\d+\twarp\t', ACT, re.M).groups()]
        self.assertGreater(min(max(abs(x - gate[0]), abs(y - gate[1])) for x, y in cells('.Mud')), 3 + 6)

    def test_frogs_should_sit_where_the_script_sends_them_back_when_called(self):
        self.assertEqual(cells('$@Frog'), placed('Good Frog#'))


class TextTests(unittest.TestCase):
    def test_directions_should_be_word_for_word_in_the_quest_log_when_given_all_four(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        log = log[log.index('QuestInfoList[93038]'):].split('\n}', 1)[0].lower()
        said = re.sub(r'"\s*\+\s*"|\^[0-9A-Fa-f]{6}', '', SCRIPT[SCRIPT.index('setquest 93038'):]).lower()
        hints = re.findall(r'- the \w+: \\"(.*?)\\"', log)
        self.assertEqual(len(hints), 4)
        for hint in hints:
            with self.subTest(hint):
                self.assertIn(hint, said)

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'for {number("Sinks") // 2} seconds and it slows you', f'{number("Stuck") // 2} seconds later it holds you',
                     f'is stuck for {number("MobStuck")} seconds', f'An elite is stuck for {number("EliteStuck")}.',
                     f'Every {number("HagEvery")} seconds she marks', f'turn to mud for {number("HagMudFor")} seconds',
                     f'after {number("HagSinks") // 2} second instead', f'that stands for {number("WallFor")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
