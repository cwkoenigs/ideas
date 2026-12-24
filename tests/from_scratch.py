"""Install and use the wiki in a clean place: a copy of this folder and an empty home.

Your real command, pages and settings are not touched. Exit codes: 0 passed, 1 failed.
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FAILED = []
FAKE_CLAUDE = """#!PYTHON
import json, sys
from pathlib import Path
told = sys.stdin.read()
if "--json-schema" in sys.argv:
    Path("GIVEN").write_text(" ".join(sys.argv) + told)
    print(json.dumps({"structured_output": {"summary": "A tool for frobs.", "overview": "> It <b>frobs</b>. Run frob."}}))
    raise SystemExit
if "--resume" not in sys.argv:
    Path("GIVEN").write_text(" ".join(sys.argv) + told)
if "The panel ran" in told or "was not run" in told:
    Path("GIVEN").write_text(told)
    print(json.dumps({"result": "I saw the output", "session_id": "s1"}))
    raise SystemExit
ask, page = told.rsplit("message:\\n\\n", 1)[1], Path("wiki/ideas/trial.md")
if ask.startswith("RUN"):
    print(json.dumps({"result": "Shall I?\\n" + ask, "session_id": "s1"}))
    raise SystemExit
text, (verb, _, rest) = page.read_text(), ask.partition(" ")
text = {
    "ADD": text + "\\n" + rest + "\\n",
    "QUOTE": text + "\\n> " + rest + "\\n",
    "INVENT": text + "\\n> I never said this\\n",
    "REWORD": text.replace("> keep teh exact\\n> words", "reworded"),
}[verb]
page.write_text(text)
print(json.dumps({"result": "ok", "session_id": "s1", "total_cost_usd": 0.01}))
"""


def expect(what, ok, detail=""):
    print(("ok    " if ok else "FAIL  ") + what)
    if not ok:
        FAILED.append(what)
        print(detail)


def snapshot(*folders):
    return {
        str(p): (p.stat().st_mtime_ns, p.read_bytes())
        for folder in folders for p in sorted(folder.rglob("*"))
        if p.is_file() and not {".git", ".site", ".cache", "__pycache__"} & set(p.parts)
    }


def main():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        home, repo = root / "home", root / "my ideas"  # a space in the path must work
        home.mkdir()
        shutil.copytree(REPO, repo, ignore=shutil.ignore_patterns(".git", ".site", ".cache", "__pycache__"))
        cache = subprocess.run(["uv", "cache", "dir"], capture_output=True, text=True, check=True).stdout.strip()
        pythons = subprocess.run(["uv", "python", "dir"], capture_output=True, text=True, check=True).stdout.strip()
        # The real home's ~/.local/bin is left off, so an installed `ideas` cannot get in the way.
        real = str(Path.home() / ".local/bin")
        tools = root / "tools"
        tools.mkdir()
        (tools / "uv").symlink_to(shutil.which("uv"))
        path = os.pathsep.join([str(tools), *(p for p in os.environ["PATH"].split(os.pathsep) if p != real)])
        env = {**os.environ, "HOME": str(home), "PATH": path, "UV_CACHE_DIR": cache, "UV_PYTHON_INSTALL_DIR": pythons}
        command = home / ".local/bin/ideas"

        def run(*args, **more):
            return subprocess.run([str(a) for a in args], cwd=repo, env={**env, **more}, capture_output=True, text=True, check=False)

        def git(*args):
            return run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args)

        # Install
        command.parent.mkdir(parents=True)
        command.write_text("#!/bin/sh\necho mine\n")
        r = run(repo / "install")
        expect("another program called ideas is not replaced", r.returncode == 2 and "mine" in command.read_text(), r.stdout + r.stderr)
        command.unlink()
        (tools / "ideas").write_text("#!/bin/sh\n")
        (tools / "ideas").chmod(0o755)
        r = run(repo / "install")
        expect("one elsewhere on the PATH is not hidden", r.returncode == 2 and not command.exists(), r.stdout + r.stderr)
        (tools / "ideas").unlink()
        r = run(repo / "install")
        expect("installs", r.returncode == 0 and command.is_file(), r.stdout + r.stderr)
        expect("adds the PATH line once", (home / ".zshrc").read_text().count(".local/bin") == 1)
        before = snapshot(command.parent, repo, home / ".local/share/ideas-wiki")
        profile = (home / ".zshrc").read_bytes()
        r = run(repo / "install")
        after = snapshot(command.parent, repo, home / ".local/share/ideas-wiki")
        same = {k: v for k, v in before.items() if not k.endswith("/lock")} == {k: v for k, v in after.items() if not k.endswith("/lock")}
        expect("a second install changes nothing", r.returncode == 0 and "Nothing changed" in r.stdout and same and profile == (home / ".zshrc").read_bytes(), r.stdout + r.stderr)

        # A broken update leaves the old command alone
        needs = repo / "tool/requirements.txt"
        good, old = needs.read_text(), command.read_text()
        needs.write_text(good + "no-such-package-for-ideas==0.0.1\n")
        r = run(repo / "install")
        expect("a failed update keeps the old command", r.returncode == 2 and command.read_text() == old, r.stdout + r.stderr)
        r = run(command)
        expect("an update that needs installing says so", r.returncode == 2 and "install" in r.stderr, r.stdout + r.stderr)
        needs.write_text(good)

        # A second copy does not take the command over
        other = root / "second"
        shutil.copytree(repo, other)
        r = run(other / "install")
        expect("a second copy does not take the command", r.returncode == 2 and command.read_text() == old, r.stdout + r.stderr)

        # Use
        pages = snapshot(repo / "wiki")
        r = run(command)
        expect("plain ideas lists the wiki", r.returncode == 0 and "sources" in r.stdout, r.stdout + r.stderr)
        r = run(command, "check")
        expect("check works before the first commit", r.returncode == 0 and "nothing is committed" in r.stdout, r.stdout + r.stderr)
        git("init", "-q")
        git("add", "-A")
        r = git("commit", "-qm", "start")
        expect("commits", r.returncode == 0, r.stderr)
        r = run(command, "check")
        again = run(command, "check")
        expect("check passes twice", r.returncode == again.returncode == 0 and r.stdout == again.stdout, r.stdout + r.stderr)
        expect("no command changed a page", pages == snapshot(repo / "wiki"))
        expect("nothing is left to commit", not git("status", "--porcelain").stdout)

        # Mistakes are caught. The page is made here, so the test does not depend on the real pages.
        page = repo / "wiki/ideas/trial.md"
        text = "---\nkind: practice\nstatus: draft\nsources: []\n---\n\n# Trial\n\n> keep teh exact\n> words\n"
        page.write_text(text)
        r = run(command, "check")
        expect("a new quote is listed", r.returncode == 0 and "New quote" in r.stdout, r.stdout + r.stderr)
        git("add", "-A")
        git("commit", "-qm", "trial")
        for what, changed, code, says in [
            ("a reworded quote", text.replace("teh", "the"), 1, "a quote changed"),
            ("a rewrapped quote is fine and", text.replace("exact\n> words", "exact words"), 0, "nothing to fix"),
            ("a broken link", text + "\n[x](nowhere.md)\n", 1, "trial.md:"),
            ("a source with no page", text.replace("[]", "[nowhere]"), 1, "nowhere"),
            ("a missing header", "# Trial\n\n> keep teh exact words\n", 1, "no header"),
        ]:
            page.write_text(changed)
            r = run(command, "check")
            expect(f"{what} gives {code}", r.returncode == code and says in r.stdout, r.stdout + r.stderr)
        page.write_text(text)

        # Open
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))  # the panel takes the port after it
            port = s.getsockname()[1]
        address = f"http://127.0.0.1:{port}/"

        def read(where, want):
            for _ in range(50):
                try:
                    body = urllib.request.urlopen(address + where, timeout=2).read().decode()
                    if want in body:
                        return True
                except OSError:
                    pass
                time.sleep(0.2)
            return False

        # A stand-in for Claude Code does what the message says and keeps what it was given.
        given = root / "given"
        fake = tools / "claude"
        fake.write_text(FAKE_CLAUDE.replace("GIVEN", str(given)).replace("PYTHON", sys.executable))
        fake.chmod(0o755)
        (tools / "trialtool").write_text(f"#!/bin/sh\n[ \"$1\" = --help ] && echo 'usage: trialtool frobnicate' && exit\necho \"$@ in $(pwd)\" >> '{root}/ran'\necho did it\n")
        (tools / "trialtool").chmod(0o755)
        (repo / "wiki/projects/trialtool.md").write_text("---\nkind: project\ncommand: trialtool\n---\n\n# Trial tool\n")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.invalid")
        git("add", "-A")
        git("commit", "-qm", "trial tool")

        def call(where, data=None, origin=None):
            headers = {"Origin": origin or f"http://127.0.0.1:{port}", "Content-Type": "application/json"}
            body = None if data is None else json.dumps(data).encode()
            try:
                with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port + 1}{where}", body, headers), timeout=5) as reply:
                    return json.loads(reply.read())
            except urllib.error.HTTPError as reply:
                return {"code": reply.code, **json.loads(reply.read())}

        def ask(text, where="/ask"):
            state = call(where, {"page": "ideas/trial.md", "text": text})
            while state.get("busy"):
                time.sleep(0.2)
                state = call("/state")
            return state

        # A stand-in browser notes what the page answered at the moment it was opened.
        browser, opened = root / "browser", root / "opened"
        browser.write_text(f'#!/bin/sh\ncurl -s -o /dev/null -w "%{{http_code}}" "$1" > "{opened}"\n')
        browser.chmod(0o755)
        serving = subprocess.Popen([command, "open", "--port", str(port)], cwd=home, env={**env, "BROWSER": str(browser)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            expect("open shows a page", read("ideas/trial/", "keep teh exact"))
            for _ in range(50):
                if opened.is_file() and opened.read_text():
                    break
                time.sleep(0.2)
            expect("the browser opens only once the site is ready", opened.is_file() and opened.read_text() == "200")
            expect("the header shows above the title", read("ideas/trial/", "practice · draft"))
            page.write_text(text + "\nadded while open\n- first item\n- second item\n")
            expect("an edit shows up while open", read("ideas/trial/", "added while open"))
            expect("a list right under a line shows as a list", read("ideas/trial/", "<li>second item</li>"))
            r = run(command, "check")
            expect("check works while open, and open survives it", r.returncode == 0 and read("ideas/trial/", "second item"), r.stdout + r.stderr)
            page.write_text(text)
            settings = repo / "zensical.toml"
            settings.write_text(settings.read_text().replace('site_name = "Ideas"', 'site_name = "Ideas again"'))
            expect("a settings change does not stop the wiki", read("ideas/trial/", "Ideas again"))
            git("checkout", "zensical.toml")
            expect("nor does changing it back", read("ideas/trial/", "- Ideas</title>"))

            # Ask Claude
            clean = lambda: not git("status", "--porcelain").stdout  # noqa: E731
            expect("another site cannot use the panel", call("/ask", {"page": "ideas/trial.md", "text": "x"}, "http://evil.example")["code"] == 403)
            state = ask("ADD a line")
            told = given.read_text() if given.exists() else ""
            expect("a request changes the page and is committed", "a line" in page.read_text() and clean() and state["undo"], state)
            expect("the agent gets the commands, read fresh", "ideas check" in told and "trialtool frobnicate" in told, told)
            expect("the agent has no shell", "Bash" not in told and "--restricted" in told, told)
            call("/undo", {})
            expect("undo puts the page back", page.read_text() == text and clean())
            state = ask("QUOTE my exact words")
            expect("a quote that was typed is accepted", not state["held"] and clean(), state)
            state = ask("INVENT")
            expect("a made-up quote waits for the owner", state["held"] and not clean(), state)
            expect("nothing else runs until then", "code" in call("/ask", {"page": "ideas/trial.md", "text": "ADD x"}))
            call("/undo", {})
            state = ask("REWORD")
            expect("a reworded quote waits for the owner", state["held"], state)
            call("/keep", {})
            expect("keep commits it", clean() and "reworded" in page.read_text())
            state = ask("ADD more")
            page.write_text(page.read_text() + "by hand\n")
            expect("undo never overwrites a later edit", "code" in call("/undo", {}) and "by hand" in page.read_text())
            git("add", "-A")
            git("commit", "-qm", "by hand")
            ran = root / "ran"
            state = ask(f"RUN: trialtool go 'a b' IN: {home}")
            expect("a command waits for a click", "trialtool go" in str(state["run"]) and not ran.exists(), state)
            state = ask("", "/run")
            expect("Run runs it in the right folder", ran.is_file() and ran.read_text() == f"go a b in {home}\n", state)
            expect("its output goes back to Claude", "did it" in given.read_text() and {"who": "claude", "text": "I saw the output"} in state["messages"], state)
            ask(f"RUN: trialtool again IN: {home}")
            state = call("/skip", {})
            expect("a declined command does not run", not state["run"] and "again" not in ran.read_text())
            state = ask("RUN: ideas check")
            expect("ideas check runs without a click", not state["run"] and "nothing to fix" in given.read_text(), state)
            for bad in ("RUN: rm -rf x", "RUN: trialtool x && rm y", "RUN: trialtool x IN: /no/such/folder"):
                state = ask(bad)
                expect(f"refused: {bad[5:]}", not state["run"] and "was not run" in given.read_text(), state)

            # Projects
            work = home / "dev"
            frob = work / "Frob Tool"
            (frob / "docs").mkdir(parents=True)
            (frob / "README.md").write_text("# Frob\n\nIt frobs live.\n\n[guide](docs/guide.md) ![x](../../../etc/passwd)\n")
            for args in (["init", "-q"], ["remote", "add", "origin", "https://me:secret@github.com/me/frob.git"], ["add", "-A"], ["commit", "-qm", "first"]):
                run("git", "-C", frob, "-c", "user.name=T", "-c", "user.email=t@example.invalid", *args)
            (repo / "wiki/projects/README.md").write_text(f"---\nlook-in: [{work}]\n---\n\n# Projects\n\n<div id=\"project-list\"></div>\n")
            git("add", "-A")
            git("commit", "-qm", "look in")
            # Copies and set-aside folders do not crowd the list.
            run("git", "clone", "-q", frob, work / "frob-copy")
            run("git", "clone", "-q", frob, work / "_archive" / "old")
            shutil.copytree(frob, work / "no-remote-frob")
            run("git", "-C", work / "no-remote-frob", "remote", "remove", "origin")
            untouched = snapshot(frob)
            given.unlink()
            r = run(command, "adopt")
            expect("adopt alone lists projects and asks nothing", r.returncode == 0 and "Frob Tool" in r.stdout and "no page yet: 1." in r.stdout and not given.exists(), r.stdout + r.stderr)
            r = run(command, "adopt", frob)
            made = repo / "wiki/projects/frob-tool.md"
            body = made.read_text() if made.exists() else ""
            expect("adopt writes a page and commits it", r.returncode == 0 and "A tool for frobs." in body and clean(), r.stdout + r.stderr + body)
            expect("no login, HTML or false quote gets in", "secret" not in body and "<b>" not in body and "\n>" not in body, body)
            told = given.read_text()
            expect("the overview request has no tools", "--tools  " in told and "It frobs live" in told, told)
            seen = call("/page?page=projects/frob-tool.md")["project"]
            expect("the README is shown live, with its links", "It frobs live" in seen["readme"] and "github.com/me/frob/blob/HEAD/docs/guide.md" in seen["readme"], seen)
            expect("nothing outside the project is shown", 'src=""' in seen["readme"], seen)
            expect("an adopted project leaves the list", not call("/page?page=projects/README.md")["waiting"])
            (frob / "README.md").write_text("# Frob\n\nIt frobs faster.\n")
            seen = call("/page?page=projects/frob-tool.md")["project"]
            (frob / "README.md").write_text("# Frob\n\n1. One:\n   ```bash\n   frob one\n   ```\n2. Two\n\n[one](#frob)\n\nIt frobs faster.\n")
            seen = call("/page?page=projects/frob-tool.md")["project"]
            shown = seen["readme"]
            expect("code inside a numbered list is drawn right", ">frob one\n</code></pre>" in shown and shown.count("<ol") == 1, shown)
            expect("headings can be linked to", '<h3 id="frob">' in shown, shown)
            expect("a changed README shows at once and is noticed", "faster" in seen["readme"] and seen["stale"], seen)
            r = run(command, "check")
            expect("check mentions it and still passes", r.returncode == 0 and "README changed" in r.stdout, r.stdout + r.stderr)
            made.write_text(made.read_text() + "\n## My notes\n\nkeep me\n")
            git("add", "-A")
            git("commit", "-qm", "notes")
            state = call("/adopt", {"folder": seen["folder"]})
            while state.get("busy"):
                time.sleep(0.2)
                state = call("/state")
            body = made.read_text()
            expect("refreshing keeps the rest of the page", "keep me" in body and body.count("## Overview") == 1 and clean(), state)
            expect("and the page is current again", not call("/page?page=projects/frob-tool.md")["project"]["stale"])
            expect("only listed folders can be adopted from the page", "code" in call("/adopt", {"folder": str(home)}))
            (frob / "README.md").write_text("# Frob\n\nIt frobs live.\n\n[guide](docs/guide.md) ![x](../../../etc/passwd)\n")
            expect("the project's own files were only read", {k: v[1] for k, v in untouched.items()} == {k: v[1] for k, v in snapshot(frob).items()})
            call("/right", {"page": "ideas/trial.md"})
            expect("a page is marked right without a model", "status: reviewed" in page.read_text() and clean())

            r = run(command, "open", "--no-browser", "--port", port)
            expect("opening twice reuses the first", r.returncode == 0 and "Already open" in r.stdout, r.stdout + r.stderr)
        finally:
            os.killpg(serving.pid, 15)
            serving.wait()

        # Remove
        r = run(repo / "install", "--remove")
        expect("remove takes the command and leaves the pages", r.returncode == 0 and not command.exists() and page.is_file(), r.stdout + r.stderr)
        r = run(repo / "install", "--remove")
        expect("removing twice is fine", r.returncode == 0, r.stdout + r.stderr)
    print(f"\n{len(FAILED)} failed." if FAILED else "\nAll passed.")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
