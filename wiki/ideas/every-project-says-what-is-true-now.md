---
kind: philosophy
status: reviewed
sources: [adr-decision-log]
used-in: [kp, miki]
---

# Every project says what is true now

## What I believe

"Every project says what is true now, in its own files. The model notices; the code keeps the record." Claude wrote that sentence and Clark confirmed it on 2026-12-23.

A project should be kept in order from the start, so that any person or AI can read what holds today without working through every old decision.

## Where it came from

It came from Clark's own thinking on 2026-12-22, before any of the sources on decision logs:

> the most important thing is if we can curate a project with in it self

> the point is initially for a project to maintain a history of its adrs correctly.

> It's about curating a repo not being a q and a

The [decision log page](../sources/adr-decision-log.md) came a day later. It did not start the idea, but it added the other half: a separate page for the history.

## Where I used it

- **[kp](../projects/kp.md):** `kp curate` writes `docs/now.md`, which has only what holds today. This is kp's first decision (ADR 001).
- **[miki](../projects/miki.md):** ADR 001, "One home for each fact", is a close relative. A fact is written once, in the project's own `docs/`, and everything after that is a copy or a checked judgment.

## What changed my mind

The recorded change is one of focus. The early work went into finding contradictions in projects that were already messy. Clark turned it toward preventing them:

> No, curating the adrs is that's the point

> our hope is that something my never gets to that point.

**Question for Clark:** was there a project where stale decisions caused real trouble and started this?
