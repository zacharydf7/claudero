"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import heapq
import itertools
import re
import unittest
from pathlib import Path

import yaml

from test_clues import lines
from test_forge import number, numbers
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
BACK, POOLS, STILL, ACT, TOMBS, MEALS, TARRY = (
    (NPC / f'{name}.txt').read_text(encoding='utf-8')
    for name in ('backwater', 'backwater_pools', 'standstill', 'act6', 'tombs', 'meals', 'tarry'))
AGE = (ROOT / 'src/map/age.hpp').read_text(encoding='utf-8')
MAP = 'a6_back'
ARRIVAL = (276, 150)
YOUNG = (31884, 31887, 31890, 31893)
SOMEDAY = 31896
SPILL, FIGHT = BACK.split('//===== Someday')
FIGHT, STORY = FIGHT.split('//===== Markers')
STORY, QUAY = STORY.split('// The quay is a board')
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)', ACT, re.M)]
THINGS = places(MAP, BACK + ACT)


def pool(kind):
    return {(x, y) for x0, y0, x1, y1 in re.findall(
        rf'setcell \.@maps\$\[\.@i\], (\d+), (\d+), (\d+), (\d+), cell_{kind}, true;', POOLS)
        for x in range(int(x0), int(x1) + 1) for y in range(int(y0), int(y1) + 1)}


GOLD, SILVER = pool('gold'), pool('silver')

# The quay's board: who stands where and faces which way, and where the crates are (F_QuaySet and F_QuaySecond)
STEPS = ((1, 0), (0, 1), (-1, 0), (0, -1))
START = tuple(zip(*(numbers(f"'{name}", QUAY) for name in ('X', 'Y', 'Dir'))))
CRATES = {divmod(crate, 10) for crate in numbers('.@crate', QUAY)}
DOG = 4


def second(people, who):
    """The quay one second later, by F_QuaySecond's rules. Whoever is out of the way is None."""
    now, (x, y, way), went = list(people), people[who], False
    while True:
        at = x + STEPS[way][0], y + STEPS[way][1]
        if at[0] > 6:
            now[who] = None
            break
        met = [k for k, other in enumerate(people) if other and other[:2] == at]
        if went and (met or at in CRATES or min(at) < 0 or at[1] > 4):
            break
        if at in CRATES or min(at) < 0 or at[1] > 4:
            now[who] = x, y, (way + 2) % 4
            break
        if met:
            now[met[0]] = *at, way
            break
        (x, y), went = at, True
        now[who] = x, y, way
        if who != DOG:
            break
    return tuple(now)


def fewest():
    """The fewest seconds that get everybody out of the way. Each of them needs at least the places they have left."""
    def left(people):
        return sum((1 if who == DOG else 7 - at[0]) + (at[2] != 0) for who, at in enumerate(people) if at)
    order, best = itertools.count(), {START: 0}
    queue = [(left(START), next(order), START)]
    while queue:
        _, _, people = heapq.heappop(queue)
        if not any(people):
            return best[people]
        for who, at in enumerate(people):
            after = second(people, who) if at else people
            if best[people] + 1 < best.get(after, 99):
                best[after] = best[people] + 1
                heapq.heappush(queue, (best[after] + left(after), next(order), after))


class BackwaterTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        self.assertEqual([who for who, at in THINGS.items() if at not in found], [])
        self.assertGreater(len(BOXES), 140)
        self.assertEqual([box for box in BOXES if box[:2] not in found], [])
        [boss] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        self.assertEqual((number('.X', FIGHT), number('.Y', FIGHT)), tuple(map(int, boss)))

    def test_people_should_stand_clear_of_spawns_and_waters_when_given_the_map(self):
        for who, (x, y) in THINGS.items():
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)
            self.assertNotIn((x, y), GOLD | SILVER, who)

    def test_playground_should_be_empty_when_someday_plays_there(self):
        x, y = number('.X', FIGHT), number('.Y', FIGHT)
        self.assertEqual([box for box in BOXES if ((box[0] - x) ** 2 + (box[1] - y) ** 2) ** .5 - box[2]
                          < number('.Range', FIGHT)], [])
        for water in (GOLD, SILVER):    # it heals in one, and one takes an age off it
            self.assertTrue([at for at in water if max(abs(at[0] - x), abs(at[1] - y)) < number('.Range', FIGHT)])

    def test_waters_should_never_overlap_when_given_their_cells(self):
        self.assertEqual(GOLD & SILVER, set())
        self.assertGreater(min(len(GOLD), len(SILVER)), 5000)
        found = reachable(MAP, ARRIVAL)
        self.assertEqual((GOLD | SILVER) - found, set())

    def test_first_rains_pools_should_be_silver_when_it_looks_for_them(self):
        left, right = re.search(r'\? getarg\(1\) > (\d+) : getarg\(1\) < (\d+) \|\|', STORY).groups()
        small = {at for at in SILVER if at[0] <= int(left)}
        round_ = {at for at in SILVER if at[0] >= int(right) and at[1] <= int(left)}
        for near, who in ((round_, 'First Rain#bk1'), (small, 'First Rain#bk2')):
            x, y = THINGS[who]
            self.assertLess(min(max(abs(x - i), abs(y - j)) for i, j in near), 8, who)

    def test_families_should_grow_through_three_ages_when_given_the_young(self):
        names = {MOBS[young + age]['AegisName']: young + age for young in YOUNG for age in range(3)}
        for young in YOUNG:
            ages = [MOBS[young + age] for age in range(3)]
            self.assertEqual([names.get(mob.get('GrowsInto')) for mob in ages], [young + 1, young + 2, None])
            for less, more in zip(ages, ages[1:]):
                self.assertLess(less['Hp'], more['Hp'])
                self.assertLess(less['BaseExp'] / less['Hp'], more['BaseExp'] / more['Hp'])     # it pays to wait

    def test_markers_should_be_there_when_a_trick_moves_them(self):
        markers = set(re.findall(rf'^{MAP},1,1,0\tduplicate\(#bkmark\)\t(#\w+)\t', BACK, re.M))
        slots = number('.Slots', STILL)
        maps = re.search(r'setarray \$@StillMaps\$, ([^;]+);', STILL)[1].split(', ')
        first = maps.index(f'"{MAP}"') * slots
        needed = {f'#sd{i}' for i in range(max(numbers('.Parcels[1]', FIGHT)))} | {'#bkshow'}
        needed |= {f'#ss{slot}_{part}' for slot in range(first, first + slots) for part in range(3)}
        self.assertEqual(markers, needed)
        self.assertEqual(len(re.findall(r'\tChair#sd\d\t', BACK)), number('.Chairs', FIGHT))

    def test_quest_log_should_keep_what_first_rain_told_when_given_both_notes(self):
        said = re.search(r'setarray \$@RainTold\$,(.*?);\n', BACK, re.S)[1].replace(r'\"', '``')
        said = re.sub(r'"\s*\+\s*"|\^[0-9A-F]{6}', '', said)
        self.assertEqual([[line.replace(r'\"', '``') for line in lines(97084 + i)] for i in range(2)],
                         [[told] for told in re.findall(r'"([^"]+)"', said)])

    def test_quay_should_be_clear_in_time_when_nobody_wastes_a_second(self):
        self.assertEqual(fewest(), number('$@QuayBest', QUAY))
        self.assertLess(number('$@QuayBest', QUAY), number('$@QuaySeconds', QUAY))

    def test_quay_should_show_the_board_when_given_its_people_and_crates(self):
        spots = places('a6_quay', BACK)
        who = re.findall(r'"([^"]+)"', re.search(r'setarray \$@QuayWho\$, ([^;]+);', QUAY)[1])
        self.assertEqual([spots[name] for name in who], [(63 + 5 * x, 167 + 5 * y) for x, y, _ in START])
        self.assertEqual({at for name, at in spots.items() if name.startswith('Crate#')},
                         {(63 + 5 * x, 167 + 5 * y) for x, y in CRATES})
        self.assertEqual(CRATES & {at[:2] for at in START}, set())
        found = reachable('a6_tarry', (97, 172))
        self.assertEqual([at for at in spots.values() if at not in found], [])

    def test_walkthroughs_answer_should_clear_the_quay_when_followed(self):
        walk = page('wiki/backwater')
        answer = walk[walk.index(':::spoiler One way'):walk.index('You get the same as for part 4')]
        told = re.findall(r' \d+\. \*\*([^*]+),\*\* (.+?)\.(?= \d+\. | :::)', answer)
        self.assertGreater(len(told), 5)
        who = [name.split('#')[0] for name in re.findall(r'"([^"]+)"', re.search(r'\$@QuayWho\$, ([^;]+);', QUAY)[1])]
        people, spent = START, 0
        for name, how in told:
            for _ in range(1 if how.startswith('1 second') else int(how.split(' in ')[-1])):
                people, spent = second(people, who.index(name)), spent + 1
        self.assertEqual((any(people), spent), (False, number('$@QuayBest', QUAY)))

    def test_seed_should_get_to_its_day_when_carried_through_both_waters(self):
        days, gold, silver = number('$@SeedDays', STORY), number('.Gold', STORY), number('.Silver', STORY)
        self.assertTrue(days % gold)    # gold alone never gets there
        self.assertIn(days, {gold * i - silver * j for i in range(number('.Most', STORY) // gold) for j in range(9)})

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/backwater')
        [cost] = re.findall(rf'\.Cost{SOMEDAY}, 60794, (\d+)', TOMBS)
        heal, burnt, cells, gale, blown, buffeted, quake, shaken = (
            numbers(name, STILL) for name in ('.Welled', '.Scorched', '.Fire', '.Gale', '.Blown', '.Buffeted', '.Quake',
                                              '.Shaken'))
        parcels, breath, cycle = (numbers(f'.{name}[1]', FIGHT) for name in ('Parcels', 'Breath', 'Cycle'))
        for told in (f'level {number("$@BackLevel", QUAY)} or higher', f'**{number("$@QuaySeconds", QUAY)} seconds**',
                     f'stand in it for {number(".Wade", STORY)} seconds',
                     f'every creature within {number(".Spring", STILL)} cells {heal[0]}% of its HP back, and a '
                     f'Broadwater {heal[1]}%',
                     f'where it stood for {number(".BurnFor", STILL)} seconds. It takes {burnt[0]}% of your HP a second '
                     f"within {cells[0]} cell. A Wildfire's takes {burnt[1]}%, within {cells[1]} cells",
                     f'everybody within {gale[0]} cells of it back {blown[0]} cells, and takes {buffeted[0]}%. A '
                     f'Headwind reaches {gale[1]} cells, pushes them back {blown[1]}, and takes {buffeted[1]}%',
                     f'comes down on it: {shaken[0]}% within {quake[0]} cell',
                     f'A Hillside takes {shaken[1]}%, within {quake[1]} cells',
                     f'exactly {number("$@SeedDays", STORY)} days old', f'{number(".Gold", STORY)} days older',
                     f'{number(".Silver", STORY)} days younger', f'At more than {number(".Most", STORY)} days',
                     f'For {number("$@SpillFor", SPILL) // 60} minutes the gold covers',
                     f'waits there for {number(".Rests", FIGHT)} seconds', f'next to it {number(".Tags", FIGHT)} times',
                     f'Every {cycle[0]} seconds:', f'drops {parcels[0]} parcels',
                     f'{number(".ParcelHurt", FIGHT)}% of your HP within {number(".ParcelCells", FIGHT)} cells of each',
                     f'{number(".BreathHurt", FIGHT)}% within {breath[0]} cells',
                     f'from {number(".Half", FIGHT)}% of its HP. Every {cycle[1]} seconds the same, with {parcels[1]} '
                     f'parcels, and its breath goes {breath[1]} cells',
                     f'after {number(".Music", FIGHT)} seconds loses {number(".ChairHurt", FIGHT)}%',
                     f'gets {number(".Heals", FIGHT)}% of its HP back',
                     f'after {number(".Wades", FIGHT)} seconds, once it',
                     f'For {number(".YoungFor", FIGHT)} seconds it takes {number(".Soft", FIGHT)}%',
                     f'For {cost} Drop of Gold, its gravestone', f'{MOBS[SOMEDAY]["Hp"]:,} HP',
                     f'for {number(".Stones", TARRY)} Standstill Tempering Stones'):
            self.assertIn(told, walk)
        for young in YOUNG:
            self.assertIn('| {} | {} | {} |'.format(*(MOBS[young + age]['Name'] for age in range(3))), walk)
        levels = re.search(r'level (\d+) \| Grown, level (\d+) \| Old, level (\d+)', walk).groups()
        self.assertEqual([MOBS[YOUNG[0] + age]['Level'] for age in range(3)], list(map(int, levels)))
        for who in ('First Rain#bk0', 'First Rain#bk1', 'First Rain#bk2', 'Flowerpot#bk', 'The Wheel#bk'):
            self.assertIn('{}, {}'.format(*THINGS[who]), walk)

    def test_guides_should_give_the_engines_numbers_when_given_the_pages(self):
        guide, camp = page('guides/standstill'), page('guides/camp')
        rule = {name: int(value) for name, value in re.findall(r'(AGE_\w+) = (\d+);', AGE)}
        for told in (f'in the gold for {rule["AGE_AFTER"] // 1000} seconds grows up',
                     f'stands still for {rule["AGE_PAUSE"] // 1000} seconds when it changes',
                     f'takes {rule["AGE_TAKES"]}% of your HP and gives you {rule["AGE_GIVES"]}% of your SP',
                     f'never takes your last {rule["AGE_LEAST_HP"]}%', f'from level {number("$@BackLevel", QUAY)}',
                     f'that burns for {number(".BurnFor", STILL)} seconds',
                     f'exactly {number("$@SeedDays", STORY)} days old', f'At {number(".Half", FIGHT)}% HP',
                     f'for {number(".Wades", FIGHT)} seconds. That makes it grown again for '
                     f'{number(".YoungFor", FIGHT)} seconds'):
            self.assertIn(told, guide)
        self.assertEqual(number('$@SpillRest', SPILL), 3600)    # "once an hour"
        self.assertIn(f"there's a {number('.@older', MEALS)}% chance it grows an age older", camp)


if __name__ == '__main__':
    unittest.main()
