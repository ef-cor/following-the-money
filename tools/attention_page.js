// The role pages (decision 0038). The server sends the same page for /, /architect,
// /marquee and /builder; this script draws the one its path names. The Pedagogue's
// page is separate (learn_page.html). Helpers both use are in /common.js.

const VIEWS = { "/": "author", "/architect": "architect", "/marquee": "marquee", "/builder": "builder" };
const VIEW = VIEWS[location.pathname] || "author";
const PATHS = { author: "/", architect: "/architect", marquee: "/marquee", builder: "/builder" };

// Each page's header: [name, tagline, what the role does].
const HEADS = {
  author: ["You", "the author", "You decide what is built. Every idea starts with you, and every move is " +
    "yours: to the Architect for a plan, to the Marquee for critique, or ahead to be built."],
  architect: ["Architect", "plans what it is built with", "Turns your idea into a plan: data, models and " +
    "tools, each chosen against alternatives. The choices that are yours come as options to pick."],
  marquee: ["Marquee", "looks for the faults", "Reviews a plan before anything is built and gives a " +
    "verdict. The verdict is advice: agree or disagree with any objection, say why, and it answers."],
  builder: ["Builder", "Claude in the chat", "Builds what you gave the go-ahead, and brings you what " +
    "needs you: decisions, actions, older records, and what it could not verify. It sees your answers " +
    "with your next chat message."],
};
const NAMES = { author: "You", architect: "Architect", marquee: "Marquee", builder: "Builder" };
// The stages of an idea in order, and the role whose colour marks each.
const STEPS = [["author", "You"], ["architect", "Architect"], ["marquee", "Marquee"], ["build", "Build"], ["done", "Done"]];
const STEP_ROLE = { author: "author", architect: "architect", marquee: "marquee", build: "builder", done: "builder" };
// The Builder's sections for its own items: [kind, heading, open when the page first loads].
const BUILDER_SECTIONS = [
  ["decision", "Decisions waiting for your answer", true],
  ["action", "Needs your action", true],
  ["later", "When you have time", true],
  ["older-record", "Older records made out of date", true],
  ["not-verified", "Not verified", false],
];
const REFRESH_SECONDS = 4;

let data = { items: [], answers: {}, pages: {}, moves: {}, needs_input: [], stances: [] };
let lastText = "";            // the last response, to skip re-drawing when nothing changed
let firstDraw = true;         // jump to the item in the address (#item-...) after the first draw only
const drafts = {};            // item id -> {choice, text}: a move or answer picked or typed, not yet sent
const pointDrafts = {};       // "item:point" -> a comment on a point typed but not yet saved
const saveTimers = {};        // "item:point" -> the timer that saves that comment
const openState = {};         // key -> whether a collapsible part is open, kept across re-draws

// ---------- talking to the server ----------

async function refresh(force) {
  try {
    const response = await fetch("/api/items", { cache: "no-store" });
    const text = await response.text();
    if (!response.ok) throw new Error(JSON.parse(text).error);
    // While a role works, re-draw anyway, so its time and steps stay current.
    if (text === lastText && !force && !anyRunning()) return;
    lastText = text;
    data = JSON.parse(text);
    document.getElementById("status").textContent = "";
    render();
  } catch (error) {
    document.getElementById("status").textContent = "Cannot reach the server: " + error.message;
  }
}

// While the author is typing, re-drawing the page would take away the cursor, so wait.
setInterval(() => { if (!typing()) refresh(false); }, REFRESH_SECONDS * 1000);

async function send(item) {
  const draft = drafts[item.id] || {};
  const [, problem] = item.kind === "idea"
    ? await post("/api/move", { id: item.id, action: draft.choice || "", comment: draft.text || "" })
    : await post("/api/answer", { id: item.id, choice: draft.choice || "", text: draft.text || "" });
  if (problem) return problem;
  toast(item.kind === "idea" ? sentMessage(draft.choice) : "Sent. Claude sees it with your next chat message.");
  delete drafts[item.id];
  await refresh(true);
  return null;
}

function sentMessage(action) {
  if (/Architect|Revise/.test(action)) return "Sent to the Architect. Follow it on the Architect's page.";
  if (/Marquee/.test(action)) return "Sent to the Marquee. Follow it on the Marquee's page.";
  if (action === "Retry") return "Started again.";
  if (action === "Go ahead") return "Go-ahead given. The Builder sees it with your next chat message.";
  return "Done.";
}

// Save the author's answer to one point of a plan or review.
async function respond(item, pointId, choice, text) {
  const [, problem] = await post("/api/respond", { id: item.id, point: pointId, choice, text });
  if (problem) { toast(problem); return false; }
  delete pointDrafts[item.id + ":" + pointId];
  await refresh(true);
  return true;
}

// ---------- where things stand ----------

function isWorking(item) { return Boolean(item.run && item.run.status === "running"); }
function anyRunning() { return data.items.some(isWorking); }

function minutesSince(time) {
  const minutes = Math.floor((Date.now() - new Date(time).getTime()) / 60000);
  return minutes < 1 ? "under a minute" : minutes + " min";
}

// Where an item stands, from the author's point of view: [state, label].
function stateOf(item) {
  if (item.kind === "idea") {
    const run = item.run;
    if (item.stage === "dropped") return ["done", "Dropped"];
    if (item.stage === "done") return ["done", "Built"];
    if (run && run.status === "running") return ["working", `${NAMES[run.role]} working · ${minutesSince(run.started)}`];
    if (run && run.status === "failed") return ["failed", `${NAMES[run.role]} failed`];
    if (item.stage === "build") return ["waiting", item.picked_up ? "The Builder is on it" : "Waiting for the Builder"];
    if (item.stage === "architect") return ["yours", "Plan ready"];
    if (item.stage === "marquee") return ["yours", "Review ready"];
    return ["yours", "Your move"];
  }
  const answer = data.answers[item.id];
  if (item.done) return ["done", "Done"];
  if (answer && answer.handled) return ["replied", "Claude replied"];
  if (answer) return ["waiting", "Waiting for Claude"];
  return ["open", "Open"];
}

// The latest thread entry from a role, or null.
function latestOf(item, role) {
  for (let i = item.thread.length - 1; i >= 0; i--) if (item.thread[i].role === role) return item.thread[i];
  return null;
}

// The plan or review the author can answer point by point now: the last entry, if
// it comes from the stage's role and no run is going or has failed since.
function openAnswerOf(item) {
  const last = item.thread[item.thread.length - 1];
  return last && last.role === item.stage && !item.run ? last : null;
}

function openConditions(review) {
  return ((review && review.points) || []).filter((p) => p.severity === "condition" && p.status === "open");
}

// What the author is asked to do on an item, in a few words.
function needOf(item) {
  const run = item.run;
  if (item.kind === "idea") {
    if (run && run.status === "failed") return `${NAMES[run.role]} failed: retry or move on`;
    if (item.stage === "author") return "Your move: send it on";
    const entry = latestOf(item, item.stage);
    if (item.stage === "architect") {
      const count = ((entry && entry.points) || []).length;
      return count ? `Plan ready · ${count} choice${count > 1 ? "s" : ""} for you` : "Plan ready";
    }
    if (item.stage === "marquee") {
      const count = openConditions(entry).length;
      return `Review ready · ${entry ? entry.verdict : ""}` + (count ? ` · ${count} open condition${count > 1 ? "s" : ""}` : "");
    }
  }
  const answer = data.answers[item.id];
  if (answer && answer.handled) return "Claude replied";
  return { decision: "Accept or reject", action: "Needs your action", later: "When you have time",
           "older-record": "An older record to correct", question: "An open question" }[item.kind] || "Open";
}

// ---------- drawing ----------

function render() {
  drawTopbar(VIEW, data.pages);
  const main = document.getElementById("view");
  main.replaceChildren(roleHead());
  ({ author: authorView, architect: architectView, marquee: marqueeView, builder: builderView })[VIEW](main);
  if (firstDraw) { firstDraw = false; jumpToHash(); }
}

function roleHead() {
  const [name, tagline, line] = HEADS[VIEW];
  const head = element("section", "role-head");
  head.style.setProperty("--role", `var(--${VIEW})`);
  const text = element("div", "role-text");
  const title = element("h1", "", name);
  title.append(element("span", "tagline", tagline));
  text.append(title, element("p", "", line));
  const counts = data.pages[VIEW] || { needs_you: 0, working: 0 };
  const stats = element("div", "stats");
  const stat = (number, label) => { const s = element("span"); s.append(element("strong", "", String(number)), label); return s; };
  if (VIEW === "author") {
    const all = Object.values(data.pages);
    stats.append(stat(all.reduce((sum, page) => sum + page.needs_you, 0), "need you, on all pages"),
                 stat(all.reduce((sum, page) => sum + page.working, 0), "being worked on"));
  } else {
    stats.append(stat(counts.needs_you, "need you here"));
    if (VIEW !== "builder") stats.append(stat(counts.working, "working now"));
  }
  stats.append(element("span", "", "updated " + new Date().toLocaleTimeString()));
  text.append(stats);
  head.append(element("div", "role-mark", name[0]), text);
  return head;
}

// A collapsible part whose open state survives re-drawing.
function kept(key, openByDefault, className) {
  const details = element("details", className);
  details.open = key in openState ? openState[key] : openByDefault;
  details.addEventListener("toggle", () => { openState[key] = details.open; });
  return details;
}

function section(key, heading, children, openByDefault, count) {
  const details = kept(`section:${VIEW}:${key}`, openByDefault, "section");
  const summary = element("summary", "", heading);
  if (count !== undefined) summary.append(element("span", "count", String(count)));
  details.append(summary, ...children);
  return details;
}

function emptyNote(text) { return element("p", "empty", text); }

function jumpToHash() {
  const target = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (!target) return;
  for (let node = target.parentElement; node; node = node.parentElement) {
    if (node.tagName === "DETAILS") node.open = true;
  }
  target.scrollIntoView({ block: "start" });
  target.classList.add("flash");
  setTimeout(() => target.classList.remove("flash"), 2000);
}
window.addEventListener("hashchange", jumpToHash);

// ---------- the author's page ----------

function authorView(main) {
  const order = ["author", "architect", "marquee", "builder"];
  const waiting = data.items.filter((item) => item.needs_author)
    .sort((a, b) => order.indexOf(a.page) - order.indexOf(b.page));
  main.append(section("waiting", "Waiting for you",
    [waiting.length ? rows(waiting, (item) => needOf(item)) : emptyNote("Nothing waits for you right now.")],
    true, waiting.length));

  main.append(newIdeaForm());

  const mine = data.items.filter((item) => item.kind === "idea" && item.stage === "author" && !item.done);
  if (mine.length) main.append(section("mine", "Your ideas", mine.map(ideaCard), true, mine.length));

  const questions = data.items.filter((item) => item.kind === "question");
  if (questions.length) {
    main.append(section("questions", "Open questions", [
      element("p", "hint", "Only you settle these (knowledge/open-questions.md). Answer one, and the Builder " +
        "writes your answer down as a decision and takes the question off the list. Or make it an idea and " +
        "send it to the Architect, who lays out the options."),
      ...questions.map(questionCard)], true, questions.length));
  }

  const ideas = data.items.filter((item) => item.kind === "idea" && !item.done);
  if (ideas.length) {
    main.append(section("pipeline", "Where every idea stands", [rows(ideas, null, true)], true, ideas.length));
  }
  const finished = data.items.filter((item) => item.kind === "idea" && item.done);
  if (finished.length) {
    main.append(section("finished", "Built and dropped", [rows(finished, null, true)], false, finished.length));
  }
}

// A list of links to items, each to the item on its own page. `need` gives the
// text on the right; with `withTracker`, each row shows the idea's stages.
function rows(items, need, withTracker) {
  const list = element("div", "rows");
  for (const item of items) {
    const row = element("a", "row");
    row.href = (item.page === VIEW ? "" : PATHS[item.page]) + "#item-" + encodeURIComponent(item.id);
    row.style.setProperty("--role", `var(--${item.page})`);
    row.append(element("span", "role-chip", NAMES[item.page]), element("span", "row-title", item.title));
    if (withTracker && item.kind === "idea") row.append(tracker(item));
    if (need) row.append(element("span", "row-need", need(item)));
    else { const [state, label] = stateOf(item); row.append(element("span", "pill " + state, label)); }
    list.append(row);
  }
  return list;
}

// The idea's stages, with the one it is at marked and those it passed through filled.
function tracker(item) {
  const box = element("span", "tracker");
  const order = STEPS.map(([stage]) => stage);
  const now = order.indexOf(item.stage);  // -1 when dropped
  const passed = new Set(["author", ...item.thread.map((entry) => entry.role)]);
  if (["build", "done"].includes(item.stage) || item.picked_up) passed.add("build");
  STEPS.forEach(([stage, name], index) => {
    if (index) box.append(element("span", "bar"));
    let className = "step";
    if (index === now) className += " now";
    else if (passed.has(stage) && (now < 0 || index < now)) className += " past";
    const step = element("span", className, name);
    step.style.setProperty("--role", `var(--${STEP_ROLE[stage]})`);
    box.append(step);
  });
  return box;
}

function newIdeaForm() {
  const details = kept("new-idea", false, "section new-idea");
  details.append(element("summary", "", "New idea"));
  const card = element("div", "card");
  const title = element("input");
  title.type = "text";
  title.placeholder = "Title: what should be built, in a few words";
  const body = element("textarea");
  body.placeholder = "The idea: what, why, and the direction it should go in";
  const actions = element("div", "actions");
  const add = element("button", "submit", "Add idea");
  add.type = "button";
  const error = element("span", "error");
  add.addEventListener("click", async () => {
    const [, problem] = await post("/api/idea", { title: title.value, body: body.value });
    if (problem) { error.textContent = problem; return; }
    openState["new-idea"] = false;
    toast("Idea added under Your ideas. Choose where it goes next.");
    await refresh(true);
  });
  actions.append(add, error);
  card.append(title, body, actions);
  details.append(card);
  return details;
}

// An idea on the author's page: what it is, what happened so far, and the moves.
function ideaCard(item) {
  const card = cardShell(item);
  if (item.body) card.append(markdownBlock(item.body));
  const last = item.thread.filter((entry) => entry.role !== "author").pop();
  if (last) {
    card.append(element("p", "note", `It came back to you after the ${NAMES[last.role]}'s ` +
      (last.role === "marquee" ? `review (${last.verdict}).` : "plan.") + " Both are in the history below."));
  }
  card.append(history(item), movesForm(item));
  return card;
}

// ---------- the Architect's and the Marquee's pages ----------

function architectView(main) { roleView(main, "architect", planCard, "Plans waiting for you", "Earlier plans",
  "The Architect is not working on anything. Send it an idea from your page."); }

function marqueeView(main) { roleView(main, "marquee", reviewCard, "Reviews waiting for you", "Earlier reviews",
  "The Marquee is not reviewing anything. Send it a plan from the Architect's page, or an idea from yours."); }

function roleView(main, role, answerCard, waitingHeading, earlierHeading, idle) {
  const here = data.items.filter((item) => item.kind === "idea" && item.stage === role && !item.done);
  const working = here.filter(isWorking);
  const waiting = here.filter((item) => !isWorking(item));
  main.append(section("working", "Working now", working.length ? working.map(workingCard) : [emptyNote(idle)],
    true, working.length));
  if (waiting.length) main.append(section("waiting", waitingHeading, waiting.map(answerCard), true, waiting.length));
  const earlier = data.items.filter((item) => item.kind === "idea" && item.stage !== role && latestOf(item, role));
  if (earlier.length) {
    main.append(section("earlier", earlierHeading, earlier.map((item) => earlierCard(item, role)), false, earlier.length));
  }
}

// The frame of an idea's card: its id for links, title, state and stages.
function cardShell(item) {
  const [state, label] = stateOf(item);
  const card = element("article", "card " + state);
  card.id = "item-" + item.id;
  const head = element("div", "card-head");
  head.append(element("h3", "", item.title), element("span", "pill " + state, label));
  card.append(head);
  if (item.kind === "idea") {
    card.append(tracker(item));
    if (item.from === "builder") card.append(element("div", "from", "Proposed by the Builder"));
  }
  return card;
}

// The idea itself, and the note the author sent with the latest move, collapsed.
function ideaPart(item, openByDefault) {
  const part = kept("idea:" + item.id, openByDefault, "part");
  part.append(element("summary", "", "The idea"));
  const inner = element("div", "part-inner");
  inner.append(markdownBlock(item.body || "(no description beyond the title)"));
  const note = item.thread.filter((entry) => entry.role === "author" && entry.text).pop();
  if (note) inner.append(element("div", "said", `Your note with “${note.action}”: ${note.text}`));
  part.append(inner);
  return part;
}

function workingCard(item) {
  const run = item.run;
  const card = cardShell(item);
  card.append(ideaPart(item, false));
  const label = `${NAMES[run.role]} at work for ${minutesSince(run.started)}` +
    (run.steps ? ` · ${run.steps} step${run.steps > 1 ? "s" : ""} so far` : "");
  card.append(element("h4", "part-title", label));
  const feed = element("ol", "activity");
  const steps = (run.activity || []).slice(-6);
  if (!steps.length) feed.append(element("li", "", "Starting: reading the project's instructions"));
  for (const step of steps) feed.append(element("li", "", step.text));
  card.append(feed, history(item), movesForm(item));
  return card;
}

function planCard(item) {
  const card = cardShell(item);
  card.append(ideaPart(item, false));
  const plan = openAnswerOf(item);
  if (plan) {
    const points = plan.points || [];
    if (plan.points_problem) card.append(element("p", "note warn", plan.points_problem + " Say what you want in the comment below."));
    if (points.length) {
      card.append(element("h4", "part-title", "Your choices"));
      card.append(element("p", "hint", "Pick an option for each point. A point you leave alone keeps the " +
        "Architect's recommendation (dashed). Your picks go with the plan when you move it on."));
      for (const point of points) card.append(choicePoint(item, point));
    } else if (!plan.points_problem) {
      card.append(element("p", "note", "This plan has no choices for you."));
    }
    const part = kept(`plan:${item.id}:${item.thread.length}`, true, "part");
    part.append(element("summary", "", "The plan"), markdownBlock(plan.text));
    card.append(part);
    // The plan follows the recommendations. A pick against one, or another approach
    // written in the box, is not in the plan yet: the Marquee would review a plan
    // that does not match the picks (seen in the first real run).
    const responses = item.responses || {};
    const against = points.filter((point) => {
      const response = responses[point.id];
      return response && (response.choice ? response.choice !== point.recommended : Boolean(response.text));
    });
    if (against.length) {
      card.append(element("p", "note warn", `You went another way than the recommendation on ` +
        `${against.map((point) => point.id).join(", ")}, and the plan was written for the recommendation. ` +
        "Revise has the Architect rework the plan around your picks; Send to Marquee reviews the plan as it is, " +
        "and the Marquee will object to the mismatch."));
    }
  }
  if (item.run && item.run.status === "failed") card.append(element("div", "failure", "The run failed: " + item.run.error));
  card.append(history(item), movesForm(item,
    "Send to Marquee takes your picks along. Revise asks the Architect to rework the plan around them."));
  return card;
}

function choicePoint(item, point) {
  const response = (item.responses || {})[point.id] || {};
  const box = element("div", "point");
  const head = element("div", "point-head");
  head.append(element("span", "point-id", point.id), element("strong", "", point.title));
  box.append(head);
  if (point.body) box.append(markdownBlock(point.body));
  const options = point.options || [];
  if (options.length) {
    const grid = element("div", "choices");
    for (const option of options) {
      const button = element("button", "choice");
      button.type = "button";
      if (option.key === response.choice) button.classList.add("selected");
      else if (!response.choice && option.key === point.recommended) button.classList.add("default");
      const top = element("div", "choice-top");
      top.append(element("span", "choice-key", option.key), element("span", "choice-label", option.label));
      if (option.key === response.choice) top.append(element("span", "tag picked", "your pick"));
      if (option.key === point.recommended) top.append(element("span", "tag", "recommended"));
      button.append(top);
      if (option.detail) button.append(element("div", "choice-detail", option.detail));
      button.addEventListener("click", () => respond(item, point.id,
        response.choice === option.key ? "" : option.key, pointText(item, point.id, response)));
      grid.append(button);
    }
    box.append(grid);
  }
  box.append(pointComment(item, point.id, response,
    options.length ? "Comment, or describe another approach (optional)" : "Your answer"));
  return box;
}

function reviewCard(item) {
  const card = cardShell(item);
  const reviews = item.thread.filter((entry) => entry.role === "marquee");
  if (reviews.length) {
    const line = element("div", "verdicts", reviews.length > 1 ? "Verdicts so far:" : "Verdict:");
    reviews.forEach((review, index) => {
      if (index) line.append("→");
      line.append(element("span", "verdict " + review.verdict.replace(/ /g, "-"), review.verdict));
    });
    card.append(line);
  }
  const review = openAnswerOf(item);
  if (review) {
    card.append(markdownBlock(review.text.replace(/^\W*Verdict:.*\n?/i, "").trim()));
    if (review.points_problem) card.append(element("p", "note warn", review.points_problem + " Reply in the comment below."));
    const points = review.points || [];
    if (points.length) {
      const open = points.filter((p) => p.status === "open").length;
      const title = element("h4", "part-title", "Objections");
      title.append(element("span", "count", `${open} open of ${points.length}`));
      card.append(title, element("p", "hint", "Agree or disagree with any objection and say why. " +
        "Reply to Marquee sends your replies: it answers each one, keeps or withdraws it, and gives its verdict again."));
      for (const point of points) card.append(objectionPoint(item, point));
    }
  }
  card.append(ideaPart(item, false));
  const plan = latestOf(item, "architect");
  if (plan) {
    const part = kept("reviewed-plan:" + item.id, false, "part");
    part.append(element("summary", "", "The plan it reviewed"), markdownBlock(plan.text));
    const picks = picksAfter(item, plan);
    if (picks) part.append(picksList(plan, picks));
    card.append(part);
  }
  if (item.run && item.run.status === "failed") card.append(element("div", "failure", "The run failed: " + item.run.error));
  card.append(history(item), movesForm(item,
    "Reply to Marquee needs a reply to an objection or a comment. Go ahead sends it to the Builder."));
  return card;
}

function objectionPoint(item, point) {
  const response = (item.responses || {})[point.id] || {};
  const box = element("div", `point objection ${point.severity} ${point.status}`);
  const head = element("div", "point-head");
  head.append(element("span", "point-id", point.id), element("span", "sev " + point.severity, point.severity),
              element("span", "stat " + point.status, point.status));
  const title = element("strong", "point-title", point.title);
  head.append(title);
  box.append(head);
  if (point.where) { const where = element("div", "where"); where.innerHTML = "Where: " + inline(point.where); box.append(where); }
  if (point.body) box.append(markdownBlock(point.body));
  if (point.fix) { const fix = element("div", "fix"); fix.innerHTML = "<strong>Fix:</strong> " + inline(point.fix); box.append(fix); }
  const talk = exchanges(item, point.id);
  if (talk) box.append(talk);

  const stances = element("div", "stances");
  for (const stance of data.stances) {
    const button = element("button", stance + (response.choice === stance ? " selected" : ""), stance);
    button.type = "button";
    button.addEventListener("click", () => respond(item, point.id,
      response.choice === stance ? "" : stance, pointText(item, point.id, response)));
    stances.append(button);
  }
  box.append(stances, pointComment(item, point.id, response, "Your reply to the Marquee: why you agree or disagree"));
  return box;
}

// The conversation on one objection so far: each reply of the author's and the
// Marquee's answer to it, oldest first. Null before anyone has replied.
function exchanges(item, pointId) {
  const box = element("div", "exchange");
  let raised = false;  // the first review that names the objection raises it; answers come after
  for (const entry of item.thread) {
    if (entry.role === "marquee") {
      const point = (entry.points || []).find((p) => p.id === pointId);
      if (!point) continue;
      if (raised && point.reply) box.append(say("marquee", "Marquee", point.reply, point.status));
      raised = true;
    } else if (raised && entry.role === "author" && entry.responses && entry.responses[pointId]) {
      const response = entry.responses[pointId];
      box.append(say("you", "You" + (response.choice ? " · " + response.choice : ""), response.text || "(no comment)"));
    }
  }
  return box.childElementCount ? box : null;
}

// One line of the conversation; `status` is where the objection stood after the Marquee's answer.
function say(className, who, text, status) {
  const line = element("div", "say " + className);
  line.innerHTML = `<span class="who">${escapeHtml(who)}</span>` + inline(text);
  if (status) line.append(" ", element("span", "stat " + status, status));
  return line;
}

// The text box under a point. What is typed is saved on its own, a moment after
// typing stops and when the box loses focus, so nothing is lost on a re-draw.
function pointComment(item, pointId, response, placeholder) {
  const key = item.id + ":" + pointId;
  const wrap = element("div", "comment-wrap");
  const area = element("textarea");
  area.placeholder = placeholder;
  area.value = key in pointDrafts ? pointDrafts[key] : (response.text || "");
  const status = element("span", "saved", response.text ? "saved" : "");
  const save = async () => {
    clearTimeout(saveTimers[key]);
    if (!(key in pointDrafts)) return;
    const choice = ((item.responses || {})[pointId] || {}).choice || "";
    const [, problem] = await post("/api/respond", { id: item.id, point: pointId, choice, text: area.value });
    if (problem) { status.textContent = ""; toast(problem); return; }
    delete pointDrafts[key];
    status.textContent = area.value.trim() ? "saved" : "";
  };
  area.addEventListener("input", () => {
    pointDrafts[key] = area.value;
    status.textContent = "…";
    clearTimeout(saveTimers[key]);
    saveTimers[key] = setTimeout(save, 1200);
  });
  area.addEventListener("blur", save);
  wrap.append(area, status);
  return wrap;
}

function pointText(item, pointId, response) {
  const key = item.id + ":" + pointId;
  return key in pointDrafts ? pointDrafts[key] : (response.text || "");
}

// An idea that has moved on from this role: where it is now, and the role's last answer.
function earlierCard(item, role) {
  const card = cardShell(item);
  const row = element("p", "note");
  row.innerHTML = `Now on <a href="${PATHS[item.page]}#item-${encodeURIComponent(item.id)}">${NAMES[item.page]}'s page</a>.`;
  card.append(row);
  const entry = latestOf(item, role);
  const part = kept(`earlier:${role}:${item.id}`, false, "part");
  part.append(element("summary", "", role === "architect" ? "The last plan" : `The last review (${entry.verdict})`),
              markdownBlock(entry.text));
  if ((entry.points || []).length) part.append(markdownBlock(pointsText(entry, picksAfter(item, entry))));
  card.append(part);
  return card;
}

// The author's answers to a plan or review: those carried by the next move of the author's.
function picksAfter(item, entry) {
  const index = item.thread.indexOf(entry);
  const next = item.thread.slice(index + 1).find((later) => later.role === "author");
  return next && next.responses ? next.responses : null;
}

function picksList(plan, picks) { return markdownBlock(pointsText(plan, picks)); }

// A plan's or review's points as Markdown, with the author's answers, for reading only.
function pointsText(entry, picks) {
  const lines = [entry.role === "architect" ? "#### The choices and your picks" : "#### The objections"];
  for (const point of entry.points || []) {
    const pick = (picks || {})[point.id];
    if (entry.role === "architect") {
      const option = (point.options || []).find((o) => pick && o.key === pick.choice);
      let said = option ? `${option.key}. ${option.label}` : "not answered";
      if (pick && pick.default) said += " (the recommendation, left standing)";
      if (pick && pick.text) said += `: ${pick.text}`;
      lines.push(`- **${point.id}: ${point.title}** → ${said}`);
    } else {
      let said = `- **${point.id}** [${point.severity}, ${point.status}] ${point.title}`;
      if (pick) said += ` → you: ${pick.choice || "comment"}${pick.text ? ": " + pick.text : ""}`;
      lines.push(said);
    }
  }
  return lines.join("\n");
}

// ---------- the Builder's page ----------

function builderView(main) {
  const toBuild = data.items.filter((item) => item.kind === "idea" && item.stage === "build");
  main.append(section("build", "Go-ahead: to build",
    toBuild.length ? toBuild.map(buildCard) : [emptyNote("Nothing has the go-ahead right now.")], true, toBuild.length));
  for (const [kind, heading, openByDefault] of BUILDER_SECTIONS) {
    const items = data.items.filter((item) => item.kind === kind && !item.done);
    if (items.length) main.append(section(kind, heading, items.map(itemCard), openByDefault, items.length));
  }
  const built = data.items.filter((item) => item.kind === "idea" && item.stage === "done");
  if (built.length) main.append(section("built", "Built", built.map(buildCard), false, built.length));
  const closed = data.items.filter((item) => item.kind !== "idea" && item.done);
  if (closed.length) main.append(section("closed", "Answered and closed", closed.map(itemCard), false, closed.length));
}

// An idea with the go-ahead: what the author decided, the Marquee's open conditions,
// and the Builder's report once it is built.
function buildCard(item) {
  const card = cardShell(item);
  card.append(ideaPart(item, item.stage === "build"));
  const plan = [...item.thread].reverse().find((entry) => entry.role === "architect" && (entry.points || []).length);
  if (plan) card.append(markdownBlock(pointsText(plan, picksAfter(item, plan))));
  const conditions = openConditions(latestOf(item, "marquee"));
  if (conditions.length) {
    card.append(markdownBlock("#### Conditions the Marquee left open\n" +
      conditions.map((p) => `- **${p.id}** ${p.title}${p.fix ? ". Fix: " + p.fix : ""}`).join("\n")));
  }
  const report = latestOf(item, "builder");
  if (report) card.append(markdownBlock("#### The Builder's report\n" + report.text));
  else card.append(element("p", "note", item.picked_up
    ? "The Builder has picked this up."
    : "The Builder sees your go-ahead with your next message in the chat."));
  card.append(history(item));
  return card;
}

// An open question: answered like the Builder's items, or turned into an idea, so
// that the Architect lays out the options before the author settles it.
function questionCard(item) {
  const card = itemCard(item);
  // Next to the answer's Send button: the last row of buttons in the card.
  const rows = card.querySelectorAll(".actions");
  const actions = rows.length ? rows[rows.length - 1] : card.appendChild(element("div", "actions"));
  const button = element("button", "submit quiet", "Make it an idea");
  button.type = "button";
  button.title = "Add it under Your ideas, to send to the Architect for a plan with options";
  button.addEventListener("click", async () => {
    button.disabled = true;
    const [, problem] = await post("/api/idea", { title: "Open question " + item.title, body: item.body });
    if (problem) { toast(problem); button.disabled = false; return; }
    toast("Added under Your ideas. Send it to the Architect for the options.");
    await refresh(true);
  });
  // Before the error text, which the form keeps last in the row.
  actions.insertBefore(button, actions.querySelector(".error"));
  return card;
}

// One of the Builder's own items: a decision, an action, an older record, or what was not verified.
function itemCard(item) {
  const card = cardShell(item);
  const answer = data.answers[item.id];
  if (item.kind === "decision") {
    // Show the record's "Decision" part; the whole record is one click away.
    const decision = sectionOf(item.body, "Decision");
    if (decision) card.append(markdownBlock(decision));
    const record = kept("record:" + item.id, false, "record");
    record.append(element("summary", "", "Read the whole record"), markdownBlock(item.body));
    card.append(record);
  } else if (item.body) {
    card.append(markdownBlock(item.body));
  }
  if (answer) {
    const box = element("div", "answer");
    box.innerHTML = `<span class="label">Your answer:</span> ${escapeHtml(answer.choice || "")}` +
      (answer.text ? ` — ${escapeHtml(answer.text)}` : "") + ` <span class="when">${escapeHtml(answer.at || "")}</span>`;
    card.append(box);
    if (answer.reply) {
      const reply = element("div", "reply");
      reply.append(element("span", "label", "Claude:"), markdownBlock(answer.reply));
      card.append(reply);
    }
  }
  if (!item.done) {
    const options = item.options || [];
    const hint = item.kind === "question" ? "Your answer: the Builder writes it down as a decision"
      : options.length ? "Comment (optional)" : "Your answer";
    card.append(form(item, options, () => hint, answer ? "Send new answer" : "Send"));
  }
  return card;
}

// ---------- shared parts ----------

// Everything that happened to an idea, oldest first, collapsed.
function history(item) {
  const details = kept("history:" + item.id, false, "part");
  details.append(element("summary", "", `History (${item.thread.length})`));
  const inner = element("div", "part-inner");
  if (!item.thread.length) inner.append(element("p", "empty", "Nothing yet."));
  const titles = { architect: "Architect's plan", marquee: "Marquee's review", builder: "Builder's report" };
  item.thread.forEach((entry, index) => {
    if (entry.role === "author") {
      const line = element("div", "move");
      const answered = Object.entries(entry.responses || {})
        .map(([id, r]) => `${id}${r.choice ? " → " + r.choice : ""}${r.default ? " (recommended)" : ""}`);
      line.innerHTML = `You chose <strong>${escapeHtml(entry.action)}</strong>` +
        (entry.text ? `: ${inline(entry.text)}` : "") +
        (answered.length ? ` · answered ${escapeHtml(answered.join(", "))}` : "") +
        ` <span class="when">${escapeHtml(entry.at)}</span>`;
      inner.append(line);
      return;
    }
    const part = kept(`entry:${item.id}:${index}`, false, "entry " + entry.role);
    const summary = element("summary", "", titles[entry.role] || entry.role);
    if (entry.verdict) summary.append(" ", element("span", "verdict " + entry.verdict.replace(/ /g, "-"), entry.verdict));
    summary.append(" ", element("span", "when", entry.at));
    part.append(summary, markdownBlock(entry.text));
    if ((entry.points || []).length) part.append(markdownBlock(pointsText(entry, picksAfter(item, entry))));
    inner.append(part);
  });
  details.append(inner);
  return details;
}

// The moves an idea's stage offers, a comment box and the Send button.
function movesForm(item, hint) {
  const [state] = stateOf(item);
  let actions = Object.keys(data.moves[item.stage] || {});
  if (state === "working") actions = ["Drop"];
  if (state === "failed") actions = ["Retry", ...actions];
  const needsInput = new Set(data.needs_input);
  const wrapper = element("div");
  wrapper.append(element("h4", "part-title", state === "working" ? "While it works" : "Your move"));
  if (hint && state !== "working") wrapper.append(element("p", "hint", hint));
  wrapper.append(form(item, actions, (draft) => needsInput.has(draft.choice)
    ? `Say what to change, unless your answers to the points say it (${draft.choice})`
    : "Comment (optional): it goes to the next role with the idea"));
  return wrapper;
}

// Option buttons, a comment box and a Send button. `placeholder` gives the comment
// box's hint for the current draft.
function form(item, options, placeholder, sendLabel) {
  const draft = drafts[item.id] || (drafts[item.id] = { choice: "", text: "" });
  if (draft.choice && !options.includes(draft.choice)) draft.choice = "";
  const wrapper = element("div");
  const sendButton = element("button", "submit", sendLabel || "Send");
  sendButton.type = "button";
  const comment = element("textarea");
  const update = () => {
    sendButton.disabled = item.kind === "idea" ? !draft.choice : !draft.choice && !draft.text.trim();
    comment.placeholder = placeholder(draft);
  };
  if (options.length) {
    const row = element("div", "options");
    for (const option of options) {
      const button = element("button", draft.choice === option ? "selected" : "", option);
      button.type = "button";
      button.addEventListener("click", () => {
        draft.choice = draft.choice === option ? "" : option;
        for (const other of row.children) other.classList.toggle("selected", other.textContent === draft.choice);
        update();
      });
      row.append(button);
    }
    wrapper.append(row);
  }
  comment.value = draft.text;
  comment.addEventListener("input", () => { draft.text = comment.value; update(); });
  wrapper.append(comment);
  const actions = element("div", "actions");
  const error = element("span", "error");
  sendButton.addEventListener("click", async () => {
    sendButton.disabled = true;
    let problem;
    try {
      problem = await send(item);
    } catch (failure) {
      problem = "Could not reach the server: " + failure.message;
    }
    if (problem) { error.textContent = problem; update(); }
  });
  actions.append(sendButton, error);
  wrapper.append(actions);
  update();
  return wrapper;
}

// The text under "## <name>" in a record, up to the next "## " heading.
function sectionOf(markdownText, name) {
  const match = markdownText.match(new RegExp("\\n## " + name + "\\n([\\s\\S]*?)(?=\\n## |$)"));
  return match ? match[1].trim() : "";
}

refresh(true);
