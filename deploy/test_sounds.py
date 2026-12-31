"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy/database'))
from client import Client  # noqa: E402

CLIENT = Path('c:/Games/ClaudeRO')
# PACKET_ZC_SOUND (src/map/packets_struct.hpp) cuts off the rest. client-patch/data/wav has short-named copies of the
# client's sounds whose names are longer.
LONGEST_NAME = 23


def used_sounds():
    """{sound: where}, by the name under data\\wav, that npc/custom's scripts and the map server play."""
    sounds = {}
    for path in sorted([*(ROOT / 'npc/custom').rglob('*.txt'), *(ROOT / 'src/map').glob('*.cpp')]):
        for number, line in enumerate(path.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
            for name in re.findall(r'"([^"]+\.wav)"', line):
                sounds[name.replace('\\\\', '\\')] = f'{path.name}:{number}'
    return sounds


class SoundTests(unittest.TestCase):
    # The client stops with an error box for a sound it can't find.
    def test_sounds_should_fit_the_packet_when_given_every_script_and_source_file(self):
        self.assertEqual({name: where for name, where in used_sounds().items() if len(name) > LONGEST_NAME}, {})

    @unittest.skipUnless(CLIENT.is_dir(), 'needs the game client')
    def test_sounds_should_be_in_the_client_when_given_every_script_and_source_file(self):
        client = Client(CLIENT)

        self.assertEqual({name: where for name, where in used_sounds().items()
                          if client.read(f'data\\wav\\{name}') is None}, {})


if __name__ == '__main__':
    unittest.main()
