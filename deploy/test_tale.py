"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import Counter
from pathlib import Path

import yaml

from test_clues import lines
from test_forge import number, numbers
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
TALE, ACT, CRAFTING = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in ('tale', 'act6', 'crafting'))
MAP = 'a6_tale'
WARP = re.search(r'warp "a6_tale", (\d+), (\d+);', TALE)
MOBS = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
KINDS = numbers('$@TaleKinds', TALE)
KRAKEN, WITCH = number('$@TaleKraken', TALE), number('$@TaleWitch', TALE)
SPAWNS = [tuple(map(int, spawn)) for spawn in
          re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+),(\d+)', ACT, re.M)]
CRYSTALS = list(zip(numbers('$@TaleX', TALE), numbers('$@TaleY', TALE)))
THINGS = places(MAP, TALE + ACT)
PIECES = range(62075, 62078)
RETOLD = TALE[TALE.index('function\tscript\tF_TaleAgain'):]


def around(spot, cells):
    """How many of each kind live within that many cells of a spot."""
    found = Counter()
    for x, y, _, _, mob, count in SPAWNS:
        if max(abs(x - spot[0]), abs(y - spot[1])) <= cells:
            found[mob] += count
    return found


class TaleTests(unittest.TestCase):
    def test_load_event_should_be_on_when_given_every_map_of_the_act(self):
        maps = re.findall(r'"(\w+)"', re.search(r'setarray \$@A6Maps\$, ([^;]+);', ACT)[1])
        scripts = '\n'.join(path.read_text(encoding='utf-8') for path in NPC.glob('*.txt'))
        self.assertIn(MAP, maps)
        self.assertEqual([at for at in maps if not re.search(rf'^{at}\tmapflag\tloadevent$', scripts, re.M)], [])

    def test_places_should_be_reachable_when_given_everything_on_the_map(self):
        found = reachable(MAP, (int(WARP[1]), int(WARP[2])))
        self.assertEqual([who for who, at in THINGS.items() if at not in found], [])
        self.assertIn((number('.X', TALE), number('.Y', TALE)), found)  # the Witch's own spot, which unitslide needs free
        self.assertEqual([spawn for spawn in SPAWNS if spawn[:2] not in found], [])
        self.assertEqual({spawn[4] for spawn in SPAWNS}, set(KINDS))

    def test_crystals_should_stand_where_the_kill_hook_looks_when_given_all_of_them(self):
        self.assertEqual([THINGS[f'Crystal#tale{i}'] for i in range(len(CRYSTALS))], CRYSTALS)
        self.assertNotIn(f'Crystal#tale{len(CRYSTALS)}', THINGS)
        self.assertEqual([at for at in CRYSTALS if not around(at, 14)], [])

    def test_each_kind_should_make_a_whopper_when_its_own_streets_have_a_crystal(self):
        alone = {next(iter(found)) for found in (around(at, 14) for at in CRYSTALS) if len(found) == 1}
        self.assertEqual(alone, set(KINDS))

    def test_all_five_kinds_should_be_close_enough_when_somebody_wants_the_kraken(self):
        self.assertTrue(any(len(around(at, 35)) == len(KINDS) for at in CRYSTALS))

    def test_court_should_be_clear_of_spawns_when_the_witch_fights_there(self):
        x, y = number('.X', TALE), number('.Y', TALE)
        self.assertEqual([spawn for spawn in SPAWNS if max(abs(spawn[0] - x), abs(spawn[1] - y)) - spawn[2] < 15], [])
        for who in ('Waypoint#524', 'Morrigane#tale', *(f'Temple Stone#twright{i}' for i in range(4))):
            at = THINGS[who]
            self.assertEqual([spawn for spawn in SPAWNS if abs(at[0] - spawn[0]) < spawn[2] + CLEAR
                              and abs(at[1] - spawn[1]) < spawn[3] + CLEAR], [], who)

    def test_witch_should_leave_without_a_kill_when_nobody_is_near_her(self):
        # unitkill would stop at her HP mark, or pay as if she'd been beaten
        [left] = re.findall(r'if \(\+\+\.Idle < \.IdleFor\)\n\t+return;\n\t+(\w+) \.Boss;', TALE)
        self.assertEqual(left, 'removemonster')

    def test_quest_should_need_everything_it_lists_when_it_is_handed_in(self):
        proof = TALE[TALE.index('function\tscript\tF_TaleProof'):]
        for needed in ('checkquest(99024, HUNTING) == 2', 'callfunc("F_BitCount", A6Tale & 31) >= 3', 'A6Tale & 32;'):
            self.assertIn(needed, proof)
        self.assertIn('if (A6Tale & 1024 && callfunc("F_TaleProof"))\n\t\t\tcallsub S_Done;', TALE)

    def test_whopper_should_have_the_hp_of_all_of_them_when_a_crystal_is_full(self):
        most = number('$@TaleMost', TALE)
        self.assertEqual(number('$@TaleWhole', TALE), most * 100)
        # What tells a Whopper apart in the kill hook: nothing else out of a crystal pays as much
        self.assertGreater(number('$@TalePays', TALE),
                           100 + number('$@TaleGrows', TALE) * (most - number('$@TaleFrom', TALE)))
        # setunitdata takes 32 bits
        self.assertLess(max(MOBS[kind]['Hp'] for kind in KINDS) * most, 2 ** 31)

    def test_retelling_should_give_what_it_says_when_given_each_bonus(self):
        options = {}
        for folder in ('re', 'import'):
            listed = yaml.safe_load((ROOT / f'db/{folder}/item_randomopt_db.yml').read_text(encoding='utf-8'))
            options |= {option['Id']: option['Option'] for option in listed['Body']}
        kinds = {'VAR_ATTPOWER': 'ATK +{}', 'VAR_ATTMPOWER': 'MATK +{}', 'VAR_ALLSTATS': 'All stats +{}',
                 'VAR_MAXHPPERCENT': 'Max HP +{}%', 'VAR_PLUSASPDPERCENT': 'ASPD +{}%',
                 'DEC_SPELL_DELAY_TIME': 'After-cast delay -{}%', 'DEC_SPELL_CAST_TIME': 'Cast time -{}%'}
        texts = re.findall(r'"([^"]+)"', re.search(r'setarray \.@text\$, ([^;]+);', RETOLD)[1])
        self.assertEqual([kinds[options[i]].format(value) for i, value in
                          zip(numbers('.@id', RETOLD), numbers('.@value', RETOLD))], texts)

    def test_corruption_should_never_reroll_a_picked_bonus_when_given_a_set_item(self):
        low, high = map(int, re.search(r'\.@outcome == 3 && \.@item >= (\d+) && \.@item < (\d+)\)', CRAFTING).groups())
        self.assertTrue(low <= PIECES[0] and PIECES[-1] < high)

    def test_notes_should_keep_each_line_word_for_word_when_a_crystal_says_it(self):
        said = re.search(r'setarray \.@line\$, (.+?);\n', TALE, re.S)[1]
        said = re.findall(r'\\"([^"]+)\\"', said)
        self.assertEqual(len(said), 3)
        for i, line in enumerate(said):
            self.assertIn(line, ' '.join(lines(97138 + i)))

    def test_pages_should_give_the_scripts_numbers_when_given_the_guide_and_the_walkthrough(self):
        walk, guide = page('wiki/underwater'), page('guides/standstill')
        most, first, grows = (number(f'$@Tale{name}', TALE) for name in ('Most', 'From', 'Grows'))
        full = 100 + grows * (most - first)
        reach, pays = number('$@TaleReach', TALE), number('$@TalePays', TALE) // 100
        soft, hush, lit = number('.Soft', TALE), number('.HushFor', TALE), number('.LitFor', TALE)
        again = number('.LitEvery', TALE)
        [worst] = re.findall(r'\.@hurts = (\d+) \+ \.Told \* (\d+);', TALE)
        stones = numbers('.@price', RETOLD)
        price, marks = number('.Price', TALE), number('.Marks', TALE)
        words = {3: 'three', 6: 'six', 12: 'twelve', 16: 'sixteen'}
        for told in (f'level {number("$@TaleLevel", TALE)} or higher', f'There are {len(CRYSTALS)} blue crystals',
                     f'within {reach} cells of a crystal stays in it,** up to {words[most]}',
                     f'**From {words[first]} on, click it', f'have {grows}% more HP and pay {grows}% more EXP',
                     f'With {words[most]}, all three go up by {full - 100}%', f'hums for {number("$@TaleRest", TALE) // 60} minutes',
                     f'the EXP of {words[pays]}. Its rare drops are {words[pays]} times as likely', f'helped with a Whopper gets {number("$@TaleWhopperStones", TALE)}',
                     f'In {number("$@TalePieceOdds", TALE)} of 100 Whoppers',
                     f'helped gets {number("$@TaleKrakenStones", TALE)} Illusion Stones',
                     f'helped gets {number("$@TaleWitchStones", TALE)} Illusion Stones',
                     f'**After {words[number("$@TaleKrakensFor", TALE)]} she turns around',
                     f'Every {number(".Every", TALE)} seconds she tells you something',
                     f'from {worst[0]}% of your HP up to {int(worst[0]) + int(worst[1]) * number(".Most", TALE)}%',
                     f'Every {again} seconds one of them lights up for {lit} seconds',
                     f'for {hush} seconds she stands there and listens, and takes {soft}%',
                     f'At {numbers(".Mark", TALE)[0]}% and {numbers(".Mark", TALE)[1]}% HP',
                     f'calls {words[number(".Creatures", TALE)]} of the creatures',
                     f'all leave for {number(".IdleFor", TALE) // 60} minutes',
                     f'for {price} Illusion Stones or {marks} Marks',
                     f'costs {stones[0]} Illusion Stones, then {stones[1]}, then {stones[2]}',
                     f'takes {3 * (price + sum(stones)):,} stones'):
            self.assertIn(told, walk)
        for text in re.findall(r'"([^"]+)"', re.search(r'setarray \.@text\$, ([^;]+);', RETOLD)[1]):
            self.assertIn(text, walk)
        for foe in (*KINDS, KRAKEN, WITCH):
            self.assertIn(f'level {MOBS[foe]["Level"]}, with {MOBS[foe]["Hp"]:,} HP' if foe in (KRAKEN, WITCH) else
                          f'| {MOBS[foe]["Name"]} | {MOBS[foe]["Level"]} |', walk)
        rates = {drop['Item']: f'{drop["Rate"] / 100:g}%' for mob in (KRAKEN, WITCH) for drop in MOBS[mob]['Drops']}
        helm, manteau, pendant = (rates[f'Morriganes_{piece}_Retold'] for piece in ('Helm', 'Manteau', 'Pendant'))
        self.assertIn(f'The helm, {helm} of the time, and the manteau, {manteau} |', walk)
        self.assertIn(f'The pendant, {pendant} of the time |', walk)
        hunt = (ROOT / 'deploy/hunt/build.py').read_text(encoding='utf-8')
        self.assertIn(f'for {price} Illusion Stones or {marks} Marks', hunt)
        self.assertEqual(hunt.count(f'{number("$@TalePieceOdds", TALE)}% of Whoppers have'), 2)
        for told in (f'within {reach} cells of a crystal stays in it', f'the EXP of {words[pays]}',
                     f'are {words[pays]} times as likely', f'{price} Illusion Stones or {marks}',
                     f'{stones[0]}, {stones[1]} and {stones[2]} stones', f'every {again} seconds one of the four',
                     f'within {lit} seconds', f'For {hush} seconds she only listens, and takes {soft}%'):
            self.assertIn(told, guide)

    def test_price_in_marks_should_be_the_tiers_when_winkle_sells_a_piece(self):
        prices = (ROOT / 'deploy/uniques/build.py').read_text(encoding='utf-8')
        self.assertEqual(number('.Marks', TALE), int(re.search(r'^ENDGAME_PRICES = \{.*\b7: (\d+)', prices, re.M)[1]))


if __name__ == '__main__':
    unittest.main()
