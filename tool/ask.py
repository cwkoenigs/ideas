"""The Ask Claude panel: runs Claude Code on one request at a time while the wiki is open.

Claude can only read this folder, edit wiki/ and open web pages. Code does the rest: it notes what
changed, checks links, headers and quotes, commits, and can undo. A change with a problem is not
committed until the owner says to keep it.
"""

import json
import os
import re
import shutil
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import ideas

LIMIT = 600  # seconds for one request
TOOLS = "Read,Edit,Write,Glob,Grep,WebFetch"
FIRST = """You are editing this wiki for its owner, from a panel inside the open wiki. Read AGENTS.md first and follow it.
You cannot run commands. The panel checks and commits your edits, so skip those steps.
The help text of the owner's commands is below. When a command answers their question, tell them which one to type and
whether its help says it calls a model or costs money. Don't guess at a command or option that the help does not show.
If the message is a question, answer it and change nothing.
Quote the owner only from messages they typed here, word for word.
Reply in a few short plain sentences: what you changed and anything you need from them.

"""


def claude():
    places = [os.environ.get("PATH", ""), str(Path.home() / ".local/bin"), "/opt/homebrew/bin", "/usr/local/bin"]
    return shutil.which("claude", path=os.pathsep.join(places))


def commands():
    """The help text of `ideas` and of each command a project page names, read now so it is never out of date."""
    found = [f"$ ideas --help\n{ideas.__doc__}"]
    path = os.pathsep.join([os.environ.get("PATH", ""), str(Path.home() / ".local/bin")])
    for name, text in ideas.files().items():
        command = (ideas.header(text) or {}).get("command") if name.startswith("projects/") else None
        program = re.fullmatch(r"[a-z][a-z0-9-]*", str(command)) and shutil.which(str(command), path=path)
        if program:
            try:
                shown = subprocess.run([program, "--help"], capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL, check=False)
            except (OSError, subprocess.TimeoutExpired):
                continue
            found.append(f"$ {command} --help\n{(shown.stdout or shown.stderr)[:8000]}")
    return "\n\n".join(found) + "\n\n"


def snapshot():
    return {p.relative_to(ideas.REPO).as_posix(): p.read_bytes() for p in ideas.WIKI.rglob("*") if p.is_file() and p.name != ".DS_Store"}


def pages(files):
    return {n.removeprefix("wiki/"): b.decode("utf-8", "replace") for n, b in files.items() if n.endswith(".md")}


def commit(names, message):
    """Commit only these files. Returns what went wrong, or ""."""
    for args in (["add", "-A", "--", *names], ["commit", "-q", "-m", message, "--", *names]):
        result = ideas.git(*args)
        if result.returncode:
            return (result.stderr or result.stdout).strip()[-300:]
    return ""


class Panel:
    def __init__(self):
        self.lock = threading.Lock()
        self.messages, self.changes = [], []
        self.said = []  # what the owner typed, to compare new quotes with
        self.session = self.process = self.started = None

    def state(self):
        last = self.changes[-1] if self.changes else None
        return {
            "messages": self.messages,
            "busy": self.started is not None,
            "seconds": int(time.time() - self.started) if self.started else 0,
            "undo": last["title"] if last else None,
            "held": bool(last and not last["committed"]),
        }

    def note(self, text, who="wiki"):
        self.messages.append({"who": who, "text": text})

    def ask(self, page, text):
        with self.lock:
            if self.started:
                raise ValueError("Claude is still working on the last request.")
            if self.changes and not self.changes[-1]["committed"]:
                raise ValueError("Keep or undo the last change first.")
            if not claude():
                raise ValueError("Claude Code is not installed on this computer.")
            self.started = time.time()
        self.said.append(text)
        self.note(text, "you")
        threading.Thread(target=self.work, args=(page, text), daemon=True).start()

    def work(self, page, text):
        try:
            before, old = snapshot(), set(ideas.problems(ideas.files()))
            reply, details = self.run(page, text)
            self.note(reply, "claude")
            self.finish(text, before, old, details)
        except Exception as exc:  # noqa: BLE001 — the panel must always come back
            self.note(f"That did not work: {exc}")
        finally:
            self.started = self.process = None

    def run(self, page, text):
        """One Claude Code request. Returns its reply and a line on time and cost."""
        prompt = ("" if self.session else FIRST + commands()) + f"The page open now: wiki/{page}\nTheir message:\n\n{text}"
        command = [
            claude(), "-p", "--output-format", "json", "--model", os.environ.get("IDEAS_MODEL", "sonnet"),
            "--restricted", "--strict-mcp-config", "--permission-mode", "dontAsk",
            "--tools", TOOLS, "--allowedTools", "Edit(/wiki/**)", "WebFetch",
        ]  # fmt: skip
        if self.session:
            command += ["--resume", self.session]
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "PYTHONPATH")}
        self.process = subprocess.Popen(
            command, cwd=ideas.REPO, env=env, text=True,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )  # fmt: skip
        try:
            out, err = self.process.communicate(prompt, timeout=LIMIT)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.communicate()
            return "Stopped: it took more than 10 minutes.", ""
        if self.process.returncode < 0:
            return "Stopped.", ""
        try:
            result = json.loads(out)
        except ValueError:
            result = {"is_error": True, "result": (err or out).strip()[-400:]}
        if result.get("is_error") or self.process.returncode:
            self.session = None
            return f"Claude Code could not answer: {result.get('result') or err.strip()[-400:]}", ""
        self.session = result.get("session_id")
        cost = result.get("total_cost_usd")
        took = f"{round(time.time() - self.started)} seconds"
        return result.get("result") or "Done.", took + (f", ${cost:.2f} at list price" if cost else "")

    def finish(self, title, before, old, details):
        after = snapshot()
        names = sorted(n for n in before.keys() | after.keys() if before.get(n) != after.get(n))
        if not names:
            self.note("No page changed." + (f" {details}." if details else ""))
            return
        found = [p for p in ideas.problems(ideas.files()) if p not in old]
        gone, added = ideas.quote_changes(pages(before), pages(after))
        said = " ".join(" ".join(self.said).split())
        found += [f'{n}: a quote changed or went missing: "{q}"' for n, q in gone]
        found += [f'{n}: this quote is not word for word from what you typed here: "{q}"' for n, q in added if q not in said]
        change = {"title": " ".join(title.split())[:70], "names": names, "before": before, "after": after, "committed": False}
        self.changes.append(change)
        lines = ["Changed " + ", ".join(n.removeprefix("wiki/") for n in names) + "." + (f" {details}." if details else "")]
        if found:
            lines += ["Not saved to history yet. Keep it or undo it:", *found]
        else:
            lines += self.save(change)
        self.note("\n".join(lines))

    def save(self, change):
        wrong = commit(change["names"], change["title"])
        change["committed"] = True
        return [f"The pages changed, but Git could not commit them: {wrong}"] if wrong else []

    def idle(self):
        if self.started:
            raise ValueError("Claude is still working. Wait or stop it first.")

    def keep(self):
        self.idle()
        if self.changes and not self.changes[-1]["committed"]:
            self.note("\n".join(["Kept."] + self.save(self.changes[-1])))

    def undo(self):
        self.idle()
        if not self.changes:
            raise ValueError("Nothing to undo.")
        change, now = self.changes[-1], snapshot()
        moved = [n for n in change["names"] if now.get(n) != change["after"].get(n)]
        if moved:
            raise ValueError(f"{', '.join(moved)} changed again since then, so nothing was undone.")
        for name in change["names"]:
            path = ideas.REPO / name
            if name in change["before"]:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(change["before"][name])
            else:
                path.unlink()
        self.changes.pop()
        wrong = commit(change["names"], f"Undo: {change['title']}") if change["committed"] else ""
        self.note(f"Undone: {change['title']}" + (f"\nGit could not commit it: {wrong}" if wrong else ""))

    def right(self, page):
        """The owner says a draft is right. No model needed."""
        self.idle()
        before = snapshot()
        path = ideas.WIKI / page
        text, count = re.subn(r"(?m)\A(---\n(?:.*\n)*?status: )draft$", r"\1reviewed", path.read_text(encoding="utf-8"), count=1)
        if not count:
            raise ValueError("This page is not a draft.")
        path.write_text(text, encoding="utf-8")
        change = {"title": f"Reviewed: {page}", "names": [f"wiki/{page}"], "before": before, "after": snapshot(), "committed": False}
        self.changes.append(change)
        self.note("\n".join([f"Marked {page} as reviewed."] + self.save(change)))

    def stop(self):
        if self.process:
            self.process.terminate()


def serve(port):
    """Listen beside the site, on the next port. Only the wiki's own pages can use it."""
    panel = Panel()
    names = ("127.0.0.1", "localhost")
    origins, hosts = {f"http://{n}:{port}" for n in names}, {f"{n}:{port + 1}" for n in names}

    class Handler(BaseHTTPRequestHandler):
        def answer(self, data, status=200):
            try:
                self.write(json.dumps(data).encode(), status)
            except ConnectionError:
                pass  # the page reloaded because it changed; it asks again

        def write(self, raw, status):
            self.send_response(status)
            if self.headers.get("Origin") in origins:
                self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def ours(self):
            if self.headers.get("Origin") in origins and self.headers.get("Host") in hosts:
                return True
            self.answer({}, 403)
            return False

        def do_OPTIONS(self):
            if self.ours():
                self.answer({})

        def do_GET(self):
            if self.ours():
                self.answer(panel.state())

        def do_POST(self):
            if not self.ours():
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 100_000 or self.headers.get_content_type() != "application/json":
                    raise ValueError("That message is too long.")
                data = json.loads(self.rfile.read(size))
                if self.path in ("/ask", "/right"):
                    page = str(data.get("page"))
                    if page not in ideas.files():
                        raise ValueError("Open a wiki page first.")
                if self.path == "/ask":
                    text = str(data.get("text", "")).strip()
                    if not text:
                        raise ValueError("Type something first.")
                    panel.ask(page, text)
                elif self.path == "/right":
                    panel.right(page)
                elif self.path in ("/keep", "/undo", "/stop"):
                    getattr(panel, self.path[1:])()
                else:
                    return self.answer({}, 404)
                self.answer(panel.state())
            except (ValueError, OSError, ideas.Stop) as exc:
                self.answer({"error": str(exc)}, 400)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port + 1), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
