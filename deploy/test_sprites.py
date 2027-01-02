"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import struct
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / 'database'))
from client import act_standing, sprite_frames, table_entries  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location('sprites_' + name, Path(__file__).resolve().parent / 'sprites'
                                                  / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


build = _load('build')
flatten = _load('flatten')
tables = _load('tables')

RED, BLUE, CLEAR = (255, 0, 0, 255), (0, 0, 255, 255), (0, 0, 0, 0)
MONSTER = {'sounds': {'attack': 'a.wav', 'hurt': 'h.wav', 'die': 'd.wav'},
           'actions': [{'name': 'idle', 'motion': 'Idle', 'frames': [1], 'delay': 100},
                       {'name': 'walk', 'motion': 'Walking', 'frames': [1], 'delay': 75},
                       {'name': 'attack', 'motion': 'Attack', 'frames': [1, 2, 3], 'delay': 50, 'hit': 1},
                       {'name': 'hurt', 'motion': 'Idle', 'frames': [1, 2], 'delay': 50},
                       {'name': 'die', 'motion': 'Dead', 'frames': [1, 2], 'delay': 50}]}


class SprTests(unittest.TestCase):
    def test_spr_should_read_back_as_written_when_given_pictures_with_transparent_runs(self):
        # 3x2: red, two transparent, transparent, blue, red; then a 1x1 blue. Two colors, the rest of the palette black.
        data = build.spr([(3, 2, bytes([1, 0, 0, 0, 2, 1])), (1, 1, bytes([2]))], [(255, 0, 0), (0, 0, 255)])

        frames = [list(image.get_flattened_data()) for _kind, image in sprite_frames(data)]

        self.assertEqual(frames, [[RED, CLEAR, CLEAR, CLEAR, BLUE, RED], [BLUE]])
        self.assertEqual(data[-1024:-1016], bytes([255, 0, 255, 0, 255, 0, 0, 0]))

    def test_spr_should_split_runs_longer_than_a_byte_holds_when_given_a_wide_transparent_picture(self):
        # Ends on a red pixel, which a dropped run or pixel would leave transparent.
        data = build.spr([(301, 1, bytes(300) + bytes([1]))], [(255, 0, 0)])

        self.assertEqual(list(next(sprite_frames(data))[1].get_flattened_data()), [CLEAR] * 300 + [RED])


class ActTests(unittest.TestCase):
    def test_act_should_read_back_the_first_frames_layers_when_given_actions(self):
        actions = [[([(3, -20, 1, 1, 10, 12)], -1)], [([(0, 0, 0, 0, 1, 1)], 2)]]

        data = build.act(actions, ['atk', 'a.wav'], [4.0, 2.5])

        self.assertEqual(act_standing(data), ([(3, -20, 1, True, 0, 1.0, 1.0, (255, 255, 255, 255), 0)], (0, 0)))
        self.assertEqual(struct.unpack_from('<2f', data, len(data) - 8), (4.0, 2.5))
        self.assertEqual(data[-88:-48].rstrip(b'\0'), b'atk')


class AnimationTests(unittest.TestCase):
    def setUp(self):
        sides = ('SW', 'NW')
        self.placed = {(action['name'], side, index): (n, 5 + n, -20, 8, 9)
                       for action in MONSTER['actions'] for n, side in enumerate(sides)
                       for index in range(len(action['frames']))}

    def test_animation_should_share_a_front_and_a_back_view_when_facing_the_eight_directions(self):
        actions, _events, _delays = build.animation(MONSTER, self.placed)

        # Idle, facing each direction from south going clockwise: the picture, its x and whether it's mirrored.
        idle = [(layers[0][2], layers[0][0], layers[0][3]) for (layers, _event), in actions[:8]]
        self.assertEqual(idle, [(0, 5, 0), (0, 5, 0), (1, 6, 0), (1, 6, 0), (1, -6, 1), (1, -6, 1), (0, -5, 1),
                                (0, -5, 1)])

    def test_animation_should_mark_the_hit_and_play_each_sound_when_given_the_five_actions(self):
        actions, events, delays = build.animation(MONSTER, self.placed)

        self.assertEqual(len(actions), 40)
        self.assertEqual(events, ['atk', 'a.wav', 'h.wav', 'd.wav'])
        self.assertEqual([[event for _layers, event in actions[group * 8]] for group in range(5)],
                         [[-1], [-1], [-1, 0, 1], [-1, 2], [-1, 3]])
        self.assertEqual(delays[::8], [4.0, 3.0, 2.0, 2.0, 2.0])

    def test_animation_should_play_the_hurt_sound_on_its_only_frame_when_given_a_one_frame_hurt(self):
        monster = dict(MONSTER, actions=[dict(a, frames=[1]) if a['name'] == 'hurt' else a for a in MONSTER['actions']])

        actions, _events, _delays = build.animation(monster, self.placed)

        self.assertEqual([event for _layers, event in actions[24]], [2])

    def test_animation_should_play_the_move_sound_on_the_step_when_given_a_hopping_walk_without_a_motion(self):
        walk = {'name': 'walk', 'stretch': [0.8, 1.1, 1.0], 'lift': [0, 0.2, 0], 'delay': 25, 'step': 2}
        monster = dict(MONSTER, sounds=dict(MONSTER['sounds'], move='m.wav'),
                       actions=[walk if a['name'] == 'walk' else a for a in MONSTER['actions']])
        placed = self.placed | {('walk', side, index): (0, 0, 0, 1, 1)
                                for side in ('SW', 'NW') for index in range(3)}

        actions, events, _delays = build.animation(monster, placed)

        self.assertEqual(events[4], 'm.wav')
        self.assertEqual([event for _layers, event in actions[8]], [-1, -1, 4])

    def test_animation_should_draw_a_picture_for_each_roll_when_given_a_death_that_only_rolls(self):
        die = {'name': 'die', 'roll': [0, 45, 90], 'delay': 90}
        monster = dict(MONSTER, actions=[die if a['name'] == 'die' else a for a in MONSTER['actions']])
        placed = self.placed | {('die', side, index): (0, 0, 0, 1, 1)
                                for side in ('SW', 'NW') for index in range(3)}

        actions, _events, _delays = build.animation(monster, placed)

        self.assertEqual([event for _layers, event in actions[32]], [-1, 3, -1])

    def test_animation_should_draw_a_picture_for_each_flap_when_given_a_death_that_only_flaps(self):
        die = {'name': 'die', 'flap': [0, 30, 0], 'delay': 90}
        monster = dict(MONSTER, actions=[die if a['name'] == 'die' else a for a in MONSTER['actions']])
        placed = self.placed | {('die', side, index): (0, 0, 0, 1, 1)
                                for side in ('SW', 'NW') for index in range(3)}

        actions, _events, _delays = build.animation(monster, placed)

        self.assertEqual([event for _layers, event in actions[32]], [-1, 3, -1])

    def test_animation_should_draw_a_picture_for_each_spin_when_given_a_walk_that_only_spins(self):
        walk = {'name': 'walk', 'spin': [0, 120, 240], 'delay': 60}
        monster = dict(MONSTER, actions=[walk if a['name'] == 'walk' else a for a in MONSTER['actions']])
        placed = self.placed | {('walk', side, index): (0, 0, 0, 1, 1)
                                for side in ('SW', 'NW') for index in range(3)}

        actions, _events, _delays = build.animation(monster, placed)

        self.assertEqual([event for _layers, event in actions[8]], [-1, -1, -1])

    def test_animation_should_mark_only_the_hit_when_given_a_hit_on_the_last_frame(self):
        monster = dict(MONSTER, actions=[dict(a, hit=2) if a['name'] == 'attack' else a for a in MONSTER['actions']])

        actions, _events, _delays = build.animation(monster, self.placed)

        self.assertEqual([event for _layers, event in actions[16]], [-1, -1, 0])


def solid(width, height, color=RED):
    return Image.new('RGBA', (width, height), color)


class PackTests(unittest.TestCase):
    def test_pack_should_move_a_layer_one_pixel_when_given_an_odd_width_picture_moved_one_pixel(self):
        # Centers half a pixel either side of the feet: -0.5 and +0.5.
        drawn = {'a': (solid(3, 1), 0, 0), 'b': (solid(3, 1), 1, 0)}

        _images, placed = build.pack(drawn, build.palette_of([solid(3, 1)]), (2.0, 0.0))

        self.assertEqual((placed['a'][1], placed['b'][1]), (0, 1))

    def test_pack_should_keep_both_pictures_when_given_the_same_pixels_in_different_shapes(self):
        drawn = {'tall': (solid(2, 3), 0, 0), 'wide': (solid(3, 2), 0, 0), 'again': (solid(2, 3), 5, 5)}

        images, placed = build.pack(drawn, build.palette_of([solid(2, 3)]), (0.0, 0.0))

        self.assertEqual([(width, height) for width, height, _pixels in images], [(2, 3), (3, 2)])
        self.assertEqual([placed[key][0] for key in ('tall', 'wide', 'again')], [0, 1, 0])


class RaisedTests(unittest.TestCase):
    def test_raised_should_keep_the_feet_when_given_pictures_that_reach_less_than_below_pixels_below_them(self):
        drawn = {('idle', 'S', 0): (solid(1, 10), 0, 0), ('walk', 'S', 0): (solid(1, 10), 0, 2 + build.BELOW)}

        self.assertEqual(build.raised(drawn, 16.0), 16.0)

    def test_raised_should_move_the_feet_down_by_the_overreach_when_given_a_walk_picture_that_reaches_further(self):
        drawn = {('idle', 'S', 0): (solid(1, 10), 0, 0), ('walk', 'S', 0): (solid(1, 10), 0, 9 + build.BELOW)}

        self.assertEqual(build.raised(drawn, 16.0), 19.0)

    def test_raised_should_keep_the_feet_when_given_a_death_picture_that_reaches_further(self):
        drawn = {('idle', 'S', 0): (solid(1, 10), 0, 0), ('die', 'S', 0): (solid(1, 10), 0, 30 + build.BELOW)}

        self.assertEqual(build.raised(drawn, 16.0), 16.0)


class IndexedTests(unittest.TestCase):
    def test_indexed_should_keep_0_for_transparent_and_shift_colors_up_one_when_given_a_picture(self):
        picture = Image.new('RGBA', (3, 1))
        picture.putdata([CLEAR, RED, BLUE])
        palette = build.palette_of([picture])

        pixels = build.indexed(picture, palette)

        colors = palette.getpalette()
        self.assertEqual(pixels[0], 0)
        self.assertEqual([tuple(colors[(i - 1) * 3:i * 3]) for i in pixels[1:]], [RED[:3], BLUE[:3]])


class TablesTests(unittest.TestCase):
    def test_npc_identity_should_write_the_jobtbl_table_when_given_ids(self):
        source = tables.npc_identity([(b'JT_PORING', 1002.0), (b'JT_EMBER_IMP', 3990)])

        self.assertEqual(source, b'jobtbl = {\n\tJT_PORING = 1002,\n\tJT_EMBER_IMP = 3990,\n}\n')

    def test_job_names_should_escape_backslashes_and_quotes_when_given_sprites_in_folders(self):
        entries = [(b'JT_GIRL', b'\xbf\xa9\\a"b'), (b'JT_EMBER_IMP', b'EMBER_IMP')]

        source = tables.job_names(entries)

        self.assertEqual(source, b'JobNameTable = {\n\t[jobtbl.JT_GIRL] = "\xbf\xa9\\\\a\\"b",\n'
                                 b'\t[jobtbl.JT_EMBER_IMP] = "EMBER_IMP",\n}\n')
        self.assertEqual(table_entries(source), entries)

    def test_archived_should_skip_the_patch_archive_when_given_a_launcher_patched_client(self):
        class Archive:
            def __init__(self, data):
                self.data = data

            def read(self, _name):
                return self.data

        class PatchedClient:
            names = ['patch.grf', 'new.grf', 'data.grf']
            archives = [Archive(b'patch'), Archive(None), Archive(b'data')]

        self.assertEqual(tables.archived(PatchedClient(), 'npcidentity.lub'), b'data')

    def test_taken_should_name_each_sprite_whose_name_or_id_the_client_has_when_given_clashes(self):
        official = [(b'JT_PORING', 1002.0), (b'JT_WOLF', 1013.0)]
        added = [(b'JT_PORING', 3990, b'NEW_PORING'), (b'JT_NEW_WOLF', 1013, b'NEW_WOLF'),
                 (b'JT_EMBER_IMP', 3991, b'EMBER_IMP')]

        self.assertEqual(tables.taken(added, official), ['NEW_PORING', 'NEW_WOLF'])

    def test_reskinned_should_give_the_official_archer_our_sprite_when_a_monster_shoots_as_it(self):
        names = [(b'JT_KOBOLD_ARCHER', b'Kobold_Archer'), (b'JT_G_KOBOLD_ARCHER', b'KOBOLD_ARCHER')]

        self.assertEqual(tables.reskinned(names, {b'JT_G_KOBOLD_ARCHER': b'POACHER'}),
                         [(b'JT_KOBOLD_ARCHER', b'Kobold_Archer'), (b'JT_G_KOBOLD_ARCHER', b'POACHER')])

    def test_reskinned_should_stop_when_the_client_has_no_such_monster(self):
        with self.assertRaises(SystemExit):
            tables.reskinned([(b'JT_PORING', b'PORING')], {b'JT_NO_SUCH_ARCHER': b'POACHER'})

    def test_shooters_should_show_as_the_monster_they_shoot_as_when_given_every_sprite(self):
        mobs = dict(re.findall(r'^  - Id: (\d+)\n    AegisName: (\S+)$',
                               (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'), re.M))
        borrowed = dict(re.findall(r'^  - Mob: (\S+)\n    Sprite: (\S+)',
                                   (ROOT / 'db/import/mob_avail.yml').read_text(encoding='utf-8'), re.M))
        monsters = [json.loads(path.read_text(encoding='utf-8')) for path in (ROOT / 'deploy/sprites').glob('*.json')]
        shooters = [monster for monster in monsters if 'shoots_as' in monster]

        for monster in shooters:
            self.assertEqual(borrowed.get(mobs[str(monster['id'])]), monster['shoots_as'], monster['sprite'])
        spares = [monster['shoots_as'] for monster in shooters]
        self.assertEqual(len(spares), len(set(spares)))


class OutlineTests(unittest.TestCase):
    def test_outline_should_darken_only_the_pixels_below_and_right_when_given_a_lone_pixel(self):
        picture = Image.new('RGBA', (3, 3))
        picture.putpixel((1, 1), (200, 100, 40, 255))

        outlined = build.outline(picture)

        edge = (120, 60, 24, 255)
        self.assertEqual([outlined.getpixel(p) for p in ((2, 1), (1, 2))], [edge, edge])
        self.assertEqual([outlined.getpixel(p)[3] for p in ((0, 1), (1, 0), (0, 0), (2, 2))], [0, 0, 0, 0])


class CroppedTests(unittest.TestCase):
    def test_cropped_should_say_where_the_drawing_starts_when_given_one_clear_of_the_edges(self):
        picture = Image.new('RGBA', (6, 5))
        picture.paste((200, 100, 40, 255), (2, 1, 5, 3))

        part, left, top = build.cropped(picture, 'die W 9')

        self.assertEqual((part.size, left, top), ((3, 2), 2, 1))

    def test_cropped_should_name_the_picture_when_given_one_that_reaches_an_edge(self):
        for edge in ((0, 2), (5, 2), (2, 0), (2, 4)):
            picture = Image.new('RGBA', (6, 5))
            picture.putpixel(edge, (200, 100, 40, 255))

            with self.subTest(edge=edge), self.assertRaisesRegex(ValueError, 'die W 9'):
                build.cropped(picture, 'die W 9')


class ShrinkTests(unittest.TestCase):
    def test_shrink_should_make_each_pixel_opaque_or_clear_when_given_a_soft_edge(self):
        # 4x2 shrunk by 2: the left half three-quarters covered, the right half one-quarter covered.
        picture = Image.new('RGBA', (4, 2))
        for x, y in ((0, 0), (1, 0), (0, 1), (2, 0)):
            picture.putpixel((x, y), RED)

        self.assertEqual(list(build.shrink(picture, 2).get_flattened_data()), [RED, CLEAR])

    def test_shrink_should_keep_the_main_color_rather_than_blend_when_given_a_block_of_two_colors(self):
        picture = solid(2, 2)
        picture.putpixel((1, 1), BLUE)

        self.assertEqual(list(build.shrink(picture, 2).get_flattened_data()), [RED])

    def test_shrink_should_keep_the_darker_color_when_given_a_block_split_evenly(self):
        picture = solid(2, 2)
        picture.putpixel((0, 1), BLUE)
        picture.putpixel((1, 1), BLUE)

        self.assertEqual(list(build.shrink(picture, 2).get_flattened_data()), [BLUE])


class FlattenTests(unittest.TestCase):
    def test_padded_should_fill_each_gap_from_the_pieces_beside_it_when_given_a_texture_with_black_gaps(self):
        texture = Image.new('RGB', (5, 1))
        texture.putdata([(255, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 255)])

        filled = list(flatten.padded(texture).get_flattened_data())

        self.assertEqual(filled[:2] + filled[3:], [(255, 0, 0), (255, 0, 0), (0, 0, 255), (0, 0, 255)])
        self.assertEqual(filled[2][1], 0)
        self.assertGreater(min(filled[2][0], filled[2][2]), 100)

    def test_main_should_write_a_gray_texture_when_given_a_saturation_of_0(self):
        with tempfile.TemporaryDirectory() as folder:
            Image.new('RGB', (16, 16), (200, 60, 40)).save(Path(folder) / 'color.png')
            (Path(folder) / 'monster.json').write_text('{"texture": "color.png", "saturation": 0}', encoding='utf-8')

            flatten.main(Path(folder) / 'monster.json', folder)

            red, green, blue = Image.open(Path(folder) / 'color_flat.png').convert('RGB').getpixel((8, 8))
            self.assertEqual(red, green)
            self.assertEqual(green, blue)


if __name__ == '__main__':
    unittest.main()
