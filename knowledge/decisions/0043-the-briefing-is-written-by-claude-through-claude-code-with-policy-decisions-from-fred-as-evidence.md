---
status: accepted
date: 2026-12-06
proposer: Claude Code
topic: project
---
# 0043: The briefing is written by Claude Opus 5.5 through Claude Code, with policy decisions read from FRED as its evidence

- Decided by: the author, in the chat on 2026-12-06, picking both of Claude Code's recommended options. The options and the reasons below are Claude Code's. This settles open question 6.

## Context

The briefing writer is the product ([0008](0008-briefing-writer-is-the-central-product.md)). It reports the model's predictions ([0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)), and it may state only the causes that dated central bank decisions support ([0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md)). Two things were still open when it was about to be built:

- which LLM writes it (open question 6);
- how much of the evidence collection of [0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md) to build, which that record left to "if time allows", with the submission days away.

No Anthropic API key is set on the author's computer. Claude Code is installed and logged in, and the attention page already runs it without a chat window ([0037](0037-the-page-runs-the-roles-as-headless-claude-code.md)).

## Decision

- **The LLM:** Claude Opus 5.5 (`claude-opus-5-5`), called by running the installed Claude Code program in print mode (`claude --print`). Each call has the project's versioned system prompt in place of Claude Code's own, no tools, no settings, no MCP servers and no saved session, and it runs from an empty temporary folder, so no `CLAUDE.md` and no memory reach it. The briefing is run by hand on the author's computer ([minor-decisions.md](minor-decisions.md), 2026-12-06), where Claude Code is.
- **The evidence:** dated policy-rate decisions, read from official series on FRED: the Federal Reserve's target (`DFEDTAR` until 2008-12-15, then the upper limit of its target range, `DFEDTARU`), and the ECB's deposit facility rate (`ECBDFR`) and main refinancing rate (`ECBMRRFR`, on FRED only from 2008-10-15). Every change in a series is one dated event; a change undone within a week is marked, because the pair leaves the rate where it was. The main refinancing rate was added after the analysis reviewer found that the deposit rate alone misses the ECB's 2013 cuts. The three central banks' balance sheets, already downloaded for the model ([0034](0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md)), are given as figures by month and by calendar year. Retrieval picks the events in the period a briefing covers: the latest months for the latest refresh, and everything since 2008 for the whole period.
- **Left out:** the Bank of Japan's rate decisions. FRED's Japanese short rate is a monthly average of a market rate, not a dated decision. The briefing is told that the evidence has no Bank of Japan rate decisions.

## Alternatives and why they were dropped

The reasons are Claude Code's; the author chose between the options.

- **The Claude API through Anthropic's Python package.** Closer to how a product would call an LLM, but it needs an API key with billing and adds a dependency to register. The CLI call can be swapped for it later, because the briefing writer takes the writing function as a parameter.
- **A local open model through Ollama, on the RTX 3080 Ti.** Free and offline, but another install, and its writing is noticeably weaker than Claude's.
- **A hand-made list of about 40 announcements (QE1 to QE3, the taper, the pandemic, the hikes from 2022), each with its date and official link.** Closer to the wording of [0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md), but every entry would have to be written and checked by hand, and announcements chosen by hand bring the chooser's view of what mattered.
- **No evidence yet.** The quickest, but every cause would then be a gap, and the briefing could explain nothing.

## Consequences

- The evidence gives decisions, not the wording of statements. A briefing can say that the Fed raised its rate on a date, but not why the Fed said it did. Nor does the timing show that a decision caused a later move, so the briefing may say a move came after a decision, never that the decision caused it (prompt version 2, [minor-decisions.md](minor-decisions.md), 2026-12-07). Purchases announced without a rate change, such as quantitative easing, appear only as balance-sheet figures by month, not as dated events.
- The FRED rate series are dated by the day a change takes effect, which can be a day or more after the decision was announced. The prompt says so.
- Claude Code adds a short block of its own to every call (date, operating system, working folder and the account's email address), even with the system prompt replaced. It stays between the author's computer and Anthropic. Seen in a test run on 2026-12-06.
- The briefing needs Claude Code installed and logged in, so it cannot run in continuous integration. The tests use a stand-in for the writer.
- Each call costs the account a few cents; Claude Code reports the cost, and it is saved with each briefing.
- [0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md) now points here for what its evidence is.
