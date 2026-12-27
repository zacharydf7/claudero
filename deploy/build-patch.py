"""Builds the client patch served at https://<PORTAL_HOST>/patch/ and the manifest.json the launcher reads.

This client reads data\\ files from its GRF archives before loose files, and new.grf carries its own
clientinfo.xml pointing at 127.0.0.1. So everything under client-patch/data/, plus clientinfo.xml and
ExternalSettings_kr.lub rendered from deploy/client/, is packed into patch.grf, and deploy/client/DATA.INI makes the
client load patch.grf before its other GRFs. Other files under client-patch/ (System/ Lua files, for example) ship
loose. The large files that rarely change go in archives of their own, loaded next, so a change to the patch doesn't
make players download them again: the maps we made (ARCHIVES), and the item and headgear pictures copied from iRO
(client-iro/, deploy/iro.py) in iro.grf.

The English translation's SystemEN/ files (see translation.py) ship too, unless client-patch/ has a file at the same
path, and then each is copied to the System/ name this Ragexe loads. The server's own quests (deploy/client/quests.lua)
are appended to the translation's quest list, so the quest window shows their titles and descriptions, and its own
achievements (deploy/client/achievements.lua) to the achievement list.

Run by setup.sh and update.sh with deploy/.env loaded into the environment. Files are synced in place
(never by replacing the output folder) because Caddy bind-mounts it, and manifest.json is written last.
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grf import build_grf  # noqa: E402
from translation import add_system_copies, translation_files  # noqa: E402

repo = Path(__file__).resolve().parent.parent
source = repo / "client-patch"
iro = repo / "client-iro"
client_config = repo / "deploy" / "client"
output = repo / "deploy" / "generated" / "patch"
files_dir = output / "files"
EXTERNAL_SETTINGS = "data/luafiles514/lua files/service_korea/ExternalSettings_kr.lub"
QUESTS = "SystemEN/OngoingQuests.lub"
ACHIEVEMENTS = "SystemEN/achievements.lub"
# What goes in an archive of its own instead of patch.grf, each listed in deploy/client/DATA.INI.
ARCHIVES = {
    "act1.grf": re.compile(r"data/(a1_(den|(fild|dun)\d+)\.(gat|gnd|rsw)|(texture|model)/(fields|act1dun)/.+)"),
    "act2.grf": re.compile(r"data/(a2_(crypt|(fild|hive|dun)\d+)\.(gat|gnd|rsw)|(texture|model)/act2(dun)?/.+)"),
    "act3.grf": re.compile(
        r"data/(a3_(cove|isle|lib|nest|wreck|(fild|root|dun)\d+)\.(gat|gnd|rsw)|(texture|model)/act3(dun)?/.+)"),
    "act4.grf": re.compile(
        r"data/(a4_(shore|(fild|abbey|dun|fire)\d+)\.(gat|gnd|rsw)|(texture|model)/act4(dun)?/.+)"),
    "camps.grf": re.compile(r"data/((a\d_camp|a1_man\d[lr])\.(gat|gnd|rsw)|(texture|model)/(hubs|manor)/.+)"),
}
GENERATED = {"patch.grf", *ARCHIVES, "iro.grf", "data.ini", "data/clientinfo.xml", "data/sclientinfo.xml",
             EXTERNAL_SETTINGS.lower()}


def render(name: str) -> str:
    # Read as bytes so that the template's line endings are kept.
    template = (client_config / name).read_bytes().decode("utf-8")
    for key in ("SERVER_NAME", "PUBLIC_IP", "PORTAL_HOST"):
        template = template.replace("{" + key + "}", os.environ[key])
    return template


def wanted_files() -> dict[str, bytes]:
    loose, packed = translation_files(repo / "deploy" / "generated" / "translation"), {}
    maps: dict[str, dict[str, Path]] = {archive: {} for archive in ARCHIVES}
    if source.is_dir():
        for path in sorted(source.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(source).as_posix()
            if relative.lower() in GENERATED:
                sys.exit(f"client-patch/{relative} is generated; see deploy/client/ instead.")
            if relative.lower().startswith("data/"):
                name = relative.replace("/", "\\")
                archive = next((archive for archive, files in ARCHIVES.items() if files.fullmatch(relative)), None)
                if archive:
                    maps[archive][name] = path  # read when it's packed, so only one archive's maps are in memory at a time
                else:
                    packed[name] = path.read_bytes()
            else:
                loose[relative] = path.read_bytes()

    # The client reads clientinfo.xml as EUC-KR, as its XML declaration says.
    clientinfo = render("clientinfo.xml").encode("euc-kr")
    # The client picks clientinfo.xml or sclientinfo.xml depending on how it was built; ship both.
    packed["data\\clientinfo.xml"] = clientinfo
    packed["data\\sclientinfo.xml"] = clientinfo
    # Its AssistAddr is where the client finds rAthena's web server, which keeps account settings and guild emblems.
    packed[EXTERNAL_SETTINGS.replace("/", "\\")] = render("ExternalSettings_kr.lub").encode("ascii")
    loose[QUESTS] = loose[QUESTS] + b"\n" + (client_config / "quests.lua").read_bytes()
    loose[ACHIEVEMENTS] = loose[ACHIEVEMENTS] + b"\n" + (client_config / "achievements.lua").read_bytes()
    add_system_copies(loose)
    loose["patch.grf"] = build_grf(packed)
    for archive, files in maps.items():
        loose[archive] = build_grf({name: path.read_bytes() for name, path in files.items()})
    loose["iro.grf"] = build_grf({path.relative_to(iro).as_posix().replace("/", "\\"): path.read_bytes()
                                  for path in sorted(iro.rglob("*")) if path.is_file()})
    loose["DATA.INI"] = (client_config / "DATA.INI").read_bytes()
    return loose


def main() -> None:
    wanted = wanted_files()
    files_dir.mkdir(parents=True, exist_ok=True)

    for relative, content in wanted.items():
        target = files_dir / relative
        if not target.is_file() or target.read_bytes() != content:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)

    for path in sorted(files_dir.rglob("*"), reverse=True):
        relative = path.relative_to(files_dir).as_posix()
        if path.is_file() and relative not in wanted:
            path.unlink()
        elif path.is_dir() and not any(path.iterdir()):
            path.rmdir()

    executable = json.loads((client_config / "client.json").read_text(encoding="utf-8"))["executable"]
    manifest = {
        "executable": executable,
        "files": [
            {"path": relative, "size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
            for relative, content in sorted(wanted.items())
        ],
    }
    temporary = output / "manifest.json.tmp"
    temporary.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, output / "manifest.json")
    print(f"Patch: {len(wanted)} files")


if __name__ == "__main__":
    main()
