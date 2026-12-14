"""Writes GRF archives (version 0x200), the format the game client reads its data/ files from, and reads the client's
own (0x200 or 0x300) without loading them whole.

Layout: a 46-byte header, then each file zlib-compressed, then the zlib-compressed file table. Offsets are relative
to the end of the header. Output is deterministic (sorted names, fixed compression level), so an unchanged patch
keeps the same checksum and the launcher doesn't download it again.

Version 0x300, which the client's data.grf and new.grf use, has a different signature, a 64-bit table offset in the
header, 4 more bytes before the table and 64-bit file offsets in it.
"""
import mmap
import struct
import zlib

SIGNATURE = b"Master of Magic\0"
HEADER_SIZE = 46
VERSION = 0x200
FLAG_FILE = 0x01


def build_grf(files: dict[str, bytes]) -> bytes:
    """Builds a GRF from {"data\\\\clientinfo.xml": content, ...}; names use backslashes and are stored as CP949."""
    body = bytearray()
    table = bytearray()
    for name in sorted(files, key=str.lower):
        compressed = zlib.compress(files[name], 9)
        table += name.encode("cp949") + b"\0"
        # compressed size, size aligned to 8 bytes (only used by encrypted entries), real size, flags, offset
        table += struct.pack("<IIIBI", len(compressed), len(compressed), len(files[name]), FLAG_FILE, len(body))
        body += compressed

    packed_table = zlib.compress(bytes(table), 9)
    # The file count is stored as count + seed + 7, with a seed of 0.
    header = SIGNATURE + bytes(14) + struct.pack("<IIII", len(body), 0, len(files) + 7, VERSION)
    return header + bytes(body) + struct.pack("<II", len(packed_table), len(table)) + packed_table


class ClientGrf:
    """One of the client's archives, mapped into memory: its file table up front, each file read when asked for.
    Names are looked up without regard to case, as the client does."""

    def __init__(self, path):
        with open(path, "rb") as file:
            self.data = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
        version = struct.unpack("<I", self.data[42:HEADER_SIZE])[0]
        if version == 0x300:
            position = HEADER_SIZE + struct.unpack("<Q", self.data[30:38])[0] + 4
            entry = struct.Struct("<IIIBQ")
        elif version == VERSION and self.data[:16] == SIGNATURE:
            position = HEADER_SIZE + struct.unpack("<I", self.data[30:34])[0]
            entry = struct.Struct("<IIIBI")
        else:
            raise ValueError(f"Unsupported GRF version {version:#x}")
        packed_size, table_size = struct.unpack("<II", self.data[position:position + 8])
        table = zlib.decompress(self.data[position + 8:position + 8 + packed_size])
        self.entries = {}   # lowercased name: (compressed size, size, flags, offset)
        cursor = 0
        while cursor < table_size:
            end = table.index(b"\0", cursor)
            packed, _aligned, size, flags, offset = entry.unpack_from(table, end + 1)
            self.entries[table[cursor:end].decode("cp949", "replace").lower()] = (packed, size, flags, offset)
            cursor = end + 1 + entry.size

    def read(self, name):
        """The file's bytes, or None if the archive doesn't have it."""
        found = self.entries.get(name.lower())
        if found is None or not found[2] & FLAG_FILE:
            return None
        packed, size, _flags, offset = found
        start = HEADER_SIZE + offset
        return zlib.decompress(self.data[start:start + packed])[:size]
