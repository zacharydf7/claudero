"""Writes client.zip: a game client folder plus the launcher, without any player's personal files.

    python make-client-zip.py <client-folder> <launcher-folder> <output.zip>

Files are stored uncompressed: the GRFs and music are already compressed, so deflating them only costs time.
"""
import sys
import zipfile
from pathlib import Path

# Top-level names left out of the client: personal files, and launcher files that come from <launcher-folder>.
EXCLUDED = {"screenshot", "replay", "memo", "savedata", "launcher.exe", "launcher.json", "launcher-state.json"}
LAUNCHER_FILES = ("Launcher.exe", "launcher.json")


def client_files(client: Path):
    for path in sorted(client.rglob("*")):
        relative = path.relative_to(client)
        if path.is_file() and relative.parts[0].lower() not in EXCLUDED and path.suffix.lower() != ".log":
            yield path, relative.as_posix()


def main() -> None:
    client, launcher, output = (Path(arg) for arg in sys.argv[1:4])
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as archive:
        for path, name in client_files(client):
            archive.write(path, name)
        for name in LAUNCHER_FILES:
            archive.write(launcher / name, name)
    print(f"Wrote {output} ({output.stat().st_size / 1024 ** 3:.1f} GB)")


if __name__ == "__main__":
    main()
