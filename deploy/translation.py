"""Lays out the English fan translation (github.com/llchrisll/ROenglishRE) for this client.

The project's Tools/ClientGenerator.bat builds a client folder from Translation/: the Renewal files, the Pre-Renewal
files over them, then each Compatibility/<date> folder up to the client's date (its Pre-Renewal subfolder when it
has one). translation_files() does the same for this client from the pinned commit, which is downloaded once into a
cache folder.

The translation keeps its Lua files in SystemEN/. This Ragexe is packed and can't be patched, and it loads some of
them from SystemEN/ (itemInfo.lua) and others from their kRO System/ names, so each file ships under both. Lua loads
source text as readily as the compiled .lub files they replace.

Only those loose files ship. The client's new.grf already holds the translation's data/ files, from an older commit
that matches the client's content; the current ones name items and monsters this client doesn't have, and the
client stops at each one with an error.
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
# Translation files this client doesn't need: we render DATA.INI ourselves, and cps.dll is for older clients.
SKIPPED = {"data.ini", "cps.dll"}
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
    return {name: content for key, (name, content) in result.items() if key not in SKIPPED}


def client_files(layered: dict[str, bytes]) -> dict[str, bytes]:
    """Returns the loose files to ship, by client path."""
    return {
        LOOSE_NAMES.get(path.lower(), path): content
        for path, content in layered.items() if not path.lower().startswith("data/")
    }


def add_system_copies(loose: dict[str, bytes]) -> None:
    """Copies each SystemEN file to its System name. Run it after client-patch/ overrides, so they reach both."""
    for source, target in SYSTEM_NAMES.items():
        loose[target] = loose[source]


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


def translation_files(cache: Path) -> dict[str, bytes]:
    """Returns the translation's loose files, downloading it into cache the first time."""
    return client_files(layer(read_translation(download(cache))))
