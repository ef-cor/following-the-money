// Helpers shared by the attention page and the Pedagogue's page (tools/attention_app.py
// serves this file at /common.js). Plain functions, no library.

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function toast(message) {
  const node = document.getElementById("toast");
  node.textContent = message;
  node.classList.add("show");
  setTimeout(() => node.classList.remove("show"), 3000);
}

// POST a JSON body and return [result, null] on success or [null, error message].
async function post(path, body) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const result = await response.json();
  return response.ok ? [result, null] : [null, result.error];
}

// True while the author is typing, when re-drawing the page would take away the cursor.
function typing() {
  const active = document.activeElement;
  return Boolean(active && ["TEXTAREA", "INPUT"].includes(active.tagName));
}

function escapeHtml(text) {
  return text.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

// Code, bold and links inside one line. Links show only their text: the files
// they point to cannot be opened from the browser.
function inline(text) {
  return escapeHtml(text)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1");
}

function markdownBlock(text) {
  const block = element("div", "body");
  block.innerHTML = markdown(text);
  return block;
}

// Just enough Markdown for the records, items and the roles' answers: headings,
// paragraphs, bullet and numbered lists (indented ones too), fenced code, and
// tables shown as plain text. Everything is escaped before it is shown.
function markdown(text) {
  const out = [];
  let paragraph = [];
  let inList = false;
  let fence = null;  // the lines of a fenced code block being read, or null
  const flush = () => {
    if (paragraph.length) out.push("<p>" + inline(paragraph.join(" ")) + "</p>");
    paragraph = [];
  };
  const closeList = () => { if (inList) out.push("</ul>"); inList = false; };

  for (const line of text.split("\n")) {
    if (line.trimStart().startsWith("```")) {
      if (fence === null) { flush(); closeList(); fence = []; }
      else { out.push("<pre>" + escapeHtml(fence.join("\n")) + "</pre>"); fence = null; }
      continue;
    }
    if (fence !== null) { fence.push(line); continue; }
    const heading = line.match(/^#{1,4} (.*)$/);
    const bullet = line.match(/^(\s*)[-*] (.*)$/);
    const numbered = line.match(/^(\s*)(\d+\.) (.*)$/);
    if (!line.trim()) { flush(); closeList(); continue; }
    if (heading) { flush(); closeList(); out.push("<h4>" + inline(heading[1]) + "</h4>"); continue; }
    if (bullet || numbered) {
      flush();
      if (!inList) { out.push("<ul>"); inList = true; }
      const indent = (bullet || numbered)[1].length * 8;
      out.push(bullet
        ? `<li style="margin-left:${indent}px">${inline(bullet[2])}</li>`
        : `<li class="numbered" style="margin-left:${indent}px">${numbered[2]} ${inline(numbered[3])}</li>`);
      continue;
    }
    if (line.trimStart().startsWith("|")) {
      flush(); closeList();
      const last = out[out.length - 1];
      if (last && last.startsWith("<pre>")) {
        out[out.length - 1] = last.replace(/<\/pre>$/, "\n" + escapeHtml(line) + "</pre>");
      } else {
        out.push("<pre>" + escapeHtml(line) + "</pre>");
      }
      continue;
    }
    if (inList && /^\s+\S/.test(line)) {
      // An indented line that continues the list item above it.
      out[out.length - 1] = out[out.length - 1].replace(/<\/li>$/, " " + inline(line.trim()) + "</li>");
      continue;
    }
    closeList();
    paragraph.push(line.trim());
  }
  if (fence !== null) out.push("<pre>" + escapeHtml(fence.join("\n")) + "</pre>");
  flush();
  closeList();
  return out.join("");
}
