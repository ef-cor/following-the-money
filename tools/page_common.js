// Helpers shared by the role pages and the Pedagogue's page (tools/attention_app.py
// serves this file at /common.js). Plain functions, no library.

// The tabs across the top of every page, one per role (decision 0038): [key, name, path].
const ROLE_TABS = [
  ["author", "You", "/"],
  ["architect", "Architect", "/architect"],
  ["marquee", "Marquee", "/marquee"],
  ["builder", "Builder", "/builder"],
  ["pedagogue", "Pedagogue", "/learn"],
];

// Draw the tab bar into the element with id "topbar". `pages` gives, per role,
// how many items need the author there (a badge) and how many runs are going
// (a pulsing dot); it may be missing while the counts are not known.
function drawTopbar(active, pages) {
  const bar = document.getElementById("topbar");
  const inner = element("div", "topbar-inner");
  const brand = element("a", "brand", "Following the money");
  brand.href = "/";
  const tabs = element("nav", "tabs");
  for (const [key, name, path] of ROLE_TABS) {
    const tab = element("a", "tab" + (key === active ? " active" : ""));
    tab.href = path;
    tab.style.setProperty("--role", `var(--${key})`);
    tab.append(element("span", "role-dot"), name);
    const count = (pages || {})[key] || {};
    if (count.working) {
      const pulse = element("span", "pulse");
      pulse.title = "working now";
      tab.append(pulse);
    }
    if (count.needs_you) {
      const badge = element("span", "badge", String(count.needs_you));
      badge.title = count.needs_you + " need you";
      tab.append(badge);
    }
    tabs.append(tab);
  }
  inner.append(brand, tabs);
  bar.replaceChildren(inner);
}

// Fetch the counts for the tab bar from the attention list and draw it. For a
// page that does not load the attention list itself (the Pedagogue's).
// `extra` adds counts the page knows, such as its own role's.
async function refreshTopbar(active, extra) {
  let pages = {};
  try {
    const response = await fetch("/api/items", { cache: "no-store" });
    pages = (await response.json()).pages || {};
  } catch (error) {
    // Without counts the tabs still work; nothing else to do.
  }
  drawTopbar(active, Object.assign({}, pages, extra || {}));
}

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

// Code, bold, italics and links inside one line. Links show only their text: the
// files they point to cannot be opened from the browser. Italics need a letter
// right after the opening star, so "a * b" stays as it is.
function inline(text) {
  return escapeHtml(text)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*\s][^*]*?)\*/g, "<em>$1</em>")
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
