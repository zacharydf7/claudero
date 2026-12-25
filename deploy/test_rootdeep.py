"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/rootdeep.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act3.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/rootdeep.md').read_text(encoding='utf-8'))
ARRIVE = {'a3_root01': (42, 30), 'a3_root02': (52, 22)}


def number(name):
    return int(re.search(rf'[.@]{name} = (\d+);', SCRIPT)[1])


def array(name, text=SCRIPT):
    return [int(n) for n in re.search(rf'setarray {re.escape(name)}(?:\[1\])?, ([\d, -]+);', text)[1].split(', ')]


def points(xs, ys, text=SCRIPT):
    return list(zip(array(xs, text), array(ys, text), strict=True))


def function(name):
    return re.search(rf'^function\tscript\t{name}\t\{{(.*?)^\}}', SCRIPT, re.S | re.M)[1]


def placed(name, map_name='a3_root01'):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^{map_name},(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_clicks(self):
        for map_name, count in (('a3_root01', 14), ('a3_root02', 4)):
            with self.subTest(map_name):
                found = reachable(map_name, ARRIVE[map_name])
                places = [at for at in placed('', map_name) if at not in ((1, 1), (2, 2))]    # what waits for its turn
                self.assertEqual(len(places), count)
                self.assertEqual([at for at in places if at not in found], [])

    def test_heart_should_have_reachable_ground_when_given_its_veins(self):
        found = reachable('a3_root02', ARRIVE['a3_root02'])
        heart = (number('HeartX'), number('HeartY'))
        self.assertIn(f'a3_root02,{heart[0]},{heart[1]}\tboss_monster\tRotheart\t', ACT)
        self.assertEqual([at for at in [heart, *points('.VeinX', '.VeinY')] if at not in found], [])

    def test_marks_should_have_their_npcs_when_given_the_three_lashes(self):
        # F_LineMark puts 0 to 2 after each line's own name.
        self.assertEqual(re.findall(r'\t#drlash(\d+)\t', SCRIPT), [f'{line}{mark}' for line in range(3) for mark in range(3)])

    def test_kept_holes_should_be_where_their_npcs_are_when_called(self):
        self.assertEqual(points('$@RootHoleX', '$@RootHoleY'), placed('Worm Hole#')[:4])

    def test_marks_should_be_where_the_burrows_are_when_called(self):
        self.assertEqual(points('.@x', '.@y', function('F_RootMarks')), placed('Mole Burrow#'))

    def test_holes_should_leave_everyone_alone_when_given_the_ways_and_people(self):
        free = points('$@RootFreeX', '$@RootFreeY')
        ways = [(int(x), int(y)) for x, y in
                re.findall(r'^a3_root01,(\d+),(\d+),\d+\t(?:warp|duplicate\(Waypoint\))\t', ACT, re.M)]
        self.assertEqual(len(ways), 3)
        for x, y in ways + placed('Foreman Hadley#') + placed('Clerk Bettany#') + placed("Miner's Cache#"):
            self.assertTrue(any(max(abs(x - a), abs(y - b)) <= 1 for a, b in free), (x, y))


class RollTests(unittest.TestCase):
    def test_tags_should_fit_one_name_each_when_given_what_is_left_of_them(self):
        worn, whole = ([re.findall(r'"([^"]+)"', line) for line in
                        re.findall(r'setarray \.@name\$, (.*?);', function('F_RootNames'))][k] for k in (1, 0))
        self.assertEqual(len(whole), 10)
        for tag, name in zip(worn, whole, strict=True):
            fits = [n for n in whole if re.fullmatch(tag.replace('-', '.'), n.upper())]
            self.assertEqual(fits, [name], tag)

    def test_roll_should_be_in_the_quest_log_when_given_the_five_names(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        entry = log[log.index('QuestInfoList[93027]'):].split('\n}', 1)[0]
        names = re.findall(r'"([^"]+)"', re.search(r'setarray \.@name\$, (.*?);', function('F_RootNames'))[1])
        self.assertEqual([n for n in names if n in entry], names[:5])


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        marks, beats = array('.Mark'), array('.FightBeat')
        for text in (f'under where you stood, for {number("BorerHurt")}% of your Max HP',
                     f'spores: {number("SporeHurt")}% of your Max HP', f'where you stood for {number("SpitHurt")}% of your',
                     f'Every {number("WormEvery")} seconds it dives', f'for {number("WormHurt")}% of your Max HP within 2',
                     f'out of another, {number("WormTrips")} times', f'moves on {number("WormStays")} seconds after',
                     f'Every {number("BeatEvery")} seconds, a second after a thump', f'slack for {number("SlackFor")} seconds',
                     f'Heartrot for {number("RotFor")} seconds', f'stays clean for {number("RootCleanFor")} seconds',
                     f'Every {number("BonesEvery")} seconds it throws', f'come up there for {number("HandsFor")} seconds',
                     f'marked lines for {number("LashHurt")}% of your Max HP', f'**To {marks[0]}%:** it beats every {beats[0]}',
                     f'**To {marks[1]}%:**', f'it beats every {beats[2]} seconds, and each beat brings'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
