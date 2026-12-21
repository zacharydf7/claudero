"""Copies item and headgear pictures that the client's kRO data lacks from an installed iRO client into client-iro/,
which deploy/build-patch.py packs into iro.grf.

The client's data is kRO's, so items only iRO sold (the Sea Captain Hat, for one) have names and views in its tables
but no pictures: the inventory shows a pink box and the head shows nothing. For every item in the client's itemInfo
and every headgear view in its accname table, this looks for the item's icon, picture and dropped sprite and the
view's sprites, and copies each one that neither the client nor client-patch/ has and iRO's data.grf does. A sprite
comes only with its .act and .spr both, as the client needs the pair. It only adds files, so it never replaces one of
kRO's.

Run on the PC: python deploy/iro.py <iRO folder> [client folder, c:/Games/ClaudeRO by default]
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'deploy'))
sys.path.insert(0, str(ROOT / 'deploy' / 'database'))
from client import IRO, PATCH, UI, Client, table_entries  # noqa: E402
from grf import FLAG_FILE, ClientGrf  # noqa: E402

ACCNAME = 'data\\luafiles514\\lua files\\datainfo\\accname.lub'


def candidates(resources, accnames):
    """The files the client looks for: each item resource's icon, picture and dropped sprite, and each headgear
    sprite name's male and female sprites."""
    names = set()
    for resource in resources:
        names |= {UI + 'item\\' + resource + '.bmp', UI + 'collection\\' + resource + '.bmp',
                  'data\\sprite\\아이템\\' + resource + '.spr', 'data\\sprite\\아이템\\' + resource + '.act'}
    for name in accnames:
        for sex in ('남', '여'):
            names |= {f'data\\sprite\\악세사리\\{sex}\\{sex}{name}.{kind}' for kind in ('spr', 'act')}
    return names


def missing(names, has, entries):
    """The names the client doesn't have and iRO's archive does, leaving out a sprite whose other half neither has,
    sorted."""
    def readable(name):
        return bool(entries.get(name.lower(), (0, 0, 0))[2] & FLAG_FILE)

    def partner(name):
        stem, kind = name.rsplit('.', 1)
        return {'spr': stem + '.act', 'act': stem + '.spr'}.get(kind)

    return sorted(name for name in names if not has(name) and readable(name)
                  and (partner(name) is None or has(partner(name)) or readable(partner(name))))


def main():
    iro = ClientGrf(Path(sys.argv[1]) / 'data.grf')
    client = Client(sys.argv[2] if len(sys.argv) > 2 else 'c:/Games/ClaudeRO')
    spec = importlib.util.spec_from_file_location('database_build', ROOT / 'deploy/database/build.py')
    database = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(database)
    resources = {resource for _name, resource, _lines in database.item_info().values() if resource}
    accnames = {value.decode('cp949') for _key, value in table_entries(client.read(ACCNAME))}
    # A launcher-patched client also loads patch.grf and iro.grf, which carry client-patch/ and this script's output.
    own = [archive for name, archive in zip(client.names, client.archives, strict=True)
           if name.lower() not in ('patch.grf', 'iro.grf')]

    def has(name):
        return (PATCH / name.replace('\\', '/')).is_file() or any(name.lower() in archive.entries for archive in own)

    copied = missing(candidates(resources, accnames), has, iro.entries)
    for name in copied:
        target = IRO / name.replace('\\', '/')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(iro.read(name))
    print(f'Copied {len(copied)} files into {IRO.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
