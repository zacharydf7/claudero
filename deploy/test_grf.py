"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest

import os
import struct
import tempfile
import zlib

from grf import ClientGrf, build_grf


def grf_300(files):
    """A version 0x300 archive, as the client's data.grf is laid out."""
    body = bytearray()
    table = bytearray()
    for name, data in files.items():
        packed = zlib.compress(data)
        table += name.encode("cp949") + b"\0" + struct.pack("<IIIBQ", len(packed), len(packed), len(data), 1, len(body))
        body += packed
    packed_table = zlib.compress(bytes(table))
    header = b"Event Horizon\0\0\0" + bytes(14) + struct.pack("<QII", len(body), len(files) + 7, 0x300)
    return header + bytes(body) + bytes(4) + struct.pack("<II", len(packed_table), len(table)) + packed_table


def opened(archive):
    """A ClientGrf for the archive's bytes, from a temporary file."""
    handle, path = tempfile.mkstemp(suffix=".grf")
    with os.fdopen(handle, "wb") as file:
        file.write(archive)
    grf = ClientGrf(path)
    return grf, path


class GrfTests(unittest.TestCase):
    def test_build_grf_should_round_trip_files_when_given_ascii_and_korean_names(self):
        files = {
            "data\\clientinfo.xml": b"<clientinfo/>",
            "data\\texture\\유저인터페이스\\item\\red_potion.bmp": bytes(range(256)) * 4,
            "data\\empty.txt": b"",
        }

        grf, path = opened(build_grf(files))
        try:
            self.assertEqual({name: grf.read(name) for name in files}, files)
            self.assertEqual(len(grf.entries), len(files))
        finally:
            grf.data.close()
            os.remove(path)

    def test_build_grf_should_produce_identical_bytes_when_given_same_files_in_any_order(self):
        first = build_grf({"data\\a.txt": b"a", "data\\b.txt": b"b"})
        second = build_grf({"data\\b.txt": b"b", "data\\a.txt": b"a"})

        self.assertEqual(first, second)

    def test_build_grf_should_write_classic_header_when_called(self):
        archive = build_grf({"data\\a.txt": b"a"})

        self.assertEqual(archive[:16], b"Master of Magic\0")
        self.assertEqual(archive[42:46], b"\x00\x02\x00\x00")

    def test_client_grf_should_read_files_whatever_their_case_when_given_a_version_200_archive(self):
        grf, path = opened(build_grf({"data\\Poring.SPR": b"sprite"}))
        try:
            self.assertEqual(grf.read("DATA\\poring.spr"), b"sprite")
            self.assertIsNone(grf.read("data\\missing.spr"))
        finally:
            grf.data.close()
            os.remove(path)

    def test_client_grf_should_read_files_when_given_a_version_300_archive(self):
        files = {"data\\texture\\유저인터페이스\\item\\빨간포션.bmp": b"BM" + bytes(100), "data\\b.txt": b"b"}
        grf, path = opened(grf_300(files))
        try:
            for name, data in files.items():
                self.assertEqual(grf.read(name), data)
        finally:
            grf.data.close()
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
