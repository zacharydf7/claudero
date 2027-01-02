"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import unittest
from pathlib import Path

import yaml

from test_database import act, sprite

_spec = importlib.util.spec_from_file_location('looks_build', Path(__file__).resolve().parent / 'looks' / 'build.py')
looks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(looks)

ROOT = Path(__file__).resolve().parent.parent
HEADS = ('Head_Top', 'Head_Mid', 'Head_Low', 'Costume_Head_Top', 'Costume_Head_Mid', 'Costume_Head_Low')


class FakeClient:
    def __init__(self, files):
        self.files = files

    def read(self, path):
        return self.files.get(path)


class PieceTests(unittest.TestCase):
    def test_piece_should_scale_mirror_and_tint_each_layer_when_given_an_act_that_asks_for_it(self):
        # A red then blue pixel, drawn twice as wide, mirrored and half transparent, and two layers that draw nothing.
        layers = [(0, -10, 0, True, 0, 2.0, 1.0, (255, 255, 255, 128), 0),
                  (0, 0, 5, False, 0, 1.0, 1.0, (255, 255, 255, 255), 0),
                  (0, 0, 0, False, 2, 1.0, 1.0, (255, 255, 255, 255), 0)]
        client = FakeClient({'body.spr': sprite((2, 0), 2, 1, [1, 2]), 'body.act': act(layers, (3, -40))})

        picture, left, top, anchor = looks.piece(client, 'body')

        self.assertEqual((left, top, anchor), (-2, -10, (3, -40)))
        self.assertEqual(list(picture.get_flattened_data()), [(0, 0, 255, 128)] * 2 + [(255, 0, 0, 128)] * 2)

    def test_piece_should_turn_a_layer_clockwise_when_its_act_has_an_angle(self):
        layers = [(0, 0, 0, False, 0, 1.0, 1.0, (255, 255, 255, 255), 90)]
        client = FakeClient({'body.spr': sprite((2, 0), 2, 1, [1, 2]), 'body.act': act(layers, (0, 0))})

        picture = looks.piece(client, 'body')[0]

        self.assertEqual(picture.size, (1, 2))
        self.assertEqual(list(picture.get_flattened_data()), [(255, 0, 0, 255), (0, 0, 255, 255)])

    def test_piece_should_give_none_when_given_a_sprite_the_client_lacks(self):
        self.assertIsNone(looks.piece(FakeClient({}), 'body'))


class GearTests(unittest.TestCase):
    def test_import_headgear_should_have_a_look_the_client_draws_when_given_its_view(self):
        def items(path):
            return yaml.load((ROOT / path).read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)['Body']

        official = {item['Id']: item for item in items('db/re/item_db_equip.yml')}
        gear = json.loads((ROOT / 'portal/src/looks.json').read_text(encoding='utf-8'))['gear']
        # An override that leaves out View or Locations keeps the official item's.
        worn = [{**official.get(item['Id'], {}), **item} for item in items('db/import/item_db.yml')]
        missing = [(item['Id'], item['View']) for item in worn if item.get('View')
                   and any((item.get('Locations') or {}).get(head) for head in HEADS) and f"M{item['View']}" not in gear]

        self.assertEqual(missing, [])


if __name__ == '__main__':
    unittest.main()
