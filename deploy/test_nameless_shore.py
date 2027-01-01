"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, places  # noqa: E402

MAP = 'a4_shore'
SCRIPT = (ROOT / 'npc/custom/nameless_shore.txt').read_text(encoding='utf-8')
BLOWS = (ROOT / 'npc/custom/act4_blows.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
QUESTS = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/shore.md').read_text(encoding='utf-8'))
WALK = re.sub(r'\s+', ' ', (ROOT / 'portal/src/wiki/shore.md').read_text(encoding='utf-8'))
FERRY = 255, 215    # where the ferry puts players ashore
NPCS = places(MAP, SCRIPT)
# The spawn boxes: (x, y, half the width, half the height)
BOXES = [tuple(map(int, box.split(','))) for box in re.findall(rf'^{MAP},([1-9]\d*,\d+,\d+,\d+)\tmonster\t', ACT, re.M)]
NAMED = numbers('$@NameMob', SCRIPT)
BELL, DECK = NPCS["Ship's Bell"], (number('.DeckX', SCRIPT), number('.DeckY', SCRIPT))


def spots(name):
    return list(zip(numbers(f'.{name}X', SCRIPT), numbers(f'.{name}Y', SCRIPT), strict=True))


def apart(one, other):
    return max(abs(one[0] - other[0]), abs(one[1] - other[1]))


class PlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.steps = walk_steps(MAP, FERRY)

    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        self.assertEqual(len(NPCS), 29)
        everything = [*NPCS.values(), *spots('Ink'), *spots('Mast'), *spots('From'), *spots('To')]
        self.assertEqual([at for at in everything if at not in self.steps], [])

    def test_npcs_should_stand_clear_of_the_zones_when_they_arent_what_the_zone_is_for(self):
        # The sheets lie among the dead on purpose, the sea chests are for whoever looks, and Orla's yard is the Wives'.
        for who, at in NPCS.items():
            if 'Sheet' not in who and who not in ('Tide Box', 'Open Graves'):
                with self.subTest(who):
                    self.assertGreaterEqual(min(max(abs(at[0] - x) - w, abs(at[1] - y) - h) for x, y, w, h in BOXES),
                                            CLEAR)

    def test_inkmaw_should_have_room_for_its_arms_when_it_comes_up(self):
        for x, y in spots('Ink'):
            # F_BroodCall puts them within 3 cells
            around = [(i, j) for i in range(x - 3, x + 4) for j in range(y - 3, y + 4) if (i, j) in self.steps]
            self.assertGreater(len(around), 2 * number('.Arms', SCRIPT), (x, y))

    def test_masts_should_be_in_reach_when_the_deck_groans(self):
        # 3 seconds at normal walking speed are about 20 cells
        for start in (BELL, DECK, *NPCS_ON_DECK):
            steps = walk_steps(MAP, start)
            self.assertLessEqual(min(steps[mast] for mast in spots('Mast')) - 2, 18, start)

    def test_deckhands_should_pass_every_page_when_they_walk(self):
        # A page nobody watches is no trouble at all
        for k in range(3):
            page = NPCS[f'Manifest#ns{k}']
            self.assertLessEqual(min(apart(page, at) for at in spots('From') + spots('To')), number('.HandSees', SCRIPT))


NPCS_ON_DECK = [NPCS[f'Manifest#ns{k}'] for k in range(3)]


class NameTests(unittest.TestCase):
    def test_names_should_be_hidden_when_given_every_spawn_line_of_a_named_monster(self):
        lines = re.findall(rf'^{MAP},[^\t]*\tmonster\t([^\t]+)\t(\d+),', ACT, re.M)
        self.assertEqual({int(mob) for name, mob in lines if name == 'Nameless Dead'}, set(NAMED))
        self.assertEqual({int(mob) for name, mob in lines if int(mob) in NAMED and name != 'Nameless Dead'}, set())

    def test_every_sheet_should_be_used_once_when_given_any_character(self):
        # Without a common factor, the sheets are the same people in another order for each character
        step, people = map(int, re.search(r'\.@who = .+ \* (\d+) \+ getcharid\(0\)\) % (\d+);', SCRIPT).groups())
        self.assertEqual(sum(who.startswith('Sheet#') for who in NPCS), people)
        self.assertEqual(len({k * step % people for k in range(people)}), people)
        # Everybody up to the last number before the ghouls has a line of their own
        last = re.search(r'if \(\.@who > (\d+)\) \{', SCRIPT)[1]
        lines = re.search(r'setarray \.Under\$, (.+?);', SCRIPT, re.S)[1].split('",\n')
        self.assertEqual(len(lines), int(last) + 1)

    def test_bonuses_should_go_by_the_monsters_own_id_when_it_has_borrowed_a_look(self):
        engine = (ROOT / 'src/map/battle.cpp').read_text(encoding='utf-8')
        self.assertIn('t_class = tmd != nullptr ? tmd->mob_id : status_get_class(target);', engine)

    def test_questlog_should_give_each_mans_deed_when_given_the_scripts_names(self):
        names = re.search(r'setarray \.Name\$, ([^;]+);', SCRIPT)[1]
        for name in re.findall(r'"([^"]+)"', names):
            self.assertRegex(QUESTS, rf'"[^"]*{name}\. ')


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        blow = dict(zip(numbers('$@BlowMob', BLOWS), zip(*(numbers(f'$@Blow{name}', BLOWS)
                                                           for name in ('Reach', 'In', 'Hurt', 'Shape'))), strict=True))
        for mob in (31352, 31353, 31355):
            self.assertEqual(blow[mob][:2], (2, 1000))
        self.assertEqual((blow[31356][:2], blow[31354][1:4:2]), ((3, 1500), (1500, 3)))
        for text in (
                f'every {number(".SprayEvery", SCRIPT)} seconds it **swells**'.capitalize(),
                f'up to {number(".SprayReach", SCRIPT)} cells away: {number(".SprayHurt", SCRIPT)}% of your Max HP',
                f'makes Inkmaw take {number(".ArmHelps", SCRIPT)}% more damage',
                f'goes under for {number(".DiveFor", SCRIPT)} seconds',
                f'every {number(".HookEvery", SCRIPT)} seconds he swings it back',
                f'loses {number(".HookHurt", SCRIPT)}% of their Max HP and is pulled',
                f'he whistles every {number(".WhistleEvery", SCRIPT)} seconds',
                f'the deck groans every {number(".LurchEvery", SCRIPT)} seconds',
                f'loses {number(".LurchHurt", SCRIPT)}% of their Max HP.',
                'one is at {},{} and one at {},{}'.format(*(n for mast in spots('Mast') for n in mast)),
                f'nobody answers for {number("$@CrakeRestFor", SCRIPT) // 60} minutes, '
                'or until you scatter 15 Grave Rime',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_tell_the_four_men_apart_when_given_the_scripts_order(self):
        names = re.findall(r'"([^"]+)"', re.search(r'setarray \.Name\$, ([^;]+);', SCRIPT)[1])
        under = re.search(r'setarray \.Under\$, (.+?");', SCRIPT, re.S)[1]
        for name, sign in zip(names, ('red clay', 'three colors', 'Tooth marks', 'left hand'), strict=True):
            self.assertIn(sign, under)
            self.assertRegex(WALK, rf'\*\*{name}:\*\*[^*]*{sign.lower()}')


if __name__ == '__main__':
    unittest.main()
