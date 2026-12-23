"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest
from pathlib import Path

from database.client import _chunk_main
from maps import CLONES, with_skies

SKIES = (Path(__file__).parent / 'client/mapskydata.lub').read_bytes()
SETGLOBAL, SETTABLE, GETTABLE = 7, 9, 6


def copied(chunk):
    """{map: the map whose sky it copies}, from the rows with_skies adds before the table is stored."""
    code, constants = _chunk_main(chunk)
    rows = {}
    for read, write in zip(code, code[1:]):
        if read & 63 == GETTABLE and write & 63 == SETTABLE and write >> 14 & 511 == read >> 6 & 255:
            rows[constants[(write >> 23) - 256].decode()] = constants[(read >> 14 & 511) - 256].decode()
        if write & 63 == SETGLOBAL and constants[write >> 14] == b'MapSkyData':
            return rows
    return None


class SkiesTests(unittest.TestCase):
    def test_with_skies_should_copy_each_originals_sky_when_it_has_one(self):
        copies = [(name, source) for name, source, *_ in CLONES]
        known = _chunk_main(SKIES)[1]
        expected = {f'{name}.rsw': f'{source}.rsw' for name, source in copies if f'{source}.rsw'.encode() in known}
        self.assertGreater(len(expected), 1)
        self.assertEqual(copied(with_skies(SKIES, copies)), expected)

    def test_with_skies_should_change_nothing_when_no_original_has_a_sky(self):
        self.assertEqual(with_skies(SKIES, [('copy', 'nowhere')]), SKIES)


if __name__ == '__main__':
    unittest.main()
