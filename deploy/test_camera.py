import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))
import camera  # noqa: E402

CLIENT = Path('c:/Games/ClaudeRO')


class CameraTests(unittest.TestCase):
    @unittest.skipUnless(CLIENT.is_dir(), 'needs the game client')
    def test_camera_table_should_be_up_to_date_when_built_from_the_client_and_the_maps(self):
        self.assertEqual(camera.OUT.read_bytes().splitlines(), camera.table(camera.Client(CLIENT)).splitlines(),
                         'run deploy/camera.py')

    def test_camera_table_should_widen_only_the_maps_without_a_view_of_their_own_when_shipped(self):
        lines = re.findall(r'^([^\s#/]+)\.rsw#\s*(\d+)#\s*(\d+)#', camera.OUT.read_text('cp949'), re.M)
        reach = {name: int(nearest) + int(further) for name, nearest, further in lines}
        self.assertEqual(len(lines), len(reach), 'a map is listed twice')
        self.assertEqual({clone[0]: reach.get(clone[0]) for clone in camera.maps.CLONES},
                         {clone[0]: 600 for clone in camera.maps.CLONES})
        self.assertEqual((reach['prontera'], reach['abbey01'], reach.get('prt_in')), (600, 420, None))


if __name__ == '__main__':
    unittest.main()
