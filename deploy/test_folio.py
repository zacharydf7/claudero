"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from test_clues import lines
from test_forge import number, numbers
from test_long_desk import strings
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
FOLIO, VACANCY, ACT, TOMBS = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                              for name in ('folio', 'vacancy', 'act6', 'tombs'))
HATS = {name: int(value) for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / 'src/map/hats.hpp').read_text(encoding='utf-8'))}
MAP = 'a6_folio'
ARRIVAL = (32, 300)
CLERK, OVERDUE, DOG_EAR, SPINEBITER, BOOKEND, REGISTRAR = range(31922, 31928)
BOOKS, FIGHT, PROOF, FINE, SALE = re.split(
    '//===== (?:The Registrar|Proof of Existence|Long Overdue|The Auction)', FOLIO[FOLIO.index('//===== The books'):])
WORK = VACANCY[VACANCY.index('//===== What lives here'):]
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
THINGS = places(MAP, FOLIO + ACT)
WINDOWS = [(x, number('.WinY', FIGHT)) for x in numbers('.WinX', FIGHT)]
OWNERS = ('Hem', 'Quarter To', 'Ticket', 'Hush')


def far(here, there):
    return max(abs(here[0] - there[0]), abs(here[1] - there[1]))


class FolioTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        # Books, the bell and the pile are part of the map, and players click them from beside them.
        self.assertEqual([who for who, (x, y) in THINGS.items()
                          if not any((x + i, y + j) in found for i in range(-4, 5) for j in range(-4, 5))], [])
        self.assertGreater(len(BOXES), 250)
        self.assertEqual([box for box in BOXES if box[:2] not in found], [])
        self.assertEqual([at for at in WINDOWS if at not in found], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who, (x, y) in THINGS.items():
            if who.startswith(('#ink', 'Open Book')):
                continue
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_books_should_each_have_something_living_in_them_when_given_the_map(self):
        cells = list(zip(numbers('.X', BOOKS), numbers('.Y', BOOKS)))
        biters = [box[:2] for box in BOXES if box[4] == SPINEBITER]
        self.assertEqual((len(cells), len(biters)), (24, 24))
        for i, at in enumerate(cells):
            self.assertEqual(sum(far(at, biter) <= 3 for biter in biters), 1, at)
            self.assertLessEqual(far(at, THINGS[f'Open Book#sb{i}']), 3)

    def test_bookends_should_stand_in_pairs_when_they_spawn(self):
        ends = [box for box in BOXES if box[4] == BOOKEND]
        self.assertGreater(len(ends), 20)
        for *at, wide, high, _, count in ends:
            self.assertEqual(count, 2, at)
            self.assertLessEqual(2 * max(wide, high), number('.Pair', WORK), at)

    def test_pile_should_have_clerks_who_see_it_when_nobody_has_led_them_away(self):
        self.assertGreaterEqual(sum(box[4] == CLERK and far(box, THINGS['Pile of Returns#a6']) <= number('.Sees', FINE)
                                    for box in BOXES), 2)

    def test_owners_should_each_have_a_quest_log_entry_when_they_have_put_it_in_writing(self):
        for i, owner in enumerate(OWNERS):
            self.assertIn(f'{owner}#bo{i}', THINGS)
            self.assertIn(owner, ' '.join(lines(97095 + i)))

    def test_fine_print_should_want_what_the_notices_say_when_he_asks(self):
        notices = strings('.Says$', FINE)
        for asked, (offers, right) in enumerate(zip(strings('.Offers$', FINE), numbers('.Right', FINE))):
            answers = [' '.join(offer.lower().split()[-2:]) for offer in offers.split(':')]
            clue = {'the book': 'open the book', "anybody's looking": 'always looking', 'wrote it': 'whoever wrote it'}
            self.assertIn(clue[answers[right - 1]], notices[asked].replace('you open', 'open'))

    def test_windows_should_be_a_run_apart_when_she_calls_the_farthest(self):
        """Nobody can stand at two of them, and seven seconds are enough to get from one end to the other."""
        for here, there in zip(WINDOWS, WINDOWS[1:]):
            self.assertGreater(far(here, there), 2 * number('.At', FIGHT))
        self.assertLess(far(WINDOWS[0], WINDOWS[-1]) * .15, 7)

    def test_hat_should_take_the_place_of_any_other_when_a_player_puts_it_on(self):
        """A status with a lower value doesn't replace a higher one, unless its entry says so."""
        [hat] = [entry for entry in yaml.safe_load((ROOT / 'db/import/status.yml').read_text(encoding='utf-8'))['Body']
                 if entry['Status'] == 'Hat']
        self.assertTrue(hat['Flags']['OverlapIgnoreLevel'])

    def test_quest_marks_should_come_back_when_a_player_comes_back_to_the_map(self):
        loads = PROOF[PROOF.index('OnPCLoadMapEvent:'):].partition('end;')[0]
        for marks in ('F_ProofMarks', 'F_OverdueMarks'):
            self.assertIn(f'callfunc "{marks}"', loads)

    def test_hats_should_have_a_rival_when_they_are_on_the_floor(self):
        """The guide and the walkthrough warn players of Dog-Ears."""
        self.assertTrue(MOBS[DOG_EAR]['Modes']['Looter'])

    def test_fine_should_be_paid_only_after_the_reward_when_a_player_pays_it(self):
        done = FINE[FINE.index('script	F_OverdueDone'):]
        self.assertLess(done.index('F_ChairReward'), done.index('Zeny -='))
        self.assertEqual(FINE.count('Zeny -='), 1)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/folio')
        [cost] = re.findall(rf'\.Cost{REGISTRAR}, 60821, (\d+)', TOMBS)
        [(delay, spread)] = [tuple(map(int, found)) for found in
                             re.findall(rf'\tboss_monster\t[^\t]+\t{REGISTRAR},1,(\d+),(\d+)', ACT)]
        nurse, crier = HATS['HAT_NURSES'] // 1000, HATS['HAT_CALLS'] // 1000
        lots = zip(numbers('.Worth', SALE), numbers('.Used', SALE))
        for told in (f'near it for {HATS["HAT_HEAL"]}%, every {nurse} seconds | {HATS["HAT_HEAL_WORN"]}% of your Max '
                     f'HP every {nurse} seconds | Heals whoever\'s hurt worst in your party '
                     f'for {HATS["HAT_HEAL_HIRED"]}%',
                     f'take {HATS["HAT_GUARD"]}% less | You take {HATS["HAT_GUARD_WORN"]}% less | Your party takes '
                     f'{HATS["HAT_GUARD_HIRED"]}% less',
                     f'over, every {crier} seconds | Calls one over, every {crier} seconds',
                     f'takes {HATS["HAT_BREATHLESS"]}% more damage for {HATS["HAT_BREATH"] // 1000} seconds',
                     f'sells another for {number(".Offer", FOLIO):,} zeny', f"that's {number('.Fine', FINE):,} zeny",
                     f'within {number(".Sees", FINE)} cells of you then',
                     f"A lot's sold {number('.Sold', SALE)} seconds after its last bid",
                     *(f'{worth // 100 * 20:,} | {worth // 100 * (130 if used else 105):,} |' for worth, used in lots),
                     f'bids {number(".Dibs", SALE)}% of what', f'goes to the next full {number(".Round", SALE):,}',
                     f'they hit {number(".Late", WORK)}% harder two seconds later, '
                     f'for {number(".LateFor", WORK) // 1000} seconds', f'up to {number(".Pair", WORK)} cells apart',
                     f'comes out for {number(".Out", BOOKS)} seconds when you get within '
                     f'{number(".Smells", BOOKS)} cells', f'goes back in for {number(".In", BOOKS)}',
                     f'takes {number(".Homeless", BOOKS) - 100}% more damage',
                     f'be within {number(".At", FIGHT)} cells of it 7 seconds later. You get '
                     f'{number(".Served", FIGHT)}% of your HP back. '
                     f'At any other place you lose {number(".Wrong", FIGHT)}%',
                     f'Get {number(".Stamp", FIGHT) + 1} cells away within 2 seconds. '
                     f'It takes {number(".Stamped", FIGHT)}%',
                     'At {}%, {}% and {}%'.format(*numbers('.Mark', FIGHT)),
                     f'within {HATS["HAT_BACK"] // 1000} seconds, or she puts it on again',
                     f'For {cost} Index Card her gravestone', f'{MOBS[REGISTRAR]["Hp"]:,} HP',
                     f'comes back {delay // 60000} to {(delay + spread) // 60000} minutes'):
            self.assertIn(told, walk)
        self.assertEqual(number('.Between', WORK), 50)
        for mob_id in range(CLERK, REGISTRAR + 1):
            self.assertIn('| {Name} | {Level} |'.format(**MOBS[mob_id]), walk)
        for who in ('Toggle#a6f', 'Second Hand#a6', 'Shush#a6', 'Fine Print#a6', 'Pile of Returns#a6', 'Bell#au',
                    'Going Once#au', 'Window 1#a6f', '#inkf0', '#inkf1', *(f'Notice#on{i}' for i in range(3)),
                    *(f'{owner}#bo{i}' for i, owner in enumerate(OWNERS))):
            self.assertIn('{}, {}'.format(*THINGS[who]), walk)

    def test_guide_should_give_the_scripts_numbers_when_given_the_page(self):
        guide = page('guides/vacancy')
        for told in (f'for {HATS["HAT_HEAL"]}% of its HP', f'Takes {HATS["HAT_GUARD"]}% off what hits',
                     f'sells another Job Offer for {number(".Offer", FOLIO):,} zeny',
                     f'followers hit {number(".Late", WORK)}% harder for {number(".LateFor", WORK) // 1000} seconds',
                     f'comes out for {number(".Out", BOOKS)} seconds',
                     f'takes {number(".Homeless", BOOKS) - 100}% more damage',
                     f'every {number(".Cycle", FIGHT)} seconds. Be within {number(".At", FIGHT)} cells of it '
                     f'7 seconds later, and you get {number(".Served", FIGHT)}% of your HP back',
                     f"who isn't loses {number('.Wrong', FIGHT)}%",
                     'at {}%, {}% and {}% HP'.format(*numbers('.Mark', FIGHT)),
                     f'higher for {number(".Sold", SALE)} seconds'):
            self.assertIn(told, guide)


if __name__ == '__main__':
    unittest.main()
