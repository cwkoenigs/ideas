---
kind: philosophy
status: reviewed
sources: [agentic-architectures]
used-in: [derp, miki, kp]
---

# The code is the pattern, the model is one step

## What I believe

A process worth repeating should become something that runs. Code decides the order and checks the result. A model is called only where judgment is needed.

> the code part is the very repeatable pattern, or sometimes it is kicking off a skill, but usually it is a more deterministic structure paired with an LLM.

It should not depend on the session that made it:

> When I say something is derp, though, I expect to be able to do the exact same way from a different session, or if it's scheduled, it's always going to work, or if it's a pattern, that pattern is durable.

## Where it came from

It came from losing good work between sessions:

> AI would do this amazing process and it would be gone the next session. And I kept asking it to create a pattern. Finally, I said, I need durable, efficient, reusable patterns.

The [agentic architectures](../sources/agentic-architectures.md) repo came a day later, on 2026-12-23, and agrees with it: the model answers small questions and Python makes the decision. It supports the idea and is not its origin.

## Where I used it

- **[derp](../projects/derp.md):** the idea as a skill. `miki-from-scratch` and `ship-miki` were the first patterns built with it.
- **[miki](../projects/miki.md):** ADR 004, "Plain code first, a model last".
- **[kp](../projects/kp.md):** ADR 001, "The model notices; the code keeps the record". Under ADR 007, nothing is sent to a model without a yes.

## What changed my mind

An earlier session built a large DERP tool from Clark's request. Clark had not looked at it, and was ready to change it:

> one session kind of just went nuts and really hard-coded that and created derp.

> we can definitely update it or change it if it doesn't fit that initial philosophy.

It was then rewritten as a one-page skill.

**Question for Clark:** which lost process bothered you most and led to derp?
