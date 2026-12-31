"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import Counter
from pathlib import Path

import yaml

from test_clues import lines
from test_folio import far
from test_forge import number, numbers
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
EVEN, REGION, ANCIENT, ACT, TOMBS = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                                     for name in ('evenfall', 'anvil', 'ancient', 'act6', 'tombs'))
SOURCE = {name: int(value) for file in ('struck', 'shadow', 'evening') for name, value in re.findall(
    r'constexpr \w+ (\w+) = (\d+);', (ROOT / f'src/map/{file}.hpp').read_text(encoding='utf-8'))}
MAP = 'a6_even'
ARRIVAL = (28, 190)
TURNSOLE, MARROW, DRAYMAN, SPROUT, NIGHTJAR, COCK = range(31959, 31965)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
THINGS = places(MAP, EVEN + ACT)
VILLAGERS = ('Bettany#ev', 'Mossop#ev', 'Rufus Tine#ev', 'Lettie#ev', 'Grandad Poole#ev')
SPAWNS = [(int(x), int(y), int(mob), int(n)) for x, y, mob, n in
          re.findall(rf'^{MAP},(\d+),(\d+),\d+,\d+\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
SHADE = [tuple(map(int, area)) for area in
         re.findall(r'shadeground strnpcinfo\(4\), (\d+), (\d+), (\d+), (\d+);', EVEN)]
FIGHT = EVEN[EVEN.index('//===== The Weathercock ='):]
KIDS = [*zip(numbers('$@KidX', EVEN), numbers('$@KidY', EVEN))]
WALK = 150    # an unhurried player's milliseconds for a cell


def shaded(at):
    return any(x0 <= at[0] <= x1 and y0 <= at[1] <= y1 for x0, y0, x1, y1 in SHADE)


class EvenfallTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, ARRIVAL)
        self.assertEqual([who for who, (x, y) in THINGS.items() if (x, y) != (1, 1)
                          and not any((x + i, y + j) in found for i in range(-2, 3) for j in range(-2, 3))], [])
        self.assertEqual([at for at in (*KIDS, *((x, y) for x, y, *_ in SPAWNS)) if at not in found], [])
        self.assertEqual([at for at in places('a6_camp', REGION).values() if at not in reachable('a6_camp', (22, 38))
                          and not any((at[0] + i, at[1] + j) in reachable('a6_camp', (22, 38))
                                      for i in (-1, 0, 1) for j in (-1, 0, 1))], [])

    def test_people_should_stand_clear_of_spawns_when_given_the_map(self):
        for who in (*VILLAGERS, 'Harbard#ev', 'Harbard#sun', 'Oil Can#ev', 'Lull#ev', 'Supper#ev', 'Waypoint#517'):
            self.assertGreater(min(far(THINGS[who], (x, y)) for x, y, *_ in SPAWNS), 4 + CLEAR, who)

    def test_packs_should_have_friends_for_a_blow_to_land_on_when_given_the_spawns(self):
        """A pack is what shares a cell, and the Hallmarked one of it (struck.cpp) has to have somebody to hit."""
        packs = Counter()
        for x, y, _, n in SPAWNS:
            packs[x, y] += n
        self.assertGreater(len(packs), 90)
        self.assertGreater(min(packs.values()), number('$@BlowHits', REGION))

    def test_shadows_should_be_there_to_use_when_given_who_lives_here(self):
        self.assertEqual({mob: MOBS[mob].get('Shadow') for mob in (TURNSOLE, MARROW, DRAYMAN, SPROUT, NIGHTJAR)},
                         {TURNSOLE: None, MARROW: 0, DRAYMAN: 5, SPROUT: None, NIGHTJAR: None})
        self.assertEqual([MOBS[mob].get('Evening') for mob in range(TURNSOLE, COCK + 1)],
                         ['Faces', None, None, 'Mends', 'Drops', 'Treads'])

    def test_smith_should_have_a_shadow_only_in_the_road_when_given_the_shade(self):
        self.assertTrue(shaded(THINGS['Harbard#ev']))
        x, y = THINGS['Harbard#sun']
        self.assertEqual([shaded((x + k, y)) for k in range(4)], [False] * 4)

    def test_children_should_have_shadows_to_stand_on_when_they_run_around(self):
        around = number('.Roams', EVEN)
        for x, y in KIDS:
            self.assertFalse(any(shaded((x + i, y + j)) for i in range(-around, around + 1)
                                 for j in range(-around, around + 1)), (x, y))

    def test_weathercock_should_have_shade_within_reach_when_he_comes_down(self):
        x, y = number('.X', FIGHT), number('.Y', FIGHT)
        self.assertFalse(shaded((x, y)))
        self.assertLess(min(far((x, y), (i, j)) for i in range(x - 24, x + 25) for j in range(y - 24, y + 25)
                            if shaded((i, j)) and (i, j) in reachable(MAP, ARRIVAL)), 15)

    def test_blows_should_be_avoidable_when_somebody_walks_out_at_once(self):
        for cells, warns in ((SOURCE['HALLMARK_CELLS'], SOURCE['HALLMARK_WARNS']),
                             (number('.Cells', FIGHT), number('.Warns', FIGHT)), (1, SOURCE['EVENING_DROP_WARNS'])):
            self.assertLess((cells + 1) * WALK * 1.5, warns)

    def test_quest_log_should_keep_what_each_of_them_said_when_a_player_has_asked(self):
        for k, who in enumerate((*VILLAGERS, 'Harbard#ev')):
            self.assertIn(f': {who.partition("#")[0]}', '\n'.join(re.findall(
                rf'QuestInfoList\[{97121 + k}\] = \{{\n\tTitle = "([^"]*)"',
                (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8').replace('\r\n', '\n'))))
            self.assertGreater(len(' '.join(lines(97121 + k))), 80, who)

    def test_marks_should_come_back_when_a_player_comes_back_to_the_map(self):
        loads = EVEN[EVEN.index('OnPCLoadMapEvent:'):].partition('\n}')[0]
        self.assertIn('callfunc "F_EvenMarks"', loads)
        self.assertIn('callfunc "F_EvenStands"', loads)

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/evenfall')
        [cost] = re.findall(rf'\.Cost{COCK}, 60847, (\d+)', TOMBS)
        [(delay, spread)] = [tuple(map(int, found)) for found in
                             re.findall(rf'\tboss_monster\t[^\t]+\t{COCK},1,(\d+),(\d+)', ACT)]
        for told in (f'At level {number(".Level", REGION)}, talk to',
                     f"It can't walk for up to {SOURCE['SHADOW_HOLDS'] // 1000} seconds",
                     f"you can't pin it again for {SOURCE['SHADOW_RESTS'] // 1000} seconds",
                     f"winds up every {SOURCE['HALLMARK_EVERY'] // 1000} seconds",
                     f"{SOURCE['HALLMARK_CELLS']} cells to each side", f"It takes {SOURCE['HALLMARK_HURTS']}% of your",
                     f"**Struck** for {SOURCE['STRUCK_LASTS'] // 1000} seconds",
                     f"gives {SOURCE['STRUCK_EXP']}% more EXP", f"gives it {SOURCE['EVENING_MEND']}% of its HP back",
                     f"holds you for {SOURCE['EVENING_HOLDS'] / 1000} seconds",
                     f'when you\'re within {number(".Sees", EVEN)} cells',
                     f'for {number(".@scraps", EVEN)} Scraps of Dusk',
                     f"everything within {SOURCE['SHADOW_EVENING']} cells", f"a boss with {MOBS[COCK]['Hp']:,} HP",
                     f'{delay // 60000} to {(delay + spread) // 60000} minutes after he falls',
                     f'For {cost} Scrap of Dusk his gravestone', 'above half his HP',
                     f'Every {number(".Turns", FIGHT)} seconds the wind',
                     f'up to {number(".Reach", FIGHT)} cells away', f'takes {number(".Hurts", FIGHT)}% of your Max HP',
                     f'At {number(".Falls", FIGHT)}% he comes down', f'Every {number(".Blows", FIGHT)} seconds he marks',
                     f'looks for it for {number(".Looks", FIGHT)} seconds',
                     f'once every {number(".Loses", FIGHT)} seconds',
                     f"**He takes {SOURCE['EVENING_BLIND_SIDE']}% more damage",
                     f'gives you {number(".@stones", REGION)} Anvil Tempering Stones for one'):
            self.assertIn(told, walk)
        for mob_id in range(TURNSOLE, COCK + 1):
            self.assertIn('| {Name} | {Level} |'.format(**MOBS[mob_id]), walk)
        for who in (*VILLAGERS, 'Harbard#ev', 'Harbard#sun', 'Oil Can#ev', 'Lull#ev', 'Waypoint#517'):
            self.assertIn('{}, {}'.format(*THINGS[who]), walk, who)
        for x, y in KIDS:
            self.assertIn(f'around {x}, {y}', walk)

    def test_guide_should_give_the_scripts_numbers_when_given_the_page(self):
        guide = page('guides/anvil')
        for told in (f'One in {number("$@AncientOdds", ANCIENT)} uniques that monsters of level '
                     f'{number("$@AncientLevel", ANCIENT)} and up drop is Ancient',
                     f"winds up every {SOURCE['HALLMARK_EVERY'] // 1000} seconds",
                     f"It takes {SOURCE['HALLMARK_HURTS']}% of your Max HP",
                     f"for {SOURCE['STRUCK_LASTS'] // 1000} seconds: no RES", f"gives {SOURCE['STRUCK_EXP']}% more EXP",
                     f"for up to {SOURCE['SHADOW_HOLDS'] // 1000} seconds",
                     f'for {number(".@scraps", EVEN)} Scraps of Dusk',
                     f"takes {SOURCE['EVENING_BLIND_SIDE']}% more damage from behind",
                     f'once you\'re level {number(".Level", REGION)} and have finished The Pen'):
            self.assertIn(told, guide)


if __name__ == '__main__':
    unittest.main()
