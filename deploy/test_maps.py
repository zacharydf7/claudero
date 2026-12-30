"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

from database.client import _chunk_main
from maps import CLONES, REPO, SKIES as OURS, gat_cells, read_cache, read_table, with_skies

sys.path.append(str(Path(__file__).parent / 'wiki'))
from scene import World  # noqa: E402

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
        known = {name for name in _chunk_main(SKIES)[1] if name}
        expected = {}
        for name, source in copies:
            if f'{source}.rsw'.encode() in known:
                expected[f'{name}.rsw'] = f'{source}.rsw'
                known.add(f'{name}.rsw'.encode())    # a copy of the copy gets it too
        self.assertGreater(len(expected), 1)
        self.assertEqual(copied(with_skies(SKIES, copies)), expected)

    def test_with_skies_should_change_nothing_when_no_original_has_a_sky(self):
        self.assertEqual(with_skies(SKIES, [('copy', 'nowhere')]), SKIES)

    def test_main_should_give_our_own_maps_their_sky_when_they_take_another_maps(self):
        shipped = copied(SHIPPED.read_bytes())
        for name, source in OURS.items():
            self.assertEqual(shipped.get(f'{name}.rsw'), f'{source}.rsw' if source else None, name)



class ListsTests(unittest.TestCase):
    def test_main_should_list_every_map_when_the_server_reads_its_map_files(self):
        names = [name for name, *_ in CLONES]
        index, *others = (REPO / 'db/import/map_index.txt').read_text(encoding='utf-8').splitlines()[1:]
        loaded = (REPO / 'conf/maps_custom.conf').read_text(encoding='utf-8').splitlines()[1:]
        self.assertEqual([index.split('\t')[0], *others], names)
        self.assertEqual(loaded, [f'map: {name}' for name in names])
        self.assertEqual(list(read_cache(REPO / 'db/import/map_cache.dat')), names)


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


def smallest_boxes(rsw):
    """The 1,024 smallest of the boxes an .rsw ends with, which split the map in four, six levels deep. Each is its
    highest x, lowest point (y grows downward), highest z, lowest x, highest point and lowest z, then its middle."""
    rows = struct.iter_unpack('<12f', rsw[-1365 * 48:])

    def split(depth):
        box = next(rows)
        return [box] if depth == 0 else [each for _ in range(4) for each in split(depth - 1)]
    return split(5)


class BoxesTests(unittest.TestCase):
    def test_models_should_be_in_a_box_when_given_every_map_of_our_own(self):
        """The client never draws one that isn't."""
        near = 20    # how far outside a model's own spot can be, since the model reaches further
        for path in sorted((REPO / 'client-patch/data').glob('*.rsw')):
            data = path.read_bytes()
            boxes = smallest_boxes(data)
            self.assertEqual([(name, x, y, z) for name, (x, y, z, *_) in World(data).models
                              if not any(west <= x <= east and south <= z <= north and top - near <= y <= bottom + near
                                         for east, bottom, north, west, top, south, *_ in boxes)], [], path.stem)


class CopiesTests(unittest.TestCase):
    def test_main_should_give_copies_of_our_own_maps_their_ground_when_given_each(self):
        names = {name for name, *_ in CLONES}
        cells, files = read_cache(REPO / 'db/import/map_cache.dat'), read_table('resnametable.txt')
        copies = [(name, source) for name, source, *_ in CLONES if source in names]
        self.assertIn(('a5_cast', 'a5_heart'), copies)
        for name, source in copies:
            self.assertEqual(cells[name], cells[source], name)
            self.assertEqual([files[f'{name}.{ext}'] for ext in ('rsw', 'gat', 'gnd')],
                             [f'{source}.{ext}' for ext in ('rsw', 'gat', 'gnd')], name)

    def test_copies_should_be_of_our_own_map_when_an_area_has_one(self):
        """An instance on the official map an area once copied would no longer look like the area (#306)."""
        def ours(name):
            return (REPO / f'client-patch/data/{name}.gat').exists()
        areas = {source: name for name, source, *_ in CLONES if ours(name)}
        for name, source, shown, _ in CLONES:
            if shown and not ours(name):    # a Memory Rift has no name, and is meant to be the official map
                self.assertNotIn(source, areas, name)


class MusicTests(unittest.TestCase):
    OURS = {path.stem for path in (REPO / 'client-patch/BGM').glob('*.mp3')}
    SCRIPTS = {path.stem: path.read_text(encoding='utf-8') for path in (REPO / 'npc/custom').glob('*.txt')}
    EVENTS = {name: text for name, text in SCRIPTS.items() if 'playBGMall' in text}   # that change a map's music and back

    def test_tracks_of_our_own_should_be_in_the_patch_when_a_map_or_event_plays_them(self):
        played = {str(track) for *_, track in CLONES} | {track for text in self.EVENTS.values()
                                                        for track in re.findall(r'BGM\$ = "([^"]+)"', text)}
        self.assertEqual({track for track in played if track.startswith('evermore_')}, self.OURS)

    def test_client_should_play_each_maps_track_when_the_list_names_one(self):
        """The client reads the table maps.py writes, so a change to CLONES needs another run of it."""
        songs = read_table('mp3nametable.txt')
        for name, _, _, track in CLONES:
            if track is not None:
                self.assertEqual(songs[f'{name}.rsw'], f'bgm\\\\{track}.mp3', name)

    def test_events_should_bring_back_their_maps_own_track_when_they_end(self):
        tracks = {name: track for name, _, _, track in CLONES}
        self.assertEqual(len(self.EVENTS), 4)
        for name, text in self.EVENTS.items():
            back, = re.findall(r'\.MapBGM\$ = "([^"]+)"', text)
            self.assertIn(back, [str(tracks[area]) for area in re.findall(r'\.Map\$ = "(\w+)"', text)], name)


if __name__ == '__main__':
    unittest.main()
