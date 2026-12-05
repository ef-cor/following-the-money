"""Hook that runs when the author sends the agent a message: pass on new answers.

The author answers items on the attention page (tools/attention_app.py, decision
0029), which saves each answer in author/attention.json. This hook prints every
answer the agent has not yet marked as handled. For this kind of hook, Claude
Code adds what is printed to the agent's context, next to the author's message.
It prints nothing when there is no file or nothing new.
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
titles = {item["id"]: item["title"] for item in data.get("items", [])}
new = {
    item_id: answer
    for item_id, answer in data.get("answers", {}).items()
    if not answer.get("handled")
}
if not new:
    sys.exit(0)

header = (
    f"The author answered {len(new)} item(s) on the attention page (author/attention.json). "
    'Act on each. Then set the answer\'s "handled" to true, add a short "reply" saying what '
    'you did, and set the item\'s "done" to true if nothing more is needed:'
)
lines = [header]
for item_id, answer in new.items():
    # Decisions are not among the items; their id, such as decision-0028, names the record.
    title = titles.get(item_id, item_id)
    choice = answer.get("choice") or "no option picked"
    comment = answer.get("text") or "none"
    lines.append(f"- {item_id} ({title}): {choice}. Comment: {comment}")

# Written as UTF-8 bytes, because the Windows console encoding cannot show every character.
sys.stdout.buffer.write(("\n".join(lines) + "\n").encode("utf-8"))
