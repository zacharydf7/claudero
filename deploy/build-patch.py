"""Builds the client patch served at https://<PORTAL_HOST>/patch/: every file under client-patch/, plus
data/clientinfo.xml rendered from deploy/client/clientinfo.xml (which must stay comment-free before its root
element: the game client's XML parser rejects that), and a manifest.json the launcher reads.

Run by setup.sh and update.sh with deploy/.env loaded into the environment. Files are synced in place
(never by replacing the output folder) because Caddy bind-mounts it, and manifest.json is written last.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

repo = Path(__file__).resolve().parent.parent
source = repo / "client-patch"
output = repo / "deploy" / "generated" / "patch"
files_dir = output / "files"


def render_clientinfo() -> bytes:
    template = (repo / "deploy" / "client" / "clientinfo.xml").read_text(encoding="utf-8")
    for key in ("SERVER_NAME", "PUBLIC_IP", "PORTAL_HOST"):
        template = template.replace("{" + key + "}", os.environ[key])
    # The client reads clientinfo.xml as EUC-KR, as its XML declaration says.
    return template.encode("euc-kr")


def wanted_files() -> dict[str, bytes]:
    wanted = {}
    if source.is_dir():
        for path in sorted(source.rglob("*")):
            if path.is_file():
                wanted[path.relative_to(source).as_posix()] = path.read_bytes()
    if "data/clientinfo.xml" in wanted:
        sys.exit("client-patch/data/clientinfo.xml is generated; edit deploy/client/clientinfo.xml instead.")
    wanted["data/clientinfo.xml"] = render_clientinfo()
    return wanted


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

    executable = json.loads((repo / "deploy" / "client" / "client.json").read_text(encoding="utf-8"))["executable"]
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
