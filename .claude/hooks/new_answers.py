"""Hook that runs when the author sends the agent a message: pass on what the page holds for it.

The author answers items on the attention page (tools/attention_app.py, decisions
0029 and 0036), which saves everything in author/attention.json. This hook prints
two things for the Builder, the main Claude Code session:

- every answer the Builder has not yet marked as handled;
- every idea the author has given the go-ahead (stage "build") that the Builder
  has not yet picked up.

For this kind of hook, Claude Code adds what is printed to the agent's context,
next to the author's message. It prints nothing when there is no file or nothing new.
"""

import json
import os
import sys
from pathlib import Path

sys.stdin.read()  # Claude Code sends the message as JSON; this hook does not need it.

# The attention page sets FM_ROLE when it starts the Architect, the Marquee or the
# Pedagogue (tools/roles.py, decision 0036). Those runs must not receive the
# author's answers, which are meant for the Builder.
if os.environ.get("FM_ROLE"):
    sys.exit(0)

project = Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
attention = project / "author" / "attention.json"
if not attention.exists():
    sys.exit(0)

data = json.loads(attention.read_text(encoding="utf-8"))
items = data.get("items", [])
titles = {item["id"]: item["title"] for item in items}
new = {
    item_id: answer
    for item_id, answer in data.get("answers", {}).items()
    if not answer.get("handled")
}
to_build = [
    item
    for item in items
    if item.get("kind") == "idea" and item.get("stage") == "build" and not item.get("picked_up")
]

lines = []
if new:
    lines.append(
        f"The author answered {len(new)} item(s) on the attention page (author/attention.json). "
        'Act on each. Then set the answer\'s "handled" to true, add a short "reply" saying what '
        'you did, and set the item\'s "done" to true if nothing more is needed:'
    )
    for item_id, answer in new.items():
        # Decisions and open questions are not among the items: their id, such as
        # decision-0028 or question-12, names the record or the question.
        title = titles.get(item_id, item_id)
        if item_id.startswith("question-"):
            number = item_id.removeprefix("question-")
            title = (
                f"open question {number} in knowledge/open-questions.md; an answer that "
                "settles it needs a decision record, and the question leaves the file"
            )
        choice = answer.get("choice") or "no option picked"
        comment = answer.get("text") or "none"
        lines.append(f"- {item_id} ({title}): {choice}. Comment: {comment}")
if to_build:
    lines.append(
        f"The author gave the go-ahead to build {len(to_build)} idea(s) on the attention page "
        "(decision 0036). Each idea's text, the Architect's plan and the Marquee's review are in "
        "its \"thread\" in author/attention.json. The plan's decision points and the review's "
        'objections are under "points"; the author\'s picks and replies are under "responses" on '
        'the author\'s next move ("default" marks a recommendation the author let stand), and '
        'they are what to build (decision 0038). Set "picked_up" to true when you start. When '
        'you finish, add {"role": "builder", "at": <time>, "text": <what you did>} to the '
        'thread, and set "stage" to "done" and "done" to true:'
    )
    lines.extend(f"- {item['id']}: {item['title']}" for item in to_build)
if not lines:
    sys.exit(0)

# Written as UTF-8 bytes, because the Windows console encoding cannot show every character.
sys.stdout.buffer.write(("\n".join(lines) + "\n").encode("utf-8"))
