# Open questions

Nothing here is decided. When a question is settled, write a decision record and delete it from this file. Numbers are never reused, because other files refer to them, so gaps in the numbering are expected.

2. **How each asset class is measured.** The six classes are fixed (decision [0007](decisions/0007-six-asset-classes.md)). For each one: index level, total market value, or a fund that tracks it? Which free series, and how far back does it go?
3. **Liquidity measure.** Central bank balance sheets, broad money supply (M2), or both? Which countries?
4. **Source-of-growth method.** How to separate "money printing" from "more people investing". Proposal: express each asset class's value as a ratio to the money supply; growth with a constant ratio is attributed to money creation, a change in the ratio is the remainder. Needs checking against what flow data is freely available.
6. **Rest of the stack.** The language and tools are decided (decision [0010](decisions/0010-python-with-uv-ruff-and-pytest.md)). Still open: where data is stored, which LLM writes the briefing, where the briefing is published.
7. **Cloud job.** Whether the data refresh and briefing run on a schedule in the cloud, and where.
9. **Evidence for the "why" in the briefing.** The briefing must explain why something happened (decision [0008](decisions/0008-briefing-writer-is-the-central-product.md)), and the numbers alone do not say why. What does the system give the model as evidence for causes? One option: a dated collection of central bank announcements and policy decisions that the system searches for the period in question and passes to the model, a retrieval pipeline of the kind covered in the lecture.
10. **Briefing cadence and scope.** Does the briefing cover each refresh (weekly or monthly), the whole period since 2008, or both?
11. **Testing the briefing.** How to check that every number in a briefing matches the computed data and that every stated cause is backed by supplied evidence.
12. **The prediction model (decision [0026](decisions/0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md)).** What exactly does it predict: for example, which asset class gains relative to the others over the next month, or the share of new money going into each? From which inputs: the level of liquidity, its change, how it is distributed across central banks or countries, interest rates? Over what horizon? How is it tested: on data it was not fitted to, and against which simple baseline?
