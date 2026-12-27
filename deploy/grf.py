"""Writes GRF archives (version 0x200), the format the game client reads its data/ files from, and reads the client's
own (0x200 or 0x300) without loading them whole.

Layout: a 46-byte header, then each file zlib-compressed, then the zlib-compressed file table. Offsets are relative
to the end of the header. Output is deterministic (sorted names, fixed compression level), so an unchanged patch
keeps the same checksum and the launcher doesn't download it again.

Version 0x300, which the client's data.grf and new.grf use, has a different signature, a 64-bit table offset in the
header, 4 more bytes before the table and 64-bit file offsets in it.

Some official archives (iRO's data.grf, for one) encrypt files with Gravity's one-round DES, which ClientGrf undoes
as rAthena's src/common/grfio.cpp and des.cpp do. The tables below are des.cpp's.
"""
import io
import mmap
import struct
import zlib
from pathlib import Path

SIGNATURE = b"Master of Magic\0"
HEADER_SIZE = 46
VERSION = 0x200
FLAG_FILE = 0x01
FLAG_MIXED = 0x02    # DES on the first 20 blocks, then on one block in every few and a shuffle on others
FLAG_HEADER = 0x04   # DES on the first 20 blocks only

_IP = (
    58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6, 64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1, 59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5, 63, 55, 47, 39, 31, 23, 15, 7,
)
_FP = (
    40, 8, 48, 16, 56, 24, 64, 32, 39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30, 37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28, 35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26, 33, 1, 41, 9, 49, 17, 57, 25,
)
_TP = (
    16, 7, 20, 21, 29, 12, 28, 17, 1, 15, 23, 26, 5, 18, 31, 10,
    2, 8, 24, 14, 32, 27, 3, 9, 19, 13, 30, 6, 22, 11, 4, 25,
)
_S_BOXES = (
    bytes.fromhex("ef0341fdd8741e4726effb22b3d8841e39aca76062c1cdba5c969059053b7a85"
                  "40fd1ec8e78a8b21da43649f2d14b172f55bc8b69c3776ec39a0a305526e0fd9"),
    bytes.fromhex("a7dd0d789e0be3956036364ff9605aa31124d287c85275ecbbc14cba24fe8f19"
                  "da1366af49d090068c6afb91378d0d78bf4911f423e5ce3b55bca257e82274ce"),
    bytes.fromhex("2ceac1bf4a241fc27947a27cb6d9681580565d0133fdf4aede30079be5839b68"
                  "49b42e831fc2b57ca219d8e57c2f83daf76b90fec4015a9761a63d400b58e63d"),
    bytes.fromhex("4dd1b20f28bde478f64a0f938b17d1a43aecc93593567ecb5520a0fe6c891762"
                  "17624bb1b4ded187c9143c4a7ea8e27da09ff65c6a098df00fe35325953628cb"),
)
_MASK = (0x80, 0x40, 0x20, 0x10, 0x08, 0x04, 0x02, 0x01)
# Byte swaps the shuffled blocks use; swapping twice gives the byte back.
_SWAP = dict([(0x00, 0x2B), (0x01, 0x68), (0x48, 0x77), (0x60, 0xFF), (0x6C, 0x80), (0xB9, 0xC0), (0xEB, 0xFE)])
_SWAP.update({b: a for a, b in _SWAP.items()})


def _permute(block, table, to=0):
    out = [0] * 8
    for i, j in enumerate(table):
        if block[(j - 1) >> 3] & _MASK[(j - 1) & 7]:
            out[(i >> 3) + to] |= _MASK[i & 7]
    return out


def _des_block(block):
    """Gravity's one-round DES on an 8-byte block, which undoes itself."""
    b = _permute(block, _IP)
    e = [((b[7] << 5) | (b[4] >> 3)) & 0x3f, ((b[4] << 1) | (b[5] >> 7)) & 0x3f,
         ((b[4] << 5) | (b[5] >> 3)) & 0x3f, ((b[5] << 1) | (b[6] >> 7)) & 0x3f,
         ((b[5] << 5) | (b[6] >> 3)) & 0x3f, ((b[6] << 1) | (b[7] >> 7)) & 0x3f,
         ((b[6] << 5) | (b[7] >> 3)) & 0x3f, ((b[7] << 1) | (b[4] >> 7)) & 0x3f]
    s = [(_S_BOXES[i][e[i * 2]] & 0xf0) | (_S_BOXES[i][e[i * 2 + 1]] & 0x0f) for i in range(4)] + [0] * 4
    f = _permute(s, _TP, 4)
    return bytes(_permute([b[0] ^ f[4], b[1] ^ f[5], b[2] ^ f[6], b[3] ^ f[7]] + b[4:], _FP))


def _decode(data, mixed, packed):
    """An encrypted entry's bytes (its aligned length) made plain, as rAthena's grfio.cpp does: DES on the first 20
    blocks, and with mixed encryption also on one block in every few after them, with one in seven of the rest
    shuffled. packed is the entry's compressed length, which sets how many blocks apart the DES ones are."""
    out = bytearray(data)
    digits = len(str(packed))
    cycle = 1 if digits < 3 else digits + 1 if digits < 5 else digits + 9 if digits < 7 else digits + 15
    plain = -1
    for i in range(len(data) // 8):
        block = out[i * 8:i * 8 + 8]
        if i < 20 or (mixed and i % cycle == 0):
            out[i * 8:i * 8 + 8] = _des_block(block)
        elif mixed:
            plain += 1
            if plain % 7 == 0 and plain:
                out[i * 8:i * 8 + 8] = bytes([block[3], block[4], block[6], block[0], block[1], block[2], block[5],
                                             _SWAP.get(block[7], block[7])])
        else:
            break
    return bytes(out)


def write_grf(archive, files: dict[str, bytes | Path]) -> None:
    """Writes a GRF to an open file from {"data\\\\clientinfo.xml": content or the file that has it, ...}; names use
    backslashes and are stored as CP949. Files are read one at a time, so a large archive is never in memory whole."""
    archive.write(bytes(HEADER_SIZE))
    table, end = bytearray(), 0
    for name in sorted(files, key=str.lower):
        content = files[name].read_bytes() if isinstance(files[name], Path) else files[name]
        compressed = zlib.compress(content, 9)
        table += name.encode("cp949") + b"\0"
        # compressed size, size aligned to 8 bytes (only used by encrypted entries), real size, flags, offset
        table += struct.pack("<IIIBI", len(compressed), len(compressed), len(content), FLAG_FILE, end)
        archive.write(compressed)
        end += len(compressed)

    packed_table = zlib.compress(bytes(table), 9)
    archive.write(struct.pack("<II", len(packed_table), len(table)) + packed_table)
    archive.seek(0)
    # The file count is stored as count + seed + 7, with a seed of 0.
    archive.write(SIGNATURE + bytes(14) + struct.pack("<IIII", end, 0, len(files) + 7, VERSION))


def build_grf(files: dict[str, bytes | Path]) -> bytes:
    """The same archive as bytes, for a small one."""
    archive = io.BytesIO()
    write_grf(archive, files)
    return archive.getvalue()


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
        self.entries = {}   # lowercased name: (compressed size, size, flags, offset, size aligned to 8 bytes)
        cursor = 0
        while cursor < table_size:
            end = table.index(b"\0", cursor)
            packed, aligned, size, flags, offset = entry.unpack_from(table, end + 1)
            self.entries[table[cursor:end].decode("cp949", "replace").lower()] = (packed, size, flags, offset, aligned)
            cursor = end + 1 + entry.size

    def read(self, name):
        """The file's bytes, or None if the archive doesn't have it."""
        found = self.entries.get(name.lower())
        if found is None or not found[2] & FLAG_FILE:
            return None
        packed, size, flags, offset, aligned = found
        start = HEADER_SIZE + offset
        if not flags & (FLAG_MIXED | FLAG_HEADER):
            return zlib.decompress(self.data[start:start + packed])[:size]
        return zlib.decompress(_decode(self.data[start:start + aligned], bool(flags & FLAG_MIXED), packed))[:size]
