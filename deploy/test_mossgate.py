"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from itertools import permutations
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'npc/custom/mossgate.txt'


class GardenBedTests(unittest.TestCase):
    def test_garden_beds_should_have_one_solution_when_given_any_hidden_pattern(self):
        script = SCRIPT.read_text(encoding='utf-8')
        likes = [int(n) for n in re.search(r'setarray \$@MossLikes, ([\d, ]+);', script)[1].split(', ')]
        patterns = re.findall(r'"(\d+)"', re.search(r'setarray \.Hide\$, (.*?);', script)[1])
        self.assertTrue(patterns)
        for pattern in patterns:
            # A seed suits another seed's bed when the two traits that bed shows are the same for both.
            shows = [7 & ~(1 << int(hidden)) for hidden in pattern]
            fits = [seeds for seeds in permutations(range(5))
                    if all(likes[seed] & shows[bed] == likes[bed] & shows[bed] for bed, seed in enumerate(seeds))]
            self.assertEqual(fits, [(0, 1, 2, 3, 4)], pattern)
