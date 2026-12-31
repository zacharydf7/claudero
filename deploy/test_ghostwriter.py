"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from pathlib import Path

from test_forge import number, numbers

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
WRITER, BOONS = ((NPC / f'{name}.txt').read_text(encoding='utf-8') for name in ('ghostwriter', 'boons'))
OTHERS = '\n'.join(path.read_text(encoding='utf-8', errors='replace') for path in NPC.glob('*.txt')
                   if path.name != 'ghostwriter.txt')
ACTS = {act['act']: act['quests']
        for act in json.loads((ROOT / 'portal/src/acts.json').read_text(encoding='utf-8'))['acts']}
WRITTEN = range(1, number('.Acts', WRITER) + 1)


class GhostwriterTests(unittest.TestCase):
    def test_he_should_leave_the_daily_quests_and_the_later_areas_to_the_player_when_an_act_is_written(self):
        # What the names of the areas that open after a later act start with
        later = {1: ('Emberfall', 'Forgefall'), 2: ('Glass', 'The Sealed Tomb')}
        left = {quest['id'] for act in WRITTEN for quest in ACTS[act]
                if quest['daily'] or quest['area'].startswith(later[act])}
        self.assertEqual(set(numbers('.Leaves', WRITER)), left)

    def test_notes_on_clues_should_go_when_he_finishes_their_quest(self):
        for act in WRITTEN:
            calls = [call for path in NPC.glob('*.txt') if path.name not in ('emberfall.txt', 'glassfall.txt')
                     for text in [path.read_text(encoding='utf-8', errors='replace')] if f'\na{act}_' in text
                     for call in re.findall(r'callfunc "F_ClueNotes", (97\d{3})([^,]*), ([^;]+);', text)]
            # Some quests give each character one of several notes (+ getcharid(0) % 5). A note that no quest takes away
            # is there to stay.
            given, taken = ({int(note) + k for note, one_of, shown in calls if shown != other
                             for k in range(int(one_of.split('%')[-1] or 1))} for other in ('false', 'true'))
            self.assertEqual(set(numbers(f'.Notes{act}', WRITER)), given & taken)

    def test_bound_quest_items_should_go_when_he_finishes_their_quest(self):
        items = ''.join(path.read_text(encoding='utf-8') for path in (ROOT / 'db/import').glob('item_db*.yml'))
        bound = {int(item.split('\n', 1)[0]) for item in items.split('\n  - Id: ')[1:]
                 if 'NoDrop: true' in item and 'NoTrade: true' in item}
        markers = re.findall(r'\tquestinfo [^;]*;', OTHERS)
        for act in WRITTEN:
            quests = {quest['id'] for quest in ACTS[act]} - set(numbers('.Leaves', WRITER))
            asked = {int(item) for marker in markers for item in re.findall(r'F_Have\((\d+), 1\)', marker)
                     if quests & {int(quest) for quest in re.findall(r'checkquest\((\d+)\)', marker)}}
            self.assertEqual(set(numbers(f'.Items{act}', WRITER)), asked & bound)

    def test_he_should_stand_in_the_camp_of_every_act_he_writes_when_given_the_scripts(self):
        camps = re.findall(r'^a(\d)_camp,69,97,\d\t(?:script|duplicate\(Ghostwriter#a1\))\tGhostwriter#a\1\t', WRITER,
                           re.M)
        self.assertEqual([int(act) for act in camps], list(WRITTEN))

    def test_the_skill_point_should_come_from_the_quest_that_gives_it_when_an_act_is_written(self):
        owed = [int(quest) for quest in re.findall(r'\(checkquest\((90\d\d\d)\) == 2\)', BOONS)]
        self.assertEqual([int(quest) for quest in numbers('.SkillQuest[1]', WRITER)], owed[:len(WRITTEN)])

    def test_every_table_should_have_a_row_for_each_act_when_acts_are_written(self):
        for name in ('Later$', 'Boon$'):
            row = re.search(rf'setarray \.{re.escape(name)}\[1\], ([^;]+);', WRITER)[1]
            self.assertEqual(len(re.findall('"[^"]+"', row)), len(WRITTEN), name)

    def test_choices_should_be_kept_where_their_quests_look_for_them_when_he_settles_them(self):
        for act in WRITTEN:
            kept, says = (re.findall(r'"([^"]*)"', re.search(rf'setarray \.{name}{act}\$, ([^;]+);', WRITER)[1])
                          for name in ('Settles', 'Says'))
            self.assertEqual([len(kept)] * 2, [len(says), len(numbers(f'.To{act}', WRITER))])
            for name in kept:
                self.assertRegex(OTHERS, rf'(?<![\w#@$.]){name}(\+\+| \|?= )', name)


if __name__ == '__main__':
    unittest.main()
