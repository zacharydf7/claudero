"""Lets players zoom the camera out further (#232): writes client-patch/data/viewpointtable.txt, the client's table of
how far and at what angles each map can be seen from, from the game client's own:

python deploy/camera.py [client folder]

A map the client's table leaves out can be seen from up to 400 away. This gives each of them, official or a copy of ours
(deploy/maps.py), a line that allows 600 and starts players at 500. The official maps with a line of their own keep it,
since their fixed views are part of how they look, and the indoor maps stay locked to one distance. Our copies of either
kind never had those limits, so they get the new line too. Rerun it after adding a map.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'deploy'), str(ROOT / 'deploy/database')]
import maps  # noqa: E402
from client import Client  # noqa: E402
from sprites.tables import archived  # noqa: E402

OUT = ROOT / 'client-patch/data/viewpointtable.txt'
# Nearest distance, how much further out it goes, and the distance on entering the map; then the rotation and the
# height, each as from, to and on entering. All but the second and third are the client's defaults.
VIEW = (230, 370, 500, -360, 360, 0, -50, -65, -50)


def table(client):
    """The table's bytes, from the game client's own table and list of indoor maps."""
    def listed(text):
        return {name.lower() for name in re.findall(r'^\s*([^\s#/]+)\.rsw#', text, re.M)}

    official = archived(client, 'data\\viewpointtable.txt').decode('cp949')
    skip = listed(official) | listed(archived(client, 'data\\indoorrswtable.txt').decode('cp949'))
    names = {name for folder in ('db', 'db/re', 'db/import')
             for name in maps.read_cache(ROOT / folder / 'map_cache.dat')}
    view = '#\t'.join(map(str, VIEW))
    lines = [f'{name}.rsw#\t{view}#' for name in sorted(names) if name.lower() not in skip]
    return ('\r\n'.join([*official.splitlines(), '', *lines]) + '\r\n').encode('cp949')


if __name__ == '__main__':
    OUT.write_bytes(table(Client(sys.argv[1] if len(sys.argv) > 1 else 'c:/Games/ClaudeRO')))
