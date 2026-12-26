"""Packs the frames deploy/sprites/render.py drew into a monster sprite the client draws: <sprite>.spr (the pictures)
and <sprite>.act (which picture each action shows, where, for how long, and when it plays a sound).

python deploy/sprites/build.py <monster>.json <render folder> <output folder>

Each picture is shrunk to sprite size, each pixel taking the main color of the pixels it replaces rather than their
average, so it keeps crisp edges and flat areas as pixel art has. It's made fully opaque or fully transparent, given
a darker edge on its shadowed sides, below and to the right, and none on its lit ones, as official sprites have, and
cropped. All of them share one palette of COLORS colors, plus color 0, the transparent one.

The .act has the client's five monster actions (idle, walk, attack, hurt, die), each facing the eight directions
from south going clockwise: south, southwest, west, northwest, north, northeast, east, southeast. They share a front
view and a back view, which the eastern half mirrors. The attack marks the .json's hit frame, when the client shows
the damage, and plays its sound on the next frame; the hurt and die sounds play on their second frame, as official
sprites' do. A .json that gives a move sound plays it on the walk's step frame, as a Poring's hop does.
"""
import json
import math
import struct
import sys
from pathlib import Path

from PIL import Image

# The picture each direction shows, and whether it's mirrored: a front or a back view, as nine in ten official monsters
# have. A path at an angle turns between diagonal and straight steps. With a view of its own for each direction, a
# monster changed pictures at every such turn; sharing two views leaves half of those changes, as official ones have.
DIRECTIONS = [('SW', False), ('SW', False), ('NW', False), ('NW', False), ('NW', True), ('NW', True), ('SW', True),
              ('SW', True)]
OUTLINE = 0.6           # how dark the shadowed edge is, as a share of the color it borders
COLORS = 96             # colors in the palette, besides the transparent one
TICK = 25               # milliseconds in one unit of an .act's delays
BELOW = 16              # the most pixels an idle or walk picture may reach below the feet; the client hides what the
                        # ground covers


def main_color(colors):
    """The mean of the larger of two groups the colors split into, the darker group winning a tie."""
    def luma(color):
        return 299 * color[0] + 587 * color[1] + 114 * color[2]

    def mean(group):
        return tuple(sum(channel) / len(group) for channel in zip(*group))

    def distance(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b))

    dark, light = min(colors, key=luma), max(colors, key=luma)
    for _ in range(4):
        darker = [color for color in colors if distance(color, dark) <= distance(color, light)]
        lighter = [color for color in colors if distance(color, dark) > distance(color, light)]
        if not lighter:
            break
        dark, light = mean(darker), mean(lighter)
    return tuple(int(channel + 0.5) for channel in (dark if len(darker) >= len(lighter) else light))


def shrink(picture, supersample):
    """The picture at sprite size: each pixel is the main color of the block of supersample x supersample pixels it
    replaces, opaque when at least half of them are."""
    picture = picture.convert('RGBA')
    width, height = picture.width // supersample, picture.height // supersample
    pixels = picture.get_flattened_data()
    small = Image.new('RGBA', (width, height))
    left, top, right, bottom = picture.getchannel('A').getbbox() or (0, 0, 0, 0)
    for y in range(top // supersample, min(height, -(-bottom // supersample))):
        for x in range(left // supersample, min(width, -(-right // supersample))):
            block = [pixels[(y * supersample + dy) * picture.width + x * supersample + dx]
                     for dy in range(supersample) for dx in range(supersample)]
            colors = [pixel[:3] for pixel in block if pixel[3] >= 128]
            if len(colors) * 2 >= supersample * supersample:
                small.putpixel((x, y), main_color(colors) + (255,))
    return small


def outline(picture):
    """Colors each transparent pixel just below or right of an opaque one with a darker shade of the darkest of them,
    leaving the lit upper and left edges without a line."""
    pixels = picture.load()
    width, height = picture.size
    edge = {}
    for y in range(height):
        for x in range(width):
            if pixels[x, y][3]:
                continue
            borders = [pixels[nx, ny] for nx, ny in ((x - 1, y), (x, y - 1))
                       if 0 <= nx < width and 0 <= ny < height and pixels[nx, ny][3]]
            if borders:
                darkest = min(borders, key=sum)
                edge[x, y] = tuple(int(c * OUTLINE) for c in darkest[:3]) + (255,)
    for position, color in edge.items():
        pixels[position] = color
    return picture


def cropped(picture, name):
    """The part of the picture that's drawn on, with its left and top in the picture."""
    left, top, right, bottom = picture.getbbox()
    if left == 0 or top == 0 or right == picture.width or bottom == picture.height:
        raise ValueError(f"{name} reaches the edge of its picture, which cuts it off: raise render.py's CANVAS")
    return picture.crop((left, top, right, bottom)), left, top


def palette_of(pictures):
    """COLORS colors that best cover every opaque pixel of the pictures, as a palette image to map them onto."""
    opaque = [pixel[:3] for picture in pictures for pixel in picture.get_flattened_data() if pixel[3]]
    sample = Image.new('RGB', (len(opaque), 1))
    sample.putdata(opaque)
    return sample.quantize(COLORS, method=Image.Quantize.MEDIANCUT, kmeans=2, dither=Image.Dither.NONE)


def indexed(picture, palette):
    """The picture's palette indices, shifted up one so 0 is transparent."""
    mapped = picture.convert('RGB').quantize(palette=palette, dither=Image.Dither.NONE)
    return bytes(index + 1 if pixel[3] else 0 for index, pixel in zip(mapped.get_flattened_data(), picture.get_flattened_data()))


def spr(images, colors):
    """A version 2.1 .spr of palette images, each (width, height, indices), transparent runs packed as a 0 byte and
    their length; `colors` are palette entries 1 onward, entry 0 the client's magenta."""
    data = b'SP' + bytes([1, 2]) + struct.pack('<HH', len(images), 0)
    for width, height, pixels in images:
        packed = bytearray()
        i = 0
        while i < len(pixels):
            if pixels[i]:
                packed.append(pixels[i])
                i += 1
                continue
            run = 1
            while i + run < len(pixels) and not pixels[i + run] and run < 255:
                run += 1
            packed += bytes([0, run])
            i += run
        data += struct.pack('<HHH', width, height, len(packed)) + packed
    palette = [(255, 0, 255)] + list(colors) + [(0, 0, 0)] * (255 - len(colors))
    return data + b''.join(bytes(color) + b'\0' for color in palette)


def act(actions, events, delays):
    """A version 2.05 .act: each action a list of frames, each frame (its layers, its event index or -1), each layer
    (x, y, image index, mirrored, width, height); with the event names and each action's delay in ticks."""
    data = b'AC' + bytes([5, 2]) + struct.pack('<H', len(actions)) + bytes(10)
    for frames in actions:
        data += struct.pack('<I', len(frames))
        for layers, event in frames:
            data += bytes(32) + struct.pack('<I', len(layers))
            for x, y, index, mirrored, width, height in layers:
                data += (struct.pack('<iiii', x, y, index, mirrored) + bytes([255] * 4) + struct.pack('<ff', 1, 1)
                         + struct.pack('<iiii', 0, 0, width, height))
            data += struct.pack('<iI', event, 0)
    data += struct.pack('<I', len(events))
    data += b''.join(name.encode('cp949').ljust(40, b'\0') for name in events)
    return data + struct.pack('<%df' % len(delays), *delays)


def pack(drawn, palette, feet):
    """The .spr's images, each (width, height, indices) and each kept once, and where each picture is placed:
    {key: (image index, x, y, width, height)}, from {key: (picture, left, top)}. A layer is placed by its picture's
    center relative to the monster's feet, a half pixel always rounded up so a picture moved by one pixel moves by one."""
    images, image_index, placed = [], {}, {}
    for key, (picture, left, top) in drawn.items():
        image = (picture.width, picture.height, indexed(picture, palette))
        if image not in image_index:
            image_index[image] = len(images)
            images.append(image)
        placed[key] = (image_index[image], math.floor(left + picture.width / 2 - feet[0] + 0.5),
                       math.floor(top + picture.height / 2 - feet[1] + 0.5), picture.width, picture.height)
    return images, placed


def raised(drawn, feet_y):
    """Where the feet go in the pictures, so that no idle or walk picture reaches more than BELOW pixels below them.
    Moving the feet down draws the monster higher, every picture by the same amount, when its legs reach far toward the
    viewer, as a spider's do. A brief attack or death picture that reaches further is left to show cut off."""
    lowest = max(top + picture.height for (action, _side, _index), (picture, _left, top) in drawn.items()
                 if action in ('idle', 'walk'))
    return max(feet_y, lowest - BELOW)


def picture_count(action):
    """How many pictures render.py drew of the action: one for each of its motion's frames or, with no motion, one for
    each entry of its lists of moves."""
    if 'motion' in action:
        return len(action['frames'])
    return len(next(action[move] for move in ('lean', 'roll', 'stretch', 'lift', 'reach', 'spin', 'flap')
                    if move in action))


def animation(monster, placed):
    """The .act's actions, event names and delays, from where each picture is placed: {(action name, side, frame
    index): (image index, x, y, width, height)}."""
    sounds = monster['sounds']
    events = ['atk', sounds['attack'], sounds['hurt'], sounds['die']] + ([sounds['move']] if 'move' in sounds else [])
    actions, delays = [], []
    for action in monster['actions']:
        count = picture_count(action)
        frame_events = [-1] * count
        if action['name'] == 'attack':
            frame_events[action['hit']] = 0
            if action['hit'] + 1 < count:
                frame_events[action['hit'] + 1] = 1
        elif action['name'] in ('hurt', 'die'):
            frame_events[min(1, count - 1)] = 2 if action['name'] == 'hurt' else 3
        elif action['name'] == 'walk' and 'move' in sounds:
            frame_events[action['step']] = 4
        for side, mirrored in DIRECTIONS:
            frames = []
            for index in range(count):
                image, x, y, width, height = placed[action['name'], side, index]
                frames.append(([(-x if mirrored else x, y, image, int(mirrored), width, height)], frame_events[index]))
            actions.append(frames)
            delays.append(action['delay'] / TICK)
    return actions, events, delays


def main(definition, render_folder, out):
    monster = json.loads(Path(definition).read_text(encoding='utf-8'))
    render_folder = Path(render_folder)
    rendered = json.loads((render_folder / 'render.json').read_text())
    supersample = rendered['supersample']
    feet_x, feet_y = (v / supersample for v in rendered['feet'])

    # (picture, left, top) per action, side and frame, before the palette is known.
    drawn = {}
    for action in monster['actions']:
        for side in dict.fromkeys(side for side, _mirrored in DIRECTIONS):
            for index in range(picture_count(action)):
                picture = outline(shrink(Image.open(render_folder / action['name'] / f'{side}_{index:02d}.png'),
                                         supersample))
                drawn[action['name'], side, index] = cropped(picture, f"{action['name']} {side} {index}")
    palette = palette_of([picture for picture, _left, _top in drawn.values()])
    raw = palette.getpalette()
    colors = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)][:255]

    images, placed = pack(drawn, palette, (feet_x, raised(drawn, feet_y)))
    actions, events, delays = animation(monster, placed)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / (monster['sprite'] + '.spr')).write_bytes(spr(images, colors))
    (out / (monster['sprite'] + '.act')).write_bytes(act(actions, events, delays))
    print(f"{monster['sprite']}: {len(images)} pictures, {len(actions)} actions")


if __name__ == '__main__':
    main(*sys.argv[1:])
