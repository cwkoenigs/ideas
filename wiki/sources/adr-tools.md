---
kind: source
urls:
  - https://pypi.org/project/adr/
  - https://github.com/AlTosterino/ADR-py
  - https://github.com/npryce/adr-tools
  - https://joshrotenberg.com/adrs/
  - https://adr.github.io/adr-tooling/
raised: 2026-12-22
led-to: [a-decision-names-what-it-changes]
used-in: []
---

# ADR tools

**What it is:** the existing tools for writing and managing decisions. Clark shared the links above, then a list of four AI-focused ones without links: adr-kit, adr-skill, Test Double's ADR skill and adr-agent.

**Why it came up:** Clark asked about them one after another while miki's decision checks were being worked on: which is newer, which is more popular, what about these. No further reason is recorded.

**What was found:** they create, number, link and display decisions. In the versions read on 2026-12-22, none had a check that notices when a new decision quietly changes an old one. Claude had recommended `adrs` before seeing that gap, and Clark's reply settled it:

> This is the only contradiction that matters

**What was taken from it**
- Claude noted two ideas in adr-kit as worth taking: an "Amended by" mark for a partly changed decision, and links that agree in both directions.
- kp now marks old decisions "Changed in part by". No record says that this came from adr-kit.

**What was left out:** the tools themselves. No record shows any being installed.

**Idea it touched:** [A decision names what it changes](../ideas/a-decision-names-what-it-changes.md)
