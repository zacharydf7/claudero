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
NAMES = IDENTITY.with_name('jobname.lub')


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

    def test_npc_looks_should_be_names_the_server_knows_when_given_every_custom_npc(self):
        # An NPC with a look the server doesn't know is invisible. Monsters' names, our own sprites' too, are looks.
        known = {name.removeprefix('JT_') for name in server_looks()}
        for path in ('db/re/mob_db.yml', 'db/import/mob_db.yml'):
            known |= set(re.findall(r'^    AegisName: (\w+)', (ROOT / path).read_text(encoding='utf-8'), re.M))
        headers = re.compile(r'^(?!//)[^\t\n]+\t(?:script|shop|duplicate\([^)\n]*\))\t[^\t\n]+\t([A-Za-z\d]\w*)', re.M)
        unknown = {(path.name, look) for path in (ROOT / 'npc/custom').rglob('*.txt')
                   for look in headers.findall(path.read_text(encoding='utf-8', errors='replace'))
                   if not look.isdigit() and look not in known}

        self.assertEqual(unknown, set())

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

    def test_consignment_stall_should_stay_hidden_until_dressed_when_refreshed(self):
        # The client closes when a class with no women, like a Minstrel, shows as one for a moment (#300).
        script = (ROOT / 'npc/custom/consign.txt').read_text(encoding='utf-8').split('\nOnRefresh:')[1].split('\n}')[0]
        dressing = re.findall(r'(?m)^\t+(disablenpc|setnpcdisplay|setunitdata|enablenpc)\b', script)

        # The first disablenpc puts an empty stall away.
        self.assertRegex(' '.join(dressing), r'^disablenpc disablenpc setnpcdisplay (setunitdata )+enablenpc$')

    def test_monster_looks_should_have_hair_and_colors_only_on_a_job_when_given_every_custom_monster(self):
        entries = (ROOT / 'db/import/mob_avail.yml').read_text(encoding='utf-8').split('  - Mob: ')[1:]
        self.assertGreater(len(entries), 100)
        for entry in entries:
            if re.search(r'^    (Sex|HairStyle|HairColor|ClothColor|Weapon):', entry, re.M):
                self.assertRegex(entry, r'\n    Sprite: JOB_')

    def test_class_looks_should_be_womens_when_given_every_custom_monster(self):
        # The client draws a class's look on a monster as a woman, whatever its Sex, and closes with an error if the
        # class has no women (#298). A man needs the sprite of an official monster in his class's clothes.
        text = (ROOT / 'db/import/mob_avail.yml').read_text(encoding='utf-8')
        self.assertNotRegex(text, r'(?m)^    Sex: Male')
        self.assertNotRegex(text, r'(?m)^    Sprite: JOB_\S*(BARD|CLOWN|MINSTREL|TROUBADOUR|KAGEROU|SHINKIRO)')

    def test_monster_pictures_should_be_ones_the_client_knows_when_given_every_custom_monster(self):
        ids = {look.removeprefix('JT_'): number for look, number in server_looks().items()}
        for path in ('db/re/mob_db.yml', 'db/import/mob_db.yml'):
            text = (ROOT / path).read_text(encoding='utf-8')
            mobs = {aegis: int(number) for number, aegis in
                    re.findall(r'^  - Id: (\d+)\n    AegisName: (\S+)$', text, re.M)}
            ids.update(mobs)
        self.assertGreater(len(mobs), 500)
        pictures = {key for key, _ in table_entries(NAMES.read_bytes())}
        known = {number for key, number in table_entries(IDENTITY.read_bytes()) if key in pictures}
        text = (ROOT / 'db/import/mob_avail.yml').read_text(encoding='utf-8')
        borrowed = dict(re.findall(r'^  - Mob: (\S+)\n    Sprite: (\S+)', text, re.M))

        # The server sends the borrowed monster's own ID, even if that one borrows too. JOB_ looks are player classes.
        looks = {mob: borrowed.get(mob, mob) for mob in {**mobs, **borrowed}}
        self.assertEqual([mob for mob, look in looks.items()
                          if not look.startswith('JOB_') and ids.get(look) not in known], [])
