"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


class MovesTests(unittest.TestCase):
    """What the Storage page and the game tell each other about moving items (#341)."""

    def test_reasons_should_mean_the_same_when_given_the_games_numbers(self):
        values = dict(re.findall(r'STORAGE_MOVE_(\w+) = -(\d+)', read('src/map/storage.hpp')))
        reasons = re.findall(r'"([^"]*)"', re.search(r'const REASONS = \[(.*?)\];', read('portal/src/moves.ts'), re.S)[1])
        words = {'GONE': 'there anymore', 'REFUSED': "can't go there", 'FULL': 'fit', 'HEAVY': 'heavy', 'NOCART': 'cart'}

        self.assertEqual({name: str(next(i for i, reason in enumerate(reasons) if word in reason))
                          for name, word in words.items()}, values)
        self.assertEqual(len(reasons), len(values) + 1)

    def test_stack_should_list_the_same_fields_when_written_and_read(self):
        command = re.search(r'(?ms)^BUILDIN_FUNC\(movestored\).*?^}', read('src/map/script.cpp'))[0]
        key = re.search(r'(?s)const stackKey = .*?\.join\(":"\);', read('portal/src/mariadb.ts'))[0]
        taken = re.findall(r'(?:wanted|option)\.(\w+)(?:\[i\])? = static_cast|wanted\.(unique_id) = ', command)
        columns = {'unique_text': 'unique_id', 'option_id': 'id', 'option_val': 'value', 'option_parm': 'param'}
        sent = [columns.get(name, name) for name in re.findall(r'row(?:\.|\[`)([a-z_]+)', key)]

        self.assertEqual([*dict.fromkeys(sent)], [a or b for a, b in taken])
        self.assertEqual(sent.count('card'), int(re.search(r'#define MAX_SLOTS (\d+)', read('src/common/mmo.hpp'))[1]))


if __name__ == '__main__':
    unittest.main()
