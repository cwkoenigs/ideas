---
kind: practice
status: reviewed
sources: []
used-in: [kp, ds-skills, miki]
---

# Point to it, don't copy it

## What I believe

Instructions copied into many projects go out of date in each one. Keep one copy, and let every project point to it.

What belongs to the project itself, such as its code and its decisions, stays in the project.

## Where it came from

It came out of building kp on 2026-12-23. None of the five sources led to it. "What changed my mind" has the steps.

## Where I used it

- **[kp](../projects/kp.md):** ADR 009, a project has pointers for agents and no skill. ADR 010, kp fetches the skills and keeps them current. ADR 004, projects do not get a copy of the program.
- **[ds-skills](../projects/ds-skills.md):** the one home for the skills.
- **[miki](../projects/miki.md):** ADR 001 says it about facts: one home for each, because copies had drifted apart.

## What changed my mind

Clark started from the opposite idea, a skill inside every generated project:

> I was thinking embedding a skill in our generate that when Invoked knows to look and use curate

Then saw the problem:

> Well the problem is… skill drift

And moved to pointers, with a separate home for the skills:

> So then the generates should be setup with a series of pointers ?

> But kp is a larger framework, so I’d rather have a specific repo for skills

**Question for Clark:** where did you first run into skill drift?
