---
kind: source
url: https://www.codecentric.de/en/knowledge-hub/blog/graph-based-software-analysis-for-source-code-archaeology
raised: 2026-12-22
led-to: [a-decision-names-what-it-changes]
used-in: []
---

# Graph-based software analysis (codecentric)

**What it is:** part 4 of a series on understanding old code, by Benjamin Mies. It loads a codebase into a graph database, so you can ask which parts depend on which.

**Why it came up:** during the tests of ways to notice a changed decision, Clark asked whether a graph database had been considered. What prompted it is not recorded.

**What was taken from it:** a clear view of the real problem. A graph is good at following links, but the hard part is noticing a link that nobody wrote down. That job stayed with the model.

**What was left out:** the graph database. Once links are written in the files, plain code can follow them.

**Idea it led to:** [A decision names what it changes](../ideas/a-decision-names-what-it-changes.md)
