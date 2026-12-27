"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import walk_steps
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
WORKS = (ROOT / 'npc/custom/unlit_forge.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act5.txt').read_text(encoding='utf-8')
MOBS = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
QUEST_LOG = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/forge.md').read_text(encoding='utf-8').split())
MAP = 'a5_works'
ENTRY = (23, 272)
WALK = 14    # unitwalk's longest walk around obstacles
STATIONS = ['Plate Press', 'Grindstone', 'Bellows', 'Rune Bench', 'Quench Tank']


def numbers(name, script=WORKS):
    return [int(n) for n in re.search(r'setarray %s, ([\d,\s]+);' % re.escape(name), script)[1].split(',')]


def number(name, script=WORKS):
    return int(re.search(r'%s = (\d+);' % re.escape(name), script)[1])


def gates():
    return [tuple(int(n) for n in gate) for gate in
            re.findall(r'^a5_works,(\d+),(\d+),0\twarp\twkgate\w+\t1,1,a5_works,(\d+),(\d+)', WORKS, re.M)]


class UnlitForgeTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_station_and_boss(self):
        places = [(int(x), int(y)) for x, y in
                  re.findall(r'^a5_works,(\d+),(\d+),[1-9]\t(?!script\t#|duplicate\(#)', WORKS, re.M)]
        places += [(int(x), int(y)) for x, y in
                   re.findall(r'^a5_works,(\d+),(\d+),(?:0\twarp|\d\tduplicate\(Waypoint)', ACT, re.M)]
        places += [(x, y - 2) for x, y in zip(numbers('$@StationX'), numbers('$@StationY'), strict=True)]
        places += [(number('.X'), number('.Y')), *(gate[2:] for gate in gates())]
        self.assertGreater(len(places), 30)
        found = reachable(MAP, ENTRY)
        self.assertEqual([at for at in places if at not in found], [])

    def test_gates_should_not_step_onto_another_gate_when_they_arrive(self):
        for _, _, to_x, to_y in gates():
            for x, y, _, _ in gates():
                self.assertGreater(max(abs(to_x - x), abs(to_y - y)), 1, (to_x, to_y))

    def test_porters_should_reach_the_boss_when_they_go_by_their_stop(self):
        doors = zip(numbers('.DoorX'), numbers('.DoorY'), numbers('.ByX'), numbers('.ByY'), strict=True)
        for x, y, by_x, by_y in doors:
            self.assertLessEqual(walk_steps(MAP, (x, y)).get((by_x, by_y), 99), WALK, (x, y))
            self.assertLessEqual(walk_steps(MAP, (by_x, by_y)).get((number('.X'), number('.Y')), 99), WALK, (x, y))

    def test_walkers_should_take_a_step_in_under_a_second_when_they_are_sent_on_once_they_stop(self):
        porter = int(re.search(r'AegisName: A5_PORTER\n.*?WalkSpeed: (\d+)', MOBS, re.S)[1])
        hand = int(re.search(r'UMOB_SPEED, (\d+);', WORKS)[1])
        # A diagonal step takes 1.4 times as long, everything takes 1.25 times as long with the Bellows broken, and
        # unitwalk waits 50 ms before the first step.
        self.assertLess(max(porter, hand) * 1.4 * 1.25 + 50, 1000)

    def test_orders_should_be_twelve_different_ones_when_given_their_digits(self):
        codes = numbers('$@OrderCode')
        self.assertEqual((len(codes), len(set(codes))), (12, 12))
        for code in codes:
            self.assertEqual(len(set(str(code))), 3, code)
            self.assertLessEqual(set(str(code)), set('12345'), code)
        makes = re.search(r'setarray \$@OrderMakes\$, (.*?);', WORKS, re.S)[1]
        self.assertEqual(len(re.findall(r'"(?:[^"]*)"', makes)), 12)

    def test_scratched_orders_should_make_something_when_read_word_for_word(self):
        words = {'stamp': 1, 'press': 1, 'flatten': 1, 'grind': 2, 'edge': 2, 'blow': 3, 'breath': 3, 'fan': 3,
                 'write': 4, 'drown': 5, 'cold': 5, 'wet': 5, 'dunk': 5}
        orders = re.findall(r'"([^"]+)"', re.search(r'setarray \.Order\$, (.*?);\n', WORKS, re.S)[1])
        self.assertEqual(len(orders), len(STATIONS))
        for order in orders:
            text = order.lower()
            found = sorted((text.index(word), digit) for word, digit in words.items() if re.search(rf'\b{word}', text))
            self.assertIn(int(''.join(str(digit) for _, digit in found)), numbers('$@OrderCode'), order)

    def test_down_the_line_should_never_take_a_stop_back_when_the_quest_has_started(self):
        writes = re.findall(r'--A5Stops|A5Stops\s*(?:\+\+|--|[-+*/%|&^]?=(?!=)[^;]*)|\bset\w*[ (]+"?A5Stops[^;]*', WORKS)
        self.assertEqual(writes, ['A5Stops = 0', 'A5Stops++', 'A5Stops = 6'])
        self.assertIn('setquest 95021;\n\t\tA5Stops = 0;', WORKS)

    def test_quest_texts_should_say_when_the_tag_is_back_when_given_its_seconds(self):
        for text in (GUIDE, QUEST_LOG, WORKS):
            self.assertRegex(text, f"(?i)it's back on {number('@TagOff')} seconds after your last hit")

    def test_guide_should_say_what_the_map_does_when_given_its_numbers(self):
        seconds = number('.Seconds')
        self.assertIn(f'within {seconds // 60} minutes {seconds % 60} seconds', GUIDE)
        self.assertIn(f'blank {number(".Rest")} minutes after', GUIDE)
        self.assertIn(f'melted down for {number(".Scrap")} Shard Dust', GUIDE)
        self.assertIn(f'Every {number(".Every")} seconds a **porter**', GUIDE)
        self.assertIn({60: 'After a minute, two Forge Hands'}[number('.Repair')], GUIDE)
        self.assertEqual(number('.MostDown'), 2)    # "Two at a time."
        for station in STATIONS:
            self.assertIn(f'| {station} |', GUIDE)


if __name__ == '__main__':
    unittest.main()
