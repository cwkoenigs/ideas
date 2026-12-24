"""Show and check the wiki. Only `ideas adopt FOLDER` and requests made in the open wiki call a model.

  ideas         what is in the wiki
  ideas open    read it in the browser, and ask Claude there to change it
  ideas adopt   list projects that have no page yet; free
  ideas adopt FOLDER
                write or refresh a project's page from its README: one model
                request, usually a few cents, and it saves the change to Git
  ideas check   look for broken links, bad headers and quotes that changed

Exit codes: 0 fine, 1 something in the wiki needs fixing, 2 the command could not run.
"""

import argparse
import hashlib
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
WIKI = REPO / "wiki"
KINDS = {"ideas": ("philosophy", "practice"), "sources": ("source",), "projects": ("project",)}
STATUSES = ("draft", "reviewed")
POINTERS = {"sources": "sources", "led-to": "ideas", "ideas": "ideas", "used-in": "projects"}
PORT = 8795


class Stop(Exception):
    """The command could not run. The message says what to do."""


def files():
    if not (WIKI / "README.md").is_file():
        raise Stop(f"No wiki here: {WIKI / 'README.md'} is missing.")
    return {p.relative_to(WIKI).as_posix(): p.read_text(encoding="utf-8") for p in sorted(WIKI.rglob("*.md"))}


def header(text):
    """The page's front matter as a dict, or None when it has none."""
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    found = yaml.safe_load(match[1])
    return found if isinstance(found, dict) else None


def quotes(text):
    """Each quote block as one line of text, so rewrapping a quote does not count as a change."""
    found, block = [], []
    for line in [*text.split("\n"), ""]:
        if line.startswith(">"):
            block.append(line[1:].strip())
        elif block:
            found.append(" ".join(" ".join(block).split()))
            block = []
    return found


def header_problems(pages):
    problems = []
    for name, text in pages.items():
        folder = name.partition("/")[0]
        if folder not in KINDS or name.endswith("/README.md"):
            continue
        try:
            head = header(text)
        except yaml.YAMLError:
            problems.append(f"{name}: the header is not valid YAML")
            continue
        if head is None:
            problems.append(f"{name}: no header")
            continue
        if head.get("kind") not in KINDS[folder]:
            problems.append(f"{name}: kind should be {' or '.join(KINDS[folder])}")
        if folder == "ideas" and head.get("status") not in STATUSES:
            problems.append(f"{name}: status should be {' or '.join(STATUSES)}")
        for field, place in POINTERS.items():
            for page in head.get(field) or []:
                if f"{place}/{page}.md" not in pages:
                    problems.append(f"{name}: {field} names {page}, which has no page in {place}/")
        if not re.search(r"^# \S", text, re.M):
            problems.append(f"{name}: no title")
    return problems


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=False)


def committed():
    """The pages as last committed, or None before the first commit."""
    listing = git("ls-tree", "-r", "--name-only", "-z", "HEAD", "--", "wiki")
    if listing.returncode:
        return None
    names = [n for n in listing.stdout.split("\0") if n.endswith(".md")]
    return {n.removeprefix("wiki/"): git("show", f"HEAD:{n}").stdout for n in names}


def quote_changes(old, new):
    """Quotes that were committed and are now gone or reworded, and quotes that are new."""
    before = {(q, name) for name, text in old.items() for q in quotes(text)}
    after = {(q, name) for name, text in new.items() for q in quotes(text)}
    still, known = {q for q, _ in after}, {q for q, _ in before}
    return (
        sorted((name, q) for q, name in before if q not in still),
        sorted((name, q) for q, name in after if q not in known),
    )


def zensical(*args, **options):
    # The site builder loads tool/ideas_lists.py by name.
    env = {**os.environ, "PYTHONPATH": str(REPO / "tool"), "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run([sys.executable, "-m", "zensical", *args], cwd=REPO, env=env, check=False, **options)


def summary():
    pages = files()
    for folder in KINDS:
        names = [n for n in pages if n.startswith(folder + "/") and not n.endswith("/README.md")]
        drafts = sum((header(pages[n]) or {}).get("status") == "draft" for n in names)
        print(f"{folder:<9} {len(names):>3}" + (f"  ({drafts} still a draft)" if drafts else ""))
    print(f"\nPages: {WIKI}\nideas open    read it in the browser\nideas adopt   projects with no page yet\nideas check   links, headers and quotes")
    return 0


def problems(pages):
    """Broken links and bad headers."""
    found = header_problems(pages)
    built = zensical("build", "--strict", "--clean", capture_output=True, text=True)
    if built.returncode:
        plain = re.sub(r"\x1b\[[0-9;]*m", "", built.stdout + built.stderr)
        links = re.findall(r"(?:Warning|Error): (.+)\n\W*(\S+\.md:\d+)", plain)
        if not links:
            raise Stop("The site could not be built:\n" + plain[-1500:])
        found += [f"{where}: {what}" for what, where in links]
    return found


def check():
    pages = files()
    found = problems(pages)
    old = committed()
    gone, added = quote_changes(old, pages) if old is not None else ([], [])
    found += [f'{name}: a quote changed or went missing: "{q}"' for name, q in gone]
    for problem in found:
        print(problem)
    if gone:
        print("Quotes are the owner's exact words. If they asked for the change, commit it and check again.")
    if old is None:
        print("Quotes not compared: nothing is committed yet.")
    for name, q in added:
        print(f'New quote, compare it with the original: {name}: "{q}"')
    import projects

    for name, project in projects.adopted(pages).items():
        if projects.stale(project):
            print(f"{name}: the README changed after its overview was written. To refresh it: ideas adopt {project['head']['folder']}")
    print(f"{len(pages)} pages, {len(found)} to fix." if found else f"{len(pages)} pages, nothing to fix.")
    return 1 if found else 0


def adopt(folder):
    import ask
    import projects

    if not folder:
        found = projects.waiting(files())
        for item in found:
            print(f"{item['changed'] or '          '}  {item['folder']}")
        print(f"\nProjects with no page yet: {len(found)}. To add one: ideas adopt FOLDER" if found else "Every project found has a page.")
        return 0
    before = ask.snapshot()
    try:
        name = projects.adopt(folder, ask.once)
    except ValueError as exc:
        raise Stop(str(exc)) from None
    if ask.snapshot() == before:
        print(f"Nothing changed in {name}.")
        return 0
    wrong = ask.commit([f"wiki/{name}"], f"Adopt {name.removeprefix('projects/').removesuffix('.md')}")
    print(f"Wrote {WIKI / name}" + (f"\nGit could not commit it: {wrong}" if wrong else ""))
    return 0


def running(port):
    """Whether this wiki is already being served on the port. Stops if something else is."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2) as reply:
            page = reply.read().decode("utf-8", "replace")
    except urllib.error.HTTPError:
        page = ""
    except OSError:
        return False
    if "<title>" in page and "static/style.css" in page and "Ideas" in page:
        return True
    raise Stop(f"Another program is using port {port}. Try: ideas open --port {port + 1}")


def open_when_ready(address):
    """Open the browser once the home page answers. The server listens before the site is drawn."""
    for _ in range(150):
        try:
            with urllib.request.urlopen(address, timeout=2):
                webbrowser.open(address)
                return
        except OSError:
            time.sleep(0.2)


def show(port, browser):
    files()
    address = f"http://127.0.0.1:{port}/"
    if running(port):
        print(f"Already open at {address}")
        if browser:
            webbrowser.open(address)
        return 0
    print(f"{address}  (Ctrl-C to stop)", flush=True)
    import ask  # it imports this module, so not at the top

    try:
        ask.serve(port)
    except OSError:
        print(f"The Ask Claude panel is off: another program is using port {port + 1}.", flush=True)
    if browser:
        threading.Thread(target=open_when_ready, args=(address,), daemon=True).start()
    try:
        quick = 0  # times in a row that it quit almost at once
        while True:
            began = time.time()
            code = zensical("serve", "-a", f"127.0.0.1:{port}").returncode
            # It quits when its settings file changes, with its own port still in use. Start it again.
            quick = quick + 1 if time.time() - began < 3 else 0
            if code <= 0 or quick == 3:
                return 2 if code else 0
            time.sleep(1)
    except KeyboardInterrupt:
        return 0


def environment(repo=REPO):
    """The name of the environment the current requirements need. The installer uses it too."""
    return hashlib.sha256((repo / "tool/requirements.txt").read_bytes()).hexdigest()[:12]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ideas", description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    commands = parser.add_subparsers(dest="command")
    opening = commands.add_parser("open", help="read the wiki in the browser")
    opening.add_argument("--port", type=int, default=PORT)
    opening.add_argument("--no-browser", action="store_true", help="only print the address")
    adopting = commands.add_parser("adopt", help="list projects with no page, or write one for a folder")
    adopting.add_argument("folder", nargs="?", help="the project's folder")
    commands.add_parser("check", help="look for broken links, bad headers and changed quotes")
    args = parser.parse_args(argv)
    try:
        if Path(sys.prefix).name != environment():
            raise Stop(f"The tool changed since it was installed. Run {REPO / 'install'} once.")
        if args.command == "open":
            return show(args.port, not args.no_browser)
        if args.command == "adopt":
            return adopt(args.folder)
        return check() if args.command == "check" else summary()
    except (Stop, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
