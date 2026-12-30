"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

import yaml

from test_clues import lines
from test_folio import far
from test_forge import number, numbers
from test_long_desk import strings
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
INK, ACT, TOMBS, MEALS = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                          for name in ('inkwell', 'act6', 'tombs', 'meals'))
SOURCE = {name: int(value) for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / 'src/map/motions.hpp').read_text(encoding='utf-8'))}
MAP = 'a6_ink'
ARRIVAL = (120, 35)
AYE, NAY, WHIP, ABSTENTION, SERGEANT, SISTER, QUORUM = range(31940, 31947)
MOTIONS, CLOAKROOM, HEADS, BOARD, FIGHT, PEN = re.split(
    '//===== (?:The Cloakroom|Counting Heads|The Board|The Quorum|The Pen) =', INK)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
THINGS = places(MAP, INK + ACT)
SISTERS = strings('$@InkSister$', MOTIONS)
SPAWNS = [(int(x), int(y), int(mob), int(n)) for x, y, mob, n in
          re.findall(rf'^{MAP},(\d+),(\d+),\d+,\d+\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
WALK = SOURCE['MOTION_WALK'] / 1000
AWAY = 14    # how far from a sister somebody who shoots at her stands


def left(today, order):
    """How many motions the last sister has been left when the others fall in this order: whoever falls leaves hers to
    the closest one still there on either side."""
    there = [*range(7)]
    count = 0
    for who in order:
        at = there.index(who)
        count += today in (there[at - 1], there[(at + 1) % len(there)])
        there.remove(who)
    return count


class InkwellTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        self.assertEqual([who for who, (x, y) in THINGS.items() if (x, y) != (1, 1)
                          and not any((x + i, y + j) in found for i in range(-2, 3) for j in range(-2, 3))], [])
        seats = zip(numbers('.SX', FIGHT), numbers('.SY', FIGHT))
        self.assertEqual([at for at in (*seats, *((x, y) for x, y, *_ in SPAWNS)) if at not in found], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who in ('Point of Order#a6', 'Small Print#a6', 'After You#a6', 'Toggle#a6i', 'Waypoint#516',
                    *(f'{name}#si{k}::InkSister{k}' for k, name in enumerate(SISTERS))):
            self.assertGreater(min(far(THINGS[who], (x, y)) for x, y, *_ in SPAWNS), 4 + CLEAR, who)

    def test_votes_should_hang_by_a_thread_when_nobody_has_been_beaten(self):
        count = Counter()
        for *_, mob, n in SPAWNS:
            count[mob] += n
        self.assertEqual(count[AYE], count[NAY])
        self.assertGreater(count[AYE], 50)
        self.assertEqual([MOBS[mob].get('Votes') for mob in range(AYE, QUORUM + 1)],
                         ['Aye', 'Nay', 'Whip', 'Abstain', None, None, None])

    def test_motions_should_each_have_a_sister_and_a_rule_when_given_the_seven(self):
        bits = re.search(r'setarray \$@InkBit,([^;]*);', MOTIONS)[1].replace('\n', ' ').split(',')
        rules = re.findall(r'(MOTION_\w+) = \d+,', (ROOT / 'src/map/motions.hpp').read_text(encoding='utf-8'))
        self.assertEqual([bit.strip() for bit in bits], rules)
        moved = strings('$@InkMotion$', MOTIONS)
        self.assertEqual([len(moved), len(strings('$@InkHolds$', MOTIONS)), len(SISTERS)], [7, 7, 7])
        options = re.search(r'\.@k = select\(("That the first blow.*?)\);', MOTIONS, re.S)[1]
        self.assertEqual([option.lower() for option in ''.join(re.findall(r'"([^"]*)"', options)).split(':')[:-1]],
                         moved[1:5])    # so that the option's number is its place in $@InkBit

    def test_promises_should_have_four_ways_when_some_want_the_opposite(self):
        """Lauga is in all of them, and nobody who has listened to all seven can get stuck, since a promise can be taken
        back."""
        pairs = [*zip(numbers('.PairA', HEADS), numbers('.PairB', HEADS))]
        self.assertEqual(len(strings('.Clash$', HEADS)), len(pairs))
        needs = number('$@InkHeads', HEADS)
        ways = [{SISTERS[k] for k in four} for four in combinations(range(7), needs)
                if not any({*pair} <= {*four} for pair in pairs)]
        self.assertEqual(len(ways), 4)
        self.assertTrue(all('Lauga' in way for way in ways))
        walk = page('wiki/inkwell')
        for way in ways:
            others = [name for name in SISTERS if name in way and name != 'Lauga']
            self.assertTrue(any(f'- Lauga, {a}, {b} and {c}.' in walk for a, b, c in permutations(others)), way)

    def test_deeds_should_belong_to_one_sister_each_when_given_what_they_want(self):
        masks = [eval(mask) for mask in re.search(r'setarray \.Mask,([^;]*);', HEADS)[1].split(',')]
        self.assertEqual(sum(masks), (1 << 17) - 1)    # so no two of them share a bit
        done = Counter()
        for sister, bit in re.findall(r'"F_InkDeed", (\d), ([^,]+),', INK):
            base, _, shift = bit.partition(' << ')
            spots = {5: r'#sk\d', 4: r'#ln\d', 1: r'#bn\d', 2: r'#lb\d'}
            for k in ([int(shift)] if shift != '.@k' else
                      range(sum(re.search(spots[int(sister)], name) is not None for name in THINGS))):
                done[int(sister)] |= int(base) << k
        for sister, bit in re.findall(r'"F_InkBeat", (\d), "\w+", \$@\w+, 1 << (\d+)', INK):
            done[int(sister)] |= 1 << int(bit)
        self.assertEqual([done[k] for k in range(7)], masks)

    def test_quest_log_should_say_who_cannot_stand_whom_when_a_player_has_listened(self):
        """Each of the pairs is in the notes of at least one of the two."""
        for a, b in zip(numbers('.PairA', HEADS), numbers('.PairB', HEADS)):
            notes = [' '.join(lines(97114 + k)) for k in (a, b)]
            self.assertTrue(SISTERS[b] in notes[0] or SISTERS[a] in notes[1], (SISTERS[a], SISTERS[b]))
        self.assertRegex(CLOAKROOM, r'completequest 90620;(?:\n\t[^\n]*)*?\n\tfor \(\.@k = 97114; \.@k <= 97120; '
                                    r'\.@k\+\+\)\n\t\tcallfunc "F_ClueNotes", \.@k, false;')

    def test_quest_marks_should_come_back_when_a_player_comes_back_to_the_map(self):
        loads = CLOAKROOM[CLOAKROOM.index('OnPCLoadMapEvent:'):].partition('end;')[0]
        self.assertIn('callfunc "F_HeadMarks"', loads)
        self.assertIn('cloakoffnpcself "Toggle#a6p"', loads)

    def test_last_sister_should_be_left_two_motions_at_least_when_the_two_beside_her_go_last(self):
        for today in range(7):
            beside = {(today - 1) % 7, (today + 1) % 7}
            others = [k for k in range(7) if k != today]
            fewest = [order for order in permutations(others) if left(today, order) == 2]
            self.assertEqual(min(left(today, order) for order in permutations(others)), 2)
            self.assertEqual({order for order in permutations(others) if {*order[-2:]} == beside}, {*fewest})
        self.assertIn('.@more = max(0, 4 - .@left);', FIGHT)

    def test_quorums_attacks_should_be_avoidable_when_nobody_may_run(self):
        """How far somebody has to walk, at the pace that Mona's motion leaves them, before each of them lands."""
        lead = numbers('.Lead', FIGHT)
        # Tyra's line reaches a cell to either side of it, and Friga's spot can be on her far side.
        for sister, cells in ((0, number('.Yawn', FIGHT) + 1), (1, 2), (2, number('.Letter', FIGHT) + 1),
                              (3, number('.Jump', FIGHT) + 1),
                              (4, AWAY + number('.Away', FIGHT) - number('.Held', FIGHT)),
                              (5, AWAY - number('.Dry', FIGHT))):
            self.assertLess(cells * WALK, lead[sister], SISTERS[sister])
        self.assertLess(max(lead), number('.Cycle', FIGHT))

    def test_sunday_best_should_say_what_each_day_gives_when_given_its_text(self):
        body = re.search(r'F_DaysBlessing\t\{(.*?)\n\}', MOTIONS, re.S)[1]
        gives = {int(day): value for value, day in re.findall(r'bonus \w+,-?(\d+) \* \.@size\[(\d)\]', body)}
        spec = (ROOT / 'deploy/uniques/spec.py').read_text(encoding='utf-8')
        said = re.findall(r"'((?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day): ([^']*)'", spec)
        self.assertEqual([day for day, _ in said], ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday',
                                                    'Sunday'])
        for k, (day, text) in enumerate(said, 1):
            self.assertEqual({*re.findall(r'\d+', text)}, {gives[k]}, day)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/inkwell')
        [cost] = re.findall(rf'\.Cost{QUORUM}, 60836, (\d+)', TOMBS)
        [(delay, spread)] = [tuple(map(int, found)) for found in
                             re.findall(rf'\tboss_monster\t[^\t]+\t{QUORUM},1,(\d+),(\d+)', ACT)]
        for told in (f'You have {number(".Vote", MOTIONS)} seconds, and then the votes are counted',
                     f"You attack {SOURCE['MOTION_ASPD']}% faster",
                     f"Every hit does {SOURCE['MOTION_HARDER']}% more damage",
                     f"hasn't moved for {SOURCE['MOTION_STANDS']} seconds loses {SOURCE['MOTION_COSTS']}% of their Max "
                     f"HP a second, until they've got {SOURCE['MOTION_PLAYER_KEEPS']}% left. Monsters stop losing HP at "
                     f"{SOURCE['MOTION_MONSTER_KEEPS']}%", f"Monsters drop {SOURCE['MOTION_MORE']}% more often",
                     f"everybody within {SOURCE['MOTION_WHIP_CELLS']} cells votes with it",
                     f"neither does anybody within {SOURCE['MOTION_ABSTAIN_CELLS']} cells of it",
                     f"has {SOURCE['MOTION_ELITE_VOTES']} votes", f"if it's at least {number('.Loud', MOTIONS)}",
                     f'for {number(".Ballots", BOARD)} Folded Ballots',
                     f'Up to {number(".Most", BOARD)} can wait there',
                     f'makes one out of {number(".Ballots", CLOAKROOM)} Folded Ballots',
                     f"up to {MOBS[WHIP]['Followers']} followers gather around it",
                     f'from {number("$@InkSergeants", HEADS)} Sergeants-at-Arms',
                     f'and then {number("$@InkNays", HEADS)} Nays beaten',
                     f'{MOBS[SISTER]["Hp"]:,} HP, and the last has {MOBS[QUORUM]["Hp"]:,}',
                     f'{delay // 60000} to {(delay + spread) // 60000} minutes after it falls',
                     f'for {cost} Folded Ballots at its gravestone',
                     f"If you don't hit anybody for {number('.WaitFor', FIGHT)} seconds",
                     f'hit {number(".Harder", FIGHT)}% harder and take {number(".Tougher", FIGHT)}% less damage',
                     f'Every {number(".Cycle", FIGHT)} seconds',
                     f'within {number(".Yawn", FIGHT)} cells of her loses {number(".Yawned", FIGHT)}% of their Max HP',
                     f'It marks the floor first, and costs {number(".Struck", FIGHT)}%',
                     f'Get {number(".Letter", FIGHT) + 1} cells away, or they cost {number(".Lettered", FIGHT)}%',
                     f'Get {number(".Jump", FIGHT) + 1} cells away, or it costs {number(".Jumped", FIGHT)}%',
                     f'Somebody has to stand within {number(".Held", FIGHT)} cells of it',
                     # Her own motion doubles that heal
                     f'{numbers(".Lead", FIGHT)[4]} seconds later, or she gets {2 * number(".Heals", FIGHT)}% of her '
                     'HP back',
                     f"who isn't within {number('.Dry', FIGHT)} cells of her loses {number('.Soaked', FIGHT)}%",
                     f'It costs {number(".Shone", FIGHT)}% and blinds you'):
            self.assertIn(told, walk)
        for mob_id in (AYE, NAY, WHIP, ABSTENTION, SERGEANT, QUORUM):
            self.assertIn('| {Name} | {Level} |'.format(**MOBS[mob_id]), walk)
        for who, at in THINGS.items():
            if re.search(r'#(?:si|sk|ln\d|bn|lb)|Board|The Bell|The Pen|Small Print|After You|Toggle#a6p|Waypoint', who):
                self.assertIn('{}, {}'.format(*at), walk, who)

    def test_guides_should_give_the_scripts_numbers_when_given_the_pages(self):
        guide = page('guides/vacancy')
        for told in (f'and {number(".Vote", MOTIONS)} seconds later', f"attack {SOURCE['MOTION_ASPD']}% faster",
                     f"{SOURCE['MOTION_HARDER']}% more damage, both ways",
                     f"after {SOURCE['MOTION_STANDS']} seconds in one place you lose {SOURCE['MOTION_COSTS']}%",
                     f"drop {SOURCE['MOTION_MORE']}% more often", f"within {SOURCE['MOTION_WHIP_CELLS']} cells vote",
                     f"has {SOURCE['MOTION_ELITE_VOTES']} votes", f'for {number(".Ballots", BOARD)} Folded Ballots',
                     f'makes one out of {number(".Ballots", CLOAKROOM)} Folded Ballots'):
            self.assertIn(told, guide)
        votes = number('.Lunch', BOARD)
        self.assertIn(f'starts with {votes} votes for it', page('guides/camp'))
        self.assertIn(f'"{votes} votes for whatever you bring to the Board', MEALS)


if __name__ == '__main__':
    unittest.main()
