---
kind: project
command: miki
repo: https://github.com/cwkoenigs/miki
ideas: [every-project-says-what-is-true-now, code-is-the-pattern, point-dont-copy]
folder: "~/dev/miki-kit"
readme: "1616fb9d6e3c"
---

# miki

**What it is:** Clark's earlier wiki tool, where a model builds the wiki from source files.

## Overview

miki copies each connected project's committed docs into a wiki, has an agent curate what changed, and checks the resulting pages. To start, you need git, Python 3 and a signed-in Claude Code or Cortex Code; clone miki, then run `miki init` and `miki install`. Connect a project with `miki add` or create one with `miki new`, then run `miki ingest`. Cortex Code support is tested only with a stand-in, and its first full run needs a team account.

*Written by Claude from the README on 2026-12-24.*

## Which idea it uses

- [Every project says what is true now](../ideas/every-project-says-what-is-true-now.md) and [Point to it, don't copy it](../ideas/point-dont-copy.md): ADR 001, "One home for each fact".
- [The code is the pattern](../ideas/code-is-the-pattern.md): ADR 004, "Plain code first, a model last".
