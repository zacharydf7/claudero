"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/webwood.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act3.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/webwood.md').read_text(encoding='utf-8'))
GATES = [(int(x), int(y)) for x, y in re.findall(r'^a3_fild03,(\d+),(\d+),\d+\twarp\t', ACT, re.M)]


def number(name):
    return int(re.search(rf'\t\.{name} = (\d+);', SCRIPT)[1])


def cells(name):
    xs, ys = ([int(n) for n in re.findall(r'\d+', re.search(rf'setarray {re.escape(name)}{axis}, ([\d,\s]+);', SCRIPT)[1])]
              for axis in 'XY')
    return list(zip(xs, ys, strict=True))


def placed(name):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_fild03,(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{name}', SCRIPT, re.M)]


def apart(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        found = reachable('a3_fild03', placed('Squire Dalla#')[0])
        people = [placed(name + '#ww') for name in ('Squire Dalla', 'Herbalist Mott', 'Corso')]
        trail = [placed(name) for name in ('Dangling Gauntlet#', 'Stuck Shield#', 'Torn Pauldron#', 'Empty Helmet#')]
        places = cells('$@Web') + cells('.Anchor') + placed('Cocoon#') + placed('Silk-Bound Chest#')
        places += sum(people + trail, [])
        self.assertEqual(len(places), 24 + 3 + 6 + 1 + 3 + 4)
        self.assertEqual([at for at in places if at not in found], [])

    def test_webs_should_have_a_way_around_when_all_of_them_are_up(self):
        reach = number('WebReach')
        found = reachable('a3_fild03', placed('Squire Dalla#')[0])
        clear = {at for at in found if all(apart(at, web) > reach for web in cells('$@Web'))}
        start = placed('Squire Dalla#')[0]
        seen, queue = {start}, [start]
        for x, y in queue:
            for at in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if at in clear and at not in seen:
                    seen.add(at)
                    queue.append(at)
        # People, chests and gates may stand on a cell nobody walks on, so the cells beside them count.
        chest = placed('Silk-Bound Chest#')
        for place in placed('Cocoon#') + placed('Herbalist Mott#') + placed('Corso#') + chest + GATES:
            with self.subTest(place):
                self.assertTrue(any(apart(at, place) <= 2 for at in seen))

    def test_webs_should_stay_away_from_people_and_gates_when_given_every_web(self):
        places = GATES + sum((placed(name + '#ww') for name in ('Squire Dalla', 'Herbalist Mott', 'Corso')), [])
        self.assertGreater(min(apart(web, at) for web in cells('$@Web') for at in places), number('WebReach') + 5)

    def test_webs_should_last_until_the_script_has_judged_the_blow_when_one_hit_takes_them_down(self):
        loop = SCRIPT[SCRIPT.index('\nS_Webs:'):SCRIPT.index('\nS_Hung:')]
        self.assertIn('UMOB_HPMARK, 1;', loop)
        order = [loop.index(part) for part in ('== Ele_Fire', '!$@WebBurn[.@k])\n', 'callsub S_Alarm', '[UMOB_HP] <= 1')]
        self.assertEqual(order, sorted(order))

    def test_weavers_should_not_come_back_at_once_when_they_have_a_web_to_watch(self):
        zones = re.findall(r'^a3_fild03,(\d+),(\d+),\d+,\d+\tmonster\tWebwood Weaver\t31280,\d+,(\d+)', ACT, re.M)
        self.assertEqual([(int(x), int(y)) for x, y, _ in zones], cells('$@Web'))
        self.assertGreaterEqual(min(int(delay) for *_, delay in zones), 10000)

    def test_markers_should_stand_at_their_webs_when_given_every_web(self):
        self.assertEqual(placed('#wwweb'), cells('$@Web'))

    def test_cocoons_should_hang_where_the_minimap_marks_them_when_called(self):
        self.assertEqual(placed('Cocoon#'), cells('$@Cocoon'))


class TextTests(unittest.TestCase):
    def test_pages_should_be_word_for_word_in_the_quest_log_when_given_all_four(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        pages = re.sub(r'"\s*\+\s*"', '', re.search(r'setarray \.Page\$,(.*?);', SCRIPT, re.S)[1])
        pages = re.findall(r'"\\"(.*?)\\""', pages)
        self.assertEqual(len(pages), 4)
        for k, page in enumerate(pages):
            with self.subTest(k):
                self.assertIn(page, log[log.index(f'QuestInfoList[{97053 + k}]'):].split('\n}', 1)[0])

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        marks = re.search(r'setarray \.KnightMark, (\d+), (\d+);', SCRIPT)
        for text in (f'within {number("WebCall")} cells comes for you, at most once every {number("WebCallEvery")} seconds',
                     f'the web is down for {number("WebDown") // 60} minutes', f'fights within {number("WebReach")} cells of a web',
                     f'takes {number("WebTakes") - 100}% more damage', f'when you come within {number("GnatWakes")} cells',
                     f'whoever walks within {number("ImpDrops")} cells of them',
                     f'To {marks[1]}% HP', f'To {marks[2]}% HP',
                     f'limp for {number("LimpFor")} seconds', f'Every {number("SwingEvery")} seconds he\'s wound up',
                     f'for {number("SwingHurt")}% of their Max HP', f'every {number("WeaverEvery")} seconds two Weavers',
                     f'stays there for {number("MendFor")} seconds mends it',
                     f'for {number("Pays") - 100}% more than a shop', f'{number("Most")} pieces a day'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
