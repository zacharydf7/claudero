"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest

from grf import build_grf, read_grf


class GrfTests(unittest.TestCase):
    def test_build_grf_should_round_trip_files_when_given_ascii_and_korean_names(self):
        files = {
            "data\\clientinfo.xml": b"<clientinfo/>",
            "data\\texture\\유저인터페이스\\item\\red_potion.bmp": bytes(range(256)) * 4,
            "data\\empty.txt": b"",
        }

        self.assertEqual(read_grf(build_grf(files)), files)

    def test_build_grf_should_produce_identical_bytes_when_given_same_files_in_any_order(self):
        first = build_grf({"data\\a.txt": b"a", "data\\b.txt": b"b"})
        second = build_grf({"data\\b.txt": b"b", "data\\a.txt": b"a"})

        self.assertEqual(first, second)

    def test_build_grf_should_write_classic_header_when_called(self):
        archive = build_grf({"data\\a.txt": b"a"})

        self.assertEqual(archive[:16], b"Master of Magic\0")
        self.assertEqual(archive[42:46], b"\x00\x02\x00\x00")


if __name__ == "__main__":
    unittest.main()
