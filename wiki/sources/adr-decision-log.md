---
kind: source
url: https://www.adr.zone/architecture-decision-log
raised: 2026-12-23
led-to: [every-project-says-what-is-true-now, a-decision-names-what-it-changes]
used-in: [kp]
---

# Architecture decision log (adr.zone)

**What it is:** a guide to keeping an index of every architecture decision in a project, with status, dates and links between a decision and the one that replaced it.

**Why it came up:** Clark shared it while looking at the decisions kp puts in a new project, and asked for thoughts. No further reason is recorded.

**What was taken from it**
- A history page that lists every decision and what became of it. In kp this is `docs/history.md` (ADR 014).
- A date on each decision.

**What was left out**
- The index table kept by hand. kp writes its pages itself.
- Editing the old record to say "superseded". kp works out what changed.
- Approvers and affected teams, because kp has one user for now.

**Ideas it touched:** [Every project says what is true now](../ideas/every-project-says-what-is-true-now.md), [A decision names what it changes](../ideas/a-decision-names-what-it-changes.md)
