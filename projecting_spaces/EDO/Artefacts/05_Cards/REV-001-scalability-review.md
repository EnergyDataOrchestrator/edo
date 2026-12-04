---
id: High Level Wiederholung - Skalierbarkeitsanalyse & Lessons Learned
type: review
status: backlog
priority: high
assignee: "@me"
created: 2026-11-09
due: 25.06.2027
tags:
  - priority/republic
  - feado/12
---

## Business Context
> **As a** Researcher
> **I want to** Repeat all feasibility steps 01-11 with a high-level example (project proposal)
> **So that** I can validate scalability and draw lessons for productive operation

---

## Acceptance Criteria
- [ ] **Scenario:** High-level example completed across all steps
	- **Given:** The low-level workflow (Messreihe) is validated end-to-end
	- **When:** All steps 01-11 are repeated with a project-proposal example
	- **Then:** Differences are documented, scalability is analysed, and lessons learned are summarised

---

## Technical Context & Resources
- **Fragment:** [[12_High_Level_Wiederholung]]
- **Difference to low-level:** project proposal vs. measurement series; more elaborate DMP, multiple sensors, more data, multiple stakeholders
- **Deliverables:** Fully documented high-level run + low vs. high-level comparison + production recommendations

## Activity Log / Notes
- *2026-11-09:* Card created from feasibility study step 12. High-level run pending.
- *2026-11-23:* **Review pass 1 (this card's title deliverable, pre-high-level):** Skalierbarkeitsanalyse and Lessons Learned drawn from the fully validated low-level chain (Messreihe/Semantico, releases [[REL-001]]/[[REL-002]]) are recorded below. The high-level run itself (steps 1–11 with a Projektantrag) remains open — its findings will extend the comparison table.
- *2026-12-02:* Status → `on-hold`: pass-1 findings recorded; the high-level run (steps 1–11 with a Projektantrag) is planned, not started — re-activated when scheduled (due 25.06.2027).
- *2026-12-02:* Status → `backlog` (user decision): kept visible on the board's unscoped backlog rather than parked on-hold.
- *2026-11-23:* **Empfehlung 1 umgesetzt (regimo-core `b453c27`, v0.3.0, pushed):** deterministische Skolemisierung + per-Project-Graph-Updates.
  - `sync/skolemize.py`: jeder Blank Node wird zu `<project_iri>#b-<16-hex>` (SHA-256 der kanonischen Teilbaum-Signatur, rein inhaltsbasiert — rdflibs Zufalls-Labels sind irrelevant). Deterministisch über Parses, idempotent, identische azyklische Teilbäume vereinigen sich (existenzielle Semantik); zyklische Strukturen werfen `SkolemizationError` → Fallback auf Graph-Replace.
  - `lib/fuseki.py`: `upsert_project()`/`remove_project()` löschen die Triple-Closure eines Projekts (`DELETE { ?s ?p ?o } WHERE { ?s ?p ?o . FILTER ... }` — Jena erlaubt kein FILTER in `DELETE WHERE`) und laden neu; die Sensor-Closure wird beim Upsert mitgelöscht und vom frischen Artifact wieder hergestellt (geteilte Sensor-Definitionen bleiben beim Remove bewusst stehen).
  - Sync-Engine: Upsert-Pfad statt `replace_all` (Fallback bei unskolemisierten Artifacts, Skolemisierungs-Fehlern und Store-Fehlern); **Artifact-Drift-Erkennung** transformiert ein Projekt neu, dessen Artifact-Datei nicht mehr zum persistierten `graph_sha256` passt (Selbstheilung nach Store-Fehlern/Rollouts); `SyncState.full_replace_pending` hält fehlgeschlagene Runden persistent.
  - Events: `SyncEvent` trägt `plan_digest_sha256` + `graph_sha256`; der Runden-Heartbeat listet alle Projekte mit beiden Digests (`plans`) — Futter für das ADP-Digest-Badge ([[UPL-001-optimistic-concurrency]]).
  - Tests: 34 → 50 (Determinismus/Idempotenz/Merging/Zyklen, Upsert-Fallback, Drift, Pending-Replace, Closure-SPARQL). Live verifiziert: Fuseki `/projects` enthält 0 Blank Nodes, stabile `#b-`-IRIs; socket-ux `/values` liefert IRIs; Folgerunde ist ein echter No-Op.

---

## Skalierbarkeitsanalyse (low-level chain, v0.2.0 — verified state)

Measured/inspected on the tagged v0.2.0 code; each finding is grounded in the implementation:

| Component | Mechanism | Scales well to | Bottleneck at production scale |
|---|---|---|---|
| RDMO pull (`regimo_core/lib/rdmo.py`) | paginated list (page_size=100, follows `next`) + one maDMP render per project | hundreds of projects | 1 synchronous maDMP-render HTTP call per project **per round**, even unchanged (steady state = N+1 calls) |
| Change detection (`sync/engine.py`) | SHA-256 over canonical maDMP + SMS-extras bytes | any N | state file is a single JSON — concurrent engine runs are uncoordinated (no lock) |
| Fuseki write (`lib/fuseki.py replace_all`) | clear default graph + re-upload every artifact, self-healing on next round | dozens of projects | O(total triples) rewrite per change; per-project deletion unreliable because artifacts use **blank nodes** |
| Kafka bus | single broker, `edo.*` topics with 3 partitions, semantic headers (socket_id, ontology_uri, project_id, schema_id, timestamp, lineage) | dev/test load | no replication, no persistent storage — broker loss loses history |
| socket-ux bridge (`databus.py`) | per-topic ring buffers (deque maxlen=100), dedup by (topic, partition, offset) | UI liveness | in-memory only: restart wipes buffers; `_seen` dedup sets grow unbounded over long uptimes |
| UI | SSE + REST bridge through Vite proxy (dev) / socket-ux serving (prod) | single-user workstations | Vite dev server is dev-grade; production path (built assets via socket-ux) exists but is not the exercised default |
| Test/CI | 45 socket-ux + 34 core unit tests, opt-in live-broker test, vue-tsc/eslint/oxlint | current team | no CI pipeline; no Playwright e2e in automation; SHACL validation is manual, not in the sync loop |

**Net assessment:** the architecture is dimensioned correctly for the feasibility study (1–3 projects, single user). First real friction appears at ~10² projects (steady-state HTTP cost, whole-graph rewrite) and at operational uptime (ring buffers, no CI). Nothing blocks the high-level run; the fixes below are cheap if done before productive operation.

## Lessons learned (low-level run, worth carrying into the high-level run)

1. **Digest-stable state was the single best design decision** (CF1): "no changes" became verifiable in one line, and re-runs are idempotent — keep this pattern for any future pipeline stage.
2. **Semantic message headers paid off immediately**: the Bus drawer/live tracker (CF1-012) could filter and group messages with zero extra infrastructure because every event carries `schema_id`/`project_id`/`lineage` — direct feasibility evidence for [[CF2-008-semantic-search]] (semantic search over bus messages).
3. **Fix root causes, not symptoms** — the three expensive bugs of the cycle were all root-caused: invisible icons (missing font → bundled `mdi-svg`), resurfacing Weatherstation data (verify-stage replay graphs → `DROP SILENT`), stale drawer after SSE reconnect (refetch on reconnect).
4. **Unit-green ≠ visually correct**: the icon bug passed every test. The high-level run must include a browser-level check of every UI artefact (a Playwright e2e smoke test would mechanise this).
5. **Spec-level fallbacks beat data migrations**: the `hasContact` candidate-list fallback (CF2-007) fixed every DOI-imported project without touching stored data.
6. **No-demo-data policy (CF1-013)** exposed real empty-state gaps that fixtures had hidden — high-level run should therefore start with an *empty* RDMO and build up, not from a pre-seeded instance.

## Low vs. high level — what the repetition must exercise (predictions to verify)

| Aspect (per [[12_High_Level_Wiederholung]]) | Expectation for the high-level run |
|---|---|
| Mehrere Sensoren/Systeme (step 3/8) | the curated per-project SMS-extras directory (`device.json` + `property-*.json`) is a manual step today — with several sensors this becomes the first real bottleneck; automated SMS ingest will be needed |
| Detaillierter DMP (step 2) | cost/funding rendering exists, but maDMP Groups 5/6 mappings are open ([[CF1-008-maDMP-cost-mapping]]/[[CF1-009-maDMP-remaining-mapping]]) — a detailed DMP will hit them |
| Größeres RO Crate (step 9/10) | crate generation and NovaCrate round-trip are untested beyond a single small dataset |
| Mehrere Stakeholder | project memberships are not yet modelled in the internal format |

## Empfehlungen für Produktivbetrieb (preliminary, ordered by cost/benefit)

1. **Skolemize blank nodes** into stable project IRIs → enables per-project graph updates and removes the O(total) `replace_all` rewrite. — *Done 2026-11-23, see activity log.*
2. **Add a simple sync lock** (file lock or leader flag) before any second engine instance can exist.
3. **Bound the bridge `_seen` dedup sets** (evict with the buffer) — one-line fix for unbounded memory.
4. **Persist bus history** (compacted Kafka topic or DB sink) — ring buffers are UI-only; audit needs a durable record.
5. **Stand up CI** for the three suites + type-check/lint; add the live-broker test as a nightly.
6. **Fold SHACL validation into the sync loop** (validate artifacts before the per-project upsert).
7. Production Kafka: replication + persistent volumes; serve the UI as built assets from socket-ux.
