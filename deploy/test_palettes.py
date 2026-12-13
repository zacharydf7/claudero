"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import colorsys
import importlib.util
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('palettes_build', Path(__file__).resolve().parent / 'palettes/build.py')
palettes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(palettes)


def palette(colors=None):
    """A 1024-byte palette, gray everywhere but the slots colors gives {slot: (r, g, b)}."""
    out = bytearray(bytes((128, 128, 128, 0)) * 256)
    for i, rgb in (colors or {}).items():
        out[4 * i:4 * i + 3] = bytes(rgb)
    return bytes(out)


def ramp(start, rgbs):
    return {start + k: rgb for k, rgb in enumerate(rgbs)}


ORANGE = [(250, 200, 150), (220, 150, 100), (180, 100, 60), (120, 60, 30)]
STEEL = [(220, 215, 215), (180, 175, 175), (140, 135, 135)]


class RampsTests(unittest.TestCase):
    def test_ramps_should_return_runs_of_differing_slots_when_given_palettes(self):
        base = palette(ramp(10, ORANGE))
        other = palette({**ramp(10, [(0, 0, 255)] * 4), 20: (1, 2, 3), 21: (1, 2, 3)})
        self.assertEqual(palettes.ramps([base, other]), [[10, 11, 12, 13], [20, 21]])


class RecolorTests(unittest.TestCase):
    def setUp(self):
        self.base = palette({**ramp(10, ORANGE), **ramp(30, STEEL)})
        self.out = palettes.recolor(self.base, [[10, 11, 12, 13], [30, 31, 32]], 0.62, 0.6, 0.58, 0.1)

    def hls(self, i):
        return colorsys.rgb_to_hls(*(c / 255 for c in self.out[4 * i:4 * i + 3]))

    def test_recolor_should_keep_other_slots_when_called(self):
        self.assertEqual(self.out[:40], self.base[:40])
        self.assertEqual(self.out[56:120], self.base[56:120])

    def test_recolor_should_span_target_ramp_light_to_dark_when_given_colorful_run(self):
        lights = [self.hls(i)[1] for i in range(10, 14)]
        self.assertAlmostEqual(lights[0], 0.58, delta=0.01)
        self.assertAlmostEqual(lights[-1], 0.1, delta=0.01)
        self.assertEqual(lights, sorted(lights, reverse=True))
        self.assertTrue(all(abs(self.hls(i)[0] - 0.62) < 0.02 for i in range(10, 14)))

    def test_recolor_should_only_tint_when_given_gray_run(self):
        for i in range(30, 33):
            before = colorsys.rgb_to_hls(*(c / 255 for c in self.base[4 * i:4 * i + 3]))
            self.assertAlmostEqual(self.hls(i)[1], before[1] * 0.9, delta=0.01)
            self.assertLessEqual(self.hls(i)[2], palettes.TINT + 0.01)


    def test_recolor_should_recolor_fully_when_given_only_gray_runs(self):
        out = palettes.recolor(self.base, [[30, 31, 32]], 0.62, 0.6, 0.58, 0.1)
        lights = [colorsys.rgb_to_hls(*(c / 255 for c in out[4 * i:4 * i + 3]))[1] for i in range(30, 33)]
        self.assertAlmostEqual(lights[0], 0.58, delta=0.01)
        self.assertAlmostEqual(lights[-1], 0.1, delta=0.01)


class GenerateTests(unittest.TestCase):
    def colors(self, count):
        return {n: palette(ramp(10, [(n * 25, 100, 50)] * 3)) for n in range(count)}

    def test_generate_should_fill_up_to_top_when_given_four_colors(self):
        out = palettes.generate({('기사', '남'): self.colors(4)})
        self.assertEqual(sorted(out), sorted('기사_남_%d.pal' % n for n in range(4, palettes.TOP + 1)))

    def test_generate_should_keep_client_colors_when_given_more_than_four(self):
        out = palettes.generate({('초보자', '여'): self.colors(9)})
        self.assertEqual(sorted(out), ['초보자_여_10.pal', '초보자_여_11.pal', '초보자_여_9.pal'])
        runs = palettes.ramps([self.colors(4)[n] for n in range(4)])
        self.assertEqual(out['초보자_여_9.pal'], palettes.recolor(self.colors(1)[0], runs, *palettes.TARGETS[7][1:]))

    def test_generate_should_fill_from_first_missing_color_when_given_two_colors(self):
        out = palettes.generate({('성투사', '남'): self.colors(2)})
        self.assertEqual(sorted(out), sorted('성투사_남_%d.pal' % n for n in range(2, palettes.TOP + 1)))

    def test_generate_should_skip_set_when_given_one_color(self):
        self.assertEqual(palettes.generate({('검사', '남'): self.colors(1)}), {})


class PaletteSetsTests(unittest.TestCase):
    def test_palette_sets_should_group_outfit_palettes_when_given_grf_names(self):
        pal = palette()
        files = {'data\\palette\\몸\\기사_남_0.pal': pal, 'data\\palette\\몸\\기사_남_1.pal': pal,
                 'data\\palette\\몸\\기사_남_0_1.pal': pal, 'data\\palette\\몸\\costume_1\\기사_남_0.pal': pal,
                 'data\\palette\\머리\\머리1_남_0.pal': pal}
        self.assertEqual(palettes.palette_sets(files), {('기사', '남'): {0: pal, 1: pal}})


if __name__ == '__main__':
    unittest.main()
