---
kind: practice
status: reviewed
sources: [adr-templates]
used-in: [kp, ds-skills]
---

# The size of a decision sets its form

## What I believe

A decision that shapes the project deserves its full reasoning. A small one, such as which table library to use, needs a line or two and may not need sentences at all.

The test kp uses, in Claude's words: would undoing this mean rethinking the project?

## Where it came from

Clark shared the [ADR templates page](../sources/adr-templates.md) on 2026-12-23. Claude suggested one format for everything. Clark disagreed:

> So most of mine are pretty verbose

> we keep several adr styles and use pointers for each one for a certain of large decision almost a philosophical choice or real architecture and another for things like pandas

Later that evening Clark took it further, about the small ones:

> Hell does that decision even need to be English ?

## Where I used it

- **[kp](../projects/kp.md):** ADR 012 sets two kinds, `architecture` and `choice`. ADR 016 lets a choice be data, such as `tables: pandas`, plus one line of why. Code can then spot a clash between two values without a model.
- **[ds-skills](../projects/ds-skills.md):** holds the two forms, `architecture.md` and `choice.md`, in the `kp-changes` skill (on a branch, not merged yet).

## What changed my mind

Clark's first thought was "several" styles. It became two, on Claude's argument that more would mean spending time on which one fits. Nothing else is recorded.

**Question for Clark:** why do you write the big ones at length: for yourself, for agents, or for the team?
