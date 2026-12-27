"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells, walk_steps
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/sanctum.txt').read_text(encoding='utf-8')
STORY = (ROOT / 'npc/custom/into_the_sun.txt').read_text(encoding='utf-8')
SPAWNS = (ROOT / 'npc/custom/act2.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/descent.md').read_text(encoding='utf-8'))
ENTRY = {'a2_dun01': (21, 229), 'a2_dun02': (78, 203), 'a2_dun04': (24, 27), 'a3_cove': (281, 56)}


def number(name, script=SCRIPT):
    return int(re.search(rf'\.{name} = (\d+);', script)[1])


def numbers(name, script=SCRIPT):
    return [int(n) for n in re.search(rf'setarray \.{name}, ([\d, ]+);', script)[1].split(', ')]


def placed(script, pattern):
    return [(m[1], int(m[2]), int(m[3])) for m in
            re.finditer(rf'^(a2_dun0\d|a3_cove),(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{pattern}', script, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_clicks(self):
        places = [at for at in placed(SCRIPT, '') + placed(STORY, '(?!A Figure)') if at[1:] != (1, 1)]
        for area, start in ENTRY.items():
            found = reachable(area, start)
            here = [at[1:] for at in places if at[0] == area]
            with self.subTest(area):
                self.assertTrue(here)
                # One can stand in an NPC's cell or next to it.
                self.assertEqual([(x, y) for x, y in here if not any(
                    (x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])

    def test_the_seneschal_should_be_clear_of_the_zones_when_given_all_of_them(self):
        zones = [tuple(map(int, m.groups())) for m in
                 re.finditer(r'^a2_dun04,(\d+),(\d+),(\d+),(\d+)\tmonster\t', SPAWNS, re.M)]
        self.assertEqual(len(zones), 7)
        [(_, px, py)] = placed(SCRIPT, 'The Seneschal')
        for x, y, across, up in zones:
            with self.subTest(zone=(x, y)):
                self.assertTrue(abs(px - x) >= across + 5 or abs(py - y) >= up + 5)

    def test_scorch_marks_should_stand_where_the_minimap_says_when_given_all_four(self):
        self.assertEqual([at[1:] for at in placed(STORY, r'Scorch Mark#is\d')],
                         list(zip(numbers('MarkX', STORY), numbers('MarkY', STORY), strict=True)))


class VaultTests(unittest.TestCase):
    def test_a_vault_should_hold_one_prize_two_mimics_and_two_empty_chests_when_laid_out(self):
        self.assertEqual(sorted(numbers('Holds')), [1, 2, 2, 3, 3])
        self.assertEqual(len(numbers('Holds')), number('Chests'))

    def test_chests_should_stand_in_their_vault_when_given_all_twenty(self):
        chests = placed(SCRIPT, r'Court Chest#sv\d+')
        self.assertEqual(len(chests), number('Vaults') * number('Chests'))
        marks = [[int(n) for n in re.search(rf'setarray \.@{axis}, ([\d, ]+);', SCRIPT[SCRIPT.index('F_VaultMarks\t'):])[1]
                  .split(', ')] for axis in 'xy']
        for k, (_, x, y) in enumerate(chests):
            with self.subTest(chest=k):
                vault = k // number('Chests')
                self.assertLessEqual(max(abs(x - marks[0][vault]), abs(y - marks[1][vault])), 17)


class LightTests(unittest.TestCase):
    def test_cover_should_be_close_when_the_king_gathers_his_light_anywhere_along_the_carpet(self):
        width, _height, cells = map_cells('a2_dun04')

        def sees(x, y, to_x, to_y):
            """F_InSight (area_tools.txt)"""
            far = max(abs(to_x - x), abs(to_y - y), 1)
            return all(cells[(y + int((to_y - y) * s / far)) * width + x + int((to_x - x) * s / far)] != 1
                       for s in range(1, far))
        for x in (143, 149, 156):
            for y in range(200, 237, 4):
                with self.subTest(x=x, y=y):
                    # A diagonal step, the slowest, takes 210 ms at normal speed.
                    self.assertTrue([at for at, steps in walk_steps('a2_dun04', (x, y)).items()
                                     if steps * 210 <= min(numbers('Gathers')) and not sees(x, y, *at)])


class StoryTests(unittest.TestCase):
    def test_the_notes_should_quote_the_scripts_when_given_the_sunkeepers_three_answers(self):
        quests = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        entry = quests[quests.index('QuestInfoList[97038]'):].split('\n}', 1)[0]
        notes = re.findall(r'\\"(.+?)\\"', entry)
        self.assertEqual(len(notes), 3)
        said = ' '.join(re.sub(r'\^[0-9A-Fa-f]{6}', '', re.sub(r'" \+\s*"', '', path.read_text(encoding='utf-8')))
                        for path in (ROOT / 'npc/custom').glob('*.txt'))
        for note in notes:
            with self.subTest(note):
                self.assertIn(note.rstrip(','), said)


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        every, gathers = numbers('LightEvery'), [n / 1000 for n in numbers('Gathers')]
        first, second, _ = numbers('Mark')
        for text in (f'every {number("BreathEvery")} seconds a little smoke', f'takes {number("BiteHurt")}% of your Max HP',
                     f'{number("LaidFor") // 60} minutes after somebody finds', f'You can do that every {number("CallEvery") // 60}',
                     f'every {every[0]} seconds he gathers it, and {gathers[0]:g} seconds later everybody he can '
                     f'see within {number("LightReach")} cells loses {number("LightHurt")}%', f'At {first}% he calls',
                     f'at {second}% his light goes out', f'within {number("EclipseFor")} seconds',
                     f'for {number("LitFor")} seconds and takes '
                     f'{number("LitTakes") - 100}% more', f'back at {number("BackAt")}%',
                     f'every {every[2]} seconds and takes only {gathers[2]:g} to gather',
                     f'Every {number("SentinelsEvery")} seconds two Gilded Sentinels'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
