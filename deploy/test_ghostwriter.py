"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

from test_forge import numbers

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
WRITER, BOONS = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in ('ghostwriter', 'boons'))
OTHERS = '\n'.join(path.read_text(encoding='utf-8', errors='replace') for path in NPC.glob('*.txt')
                   if path.name != 'ghostwriter.txt')
ACTS = {act['act']: act['quests']
        for act in json.loads((ROOT / 'portal/src/acts.json').read_text(encoding='utf-8'))['acts']}
WRITTEN = range(1, 6)
# The parts after the acts: what the names of their areas start with, and the scripts their quests are in
LATER = {6: (('Emberfall', 'Forgefall'), ('emberfall',)),
         7: (('Glass', 'The Sealed Tomb'), ('glassfall',)),
         8: (('Tidefall', 'Rotmire', 'Stormtide', 'The Coral'), ('tidefall',)),
         9: (('Wakeful Heath', 'Burdened Fields', 'Listening Shore', 'Pale Crypt'), ('soulfall', 'pale_crypt')),
         10: (('Windscar Adrift', 'Cloudbreak Coil', 'Rimeholt Asunder', "Allfather's Vault"),
              ('windscar_adrift', 'cloudbreak_coil', 'rimeholt_asunder', 'allfathers_vault', 'vault_orders')),
         11: (('The Unlit Forge', 'The Restless Hall', "The Forge's Heart"),
              ('unlit_forge', 'restless_hall', 'forges_heart'))}
REFORGED = 95030    # the change to a fourth class, which nobody can do for another
TITLES = {int(quest): title for quest, title in re.findall(
    r'QuestInfoList\[(97\d{3})\] = \{\s*Title = "([^"]*)"',
    (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8'))}


def notes(first, more, taken):
    """The notes that a call to F_ClueNotes can be about: the one, or one of several for each character
    (+ getcharid(0) % 5), or each of a quest's pages in turn (+ .@k, or + .@i from 1 on), where the last one goes as the
    next one comes."""
    if '%' in more:
        return range(first, first + int(more.split('%')[-1]))
    if not more:
        return [first]
    first += taken or more.endswith('.@i')
    quest = TITLES[first].split(':')[0]
    return [note for note in range(first, first + 10) if TITLES.get(note, '').split(':')[0] == quest]


def left():
    """The quests that aren't part of an act."""
    return set(numbers('.Leaves', WRITER)).union(*map(quests, LATER))


def quests(part):
    """The quests that he finishes when he writes the part."""
    if part in LATER:
        return set(numbers(f'.Quests{part}', WRITER))
    return {quest['id'] for quest in ACTS[part] if not quest.get('feature')} - left()


class GhostwriterTests(unittest.TestCase):
    def test_an_act_should_leave_out_its_daily_quests_and_the_later_areas_when_written(self):
        later = tuple(name for names, _scripts in LATER.values() for name in names)
        self.assertEqual(left(), {quest['id'] for act in WRITTEN for quest in ACTS[act]
                                  if quest['daily'] or quest['area'].startswith(later)})

    def test_a_later_area_should_have_all_its_quests_but_the_change_of_class_when_written(self):
        for part, (names, _scripts) in LATER.items():
            with self.subTest(part=part):
                self.assertEqual(quests(part), {quest['id'] for act in WRITTEN for quest in ACTS[act]
                                                if quest['area'].startswith(names)} - {REFORGED})

    def test_notes_on_clues_should_go_when_he_finishes_their_quest(self):
        later = {script for _names, scripts in LATER.values() for script in scripts}
        for part in (*WRITTEN, *LATER):
            calls = [call for path in NPC.glob('*.txt')
                     if (path.stem in LATER[part][1] if part in LATER else path.stem not in later)
                     for text in [path.read_text(encoding='utf-8', errors='replace')]
                     if part in LATER or f'\na{part}_' in text
                     for call in re.findall(r'callfunc "F_ClueNotes", (97\d{3})([^,]*), ([^;]+);', text)]
            # A note that no quest takes away is there to stay.
            given, taken = ({one for note, more, shown in calls if shown != other
                             for one in notes(int(note), more, shown == 'false')} for other in ('false', 'true'))
            table = f'.Notes{part}'
            with self.subTest(part=part):
                self.assertEqual(set(numbers(table, WRITER)) if f'setarray {table},' in WRITER else set(), given & taken)

    def test_bound_quest_items_should_go_when_he_finishes_their_quest(self):
        items = ''.join(path.read_text(encoding='utf-8') for path in (ROOT / 'db/import').glob('item_db*.yml'))
        bound = {int(item.split('\n', 1)[0]) for item in items.split('\n  - Id: ')[1:]
                 if 'NoDrop: true' in item and 'NoTrade: true' in item}
        markers = re.findall(r'\tquestinfo [^;]*;', OTHERS)
        for part in (*WRITTEN, *LATER):
            asked = {int(item) for marker in markers for item in re.findall(r'F_Have\((\d+), 1\)', marker)
                     if quests(part) & {int(quest) for quest in re.findall(r'checkquest\((\d+)\)', marker)}}
            table = f'.Items{part}'
            with self.subTest(part=part):
                self.assertEqual(set(numbers(table, WRITER)) if f'setarray {table},' in WRITER else set(), asked & bound)

    def test_he_should_stand_in_the_camp_of_every_act_he_writes_when_given_the_scripts(self):
        camps = re.findall(r'^a(\d)_camp,69,97,\d\t(?:script|duplicate\(Ghostwriter#a1\))\tGhostwriter#a\1\t', WRITER,
                           re.M)
        self.assertEqual([int(act) for act in camps], list(WRITTEN))
        written = numbers('.Camp[1]', WRITER)
        self.assertEqual(written[:len(WRITTEN)], list(WRITTEN))
        for part, camp in enumerate(written[len(WRITTEN):], len(WRITTEN) + 1):
            self.assertLessEqual(quests(part), {quest['id'] for quest in ACTS[camp]}, part)

    def test_the_skill_point_should_come_from_the_quest_that_gives_it_when_an_act_is_written(self):
        owed = [int(quest) for quest in re.findall(r'\(checkquest\((90\d\d\d)\) == 2\)', BOONS)]
        self.assertEqual([int(quest) for quest in numbers('.SkillQuest[1]', WRITER)], owed[:len(WRITTEN)])

    def test_the_ranger_should_give_her_title_only_to_who_cut_the_cocoons_when_the_quest_is_finished(self):
        self.assertRegex((NPC / 'act3_side.txt').read_text(encoding='utf-8'),
                         r'if \(A3Cocoons == 15\)[^\n]*\n\t+achievementcomplete 290008;')

    def test_every_table_should_have_a_row_for_each_part_when_given_the_script(self):
        for name, first, parts in (('Later$', 1, WRITTEN), ('Boon$', 1, WRITTEN), ('Area$', 6, LATER)):
            row = re.search(rf'setarray \.{re.escape(name)}\[{first}\], ([^;]+);', WRITER)[1]
            self.assertEqual(len(re.findall('"[^"]+"', row)), len(parts), name)
        self.assertEqual(len(numbers('.Camp[1]', WRITER)), len(WRITTEN) + len(LATER))

    def test_the_giants_cheaper_reforging_should_come_from_him_too_when_he_writes_skyfall_on_their_side(self):
        # The account's first finisher may have sided with the wardens (vault_orders.txt).
        self.assertRegex(WRITER, r'\.@act == 10 && A5Side == 1\)\n\t+#ReforgeBest\[7\] = 1;')

    def test_choices_should_be_kept_where_their_quests_look_for_them_when_he_settles_them(self):
        for act in (1, 2, 3, *LATER):    # Acts 4 and 5 leave nothing up to the player
            kept, says = (re.findall(r'"([^"]*)"', re.search(rf'setarray \.{name}{act}\$, ([^;]+);', WRITER)[1])
                          for name in ('Settles', 'Says'))
            self.assertEqual([len(kept)] * 2, [len(says), len(numbers(f'.To{act}', WRITER))])
            for name in kept:
                self.assertRegex(OTHERS, rf'(?<![\w#@$.]){name}(\+\+| [|+]?= )', name)


if __name__ == '__main__':
    unittest.main()
