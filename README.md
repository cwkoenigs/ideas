# Ideas

What Clark believes, where each idea came from, and which project used it. The pages are the Markdown files in [wiki/](wiki/README.md). The small tool beside them shows and checks them.

## Use it

```sh
./install       # once; needs git and uv
ideas open      # read it in the browser, and ask Claude there to change it
ideas check     # broken links, bad headers, quotes that changed since the last commit
```

`ideas` alone lists what is here. No command calls a model by itself. Only a message you send in the panel does.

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
