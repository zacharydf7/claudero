"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('stars_build', Path(__file__).resolve().parent / 'stars' / 'build.py')
stars = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stars)

SCRIPT = stars.SCRIPT.read_text(encoding='utf-8')
PORTAL = (stars.ROOT / 'portal/src/journal.ts').read_text(encoding='utf-8')


class StarTests(unittest.TestCase):
    DATA = json.loads(stars.JSON_OUT.read_text(encoding='utf-8'))
    QUESTS, TITLES = stars.chronicle([(row['map'], row['name']) for row in DATA['maps']])

    def test_quests_should_be_up_to_date_when_built_from_the_acts(self):
        self.assertEqual({row['map']: row['quests'] for row in self.DATA['maps']}, self.QUESTS)
        self.assertEqual(self.DATA['quests'], {str(quest): title for quest, title in self.TITLES.items()})

    def test_quests_should_count_on_every_floor_when_a_dungeon_has_them(self):
        self.assertIn(90201, self.QUESTS['a3_root01'])
        self.assertEqual(self.QUESTS['a3_root01'], self.QUESTS['a3_root02'])

    def test_quests_should_count_on_one_map_when_they_span_several(self):
        for quest, place in stars.SPANNING_QUESTS.items():
            maps = [row['name'] for row in self.DATA['maps'] if quest in row['quests']]
            self.assertEqual({stars.FLOOR.sub('', name) for name in maps}, {place}, self.TITLES[quest])

    def test_quests_should_leave_out_features_and_classes_when_an_act_has_them(self):
        self.assertFalse({quest for quest in self.TITLES if quest >= 98000 or quest in stars.NOT_CHRONICLED})

    def test_maps_should_have_quests_when_they_are_not_known_to_have_none(self):
        none = {stars.FLOOR.sub('', row['name']) for row in self.DATA['maps'] if not row['quests']}
        self.assertEqual(none, {'Webwood', 'Drowned Isle', "Allfather's Temple", 'Einherjar Forge', 'Lutie Snowfield',
                                'Toy Factory'})

    def test_star_names_should_agree_in_the_script_and_the_portal_when_given_their_bits(self):
        def names(text, pattern):
            return re.findall(r'"([^"]*)"', re.search(pattern, text)[1])

        self.assertEqual(names(SCRIPT, r'setarray \$@StarStar\$, (.*);'), names(PORTAL, r'STAR_NAMES = \[(.*)\];'))


if __name__ == '__main__':
    unittest.main()
