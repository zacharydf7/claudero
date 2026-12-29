"""Makes Overtime (npc/custom/five_of_you.txt), a sprite the client draws: the client's own repair robot in the night-blue
enamel and brass of the clock it works on, and half as large again.

python deploy/sprites/overtime.py <client folder>

deploy/sprites/overtime.json gives its name, the look it's made from and its size, and deploy/sprites/tables.py adds the
name. The robot's pictures are true color, which would take 16 MB, so all of them get one palette. Its .act stays as it
is, but for the size and which list of pictures each layer takes its own from.
"""
import colorsys
import json
import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).parent), str(ROOT / 'deploy'), str(ROOT / 'deploy/database')]
from build import indexed, spr  # noqa: E402
from client import Client, sprite_frames  # noqa: E402

COLORS = 255


def night(red, green, blue):
    """The rust of the robot as blue enamel, its light parts as brass, and its gray and its red eyes as they are."""
    hue, light, full = colorsys.rgb_to_hls(red / 255, green / 255, blue / 255)
    if full < 0.12 or hue < 0.02 and full > 0.6 or hue > 0.95 and full > 0.6 or 0.2 < hue < 0.95:
        return red, green, blue
    if light > 0.58:
        hue, full = 0.115, min(1, full * 1.1)
    else:
        hue, light, full = 0.62, light * 0.95, min(1, full * 0.95)
    return tuple(round(255 * channel) for channel in colorsys.hls_to_rgb(hue, light, full))


def dressed(picture):
    """The picture in its new colors, each pixel opaque or gone."""
    seen, out = {}, []
    for red, green, blue, alpha in picture.get_flattened_data():
        color = red, green, blue
        if color not in seen:
            seen[color] = night(*color)
        out.append((*seen[color], 255) if alpha >= 128 else (0, 0, 0, 0))
    new = Image.new('RGBA', picture.size)
    new.putdata(out)
    return new


def resized(data, indexed_count, larger):
    """The .act (version 2.05) with every layer that many times as large, and its true-color pictures after the palette
    ones."""
    out, at = bytearray(data), 16
    for _ in range(struct.unpack_from('<H', data, 4)[0]):
        frames = struct.unpack_from('<I', data, at)[0]
        at += 4
        for _ in range(frames):
            at += 32
            layers = struct.unpack_from('<I', data, at)[0]
            at += 4
            for _ in range(layers):
                x, y, index = struct.unpack_from('<iii', data, at)
                wide, high = struct.unpack_from('<ff', data, at + 20)
                kind = struct.unpack_from('<i', data, at + 32)[0]
                if index >= 0 and kind == 1:
                    index += indexed_count
                struct.pack_into('<iii', out, at, round(x * larger), round(y * larger), index)
                struct.pack_into('<ff', out, at + 20, wide * larger, high * larger)
                struct.pack_into('<i', out, at + 32, 0)
                at += 44
            at += 4
            anchors = struct.unpack_from('<I', data, at)[0]
            at += 4 + 16 * anchors
    return bytes(out)


def main(folder='c:/Games/ClaudeRO'):
    thing = json.loads((Path(__file__).parent / 'overtime.json').read_text(encoding='utf-8'))
    client = Client(folder)
    look = f"data\\sprite\\몬스터\\{thing['look']}"
    frames = list(sprite_frames(client.read(look + '.spr')))
    pictures = [dressed(picture) for _, picture in frames]
    opaque = [pixel[:3] for picture in pictures[::3] for pixel in picture.get_flattened_data() if pixel[3]]
    sample = Image.new('RGB', (len(opaque), 1))
    sample.putdata(opaque)
    palette = sample.quantize(COLORS, method=Image.Quantize.MEDIANCUT, kmeans=1, dither=Image.Dither.NONE)
    raw = palette.getpalette()
    colors = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)][:COLORS]
    out = ROOT / 'client-patch/data/sprite/몬스터' / thing['sprite']
    out.with_suffix('.spr').write_bytes(spr([(p.width, p.height, indexed(p, palette)) for p in pictures], colors))
    out.with_suffix('.act').write_bytes(resized(client.read(look + '.act'), sum(kind == 0 for kind, _ in frames),
                                                thing['larger']))
    print(f"{thing['sprite']}: {len(pictures)} pictures")


if __name__ == '__main__':
    main(*sys.argv[1:])
