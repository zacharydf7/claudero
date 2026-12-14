"""Reads what the portal's database pages show from the game client: item icons and pictures, monster sprites and
minimaps, and the client's tables that say which sprite each monster uses.

Files are looked up as the client does: the server's own patch files (client-patch/data) first, then the archives in
the order DATA.INI lists them (new.grf, then data.grf).
"""
import io
import re
import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from grf import ClientGrf  # noqa: E402

PATCH = ROOT / 'client-patch'
UI = 'data\\texture\\유저인터페이스\\'
JOB_NAMES = 'data\\luafiles514\\lua files\\datainfo\\jobname.lub'
NPC_IDENTITY = 'data\\luafiles514\\lua files\\datainfo\\npcidentity.lub'
ENUM_VAR = 'data\\luafiles514\\lua files\\datainfo\\enumvar.lub'
# Lua 5.1 opcodes that build the tables: LOADK, GETTABLE, SETTABLE.
LOADK, GETTABLE, SETTABLE, NEWTABLE, SETLIST = 1, 6, 9, 10, 34


class Client:
    def __init__(self, folder):
        folder = Path(folder)
        order = [line.split('=', 1)[1].strip() for line in (folder / 'DATA.INI').read_text().splitlines()
                 if '=' in line and line.split('=', 1)[0].strip().isdigit()]
        self.archives = [ClientGrf(folder / name) for name in order]

    def read(self, name):
        loose = PATCH / name.replace('\\', '/')
        if loose.is_file():
            return loose.read_bytes()
        for archive in self.archives:
            data = archive.read(name)
            if data is not None:
                return data
        return None

    def bitmap(self, name):
        """A .bmp as an RGBA image, with the client's magenta made transparent, or None."""
        data = self.read(name)
        if data is None:
            return None
        image = Image.open(io.BytesIO(data)).convert('RGBA')
        image.putdata([(0, 0, 0, 0) if pixel[:3] == (255, 0, 255) else pixel
                       for pixel in image.get_flattened_data()])
        return image

    def item_icon(self, resource):
        return self.bitmap(UI + 'item\\' + resource + '.bmp')

    def item_picture(self, resource):
        return self.bitmap(UI + 'collection\\' + resource + '.bmp')

    def minimap(self, resource):
        return self.bitmap(UI + 'map\\' + resource + '.bmp')

    def class_icons(self):
        """{class ID: its icon in the party window}, for every class the client has one for."""
        icon = re.compile(r'data\\texture\\유저인터페이스\\renewalparty\\icon_jobs_(\d+)\.bmp')
        names = {int(m[1]): m[0] for archive in self.archives for m in map(icon.fullmatch, archive.entries) if m}
        return {class_id: self.bitmap(name) for class_id, name in names.items()}

    def monster_sprites(self):
        """{monster ID: sprite name} from the client's npcidentity and jobname tables."""
        ids = {int(value): key for key, value in table_entries(self.read(NPC_IDENTITY)) if isinstance(value, float)}
        names = dict(table_entries(self.read(JOB_NAMES)))
        return {mob_id: names[key].decode('cp949') for mob_id, key in ids.items() if key in names}

    def random_option_names(self):
        """{random option ID: its EnumVAR name}, which the client's option texts are keyed on."""
        return {int(value[0]): key.decode() for key, value in table_entries(self.read(ENUM_VAR))
                if isinstance(value, list)}

    def monster_picture(self, sprite):
        """The first frame of a monster's sprite, which is it standing, or None (a 3D model or a missing sprite)."""
        data = self.read('data\\sprite\\몬스터\\' + sprite + '.spr')
        return first_frame(data) if data else None


def _chunk_main(data):
    """The main function of a Lua 5.1 chunk (4-byte ints and size_t, 8-byte numbers): its code and constants."""
    position = 12

    def string():
        nonlocal position
        size = struct.unpack_from('<I', data, position)[0]
        value = data[position + 4:position + 4 + size - 1] if size else None
        position += 4 + size
        return value

    string()            # source name
    position += 12      # line defined, last line defined, upvalues, parameters, vararg flag, stack size
    count = struct.unpack_from('<I', data, position)[0]
    code = struct.unpack_from('<%dI' % count, data, position + 4)
    position += 4 + 4 * count
    count = struct.unpack_from('<I', data, position)[0]
    position += 4
    constants = []
    for _ in range(count):
        kind = data[position]
        position += 1
        if kind == 1:
            constants.append(bool(data[position]))
            position += 1
        elif kind == 3:
            constants.append(struct.unpack_from('<d', data, position)[0])
            position += 8
        elif kind == 4:
            constants.append(string())
        else:
            constants.append(None)
    return code, constants


def table_entries(data):
    """(key, value) for each table entry a compiled Lua table file sets, a key given as jobtbl.X read as X and a
    table value as the list of its array items."""
    code, constants = _chunk_main(data)
    registers = {}

    def operand(x):
        return constants[x - 256] if x >= 256 else registers.get(x)

    entries = []
    for instruction in code:
        op, a = instruction & 0x3F, (instruction >> 6) & 0xFF
        b, c = (instruction >> 23) & 0x1FF, (instruction >> 14) & 0x1FF
        if op == LOADK:
            registers[a] = constants[instruction >> 14]
        elif op == GETTABLE:
            registers[a] = operand(c)
        elif op == NEWTABLE:
            registers[a] = []
        elif op == SETLIST:
            registers[a] += [registers.get(a + i) for i in range(1, b + 1)]
        elif op == SETTABLE:
            entries.append((operand(b), operand(c)))
    return entries


def first_frame(data):
    """The first palette image of a .spr sprite (versions 1.x, 2.0 and 2.1) as RGBA, index 0 transparent."""
    if data[:2] != b'SP':
        return None
    version = (data[3], data[2])
    count = struct.unpack_from('<H', data, 4)[0]
    if not count:
        return None
    position = 8 if version >= (2, 0) else 6
    width, height = struct.unpack_from('<HH', data, position)
    position += 4
    if version >= (2, 1):
        size = struct.unpack_from('<H', data, position)[0]
        packed = data[position + 2:position + 2 + size]
        pixels = bytearray()
        i = 0
        while i < len(packed):
            if packed[i] == 0:   # a run of transparent pixels
                pixels += bytes(packed[i + 1] or 1)
                i += 2
            else:
                pixels.append(packed[i])
                i += 1
    else:
        pixels = data[position:position + width * height]
    palette = data[-1024:]
    colors = [(0, 0, 0, 0)] + [tuple(palette[i * 4:i * 4 + 3]) + (255,) for i in range(1, 256)]
    image = Image.new('RGBA', (width, height))
    image.putdata([colors[index] for index in pixels[:width * height]])
    return image
