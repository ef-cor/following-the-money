# 0005: The author explains each module back before it is kept

- Date: 2026-12-05
- Status: rejected
- Decided by: proposed by Claude Code; rejected by the author on 2026-12-05

## Outcome

Rejected. The author's reason was not recorded. The assessment rule is unchanged: the author must still be able to explain every line handed in, without a formal step in the process that checks it. The risk named in decision 0002 therefore stays open.

## Context

The assessment states that the author must understand every line handed in and that code they cannot explain counts as not theirs. When a coding agent writes most of the code, it is easy to accept code that works without understanding it.

## Decision

When the agent finishes a module, it writes a short walkthrough of what each function does and why it exists. The author reads the code against the walkthrough and keeps the module only once they can explain it without the walkthrough. Anything they cannot explain is simplified or removed.

## Alternatives and why they were dropped

- **Review everything once at the end.** Dropped because the amount of unread code grows faster than it can be reviewed, and misunderstandings found late are expensive to fix.
- **Have the author write all code by hand.** Dropped because it defeats the purpose of the project (decision 0002).

## Consequences

- Progress is slower per module.
- The codebase stays small and plain, since anything hard to explain gets cut.
