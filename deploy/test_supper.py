"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))
from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import places  # noqa: E402
from test_raising_ground import page, spots  # noqa: E402

SCRIPT = (ROOT / 'npc/custom/supper.txt').read_text(encoding='utf-8')
MAP = 'a6_table'
NPCS = places(MAP, SCRIPT)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOSS = MOBS[number('.Boss', SCRIPT)]
ENTER = next(instance['Enter'] for instance in yaml.safe_load(
    (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8'))['Body'] if instance['Enter']['Map'] == MAP)
TICK = number('.Tick', SCRIPT) / 1000
WIKI = page('wiki/supper')
SEATS = spots('.SeatX', '.SeatY', SCRIPT)
WANTS = list(zip(numbers('.SeatX', SCRIPT), numbers('.WantY', SCRIPT)))
WAYS = list(zip(spots('.WayX', '.WayY', SCRIPT), spots('.InX', '.InY', SCRIPT)))
MIDDLE, END = (number('.MidX', SCRIPT), number('.MidY', SCRIPT)), number('.End', SCRIPT)
FLOOR, HALF = (number('.FloorX', SCRIPT), number('.FloorY', SCRIPT)), number('.Half', SCRIPT)


def words(name, script=SCRIPT):
    """A list of texts in the script. Each text can be in several pieces."""
    listed = re.search(rf'setarray \.{name}\$(?:\[\d+\])?,\s(.*?);\n', script, re.S)[1]
    return re.findall(r'"((?:[^"\\]|\\.)*)"', re.sub(r'"\s*\+\s*"', '', listed))


def pairs(name):
    return [divmod(int(n), 100) for n in re.search(rf'setarray \.{name}, ([\d, ]+);', SCRIPT)[1].split(',')]


WHO, THE, KINDS = words('Who'), words('The'), numbers('.Kind[0]', SCRIPT)


@lru_cache(None)
def steps_from(spot):
    return walk_steps(MAP, spot)


def apart(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


COPIED = ('} else if (distance(.@x, 0, .MidX, 0) >= .End - 2) {', 'if (distance(0, .@y, 0, .@ty) > 3)\n\t\t\t.@tx = .@x;',
          '} else if ((.@y > .MidY) != (.@ty > .MidY)) {', '.@tx = .@x < .MidX ? .MidX - .End : .MidX + .End;',
          '.@ty = .MidY;',
          ".@step = 8 - 'Stood[.@i] % 8;", 'if (.@far > .@step) {',
          '.@tx = .@x + (.@tx - .@x) * .@step / .@far;', '.@ty = .@y + (.@ty - .@y) * .@step / .@far;')


def leg(at, to):
    """S_Walk's next cell for a creature that has come out onto the green, as COPIED says it."""
    if abs(at[0] - MIDDLE[0]) >= END - 2:
        to = (at[0] if abs(at[1] - to[1]) > 3 else to[0]), to[1]
    elif (at[1] > MIDDLE[1]) != (to[1] > MIDDLE[1]):
        to = MIDDLE[0] + (END if at[0] >= MIDDLE[0] else -END), MIDDLE[1]
    far = apart(at, to)
    if far > 8:
        to = tuple(a + int((b - a) * 8 / far) for a, b in zip(at, to))
    return to


def arrives(at, to, next_leg=leg):
    """Whether those legs get a creature within two cells of the plate. No monster walks over 14 steps at once."""
    for _ in range(20):
        if apart(at, to) <= 2:
            return True
        step = next_leg(at, to)
        if steps_from(at).get(step, 99) > 14:
            return False
        at = step
    return False


def straight(at, to):
    far = max(8, apart(at, to))
    return tuple(a + int((b - a) * 8 / far) for a, b in zip(at, to))


class SupperTests(unittest.TestCase):
    def test_places_should_be_reachable_when_walking_in(self):
        """Nobody stands on the table, so its guests only have to be within a click of somebody on the grass."""
        reached = walk_steps(MAP, (ENTER['X'], ENTER['Y']))
        listed = [spot for who, spot in NPCS.items() if not re.search(r'#tw\d+$|#twq', who)] + WANTS + [FLOOR]
        self.assertEqual([spot for spot in listed if spot not in reached], [])
        self.assertEqual([seat for seat in SEATS if not any(apart(seat, spot) <= 3 for spot in reached)], [])

    def test_guests_should_be_npcs_when_named_in_the_lists(self):
        self.assertEqual([who for who in NPCS if re.search(r'#tw\d+$', who)],
                         [f'{who}#tw{i}' for i, who in enumerate(WHO)])
        self.assertEqual(re.sub(r'\bthe ', '', ', '.join(THE)), ', '.join(WHO))
        for name in ('About', 'Says', 'After'):
            self.assertEqual(len(words(name)), len(WHO), name)
        self.assertEqual(sorted(KINDS), sorted(2 * list(range(1, 9))))

    def test_reasons_should_name_both_guests_when_given_a_pair(self):
        for name in ('Foul', 'Fond'):
            listed, reasons = pairs(name), words(f'{name}Why')
            self.assertEqual(len(listed), len(reasons), name)
            for (one, other), why in zip(listed, reasons):
                self.assertLess(one, other)
                for guest in (one, other):
                    self.assertIn(WHO[guest].split()[-1], why)
        self.assertEqual(set(pairs('Foul')) & set(pairs('Fond')), set())

    def test_quarrels_should_be_enough_when_any_twelve_have_come(self):
        """OnInstanceInit puts one after another side by side, three times."""
        for name, needed in (('Foul', 3), ('Fond', 1)):
            for missing in combinations(range(len(WHO)), len(WHO) - len(SEATS)):
                self.assertGreaterEqual(sum(not set(pair) & set(missing) for pair in pairs(name)), needed)

    def test_creatures_should_not_eat_when_somebody_bothers_them(self):
        eats = SCRIPT.index("++'Bite[.@i] < .Bite")
        for bothered in ('UMOB_TARGETID', 'UMOB_STOPPED', "UMOB_HP] < 'Life[.@i]"):
            self.assertLess(SCRIPT.index(bothered), eats, bothered)
        self.assertIn(""".@hurt = .@mob[UMOB_HP] < 'Life[.@i];
\t\t'Life[.@i] = .@mob[UMOB_HP];
\t\tif (.@mob[UMOB_TARGETID] || .@mob[UMOB_STOPPED] || .@hurt) {
\t\t\t'Bite[.@i] = 0;
\t\t\tcontinue;
""", SCRIPT)
        self.assertNotIn("unitwarp 'Foe", SCRIPT)    # one that's frozen or snared stays where it is

    def test_creatures_should_finish_a_step_when_they_are_slowed_down(self):
        """A step at an angle takes 1.4 times as long, and starts over when S_Walk sends them on, every other tick."""
        self.assertIn("'Stood[.@i] ? 'Stood[.@i] % 2 :", SCRIPT)
        for foe in numbers('.Foe', SCRIPT):
            self.assertLess(MOBS[foe]['WalkSpeed'] * 2 * 1.4 / 1000 + .1, 2 * TICK, MOBS[foe]['Name'])

    def test_creatures_should_get_to_every_plate_when_they_come_out_of_the_dark(self):
        for told in COPIED:
            self.assertIn(told, SCRIPT)
        for (x, y), out in WAYS:
            for spot in [(x + dx, y + dy) for dx in (-2, 2) for dy in (-2, 2)]:
                if spot in steps_from(out):
                    self.assertTrue(arrives(spot, out, straight), (spot, out))
            for plate in WANTS:
                self.assertTrue(arrives(out, plate), (out, plate))
        for plate, after in zip(WANTS, WANTS[1:] + WANTS[:1]):
            self.assertTrue(arrives(plate, after), (plate, after))

    def test_lanterns_should_stand_in_their_quarter_when_it_lights_up(self):
        for i in range(20):
            x, y = NPCS[f'Lantern#twq{i}']
            self.assertEqual((x >= FLOOR[0]) + 2 * (y < FLOOR[1]), i // 5, i)
            self.assertLessEqual(apart((x, y), FLOOR), HALF)
        for note in range(1, 5):
            for way in 'ab':
                self.assertTrue((ROOT / f'client-patch/data/wav/supper_{note}{way}.wav').is_file())

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        does = dict(enumerate(words('Does'), 1))
        again = dict(enumerate(numbers('.Again[1]', SCRIPT), 1))
        for kind, told in ((1, "'Closest, 30;"), (2, ".SeatY['At], 7, 3000)"), (3, '.@reach = getarg(0) == 3 ? 5 : 9;'),
                           (4, '.@mob[UMOB_SPEED] * 2;'), (5, 'UMOB_DAMAGETAKEN, 150;'), (6, 'percentheal 8, 8;'),
                           (6, ".SeatX['At] - 12,")):
            self.assertIn(told, SCRIPT, does[kind])
        for kind, numbers_told in ((1, {again[1] * TICK, 30}), (2, {again[2] * TICK, 7, 3}), (3, {again[3] * TICK, 5}),
                                   (4, {9}), (5, {9, 50}), (6, {again[6] * TICK, 12, 8})):
            self.assertEqual({float(n) for n in re.findall(r'\d+', does[kind])}, numbers_told, does[kind])
        for kind, start in ((1, 'Throw things'), (2, 'Stop everything'), (3, 'Throw back'), (4, 'Slow down'),
                            (5, 'Make whatever'), (6, 'Give everybody'), (7, 'Smack'), (8, 'Pass the dish')):
            row = re.search(rf'\| ({start}[^|]*) \| ([^|]*) \|', WIKI)
            self.assertEqual(set(row[2].split(', ')), {who for who, is_kind in zip(WHO, KINDS) if is_kind == kind})
            self.assertEqual(set(re.findall(r'\d+', does[kind])), set(re.findall(r'\d+', row[1])), does[kind])
        for foe, many, food in zip(numbers('.Foe', SCRIPT), numbers('.Many', SCRIPT), words('Food')):
            self.assertRegex(WIKI, rf'\| The {food} \| {many} [^|]*{MOBS[foe]["Name"].split()[-1].rstrip("y")}')
        for text in (f'about {number(".Stay", SCRIPT) * TICK:.0f} seconds a seat',
                     f'argue about it for {number(".Row", SCRIPT) * TICK:.0f} seconds more',
                     f'Every {number(".Every", SCRIPT) * TICK:.0f} seconds, something comes',
                     f'stands at the plate for {number(".Bite", SCRIPT) * TICK:.0f} seconds',
                     f'at {FLOOR[0]}, {FLOOR[1]}. It\'s level {BOSS["Level"]} and has {BOSS["Hp"]:,} HP',
                     f'loses {number(".Hurt", SCRIPT)}% of their HP',
                     f'For {number(".Bow", SCRIPT) * TICK:.0f} seconds it takes {number(".Bowed", SCRIPT)}% more damage',
                     f'100% to {number(".Hands", SCRIPT) + 1}%',
                     f'{number(".Hands", SCRIPT)}% to {number(".Turned", SCRIPT) + 1}%',
                     f'up to {len(SEATS) * len(words("Food"))}%'):
            self.assertIn(text, WIKI)


if __name__ == '__main__':
    unittest.main()
