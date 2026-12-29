"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from test_forge import number, numbers
from test_loose_roots import places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/five_of_you.txt').read_text(encoding='utf-8')
MAP = 'a6_wind'
NPCS = places(MAP, SCRIPT)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
HEAP, OVER = MOBS[number('.Heap', SCRIPT)], MOBS[number('.Over', SCRIPT)]
BEAT = number('.Beat', SCRIPT) / 1000
FOES = list(zip(*(numbers(f'.Foe{name}', SCRIPT) for name in ('At', 'X', 'Y')), strict=True))
START, BRAKE, BOSS = ((number(f'.{name}X', SCRIPT), number(f'.{name}Y', SCRIPT)) for name in ('Start', 'Brake', 'Boss'))
KEYS = [(x, number('.KeyY', SCRIPT)) for x in numbers('.KeyX', SCRIPT)]


def apart(one, other):
    return max(abs(one[0] - other[0]), abs(one[1] - other[1]))


def spots(name):
    return list(zip(numbers(f'.{name}X', SCRIPT), numbers(f'.{name}Y', SCRIPT), strict=True))


class FiveOfYouTests(unittest.TestCase):
    def test_places_should_be_reachable_when_the_gate_is_open_and_the_heap_is_gone(self):
        found = reachable(MAP, START)
        listed = {'brake': BRAKE, 'boss': BOSS, **{f'key {spot}': spot for spot in KEYS},
                  **{f'creature {foe}': foe[1:] for foe in FOES}, **{f'seat {spot}': spot for spot in spots('Seat')},
                  **{who: spot for who, spot in NPCS.items() if spot != (1, 1)}}
        self.assertEqual([who for who, (x, y) in listed.items() if not any(
            (x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])

    def test_crew_should_have_an_npc_and_a_seat_when_the_run_is_full(self):
        most = number('.Most', SCRIPT)
        self.assertEqual([who for who in NPCS if '#fvs' in who], [f'Self#fvs{i}' for i in range(most)])
        self.assertEqual([NPCS[f'Self#fvs{i}'] for i in range(most)], spots('Seat'))
        self.assertEqual(len(re.search(r'setarray \.Nth\$, (.*?);', SCRIPT)[1].split(',')), most)

    def test_creatures_should_come_where_the_jobs_are_when_given_their_beats(self):
        self.assertLessEqual(len(FOES), 20)  # 'Kill has 20 places for each self
        [ratchets] = map(int, re.findall(r'\.@id = \.@k < (\d+) \? \.Ratchet : \.Ticker;', SCRIPT))
        for i, (beat, *spot) in enumerate(FOES):
            self.assertLess(beat, number('.Beats', SCRIPT))
            nearest = min(apart(spot, job) for job in (KEYS if i < ratchets else [BRAKE]))
            self.assertLessEqual(nearest, 8, FOES[i])

    def test_wrench_should_be_marked_on_the_side_it_hits_when_it_swings(self):
        marks = list(zip(*(map(int, re.search(rf'setarray \.Mark{axis}, (.*?);', SCRIPT)[1].split(','))
                           for axis in 'XY'), strict=True))
        self.assertEqual(len(re.findall(r'\t#fvm\d\t', SCRIPT)), len(marks))
        self.assertTrue(all(0 <= x <= number('.Arm', SCRIPT) >= abs(y) for x, y in marks))
        self.assertLess(number('.Warn', SCRIPT), number('.Swing', SCRIPT))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/five')
        for told in (f'{number(".Beats", SCRIPT) * BEAT:.0f} seconds until the bell',
                     f'level {OVER["Level"]} and has {OVER["Hp"]:,} HP', f'{OVER["Hp"] // 5:,} more for each person',
                     f'The Backlog has {HEAP["Hp"]:,}, and {HEAP["Hp"] // 5:,} more per person',
                     f'both keys at once for {number(".Turn", SCRIPT) * BEAT:.0f} seconds',
                     f'within {number(".Plate", SCRIPT)} cells of the middle of the plate',
                     f'{number(".With", SCRIPT)}% more damage for each of you near him** after the first, within '
                     f'{number(".Near", SCRIPT)} cells',
                     f'comes down every {number(".Swing", SCRIPT) * BEAT:.0f} seconds',
                     f'marked {number(".Warn", SCRIPT) * BEAT:.0f} seconds before',
                     f'you lose {number(".Hurt", SCRIPT)}%', f'at least {number(".Floor", SCRIPT):,} damage every {BEAT} seconds',
                     f'have {number(".Easier", SCRIPT)}% less HP, down to half'):
            self.assertIn(told, walk)
        self.assertEqual((number('.EasierMost', SCRIPT), number('.WithMost', SCRIPT)), (50, 100))
        opens = (ROOT / 'npc/custom/memory_instances.txt').read_text(encoding='utf-8')
        [level] = [lv for name, lv in zip(re.search(r'setarray \$@MemName\$, (.*?);', opens, re.S)[1].split(','),
                                          numbers('$@MemMinLv', opens), strict=True) if 'Five of You' in name]
        self.assertIn(f'You need level {level} and', walk)
        came = sorted({beat for beat, *_ in FOES if beat > 1})
        self.assertIn('after {}, {} and {} seconds'.format(*(round(beat * BEAT) for beat in came)), walk)
        for spot in (BRAKE, *KEYS, BOSS, NPCS['Oddny#fv'], NPCS['Gate#fvg1']):
            self.assertIn('{}, {}'.format(*spot), walk)

    def test_minutes_should_match_the_scripts_when_given_the_walkthroughs_table(self):
        [(few, most_two, least)] = re.findall(
            r"'Budget = \.@n == 1 \? (\d+) : \.@n > \.Most / (\d+) \? \.@n : max\((\d+), 2 \* \.@n\);", SCRIPT)
        half = number('.Most', SCRIPT) // int(most_two)
        rows = re.findall(r'^\| (\d+)(?: to \d+| or more)? \| ([^|]*) \| ([^|]* last one[^|]*) \|$',
                          (ROOT / 'portal/src/wiki/five.md').read_text(encoding='utf-8'), re.M)
        kept = {'Four': 4, 'Two': 2, 'One': 1, 'The first is the last one': 0}
        self.assertEqual([int(row[0]) for row in rows], [1, 2, 3, 4, half + 1])
        for first, room, minutes in rows:
            n = int(first)
            budget = int(few) if n == 1 else n if n > half else max(int(least), 2 * n)
            self.assertIn(room, (str(budget), f'{budget // n} for each player'))
            selves = 0
            while selves + 2 * n <= budget:
                selves += n
            self.assertEqual(selves // n, next(v for k, v in kept.items() if minutes.startswith(k)), first)
        # The minutes that are kept, by S_Last and in Oddny's dialog
        self.assertEqual(len(re.findall(r"'Selves \+ 2 \* \w+\(.*\) > 'Budget;", SCRIPT)), 2)


if __name__ == '__main__':
    unittest.main()
