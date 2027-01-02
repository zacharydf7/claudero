"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from collections import deque
from functools import cache
from itertools import permutations
from math import inf
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import map_cells, walk_steps  # noqa: E402

SCRIPTS = {name: (ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8') for name in
           ('act1', 'gloam_house', 'gloam_hall', 'gloam_wings', 'gloam_chapel', 'gloam_debt', 'gloam_night',
            'gloam_people')}
PAGE = (ROOT / 'portal/src/wiki/gloamhaven.md').read_text(encoding='utf-8')
GUIDE = (ROOT / 'portal/src/guides/gloamhaven.md').read_text(encoding='utf-8')
CHAPEL, NIGHT = SCRIPTS['gloam_chapel'], SCRIPTS['gloam_night']
# How far from a spot the mirror looks for an open cell in the other house (F_GlassCell)
REACH = int(re.search(r'for \(\.@far = 0; \.@far <= (\d+); \.@far\+\+\)', SCRIPTS['gloam_house'])[1])
# Where somebody comes onto each floor, and where they leave it for the next one or, in the Chapel, want to be
WAY = {'a1_man1l': ((127, 20), (198, 152)), 'a1_man2l': ((124, 28), (116, 197)), 'a1_man3l': ((80, 27), (80, 141))}
WARPS = re.findall(r'^(a1_man\d[lr]),(\d+),(\d+),0\twarp\t\S+\t\d+,\d+,(\w+),(\d+),(\d+)$', SCRIPTS['act1'], re.M)
# Everybody and everything that stands in the manor, apart from what waits at 1,1 for its turn
NPCS = [(name, at, int(x), int(y)) for text in SCRIPTS.values() for at, x, y, name in re.findall(
    r'^(a1_man\d[lr]),(\d+),(\d+),\d+\t(?:script|duplicate\([^)]+\))\t([^\t]+)\t', text, re.M) if (x, y) != ('1', '1')]
BOXES = [(name, at, *map(int, spot)) for at, *spot, name in re.findall(
    r'^(a1_man\d[lr]),(\d+),(\d+),(\d+),(\d+)\tmonster\t([^\t]+)\t', SCRIPTS['act1'], re.M)]


@cache
def cells(at):
    """The cells of that map that somebody can stand on."""
    width, _, kinds = map_cells(at)
    return frozenset(divmod(i, width)[::-1] for i, kind in enumerate(kinds) if kind in (0, 3, 6))


def other(at):
    """The same floor in the other house (F_OtherHouse)."""
    return at[:-1] + ('r' if at[-1] == 'l' else 'l')


def through(at, x, y):
    """Where the mirror puts somebody who's standing there, or None."""
    for far in range(REACH + 1):
        for i in range(-far, far + 1):
            for k in range(-far, far + 1):
                if max(abs(i), abs(k)) == far and (x + i, y + k) in cells(other(at)):
                    return x + i, y + k


@cache
def flips(at, start):
    """{(map, cell): looks into the mirror it takes to get there} for that floor, from a cell of map <at>."""
    steps, queue = {(at, start): 0}, deque([(at, start)])
    while queue:
        here, (x, y) = spot = queue.popleft()
        for cell in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if cell in cells(here) and steps.get((here, cell), 99) > steps[spot]:
                steps[here, cell] = steps[spot]
                queue.appendleft((here, cell))
        cell = through(here, x, y)
        if cell and steps.get((other(here), cell), 99) > steps[spot] + 1:
            steps[other(here), cell] = steps[spot] + 1
            queue.append((other(here), cell))
    return steps


def near(at, x, y, far=2):
    """How many looks it takes to get within <far> cells of a spot in the manor, from where the floor begins."""
    start = at[:-1] + 'l'
    steps = flips(start, WAY[start][0])
    return min(steps.get((at, (x + i, y + k)), inf) for i in range(-far, far + 1) for k in range(-far, far + 1))


def setting(name, text):
    """What a script sets that variable or array to, as numbers."""
    return [int(n) for n in re.search(rf'^\t(?:setarray )?\.{name}(?:, | = )(.*);', text, re.M)[1].split(', ')]


def row(name):
    """The spots in the walkthrough's row about <name>, in order."""
    line = re.search(rf'^\| {name} \|(.*)', PAGE, re.M)[1]
    return [(int(x), int(y)) for x, y in re.findall(r'\b(\d+), (\d+)\b', line)]


# The walkthrough's shortest way through each floor, and its way to each strongbox
WAYS = {at: row(name) for at, name in zip(WAY, ('The Hall', 'The Wings', 'The Chapel'))}
BOX_WAYS = {(234, 30): row('The cellar'), (198, 200): row('The glasshouse'), (62, 30): row('The kennels'),
            (130, 150): row('The sacristy')}


def spots():
    """The places on the walkthrough that no script line has as a pair, for test_wiki.py: those ways, the altar, its
    candles, where the glove can be and the middle of the Spore Hollow's ring."""
    def pairs(name, text):
        return zip(setting(f'{name}X', text), setting(f'{name}Y', text))

    crack, = setting('CrackX', CHAPEL)
    ring = re.search(r'"F_DebtMark", \.@on, (\d+), (\d+)', SCRIPTS['gloam_debt'])
    return {(int(ring[1]), int(ring[2])), *pairs('Altar', CHAPEL), *pairs('Candle', CHAPEL),
            *pairs('Glove', SCRIPTS['gloam_debt']),
            *((crack + side * x, y) for side in (-1, 1) for x, y in pairs('Aside', CHAPEL)),
            *(spot for way in (*WAYS.values(), *BOX_WAYS.values()) for spot in way)}


class ManorTests(unittest.TestCase):
    def test_floors_should_take_four_looks_into_the_mirror_when_walked_from_end_to_end(self):
        for at, (start, end) in WAY.items():
            self.assertEqual(flips(at, start).get((at, end)), 4, at)

    def test_walkthrough_should_lead_through_each_floor_when_its_spots_are_followed(self):
        for at, way in WAYS.items():
            here, (stands, end) = at, WAY[at]
            self.assertEqual(len(way), 4, at)
            for spot in way:
                self.assertIn(spot, walk_steps(here, stands), (here, spot))
                here, stands = other(here), through(here, *spot)
            self.assertIn(end, walk_steps(here, stands), at)

    def test_walkthrough_should_lead_to_each_strongbox_when_its_spots_are_followed(self):
        boxes = {(x, y): at for name, at, x, y in NPCS if name.startswith('Strongbox')}
        self.assertEqual(set(boxes), set(BOX_WAYS))
        for (x, y), (mirror, goal) in BOX_WAYS.items():
            at = boxes[x, y]
            self.assertIn(mirror, walk_steps(at, WAY[at][0]), (at, mirror))
            self.assertIn(goal, walk_steps(other(at), through(at, *mirror)), (at, goal))
            room = walk_steps(at, through(other(at), *goal))
            self.assertTrue(any((x + i, y + k) in room for i in (-1, 0, 1) for k in (-1, 0, 1)), (at, x, y))

    def test_warps_should_lead_onto_open_cells_when_they_join_the_floors(self):
        self.assertEqual(len(WARPS), 6)
        for at, x, y, to, to_x, to_y in WARPS:
            if to in WAY:
                self.assertIn((int(to_x), int(to_y)), cells(to), (at, to))
                self.assertEqual(near(to, int(to_x), int(to_y), 0), 4 if at > to else 0, (at, to))

    def test_npcs_should_be_within_reach_when_somebody_has_the_mirror(self):
        self.assertGreater(len(NPCS), 40)
        for name, at, x, y in NPCS:
            self.assertLess(near(at, x, y), 7, (name, at, x, y))

    def test_boxes_should_be_within_reach_when_monsters_spawn_there(self):
        self.assertGreater(len(BOXES), 30)
        for name, at, x, y, _, _ in BOXES:
            self.assertLess(near(at, x, y, 4), 7, (name, at, x, y))

    def test_candles_should_stand_on_the_players_side_when_lord_vane_reads_in_the_ruined_chapel(self):
        # The crack through the altar splits that chapel, and nobody can walk from one half to the other.
        crack, = setting('CrackX', CHAPEL)
        for x, y in zip(setting('CandleX', CHAPEL), setting('CandleY', CHAPEL)):
            self.assertIn((x, y), cells('a1_man3l'))
        for side in (-1, 1):
            walked = walk_steps('a1_man3r', (crack + side * 8, setting('AltarY', CHAPEL)[0]))
            self.assertFalse(any((x - crack) * side < 0 and abs(y - setting('AltarY', CHAPEL)[0]) < 8
                                 for x, y in walked))
            for aside, y in zip(setting('AsideX', CHAPEL), setting('AsideY', CHAPEL)):
                self.assertIn((crack + side * aside, y), walked)

    def test_candles_should_go_out_in_time_when_somebody_walks_from_lord_vane_at_normal_speed(self):
        (crack,), (takes,) = setting('CrackX', CHAPEL), setting('VowTakes', CHAPEL)
        x, y = setting('HomeX', CHAPEL)[0], setting('HomeY', CHAPEL)[0]
        rows = [('a1_man3l', (x, y), list(zip(setting('CandleX', CHAPEL), setting('CandleY', CHAPEL))))]
        for side in (-1, 1):
            rows.append(('a1_man3r', (crack + side * (crack - x), y), [
                (crack + side * aside, at) for aside, at in zip(setting('AsideX', CHAPEL), setting('AsideY', CHAPEL))]))
        for at, start, candles in rows:
            steps = {spot: walk_steps(at, spot) for spot in candles}
            walks = [steps[a][start] + steps[a][b] + steps[b][c] for a, b, c in permutations(candles)]
            # A step takes 150 ms, and 1.4 times that when it's diagonal.
            self.assertLessEqual(min(walks) * .15 * 1.4, takes, at)

    def test_dry_stones_should_leave_room_to_stand_when_the_mirefen_rises(self):
        for x, y in zip(setting('StoneX', SCRIPTS['gloam_debt']), setting('StoneY', SCRIPTS['gloam_debt'])):
            room = sum((x + i, y + k) in cells('a1_fild08') for i in range(-2, 3) for k in range(-2, 3))
            self.assertGreaterEqual(room, 20, (x, y))

    def test_site_should_name_each_gravestones_price_when_a_boss_is_called(self):
        tombs, items = ((ROOT / path).read_text(encoding='utf-8') for path in
                        ('npc/custom/tombs.txt', 'db/import/item_db.yml'))
        for boss, name in ((31837, 'Butler Graves'), (31838, 'Gnasher'), (31839, 'Lord Corvin Vane')):
            item, count = re.search(rf'setarray \.Cost{boss}, (\d+), (\d+);', tombs).groups()
            thing = re.search(rf'^  - Id: {item}\n    AegisName: .*\n    Name: (.*)$', items, re.M)[1]
            for page in (GUIDE, PAGE):
                self.assertIn(f'{count} {thing}s for {name}', ' '.join(page.split()))

    def test_guide_should_give_the_scripts_numbers_when_it_explains_a_fight(self):
        line, = re.findall(r'^\t\$@BlowLine = (\d+);', (ROOT / 'npc/custom/act4_blows.txt').read_text('utf-8'), re.M)
        hall = SCRIPTS['gloam_hall']
        for text in (f'he runs {line} cells in a line', f'he lunges {line} cells in a line',
                     f'all three within {setting("VowTakes", CHAPEL)[0]} seconds',
                     f'a silver one for {setting("Enough", hall)[0]} couples',
                     f"nobody's in the living hall for {setting('WaitsFor', hall)[0]} seconds"):
            self.assertIn(text, ' '.join(GUIDE.split()))

    def test_lanterns_should_light_the_road_from_edge_to_edge_when_bran_has_two_men_to_pass_at_once(self):
        low, high = setting('Low', NIGHT), setting('High', NIGHT)
        far = sum(setting('Swing', NIGHT) + setting('Reach', NIGHT))
        for stretch in (1, 2):
            middles = setting(f'ManY{stretch}', NIGHT)
            self.assertLessEqual(min(middles) - far, low[stretch])
            self.assertGreaterEqual(max(middles) + far, high[stretch])


if __name__ == '__main__':
    unittest.main()
