"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import struct
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent / 'database'))
from client import Client, act_standing, card_art_names, first_frame, sprite_frames, table_entries  # noqa: E402

spec = importlib.util.spec_from_file_location('database_build', Path(__file__).resolve().parent / 'database/build.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
spec = importlib.util.spec_from_file_location('uniques_spec', Path(__file__).resolve().parent / 'uniques/spec.py')
uniques = importlib.util.module_from_spec(spec)
spec.loader.exec_module(uniques)


def lua_chunk(code, constants):
    """A compiled Lua 5.1 chunk whose main function runs code (instructions) with constants (strings and numbers)."""
    data = b'\x1bLua' + bytes([0x51, 0, 1, 4, 4, 4, 8, 0])
    data += struct.pack('<I', 0) + struct.pack('<II', 0, 0) + bytes([0, 0, 2, 3])
    data += struct.pack('<I', len(code)) + struct.pack('<%dI' % len(code), *code)
    data += struct.pack('<I', len(constants))
    for constant in constants:
        if isinstance(constant, float):
            data += bytes([3]) + struct.pack('<d', constant)
        else:
            data += bytes([4]) + struct.pack('<I', len(constant) + 1) + constant + b'\0'
    return data


def abc(op, a, b, c):
    return op | a << 6 | c << 14 | b << 23


def sprite(version, width, height, pixels, packed=None):
    """A .spr with one palette image: palette index 1 is red, 2 is blue."""
    data = b'SP' + bytes([version[1], version[0]]) + struct.pack('<H', 1)
    if version >= (2, 0):
        data += struct.pack('<H', 0)
    data += struct.pack('<HH', width, height)
    data += struct.pack('<H', len(packed)) + packed if packed is not None else bytes(pixels)
    palette = bytearray(1024)
    palette[4:8] = bytes([255, 0, 0, 0])
    palette[8:12] = bytes([0, 0, 255, 0])
    return data + bytes(palette)


class FirstFrameTests(unittest.TestCase):
    def test_first_frame_should_expand_transparent_runs_when_given_a_version_21_sprite(self):
        # 3x2: red, two transparent, transparent, blue, red. A 0 byte is followed by how many transparent pixels.
        image = first_frame(sprite((2, 1), 3, 2, None, packed=bytes([1, 0, 3, 2, 1])))

        self.assertEqual(list(image.get_flattened_data()), [(255, 0, 0, 255), (0, 0, 0, 0), (0, 0, 0, 0),
                                                            (0, 0, 0, 0), (0, 0, 255, 255), (255, 0, 0, 255)])

    def test_first_frame_should_read_raw_pixels_when_given_a_version_20_sprite(self):
        image = first_frame(sprite((2, 0), 2, 1, [2, 0]))

        self.assertEqual(list(image.get_flattened_data()), [(0, 0, 255, 255), (0, 0, 0, 0)])

    def test_first_frame_should_return_none_when_given_something_else(self):
        self.assertIsNone(first_frame(b'GIF89a' + bytes(1024)))


class SpriteFramesTests(unittest.TestCase):
    def test_sprite_frames_should_read_every_image_in_the_given_colors_when_given_a_palette(self):
        data = sprite((2, 0), 1, 1, [1])
        # A second 2x1 image, put before the palette: blue, red.
        data = data[:4] + struct.pack('<H', 2) + data[6:-1024] + struct.pack('<HH', 2, 1) + bytes([2, 1]) + data[-1024:]
        palette = bytearray(1024)
        palette[4:8] = bytes([0, 255, 0, 0])

        images = sprite_frames(data, bytes(palette))

        self.assertEqual([(kind, list(image.get_flattened_data())) for kind, image in images],
                         [(0, [(0, 255, 0, 255)]), (0, [(0, 0, 0, 255), (0, 255, 0, 255)])])

    def test_sprite_frames_should_read_true_color_images_bottom_row_first_when_given_some(self):
        data = sprite((2, 0), 1, 1, [1])
        # One 1x2 true-color image after the palette image, bottom row first, each pixel alpha, blue, green, red.
        data = (data[:6] + struct.pack('<H', 1) + data[8:-1024] + struct.pack('<HH', 1, 2)
                + bytes([255, 0, 0, 255, 128, 255, 0, 0]) + data[-1024:])

        images = list(sprite_frames(data))

        self.assertEqual([kind for kind, _ in images], [0, 1])
        self.assertEqual(list(images[1][1].get_flattened_data()), [(0, 0, 255, 128), (255, 0, 0, 255)])

    def test_first_frame_should_take_the_true_color_image_when_given_a_sprite_without_palette_images(self):
        data = b'SP' + bytes([0, 2]) + struct.pack('<HHHH', 0, 1, 1, 1) + bytes([255, 0, 0, 255]) + bytes(1024)

        self.assertEqual(list(first_frame(data).get_flattened_data()), [(255, 0, 0, 255)])

    def test_first_frame_should_decode_only_the_first_image_when_given_a_sprite(self):
        # A sprite claiming a true-color image it doesn't hold: its header would be read from the palette's unused
        # first entry, as 200x200, and decoding it would fail for want of data.
        data = sprite((2, 0), 1, 1, [1])
        data = data[:6] + struct.pack('<H', 1) + data[8:-1024] + struct.pack('<HH', 200, 200) + data[-1020:]

        self.assertEqual(list(first_frame(data).get_flattened_data()), [(255, 0, 0, 255)])


def act(layers, anchor):
    """A version 2.05 .act with one action of one frame: its layers, each (x, y, index, mirrored, kind, scale x,
    scale y, RGBA tint, degrees turned), and its anchor."""
    data = b'AC' + bytes([5, 2]) + struct.pack('<H', 1) + bytes(10) + struct.pack('<I', 1) + bytes(32)
    data += struct.pack('<I', len(layers))
    for x, y, index, mirrored, kind, scale_x, scale_y, tint, angle in layers:
        data += (struct.pack('<iiii', x, y, index, mirrored) + bytes(tint) + struct.pack('<ff', scale_x, scale_y)
                 + struct.pack('<ii', angle, kind) + bytes(8))
    return data + struct.pack('<i', -1) + struct.pack('<I', 1) + bytes(4) + struct.pack('<iii', *anchor, 0)


class ActStandingTests(unittest.TestCase):
    def test_act_standing_should_read_the_first_frames_layers_and_anchor_when_given_a_version_205_act(self):
        layers = [(1, -67, -1, False, 0, 1.0, 1.0, (255, 255, 255, 255), 0),
                  (3, -27, 0, True, 1, 0.5, 2.0, (255, 255, 255, 167), -18)]

        self.assertEqual(act_standing(act(layers, (1, -57))), (layers, (1, -57)))


class MonsterPictureTests(unittest.TestCase):
    def test_monster_picture_should_draw_every_layer_where_it_stands_when_given_a_sprite_in_parts(self):
        plain = (1.0, 1.0, (255, 255, 255, 255), 0)
        parts = act([(0, -10, 0, False, 0, *plain), (-4, -10, 0, False, 0, *plain)], (0, 0))
        files = {'.spr': sprite((2, 0), 2, 1, [1, 2]), '.act': parts}
        client = SimpleNamespace(read=lambda path: files[path[-4:]])

        picture = Client.monster_picture(client, 'CENTIPEDE')

        red, blue, nothing = (255, 0, 0, 255), (0, 0, 255, 255), (0, 0, 0, 0)
        self.assertEqual(list(picture.get_flattened_data()), [red, blue, nothing, nothing, red, blue])

    def test_monster_picture_should_leave_out_empty_edges_when_a_layer_has_them(self):
        parts = act([(0, 0, 0, False, 0, 1.0, 1.0, (255, 255, 255, 255), 0)], (0, 0))
        files = {'.spr': sprite((2, 0), 3, 2, [0, 1, 0, 0, 0, 0]), '.act': parts}
        client = SimpleNamespace(read=lambda path: files[path[-4:]])

        self.assertEqual(Client.monster_picture(client, 'CENTIPEDE').size, (1, 1))


class TableEntriesTests(unittest.TestCase):
    def test_table_entries_should_read_each_key_and_value_when_given_the_ways_a_table_sets_them(self):
        constants = [b'JT_PORING', 1002.0, b'JT_BIG', b'big', b'jobtbl', b'JT_WOLF', b'Wolf']
        code = [
            abc(9, 0, 256 + 0, 256 + 1),            # t[K"JT_PORING"] = K1002
            1 | 1 << 6 | 2 << 14,                    # LOADK r1, K"JT_BIG"
            abc(9, 0, 1, 256 + 3),                   # t[r1] = K"big"
            5 | 2 << 6 | 4 << 14,                    # GETGLOBAL r2, "jobtbl"
            abc(6, 2, 2, 256 + 5),                   # r2 = r2[K"JT_WOLF"], read as the key JT_WOLF
            abc(9, 0, 2, 256 + 6),                   # t[r2] = K"Wolf"
        ]

        self.assertEqual(table_entries(lua_chunk(code, constants)),
                         [(b'JT_PORING', 1002.0), (b'JT_BIG', b'big'), (b'JT_WOLF', b'Wolf')])

    def test_table_entries_should_read_a_table_value_as_its_items_when_given_a_nested_table(self):
        constants = [b'VAR_MAXHPAMOUNT', 1.0, 109.0]
        code = [
            abc(10, 1, 2, 0),                        # NEWTABLE r1
            1 | 2 << 6 | 1 << 14,                    # LOADK r2, K1
            1 | 3 << 6 | 2 << 14,                    # LOADK r3, K109
            abc(34, 1, 2, 1),                        # SETLIST r1: r1 = {r2, r3}
            abc(9, 0, 256 + 0, 1),                   # t[K"VAR_MAXHPAMOUNT"] = r1
        ]

        self.assertEqual(table_entries(lua_chunk(code, constants)), [(b'VAR_MAXHPAMOUNT', [1.0, 109.0])])

    def test_table_entries_should_read_each_entry_line_when_given_a_table_in_lua_source(self):
        source = (b'jobtbl = {\n\tJT_PORING = 1002,\n}\n'
                  b'JobNameTable = {\n\t[jobtbl.JT_WOLF] = "Wolf",\n\t[jobtbl.JT_GIRL] = "\xbf\xa9\\\\a\\"b",\n}\n')

        self.assertEqual(table_entries(source), [(b'JT_PORING', 1002.0), (b'JT_WOLF', b'Wolf'),
                                                 (b'JT_GIRL', b'\xbf\xa9\\a"b')])


class CardArtNamesTests(unittest.TestCase):
    def test_card_art_names_should_read_each_cards_art_and_skip_other_lines_when_given_the_table(self):
        data = '// comment\r\n4001#포링카드#\r\n\r\n32001#아르고스카드#\r\n'.encode('cp949')
        self.assertEqual(card_art_names(data), {4001: '포링카드', 32001: '아르고스카드'})


class AlbumArtTests(unittest.TestCase):
    def test_written_items_should_give_every_album_card_its_art_when_called(self):
        # Rebuilding database.json needs the game client, so a new album card can leave it without art for the binder.
        written = {item['id']: item for item in json.loads(build.JSON_OUT.read_text(encoding='utf-8'))['items']}
        cards = Path(__file__).resolve().parents[1] / 'npc/custom/album_cards.txt'
        album = [int(card) for card in re.findall(r'\$@AlbCard\[(\d+)\]', cards.read_text(encoding='utf-8'))]
        self.assertTrue(album)
        self.assertEqual([card for card in album if 'art' not in written.get(card, {})], [],
                         'rerun python deploy/database/build.py')


class ReadItemInfoTests(unittest.TestCase):
    def test_read_item_info_should_unescape_lines_and_let_later_text_win_when_given_two_files(self):
        official = ('tbl = {\r\n\t[501] = {\r\n\t\tidentifiedDisplayName = "Red Potion",\r\n'
                    '\t\tidentifiedResourceName = "red",\r\n'
                    '\t\tidentifiedDescriptionName = {\r\n\t\t\t"Say \\"hi\\"",\r\n\t\t\t"Weight: 7"\r\n\t\t},\r\n'
                    '\t\tslotCount = 0\r\n\t},\r\n\t[502] = {\r\n\t\tidentifiedDisplayName = "Orange Potion",\r\n'
                    '\t\tidentifiedDescriptionName = { "Old" }\r\n\t},\r\n}')
        custom = ('\n\t[502] = {\n\t\tidentifiedDisplayName = "Orange Potion",\n'
                  '\t\tidentifiedDescriptionName = { "New" }\n\t},')
        info = {}

        build.read_item_info(official, info)
        build.read_item_info(custom, info)

        self.assertEqual(info, {501: ('Red Potion', 'red', ['Say "hi"', 'Weight: 7']),
                                502: ('Orange Potion', None, ['New'])})


class RiftTests(unittest.TestCase):
    def test_written_rifts_should_match_the_scripts_when_called(self):
        # Rebuilding database.json needs the game client, so a changed rift_maps.txt can leave it behind.
        written = json.loads(build.JSON_OUT.read_text(encoding='utf-8'))
        self.assertEqual([(act['rifts'], act['classic']) for act in written['acts']],
                         [(act['rifts'], act['classic']) for act in build.acts()],
                         'rerun python deploy/database/build.py')
        self.assertEqual(written['bandRifts'], build.band_rifts(), 'rerun python deploy/database/build.py')
        self.assertEqual(written['riftWeekly'], build.rift_weekly())


class UniquesTests(unittest.TestCase):
    def test_written_items_should_name_every_unique_and_set_piece_when_called(self):
        # Rebuilding database.json needs the game client, so new or renamed uniques can leave it behind.
        written = {item['id']: item['name'] for item in json.loads(build.JSON_OUT.read_text(encoding='utf-8'))['items']}
        expected = [(u.id, u.name) for u in uniques.UNIQUES] + [(p.id, p.name) for s in uniques.SETS for p in s.pieces]

        self.assertEqual([e for e in expected if written.get(e[0]) != e[1]], [],
                         'rerun python deploy/database/build.py')


class SpawnZoneTests(unittest.TestCase):
    def test_spawn_zones_should_give_the_middle_and_reach_when_given_the_servers_spawn_lines(self):
        zones = build.spawn_zones(build.bestiary.monsters())
        # Greenwood Road's Dew Slimes: a1_fild01,64,84,40,34 spawns them up to 39 and 33 cells away (npc_parse_mob).
        self.assertIn([64, 84, 39, 33, 29], zones[31117]['a1_fild01'])
        # A Blue Plant of Memory Rift 1 has a single cell, and Clover Grubs have all of a1_fild05.
        self.assertIn([95, 128, 0, 0, 1], zones[1079]['a1_rift001'])
        self.assertNotIn('a1_fild05', zones.get(31118, {}))
        # Memory Rift 5's Green Plants have a zone inside a wall, so they spawn anywhere.
        self.assertNotIn('a1_rift005', zones[1080])
        written = {monster['id']: monster['zones'] for monster in json.loads(
            build.JSON_OUT.read_text(encoding='utf-8'))['monsters'] if 'zones' in monster}
        self.assertEqual(written, zones, 'rerun python deploy/database/build.py')

    def test_walk_picture_should_center_the_map_with_north_up_when_it_is_taller_than_wide(self):
        # Two cells wide and four high; walls (1) and gaps (5) are black, and water (3) can be walked on.
        picture = build.walk_picture(2, 4, bytes([0, 1, 1, 1, 1, 5, 3, 1]))
        self.assertEqual(picture.size, (4, 4))
        walkable = [(x, y) for y in range(4) for x in range(4) if picture.getpixel((x, y))]
        self.assertEqual(walkable, [(1, 0), (1, 3)])


if __name__ == '__main__':
    unittest.main()
