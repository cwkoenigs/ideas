---
kind: project
command: kp
repo: https://github.com/cwkoenigs/kp
ideas: [every-project-says-what-is-true-now, decision-size-sets-its-form, a-decision-names-what-it-changes, code-is-the-pattern, point-dont-copy]
sources: [adr-decision-log, adr-templates, agentic-architectures]
folder: "~/dev/kp"
readme: "5b8e90e4f5ae"
---

# kp

**What it is:** one command-line tool that creates a project, fills it from a template, and curates its decisions so it stays true.

**Why it exists:** Clark wanted one system instead of many attempts, limited to three jobs:

> think just project creation, generation, and curation

## Overview

`kp create` sets up a project, and `kp curate` asks a model to mark changed decisions and update `docs/now.md`. To start, set up Git, Python 3.9 or later, `uv`, `gh`, a signed-in model program and your Git name, then clone the private repository and run its `install` script. It is tested on macOS 27 on Apple silicon; older macOS, Intel Macs and Linux are untested, and Windows is untested and unsupported.

*Written by Claude from the README on 2026-12-24.*

## Which idea shaped which decision

| Idea | Decisions in kp |
|---|---|
| [Every project says what is true now](../ideas/every-project-says-what-is-true-now.md) | 001 the belief, 014 a separate history page |
| [The size of a decision sets its form](../ideas/decision-size-sets-its-form.md) | 012 two kinds of decisions, 016 small choices are data |
| [A decision names what it changes](../ideas/a-decision-names-what-it-changes.md) | 015 `changes: [n]`, still proposed |
| [The code is the pattern](../ideas/code-is-the-pattern.md) | 001 the belief, 007 nothing sent without a yes |
| [Point to it, don't copy it](../ideas/point-dont-copy.md) | 004 one copy of the program, 009 pointers and no skill, 010 kp updates the skills |

The matching of ideas to decisions is Claude's reading. kp's decisions do not name these ideas themselves.

## Which source led to what

| Source | In kp |
|---|---|
| [Architecture decision log](../sources/adr-decision-log.md) | the history page, and a date on each decision |
| [ADR templates](../sources/adr-templates.md) | "Options considered", and the talk that led to two kinds |
| [All agentic architectures](../sources/agentic-architectures.md) | code, not the model, decides whether a decision counts |

**State on 2026-12-24:** read from the branch `two-kinds`, which is not merged yet. Decisions 012 to 016 are only there.
