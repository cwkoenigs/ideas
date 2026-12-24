---
kind: project
ideas: []
folder: "~/ds-installer"
repo: https://github.com/cwkoenigs/ds-installer
readme: "42bb1a9436ff"
---

# ds-installer

ds-installer holds the source and Mac installer for `ck`, which handles projects, and `tk`, which handles team knowledge.

## Overview

It lets you create data science projects with `ck` and keep a separate team wiki with `tk`, including checking project documents for disagreements. To install, with Git and uv available, run `uv run --no-config --no-project --python 3.12 https://raw.githubusercontent.com/cwkoenigs/ds-installer/main/update.py setup`, then open a new Terminal tab and type `ck`. The README says the earlier workflow of model-drafted wiki pages is being replaced but still works on request.

*Written by Claude from the README on 2026-12-24.*
