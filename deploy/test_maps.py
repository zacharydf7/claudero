"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from database.client import _chunk_main
from maps import CLONES, SKIES as OURS, gat_cells, with_skies

SKIES = (Path(__file__).parent / 'client/mapskydata.lub').read_bytes()
SHIPPED = Path(__file__).parents[1] / 'client-patch/data/luafiles514/lua files/mapskydata/mapskydata.lub'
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

    def test_main_should_give_our_own_maps_their_sky_when_they_take_another_maps(self):
        shipped = copied(SHIPPED.read_bytes())
        for name, source in OURS.items():
            self.assertEqual(shipped.get(f'{name}.rsw'), f'{source}.rsw', name)



class CellsTests(unittest.TestCase):
    def test_gat_cells_should_mark_water_when_open_ground_lies_below_its_level(self):
        dry, edge, under = (4, 4, 4, 4), (6, 6, 4, 4), (6, 6, 6, 6)  # the corners' heights, which grow downward
        cells = [(dry, 0), (edge, 0), (under, 0), (dry, 1), (under, 1)]  # 0 is open, 1 closed
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'pool.gat'
            path.write_bytes(b'GRAT\1\2' + struct.pack('<2I', 5, 1)
                             + b''.join(struct.pack('<4fI', *corners, kind) for corners, kind in cells))
            path.with_suffix('.rsw').write_bytes(b'GRSW\2\1' + bytes(160) + struct.pack('<f', 5))
            width, height, packed = gat_cells(path)
        self.assertEqual((width, height, zlib.decompress(packed)), (5, 1, bytes([0, 0, 3, 1, 1])))


if __name__ == '__main__':
    unittest.main()
