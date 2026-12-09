"""Writes GRF archives (version 0x200), the format the game client reads its data/ files from.

Layout: a 46-byte header, then each file zlib-compressed, then the zlib-compressed file table. Offsets are relative
to the end of the header. Output is deterministic (sorted names, fixed compression level), so an unchanged patch
keeps the same checksum and the launcher doesn't download it again.
"""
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


def read_grf(data: bytes) -> dict[str, bytes]:
    """Reads a version 0x200 GRF without encryption (what build_grf writes)."""
    if data[:16] != SIGNATURE:
        raise ValueError("Not a GRF archive")
    table_offset, seed, stored_count, version = struct.unpack("<IIII", data[30:HEADER_SIZE])
    if version != VERSION:
        raise ValueError(f"Unsupported GRF version {version:#x}")
    position = HEADER_SIZE + table_offset
    packed_size, table_size = struct.unpack("<II", data[position:position + 8])
    table = zlib.decompress(data[position + 8:position + 8 + packed_size])
    files = {}
    cursor = 0
    while cursor < table_size:
        end = table.index(b"\0", cursor)
        name = table[cursor:end].decode("cp949")
        packed, _aligned, size, _flags, offset = struct.unpack("<IIIBI", table[end + 1:end + 18])
        start = HEADER_SIZE + offset
        files[name] = zlib.decompress(data[start:start + packed])[:size]
        cursor = end + 18
    if len(files) != stored_count - seed - 7:
        raise ValueError("GRF file count doesn't match its table")
    return files
