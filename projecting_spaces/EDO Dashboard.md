---
type: dashboard
tags:
  - meta
  - dashboard
created: 2026-11-30
updated: 2026-12-19
---

# EDO Dashboard — Advancement View

> A Jira-style **advancement dashboard** generated live from card frontmatter via [Dataview](https://blacksmithgu.github.io/obsidian-dataview/).
> Cards are the single source of truth on the [[Project Management Kanban]]; this dashboard only *reads* their `status`.
> **Status vocabulary:** `backlog · in-progress · review · done` (Epics use `active`).
> The separate [[PIGEON/README|PIGEON]] vault (steward interface, `PIGEON-` cards) is summarised in §11.

Progress is colour-coded: <span style="color:#3fb950">done</span>, <span style="color:#58a6ff">in-progress</span>, <span style="color:#d29922">review</span>, <span style="color:#8b949e">backlog</span>.

---

## 1 · Overall Type Pyramid

```dataviewjs
// All pages are converted to plain JS arrays and handled with native Array methods.
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));

const folders = {
  "Epics":    pagesIn("EDO").filter(p => /^CF[1-4]$/.test(p.file.name)),
  "Features": pagesIn("EDO/Features"),
  "Stories":  pagesIn("EDO/Artefacts/05_Cards"),
  "Tasks":    pagesIn("EDO/Artefacts/06_Tasks").filter(p => p.type === "task"),
  "Subtasks": pagesIn("EDO/Artefacts/06_Tasks").filter(p => p.type === "subtask"),
  "Releases": pagesIn("EDO/Releases"),
  "PIGEON Cards": pagesIn("PIGEON/Artefacts/05_Cards"),
  "PIGEON Tasks": pagesIn("PIGEON/Artefacts/06_Tasks"),
};

const doneOf = v => v.filter(p => p.status === "done").length;
const pctOf = (d, n) => n ? Math.round(d / n * 100) + "%" : "—";

dv.paragraph(`**Breakdown by hierarchy level (incl. Releases)**`);
dv.table(["Level", "Count", "Done", "% done"],
  Object.entries(folders).map(([k, v]) => [k, v.length, doneOf(v), pctOf(doneOf(v), v.length)]));
```

---

## 2 · Status Distribution (all work in one view)

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const STATUS = ["backlog", "in-progress", "review", "done"];
const color = { "done":"#3fb950", "in-progress":"#58a6ff", "review":"#d29922", "backlog":"#8b949e", "active":"#f0883e" };
const label = {feature:"Feature", "user-story":"User Story", task:"Task", subtask:"Subtask", "release-note":"Release", "release-plan":"Release Plan", review:"Review", bug:"Bug", bugfix:"Bugfix", reference:"Reference", decision:"Decision"};

// All tracked cards (stories + tasks + subtasks + features + releases) from EDO and PIGEON. Epics excluded (no status frontmatter).
const pages = []
  .concat(pagesIn("EDO/Artefacts/05_Cards"))
  .concat(pagesIn("EDO/Artefacts/06_Tasks"))
  .concat(pagesIn("EDO/Features"))
  .concat(pagesIn("EDO/Releases"))
  .concat(pagesIn("PIGEON/Artefacts/05_Cards"))
  .concat(pagesIn("PIGEON/Artefacts/06_Tasks"));

// Normalise status vocabularies so every card lands in a bucket (release/legacy statuses included).
const bucket = s => {
  if (s === "done" || s === "shipped" || s === "fixed") return "done";
  if (s === "in-progress" || s === "active") return "in-progress";
  if (s === "review") return "review";
  // backlog, planned, draft, missing/unknown
  return "backlog";
};

dv.paragraph(`**${pages.length} tracked cards across EDO + PIGEON (missing status counted as backlog)**`);

// Native group-by over a plain JS array.
const groupBy = (arr, keyfn) => {
  const m = new Map();
  arr.forEach(it => { const k = keyfn(it); if (!m.has(k)) m.set(k, []); m.get(k).push(it); });
  return [...m.entries()].map(([key, rows]) => ({ key, rows }));
};

const rowsByType = groupBy(pages, p => label[p.type] || "Unclassified")
  .map(g => {
    const rows = g.rows;
    const st = {};
    STATUS.forEach(s => st[s] = 0);
    rows.forEach(r => st[bucket(r.status)]++);
    const missing = rows.filter(r => !r.status).length;
    return { key: g.key, backlog: st.backlog, inprog: st["in-progress"], review: st.review, done: st.done, missing, total: rows.length };
  });

dv.table(
  ["Type", "backlog", "in-progress", "review", "done", "missing", "total", "% done"],
  rowsByType.map(g => [
    g.key, g.backlog, g.inprog, g.review, g.done, g.missing, g.total,
    g.total ? Math.round(g.done / g.total * 100) + "%" : "—"
  ])
);

const all = rowsByType.reduce((a, g) => {
  a.backlog += g.backlog; a.inprog += g.inprog; a.review += g.review; a.done += g.done; a.total += g.total;
  return a;
}, { backlog:0, inprog:0, review:0, done:0, total:0 });

const bar = (frac, c) => `<span style="color:${c}">${"█".repeat(Math.max(0, Math.round(frac*30)))}</span>`;
dv.paragraph(
  `**Overall done:** ${all.done}/${all.total} (${all.total ? Math.round(all.done/all.total*100) : 0}%)  ` +
  bar(all.done/all.total, color.done) +
  `<br/>backlog ${all.backlog} · in-progress ${all.inprog} · review ${all.review} · done ${all.done}`
);
```

---

## 3 · Advancement per Epic (CF1 – CF4)

Shows how **done** each core function is, counting its Stories + Tasks + Subtasks.

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const epicName = {CF1:"Access available sources of Information", CF2:"Present information in suitable form", CF3:"Easy way to edit metadata", CF4:"Publish & search via target platforms"};
const color = { "done":"#3fb950", "in-progress":"#58a6ff", "review":"#d29922", "backlog":"#8b949e" };

// Epic read from a card's `epic` frontmatter (e.g. "[[CF2]]"), else inferred from ID prefix (CF1-…, CF2-…, …).
const epicOf = p => {
  if (p.epic) {
    const m = String(p.epic).match(/\[\[(CF[1-4])\]\]|(CF[1-4])/);
    if (m) return (m[1] || m[2]).trim();
  }
  const m2 = (p.file && p.file.name || "").match(/^(CF[1-4])/);
  return m2 ? m2[1] : null;
};

const allCards = [].concat(
  pagesIn("EDO/Artefacts/05_Cards"),
  pagesIn("EDO/Artefacts/06_Tasks"),
  pagesIn("EDO/Features")
);

const epicCards = ["CF1","CF2","CF3","CF4"].map(epic => {
  const rows = allCards.filter(p => epicOf(p) === epic);
  const tot = rows.length || 1;
  const done   = rows.filter(r => r.status === "done").length;
  const inprog = rows.filter(r => r.status === "in-progress" || r.status === "active").length;
  const review = rows.filter(r => r.status === "review").length;
  const bklg   = Math.max(0, tot - done - inprog - review);
  return { epic, name: epicName[epic], done, inprog, review, bklg, tot, pct: Math.round(done/tot*100) };
});

dv.table(
  ["Epic", "Name", "backlog", "in-progress", "review", "done", "total", "% done", "completion"],
  epicCards.map(e => [
    `[[${e.epic}|${e.epic}]]`,
    e.name, e.bklg, e.inprog, e.review, e.done, e.tot, e.pct + "%",
    `<span style="color:${color.done}">${"█".repeat(Math.max(0,Math.round(e.pct/100*30)))}</span><span style="color:#444c56">${"█".repeat(Math.max(0, 30-Math.round(e.pct/100*30)))}</span>`
  ])
);
```

---

## 4 · Feature Advancement (branch-level)

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
// Frontmatter link fields (e.g. feature: "[[FEAT-001]]") are parsed into Link objects or arrays.
// Normalise to a single spacer-joined string so matching works regardless of type.
const refText = v => Array.isArray(v) ? v.map(x => String(x && x.path != null ? x.path : x)).join(" ") : String((v && v.path != null) ? v.path : (v || ""));
const feats = pagesIn("EDO/Features");
// Boundary-safe feature matching: "FEAT-001" must NOT match "FEAT-0011"
// (substring includes() silently inflates features whose id is a prefix of
// another id). Word-boundary regex: no boundary between "1" and "1", so
// "FEAT-0011" no longer matches /\bFEAT-001\b/.
const hasFeat = (text, featId) => new RegExp("\\b" + featId + "\\b").test(text);

if (!feats.length) {
  dv.paragraph("_No Features yet — create one from the **Feature template** (`EDO/Organisation/Feature template.md`)._");
} else {
  dv.table(
    ["Feature", "Status", "Branch", "Stories/Tasks done", "% complete"],
    feats.map(f => {
      const featId = (f.file.name.match(/^(FEAT-\d+)/) || [null, f.file.name])[1];
      const rel = [].concat(
        pagesIn("EDO/Artefacts/05_Cards").filter(p => hasFeat(refText(p.feature), featId)),
        pagesIn("EDO/Artefacts/06_Tasks").filter(p => hasFeat(refText(p.feature), featId))
      );
      const done = rel.filter(r => r.status === "done").length;
      const tot = rel.length || 1;
      return [
        `[[${f.file.name}]]`,
        f.status || "—",
        f.branch || "—",
        `${done}/${rel.length}`,
        Math.round(done/tot*100) + "%"
      ];
    })
  );
}
```

---

## 5 · Workload per Assignee

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const OPEN = s => s === "in-progress" || s === "active" || s === "review";
const groupBy = (arr, keyfn) => {
  const m = new Map();
  arr.forEach(it => { const k = keyfn(it); if (!m.has(k)) m.set(k, []); m.get(k).push(it); });
  return [...m.entries()].map(([key, rows]) => ({ key, rows }));
};

const pages = [].concat(
  pagesIn("EDO/Artefacts/05_Cards"),
  pagesIn("EDO/Artefacts/06_Tasks")
);
// Features are organisation-level containers (they name branches, not
// workload) — excluded from the per-assignee grouping on purpose.

const byAssignee = groupBy(pages, p => p.assignee || "Unassigned")
  .map(g => {
    const rows = g.rows;
    return {
      a: g.key,
      open: rows.filter(r => OPEN(r.status)).length,
      done: rows.filter(r => r.status === "done").length,
      bklg: rows.filter(r => r.status === "backlog" || !r.status).length,
      total: rows.length
    };
  })
  .sort((x, y) => y.total - x.total);

dv.table(["Assignee", "backlog", "open(in-progress/review)", "done", "total"],
  byAssignee.map(g => [g.a, g.bklg, g.open, g.done, g.total]));
```

---

## 6 · Priority Breakdown

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const OPEN = s => s === "in-progress" || s === "active" || s === "review";
const groupBy = (arr, keyfn) => {
  const m = new Map();
  arr.forEach(it => { const k = keyfn(it); if (!m.has(k)) m.set(k, []); m.get(k).push(it); });
  return [...m.entries()].map(([key, rows]) => ({ key, rows }));
};

const pages = [].concat(
  pagesIn("EDO/Artefacts/05_Cards"),
  pagesIn("EDO/Artefacts/06_Tasks"),
  pagesIn("EDO/Features")
);

const order = { high:0, medium:1, low:2, none:3 };
const byPrio = groupBy(pages, p => (p.priority || "none").toLowerCase())
  .map(g => ({
    k: g.key,
    done: g.rows.filter(r => r.status === "done").length,
    open: g.rows.filter(r => OPEN(r.status)).length,
    bklg: g.rows.filter(r => r.status === "backlog" || !r.status).length,
    total: g.rows.length
  }))
  .sort((a, b) => (order[a.k] ?? 9) - (order[b.k] ?? 9));

dv.table(["Priority", "backlog", "open", "done", "total", "% done"],
  byPrio.map(g => [g.k, g.bklg, g.open, g.done, g.total, g.total ? Math.round(g.done/g.total*100)+"%" : "—"]));
```

---

## 7 · Due Soon / Overdue

> **Date format note:** most cards store `due:` in **European `DD.MM.YYYY`** (e.g. `29.12.2026`), which Dataview's default parser handles unreliably. `created:` uses ISO `YYYY-MM-DD`.
> Due widgets below therefore rely on the **Kanban `@{date}`** mark where present, or on `created`. For reliable date math, prefer storing dates as `YYYY-MM-DD`.

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const today = new Date();
const iso = s => s && /^\d{4}-\d{2}-\d{2}/.test(String(s)) ? new Date(String(s)) : null;
const overdue = p => { const d = iso(p.due); return d && d < today && p.status !== "done"; };

const pages = [].concat(
  pagesIn("EDO/Artefacts/05_Cards"),
  pagesIn("EDO/Artefacts/06_Tasks"),
  pagesIn("EDO/Features")
);

const ov = pages.filter(overdue);
dv.paragraph(`**Overdue (ISO \`due\` < today, not done): ${ov.length}**`);
if (ov.length) dv.list(ov.map(p => `[[${p.file.name}]] — due ${p.due}`));

const recent = pages.filter(p => iso(p.created)).sort((a, b) => iso(b.created) - iso(a.created));
dv.paragraph("**Recently created work (top 15 by `created`):**");
dv.list(recent.slice(0, 15).map(p => `[[${p.file.name}]] — ${p.created} · ${p.status || "no-status"}`));
```

---

## 8 · Cards currently in progress or review (sprint focus)

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const OPEN = s => s === "in-progress" || s === "active" || s === "review";
const refName = v => { const x = Array.isArray(v) ? v[0] : v; const s = x && x.path != null ? x.path : String(x || ""); return (String(s).split("/").pop() || "").replace(/\.md$/,""); };

const inFocus = [].concat(
  pagesIn("EDO/Artefacts/05_Cards"),
  pagesIn("EDO/Artefacts/06_Tasks"),
  pagesIn("EDO/Features")
).filter(p => OPEN(p.status))
 .sort((a, b) => refName(a.epic).localeCompare(refName(b.epic)));

dv.table(["Card", "Type", "Status", "Epic", "Priority"],
  inFocus.map(p => [
    `[[${p.file.name}]]`,
    p.type || "—",
    p.status || "—",
    refName(p.epic) || "—",
    p.priority || "—"
  ]));
```

---

## 9 · Type vs Status matrix (full detail)

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const label = {feature:"Feature", "user-story":"User Story", bugfix:"Bugfix", decision:"Decision", "release-note":"Release", "release-plan":"Release Plan", review:"Review", task:"Task", subtask:"Subtask"};
const statuses = ["backlog", "in-progress", "review", "done"];

const pages = [].concat(
  pagesIn("EDO/Artefacts/05_Cards"),
  pagesIn("EDO/Artefacts/06_Tasks"),
  pagesIn("EDO/Features"),
  pagesIn("EDO/Releases")
);

const types = [...new Set(pages.map(p => label[p.type] || p.type || "Unclassified"))].sort();

dv.table(
  ["Type", ...statuses, "total"],
  types.map(t => {
    const rows = pages.filter(p => (label[p.type] || p.type || "Unclassified") === t);
    return [t, ...statuses.map(s => rows.filter(r => r.status === s).length), rows.length];
  })
);
```

---

## 10 · Card inventory (detailed grid)

> All tracked cards with their parsed fields — useful for export/audit and as a Jira-style "Backlog/board" listing.

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const label = {feature:"Feature", "user-story":"User Story", bugfix:"Bugfix", decision:"Decision", "release-note":"Release", "release-plan":"Release Plan", review:"Review", task:"Task", subtask:"Subtask"};
const refName = v => { const x = Array.isArray(v) ? v[0] : v; const s = x && x.path != null ? x.path : String(x || ""); return (String(s).split("/").pop() || "").replace(/\.md$/,""); };

const pages = [].concat(
  pagesIn("EDO/Artefacts/05_Cards"),
  pagesIn("EDO/Artefacts/06_Tasks"),
  pagesIn("EDO/Features"),
  pagesIn("EDO/Releases")
).sort((a, b) => refName(a.epic).localeCompare(refName(b.epic)) || String(a.status || "").localeCompare(String(b.status || "")));

dv.table(
  ["Card", "Type", "Status", "Epic", "Priority", "Assignee"],
  pages.map(p => [
    `[[${p.file.name}]]`,
    label[p.type] || p.type || "—",
    p.status || "—",
    refName(p.epic) || "—",
    p.priority || "—",
    p.assignee || "—"
  ])
);
```

---

## 11 · PIGEON vault (steward interface)

> Cards live under `PIGEON/Artefacts/05_Cards/` (naming `PIGEON-###`) and their task breakdown under `PIGEON/Artefacts/06_Tasks/` (naming `PIGEON-###-T##`), describing the Pigeon steward interface. They are **not** part of the EDO epic hierarchy (`CF1`–`CF4`), so they are read here separately.

```dataviewjs
const pagesIn = folder => Array.from(dv.pages(`"${folder}"`));
const cards = pagesIn("PIGEON/Artefacts/05_Cards")
  .sort((a, b) => a.file.name.localeCompare(b.file.name));
const tasks = pagesIn("PIGEON/Artefacts/06_Tasks")
  .sort((a, b) => a.file.name.localeCompare(b.file.name));

const phaseOf = p => {
  const m = String(p.epic || "").match(/Phase\s*(\d)/);
  return m ? `Phase ${m[1]}` : "—";
};
const done = cards.filter(p => p.status === "done").length;
const tasksDone = tasks.filter(p => p.status === "done").length;

dv.paragraph(`**PIGEON vault — ${cards.length} cards (${done} done), ${tasks.length} tasks (${tasksDone} done)** (see [[PIGEON/README|PIGEON]]).`);

dv.table(
  ["Card", "Status", "Priority", "Phase"],
  cards.map(p => [
    `[[${p.file.name}]]`,
    p.status || "—",
    p.priority || "—",
    phaseOf(p)
  ])
);

if (tasks.length) {
  dv.paragraph(`**Tasks**`);
  dv.table(
    ["Task", "Status", "Priority", "Parent"],
    tasks.map(p => [
      `[[${p.file.name}]]`,
      p.status || "—",
      p.priority || "—",
      String(p.story || "—")
    ])
  );
}
```

---

## Legend & How It Reads

- **% done** = `status == done` ÷ all cards of that group. **Advancement** = driving `backlog → in-progress → review → done` on the [[Project Management Kanban]].
- Epics (`CF1`–`CF4`) live in `EDO/CF*.md` and don't carry a `status`; they're identified by name.
- Each **Feature** names a git branch (`feat/<slug>`), so the **Feature Advancement** table doubles as the per-branch report.
- Dataview runs these blocks **live** on vault open/refresh; the tables are recomputed when a card's frontmatter changes.

> **Keep the [[Project Management Kanban]] as the single interactive board** and this dashboard as the **read-only advancement view** — update card `status`/`priority`/`assignee` on the cards themselves and both stay in sync.
