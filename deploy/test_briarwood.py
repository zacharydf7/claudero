"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/briarwood.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/briarwood.md').read_text(encoding='utf-8'))


def number(name):
    return int(re.search(rf'[.@]{name} = (\d+);', SCRIPT)[1])


def placed(name):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_fild06,(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_clicks(self):
        found = reachable('a3_fild06', (184, 22))
        places = [at for at in placed('') if at != (1, 1)]    # the thorns wait at 1,1
        self.assertEqual(len(places), 14)
        # Where the gates, the waypoint and Linnet's cut put players
        self.assertEqual([at for at in places + [(155, 315), (186, 24), (150, 314), (175, 31)] if at not in found], [])

    def test_marks_should_be_where_the_things_are_when_given_the_first_ribbon_and_the_nests(self):
        body = re.search(r'F_BriarMarks\t\{(.*?)\n\}', SCRIPT, re.S)[1]
        ribbon = re.search(r'A3Ribbons \? 1 : 2, (\d+), (\d+),', body)
        self.assertEqual((int(ribbon[1]), int(ribbon[2])), placed('Green Ribbon#')[0])
        xs, ys = ([int(n) for n in re.search(rf'\.@{axis}, ([\d, ]+);', body)[1].split(', ')] for axis in 'xy')
        self.assertEqual(list(zip(xs, ys, strict=True)), placed('Quillback Nest#'))

    def test_thorns_should_leave_everyone_alone_when_given_the_gates_and_people(self):
        xs, ys = ([int(n) for n in re.search(rf'BriarFree{axis}, ([\d, ]+);', SCRIPT)[1].split(', ')] for axis in 'XY')
        free = set(zip(xs, ys, strict=True))
        act = (ROOT / 'npc/custom/act3.txt').read_text(encoding='utf-8')
        gates = [(int(x), int(y)) for x, y in
                 re.findall(r'^a3_fild06,(\d+),(\d+),\d+\t(?:warp|duplicate\(Waypoint\))\t', act, re.M)]
        self.assertEqual(len(gates), 3)
        for x, y in gates + placed('Ranger Linnet#') + placed("Linnet's Cut#") + placed('Bramble Cache#'):
            self.assertTrue(any(max(abs(x - a), abs(y - b)) <= 1 for a, b in free), (x, y))


class NoteTests(unittest.TestCase):
    def test_ribbons_should_be_word_for_word_in_the_quest_log_when_given_every_note(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        notes = re.findall(r'"\\"(.*?)\\""', re.sub(r'(?<!\\)"\s*\+\s*"', '', re.search(
            r'setarray \.Note\$,(.*?);\r?\n\tif', SCRIPT, re.S)[1]))
        self.assertEqual(len(notes), 5)
        for k, note in enumerate(notes):
            with self.subTest(k):
                self.assertIn(re.sub(r'\^[0-9A-F]{6}', '', note), log[log.index(f'QuestInfoList[{97044 + k}]'):].split('\n}', 1)[0])

    def test_last_note_should_leave_the_quest_log_when_the_story_ends(self):
        end = SCRIPT[SCRIPT.index('"F_SideDone", 93022'):SCRIPT.index('"F_SideDone", 93023')]
        self.assertIn('callfunc "F_ClueNotes", 97048, false;', end)


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'for {number("BriarFor")} seconds.', f'lose {number("MobHurt")}% of their Max HP a second',
                     f'Elites lose {number("EliteHurt")}%', f'You lose {number("Hurt")}% of your Max HP a second',
                     f'Your thorns take {number("HobHurt")}% of his Max HP', f'Every {number("HobEvery")} seconds he stamps',
                     f'take {number("HobBurst")}% of your Max HP', f'They stay for {number("HobFor")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
