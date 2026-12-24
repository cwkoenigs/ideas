---
kind: project
repo: https://github.com/cwkoenigs/ds-skills
ideas: [decision-size-sets-its-form, a-decision-names-what-it-changes, point-dont-copy]
folder: "~/dev/ds-skills"
readme: "f6b597563684"
---

# ds-skills

**What it is:** the one home for the skills that projects made by [kp](kp.md) point to.

## Overview

The skills make a project, keep its decisions true, and find choices nobody wrote down, recording them as decisions that are checked after a yes. Nobody installs this folder, because `kp` fetches it, links the skills and keeps them up to date. To add or change a skill, use a folder in `skills/` with a `SKILL.md`, and run `python3 tests/test_skills.py` before committing. Anyone who can push to `main` changes what everybody's agents do, so changes need another reader first and its history must not be rewritten.

*Written by Claude from the README on 2026-12-24.*

## Which idea it uses

- [Point to it, don't copy it](../ideas/point-dont-copy.md): why it exists as its own repo.
- [The size of a decision sets its form](../ideas/decision-size-sets-its-form.md): it holds the two decision forms.
- [A decision names what it changes](../ideas/a-decision-names-what-it-changes.md): its `kp-changes` skill has an agent fill in `changes`.
