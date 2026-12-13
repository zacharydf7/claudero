"""Writes client-patch/data/palette/몸/, more outfit colors for every job (board #67). The client ships 2 to 9 colors
per job sprite (job, gender and mount); this fills each one up to color 11 (TOP) so that every job has the same choice.

A new color is the job's color 0 with its clothes recolored. The clothes are the runs of neighboring palette slots (each
a ramp of shades, light to dark) that the job's official colors disagree on, so a new color changes the same parts the
official ones do. A colorful ramp takes the target's own ramp, from light to dark in the same order; a grayish ramp
(armor and metal, mostly) keeps its shading and gets only a faint tint, so plate stays plate. A job whose ramps are all
grayish (the female Star Gladiator's, for one) has them all recolored, or its colors would barely differ. Color n is the
same target (TARGETS[n - 2]) on every job, wherever the client doesn't already have a color n.

It reads the palettes from the client's GRFs, so it runs where the game is installed, not on the server:
python deploy/palettes/build.py C:/Games/ClaudeRO
"""
import colorsys
import re
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'client-patch/data/palette/몸'
FOLDER = 'data\\palette\\몸\\'
TOP = 11
GRAY = 0.25  # a ramp whose mean saturation is below this is armor or metal
TINT = 0.12  # the saturation a gray ramp gets
# Colors 2 to 11: name, hue, saturation, lightness of the ramp's lightest and darkest shade. Only the Star Gladiator
# lacks colors 2 and 3.
TARGETS = [('rust', 0.05, 0.6, 0.6, 0.15), ('slate', 0.58, 0.2, 0.6, 0.12), ('crimson', 0.99, 0.75, 0.62, 0.14),
           ('navy', 0.62, 0.6, 0.58, 0.1), ('forest', 0.36, 0.5, 0.55, 0.1), ('violet', 0.77, 0.5, 0.62, 0.14),
           ('charcoal', 0.6, 0.06, 0.48, 0.07), ('ivory', 0.12, 0.35, 0.95, 0.5), ('gold', 0.11, 0.8, 0.72, 0.22),
           ('teal', 0.5, 0.55, 0.58, 0.12)]


def grf_files(path, wanted):
    """The files in the GRF at path (version 0x300, unencrypted entries) whose lowercased names wanted accepts."""
    out = {}
    with open(path, 'rb') as f:
        header = f.read(46)
        f.seek(struct.unpack('<Q', header[30:38])[0] + 46)
        f.read(4)
        packed, _ = struct.unpack('<II', f.read(8))
        table = zlib.decompress(f.read(packed))
        entries, i = [], 0
        while i < len(table):
            end = table.index(b'\0', i)
            name = table[i:end].decode('cp949', 'replace')
            _, aligned, size, flags, offset = struct.unpack('<IIIBQ', table[end + 1:end + 22])
            if flags & 1 and not flags & 6 and wanted(name.lower()):
                entries.append((name, aligned, size, offset))
            i = end + 22
        for name, aligned, size, offset in entries:
            f.seek(offset + 46)
            out[name.lower()] = zlib.decompress(f.read(aligned))[:size]
    return out


def hls(pal, i):
    return colorsys.rgb_to_hls(*(c / 255 for c in pal[4 * i:4 * i + 3]))


def ramps(pals):
    """The runs of neighboring slots that the official palettes don't all color the same."""
    runs = []
    for i in range(256):
        if any(p[4 * i:4 * i + 3] != pals[0][4 * i:4 * i + 3] for p in pals[1:]):
            if runs and runs[-1][-1] == i - 1:
                runs[-1].append(i)
            else:
                runs.append([i])
    return runs


def recolor(base, runs, hue, sat, top, bottom):
    """base with each run in runs recolored toward the target."""
    out = bytearray(base)
    gray = [sum(hls(base, i)[2] for i in run) / len(run) < GRAY for run in runs]
    for run, is_gray in zip(runs, gray):
        if is_gray and not all(gray):
            shades = [(i, hls(base, i)[1] * 0.9, min(sat, TINT)) for i in run]
        else:
            order = sorted(run, key=lambda i: -hls(base, i)[1])
            shades = [(i, top + (bottom - top) * k / max(len(order) - 1, 1), sat) for k, i in enumerate(order)]
        for i, light, s in shades:
            out[4 * i:4 * i + 3] = bytes(round(c * 255) for c in colorsys.hls_to_rgb(hue, light, s))
    return bytes(out)


def palette_sets(files):
    """{(job, gender): {color: palette}} for the outfit palettes directly in FOLDER."""
    sets = {}
    for name, data in files.items():
        m = re.fullmatch(re.escape(FOLDER.lower()) + r'([^\\]+)_(남|여)_(\d+)\.pal', name)
        if m and len(data) == 1024:
            sets.setdefault((m[1], m[2]), {})[int(m[3])] = data
    return sets


def generate(sets):
    """{file name: palette} for every color from a set's first missing one up to TOP."""
    out = {}
    for (job, gender), pals in sorted(sets.items()):
        count = 0
        while count in pals:
            count += 1
        if count < 2:
            continue
        runs = ramps([pals[n] for n in range(min(count, 4))])
        for n in range(count, TOP + 1):
            out['%s_%s_%d.pal' % (job, gender, n)] = recolor(pals[0], runs, *TARGETS[n - 2][1:])
    return out


def main(client):
    files = {}
    for grf in ('data.grf', 'new.grf'):  # new.grf's files win, as the client loads it first
        files.update(grf_files(Path(client) / grf, lambda name: name.startswith(FOLDER.lower())))
    palettes = generate(palette_sets(files))
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob('*.pal'):
        if old.name not in palettes:
            old.unlink()
    for name, data in palettes.items():
        (OUT / name).write_bytes(data)
    print('%d palettes written' % len(palettes))


if __name__ == '__main__':
    main(sys.argv[1])
