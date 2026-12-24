"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALMANAC_QUESTS = '91089', '91091', '91092'


def lines(quest):
    """The lines of a quest's description in the client's quest list."""
    text = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
    description = re.search(r'QuestInfoList\[%s\] = \{.*?Description = \{(.*?)\n\t\}' % quest, text, re.S)[1]
    return re.findall(r'"((?:\\"|[^"])*)"', description)


class ClueTests(unittest.TestCase):
    def test_notes_should_quote_the_scripts_word_for_word_when_given_every_notes_entry(self):
        scripts = ''.join(path.read_text(encoding='utf-8') for path in (ROOT / 'npc/custom').glob('*.txt'))
        scripts = re.sub(r'"\s*\+\s*"|\^[0-9A-Fa-f]{6}', '', scripts)
        notes = re.findall(r'^  - Id: (97\d{3})$', (ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8'), re.M)
        self.assertGreaterEqual(len(notes), 5)
        for quest in notes:
            # The first line says what the notes are. Notes with other lines of their own give each clue a "- ", and a clue
            # in quotes can start with where it's from.
            notes_lines = lines(quest)[1:]
            quoted = [line for line in notes_lines if line.startswith('- ')] or notes_lines
            said = (re.sub(r'^(?:- )?(?:[^\\]*: (?=\\"))?(?:\\")?|\\"$', '', line) for line in quoted)
            for sentence in (s for line in said for s in re.split(r'(?<=\.) ', line)):
                self.assertIn(sentence, scripts, quest)

    def test_garden_quests_should_list_what_each_seed_likes_when_given_the_almanac(self):
        script = (ROOT / 'npc/custom/mossgate.txt').read_text(encoding='utf-8')
        seeds, carriers, likes = (re.search(r'setarray \$@Moss%s, (.*);' % name, script)[1].split(', ')
                                  for name in (r'Seed\$', 'From', 'Likes'))
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        almanac = []
        for seed, carrier, like in zip(seeds, carriers, map(int, likes)):
            name = re.search(r'^  - Id: %s\n(?:    .*\n)*?    Name: "?(.*?)"?\n' % carrier, mobs, re.M)[1]
            almanac.append('%s (%s): %s, %s, %s.' % (seed.strip('"'), name, 'sun' if like & 1 else 'shade',
                                                     'damp' if like & 2 else 'dry', 'stony' if like & 4 else 'soft'))
        for quest in ALMANAC_QUESTS:
            self.assertEqual(lines(quest)[-len(almanac):], almanac, quest)


if __name__ == '__main__':
    unittest.main()
