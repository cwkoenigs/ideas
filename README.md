# Ideas

What Clark believes, where each idea came from, and which project used it. The pages are the Markdown files in [wiki/](wiki/README.md). The small tool beside them shows and checks them.

## Use it

```sh
./install       # once; needs git and uv
ideas open      # read it in the browser, and ask Claude there to change it
ideas adopt     # projects that have no page yet
ideas check     # broken links, bad headers, quotes that changed since the last commit
```

`ideas` alone lists what is here. Only `ideas adopt FOLDER` and requests you make in the open wiki call a model.

## Projects

`ideas adopt ~/dev/some-project`, or **Adopt** on the Projects page, makes a page for a project. Claude writes a short overview from its README, in one request.

- The README is never copied. The wiki reads it from the project's folder each time, so on a computer without that folder you see only the overview and the link.
- If the README changes later, the page says so and offers to refresh the overview.
- The project's folder is only read. Where to look for projects is `look-in` at the top of `wiki/projects/README.md`.

## Change it

Press **Ask Claude** on any page and say what to add or correct. It uses the Claude Code on your computer and your account, with Sonnet (set `IDEAS_MODEL` for another).

- It can read this folder, edit `wiki/` and open web pages.
- It can run `ideas` and the commands named on your project pages, such as `kp`. Help and `ideas check` run at once. For anything else it shows the exact command, and you press **Run**.
- Each change is checked and committed, and **Undo last change** takes it back. If a quote changed, or is not word for word what you typed, it waits for you to keep it or undo it.
- **This page is right** marks a draft as reviewed, without a model.

You can also run `claude` in this folder. [AGENTS.md](AGENTS.md) has the rules either way.

## What is here

| | |
|---|---|
| `wiki/` | The pages: `ideas/`, `sources/`, `projects/`, and the index in `README.md` |
| `tool/` | The command, its installer, the look of the site and the pinned packages |
| `zensical.toml` | Settings for Zensical, the program that draws the site |
| `tests/` | `python3 tests/from_scratch.py` tries it all in a clean place |

## Installing

- The installer never replaces another program called `ideas`, or one that opens a different copy of this wiki.
- It builds and tries the new packages first, and only then switches the command to them. If that fails, the old command still works.
- Running it again changes nothing. `./install --remove` takes the command off and leaves the pages.
- After pulling an update, `ideas` says so if it needs `./install` again. To go back, check out the older commit and run `./install`.
- It writes to `~/.local/bin/ideas` and `~/.local/share/ideas-wiki`, and adds one PATH line to `~/.zshrc` only if it is needed.

## Where the tool came from

It is what this wiki needed from `tk` in ds-installer: the site builder (Zensical), the plain look, a menu that follows the folders, and the install habits above. The rest of `tk` stayed there. `kp` looks after projects; this only shows ideas.
