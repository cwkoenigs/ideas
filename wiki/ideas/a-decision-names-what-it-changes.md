---
kind: practice
status: reviewed
sources: [graph-analysis-article, adr-tools, adr-decision-log]
used-in: [kp, ds-skills]
---

# A decision names what it changes

## What I believe

When a new decision changes an old one, the new one should say so. With that link written down, following the history is simple work for code.

> I just have to imagine would use some very specific words or lineage that helps keep this straight

## Where it came from

- **[Graph article](../sources/graph-analysis-article.md), 2026-12-22.** Clark asked:

> Did you ever consider just making a graph db !

  The answer was that a graph can follow a link but cannot find one nobody wrote. Example: "an invoice is due 30 days after it is sent", then later "they now have 45 days to settle a bill". Neither file mentions the other.
- **[ADR tools](../sources/adr-tools.md), the same day.** Existing tools could store or check a link, but none noticed a missing one.
- **[Decision log](../sources/adr-decision-log.md), 2026-12-23.** It recommends linking the old and new records in both directions.

Clark raised lineage in the words above on the evening of 2026-12-23.

## Where I used it

- **[kp](../projects/kp.md):** a decision can carry `changes: [6]`. The model still checks every new decision without seeing that line, and `docs/now.md` says where the two differ. This is ADR 015, which is still marked **proposed**.
- **[ds-skills](../projects/ds-skills.md):** the `kp-changes` skill tells an agent to fill in `changes`.

## What changed my mind

No change of mind is recorded, but tests set the limits of the idea. Clark asked about other ways to find the links:

> Why not index ADRs? Or have a rag ?

> What about embedding

On 165 known changes, with a shortlist of 30 decisions, matching words missed 33 and the best embedding model missed 2. With a shortlist of 50, embeddings missed none. kp still has the model read every standing decision, because a shortlist saves money only in large projects.

**Question for Clark:** what made you think of a graph database?
