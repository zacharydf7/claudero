"""One test needs Lua: python -m pip install lupa

Run with: python -m unittest discover -s deploy -p "test_*.py" """
import hashlib
import importlib
import json
import os
import re
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

from translation import SYSTEM_NAMES

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

build_patch = importlib.import_module("build-patch")
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "client-patch/data"


class BuildPatchTests(unittest.TestCase):
    def test_archives_should_load_before_the_base_client_when_the_client_starts(self):
        lines = (ROOT / "deploy/client/DATA.INI").read_text(encoding="ascii").split()

        self.assertEqual(lines, ["[Data]"] + [f"{i}={name}" for i, name in enumerate(
            ["patch.grf", *build_patch.ARCHIVES, "iro.grf", "new.grf", "data.grf"])])
        self.assertLessEqual(len(lines) - 1, 8)  # the client reads ten, and the test client adds up to two

    def test_archives_should_take_every_large_map_file_when_given_the_client_patch(self):
        left = [path.relative_to(DATA.parent).as_posix() for path in DATA.rglob("*") if path.is_file()]
        for files in build_patch.ARCHIVES.values():
            taken = [name for name in left if files.fullmatch(name)]
            self.assertTrue(taken)
            left = [name for name in left if name not in taken]

        # The rest stays in patch.grf, packed: sprites shrink to a third of their size there, and pictures hardly.
        self.assertLess(sum(len(zlib.compress((DATA.parent / name).read_bytes())) for name in left), 35_000_000)

    @unittest.skipUnless(LuaRuntime, "needs Lua: python -m pip install lupa")
    def test_our_quests_and_achievements_should_load_when_the_client_reads_them(self):
        """A mistake in one of these files costs every player the whole list, the official entries included."""
        for name, table in (("quests", "QuestInfoList"), ("achievements", "achievement_tbl")):
            lua = LuaRuntime()
            lua.execute(f"{table} = {{}}")
            lua.execute((ROOT / f"deploy/client/{name}.lua").read_text(encoding="utf-8"))
            self.assertGreater(len(list(lua.globals()[table])), 0)

    def test_main_should_list_each_file_as_it_is_on_disk_when_it_runs_again_after_a_change(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder, "client-patch"), Path(folder, "patch")
            (source / "data").mkdir(parents=True)
            translation = dict.fromkeys([*SYSTEM_NAMES, build_patch.QUESTS, build_patch.ACHIEVEMENTS], b"text")
            archives = {"patch.grf", *build_patch.ARCHIVES, "iro.grf"}
            settings = dict.fromkeys(("SERVER_NAME", "PUBLIC_IP", "PORTAL_HOST"), "test")
            with (mock.patch.multiple(build_patch, source=source, iro=Path(folder, "client-iro"), output=output,
                                      files_dir=output / "files", translation_files=lambda cache: dict(translation)),
                  mock.patch.dict(os.environ, settings), mock.patch("builtins.print")):
                sums = []
                for ground in (b"before", b"after"):
                    (source / "data/a5_dun04.gat").write_bytes(ground)
                    (output / "files").mkdir(parents=True, exist_ok=True)
                    (output / "files/retired.grf").write_bytes(b"")
                    build_patch.main()

                    listed = json.loads((output / "manifest.json").read_text(encoding="utf-8"))["files"]
                    files = {path.relative_to(output / "files").as_posix(): path.read_bytes()
                             for path in (output / "files").rglob("*") if path.is_file()}
                    self.assertEqual({file["path"]: (file["size"], file["sha256"]) for file in listed},
                                     {name: (len(data), hashlib.sha256(data).hexdigest()) for name, data in files.items()})
                    self.assertEqual({name for name in files if name.endswith(".grf")}, archives)
                    self.assertEqual({path.name for path in output.iterdir()}, {"files", "manifest.json"})
                    sums.append({name: files[name] for name in archives})

        self.assertEqual({name for name in archives if sums[0][name] != sums[1][name]}, {"act3-5.grf"})

    def test_patch_should_hold_every_model_and_texture_of_ours_when_a_map_or_model_names_it(self):
        ours = "|".join({path.name for kind in ("model", "texture") for path in (DATA / kind).iterdir()}).encode()
        for path in [*DATA.glob("*.rsw"), *DATA.glob("*.gnd"), *DATA.rglob("*.rsm")]:
            named = {name.decode() for name in re.findall(rb"(?:%s)\\[\w.-]+?\.(?:rsm|bmp)" % ours, path.read_bytes())}
            missing = [name for name in named
                       if not (DATA / {"rsm": "model", "bmp": "texture"}[name[-3:]] / name.replace("\\", "/")).is_file()]
            with self.subTest(path.name):
                self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
