"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from acts.build import lua_quests
from test_forge import number, numbers
from test_loose_roots import CLEAR, places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SCRIPT, ACT, HOOKS, ROOTS, STILL, VACANCY, ANVIL = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in (
    'first_drafts', 'act6', 'killhook', 'loose_roots', 'standstill', 'vacancy', 'anvil'))
MAP = 'a6_draft'
ARRIVAL = (132, 65)
KINDS = range(31785, 31790)
CROSSED_OUT, BOSS, COPY = 31790, 31791, 31792
DRAFTS, REST = SCRIPT.split('//===== Margin')
STORY, FIGHT = REST.split('//===== The Master Copy')
MOBS = {mob['Id']: mob for mob in
        yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
BOXES = [tuple(map(int, box)) for box in
         re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t[^\t]+\t(\d+)', ACT, re.M)]


class FirstDraftsTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_and_the_boss(self):
        found = reachable(MAP, ARRIVAL)
        listed = {who: spot for who, spot in places(MAP, SCRIPT + ACT).items() if not who.startswith('#')}
        self.assertGreaterEqual(len(listed), 8)
        listed.update((f'warp {x}', (int(x), int(y)))
                      for x, y in re.findall(rf'^{MAP},(\d+),(\d+),0\twarp', ACT, re.M))
        self.assertEqual([who for who, (x, y) in listed.items() if not any(
            (x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])
        # A monster whose cell is blocked appears somewhere else on the map
        [boss] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        boss = tuple(map(int, boss))
        self.assertIn(boss, found)
        self.assertEqual((number('.X', FIGHT), number('.Y', FIGHT)), boss)

    def test_kinds_should_live_around_their_pile_when_given_every_spawn(self):
        piles = list(zip(numbers('$@DraftX', DRAFTS), numbers('$@DraftY', DRAFTS)))
        self.assertEqual([places(MAP, DRAFTS)[who] for who in sorted(
            (who for who in places(MAP, DRAFTS) if '#fd' in who), key=lambda who: who[-1])], piles)
        for x, y, *_, mob in BOXES:
            if mob in KINDS:
                nearest = min(range(5), key=lambda k: (x - piles[k][0]) ** 2 + (y - piles[k][1]) ** 2)
                self.assertEqual(KINDS[0] + nearest, mob, (x, y))

    def test_talkers_should_stand_clear_of_the_spawns_when_given_every_box(self):
        self.assertGreater(len(BOXES), 100)
        for who, (x, y) in places(MAP, SCRIPT + ACT).items():
            if who.startswith('#'):
                continue
            self.assertEqual([box for box in BOXES if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_monsters_should_soften_and_revise_when_given_their_ids_and_looks(self):
        foes = [*KINDS, CROSSED_OUT, BOSS, COPY]
        self.assertEqual([foe for foe in foes if not MOBS[foe].get('Unfinished')], [])
        [high] = re.findall(r'UMOB_MOBID\] > (\d+)', ROOTS)
        self.assertGreaterEqual(int(high), COPY)
        # What F_Soften takes is what first touch works on: the props in between aren't
        [low] = re.findall(r'UMOB_MOBID\] < (\d+)', ROOTS)
        props = set(map(int, re.findall(r'UMOB_MOBID\] == (\d+)', ROOTS)))
        self.assertEqual(props, {mob for mob in MOBS
                                 if int(low) <= mob <= int(high) and not MOBS[mob].get('Unfinished')})
        self.assertEqual((number('$@DraftFirst', DRAFTS), number('.Mob', FIGHT)), (KINDS[0], BOSS))
        self.assertIn('"F_DraftKill"', HOOKS)
        looks = [int(n) for n in re.findall(r'\d+', re.search(r'setarray \.Look,(.*?);', DRAFTS, re.S)[1])]
        self.assertEqual((len(looks), len(set(looks))), (25, 25))
        self.assertEqual([look for look in looks if look not in MOBS], [])
        names = re.findall(r'"(\w+)"', re.search(r'setarray \$@DraftName\$, (.*?);', DRAFTS)[1])
        self.assertEqual(names, [MOBS[kind]['Name'] for kind in KINDS])

    def test_revisions_should_set_hp_before_max_hp_when_a_draft_is_lower(self):
        # The other way around, a lower Max HP leaves the monster with billions of HP
        for part in (DRAFTS, FIGHT):
            [revise] = re.findall(r'^S_Revise:\n(.*?)\treturn;', part, re.S | re.M)
            self.assertLess(revise.index('UMOB_HP,'), revise.index('UMOB_MAXHP,'))

    def test_notes_should_be_word_for_word_in_the_log_when_given_the_quest_list(self):
        notes = re.search(r'setarray \.Note\$,(.*?);\n', DRAFTS, re.S)[1]
        told = [''.join(re.findall(r'"([^"]*)"', note)) for note in re.split(r'(?<="),\n', notes)]
        self.assertEqual(len(told), 5)
        log = lua_quests()[97072][0]
        self.assertEqual([note for note in told if f'"{note}"' not in log], [])

    def test_cards_should_be_every_normal_one_of_the_region_when_margin_copies(self):
        [listed] = re.findall(r'setarray \.Cards,(.*?);', STORY, re.S)
        ids = {item.get('AegisName'): item['Id'] for item in
               yaml.safe_load((ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8'))['Body']}
        # The Standstill, the Vacancy and the Last Anvil have their own cards, and the Illusion of Underwater official ones
        later = '"a6_tale"' + ''.join(re.search(rf'setarray \$@{name}Maps\$, (.*?);', script, re.S)[1]
                        for name, script in (('Still', STILL), ('Vacant', VACANCY), ('Anvil', ANVIL)))
        spawned = {int(mob) for name, mob in re.findall(
            r'^(a6_\w+),\d+,\d+,\d+,\d+\tmonster\t[^\t]+\t(\d+)', ACT, re.M) if f'"{name}"' not in later}
        cards = {ids[drop['Item']] for mob in spawned for drop in MOBS[mob].get('Drops', [])
                 if drop['Item'].endswith('_Card')}
        self.assertEqual(sorted(map(int, re.findall(r'\d+', listed))), sorted(cards))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/drafts')
        kills, fair, crumbs = number('$@DraftKills', DRAFTS), number('$@DraftFair', DRAFTS), number('.Crumbs', DRAFTS)
        [chance] = re.findall(r'rand\(100\) < (\d+)', DRAFTS)
        self.assertEqual(number('.Slip', DRAFTS), 180)    # "3 minutes"
        for told in (f'Every {kills} you defeat', f'Defeat {kills * 2} of a kind', f'last for {fair} kills',
                     f'{crumbs} Eraser Crumbs mark a kind', f'pay {crumbs * 2} Eraser Crumbs',
                     f'With {crumbs * 4} Eraser Crumbs', f'a {chance}% chance of a Fair Page',
                     f'{number(".PerStones", STORY)} Fair Pages** are worth {number(".Stones", STORY)} Selvage',
                     f'{number(".PerCard", STORY)} Fair Pages** copy a card',
                     f'Stand still for {number("$@ScratchLook", STORY)} seconds',
                     f'come around every {number(".Beats", FIGHT)} seconds'):
            self.assertIn(told, walk)
        for kind in (*KINDS, CROSSED_OUT):
            self.assertIn(f'| {MOBS[kind]["Name"]} | {MOBS[kind]["Level"]} |', walk)
        self.assertEqual([who for who, (x, y) in places(MAP, SCRIPT + ACT).items()
                          if not who.startswith('#') and f'{x}, {y}' not in walk], [])


if __name__ == '__main__':
    unittest.main()
