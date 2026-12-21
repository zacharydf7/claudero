"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest

import iro

HAT = 'data\\sprite\\악세사리\\남\\남_hat.'
ICON = iro.UI + 'item\\cap.bmp'


def entries(**flags):
    """An archive's file table with each name's flags: 1 is a file, 3 and 5 are encrypted ones."""
    return {name.lower(): (0, 0, flag, 0) for name, flag in flags.items()}


class MissingTests(unittest.TestCase):
    def test_missing_should_copy_only_what_the_client_lacks_when_given_files_it_has(self):
        names = {ICON, iro.UI + 'item\\old.bmp'}

        copied = iro.missing(names, lambda name: name.endswith('old.bmp'), entries(**{n: 1 for n in names}))

        self.assertEqual(copied, [ICON])

    def test_missing_should_copy_encrypted_files_when_given_their_flags(self):
        copied = iro.missing({ICON}, lambda name: False, entries(**{ICON: 3}))

        self.assertEqual(copied, [ICON])

    def test_missing_should_leave_out_a_sprite_when_given_one_whose_other_half_neither_has(self):
        copied = iro.missing({HAT + 'spr', HAT + 'act'}, lambda name: False, entries(**{HAT + 'act': 1}))

        self.assertEqual(copied, [])

    def test_missing_should_copy_one_half_of_a_sprite_when_given_a_client_that_has_the_other(self):
        copied = iro.missing({HAT + 'spr', HAT + 'act'}, lambda name: name == HAT + 'act', entries(**{HAT + 'spr': 1}))

        self.assertEqual(copied, [HAT + 'spr'])


class CandidatesTests(unittest.TestCase):
    def test_candidates_should_list_icon_picture_drop_and_both_sexes_sprites_when_given_a_resource_and_a_view(self):
        names = iro.candidates({'cap'}, {'_hat'})

        self.assertEqual(len(names), 8)
        self.assertIn(ICON, names)
        self.assertIn(HAT + 'act', names)
        self.assertIn('data\\sprite\\악세사리\\여\\여_hat.spr', names)


if __name__ == '__main__':
    unittest.main()
