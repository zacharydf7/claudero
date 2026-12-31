"""Makes what the client needs for A Table for Twelve (npc/custom/supper.txt): the four dishes that go around the table,
the four lanterns on the dance floor, and the notes that The Entertainment plays.

python deploy/sprites/supper_things.py [client folder]

A dish is one of the client's own item pictures, drawn high enough to hang over the head of whoever has it. The notes are
made of a piano string's first few overtones, each played softly and then loudly, an octave lower. pool.py packs the
sprites, and deploy/sprites/tables.py adds the names.
"""
import json
import math
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

from pool import SCALE, mixed, save

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'deploy'), str(ROOT / 'deploy/database')]
from client import Client  # noqa: E402

OVERHEAD = 96           # how far the bottom of a dish is above the feet of whoever has it
RATE = 22050
NOTES = (261.63, 329.63, 392.00, 523.25)        # C, E, G and the next C, one for each quarter of the floor
OVERTONES = (1, .55, .3, .18, .1, .06)


def dish(client, picture):
    """One of the client's item pictures without the shadow under it, with nothing below it down to the floor. still.py's
    cut_out leaves these shadows, which are pink, and takes the pudding's cream."""
    picture = client.item_picture(picture)
    # The shadow starts below the last row that's mostly darker than it.
    rows = [[sum(picture.getpixel((x, y))[:3]) for x in range(picture.width)] for y in range(picture.height)]
    last = max(y for y, row in enumerate(rows) if 2 * sum(at < 560 for at in row) > sum(at < 740 for at in row))
    top = picture.crop((0, 0, picture.width, last + 1))
    background = top.getpixel((0, 0))
    ImageDraw.floodfill(top, (0, 0), (0, 0, 0, 0), thresh=24)
    for corner in ((top.width - 1, 0), (0, top.height - 1), (top.width - 1, top.height - 1)):
        if top.getpixel(corner)[3] and top.getpixel(corner) == background:
            ImageDraw.floodfill(top, corner, (0, 0, 0, 0), thresh=24)
    top = top.crop(top.getbbox())
    whole = Image.new('RGBA', (top.width, top.height + OVERHEAD))
    whole.paste(top, (0, 0))
    return whole


def lantern(color):
    """A paper lantern in that color, on the floor."""
    picture = Image.new('RGBA', (26 * SCALE, 34 * SCALE))
    draw = ImageDraw.Draw(picture)

    def box(left, top, right, bottom, fill, edge=None):
        draw.rounded_rectangle([left * SCALE, top * SCALE, right * SCALE, bottom * SCALE], 5 * SCALE, fill=fill + (255,),
                               outline=(edge or fill) + (255,), width=SCALE)

    box(4, 6, 22, 30, mixed((0, 0, 0), color, .45))
    for step in range(1, 7):        # brighter toward the flame
        box(4 + step * 1.2, 7 + step * 1.4, 22 - step * 1.2, 29.5 - step * .8, mixed(color, (255, 248, 214), step / 7))
    for y in (11, 16, 21, 26):
        draw.line([5 * SCALE, y * SCALE, 21 * SCALE, y * SCALE], fill=mixed((0, 0, 0), color, .6) + (255,), width=SCALE)
    for top in (4, 28):
        draw.rectangle([7 * SCALE, top * SCALE, 19 * SCALE, (top + 3) * SCALE], fill=(58, 44, 40, 255))
    small = picture.resize((26, 34), Image.Resampling.LANCZOS)
    small.putalpha(small.getchannel('A').point(lambda value: 255 if value > 127 else 0))
    return small


def note(path, pitch, loud):
    """A piano note as a .wav: half as long and an octave higher when it's soft."""
    seconds = 1.5 if loud else .75
    pitch = pitch if loud else pitch * 2
    samples = []
    for i in range(int(RATE * seconds)):
        at = i / RATE
        value = sum(part * math.sin(math.tau * pitch * (k + 1) * at) * math.exp(-at * (2.2 + 1.5 * k))
                    for k, part in enumerate(OVERTONES))
        if loud:
            value += .5 * sum(part * math.sin(math.tau * pitch / 2 * (k + 1) * at) * math.exp(-at * (1.8 + k))
                              for k, part in enumerate(OVERTONES))
        value *= min(1, at * 200) * min(1, (seconds - at) * 12)
        samples.append(max(-1, min(1, value * (.36 if loud else .24))))
    with wave.open(str(path), 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(struct.pack(f'<{len(samples)}h', *(round(value * 32000) for value in samples)))


def main():
    client = Client(sys.argv[1] if len(sys.argv) > 1 else 'D:/Games/ClaudeRO')
    here = Path(__file__).parent
    for path in sorted(here.glob('supper_*.json')):
        thing = json.loads(path.read_text(encoding='utf-8'))
        save(thing, [dish(client, thing['dish']) if 'dish' in thing else lantern(tuple(thing['color']))])
    for number, pitch in enumerate(NOTES, 1):
        for loud in (False, True):
            note(ROOT / f"client-patch/data/wav/supper_{number}{'b' if loud else 'a'}.wav", pitch, loud)


if __name__ == '__main__':
    main()
