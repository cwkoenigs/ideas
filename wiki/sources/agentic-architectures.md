---
kind: source
url: https://github.com/FareedKhan-dev/all-agentic-architectures
raised: 2026-12-23
led-to: [code-is-the-pattern]
used-in: [kp]
---

# All agentic architectures (Fareed Khan)

**What it is:** a Python library and course with 36 patterns for building AI agents, built on LangGraph.

**Why it came up:** Clark wondered whether to make use of it for the ADR work. No specific pattern is recorded.

**What was taken from it:** one idea. The model answers small, fixed questions and code makes the final decision. Claude proposed it for one fault: a decision that was only *proposed* already cancelled an older one. In kp, code now reads the status, and only accepted decisions are checked.

**What was left out:** the library. Claude first said it did not fit how `tk`, an earlier tool, called models. Clark pushed back:

> how we call models is super easy?

That reason was withdrawn. The one that stood was that the library added LangChain and LangGraph without a clear gain.

**Idea it supports:** [The code is the pattern, the model is one step](../ideas/code-is-the-pattern.md)
