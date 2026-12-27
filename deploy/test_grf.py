"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import unittest

import hashlib
import os
import random
import struct
import tempfile
import zlib
from pathlib import Path

import grf as grf_module
from grf import ClientGrf, build_grf


def grf_300(files, flags=1, encrypted=None):
    """A version 0x300 archive, as the client's data.grf is laid out, with each file's compressed bytes padded to 8
    and passed through encrypted when given."""
    entries = []
    for name, data in files.items():
        packed = zlib.compress(data)
        stored = encrypted(packed + bytes(-len(packed) % 8)) if encrypted else packed
        entries.append((name, stored, len(packed), len(data)))
    return archive_300(entries, flags)


def archive_300(entries, flags):
    """A version 0x300 archive of (name, stored bytes, compressed length, size) entries, all with the same flags."""
    body = bytearray()
    table = bytearray()
    for name, stored, packed, size in entries:
        table += name.encode("cp949") + b"\0" + struct.pack("<IIIBQ", packed, len(stored), size, flags, len(body))
        body += stored
    packed_table = zlib.compress(bytes(table))
    header = b"Event Horizon\0\0\0" + bytes(14) + struct.pack("<QII", len(body), len(entries) + 7, 0x300)
    return header + bytes(body) + bytes(4) + struct.pack("<II", len(packed_table), len(table)) + packed_table


# A real entry from iRO's data.grf (a 441-byte NPC list) with mixed encryption, as stored: 260 compressed bytes padded
# to 264. Long enough that DES falls on one block in four after the first 20 and one plain block is shuffled.
ENCRYPTED = bytes.fromhex(
    "6dc9c7c292b155a036acff0b6b27e1fd8eb2c8982f4e0e2edf6ef89d3134e4de8d87d3ad5ab863b897fe767ec2694ebae0ea"
    "fdaec7d3ca2e39a425f4dddae4ca357811e58c717b382b203e32672e0abbb8a49983c734da6c9bd19ec2878f0b6312c08e93"
    "d69cdf1c8442d653dc46bcabec6dee2f42ecd544f0f729f2c02e070494934200b20e2cfff4f5ccaa230b16c72cbb78b0d9aa"
    "1e14dfbd9c31fc3518b5dcab1d2b5537fddaf0ecf8f91d2f15b69ede727ecb4d3d0d2303031303132373802706cb3c0039a5"
    "e7e0364d889d45a999299979f1d9a545c55067f9c607b97aab78ff856f9207544314815d9e5f99980376ba95097f57a4a397"
    "272f172f1700bc26d9a114100b41"
)
ENCRYPTED_SHA256 = "af0fbd3f818534fffefa35629c3cd40c3547cf665ec18f49e23f13ddb500c93c"


def des_blocks(data, count):
    """The first count 8-byte blocks put through Gravity's DES, which is its own inverse, so this encrypts them."""
    return b"".join(grf_module._des_block(data[i:i + 8]) if i < count * 8 else data[i:i + 8]
                    for i in range(0, len(data), 8))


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

    def test_build_grf_should_read_the_file_when_given_its_path(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "a.txt")
            path.write_bytes(b"content")

            self.assertEqual(build_grf({"data\\a.txt": path}), build_grf({"data\\a.txt": b"content"}))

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

    def test_client_grf_should_decrypt_files_when_given_header_encrypted_entries(self):
        files = {"data\\a.bmp": random.Random(1).randbytes(1000)}
        grf, path = opened(grf_300(files, flags=5, encrypted=lambda data: des_blocks(data, 20)))
        try:
            self.assertEqual(grf.read("data\\a.bmp"), files["data\\a.bmp"])
        finally:
            grf.data.close()
            os.remove(path)

    def test_client_grf_should_decrypt_files_when_given_a_small_mixed_encrypted_entry(self):
        # Under 100 compressed bytes, mixed encryption puts every block through DES.
        files = {"data\\b.txt": b"hello " * 5}
        grf, path = opened(grf_300(files, flags=3, encrypted=lambda data: des_blocks(data, len(data))))
        try:
            self.assertEqual(grf.read("data\\b.txt"), files["data\\b.txt"])
        finally:
            grf.data.close()
            os.remove(path)

    def test_client_grf_should_decrypt_a_real_entry_when_given_one_with_mixed_encryption(self):
        grf, path = opened(archive_300([("data\\npc.txt", ENCRYPTED, 260, 441)], flags=3))
        try:
            self.assertEqual(hashlib.sha256(grf.read("data\\npc.txt")).hexdigest(), ENCRYPTED_SHA256)
        finally:
            grf.data.close()
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
