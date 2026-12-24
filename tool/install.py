"""Put the `ideas` command in ~/.local/bin, or take it off.

The packages go in an environment of their own, named for tool/requirements.txt. It is built and
tried first. Only then does the command switch to it, in one step, so a failed install leaves the
old command working. The command runs the code in this folder, so there is no second copy of it.
"""

import argparse
import fcntl
import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME = Path.home()
DATA = HOME / ".local/share/ideas-wiki"
BIN = HOME / ".local/bin"
COMMAND = BIN / "ideas"
MARK = "# Made by the ideas wiki installer."
PATH_LINE = 'export PATH="$HOME/.local/bin:$PATH"'


class Stop(Exception):
    """Nothing was switched. The message says why."""


def launcher(python):
    return f"#!/bin/sh\n{MARK}\nexec {shlex.quote(str(python))} -B {shlex.quote(str(REPO / 'tool/ideas.py'))} \"$@\"\n"


def owner():
    """The wiki folder the installed command belongs to, or None. Stops if the name is taken."""
    if COMMAND.is_symlink() or COMMAND.exists():
        text = "" if COMMAND.is_symlink() or not COMMAND.is_file() else COMMAND.read_text(errors="replace")
        lines = text.split("\n")
        if len(lines) != 4 or lines[1] != MARK:
            raise Stop(f"{COMMAND} is another program. It was not replaced.")
        return Path(shlex.split(lines[2])[3]).parent.parent
    other = shutil.which("ideas", path=os.environ.get("IDEAS_CALLER_PATH", os.environ.get("PATH")))
    if other:
        raise Stop(f"Another command named ideas is already at {other}. Nothing was installed.")
    return None


def run(*command, cwd=None):
    result = subprocess.run([str(c) for c in command], cwd=cwd, capture_output=True, text=True, check=False)
    if result.returncode:
        raise Stop(f"{command[0]} {command[1]} failed. The old command, if any, still works.\n{result.stderr[-1500:]}")


def works(python):
    """Whether an environment can draw a one-page site, tried away from the real pages."""
    if not python.exists():
        return False
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "docs").mkdir()
        (Path(folder) / "docs/index.md").write_text("# Works\n")
        (Path(folder) / "zensical.toml").write_text('[project]\nsite_name = "Trial"\n')
        tried = subprocess.run([str(python), "-m", "zensical", "build"], cwd=folder, capture_output=True, check=False)
        return tried.returncode == 0 and (Path(folder) / "site/index.html").is_file()


def on_path():
    return str(BIN) in os.environ.get("IDEAS_CALLER_PATH", "").split(":")


def add_to_path():
    profile = HOME / ".zshrc"
    if on_path() or (profile.is_file() and PATH_LINE in profile.read_text(errors="replace").split("\n")):
        return
    if profile.is_symlink():
        print(f"{profile} is a link, so it was left alone. Add this line to it: {PATH_LINE}")
        return
    old = profile.read_text(errors="replace") if profile.is_file() else ""
    with profile.open("a") as f:
        f.write(("" if not old or old.endswith("\n") else "\n") + PATH_LINE + "\n")
    print(f"Added ~/.local/bin to your PATH in {profile}. Open a new terminal window.")


def install():
    current = owner()
    if current not in (None, REPO) and (current / "tool/ideas.py").is_file():
        raise Stop(f"`ideas` already opens the wiki in {current}. To move it here, run {current / 'install'} --remove first.")
    needs = REPO / "tool/requirements.txt"
    home = DATA / hashlib.sha256(needs.read_bytes()).hexdigest()[:12]
    python = home / "bin/python"
    built = not works(python)
    if built:
        print("Getting the packages. This happens once.")
        run("uv", "--no-config", "venv", "--quiet", "--clear", "--python", "3.12", home)
        run("uv", "--no-config", "pip", "install", "--quiet", "--python", python, "-r", needs)
        if not works(python):
            raise Stop("The new packages could not draw a test page. The old command, if any, still works.")
    wanted = launcher(python)
    switched = not COMMAND.exists() or COMMAND.read_text() != wanted
    if switched:
        BIN.mkdir(parents=True, exist_ok=True)
        fresh = BIN / f".ideas-{os.getpid()}"
        fresh.write_text(wanted)
        fresh.chmod(0o755)
        os.replace(fresh, COMMAND)
    add_to_path()
    print("Installed." if built or switched else "Already installed. Nothing changed.")
    print(f"Command: {COMMAND}\nWiki:    {REPO / 'wiki'}\nNext:    ideas open")


def remove():
    current = owner()
    if current is None:
        print("Not installed. Nothing changed.")
        return
    if current != REPO:
        raise Stop(f"`ideas` belongs to {current}. Run {current / 'install'} --remove.")
    COMMAND.unlink()
    for old in DATA.iterdir():
        if re.fullmatch(r"[0-9a-f]{12}", old.name) and not old.is_symlink():
            shutil.rmtree(old)
    print(f"Removed the command and its packages. Your pages are untouched in {REPO / 'wiki'}")


def main():
    parser = argparse.ArgumentParser(prog="install", description="Install the ideas command, or take it off.")
    parser.add_argument("--remove", action="store_true", help="take the command off; the pages stay")
    args = parser.parse_args()
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        with (DATA / "lock").open("w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Stop("Another install is running. Try again when it is done.") from None
            remove() if args.remove else install()
    except (Stop, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
