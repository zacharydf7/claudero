"""Lays out the English fan translation (github.com/llchrisll/ROenglishRE) for this client.

The project's Tools/ClientGenerator.bat builds a client folder from Translation/: the Renewal files, the Pre-Renewal
files over them, then each Compatibility/<date> folder up to the client's date (its Pre-Renewal subfolder when it
has one). translation_files() does the same for this client from the pinned commit, which is downloaded once into a
cache folder.

The translation keeps its Lua files in SystemEN/ and expects a Ragexe patched to load them from there, but this
Ragexe is packed and can't be patched, so the files it loads from System/ are also shipped under their System/
names. Lua loads source text as readily as the compiled .lub files they replace.
"""
import tarfile
import urllib.request
from pathlib import Path

REPOSITORY = "llchrisll/ROenglishRE"
COMMIT = "0684eddba47f87f6c77a14c25416e86a35d30461"
MODE = "Pre-Renewal"
# The bat's chain for a 2025-12-17 client, the newest it offers that isn't newer than this 2026-02-19 Ragexe.
# Compatibility folders for older clients (and 2020-01-22, which the bat never applies) are left out.
COMPATIBILITY = [
    "2017-06-14", "2017-12-13", "2018-06-20", "2019-06-05", "2020-09-02", "2021-10-28", "2022-03-30", "2022-04-06",
    "2022-06-02", "2022-08-31", "2022-09-28", "2022-12-07", "2023-01-18", "2023-08-02", "2023-09-20", "2024-03-11",
    "2024-04-03", "2024-05-02", "2024-08-07", "2024-10-16", "2025-01-22", "2025-06-18", "2025-09-02", "2025-12-17",
]
# Removed by the bat for clients this new.
REMOVED = (
    "data/luafiles514/lua files/hateffectinfo/", "data/luafiles514/lua files/selectpackage/selectpackageitem.lub",
)
# Translation files this client doesn't need: we render clientinfo.xml and DATA.INI ourselves, and cps.dll is a
# replacement for older clients.
SKIPPED = {"data.ini", "cps.dll", "data/clientinfo.xml", "data/sclientinfo.xml"}
LOOSE_NAMES = {"tipoftheday.txt": "tipOfTheDay.txt"}
# SystemEN file -> the System file this Ragexe loads instead.
SYSTEM_NAMES = {
    "SystemEN/itemInfo.lua": "System/itemInfo_true.lub",
    "SystemEN/mapInfo.lub": "System/mapInfo_true.lub",
    "SystemEN/achievements.lub": "System/achievement_list.lub",
    "SystemEN/Towninfo.lub": "System/Towninfo.lub",
    "SystemEN/tipbox.lub": "System/tipbox.lub",
    "SystemEN/spopup.lub": "System/spopup.lub",
    "SystemEN/OngoingQuests.lub": "System/OngoingQuestInfoList_True.lub",
    "SystemEN/RecommendedQuests.lub": "System/RecommendedQuestInfoList_True.lub",
    "SystemEN/QuestClassificationInfo.lub": "System/QuestClassificationInfo.lub",
    "SystemEN/PrivateAirplane.lub": "System/PrivateAirplane_true.lub",
    "SystemEN/Rune/desc.lub": "System/Rune/rune_desc.lub",
    "SystemEN/Rune/set_desc.lub": "System/Rune/runeset_desc.lub",
}


def layer(translation: dict[str, bytes]) -> dict[str, bytes]:
    """Applies the folders to {Translation-relative path: content} in ClientGenerator.bat's order; later ones win.

    A Compatibility folder with a subfolder for this mode contributes only that subfolder; otherwise it contributes
    everything but its Renewal/ subfolder. Paths match without regard to case, like on Windows.
    """
    def files_in(folder: str) -> dict[str, bytes]:
        prefix = folder + "/"
        return {path[len(prefix):]: content for path, content in translation.items() if path.startswith(prefix)}

    overlays = [files_in("Renewal"), files_in(MODE)]
    for date in COMPATIBILITY:
        folder = f"Compatibility/{date}"
        overlays.append(files_in(f"{folder}/{MODE}") or {
            path: content for path, content in files_in(folder).items() if not path.startswith("Renewal/")
        })

    result: dict[str, tuple[str, bytes]] = {}
    for overlay in overlays:
        for path, content in overlay.items():
            name = result.get(path.lower(), (path, b""))[0]
            result[path.lower()] = (name, content)
    return {
        name: content for key, (name, content) in result.items()
        if key not in SKIPPED and not key.startswith(REMOVED)
    }


def korean_name(segment: str) -> str:
    """Repairs a name whose EUC-KR bytes were read as Windows-1252, as the translation's texture folders are."""
    raw = bytearray()
    for character in segment:
        try:
            raw += character.encode("cp1252")
        except UnicodeEncodeError:
            # Windows maps the bytes cp1252 leaves undefined (0x81, 0x8D, ...) to the same code points.
            if ord(character) > 0xFF:
                return segment
            raw.append(ord(character))
    try:
        return raw.decode("cp949")
    except UnicodeDecodeError:
        return segment


def client_files(layered: dict[str, bytes]) -> tuple[dict[str, bytes], dict[str, bytes]]:
    """Splits layered files into (loose files by client path, GRF files by data\\ path)."""
    loose, packed = {}, {}
    for path, content in layered.items():
        if path.lower().startswith("data/"):
            packed["\\".join(korean_name(segment) for segment in path.split("/"))] = content
        else:
            loose[LOOSE_NAMES.get(path.lower(), path)] = content
    for source, target in SYSTEM_NAMES.items():
        loose[target] = loose[source]
    return loose, packed


def download(cache: Path) -> Path:
    archive = cache / f"ROenglishRE-{COMMIT}.tar.gz"
    if not archive.is_file():
        cache.mkdir(parents=True, exist_ok=True)
        partial = archive.with_suffix(".part")
        print(f"Downloading {REPOSITORY} at {COMMIT[:12]}...")
        with urllib.request.urlopen(f"https://codeload.github.com/{REPOSITORY}/tar.gz/{COMMIT}") as response:
            partial.write_bytes(response.read())
        partial.replace(archive)
    return archive


def read_translation(archive: Path) -> dict[str, bytes]:
    """Reads the files under Translation/ that layer() uses from the GitHub tarball."""
    wanted = ("Renewal/", MODE + "/") + tuple(f"Compatibility/{date}/" for date in COMPATIBILITY)
    files = {}
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar:
            # Members are "<repository>-<commit>/Translation/...".
            parts = member.name.split("/", 2)
            if member.isfile() and len(parts) == 3 and parts[1] == "Translation" and parts[2].startswith(wanted):
                files[parts[2]] = tar.extractfile(member).read()
    return files


def translation_files(cache: Path) -> tuple[dict[str, bytes], dict[str, bytes]]:
    """Returns (loose files, GRF files) of the translation, downloading it into cache the first time."""
    return client_files(layer(read_translation(download(cache))))
