"""Starts the game client against the test server (deploy/testserver.sh), from a folder of its own, so the live client
is never changed:
    pythonw deploy/testclient.py <live client folder> <test client folder>
The test folder mirrors the live one with hard links for files and junctions for folders, so each start picks up the
launcher's latest patch without copying gigabytes; both folders must be on the same drive. The folders the client
writes to (settings, screenshots, replays) are its own, with the live settings copied once. Its own DATA.INI puts
testserver.grf first, whose server list points at the test server's login on this PC. It starts the test server's
containers if they're stopped and waits for the map server, then the game. Errors show in a message box, since a
shortcut runs it with no console.
"""
import ctypes
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from grf import build_grf

REPO = Path(__file__).resolve().parent.parent
# deploy/testserver/conf/char_conf.txt and docker-compose.yml set these.
LOGIN_PORT = 6901
CONTAINERS = ["claudero-test-db", "claudero-test-login", "claudero-test-char", "claudero-test-map"]
OWN_FILES = {"data.ini", "testserver.grf"}
# Folders the client writes to. savedata holds its options, keys and window layout.
OWN_FOLDERS = {"savedata", "screenshot", "replay", "memo"}


def mirror(live: Path, test: Path) -> None:
    """Links the live client's files and folders into the test folder, except the folders the client writes to, and
    drops links the live one lost."""
    test.mkdir(exist_ok=True)
    names = {entry.name.lower() for entry in live.iterdir()}
    for entry in test.iterdir():
        if entry.name.lower() in OWN_FILES | OWN_FOLDERS or entry.name.lower() in names:
            continue
        if entry.is_junction():
            entry.rmdir()
        elif entry.is_file():
            entry.unlink()
    for entry in live.iterdir():
        target = test / entry.name
        if entry.name.lower() in OWN_FILES:
            continue
        if entry.name.lower() in OWN_FOLDERS:
            if target.exists():
                continue
            if entry.name.lower() == "savedata":
                shutil.copytree(entry, target)
            else:
                target.mkdir()
        elif entry.is_dir():
            if not target.exists():
                subprocess.run(["cmd", "/c", "mklink", "/J", str(target), str(entry)], check=True,
                               capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
        # The launcher replaces a file rather than rewriting it, which leaves the old link behind: relink it.
        elif not (target.exists() and os.path.samefile(entry, target)):
            target.unlink(missing_ok=True)
            os.link(entry, target)


def server_list() -> bytes:
    template = (REPO / "deploy" / "client" / "clientinfo.xml").read_text("utf-8")
    for key, value in {"{SERVER_NAME}": "Test server", "{PUBLIC_IP}": "127.0.0.1", "{PORTAL_HOST}": "127.0.0.1",
                       "<port>6900</port>": f"<port>{LOGIN_PORT}</port>"}.items():
        if key not in template:
            raise ValueError(f"deploy/client/clientinfo.xml no longer has {key}.")
        template = template.replace(key, value)
    return template.encode("euc-kr")


def write_if_changed(path: Path, content: bytes) -> None:
    """Leaves an unchanged file alone, so a second test client can start while the first holds it open."""
    if not (path.exists() and path.read_bytes() == content):
        path.write_bytes(content)


def write_client_files(live: Path, test: Path) -> None:
    """testserver.grf with the test server list, read before every archive the live DATA.INI names."""
    clientinfo = server_list()
    write_if_changed(test / "testserver.grf", build_grf({"data\\clientinfo.xml": clientinfo,
                                                         "data\\sclientinfo.xml": clientinfo}))
    archives = [line.split("=", 1)[1].strip() for line in (live / "DATA.INI").read_text("ascii").splitlines()
                if "=" in line]
    lines = ["[Data]"] + [f"{index}={name}" for index, name in enumerate(["testserver.grf", *archives])]
    write_if_changed(test / "DATA.INI", ("\r\n".join(lines) + "\r\n").encode("ascii"))


def start_test_server() -> None:
    try:
        result = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}} {{.State}}"], capture_output=True,
                                text=True, creationflags=subprocess.CREATE_NO_WINDOW)
    except FileNotFoundError:
        raise RuntimeError("Docker isn't installed, so the test server can't run.") from None
    if result.returncode != 0:
        raise RuntimeError("Docker isn't running. Start Docker Desktop, then try again.")
    states = dict(line.split(" ", 1) for line in result.stdout.splitlines() if " " in line)
    if any(name not in states for name in CONTAINERS):
        raise RuntimeError("The test server isn't set up. Run deploy/testserver.sh up first.")
    stopped = [name for name in CONTAINERS if states[name] != "running"]
    if stopped:
        subprocess.run(["docker", "start", *stopped], check=True, capture_output=True, text=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    wait_for_map_server()


def run(*args: str) -> str:
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                          errors="replace", creationflags=subprocess.CREATE_NO_WINDOW).stdout


def wait_for_map_server() -> None:
    """As deploy/testserver.sh up does: the map server loads every script before players can enter, and says it's
    ready once, so only its log since its own start counts."""
    started = run("docker", "inspect", "-f", "{{.State.StartedAt}}", "claudero-test-map").strip()
    deadline = None
    while "Server is 'ready'" not in run("docker", "logs", "--since", started, "claudero-test-map"):
        if deadline is None:
            message("The test server is starting. The game opens when it's ready, in about two minutes.", 0x40)
            deadline = time.time() + 600
        elif time.time() > deadline or run("docker", "inspect", "-f", "{{.State.Running}}",
                                           "claudero-test-map").strip() != "true":
            raise RuntimeError("The test server didn't finish starting. See docker logs claudero-test-map.")
        time.sleep(5)


def main(live: Path, test: Path) -> None:
    if live.resolve() == test.resolve():
        raise RuntimeError("The test client needs a folder of its own.")
    executables = sorted(live.glob("*Ragexe*.exe"))
    if not executables:
        raise RuntimeError(f"No game client (*Ragexe*.exe) in {live}.")
    start_test_server()
    mirror(live, test)
    write_client_files(live, test)
    # Through the shell, as the launcher does: the client asks for administrator rights.
    os.startfile(test / executables[-1].name, cwd=str(test))


def message(text: str, icon: int) -> None:
    ctypes.windll.user32.MessageBoxW(None, text, "Test server client", icon)


if __name__ == "__main__":
    try:
        if len(sys.argv) != 3:
            raise RuntimeError("Usage: pythonw deploy/testclient.py <live client folder> <test client folder>")
        main(Path(sys.argv[1]), Path(sys.argv[2]))
    except Exception as error:
        detail = error.stderr if isinstance(error, subprocess.CalledProcessError) else ""
        message(f"{error}\n{detail}".strip(), 0x10)
        sys.exit(1)
