---
id: No demo data — graceful empty states (Weatherstation removal)
type: user-story
epic: "[[CF1]]"
status: done
priority: medium
assignee: "@me"
created: 2026-11-23
due: 23.11.2026
tags:
  - feado/03
  - ui
  - fuseki
  - sync
---

## Business Context
> **As a** Researcher / UI user
> **I want to** see only real, synced data in the UI and get a helpful explanation when there is none
> **So that** I never mistake test data for a real project — "randomly the Weatherstation Q3-2026 appears" must become impossible

The Weatherstation Q3-2026 ("Measurement_02" / the CF2-003 testbed example) kept surfacing in the UI through two independent paths: **demo fallbacks** in the frontend (a `DEMO_PROJECT` injected into an empty project list, a bundled sample crate in `TheEditor`, a demo message in `TheDatabus`, a static debug view in `TheTransform`) and **leftover replay graphs** in the Fuseki `/projects` dataset (`urn:edo:trip:replay`, `urn:edo:agnostic-trip:replay` — written by the fuseki-proto verify stages and never dropped). This card removes both paths and defines the behaviour for the **"no projects in RDMO"** situation.

---

## Plan
1. **Fuseki hygiene (root cause of store pollution):** after the verify stage of `trip run` / `agnostic-trip run` writes its report, `DROP SILENT` the replay named graph so the prototype tools no longer leave state behind in the `/projects` dataset.
2. **Frontend policy — no demo data:** delete the bundled demo assets (`ro-crate-weatherstation.json`, `internal-format-example.json`); `TheProjectDrawer` shows a disabled "No projects" item with a reason ("socket-ux unreachable" vs. "nothing synced from RDMO yet — run `regimo-core sync`"); `TheEditor` no longer falls back to a bundled crate; `TheDatabus` shows an offline hint instead of a demo message; `TheTransform` becomes a live view of the drawer-selected project.
3. **Empty-RDMO behaviour (engine, existing and confirmed):** with RDMO reachable but empty, `SyncEngine.run_once` forgets vanished projects, deletes their artifacts, replaces the (now empty) default graph and publishes `project.removed` events — covered by `core/tests/test_sync_engine.py::test_removed_project_forgets_artifact_and_announces`. RDMO *unreachable* ≠ RDMO *empty*: `list_projects()` raises → the sync round aborts, state is untouched (no wipe).

## Acceptance Criteria
- [x] **Scenario:** Store pollution removed and cannot recur
	- **Given:** The Fuseki `/projects` dataset contained the leftover replay graphs from earlier `trip run` / `agnostic-trip run` verify stages (Weatherstation testbed data)
	- **When:** Both graphs are dropped and the verify stages patched (`infrastructure/fuseki-proto/tool/src/fuseki_proto/trip.py`, `agnostic_trip.py`)
	- **Then:** A dataset audit shows zero named graphs, and a subsequent trip verify leaves the dataset as it found it
- [x] **Scenario:** No Weatherstation anywhere in the frontend
	- **Given:** The demo fallbacks and bundled sample assets existed in `frontend/vue-frontend/src`
	- **When:** Demo assets are deleted and the four components use real data only
	- **Then:** Grep over `frontend/vue-frontend/src` finds no reference to Weatherstation / Measurement_02 / demo files; `pnpm type-check` and `pnpm lint` pass
- [x] **Scenario:** Empty RDMO leads to a clean, explained empty state
	- **Given:** RDMO reachable with 0 projects (live situation during this session: 0 projects / 0 values), Fuseki `/projects` empty, socket-ux rebuilt and healthy
	- **When:** `regimo-core sync` runs and the UI is opened
	- **Then:** socket-ux `/api/v1/projects` answers `{"projects":[]}`; the drawer shows the "No projects" empty state with the sync hint; Databus/Transform show their info states instead of demo data
- [x] **Scenario:** Unreachable RDMO is NOT treated as empty
	- **Given:** The RDMO instance is unreachable
	- **When:** `regimo-core sync` runs
	- **Then:** The round aborts with "sync round failed" and no destructive state changes: state.json and artifacts are preserved (no wipe of good data)

## Technical Context & Resources
- **Frontend:** `frontend/vue-frontend/src/components/{TheProjectDrawer,TheEditor,TheDatabus,TheTransform}.vue`, `src/lib/databus.ts`, `src/lib/currentCrate.ts`; deleted: `src/data/ro-crate-weatherstation.json`, `src/data/internal-format-example.json`.
- **fuseki-proto:** `infrastructure/fuseki-proto/tool/src/fuseki_proto/` — trip.py L1051/L1107, agnostic_trip.py L659/716: `DROP SILENT GRAPH <urn:edo:trip:replay>` / `<urn:edo:agnostic-trip:replay>` after the verify stage report.
- **Engine:** `core/src/regimo_core/sync/engine.py::run_once` (forget + wipe on empty RDMO; abort on unreachable), `core/src/regimo_core/cli.py` (`_run_round`).
- **Verification:** Fuseki audit query `SELECT ?g (COUNT(*) AS ?n) WHERE { GRAPH ?g { ?s ?p ?o } } GROUP BY ?g` → empty; `sqlite3 db.sqlite3` projects/values = 0/0; `docker compose up -d --build socket-ux` healthy (`/api/v1/bus/status` → `online: true`), `/api/v1/projects` → `[]`; `pnpm type-check` + `pnpm lint` green.

## Activity Log / Notes
- *2026-11-23:* Replay graphs dropped from `/projects`; trip/agnostic-trip verify stages patched to `DROP SILENT` the replay graph after the verify report.
- *2026-11-23:* Frontend demo fallbacks removed (DEMO_PROJECT, bundled crate fallback, Databus demo message, static Transform debug view); demo data files deleted; type-check + lint green; grep confirms zero remaining references.
- *2026-11-23:* Live situation "RDMO empty" confirmed (0 projects / 0 values) — the empty-state handling is exactly what the UI now shows; socket-ux rebuilt and verified healthy.
- *2026-11-23:* **Editor empty state added.** With no project present, NovaCrate's own iframe route shows its boot error screen ("NovaCrate is getting ready… This doesn't look right… unable to open the selected RO-Crate") — it previously loaded no crate because the bundled Weatherstation sample had masked this all along. `TheEditor.vue` now covers the iframe with its own empty state ("No crate selected — pick a project in the drawer … run `regimo-core sync` …") until a crate exists; the iframe stays mounted underneath so the READY handshake still works the moment a project is picked. Type-check + lint green.
- *2026-11-23:* **Drawer staleness fixed.** First real re-sync revealed a gap: the `project.created` event for Semantico (project 13) was published while the socket-ux container was restarting, the SSE connection silently reconnected — and the drawer only refetches when an event *arrives*, so it stayed on "No projects" although socket-ux already served the project (verified: `/ux/api/v1/projects` through the Vite proxy returned it). `TheProjectDrawer` now refetches on every SSE `(re)connect` (`onopen`), so events lost during a connection gap self-heal; a manual refresh via the drawer's sync icon remains possible.
