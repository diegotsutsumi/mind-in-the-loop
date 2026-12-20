"use strict";
function el(tag, props, ...children) {
  const node = document.createElement(tag);
  Object.assign(node, props || {});
  for (const child of children.flat()) {
    if (child !== null && child !== undefined) node.append(child instanceof Node ? child : String(child));
  }
  return node;
}
function text(value) {
  if (value === null || value === undefined) return "";
  return typeof value === "object" ? JSON.stringify(value) : String(value);
}
function table(headers, rows) {
  return el("div", {className: "table-wrap"}, el("table", null,
    el("tr", null, headers.map(h => el("th", null, h))),
    rows.map(r => el("tr", null, r.map(c => el("td", null, text(c)))))));
}
async function api(path) {
  const res = await fetch(path);
  const body = await res.json().catch(() => ({error: "Unreadable answer (HTTP " + res.status + ")."}));
  if (!res.ok) throw new Error(body.error || "HTTP " + res.status);
  return body;
}
async function loadSessions() {
  const target = document.getElementById("sessions");
  try {
    const data = await api("/api/sessions");
    if (!data.sessions.length) {
      target.replaceChildren(el("p", {className: "muted"}, "No sessions yet. Turn MITL on in a session with /mitl on."));
      return;
    }
    target.replaceChildren(el("ul", null, data.sessions.map(s => el("li", null,
      el("button", {className: "link", onclick: () => loadSession(s.key)}, s.key),
      el("div", {className: "muted"}, (s.on ? "on" : "off") + " · updated " + new Date(s.updated * 1000).toLocaleString())))));
  } catch (err) {
    target.replaceChildren(el("div", {className: "error"}, err.message));
  }
}
function traceCard(t) {
  const card = el("div", {className: "card"}, el("h3", null, text(t.id),
    el("span", {className: "badge"}, text(t.state)),
    el("span", {className: "badge"}, text(t.kind_of_work) || "—"),
    el("span", {className: "badge"}, text(t.phase) || "—")));
  if (t.moves.length) {
    card.append(el("h4", null, "Suggested moves"),
      table(["ID", "Kind", "Practice", "Status", "Text"], t.moves.map(m => [m.id, m.kind, m.practice, m.status, m.text])));
  } else {
    card.append(el("p", {className: "muted"}, "No moves yet"));
  }
  if (t.annotations.length) {
    card.append(el("h4", null, "Reasoning"));
    for (const a of t.annotations) {
      const body = a.body && typeof a.body === "object" ? a.body : {value: a.body};
      card.append(el("div", null, el("b", null, text(a.type)), " by " + text(a.by), table(["Key", "Value"], Object.entries(body))));
    }
  }
  return card;
}
function recordSection(r) {
  const section = el("div", null, el("h3", null, "Your record for " + text(r.template)),
    el("p", {className: "muted"}, "Private; never sent to the working agent."));
  section.append(r.cells.length
    ? table(["Cell", "Level", "Weight", "Readings", "Settled"],
            r.cells.map(c => [c.cell, c.level, c.weight, c.readings, c.settled ? "yes" : "no"]))
    : el("p", {className: "muted"}, "No closed traces yet."));
  if (r.uptake.length) section.append(el("p", null, "Open uptake checks: " + r.uptake.join(", ")));
  if (r.kinds.length) {
    section.append(table(["Kind of work", "Your role", "Closed traces", "Accepted without engagement"],
      r.kinds.map(k => [k.kind, k.role, k.traces, k.zombies])));
  }
  return section;
}
let selected = null;
async function loadSession(key) {
  selected = key;
  document.getElementById("title").textContent = "Session " + key;
  const content = document.getElementById("content");
  content.replaceChildren(el("p", {className: "muted"}, "Loading…"));
  const base = "/api/sessions/" + encodeURIComponent(key);
  const [traces, record] = await Promise.allSettled([api(base + "/traces"), api(base + "/record")]);
  if (selected !== key) return;
  content.replaceChildren();
  if (record.status === "fulfilled") content.append(recordSection(record.value.record));
  else content.append(el("div", {className: "error"}, "Record: " + record.reason.message));
  if (traces.status === "fulfilled") {
    content.append(el("h3", null, "Traces: " + traces.value.traces.length), ...traces.value.traces.map(traceCard));
  } else {
    content.append(el("div", {className: "error"}, "Traces: " + traces.reason.message));
  }
}
loadSessions();
