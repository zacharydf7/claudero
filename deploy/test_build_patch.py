"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib
import re
import unittest
from pathlib import Path

build_patch = importlib.import_module("build-patch")
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "client-patch/data"


class BuildPatchTests(unittest.TestCase):
    def test_archives_should_load_before_the_base_client_when_the_client_starts(self):
        lines = (ROOT / "deploy/client/DATA.INI").read_text(encoding="ascii").split()

        self.assertEqual(lines, ["[Data]"] + [f"{i}={name}" for i, name in enumerate(
            ["patch.grf", *build_patch.ARCHIVES, "iro.grf", "new.grf", "data.grf"])])

    def test_archives_should_take_every_large_map_file_when_given_the_client_patch(self):
        left = [path.relative_to(DATA.parent).as_posix() for path in DATA.rglob("*") if path.is_file()]
        for files in build_patch.ARCHIVES.values():
            taken = [name for name in left if files.fullmatch(name)]
            self.assertTrue(taken)
            left = [name for name in left if name not in taken]

        self.assertLess(sum((DATA.parent / name).stat().st_size for name in left), 50_000_000)

    def test_patch_should_hold_every_model_and_texture_of_ours_when_a_map_or_model_names_it(self):
        ours = "|".join({path.name for kind in ("model", "texture") for path in (DATA / kind).iterdir()}).encode()
        for path in [*DATA.glob("*.rsw"), *DATA.glob("*.gnd"), *DATA.rglob("*.rsm")]:
            named = {name.decode() for name in re.findall(rb"(?:%s)\\\w+\.(?:rsm|bmp)" % ours, path.read_bytes())}
            missing = [name for name in named
                       if not (DATA / {"rsm": "model", "bmp": "texture"}[name[-3:]] / name.replace("\\", "/")).is_file()]
            with self.subTest(path.name):
                self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
