"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]


def placed(script, map_name, name):
    text = (ROOT / 'npc/custom' / script).read_text(encoding='utf-8')
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^{map_name},(\d+),(\d+),\d\t(?:script|duplicate\(\S.*?\))\t{name}\d?\t', text, re.M)]


class QuestPlaceTests(unittest.TestCase):
    """What players walk to for the quests that used to wait for a random event."""

    def test_places_should_be_reachable_when_given_the_quests_giver(self):
        for script, map_name, giver, name, count in (
            ('greenwood.txt', 'a1_fild01', (264, 103), '#gwgang', 3),
            ('spore_hollow.txt', 'a1_fild02', (222, 334), 'Sleeping Glowcaps#sh', 3),
            ('haunted_woods.txt', 'a1_fild04', (42, 219), '#hwlight', 5),
            ('haunted_woods.txt', 'a1_fild04', (284, 355), 'Bell Rope#hw', 1),
        ):
            with self.subTest(name):
                places = placed(script, map_name, name)
                self.assertEqual(len(places), count)
                found = reachable(map_name, giver)
                self.assertEqual([at for at in places if at not in found], [])

    def test_candles_should_have_a_straight_path_when_given_any_cell_that_lights_them(self):
        found = reachable('a1_fild04', (42, 219))
        ways = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1) if (x, y) != (0, 0)]
        for x, y in placed('haunted_woods.txt', 'a1_fild04', '#hwlight'):
            for at in [(x + i, y + j) for i in range(-3, 4) for j in range(-3, 4) if (x + i, y + j) in found]:
                self.assertTrue(any(all((at[0] + a * 3 * k, at[1] + b * 3 * k) in found for k in range(1, 6))
                                    for a, b in ways), at)
