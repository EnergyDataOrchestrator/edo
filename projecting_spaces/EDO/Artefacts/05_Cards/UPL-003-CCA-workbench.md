---
id: UI Uplift ● CCA-Workbench — Datenseeds + NovaCrate-Highlight-Verknüpfung
type: user-story
epic: "[[CF3]]"
status: backlog
priority: medium
assignee: "@me"
created: 2026-11-23
due: 12.02.2027
tags:
  - ui-uplift
  - cca
  - socket-ux
  - novacrate
---

## Business Context
> **As a** data steward or research fellow
> **I want to** in the CCA workspace a dataset together with its distributions and data-protection flags to locate in the RO-Crate editor at the same time
> **So that** semantic annotation starts from the real data structure and I can see which entity of the crate I am annotating — instead of editing abstract JSON blindly

Created from the **vue-frontend uplift planning** (`frontend/vue-frontend/docs/uplift/PLAN.md`, **Phase 3**; specification `docs/uplift/SPEC-bounded-contexts-and-ui.md` §CCA view). First increment of the CCA bounded context: the workspace is no longer a placeholder, but shows the actual seeds of the semantic annotation.

**Verified constraint (2026-11-23):** the embedded NovaCrate editor (interface v1, `docs/iframe-interface.md`) has **no hover/selection event** — the parent cannot detect what is being hovered (`ENTITY_HOVERED`/`ENTITY_SELECTED` do not exist in v1, cross-origin DOM access is blocked). The current leverage is therefore the reverse direction: the CCA selection sends `UPDATE_CRATE` with a transient highlight marker into the editor. Interface v1 messages: NovaCrate→parent `READY`, `CRATE_CHANGED`, `GET_CRATE_RESPONSE`; parent→NovaCrate `LOAD_CRATE`, `UPDATE_CRATE`, `GET_CRATE`.

---

## Plan

1. **Backend enabler — per-dataset crate entities.** `build_crate` in
   `components/socket-ux/src/socket_ux/crate.py` treats `dcat:dataset` only as a
   single dict; with a list (RDMO projects with several datasets, pyld compacts
   one-element lists to the bare node) it silently falls back — no dataset
   entities, no highlight targets. Extension: one `Dataset` entity per
   `dcat:dataset` (title, description, keywords, identifier,
   `edo:personalData`/`edo:sensitiveData`), distributions as `MediaObject`
   entities (`encodingFormat`, `contentUrl`, `edo:dataAccess`), root as
   collection with `hasPart`; sensor/observes-union, license, contact and
   funder remain. Normalize list/dict robustly (`_nodes`/`_texts`).
2. **Highlight marker as library.** `frontend/vue-frontend/src/lib/crateHighlight.ts`:
   marker property `https://w3id.org/edo/terms/editorHighlight` on the target
   entity (`withHighlight`), removal from all entities (`stripHighlights`);
   marker is transient — it never enters `currentCrate` and never the OCC commit.
3. **TheEditor as bridge.** Exposed `highlightEntity(entityId | null)` sends
   `UPDATE_CRATE` with the marker built from the clean `currentCrate.metadata`
   (UPDATE_CRATE overwrites conflicting local changes in NovaCrate — always
   build from the freshest clean document). `CRATE_CHANGED` ingest strips
   markers; identical documents (marker echo without real change) do not flag
   the OCC draft dirty.
4. **CCA workspace view.** `views/ProjectCcaView.vue` on `/projects/:pid/cca`:
   left pane datasets + distributions (clickable seeds, flags, keywords),
   right pane the embedded editor (`TheEditor embedded`). Click →
   `highlightEntity`; honest status chip (`highlighted in editor` / `no
   matching crate entity`). No columns/cells yet — this increment covers
   dataset-level seeds only.

## Acceptance Criteria
- [x] **Scenario:** Dataset selection highlights in the editor
	- **Given:** A synced project with ≥ 1 dataset and a derived crate
	- **When:** A dataset (or distribution) is selected in the CCA workspace
	- **Then:** The editor receives an `UPDATE_CRATE` with the marker on the matching entity (`@id`); NovaCrate confirms via `CRATE_CHANGED`
- [x] **Scenario:** The marker remains transient
	- **Given:** A highlight was sent
	- **When:** The crate is read via `GET /api/v1/projects/{pid}/crate`
	- **Then:** No `editorHighlight` marker is present in the graph; the OCC revision token is unchanged
- [x] **Scenario:** Several datasets exist
	- **Given:** An RDMO project with several `dcat:dataset` entries
	- **When:** The crate is derived
	- **Then:** One `Dataset` entity per dataset exists and is selectable
- [ ] **Scenario:** Column/cell level (out of scope of this increment)
	- **Given:** Column structures in the internal format
	- **When:** A column is selected
	- **Then:** The matching entity is highlighted — blocked, the internal format does not yet expose columns (socket-ux dependency, PLAN §4 #2)

## Technical Context & Resources
- **Frontend anchors:** `views/ProjectCcaView.vue` (new), `lib/crateHighlight.ts` (+ `crateHighlight.spec.ts`, 7 Vitest cases), `components/TheEditor.vue` (`highlightEntity`/`isReady` via `defineExpose`, marker stripping in `CRATE_CHANGED`), `router/index.ts` (`/projects/:pid/cca`, placeholder now only for `epe`).
- **socket-ux anchors:** `src/socket_ux/crate.py` (`build_crate` rewritten, `_nodes`/`_texts` normalization), `tests/test_crate.py` (per-dataset + multi-dataset tests).
- **Related:** [[UPL-001-optimistic-concurrency]] (OCC — the crate being highlighted is the OCC-protected resource), [[CF2-008-semantic-search]] (CCA surfaces), [[CF3-002-NovaCrate]] (NovaCrate round-trip), `docs/uplift/PLAN.md` Phase 3.
- **NovaCrate upstream (recommended follow-up):** `ENTITY_HOVERED`/`ENTITY_SELECTED` in `kit-data-manager/NovaCrate` (option (a)) — would enable editor→CCA highlighting in both directions. Not part of this increment (no upstream change available in interface v1).

## Activity Log / Notes
- *2026-11-23:* Karte aus der Option-(c)-Entscheidung erstellt. Ausgangslage
  verifiziert: CCA zeigt heute nur den Platzhalter; die abgeleiteten Crates
  enthalten keine Datensatz-Entitäten (5 Entitäten: Root, Metadaten,
  Generate-Action, Kontakt, Funder) — „CCA zeigt auch den Editor“ wird als
  Anforderung interpretiert und als Seed-View umgesetzt.
- *2026-11-23:* **Backend-Enabler umgesetzt** (socket-ux, `crate.py`):
  `build_crate` normalisiert `dcat:dataset` (Dict/Liste) und erzeugt je
  Datensatz eine `Dataset`-Entität mit Verteilungen als `MediaObject`
  (`encodingFormat`, `contentUrl`, `edo:dataAccess`), Flags
  `edo:personalData`/`edo:sensitiveData`, Keywords, Identifier; Root bekommt
  `hasPart`. Dabei zwei pyld-Stolpersteine behoben, die auch im alten Code
  lagen: ein-elementige Listen kommen als nackter Knoten an, und Iteration
  über ein Dict liefert die Schlüssel, nicht die Werte (`_nodes`/`_texts`).
  Determinismus bleibt: keine Zeitstempel, ro-crate-py-`datePublished` weiter
  entfernt. socket-ux pytest 71 bestanden (9 Crate-Tests, neu:
  `test_build_crate_per_dataset_entities`, `test_build_crate_multiple_datasets`).
  Live verifiziert nach Rebuild des Containers: abgeleitetes Crate enthält je
  Datensatz eine Entität mit `distribution`-Referenzen.
- *2026-11-23:* **Frontend umgesetzt** (vue-frontend, Branch `uplift`):
  `lib/crateHighlight.ts` (Marker-Bibliothek, 7 Unit-Tests),
  `TheEditor.vue` (`defineExpose({ highlightEntity, isReady })`, `UPDATE_CRATE`
  aus dem sauberen `currentCrate.metadata`, Marker-Stripping beim
  `CRATE_CHANGED`-Ingest), `views/ProjectCcaView.vue` (Seed-Liste + eingebetteter
  Editor, Live-Auffrischung der Werte bei `edo.sync.v1`), Router-Route
  `/projects/:pid/cca`. Live-Verifikation mit Playwright-Probe: Klick auf
  Datensatz/Verteilung → `UPDATE_CRATE` mit Marker → NovaCrate bestätigt mit
  `CRATE_CHANGED`, Marker im Echo wird beim Ingest entfernt; Server-Crate
  markerfrei (0 Marker), OCC-Token unverändert (`rev:2:sha256:3ad8…`); „unsaved
  edits“ bleibt aus; FEP-Crate-Tab unverändert funktionsfähig. `pnpm
  type-check` und 15 Vitest-Tests grün. **Abweichung zur Kartenplanung:** der
  Hervorhebungs-Marker ist bewusst eine rohe Zusatzeigenschaft im Crate-Dokument
  (NovaCrate rund-trippt unbekannte Eigenschaften), keine Änderung an NovaCrate.
  **Bekannte Grenze:** Interface v1 hat kein Hover/Selection-Event —
  Editor→CCA-Richtung bleibt offen, Option (a) (Upstream `ENTITY_HOVERED`/
  `ENTITY_SELECTED`) als empfohlenes Folgearbeitspaket vermerkt.
- *2026-11-23:* PLAN.md Phase 3 (vue-frontend) aktualisiert: erster Inkrement
  abgehakt, Spalten-/Zell-Ebene ausdrücklich offen (Blocker PLAN §4 #2).
