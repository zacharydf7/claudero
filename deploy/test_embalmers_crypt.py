"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from items.build import array
from stars.build import map_cells, walk_steps

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/embalmers_crypt.txt').read_text(encoding='utf-8')
MAP, ENTRANCE, WALL_ROW = 'a2_crypt', (119, 8), 220


def places(name):
    """The cells of the NPCs called <name>#<two letters><0, 1, ...>, in their numbers' order."""
    found = re.findall(r'^%s,(\d+),(\d+),\d\tduplicate\(\w+\)\t%s#[a-z]{2}(\d)\t' % (MAP, name), SCRIPT, re.M)
    assert [int(k) for _, _, k in found] == list(range(len(found)))
    return [(int(x), int(y)) for x, y, _ in found]


def log_entry(quest):
    log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
    return log[log.index('QuestInfoList[%d]' % quest):].split('\n}', 1)[0]


class ChamberTests(unittest.TestCase):
    def test_chambers_should_have_a_riddle_jar_tablet_and_chest_each_when_given_all_seven(self):
        self.assertEqual(len(array(SCRIPT, '$@CryptDoorX')), 7)
        for found in (places('Sealed Door'), places('Tablet'), places('Grave Goods'), array(SCRIPT, 'Says$'),
                      array(SCRIPT, '$@CryptLock')):
            self.assertEqual(len(found), 7)
        self.assertEqual(set(array(SCRIPT, '$@CryptLock')), {0, 1, 2, 3})

    def test_walls_should_close_every_chamber_and_nothing_else_when_up(self):
        doors = array(SCRIPT, '$@CryptDoorX')
        walls = {(door + i, WALL_ROW) for door in doors for i in range(4)}
        outside = walk_steps(MAP, ENTRANCE, walls)
        self.assertFalse([at for at in outside if at[1] > WALL_ROW])
        inside = [walk_steps(MAP, (door + 2, 224), walls) for door in doors]
        npcs = [(int(x), int(y)) for x, y in re.findall(r'^%s,(\d+),(\d+),4\t' % MAP, SCRIPT, re.M)]
        self.assertGreater(len(npcs), 30)
        for at in npcs:
            with self.subTest(at=at):
                self.assertTrue(at in outside or any(at in room for room in inside))
        for number, room in enumerate(inside):
            for name in ('Tablet', 'Grave Goods'):
                self.assertIn(places(name)[number], room)

    def test_ways_out_should_be_in_their_own_chamber_when_given_all_seven(self):
        width, _, cells = map_cells(MAP)
        exits = re.findall(r'^%s,(\d+),(\d+),0\twarp\t\w+\t1,0,%s,(\d+),(\d+)' % (MAP, MAP), SCRIPT, re.M)
        self.assertEqual(len(exits), 7)
        for (x, y, to_x, to_y), door in zip(exits, array(SCRIPT, '$@CryptDoorX')):
            self.assertIn(int(x), range(door, door + 4))
            self.assertGreater(int(y), WALL_ROW)
            self.assertLess(int(to_y), WALL_ROW)
            self.assertEqual(cells[int(to_y) * width + int(to_x)], 0)


class ClueTests(unittest.TestCase):
    def test_carvings_should_be_word_for_word_in_the_quest_log_when_given_all_seven(self):
        for line in array(SCRIPT, 'Says$'):
            with self.subTest(line=line):
                self.assertIn(line.strip('"'), log_entry(92028))

    def test_ledger_pages_should_be_word_for_word_in_the_quest_log_when_given_all_six(self):
        pages = array(re.sub(r'" \+\n\s+"', '', SCRIPT), '$@CryptPage$')
        self.assertEqual(len(pages), 6)
        for page in pages:
            with self.subTest(page=page):
                self.assertIn(page.strip('"'), log_entry(97027))


if __name__ == '__main__':
    unittest.main()
