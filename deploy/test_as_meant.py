"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import math
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))
from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import places  # noqa: E402
from test_raising_ground import page, spots  # noqa: E402
from test_supper import words  # noqa: E402

SCRIPT = (ROOT / 'npc/custom/as_meant.txt').read_text(encoding='utf-8')
MAPS, NAMES, RULES, SAYS = (words(name, SCRIPT) for name in ('Map', 'Name', 'Rule', 'Says'))
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
UNIQUES = {item['Id']: item['Name'] for item in yaml.safe_load(
    (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8'))['Body'] if 61796 <= item['Id'] <= 61807}
ENTER = {row['Enter']['Map']: (row['Name'], (row['Enter']['X'], row['Enter']['Y'])) for row in yaml.safe_load(
    (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8'))['Body'] if row.get('Enter', {}).get('Map') in MAPS}
FLOORS = {at: walk_steps(at, ENTER[at][1]) for at in MAPS}
GUIDE = page('guides/as-meant')
SITE = (ROOT / 'portal/src/asMeant.ts').read_text(encoding='utf-8')
DIAL = number('.DialX', SCRIPT), number('.DialY', SCRIPT)


def around(x, y, cells):
    """The cells that lightground lights."""
    return [(x + dx, y + dy) for dx in range(-cells, cells + 1) for dy in range(-cells, cells + 1)
            if dx * dx + dy * dy <= cells * (cells + 1)]


class AsMeantTests(unittest.TestCase):
    def test_rooms_should_belong_to_their_villain_when_a_drawing_goes_up(self):
        """F_MeantIn makes the run's name out of the villain's."""
        self.assertEqual([ENTER[at][0] for at in MAPS], [f'As Meant: {name}' for name in NAMES])
        self.assertEqual([MOBS[mob]['Name'] for mob in numbers('.Mob', SCRIPT)], NAMES)

    def test_places_should_be_reachable_when_coming_in(self):
        for at in MAPS:
            self.assertEqual([who for who, spot in places(at, SCRIPT).items()
                              if spot not in FLOORS[at] and spot != (1, 1)], [])

    def test_villains_should_leave_attacking_to_the_script_when_they_fight(self):
        for mob in numbers('.Mob', SCRIPT):
            self.assertNotIn('Ai', MOBS[mob])
            self.assertEqual({'Mvp', 'CanMove', 'NoRandomWalk'}, set(MOBS[mob]['Modes']))

    def test_lady_should_get_to_each_spot_when_she_walks_her_round(self):
        """unitwalk refuses ways that are too long, and ways that aren't straight sooner."""
        round_ = spots('.LadyX', '.LadyY', SCRIPT)
        self.assertEqual(len(round_), 16)
        for (ax, ay), (bx, by) in zip(round_, round_[1:] + round_[:1]):
            far = max(abs(bx - ax), abs(by - ay))
            self.assertLessEqual(far, 14)
            way = [(round(ax + (bx - ax) * k / far), round(ay + (by - ay) * k / far)) for k in range(far + 1)]
            self.assertEqual([spot for spot in way if spot not in FLOORS['a6_lady']], [])

    def test_dial_should_be_open_floor_when_an_hour_is_lit(self):
        blocked = [(x, y) for x in range(-16, 17) for y in range(-16, 17)
                   if x * x + y * y <= 256 and (DIAL[0] + x, DIAL[1] + y) not in FLOORS['a6_sunk']]
        self.assertEqual(blocked, [])

    def test_players_should_lose_hp_when_they_stand_past_the_dials_light(self):
        """Nothing else reaches them there, and the Sun King only goes to those on his dial."""
        [reach] = re.findall(r"lightground 'Boss, [^;]*?\"AsMeant\"\), (\d+),\s", SCRIPT)
        self.assertIn(f'return .@dx * .@dx + .@dy * .@dy <= {reach} * {int(reach) + 1};', SCRIPT)
        sun = SCRIPT.split('\nS_Sun:')[1].split('\nS_Hour:')[0]
        self.assertIn('callsub S_Outside;', sun)
        self.assertIn(".@here = Hp > 0 && .@on;", sun)

    def test_waves_should_be_within_reach_when_they_go_for_the_boats(self):
        """Somebody has to be able to stand in the way of one wherever it is, from the first half second to the last."""
        for lane in numbers('.Lane', SCRIPT):
            for y in range(75, 18, -3):
                self.assertTrue({(x, y + k) for x in range(lane - 4, lane + 5) for k in range(5)} & FLOORS['a6_tide'].keys(),
                                (lane, y))

    def test_area_attacks_should_leave_no_safe_spot_when_they_go_over_the_floor(self):
        """From both sides of the quay and both sets of strips in the hall, within 14 cells of the villain."""
        [(high, low)] = re.findall(r"for \(\.@y = (\d+); \.@y > (\d+); \.@y -= \.@apart\)", SCRIPT)
        [(first, last)] = re.findall(r"for \(\.@y = (\d+) \+ \.@apart \* rand\(2\); \.@y <= (\d+);", SCRIPT)
        [(east, west)] = re.findall(r"\.@east \? (\d+) \+ \.@x : (\d+) - \.@x", SCRIPT)
        for thick in (0, 1):
            swell = [(x, y) for k in range(0, 48, 9 + 2 * thick) for x in (int(east) + k, int(west) - k)
                     for y in range(int(high), int(low), -9 - 2 * thick)]
            apart = 7 + 2 * thick
            draft = [(x, y) for x in range(34, 100, apart) for y in range(int(first), int(last) + 1, apart)]
            for at, blows, cells in (('a6_tide', swell, 4 + thick), ('a6_list', draft, 3 + thick)):
                who = MAPS.index(at)
                bx, by = places(at, SCRIPT)[f'{NAMES[who]}#mt{who}']
                safe = [(x, y) for x, y in FLOORS[at] if max(abs(x - bx), abs(y - by)) <= 14
                        and not any(max(abs(x - px), abs(y - py)) <= cells for px, py in blows)]
                self.assertEqual(safe, [], (at, thick))

    def test_light_should_be_open_floor_when_the_pale_king_calls_somebody_into_it(self):
        [(x, y, cells)] = re.findall(r"lightground 'Boss, (66), (\d+), (\d+);", SCRIPT)
        lit = around(int(x), int(y), int(cells))
        self.assertEqual([spot for spot in lit if spot not in FLOORS['a6_list']], [])
        self.assertIn(f'unitslide .@aid, {x}, {y};', SCRIPT)

    def test_signs_should_be_apart_and_open_when_the_queen_asks(self):
        signs = spots('.SignX', '.SignY', SCRIPT)
        for k, (x, y) in enumerate(signs):
            on = {(x + dx, y + dy) for dx in range(-5, 6) for dy in range(-5, 6)}
            self.assertEqual([spot for spot in on if spot not in FLOORS['a6_knock']], [])
            self.assertEqual([other for other in signs[:k] if max(abs(other[0] - x), abs(other[1] - y)) <= 10], [])

    def test_safe_spots_should_be_open_floor_when_the_queen_comes_down(self):
        [(ax, bx), (ay, by)] = re.findall(r"'Light[XY] = rand\((\d+), (\d+)\);", SCRIPT)
        for x in range(int(ax), int(bx) + 1):
            for y in range(int(ay), int(by) + 1):
                self.assertEqual([spot for spot in around(x, y, 3) if spot not in FLOORS['a6_knock']], [], (x, y))

    def test_first_safe_spot_should_be_near_the_sign_when_the_queen_has_been_answered(self):
        """S_Spot goes at most 18 cells from the last one, so the first has to go from where the players just stood."""
        chosen = SCRIPT.split('\nS_Chosen:')[1].split('\n\treturn;')[0]
        for axis in 'XY':
            self.assertIn(f"'Light{axis} = callfunc(\"F_MeantIs\", \"Sign{axis}\", .@pick);", chosen)

    def test_marks_should_go_when_the_villain_who_made_them_is_beaten(self):
        [blow] = re.findall(r'strikeground ([^;]+);', SCRIPT.split('\tF_MeantBlow\t')[1].split('\n}')[0])
        self.assertEqual(blow.split(',')[-1].strip(), "'Boss")

    def test_hours_should_go_around_clockwise_when_they_are_worked_out(self):
        for kind, first in (('Hour', 0), ('Line', 15)):
            for axis, along in (('X', math.sin), ('Y', math.cos)):
                [listed] = re.findall(rf'setarray \.{kind}{axis}, ([-\d, ]+);', SCRIPT)
                self.assertEqual([int(n) for n in listed.split(',')],
                                 [round(1000 * along(math.radians(first + 30 * i))) for i in range(12)])

    def test_rules_should_leave_three_to_pick_from_when_the_last_one_is_chosen(self):
        self.assertEqual(len(RULES), len(SAYS))
        self.assertGreaterEqual(len(RULES) - (number('.Heats', SCRIPT) - 2), 3)

    def test_first_rule_should_be_on_offer_when_it_is_next_on_the_pile(self):
        """It's rule 0, and getarraysize doesn't count a 0 at the end of an array."""
        ask = SCRIPT.split('\tF_MeantAsk\t')[1].split('\n}')[0]
        self.assertNotIn('getarraysize(.@offer)', ask)

    def test_practice_should_pay_nothing_when_it_is_won(self):
        won = SCRIPT.split('\nOnWon:')[1].split('\n}')[0]
        self.assertIn("if (!'Practice)\n\t\t$MeantWon", won)
        self.assertRegex(won.split('callfunc "F_MeantPays"')[0], r"if \('Practice\)\n\t\tend;")
        # The kill itself pays nothing either: no kill hooks, no EXP and no drops.
        begin = SCRIPT.split('\nOnBegin:')[1].split('\nOnTimer250:')[0]
        self.assertIn("setunitdata 'Boss, UMOB_KILLEVENT, !'Practice;", begin)
        self.assertIn("setunitdata 'Boss, UMOB_EXPRATE, 'Practice ? 0 : ", begin)
        self.assertIn("if ('Practice)\n\t\tsetunitdata 'Boss, UMOB_DROPRATE, 0;", begin)
        self.assertIn(""".@mob, 2, 'Practice ? 'Npc$ + "::OnNoReward" : "";""", SCRIPT)

    def test_fight_should_have_no_loop_limit_when_it_draws_a_hundred_marks_at_once(self):
        self.assertIn('freeloop(1);', SCRIPT.split('\nOnTimer250:')[1].split('callsub')[0])

    def test_guide_should_list_every_rule_when_it_explains_the_heats(self):
        self.assertEqual([rule for rule in RULES if f'| {rule} | ' not in GUIDE], [])
        self.assertIn(f"Each heat above the first adds {number('.HeatHp', SCRIPT)}% HP, "
                      f"{number('.HeatHurt', SCRIPT)}% damage and a rule", GUIDE)

    def test_site_should_know_each_drawings_unique_when_it_counts_toward_it(self):
        own = [UNIQUES[item] for item in numbers('.Unique', SCRIPT)]
        self.assertEqual(re.findall(r'\["the (.+?)", "(.+?)"\]', SITE),
                         [(name.removeprefix('The '), unique) for name, unique in zip(NAMES, own)])
        [certain], [heats] = re.findall(r'CERTAIN = (\d+)', SITE), re.findall(r'HEATS = (\d+)', SITE)
        self.assertIn(f'#MeantFill[.@who] >= {certain}', SCRIPT)
        self.assertEqual(int(heats), number('.Heats', SCRIPT))

    def test_uniques_should_be_the_regions_bosses_when_one_is_left(self):
        drops = {drop['Item'] for mob in (31964, 31973, 31983, 31989, 31996) for drop in MOBS[mob]['Drops']}
        for item in numbers('.Region', SCRIPT):
            self.assertIn(re.sub(r"[' -]", lambda m: '' if m[0] == "'" else '_', UNIQUES[item]), drops)


if __name__ == '__main__':
    unittest.main()
