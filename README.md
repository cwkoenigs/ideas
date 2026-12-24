# Ideas

What Clark believes, where each idea came from, and which project used it. The pages are the Markdown files in [wiki/](wiki/README.md). The small tool beside them shows and checks them.

## Use it

```sh
./install       # once; needs git and uv
ideas open      # read it in the browser; pages refresh as they are edited
ideas check     # broken links, bad headers, quotes that changed since the last commit
```

`ideas` alone lists what is here. None of these commands writes a page or calls a model.

To add or change a page, ask Claude in this folder. [AGENTS.md](AGENTS.md) tells it how.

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
