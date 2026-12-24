# Ideas wiki (first draft)

What Clark believes, where each idea came from, and which project used it. Start from an idea, a source or a project: each page links to the others.

Claude drafted these pages on 2026-12-24 from project conversations, the decisions in `kp` and `miki`, and the sources themselves. **Lines in quote blocks are Clark's own words, typos included.** Everything else is Claude's wording and waits for Clark's correction.

## Ideas

| Idea | In one line | Sources | Used in |
|---|---|---|---|
| [Every project says what is true now](ideas/every-project-says-what-is-true-now.md) | Curate the project itself, so nobody has to work out what still holds. | [decision log](sources/adr-decision-log.md) | [kp](projects/kp.md), [miki](projects/miki.md) |
| [The size of a decision sets its form](ideas/decision-size-sets-its-form.md) | Big decisions get full reasoning. Small ones are data. | [ADR templates](sources/adr-templates.md) | [kp](projects/kp.md), [ds-skills](projects/ds-skills.md) |
| [A decision names what it changes](ideas/a-decision-names-what-it-changes.md) | A written link makes the history easy to follow. | [graph article](sources/graph-analysis-article.md), [ADR tools](sources/adr-tools.md) | [kp](projects/kp.md), [ds-skills](projects/ds-skills.md) |
| [The code is the pattern, the model is one step](ideas/code-is-the-pattern.md) | Code runs the process and calls a model only for judgment. | [agentic architectures](sources/agentic-architectures.md) | [derp](projects/derp.md), [miki](projects/miki.md), [kp](projects/kp.md) |
| [Point to it, don't copy it](ideas/point-dont-copy.md) | Copied instructions drift, so projects carry pointers. | none of the five | [kp](projects/kp.md), [ds-skills](projects/ds-skills.md), [miki](projects/miki.md) |

## Sources

These are the links Clark brought to the ADR work, grouped into five.

| Source | What happened to it |
|---|---|
| [ADR tools](sources/adr-tools.md) | Not adopted: none noticed an undeclared change. |
| [Graph-based software analysis](sources/graph-analysis-article.md) | No graph database. It put the focus on missing links. |
| [All agentic architectures](sources/agentic-architectures.md) | Library not used. One idea borrowed. |
| [Architecture decision log](sources/adr-decision-log.md) | Led to kp's history page. |
| [ADR templates](sources/adr-templates.md) | Led to kp's two kinds of decision. |

## Projects

- [kp](projects/kp.md)
- [ds-skills](projects/ds-skills.md)
- [miki](projects/miki.md)
- [derp](projects/derp.md)

## Questions for Clark

The records don't answer these, so the pages leave them open.

1. **True now:** was there a project where stale decisions caused real trouble and started this?
2. **Decision size:** why do you write the big ones at length: for yourself, for agents, or for the team?
3. **Naming changes:** what made you think of a graph database?
4. **Code is the pattern:** which lost process bothered you most and led to derp?
5. **Point, don't copy:** where did you first run into skill drift?
