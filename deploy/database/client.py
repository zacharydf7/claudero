"""Reads what the portal's database pages show from the game client: item icons and pictures, monster sprites and
minimaps, and the client's tables that say which sprite each monster uses.

Files are looked up as the client does: the server's own patch files (client-patch/data) first, then the pictures
copied from iRO (client-iro/data, deploy/iro.py), then the archives in the order DATA.INI lists them (new.grf, then
data.grf).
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
IRO = ROOT / 'client-iro'
UI = 'data\\texture\\유저인터페이스\\'
JOB_NAMES = 'data\\luafiles514\\lua files\\datainfo\\jobname.lub'
NPC_IDENTITY = 'data\\luafiles514\\lua files\\datainfo\\npcidentity.lub'
ENUM_VAR = 'data\\luafiles514\\lua files\\datainfo\\enumvar.lub'
CARD_ART = 'data\\num2cardillustnametable.txt'
# Lua 5.1 opcodes that build the tables: LOADK, GETTABLE, SETTABLE.
LOADK, GETTABLE, SETTABLE, NEWTABLE, SETLIST = 1, 6, 9, 10, 34


class Client:
    def __init__(self, folder):
        folder = Path(folder)
        order = [line.split('=', 1)[1].strip() for line in (folder / 'DATA.INI').read_text().splitlines()
                 if '=' in line and line.split('=', 1)[0].strip().isdigit()]
        self.names = order
        self.archives = [ClientGrf(folder / name) for name in order]

    def read(self, name):
        for folder in (PATCH, IRO):
            loose = folder / name.replace('\\', '/')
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

    def card_art_names(self):
        return card_art_names(self.read(CARD_ART))

    def card_art(self, name):
        """A card's full art, the picture the game shows when a card is right-clicked."""
        return self.bitmap(UI + 'cardbmp\\' + name + '.bmp')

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
        """{random option ID: its EnumVAR name}, which the client's option texts are keyed on: from the patch's
        plain-text enumvar.lub (deploy/skill_affixes/build.py), or else the client's compiled one."""
        data = self.read(ENUM_VAR)
        if not data.startswith(b'\x1bLua'):
            return {int(number): name for name, number in re.findall(r'(\w+) = \{ (\d+),', data.decode())}
        return {int(value[0]): key.decode() for key, value in table_entries(data) if isinstance(value, list)}

    def monster_picture(self, sprite):
        """A monster standing and facing south, or None (a 3D model or a missing sprite)."""
        drawn = piece(self, 'data\\sprite\\몬스터\\' + sprite)
        return drawn[0].crop(drawn[0].getbbox()) if drawn else None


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


def card_art_names(data):
    """{card ID: the name of its full art}, from the client's num2cardillustnametable (cp949 rows of ID#name#)."""
    rows = (line.split('#') for line in data.decode('cp949').splitlines())
    return {int(row[0]): row[1] for row in rows if len(row) > 1 and row[0].strip().isdigit()}


def table_entries(data):
    """(key, value) for each table entry a compiled Lua table file sets, a key given as jobtbl.X read as X and a
    table value as the list of its array items. A Lua source file, such as deploy/sprites/tables.py writes, is read by
    text_table_entries."""
    if not data.startswith(b'\x1bLua'):
        return text_table_entries(data)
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


TEXT_ENTRY = re.compile(rb'^\s*(?:\[jobtbl\.(\w+)\]|(\w+))\s*=\s*(?:"((?:[^"\\]|\\.)*)"|(\d+)),\s*$', re.M)


def text_table_entries(data):
    """(key, value) for each line of a Lua table in source form that sets one entry, `KEY = 1002,` or
    `[jobtbl.KEY] = "NAME",`: a number as a float and a string as its bytes, as table_entries reads them compiled."""
    return [(name or key, float(number) if number else re.sub(rb'\\(.)', rb'\1', string))
            for name, key, string, number in TEXT_ENTRY.findall(data)]


def sprite_frames(data, palette=None):
    """Each image of a .spr sprite (versions 1.x, 2.0 and 2.1) as RGBA, one at a time: (0, image) for each palette
    image, index 0 transparent, colored by `palette` (a .pal file's 256 RGBA entries) or else the sprite's own, then
    (1, image) for each true-color image. Nothing if it isn't a sprite."""
    if data[:2] != b'SP':
        return
    version = (data[3], data[2])
    count = struct.unpack_from('<H', data, 4)[0]
    true_color = struct.unpack_from('<H', data, 6)[0] if version >= (2, 0) else 0
    position = 8 if version >= (2, 0) else 6
    palette = palette or data[-1024:]
    colors = [(0, 0, 0, 0)] + [tuple(palette[i * 4:i * 4 + 3]) + (255,) for i in range(1, 256)]
    for _ in range(count):
        width, height = struct.unpack_from('<HH', data, position)
        position += 4
        if version >= (2, 1):
            size = struct.unpack_from('<H', data, position)[0]
            packed = data[position + 2:position + 2 + size]
            position += 2 + size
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
            position += width * height
        image = Image.new('RGBA', (width, height))
        image.putdata([colors[index] for index in pixels[:width * height]])
        yield 0, image
    for _ in range(true_color):
        # Stored bottom row first, each pixel as alpha, blue, green, red.
        width, height = struct.unpack_from('<HH', data, position)
        raw = data[position + 4:position + 4 + width * height * 4]
        position += 4 + width * height * 4
        image = Image.frombytes('RGBA', (width, height), raw, 'raw', 'ABGR')
        yield 1, image.transpose(Image.FLIP_TOP_BOTTOM)


def first_frame(data):
    """The first image of a .spr sprite as RGBA: a palette image if it has any. None if it isn't a sprite."""
    return next((image for _, image in sprite_frames(data)), None)


def act_standing(data):
    """The first frame of a .act's first action, which is the sprite standing and facing south: its layers, each
    (x, y, image index, mirrored, image kind (0 palette, 1 true color), x scale, y scale, RGBA tint, degrees turned
    clockwise), with an index of -1 for an empty layer, and its anchor (x, y), which a head or headgear is moved by to
    sit on the body (versions 2.0 to 2.5)."""
    version = data[3] + data[2] / 100
    position = 16 + 4 + 32      # header, the action's frame count, the frame's two unused rectangles
    count = struct.unpack_from('<I', data, position)[0]
    position += 4
    layers = []
    for _ in range(count):
        x, y, index, mirrored = struct.unpack_from('<iiii', data, position)
        tint = tuple(data[position + 16:position + 20])
        # One scale for both axes before 2.04; then the angle, the kind, and from 2.05 the size.
        scale_x, scale_y = struct.unpack_from('<ff', data, position + 20) if version >= 2.04 \
            else struct.unpack_from('<f', data, position + 20) * 2
        position += 24 + (4 if version >= 2.04 else 0)
        angle, kind = struct.unpack_from('<ii', data, position)
        layers.append((x, y, index, bool(mirrored), kind, scale_x, scale_y, tint, angle))
        position += 8 + (8 if version >= 2.05 else 0)
    position += 4                # the frame's sound
    anchor = (0, 0)
    if version >= 2.03 and struct.unpack_from('<I', data, position)[0]:
        anchor = struct.unpack_from('<ii', data, position + 8)
    return layers, anchor


def piece(client, path, palette=None):
    """A sprite standing and facing south, as (its layers drawn on one picture, its left and top edges from the
    character's feet, its anchor), or None if the client has no such sprite."""
    sprite, act = client.read(path + '.spr'), client.read(path + '.act')
    if not sprite or not act:
        return None
    images = ([], [])
    for kind, image in sprite_frames(sprite, palette):
        images[kind].append(image)
    layers, anchor = act_standing(act)
    placed = []
    for x, y, index, mirrored, kind, scale_x, scale_y, tint, angle in layers:
        if kind in (0, 1) and 0 <= index < len(images[kind]):
            image = images[kind][index]
            if (scale_x, scale_y) != (1, 1):
                image = image.resize((max(1, round(image.width * scale_x)), max(1, round(image.height * scale_y))),
                                     Image.NEAREST)
            if mirrored:
                image = image.transpose(Image.FLIP_LEFT_RIGHT)
            if angle:
                image = image.rotate(-angle, Image.NEAREST, expand=True)
            if tint != (255, 255, 255, 255):
                image = Image.merge('RGBA', [band.point(lambda value, factor=factor: value * factor // 255)
                                             for band, factor in zip(image.split(), tint)])
            placed.append((image, x - image.width // 2, y - image.height // 2))
    if not placed:
        return None
    left, top = min(p[1] for p in placed), min(p[2] for p in placed)
    picture = Image.new('RGBA', (max(p[1] + p[0].width for p in placed) - left,
                                 max(p[2] + p[0].height for p in placed) - top))
    for image, x, y in placed:
        picture.alpha_composite(image, (x - left, y - top))
    return picture, left, top, anchor
