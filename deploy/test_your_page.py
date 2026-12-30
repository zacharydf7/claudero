"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location('your_page_build', ROOT / 'deploy/your_page/build.py')
page = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(page)

DATA = json.loads(page.render())
SCRIPT = page.SCRIPT.read_text(encoding='utf-8')
HEADER = (ROOT / 'src/map/page.hpp').read_text(encoding='utf-8')
LABYRINTH = (ROOT / 'npc/custom/labyrinth.txt').read_text(encoding='utf-8')
# The runes that count kills share their numbers, and so do the two that take HP from a boss.
SHARED = {'STACK': ('FRENZY', 'QUICKENING', 'BLOODIED'), 'BOSS': ('WORD_GETS_AROUND', 'ANVIL')}


def constant(name):
    """A keystone's or a rune's name as the engine writes it, which may leave out its last words."""
    return re.sub(r'\W+', '_', re.sub(r"^The |'", '', name)).upper()


def engine_names(enum, prefix):
    body = re.search(r'enum %s .*?\{(.*?)\}' % enum, HEADER, re.S).group(1)
    return re.findall(prefix + r'_(\w+)', re.sub(r'//.*', '', body))


def numbers(prefix):
    """The engine's numbers: what each is for, in the words its constant starts with, and the text that gives it."""
    for name, number in re.findall(r'constexpr int32 %s_(\w+) = (\d+);' % prefix, HEADER):
        number = int(number)
        if name.endswith('_MS') or name == 'SOMETHING_COOLDOWN':
            yield name, f'{number / 1000:g}'
        elif name.endswith('_SECONDS') and number >= 60:
            yield name, f'{number // 60}'
        elif name.endswith('_TIMES'):
            yield name, {2: 'double', 3: 'triple'}[number]
        else:
            yield name, str(number)


class YourPageTests(unittest.TestCase):
    def test_keystones_and_runes_should_follow_the_engines_order_when_called(self):
        # your_page.txt gives keystone n as bPage,n and rune n as bPageRune,n.
        for enum, prefix, listed, last in (('e_page', 'PAGE', DATA['keystones'], ['MAX']),
                                           ('e_page_rune', 'RUNE', DATA['runes'], ['MAX'])):
            engine = [name for name in engine_names(enum, prefix) if name != 'NONE']
            self.assertEqual(engine[len(listed):], last)
            for thing, name in zip(listed, engine):
                with self.subTest(thing['name']):
                    self.assertTrue(constant(thing['name']).startswith(name), name)

    def test_texts_should_give_the_engines_numbers_when_called(self):
        for prefix, listed in (('PAGE', DATA['keystones']), ('RUNE', DATA['runes'])):
            texts = {constant(thing['name']): thing['text'] for thing in listed}
            names = [name for name in engine_names('e_page' if prefix == 'PAGE' else 'e_page_rune', prefix)]
            for name, number in numbers(prefix):
                owners = SHARED.get(name.split('_')[0]) or [max((n for n in names if name.startswith(n + '_')), key=len)]
                for owner in owners:
                    with self.subTest(owner, constant=name):
                        text = next(text for full, text in texts.items() if full.startswith(owner))
                        self.assertRegex(text, rf'(?<![\d.]){re.escape(number)}(?!\d|\.\d)')

    def test_texts_should_give_the_scripts_numbers_when_a_rune_is_the_scripts(self):
        texts = {rune['name']: rune['text'] for rune in DATA['runes']}
        self.assertIn(f"once every {page.number(SCRIPT, '$@PageCatRest')} seconds", texts['Both Cats'])
        self.assertIn(f"every {page.number(SCRIPT, '$@PageGoatRest') // 60} minutes", texts['Goat for Breakfast'])
        lasts = int(re.search(r'"@PageCats", 2, \d+, (\d+)\)', SCRIPT).group(1)) // 1000
        self.assertIn(f'for {lasts} seconds', texts['Both Cats'])
        self.assertIn(f"{100 + int(re.search(r'percentheal (-[0-9]+), 0;', SCRIPT).group(1))}% of your HP",
                      texts['Goat for Breakfast'])

    def test_quest_should_give_the_scripts_numbers_when_the_log_describes_it(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        entry = re.search(r'QuestInfoList\[90622\] = \{(.*?)\n\}', log, re.S).group(1)
        self.assertIn(f"beat {page.number(SCRIPT, '$@PageKills')} monsters", entry)

    def test_runes_should_open_with_the_favor_of_the_same_name_when_a_god_has_it(self):
        # labyrinth.txt lists every Favor, and the gods' ones start at the one #HallFav's first bit opens.
        favors = page.texts(LABYRINTH, '.FavName$')
        gods = favors[favors.index('Word Gets Around'):]
        for rune in DATA['runes']:
            with self.subTest(rune['name']):
                if 'favor' in rune:
                    self.assertEqual(gods[rune['favor']], rune['name'])
                else:
                    self.assertNotIn(rune['name'], gods)

    def test_portal_data_should_match_the_script_when_called(self):
        self.assertEqual(page.OUT.read_text(encoding='utf-8'), page.render())


if __name__ == '__main__':
    unittest.main()
