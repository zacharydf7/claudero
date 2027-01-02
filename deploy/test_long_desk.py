"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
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
DESK, VACANCY, ACT, TOMBS = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                             for name in ('long_desk', 'vacancy', 'act6', 'tombs'))
ENGINE = {name: int(value) for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', ''.join((ROOT / f'src/map/{name}.hpp').read_text(encoding='utf-8')
                                            for name in ('followed', 'ink')))}
MAP = 'a6_desk'
ARRIVAL = (366, 36)
ELEVENSES, BLOTTER, INKCAP, PAPERWEIGHT, TIGER, RUNNER = range(31916, 31922)
FIGHT, SIGNATURES = DESK.split('//===== The Front-Runner')[1].split('//===== Three Signatures')
WORK = VACANCY[VACANCY.index('//===== What lives here'):]
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)', ACT, re.M)]
THINGS = places(MAP, DESK + ACT)
PUDDLES = [at for who, at in THINGS.items() if who.startswith('#ink')]
ROUND = list(zip(numbers('.X', FIGHT), numbers('.Y', FIGHT)))


def strings(name, script=SIGNATURES):
    """What a script's array of texts says, one text each, without colors."""
    text = re.search(r'setarray %s,(.*?);\n' % re.escape(name), script, re.S)[1]
    text = re.sub(r'\^[0-9A-F]{6}', '', re.sub(r'"\s*\+\s*"', '', text))
    return [told.replace(r'\"', '"') for told in re.findall(r'"((?:\\"|[^"])*)"', text)]


class LongDeskTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        self.assertEqual([who for who, at in THINGS.items() if at not in found], [])
        self.assertGreater(len(BOXES), 100)
        self.assertEqual([box for box in BOXES if box[:2] not in found], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who, (x, y) in THINGS.items():
            if who.startswith('#ink'):
                continue
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_puddles_should_be_sixteen_and_near_the_monsters_when_given_the_map(self):
        self.assertEqual(len(PUDDLES), 16)
        for x, y in PUDDLES:
            self.assertGreaterEqual(sum(max(abs(x - box[0]), abs(y - box[1])) <= 24 for box in BOXES), 2, (x, y))

    def test_gods_should_have_a_crowd_to_call_when_they_spawn(self):
        gods = [box for box in BOXES if box[4] == ELEVENSES]
        self.assertGreater(len(gods), 20)
        for x, y, *_ in gods:
            self.assertGreaterEqual(sum(box[4] != ELEVENSES and max(abs(x - box[0]), abs(y - box[1]))
                                        <= ENGINE['FOLLOWED_CALL'] for box in BOXES), 3, (x, y))

    def test_front_runner_should_get_around_when_he_walks_from_point_to_point(self):
        found = reachable(MAP, ARRIVAL)
        [start] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        self.assertIn(tuple(map(int, start)), ROUND)
        self.assertEqual([at for at in ROUND if at not in found], [])
        for here, there in zip(ROUND, ROUND[1:] + ROUND[:1]):
            self.assertLessEqual(max(abs(here[0] - there[0]), abs(here[1] - there[1])), 14, (here, there))

    def test_signatures_should_need_the_right_thing_when_given_each_god(self):
        refusals, things = strings('.No$'), strings('$@DeskThing$')
        self.assertEqual(len(refusals), 3 * len(things))
        self.assertEqual([i for i, told in enumerate(refusals) if not told],
                         [god * len(things) + god for god in range(3)])
        self.assertEqual([THINGS.get(f'{thing}#dt{i}') is not None for i, thing in enumerate(things)], [True] * 7)

    def test_quest_log_should_have_an_entry_for_each_follower_when_one_has_said_something(self):
        for clue, god in enumerate(who for who in ('Nodd', 'Ajar', 'Tally') for _ in range(2)):
            self.assertIn(god, ' '.join(lines(97089 + clue)))
        self.assertEqual(len(strings('.Says$')), 6)

    def test_quest_log_should_give_the_scripts_numbers_when_given_position_vacant(self):
        crowd, lately = (number(name, VACANCY) for name in ('$@VacantCrowd', '$@VacantLately'))
        self.assertIn(f'at least {crowd} followers there. Followers that fell in the last {lately} seconds count, too',
                      ' '.join(lines(90615)))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/long-desk')
        [cost] = re.findall(rf'\.Cost{RUNNER}, 60812, (\d+)', TOMBS)
        [(delay, spread)] = [tuple(map(int, found)) for found in
                             re.findall(rf'\tboss_monster\t[^\t]+\t{RUNNER},1,(\d+),(\d+)', ACT)]
        wet, cut = (number(name, VACANCY) // 1000 for name in ('$@InkWet', '$@InkCut'))
        guard, heal, more, most = (ENGINE[f'FOLLOWED_{name}'] for name in ('GUARD', 'HEAL', 'EXP', 'MOST'))
        crowd = number('$@VacantCrowd', VACANCY)
        for told in (f'within {ENGINE["FOLLOWED_CELLS"]} cells of it. Up to five make a difference',
                     *(f'| {n} | {100 - n * guard}% | {n * heal}% | {100 + n * more}% |' for n in (3, most)),
                     f'trail you for {ENGINE["FOLLOWING_TIME"] // 1000} seconds then, and you hit '
                     f'{ENGINE["FOLLOWING_HARDER"]}% harder for each',
                     f'your boots are wet for {wet} seconds', f'For {cut} seconds nothing inside helps',
                     f"don't let it hold within {ENGINE['INK_SHED']} cells of them",
                     f'A ring with {number("$@VacantRing", VACANCY)} creatures in it',
                     f'at least {crowd} followers there',
                     f'fell in the last {number("$@VacantLately", VACANCY)} seconds count, too',
                     f'Everything within {number(".Sees", DESK)} cells', f'up to {number(".Mouths", DESK)} bites a second. '
                     f'The biscuit has {number(".Bites", DESK)}',
                     f'he takes {number(".Firm", FIGHT)}% damage, with one to nine 100%, and with nobody '
                     f'{number(".Alone", FIGHT)}%', f'get {number(".Hall", FIGHT) + 1} cells away from him',
                     f'takes {number(".Clapped", FIGHT)}% of your HP, and {number(".PerClap", FIGHT)}% more for each '
                     f'follower, up to {number(".Loudest", FIGHT)}%',
                     f"That's {number('.Rushed', FIGHT)}%, and {number('.PerRush', FIGHT)}% more for each follower",
                     f'he runs it himself, for {number(".Ran", FIGHT)}%',
                     'At {}% and {}%'.format(*numbers('.Mark', FIGHT)), f'For {cost} Biscuit Crumb his gravestone',
                     f'{MOBS[RUNNER]["Hp"]:,} HP', f'comes back {delay // 60000} to {(delay + spread) // 60000} minutes'):
            self.assertIn(told, walk)
        self.assertEqual((number('.Backed', FIGHT), number('.Brood', FIGHT), number('.PerRosette', FIGHT)), (10, 8, 5))
        self.assertEqual(MOBS[RUNNER]['Followers'], 20)
        for mob_id in range(ELEVENSES, RUNNER + 1):
            self.assertIn('| {Name} | {Level} |'.format(**MOBS[mob_id]), walk)
        for who in ('Nodd#dg0', 'Ajar#dg1', 'Tally#dg2', 'Manners#a6', 'The Last Biscuit#lb', 'Red Piece#lb',
                    'Smoked Lens#dt0', 'Key#dt1', 'Thimble#dt2'):
            self.assertIn('{}, {}'.format(*THINGS[who]), walk)

    def test_guide_should_give_the_scripts_numbers_when_given_the_page(self):
        guide = page('guides/vacancy')
        for told in (f'Each follower within {ENGINE["FOLLOWED_CELLS"]} cells** takes {ENGINE["FOLLOWED_GUARD"]}% off',
                     f'{ENGINE["FOLLOWED_HEAL"]}% of its HP back every second',
                     f'It gives {ENGINE["FOLLOWED_EXP"]}% more EXP', f'{ENGINE["FOLLOWING_HARDER"]}% harder for each one',
                     f'leave a line behind you for {number("$@InkWet", VACANCY) // 1000} seconds',
                     f'cut off for {number("$@InkCut", VACANCY) // 1000} seconds',
                     f'within {ENGINE["INK_SHED"]} cells of them',
                     f'shows it {("one", "two", "three")[number(".Lead", WORK) - 1]} seconds ahead',
                     f'its followers get {number(".Fed", WORK)}% of their HP back',
                     f'mark a spot from up to {number(".Reach", WORK)} cells away',
                     f'is blind for {number(".BlindFor", WORK) // 1000} seconds',
                     f'comes down hard on everything within {number(".Slam", WORK)} cells',
                     f'everything within {number(".Roar", WORK)} cells is so scared',
                     f'get {number(".Hall", FIGHT) + 1} cells away from him',
                     'At {}% and {}% HP'.format(*numbers('.Mark', FIGHT))):
            self.assertIn(told, guide)
