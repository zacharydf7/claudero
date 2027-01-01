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
from grf import write_grf  # noqa: E402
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
    # Acts 1 and 2, the five acts' camps and Gloamhaven Manor
    "act1-2.grf": re.compile(
        r"data/((a[1-5]_camp|a1_(den|man\d[lr]|(fild|dun)\d+)|a2_(crypt|(fild|hive|dun)\d+))\.(gat|gnd|rsw)"
        r"|(texture|model)/(hubs|manor|fields|act1dun|act2|act2dun)/.+)"),
    # Acts 3 to 5, and the acts' instances with their minimaps
    "act3-5.grf": re.compile(
        r"data/((a3_(cove|isle|lib|nest|wreck|(fild|root|dun)\d+)|a4_(shore|(fild|abbey|dun|fire)\d+)"
        r"|a5_(forge|(fild|wyrm|ice|tem|dun)\d+)|a\d_deep)\.(gat|gnd|rsw)|texture/유저인터페이스/map/a\d_deep\.bmp"
        r"|(texture|model)/(act[345](dun)?|deep)/.+)"),
    # The lands after Act 5, and the Market Square. Their minimaps are here too, to keep patch.grf under its size
    # limit.
    "lands.grf": re.compile(
        r"data/((texture/유저인터페이스/map/)?(market|a1_ember\d+|a2_(glass\d+|sealed)|a3_(tide\d+|shrine)"
        r"|a4_(soul|crypt)\d+|a5_(isles|coil|rime|vault\d+|works|beds|heart)|a6_(roots|vale\d|ground|draft|gnawed)|root_(wood|sand|sea|still|end))\.(gat|gnd|rsw|bmp)"
        r"|(texture|model)/(market|ember|glass|tide|soul|sky|forge|unmade|root)/.+)"),
    # The Standstill, the Vacancy, the Last Anvil, Selvage, which leads to all three, the Blank Page, the Last Field, the
    # Ventures, the six classic Waystones, the Reckoning Ring, the Gathering Garden, the Training Grounds, the Lady's
    # guest room, Cauldron Moor and Drowner's Ford. Every other minimap is here too, to keep patch.grf under its size
    # limit: this is the smallest archive.
    "still.grf": re.compile(
        r"data/((a6_(camp|sea|tarry|splash|back|last|street|wind|desk|folio|under|drawer|ink|house"
        r"|even|mill|small|smith|anvil|end|morrow|table|lady|sunk|tide|list|knock|tale)"
        r"|a1_feast|a4_mines|dra_hoard|tou_ring|a2_caravan|a3_temple|a5_abbey|a4_(ring|moor|ford)|garden|drill_yard|a1_guest"
        r"|ws_(church|payon|clock|pyramid|ship|geffen|field))\.(gat|gnd|rsw)"
        r"|texture/유저인터페이스/map/.+\.bmp|(texture|model)/(still|vacant|anvil|blank|venture|star|side|moor)/.+)"),
}
GENERATED = {"patch.grf", *ARCHIVES, "iro.grf", "data.ini", "data/clientinfo.xml", "data/sclientinfo.xml",
             EXTERNAL_SETTINGS.lower()}


def render(name: str) -> str:
    # Read as bytes so that the template's line endings are kept.
    template = (client_config / name).read_bytes().decode("utf-8")
    for key in ("SERVER_NAME", "PUBLIC_IP", "PORTAL_HOST"):
        template = template.replace("{" + key + "}", os.environ[key])
    return template


def pack(archive: str, files: dict[str, bytes | Path]) -> Path:
    """The archive, in a file of its own until it takes the place of the one players have."""
    path = output / f"{archive}.tmp"
    with path.open("wb") as file:
        write_grf(file, files)
    return path


def wanted_files() -> dict[str, bytes | Path]:
    """Each file players get: its content, or for an archive, the file it's in."""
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
                    maps[archive][name] = path
                else:
                    packed[name] = path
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
    loose["patch.grf"] = pack("patch.grf", packed)
    for archive, files in maps.items():
        loose[archive] = pack(archive, files)
    loose["iro.grf"] = pack("iro.grf", {path.relative_to(iro).as_posix().replace("/", "\\"): path
                                        for path in sorted(iro.rglob("*")) if path.is_file()})
    loose["DATA.INI"] = (client_config / "DATA.INI").read_bytes()
    return loose


def checksum(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def main() -> None:
    files_dir.mkdir(parents=True, exist_ok=True)
    wanted = wanted_files()

    for relative, content in wanted.items():
        target = files_dir / relative
        if isinstance(content, Path):
            os.replace(content, target)
        elif not target.is_file() or target.read_bytes() != content:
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
            {"path": relative, "size": (files_dir / relative).stat().st_size, "sha256": checksum(files_dir / relative)}
            for relative in sorted(wanted)
        ],
    }
    temporary = output / "manifest.json.tmp"
    temporary.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, output / "manifest.json")
    print(f"Patch: {len(wanted)} files")


if __name__ == "__main__":
    main()
