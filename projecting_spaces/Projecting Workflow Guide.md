# Projecting Workflow Guide

This document outlines the unified workflow for managing **EDO project development** through a single kanban board, with every backlog action represented as a card file.

## Work Hierarchy

Work is organised into a standard **four-level agile hierarchy** so each item is independently understandable at a fine granularity:

| Level | Scope | Typical timeframe | Where it lives |
|---|---|---|---|
| **Epic** | A major strategic outcome spanning multiple Features | Months / quarters | `EDO/CF<n>.md` |
| **Feature** | A shippable user capability; **names a git branch** | Weeks / multiple sprints | `EDO/Features/<FEAT-xxx>.md` |
| **User Story** | A small user-facing slice deliverable in one sprint | Days / one sprint | `EDO/Artefacts/05_Cards/<CFn-nnn>.md` |
| **Task / Subtask** | Concrete work item needed to finish a Story | Hours / 1–2 days | own card files, visible on the board |

**Rules that keep the hierarchy clean:**

- A **Feature** maps 1:1 to a git branch — `feat/<short-dashed-slug>`. All its User Story and Task/Subtask cards are developed on that branch.
- **Tasks and Subtasks are NOT inlined** into a User Story. Every Task and every Subtask gets **its own card file** that is visible on the kanban.
- Going deeper than Task → Subtask means a Story is too big and should be split into smaller Stories.
- Track production defects as **Bugs** and time-boxed research as **Spikes** (linked to the relevant Story/Feature/Epic), not as a separate level.

## Vision

The projecting workflow tracks EDO software development — and specifically its **feasibility study** — so that research, design and implementation decisions are made in one place. The feasibility study (`EDO/Artefacts/07_Fragments/`) acts as the concrete, step-by-step plan that implements the four EDO core functionalities (CF1–CF4). Its actions are promoted into individual **cards** and managed through the kanban.

Alongside the EDO space sits the **PIGEON vault** (`PIGEON/`), the steward-facing interface: Pigeon is the out-of-band operator (facade first) through which a data steward runs the feasibility workflow (steps 01–11). It mirrors the EDO artefact layout and carries its own cards (`PIGEON-###`), while **Pigeon→EDO dependencies** are tracked as `REF-###` cards in the EDO card folder.

## Project Structure

```
projecting_spaces/
├── .obsidian/                          # Obsidian configuration (kanban plugin settings)
├── Project Management Kanban.md        # SINGLE unified kanban (interactive advancement board)
├── EDO Dashboard.md                    # ★ Jira-style advancement dashboard (Dataview, auto-generated)
├── Projecting Workflow Guide.md        # This guide
├── EDO/                               # EDO project space
│   ├── CF1.md                          # Core Function 1 — Access available source of Information
│   ├── CF2.md                          # Core Function 2 — Present information in suitable form
│   ├── CF3.md                          # Core Function 3 — Easy way to edit metadata
│   ├── CF4.md                          # Core Function 4 — Publish & search via target platforms
│   ├── Sprints/                        # ★ Sprint planning notes (instantiated from the Sprint Planning template)
│   ├── Features/                       # ★ Feature cards (name the git branch feat/<slug>; see Feature template)
│   ├── Releases/                       # ★ Release note cards (REL-*, one per release train cut) + Release Plan.md
│   ├── Organisation/                   # ★ Templates for the work hierarchy (Obsidian template folder)
│   │   ├── Epic template.md            #   Epic template
│   │   ├── Feature template.md         #   Feature template
│   │   ├── User Story template.md      #   User Story template
│   │   ├── Task template.md            #   Task template
│   │   ├── Subtask template.md         #   Subtask template
│   │   ├── Bug template.md             #   Bugfix card template (BUG-* cards in 06_Tasks)
│   │   └── Sprint Planning template.md #   Sprint planning (process note, not a work card)
│   └── Artefacts/                      # EDO artefacts (feature-type documents)
│       ├── 01_Constructs/              # Constructs
│       ├── 02_Models/                  # Data models (e.g. mduid abstract model trees)
│       ├── 03_Methods/                 # Methods (e.g. Databus, RDMO questionaries)
│       ├── 04_Instantiations/          # Instantiations
│       ├── 05_Cards/                   # ★ User Story cards (linked from the kanban)
│       ├── 06_Tasks/                   # ★ Task / Subtask / Bugfix / tool cards (incl. TOOL-*, BUG-*)
│       ├── 07_Fragments/               # ★ Feasibility study steps (01–12)
│       ├── 08_Images/                  # Image assets
│       └── 09_ROCrates/                # ★ RO-Crate vault: emitted round-trip crates (timestamped folders + zips)
└── PIGEON/                            # PIGEON steward-interface vault (mirrors the EDO layout)
    ├── README.md                      # Vault overview & boundaries
    ├── Sprints/ · Features/ · Releases/ · Organisation/
    └── Artefacts/
        ├── 02_Models/                 # Pigeon Context Map, Pigeon DDD, Pigeon-EDO-Dependencies, Journey-Note-Shape
        ├── 03_Methods/                # Steward-Workflow-and-Pigeon, Robot-Runbooks-and-Pigeon, Transformations-and-Pigeon
        ├── 04_Instantiations/         # Instantiations
        ├── 05_Cards/                  # ★ PIGEON-### cards (steward interface)
        ├── 06_Tasks/                  # Task / Subtask cards (current: PIGEON-006-T01..T06)
        ├── 07_Fragments/              # Feasibility steps
        ├── 08_Images/
        └── 09_ROCrates/
```

> **Template location:** Obsidian's Templates plugin is configured to read from `EDO/Organisation/` (see `.obsidian/templates.json`). Create new Epics, Features, User Stories, Tasks and Subtasks from these templates.

## Kanban Board Columns Explained

The kanban (Obsidian **Kanban plugin** board) is the **single interactive board for advancing work**. Its columns are:

0. **Backlog (unscoped)** — items not yet assigned to an epic (e.g. review/retrospective actions).
1. **EDO — EPICS** — the Epic cards (`EDO/CF<n>.md`), one per core function (CF1–CF4).
2. **Releases** — the release train rows (R1–R6 with their tags/dates) linking the [[REL-*]] release-note cards in `EDO/Releases/`; a row is ticked when its cut is shipped.
3. **Features** — all Feature cards (`EDO/Features/<FEAT-nnn>.md`), each with a measure of advancement; epics are *not* listed here, only Features.
4. **One Backlog column per Epic (CF1 · Backlog … CF4 · Backlog)** — holds that epic's **Task / Subtask** cards that are not yet started. Each column contains **exclusively Task cards with their Subtask cards nested beneath them**. Features and User Stories are *not* listed here — they live in **Features** (features) and in their card files (stories).
5. **PIGEON — Steward Interface** — the `PIGEON-###` cards (steward-interface work).
6. **REF · Pigeon→EDO dependencies** — the `REF-###` cards (EDO-side capabilities Pigeon depends on).
7. **In Progress** — **Task / Subtask** cards currently being worked (and active PIGEON/REF cards).
8. **Done** — completed cards.
9. **Review & Feedback** — items awaiting review / feedback.

**Colour dots express EPIC membership, not status.** Every work item is prefixed with its epic's dot, so it is still identifiable when it moves into a column holding cards from multiple epics:

| Epic | Dot |
|---|---|
| CF1 | 🔴 |
| CF2 | 🔵 |
| CF3 | 🟢 |
| CF4 | 🟡 |

(Assign an unused dot to any new Epic; update this legend when you do.) Status is conveyed purely by **which column** a card sits in — a card's `status` frontmatter (`backlog | in-progress | review | done`) stays in sync as you move it between columns. The `🟡 / 🔵 / 🟠 / 🟢` **status** badge convention from earlier is superseded: only epic dots are used inline; the live status lives in the card frontmatter.

For a live, computed Jira-style overview (status distribution, per-epic/feature advancement, workload, priorities, due/overdue), open the **[[EDO Dashboard]]**. Board and dashboard stay in sync because both read the cards' `status` frontmatter.

### **Backlog (per Epic)**
- **Purpose**: Long-term planning for EDO, organised by epic
- **Content**: For each epic (CF1–CF4), the backlog holds that epic's **Task / Subtask** cards that are backlogged. Each column contains **only Task cards, with their Subtask cards nested beneath them** — no Features, no User Stories. When an epic's stories are not yet decomposed into Task/Subtask cards, its backlog column is simply empty until the work is broken down.
- **When to add**: When a Task / Subtask is created but not yet started

### **EDO — EPICS**
- **Purpose**: Top-level view of the four core functions of the system
- **Content**: The Epic cards `[[CF1]]` `[[CF2]]` `[[CF3]]` `[[CF4]]` (files `EDO/CF<n>.md`). Epics are never moved between columns; they anchor the board.

### **Features**
- **Purpose**: The shippable capabilities, each naming a git branch
- **Content**: All Feature cards (`EDO/Features/<FEAT-nnn>.md`), each with a measure of advancement. Individual **User Story** cards are *not* listed here and *not* in the per-epic backlogs — they are referenced from their Feature's card and live in `EDO/Artefacts/05_Cards/`.

(Historically each per-epic backlog column grouped its Feature and User Story cards; now Features have their own column, Epics their own column, and each per-epic backlog holds only Task / Subtask cards.)

### **CF1 — Access Available Sources of Information**
- **Purpose**: Work contributing to the ability to access and retrieve data from all relevant sources (RDMO, databases, registries, semantic resources)
- **Content**: Feasibility steps 01–05 (scenario definition, DMP creation, SMS description, internal format, LinkML schemas) plus the Databus/architecture cards
- **When to add**: When an action feeds the "access sources" capability

### **CF2 — Present Information in Suitable Form**
- **Purpose**: Work transforming and presenting retrieved data in a standardised format for consumption by system sub-components (Knowledge Base, Suggestion Engine)
- **Content**: Feasibility steps 06–09 (transformations, LinkML Map, DMP↔SMS linkage, RO-Crate generation) plus the maDMP-lightmodel / RDMO questionary cards
- **When to add**: When an action feeds the "transform & present" capability

### **CF3 — Easy Metadata Editing**
- **Purpose**: Work enabling a friendly, intuitive interface for editors, publishers and curators to review, modify and refine metadata
- **Content**: Feasibility step 10 (NovaCrate) plus the Mapping-procedure card
- **When to add**: When an action feeds the "metadata editing" capability

### **CF4 — Publish & Search via Target Platforms**
- **Purpose**: Work using target-platform APIs (e.g. institutional repositories, data portals, OEP) to publish rich metadata and enable searching
- **Content**: Feasibility steps 11 & 11b (OEP publishing + LinkML Map for target repository)
- **When to add**: When an action feeds the "publish & search" capability

### **PIGEON — Steward Interface**
- **Purpose**: Work on Pigeon, the steward-facing operator (desktop/headless) that exposes the feasibility workflow (steps 01–11)
- **Content**: `PIGEON-###` cards (`PIGEON/Artefacts/05_Cards/`); done cards cover the headless REST backend, config/credential hygiene, runtime-control facade, EDO status/observability and exporter/questionary admin; [[PIGEON-006-steward-workflow-model]] is in-progress with its transformation slice tasks `PIGEON-006-T01..T06` (`PIGEON/Artefacts/06_Tasks/`) done
- **When to add**: When an action advances the steward interface itself

### **REF · Pigeon→EDO dependencies**
- **Purpose**: Cross-boundary work Pigeon needs from EDO (REST/CLI-as-library, socket resolvers, transformation mappings)
- **Content**: `REF-###` cards (`EDO/Artefacts/05_Cards/`); they record the EDO-side contract Pigeon depends on and are referenced from PIGEON cards
- **When to add**: When Pigeon requires a new capability or change on the EDO side

### **Review & Feedback**
- **Purpose**: Quality assurance, peer review, and feedback cycles
- **Content**: Feasibility step 12 (high-level repetition, scalability analysis, lessons learned)
- **When to add**: After content is drafted/implemented and ready for feedback

### **Done**
- **Purpose**: Completed work ready for archiving
- **Content**: **Task / Subtask** cards that are fully completed. Completed **Features** are marked `done` in the Features column (with 100% advancement) and released versions are tracked under `EDO/Releases/` rather than here.
- **When to add**: After a Task / Subtask is completed, reviewed, and finalised

## Actions Are Cards

Every actionable item in the project is backed by a **card file**. The hierarchy maps to files as follows:

| Level | Card file | Example |
|---|---|---|
| Epic | `EDO/CF<n>.md` | `CF1.md` |
| Feature | `EDO/Features/<FEAT-nnn>.md` | `FEAT-001.md` |
| User Story | `EDO/Artefacts/05_Cards/<CFn-nnn>.md` | `CF1-003.md` |
| Task | `EDO/Artefacts/06_Tasks/<CFn-nnn-Txx>.md` | `CF1-003-T01.md` |
| Subtask | `EDO/Artefacts/06_Tasks/<CFn-nnn-Txx-Saa>.md` | `CF1-003-T01-S01.md` |

The kanban links each card via a wiki-link (`[[CF1-003-Messreihe-definition]]`, `[[FEAT-001]]`, `[[CF1-003-T01]]`).

### Card Naming Convention

User Story cards follow an ID scheme that groups them by core function:

```
CF1-001     CF2-001   CF2-0011   CF3-001   CF4-001   REV-001
CF1-002     CF2-002   CF2-0021   CF3-002   CF4-002   REF-001
CF1-003 …   CF2-003 …                             PIGEON-001
```

- **`CF<n>-<###>`** — User Stories under core function *n*
- **`REV-###`** — review / synthesis stories (e.g. the high-level repetition)
- **`REF-###`** — Pigeon→EDO dependency cards (`EDO/Artefacts/05_Cards/`)
- **`PIGEON-###`** — steward-interface stories (`PIGEON/Artefacts/05_Cards/`)
- **`FEAT-<nnn>`** — Features (grouped by core function; the branch is `feat/<slug>`)
- **`T<xx>`** — Tasks under a User Story (`<CFn-<###>-T<xx>`)
- **`S<aa>`** — Subtasks under a Task (`<CFn-<###>-T<xx>-S<aa>`)

> **Keep IDs unique.** Before creating a card, check the relevant folder so you don't reuse an existing ID. New feasibility-study steps were given the next free IDs in their group (e.g. `CF1-003`, `CF2-003`, `CF3-002`, `CF4-001`).

### Card Template

A ready-to-use template exists for **each level** under `EDO/Organisation/` (also Obsidian's configured template folder):

| Template file | Level |
|---|---|
| `Epic template.md` | Epic (`EDO/CF<n>.md`) |
| `Feature template.md` | Feature (`EDO/Features/<FEAT-nnn>.md`, sets `branch:`) |
| `User Story template.md` | User Story (`05_Cards/<CFn-nnn>.md`) |
| `Task template.md` | Task (`06_Tasks/<CFn-nnn-Txx>.md`) |
| `Subtask template.md` | Subtask (`06_Tasks/<CFn-nnn-Txx-Saa>.md`) |

All levels use YAML frontmatter plus structured body sections. **User Stories** carry the business/acceptance fields; **Task/Subtask** cards additionally carry `story:`, `feature:`, `epic:` (and `task:` for subtasks) so their place in the hierarchy stays clear:

```yaml
---
id: <Short action title>
type: user-story        # epic | feature | user-story | task | subtask
priority: high           # high / medium / low
assignee: "@me"
status: backlog          # backlog | in-progress | review | done
epic: "[[<CFn>]]"        # parent epic
feature: "[[<FEAT-nnn>]]" # parent feature (names the branch)
created: YYYY-MM-DD
due: DD.MM.YYYY
tags:
  - priority/<value>
  - cf/<n>
---
```

Body sections (as used by existing cards):
- **Business Context** — `As a … I want to … So that …`
- **Acceptance Criteria** — Given/When/Then scenarios
- **Technical Context & Resources** — links to fragments, tools, specs, branches
- **Activity Log / Notes** — dated `*YYYY-MM-DD:*` entries
- **Tasks / Subtasks** — *references* to child cards (never inline bodies)

### Linking Cards to the Feasibility Study
Each feasibility step in `EDO/Artefacts/07_Fragments/` (files `01_…` through `12_…`) maps to one card. The card's **Technical Context** links the fragment wiki-link. Conversely, the kanban card links back to the step.

**Step → CF mapping (for reference):**

| CF lane | Feasibility steps |
|---------|-------------------|
| CF1 | 01 Definition scenario, 02 DMP, 03 SMS, 04 Internal format, 05 LinkML |
| CF2 | 06 Transformations, 07 LinkML Map, 08 DMP↔SMS link, 09 RO Crate |
| CF3 | 10 NovaCrate |
| CF4 | 11 OEP publish, 11b LinkML Map OEP |
| Review | 12 High-level repetition |

## Best Practices

### Creating New Work

Work flows **top-down** through the hierarchy. Each level is created from its template and linked to its parent:

1. **Epic** (`EDO/CF<n>.md`) exists first, defining the outcome.
2. **Feature** — create a card under `EDO/Features/` that **names the branch** (`branch: feat/<slug>`); list its User Stories.
3. **User Story** — add a card file in `05_Cards/` with a unique `CF<n>-<###>` / `REV-###` ID, referencing its `feature`/`epic`.
4. **Task / Subtask** — for work that completes a Story, create **separate** card files in `06_Tasks/` (`<CFn-nnn-Txx>` and `-S<aa>`), each linked on the board. Do **not** inline them in the Story.
5. Link each card into the appropriate kanban lane (Backlog initially, then move to a CF lane when prioritised).
6. Add the due date in the card frontmatter **and** (optionally) as `{{due::YYYY-MM-DD}}` on the kanban card.

### Feature Branches

Each **Feature** is developed on its own branch:

- Create the branch when the Feature is started: `git checkout -b feat/<short-dashed-slug>` (from `main`).
- Do all User Story / Task / Subtask work for that Feature on that branch.
- Merge back to `main` when the Feature's Done-Means is met, then delete/archive the branch.

### Moving Work Through the Board
- **Backlog → CF lane**: when an action is prioritised/started; update the card's `status` frontmatter (`backlog → in-progress`)
- **Within a CF lane**: work-in-progress; track state via the card's acceptance criteria checkboxes and the 🔵 in-progress badge
- **CF lane → Review**: when ready for advisor/peer feedback; set `status: review` (🟠)
- **Review → Done**: when completed and finalised; set `status: done` (🟢) and (optionally) tag as `{{done::YYYY-MM-DD}}`
- **Archive**: when a card's work is long complete, keep the card file (history) but clear it from the active lanes

> Advance the card's **`status` frontmatter** as you move it — the [[EDO Dashboard]] derives every progress metric from it.

### For EDO Feasibility Study Work
1. Each feasibility step lives as a fragment in `07_Fragments/` and maps to a User Story card in `05_Cards/`
2. Link the fragment and card to each other
3. Track each step's checkbox progress in the fragment; track the overall state in the User Story / Task cards
4. Where a step needs separate implementation chunks, split it into Task / Subtask cards in `06_Tasks/`

## Workflow Integration

The EDO feasibility study is the concrete execution plan for CF1–CF4. Implementation challenges surface new research and design questions that must be captured back into the workflow.

```mermaid
flowchart TD
    A[Idea / Requirement Identified] --> B[Add to Backlog]
    B --> C{Epic exists?}
    C -->|No| E1[Create Epic card from template]
    C -->|Yes| E2[Create Feature: names branch feat/slug]
    E1 --> E2
    E2 --> D["Create User Story card in 05_Cards"]
    D --> D2["Create Task / Subtask cards in 06_Tasks"]
    D2 --> BR["Start branch feat/slug"]
    BR --> W[Execute work, tick Task ACs]
    W --> F[Get advisor feedback]
    F --> G[Revise & improve]
    G --> H[Merge branch, finalise / archive to Done]
```

## Advancement Dashboard (EDO Dashboard.md)

The **[[EDO Dashboard]]** is a Jira-style, read-only overview generated by Dataview from card frontmatter. It is computed live in Obsidian and needs no manual upkeep.

Widgets it provides:
- **Type pyramid** — counts by hierarchy level (Epics / Features / Stories / Tasks / Subtasks / Releases)
- **Status distribution** — backlog · in-progress · review · done, per card type, with an overall %-done bar
- **Advancement per Epic (CF1–CF4)** — % done per core function (Stories + Tasks + Subtasks)
- **Feature advancement** — per-branch completion (each Feature names a git branch)
- **Workload per assignee** — open vs done per person
- **Priority breakdown** — high / medium / low with % done
- **Due soon / overdue** — best-effort on ISO dates (see note below)
- **Sprint focus** — cards currently in-progress or review
- **Full card inventory** — a detailed export-style grid for audit

Section **§11 · PIGEON vault** additionally reads `PIGEON/Artefacts/05_Cards/` and `PIGEON/Artefacts/06_Tasks/` and lists Pigeon cards and tasks by status and phase; strategic context lives in the PIGEON vault docs (`Pigeon Context Map`, `Pigeon DDD`, `Pigeon-EDO-Dependencies`, `Steward-Workflow-and-Pigeon`, `Journey-Note-Shape`, `Robot-Runbooks-and-Pigeon`, `Transformations-and-Pigeon`).

> ⚠️ **Date format caution:** existing cards store `due:` in European `DD.MM.YYYY`, which Dataview parses unreliably. For the due/overdue widgets to be exact, prefer storing dates as ISO `YYYY-MM-DD` on new cards. `created:` is already ISO.
>
> 📎 **Money frontmatter:** the dashboard reads `status` (all cards), `epic` (stories/tasks), `feature` (stories/tasks), `priority` and `assignee`. Where a card lacks `epic`, the dashboard infers it from the ID prefix (`CF1-…` → CF1, etc.), so per-`Epic` advancement still works for legacy cards. On new cards, always set `epic`/`feature` explicitly in frontmatter.

## Work Management Tips

1. **Use due dates** on cards (`due:` in frontmatter) and on the kanban (`{{due::YYYY-MM-DD}}`) to track deadlines
2. **Keep card IDs unique** — check `05_Cards/` and `06_Tasks/` before adding a new card
3. **Create cards from templates** in `EDO/Organisation/` to keep every level consistent
4. **Tag each card with its level** (`epic`, `feature`, `user-story`, `task`, `subtask`) and core function (`cf/<n>`) for filtering
5. **Schedule regular reviews** to assess progress
6. **Update frequently** — move cards between lanes as work progresses
7. **Archive regularly** — clean up the `Done` lane to maintain clarity (keep the card files)

## Tracking Progress

- Use the **Project Management Kanban** as your single source of truth for **moving** work (backlog → in-progress → review → done)
- Open the **[[EDO Dashboard]]** for a live Jira-style advancement status (per epic / feature / assignee / priority)
- Review weekly to update progress and re-prioritise

## DDD Refactoring & Command Convention (2026-12-04)

The strategic DDD refactoring is tracked on branch `refactor/ddd`, phased per `EDO/Artefacts/02_Models/Context Map.md` §5: **Phase 0** Context Map ✅ · **Phase 1** language alignment ✅ · **Phase 2** boundary enforcement (pub/sub registry + Socket framework in `regimo-core`, ACL audit [[REF-002-ACL-check]]) ✅ · **Phase 3** core deepening (`Transformation` aggregate, `TransformationVerified` event, notification registry, transformation board — [[REF-003-core-deepening]]) ✅.

**Command convention (project-wide):** one distribution = one component = one command; interactive TUIs are **subcommands** (`<command> tui`), never `-tui`-suffixed binaries. Examples: `uv run rdmo-steward tui`, `uv run rel-status tui`. The legacy commands `rdmo-steward-tui` / `rel-status-tui` remain as deprecated aliases. The authoritative table lives in the root `README.md` → *Command Reference*.

---

**Questions?**
- Contact: EDO project lead
- Reference: This guide is located at `projecting_spaces/Projecting Workflow Guide.md`

Last Updated: 2026-12-19
