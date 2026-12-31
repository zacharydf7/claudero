"""Makes the pillars of light over the troves (npc/custom/troves.txt, #335) from the client's own drop lights: white,
blue, purple and gold, each wider than a drop's and with the glow on the ground in the same effect.

An NPC shows them as hat effects, and the client's table names files for those that it doesn't have. These four stand at
the unit's feet and behind it, and no item uses them, so our files go in their places:

    python deploy/troves/lights.py [client folder]    (without the kit's PYTHONPATH)
"""
import struct
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from grf import ClientGrf  # noqa: E402

EFFECTS = 'data\\texture\\effect\\'
# Each light's hat effect and file, and the drop light it's made from
LIGHTS = {'white': ('HAT_EF_2019RTC1ST_TW', 'efst_2019RTC1ST_TW/kporingbg.str', 'blue'),
          'blue': ('HAT_EF_2019RTC2ST_TW', 'efst_2019RTC2ST_TW/angelpo.str', 'blue'),
          'purple': ('HAT_EF_2019RTC3ST_TW', 'efst_2019RTC3ST_TW/dringbg.str', 'purple'),
          'gold': ('HAT_EF_C_2020RTC_IMP_TW', 'C_2020RTC_Imp_TW/mc.str', 'yellow')}
WIDER = {'dro_light': 2.5, 'dro_glow': 1.6, 'dro_aura': 1.6}
KEY = struct.Struct('<II2f8f8ffIff4fIII')


def layers(data):
    """The effect's header and its layers, each a list of texture names and a list of keys."""
    count, position, found = struct.unpack_from('<I', data, 16)[0], 36, []
    for _ in range(count):
        textures = struct.unpack_from('<I', data, position)[0]
        names = [data[at:at + 128].split(b'\0')[0].decode('ascii')
                 for at in range(position + 4, position + 4 + 128 * textures, 128)]
        position += 4 + 128 * textures
        keys = struct.unpack_from('<I', data, position)[0]
        found.append((names, [list(KEY.unpack_from(data, position + 4 + i * KEY.size)) for i in range(keys)]))
        position += 4 + keys * KEY.size
    return data[:36], found


def packed(header, found):
    out = [header[:16], struct.pack('<I', len(found)), header[20:36]]
    for names, keys in found:
        out += [struct.pack('<I', len(names)), *(name.encode('ascii').ljust(128, b'\0') for name in names),
                struct.pack('<I', len(keys)), *(KEY.pack(*key) for key in keys)]
    return b''.join(out)


def gray(data, kind):
    """The picture without its color. A Targa keeps its transparency."""
    picture = Image.open(BytesIO(data))
    pale = Image.merge('RGB', [picture.convert('RGB').convert('L').point(lambda v: min(255, v * 3 // 2))] * 3)
    if picture.mode == 'RGBA':
        pale.putalpha(picture.getchannel('A'))
    out = BytesIO()
    pale.save(out, kind)
    return out.getvalue()


def light(archive, color, source):
    """{file name: bytes} for a light, with '.str' for the effect itself."""
    files, both, header = {}, [], None
    for part in '_bottom', '':
        folder = f'{EFFECTS}new_dropitem\\dropitem_{source}\\dropitem_{source}{part}\\'
        header, found = layers(archive.read(f'{folder}dropitem_{source}{part}.str'))
        for names, keys in found:
            for name in names:
                files[name] = archive.read(folder + name)
                if color == 'white':
                    files[name] = gray(files[name], 'TGA' if name.endswith('.tga') else 'BMP')
            wider = next((times for start, times in WIDER.items() if names and names[0].startswith(start)), 1)
            for key in keys:
                key[12:16] = [x * wider for x in key[12:16]]
                if color == 'white':
                    key[24:27] = [max(key[24:27], key=abs)] * 3
        both += found
    files['.str'] = packed(header, both)
    return files


def main(client):
    archive = ClientGrf(Path(client) / 'data.grf')
    for color, (_, path, source) in LIGHTS.items():
        for name, data in light(archive, color, source).items():
            to = ROOT / 'client-patch/data/texture/effect' / path
            to = to if name == '.str' else to.with_name(name)
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(data)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'D:/Games/ClaudeRO')
