"""Draws a spot in the game as the client shows it, from the client's own maps, models and sprites, for the wiki's
pictures (pictures.py). It reads the formats this server's maps use, all but a2_rift005's: .gat 1.2 and 1.3, .rsw 2.1 to
2.7, .gnd 1.7 to 1.9, .rsm 1.4 and 1.5, and .rsm2 2.2 and 2.3. raster.mjs does the drawing.

Units are the client's: 5 to a map cell, x to the east, z to the north, and y down.
"""
import io
import json
import math
import re
import struct
import subprocess
import tempfile
from array import array
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
CELL = 5
FIELD_OF_VIEW = math.radians(15)
SPRITE_PIXELS = 7       # a sprite's pixels in one unit
NEAR = 220              # how far from the middle of a picture things are still drawn, in units past its own width


def text(raw):
    return raw.split(b'\0')[0].decode('cp949', 'replace')


class Reader:
    def __init__(self, data):
        self.data, self.at = data, 0

    def take(self, layout):
        values = struct.unpack_from('<' + layout, self.data, self.at)
        self.at += struct.calcsize('<' + layout)
        return values

    def one(self, layout='i'):
        return self.take(layout)[0]

    def name(self, size=None):
        """A name of a fixed size, or without one, a name with its length before it."""
        return text(self.take('%ds' % (self.one() if size is None else size))[0])


# Matrices are three rows of four: a turn and scale, and a move.
IDENTITY = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0))


def times(a, b):
    return tuple(tuple(sum(a[r][k] * b[k][c] for k in range(3)) + (a[r][3] if c == 3 else 0) for c in range(4))
                 for r in range(3))


def moved(x, y, z):
    return (1, 0, 0, x), (0, 1, 0, y), (0, 0, 1, z)


def scaled(x, y, z):
    return (x, 0, 0, 0), (0, y, 0, 0), (0, 0, z, 0)


def turned(angle, x, y, z):
    size = math.sqrt(x * x + y * y + z * z)
    if not size or not angle:
        return IDENTITY
    x, y, z, s, c = x / size, y / size, z / size, math.sin(angle), math.cos(angle)
    t = 1 - c
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y, 0),
            (t * x * y + s * z, t * y * y + c, t * y * z - s * x, 0),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c, 0))


def apply(m, p):
    return tuple(row[0] * p[0] + row[1] * p[1] + row[2] * p[2] + row[3] for row in m)


class Model:
    """An .rsm or .rsm2: its faces as (texture name, both sides, three points, three (u, v)). An .rsm stands on its middle."""

    def __init__(self, data):
        r = Reader(data)
        magic, major, minor = r.take('4s2B')
        if magic != b'GRSM' or (major, minor) not in ((1, 4), (1, 5), (2, 2), (2, 3)):
            raise ValueError(f'a model of version {major}.{minor}')
        r.take('ii')
        if major == 2:
            self.newer(r, minor)
            return
        r.take('B16s')
        self.textures = [r.name(40) for _ in range(r.one())]
        main = r.name(40)
        nodes = [self.node(r) for _ in range(r.one())]
        self.faces = []
        placed = []

        def place(node, parent):
            m = times(times(times(parent, moved(*node['pos'])), node['turn']), scaled(*node['scale']))
            shape = m if len(nodes) == 1 else times(m, moved(*node['offset']))
            placed.append((node, [apply(times(shape, node['matrix']), p) for p in node['points']]))
            for child in nodes:
                # Each part once: the parts of one official lamp (lamp_y_01) are each other's parents.
                if child['parent'] == node['name'] and all(child is not done for done, _ in placed):
                    place(child, m)

        place(next((n for n in nodes if n['name'] == main), nodes[0]), IDENTITY)
        points = [p for _, ps in placed for p in ps]
        middle = [(min(p[i] for p in points) + max(p[i] for p in points)) / 2 for i in (0, 2)]
        bottom = max(p[1] for p in points)
        for node, ps in placed:
            ps = [(p[0] - middle[0], p[1] - bottom, p[2] - middle[1]) for p in ps]
            # The side of a face that shows is the one its corners go around the other way from an .rsm2's.
            self.faces += [(self.textures[node['textures'][texture]], both, [ps[i] for i in at[::-1]],
                            [node['uvs'][i] for i in uv[::-1]]) for at, uv, texture, both in node['faces']]

    def newer(self, r, minor):
        """An .rsm2's faces. Its nodes hold their place in the whole model, so its tree doesn't matter while it stands
        still."""
        r.take('Bf')
        self.textures, self.faces = [r.name() for _ in range(r.one())] if minor == 2 else [], []
        for _ in range(r.one()):
            r.name()
        for _ in range(r.one()):
            r.name(), r.name()
            own = [r.one() if minor == 2 else r.name() for _ in range(r.one())]
            textures = [self.textures[i] for i in own] if minor == 2 else own
            m, at = r.take('9f'), r.take('3f')
            place = tuple((m[i], m[i + 3], m[i + 6], at[i]) for i in range(3))
            points = [(x, -y, z) for x, y, z in (apply(place, r.take('3f')) for _ in range(r.one()))]      # y is up here
            uvs = [r.take('4x2f') for _ in range(r.one())]
            for _ in range(r.one()):
                size = r.one()
                face = r.take('8H2i')
                r.take('%dx' % (size - 24))
                self.faces.append((textures[face[6]], face[8], [points[i] for i in face[:3]], [uvs[i] for i in face[3:6]]))
            for layout in ('i4f', 'i4f', 'i3fi'):       # how it grows, turns and moves
                for _ in range(r.one()):
                    r.take(layout)
            for _ in range(r.one() if minor == 3 else 0):       # how its textures move
                r.take('i')
                for _ in range(r.one()):
                    r.take('i')
                    for _ in range(r.one()):
                        r.take('if')

    @staticmethod
    def node(r):
        node = {'name': r.name(40), 'parent': r.name(40)}
        node['textures'] = r.take('%di' % r.one())
        m = r.take('9f')
        node['matrix'] = tuple((m[i], m[i + 3], m[i + 6], 0) for i in range(3))
        node['offset'], node['pos'] = r.take('3f'), r.take('3f')
        node['turn'] = turned(*r.take('4f'))
        node['scale'] = r.take('3f')
        node['points'] = [r.take('3f') for _ in range(r.one())]
        node['uvs'] = [r.take('4x2f') for _ in range(r.one())]
        node['faces'] = []
        for _ in range(r.one()):
            face = r.take('8H2i')
            node['faces'].append((face[0:3], face[3:6], face[6], face[8]))
        keys = [r.take('i4f') for _ in range(r.one())]
        if keys:
            x, y, z, w = keys[0][1:]
            node['turn'] = turned(2 * math.acos(max(-1, min(1, w))), x, y, z)
        return node


class Ground:
    def __init__(self, data):
        r = Reader(data)
        _, major, minor = r.take('4s2B')
        if major != 1 or minor not in (7, 8, 9):
            raise ValueError(f'a ground of version {major}.{minor}')
        self.width, self.height = r.take('2i')
        r.one('f')
        count, size = r.take('2i')
        self.textures = [r.name(size) for _ in range(count)]
        count, w, h, _ = r.take('4i')
        self.lights = [r.take('%ds' % (w * h * 4))[0] for _ in range(count)]
        self.surfaces = [r.take('8f2H4B') for _ in range(r.one())]
        self.cells = [r.take('4f3i') for _ in range(self.width * self.height)]
        self.water = None       # its zones across, how many down, and each one's level and kind
        if minor >= 8:
            level, kind, *_, across, down = r.take('fi3f3i')
            zones = [r.take('fi3fi')[:2] if minor == 9 else (r.one('f'), kind) for _ in range(across * down)]
            self.water = across, down, zones or [(level, kind)]

    def cell(self, x, z):
        return self.cells[z * self.width + x] if 0 <= x < self.width and 0 <= z < self.height else None


class World:
    """An .rsw: its water, its light, and where its models stand."""

    def __init__(self, data):
        r = Reader(data)
        _, major, minor = r.take('4s2B')
        if major != 2 or not 1 <= minor <= 7:
            raise ValueError(f'a map of version {major}.{minor}')
        build = r.one() if minor >= 5 else 0
        r.take('%ds' % (161 if minor >= 2 else 160))
        self.water, self.water_kind = r.take('fi') if minor < 6 else (None, None)       # then the .gnd has it
        if minor < 6:
            r.take('3fi')
        around, up = (math.radians(v) for v in r.take('2i'))
        self.diffuse, self.ambient = r.take('3f'), r.take('3f')
        self.sun = -math.cos(around) * math.sin(up), -math.cos(up), -math.sin(around) * math.sin(up)
        r.take('f4i')
        if minor >= 7:
            r.take('%di' % r.one())     # colors
        self.models = []
        for _ in range(r.one()):
            kind = r.one()
            if kind == 1:
                r.take('%dx' % (52 + (minor >= 6 and build >= 187) + 4 * (minor >= 7)))
                self.models.append((r.name(80), r.take('80s9f')[1:]))
            else:
                r.take({2: '108s', 3: '192s', 4: '116s'}[kind])

    def shade(self, normal):
        size = math.sqrt(sum(v * v for v in normal)) or 1
        facing = max(0, sum(a * b for a, b in zip(normal, self.sun)) / size)
        return [min(1, a + d * facing) for a, d in zip(self.ambient, self.diffuse)]


def normal_of(a, b, c):
    p, q = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
    return p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]


class Scene:
    """What a camera over <x>, <y> on a map sees, <across> cells wide at that spot. `files` are the map's .gat, .gnd and
    .rsw, and `sprites` (image, (x, y) of their cell on it, x, y{, scale}) for whoever stands there."""

    def __init__(self, client, files, x, y, across, sprites=(), turn=0, tilt=50, size=(960, 600)):
        self.client, self.size, self.textures, self.numbers = client, size, [], {}
        self.triangles = array('f')
        self.cells, ground, world = (client.read(f'data\\{file}') for file in files)
        self.ground, self.world = Ground(ground), World(world)
        self.middle = self.point(x, y)
        self.reach = across * CELL / 2 + NEAR
        self.lens = size[1] / 2 / math.tan(FIELD_OF_VIEW / 2)
        self.away = self.lens * across * CELL / size[0]
        self.turn, self.tilt = math.radians(turn), math.radians(tilt)
        self.eye = (math.sin(self.turn) * math.cos(self.tilt), -math.sin(self.tilt),
                    -math.cos(self.turn) * math.cos(self.tilt))     # the way to the camera
        self.add_ground()
        self.add_models()
        self.sprites = [[self.texture(image), *self.point(x, y), (scale or [1])[0] / SPRITE_PIXELS, *feet]
                        for image, feet, x, y, *scale in sprites]

    def point(self, x, y):
        """The middle of a map cell, as high as whoever stands there: a pier's a model, so the ground is lower."""
        corners = struct.unpack_from('<4f', self.cells, 14 + (y * self.ground.width * 2 + x) * 20)
        return (x + .5) * CELL, sum(corners) / 4, (y + .5) * CELL

    def near(self, x, z):
        return abs(x - self.middle[0]) < self.reach and abs(z - self.middle[2]) < self.reach

    def texture(self, image):
        self.textures.append(image)
        return len(self.textures) - 1

    def named(self, name):
        if name not in self.numbers:
            data = self.client.read('data\\texture\\' + name)
            if not data:
                raise FileNotFoundError(f'The client has no texture {name}')
            image = Image.open(io.BytesIO(data)).convert('RGBA')
            if name.lower().endswith('.bmp'):
                image.putdata([(0, 0, 0, 0) if p[0] > 250 and p[1] < 5 and p[2] > 250 else p
                               for p in image.get_flattened_data()])
            self.numbers[name] = self.texture(image)
        return self.numbers[name]

    def add(self, texture, light, both, corners):
        """A triangle: corners are (point, (u, v), (u, v) on its light map, (red, green, blue))."""
        self.triangles.extend((texture, light, both))
        for point, uv, spot, color in corners:
            self.triangles.extend((*point, *uv, *spot, *color))

    def add_quad(self, surface, points, normals):
        u, texture, light, color = surface[:8], surface[8], surface[9], surface[10:13]
        if texture == 0xffff:
            return
        corners = [(points[i], (u[i], u[i + 4]), (i % 2, i // 2),
                    [s * c / 255 for s, c in zip(self.world.shade(normals[i]), color[::-1])]) for i in range(4)]
        number = self.named(self.ground.textures[texture])
        for three in ((0, 1, 2), (2, 1, 3)):
            self.add(number, light, 1, [corners[i] for i in three])

    def add_ground(self):
        ground = self.ground
        normals = {}
        spots = [(x, z) for z in range(ground.height) for x in range(ground.width) if self.near(x * 10, z * 10)]

        def tops(x, z):
            cell = ground.cell(x, z)
            return [((x + i % 2) * 10, cell[i], (z + i // 2) * 10) for i in range(4)]

        for x, z in spots:
            a, b, c, d = tops(x, z)
            normal = normal_of(a, b, c)
            for corner in (a, b, c, d):
                total = normals.setdefault(corner, [0, 0, 0])
                for i in range(3):
                    total[i] += normal[i]
        across, down, zones = ground.water or (1, 1, [(self.world.water, self.world.water_kind)])
        for x, z in spots:
            cell, points = ground.cell(x, z), tops(x, z)
            if cell[4] >= 0:
                self.add_quad(ground.surfaces[cell[4]], points, [normals[p] for p in points])
            north, east = ground.cell(x, z + 1), ground.cell(x + 1, z)
            if cell[5] >= 0 and north:
                a, b = points[2], points[3]
                self.add_quad(ground.surfaces[cell[5]], [a, b, (a[0], north[0], a[2]), (b[0], north[1], b[2])],
                              [(0, 0, -1)] * 4)
            if cell[6] >= 0 and east:
                a, b = points[3], points[1]
                self.add_quad(ground.surfaces[cell[6]], [a, b, (a[0], east[2], a[2]), (b[0], east[0], b[2])],
                              [(-1, 0, 0)] * 4)
            water, kind = zones[z * down // ground.height * across + x * across // ground.width]
            if max(cell[:4]) > water:
                wet = self.named('워터\\water%d00.jpg' % kind)
                level = [(p[0], water, p[2]) for p in points]
                corners = [(level[i], ((x % 4 + i % 2) / 4, (z % 4 + i // 2) / 4), (0, 0), (1, 1, 1)) for i in range(4)]
                for three in ((0, 1, 2), (2, 1, 3)):
                    self.add(wet, -2, 1, [corners[i] for i in three])

    def add_models(self):
        models = {}
        for name, (px, py, pz, rx, ry, rz, sx, sy, sz) in self.world.models:
            x, z = px + self.ground.width * 5, pz + self.ground.height * 5
            if not self.near(x, z):
                continue
            if name not in models:
                models[name] = Model(self.client.read('data\\model\\' + name))
            m = moved(x, py, z)
            for turn in (turned(math.radians(rz), 0, 0, 1), turned(math.radians(rx), 1, 0, 0),
                         turned(math.radians(ry), 0, 1, 0), scaled(sx, sy, sz)):
                m = times(m, turn)
            flipped = sx * sy * sz < 0
            for texture, both, points, uvs in models[name].faces:
                points = [apply(m, p) for p in points]
                normal = normal_of(*points)
                if sum(a * b for a, b in zip(normal, self.eye)) < 0:    # light the side that shows
                    normal = [-v for v in normal]
                color = self.world.shade(normal)
                corners = [(p, uv, (0, 0), color) for p, uv in zip(points, uvs)]
                self.add(self.named(texture), -1, both, corners[::-1] if flipped else corners)

    def draw(self):
        """The picture, and where each sprite's feet are on it."""
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            pixels = b''.join(image.convert('RGBA').tobytes() for image in self.textures)
            lights = b''.join(self.ground.lights)
            (folder / 'data').write_bytes(self.triangles.tobytes() + lights + pixels)
            (folder / 'scene.json').write_text(json.dumps({
                'size': self.size, 'middle': self.middle, 'away': self.away, 'lens': self.lens, 'turn': self.turn,
                'tilt': self.tilt, 'floats': len(self.triangles), 'lights': len(lights),
                'textures': [image.size for image in self.textures], 'sprites': self.sprites}))
            run = subprocess.run(['node', str(HERE / 'raster.mjs'), str(folder)], check=True, capture_output=True,
                                 text=True)
            image = Image.frombytes('RGB', self.size, (folder / 'picture').read_bytes())
        return image, json.loads(run.stdout)
