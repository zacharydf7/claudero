"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy/database'))
from client import Client, table_entries  # noqa: E402

CLIENT = Path('c:/Games/ClaudeRO')
IDENTITY = ROOT / 'client-patch/data/luafiles514/lua files/datainfo/npcidentity.lub'


def server_looks():
    """{name: ID} of the looks in src/map/npc.hpp's e_job_types."""
    ids, last = {}, -1
    block = (ROOT / 'src/map/npc.hpp').read_text(encoding='utf-8').split('enum e_job_types')[1].split('};')[0]
    for name, value in re.findall(r'^\s*(\w+)\s*(?:=\s*([^,/]+))?,', block, re.M):
        last = eval(value, {}, ids) if value else last + 1
        ids[name] = last
    return ids


def used_looks():
    """{look: where}, by name, that npc/custom's NPCs have or its scripts name."""
    ids, looks = server_looks(), {}
    for path in sorted((ROOT / 'npc/custom').rglob('*.txt')):
        for number, line in enumerate(path.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
            fields = line.split('\t')
            names = [fields[3].split(',')[0]] if len(fields) > 3 and not line.startswith('//') else []
            names += re.findall(r'\b\d+_[A-Z]\w*', line)
            looks.update({f'JT_{name}': f'{path.name}:{number}' for name in names if f'JT_{name}' in ids})
    return looks


class NpcLookTests(unittest.TestCase):
    def test_npc_looks_should_have_the_clients_number_when_given_every_custom_npc(self):
        server = server_looks()
        client = {name.decode(): number for name, number in table_entries(IDENTITY.read_bytes())}

        self.assertEqual({look: where for look, where in used_looks().items() if server[look] != client.get(look)}, {})

    @unittest.skipUnless(CLIENT.is_dir(), 'needs the game client')
    def test_npc_looks_should_have_their_sprite_in_the_client_when_given_every_custom_npc(self):
        client = Client(CLIENT)
        server, sprites = server_looks(), client.monster_sprites()
        missing = {}
        for look, where in used_looks().items():
            sprite = sprites.get(server[look], '')
            # The client draws the .gr2 models, chests and flags, without a sprite, and hidden warps not at all.
            if look != 'JT_HIDDEN_WARP_NPC' and not sprite.lower().endswith('.gr2') and not all(
                    any(client.read(f'data\\sprite\\{folder}\\{sprite}.{half}') for folder in ('npc', '몬스터'))
                    for half in ('spr', 'act')):
                missing[look] = where

        self.assertEqual(missing, {})
