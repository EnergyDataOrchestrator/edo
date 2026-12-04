---
id: UI Uplift ● CCA Spalten- & Zell-Ebene — Seeds, Eigentum & Review-Workflow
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
  - regimo-ontology
---

## Business Context
> **As a** research fellow curating a dataset and a data steward confirming its semantics
> **I want to** bind the columns and categorical cell values of a dataset to ontology terms (target IRI, QUDT unit) and let the steward accept them
> **So that** the dataset becomes semantically grounded machine-actionably — the CCA bounded context of the spec — instead of stopping at dataset-level seeds

Follow-up to [[UPL-003-CCA-workbench]] (dataset-level seed view + NovaCrate highlight link). This card lifts the CCA workspace from dataset-level seeds to the **column & cell** level — the core responsibility of the CCA bounded context (`SPEC-bounded-contexts-and-ui.md` §CCA: column→`target_ontology_uri` + `qudt_unit_uri` + `confidence_score` + `review_status SUGGESTED/ACCEPTED/REJECTED`; cell→CV-IRI). It is also the planned resolution of the Phase-3 blocker `PLAN.md` §4 #2 (*"CCA contract: who owns the column/cell structure and the ontology term recommendation endpoint"*).

**Verified seed (2026-11-23):** the internal format already carries a **column structure for instrument-backed datasets**: `dcat:dataset → prov:wasGeneratedBy (sosa:Sensor) → sosa:observes` properties with `smscv:measuredQuantity`, `dcterms:title`, `edo:unit` and measuring ranges. The derived crate already emits each such property as a `sosa:ObservableProperty` entity (`components/socket-ux/src/socket_ux/crate.py`, `build_crate`) — column selections can therefore reuse the UPL-003 highlight mechanism with **existing crate entities**. For **non-instrument datasets** (e.g. the live literature-type projects) the graph contains **no column structure at all** — columns would come from actual data files (regimo/EDR territory).

---

## Plan (staged)

**Stage 1 — seeds from the internal format (no backend contract needed).**
- Extend `ProjectCcaView.vue` to the three-pane workbench: dataset list | column binding table | term inspector. Columns per dataset: for instrument-backed datasets, one row per `sosa:observes` property (name, measured quantity, unit, measuring range) — with an honest empty state otherwise ("no column structure known — comes from the data file", CF1-013).
- Reuse the UPL-003 highlight link: selecting a column highlights the matching `sosa:ObservableProperty` entity that `build_crate` already puts into the crate.
- Cell level is **not** part of Stage 1: no cell values exist in the graph.

**Stage 2 — real data-file columns (contract decision, see below).**
- Decide the owner of the column structure, extend the internal-format LinkML schema (`projecting_spaces/EDO/Artefacts/07_Fragments/scripts/linkml/05_P05_S05_internal-format-schema.yaml`) accordingly, and sync it through regimo-core into the graph.
- Cells (distinct categorical values → CV terms) follow the same ingestion decision.

**Stage 3 — recommendation + review workflow (backend work).**
- Ontology term recommendation: OHS-style search endpoint in socket-ux backed by regimo-ontology (search over labels/definitions of the ontology + CVs); `confidence_score` presentation.
- Review workflow with UPL-002 capabilities: fellow drafts annotations (`SUGGESTED`), steward accepts (`ACCEPTED`)/rejects (`REJECTED`); draft annotations stored via the UPL-001 OCC pattern (revision tokens, If-Match/409); commits publish `edo.cca.v1` events (topic not yet published by any socket — backend work).

## Decision Proposal — Column-Structure Ownership (Stage 2)

*Status: proposed 2026-11-23.* Grounded in the verified state: the graph has seeds only for instrument-backed datasets; nothing else knows about columns.

| Option | Mechanism | Fits regimo/EDR? | Effort | Consequence |
|---|---|---|---|---|
| **A — regimo publishes column metadata** | At publish time (UC1/UC2), regimo extracts CSV headers (+ dtype/unit hints) and writes them into the internal-format graph; socket-ux only reads | ✅ single writer, provenance for free (the publisher knows the file) | Medium — schema extension + regimo change | Columns exist in the graph for every published dataset; annotation is offline/async |
| **B — socket-ux reads files on demand** | socket-ux opens the distribution's `contentUrl` and sniffs headers at request time | ⚠️ duplicate responsibility, I/O at request time, no provenance of *who* derived the columns | Low initially, drifts later | Fast demo, but a second implementation of "what is a column" |
| **C — annotation UI without file access** | Stay with Stage-1 seeds; humans enter columns manually as drafts | ✅ no pipeline change | Minimal | Not scalable, but unblocks the review workflow immediately |

**Recommendation: staged — C immediately inside Stage 1/3, A as the target for Stage 2.** C keeps the fellow/steward review workflow unblocked while the regimo ingestion is built; A is the only option that keeps one owner of the column structure and gains provenance for free. B is rejected as a standalone (second source of truth), but its header-sniffing logic can be reused inside regimo when A is implemented.

---

## Acceptance Criteria
- [~] **Scenario:** Instrument-backed dataset shows its columns
	- **Given:** A synced project whose dataset is backed by an SMS sensor with `sosa:observes` properties
	- **When:** The CCA workspace is opened
	- **Then:** One column row per observable property (name, measured quantity, unit, range) is displayed and selecting it highlights the `sosa:ObservableProperty` entity in the editor
	  *(implemented + unit-tested against the committed `linked-instance.example.json` serialization — 10 Vitest cases; live verification pending an instrument-backed project, none is synced since CF1-013 removed the demo project)*
- [x] **Scenario:** Non-instrument dataset is honest
	- **Given:** A dataset without sensor lineage (e.g. literature datasets)
	- **When:** The CCA workspace is opened
	- **Then:** The column pane shows the empty state "no column structure known — comes from the data file" without fabricated data
- [ ] **Scenario:** Draft annotation (Stage 3)
	- **Given:** Role `fellow` and a dataset with columns
	- **When:** A column is annotated with an ontology term
	- **Then:** The annotation is stored as `SUGGESTED` via the OCC pattern (If-Match), and a `steward` can move it to `ACCEPTED`/`REJECTED`; every committed annotation state emits `edo.cca.v1`
	  *(UI-side only: the accepted candidate is held as a local SUGGESTED draft in the workbench; OCC storage and review arrive with UPL-001/002)*
- [~] **Scenario:** Term recommendation (Stage 3)
	- **Given:** A column name is being annotated
	- **When:** The term picker is used
	- **Then:** An OHS-style search endpoint (socket-ux, backed by regimo-ontology) returns ranked candidates with labels/definitions
	  *(implemented: `GET /api/v1/ontology/terms` + batch `POST /api/v1/cca/recommendations` over the Fuseki project graphs with deterministic lexical ranking; candidates may be empty — the vocabulary pool in the graph is still minimal, regimo-ontology remains a stub)*
- [x] **Scenario:** Column-structure ownership decided
	- **Given:** The decision proposal above
	- **When:** It is accepted
	- **Then:** The internal-format schema change (if any) is specified in this card before implementation

## Technical Context & Resources
- **Frontend anchors:** `views/ProjectCcaView.vue` (two-pane today → three-pane workbench), `lib/crateHighlight.ts` + `TheEditor.vue` (`highlightEntity`, reused unchanged), `lib/capabilities.ts` + `lib/occ.ts` (Stage 3 gating + storage).
- **socket-ux anchors:** `crate.py` (ObservableProperty entities already present), future `ontology.py` search endpoint (Stage 3), annotation storage resource + revision tokens (Stage 3).
- **Schema:** `projecting_spaces/EDO/Artefacts/07_Fragments/scripts/linkml/05_P05_S05_internal-format-schema.yaml` (Stage 2 extension); trafo rules `schema/transformations/` (new SMS/DMP rules if needed).
- **Related:** [[UPL-003-CCA-workbench]] (seed view + highlight mechanism), [[UPL-001-optimistic-concurrency]] (OCC — annotation writes), [[UPL-002-RBAC]] (fellow/steward review capabilities), [[CF2-008-semantic-search]] (CCA surfaces), [[CF2-005-DMP-SMS-linkage]] (DMP-SMS link, source of the seeds), `frontend/vue-frontend/docs/uplift/PLAN.md` Phase 3 + §4 #2, spec §CCA.

## Activity Log / Notes
- *2026-11-23:* Karte aus der UPL-003-Nachbereitung erstellt („CCA column/cell increment once
  socket-ux exposes column structures"). Ausgangslage verifiziert: das interne Format trägt
  Spalten-Samen für instrumentenbasierte Datensätze (`sosa:observes` mit
  `smscv:measuredQuantity`, `dcterms:title`, `edo:unit`, Messbereichen); `build_crate`
  legt jede beobachtbare Eigenschaft bereits als `sosa:ObservableProperty`-Entität ins
  Crate — die Spalten-Auswahl kann den UPL-003-Highlight-Mechanismus unverändert nutzen.
  Für nicht-instrumentenbasierte Datensätze existiert **keine** Spaltenstruktur im Graph
  (Kandidat: Datendateien, regimo/EDR-Territorium) — die Karte bleibt daran ehrlich
  (CF1-013). Entscheidungsantrag zum Eigentum der Spaltenstruktur (Stage 2) entworfen:
  A — regimo publiziert Spaltenmetadaten beim Publish (empfohlen als Ziel, eine einzige
  Wahrheitsquelle + Provenienz gratis), B — socket-ux liest Dateien on demand (abgelehnt
  als eigenständige Lösung: zweite Quelle der Wahrheit), C — manuelle Drafts ohne
  Dateizugriff (sofort als Überbrückung). Empfehlung gestaffelt: C → A; B nur als
  wiederverwendbare Header-Sniffing-Logik innerhalb von regimo. Stage 3 (Empfehlungs-
  Endpoint, Review-Workflow, `edo.cca.v1`) bewusst als Backend-Arbeit markiert.
  Status: **proposed** — wartet auf Freigabe.
- *2026-11-23:* **Stage 1 umgesetzt** (vue-frontend, Branch `uplift`, Commit
  `171f3c7`): `lib/ccaColumns.ts` — Spalten-Samen aus dem internen Format
  (Sensor-Lineage `prov:wasGeneratedBy` → `sosa:observes` plus
  Datensatz-level `sosa:observes`, dedupliziert nach Measured-Quantity;
  Titel, `smscv:measuredQuantity`, `edo:unit`, Messbereich, Sampling-Media,
  Sensor-Titel) mit der pyld-Bare-Node-Normalisierung; dazu
  `findObservablePropertyEntity()` — Zuordnung Spalte → Crate-Entität
  (`sosa:ObservableProperty` über die expandierte SMS-CV-IRI, Fallback über
  den Namen), sodass der UPL-003-Highlight-Mechanismus unverändert genutzt
  wird. `ProjectCcaView.vue` ist jetzt ein Drei-Scheiben-Workbench: Datensätze
  | Spalten-Tabelle + Term-Inspector (Measured Quantity, Unit, Messbereich,
  Sampling Media, Sensor, Annotation-Status „not yet annotated — Stage 3“) |
  eingebetteter Editor; Kopf-Chips zählen Datensätze · Verteilungen · Spalten;
  Spalten-Auswahl hebt die passende Observable-Property-Entität hervor, ohne
  Crate-Entität wird ehrlich gemeldet („no matching crate entity“) und der
  Marker sauber zurückgesetzt. Ehrlicher Leerzustand für nicht-instrumenten-
  basierte Datensätze („no column structure known — … columns come from the
  data file once regimo publishes them“), Zell-Ebene ausdrücklich offen
  (Stage 2/3). Verifikation: `pnpm type-check` grün, 25 Vitest-Tests (10 neu
  in `ccaColumns.spec.ts`, Fixture-Serialisierung exakt wie
  `linked-instance.example.json`), Lint grün; Live-Probe gegen das
  Semantico-Projekt (nicht-instrumentenbasiert): drei Scheiben, Chips
  „2 datasets · 4 distributions · 0 columns“, ehrlicher Leerzustand sichtbar.
  **Grenze:** die Live-Verifikation des instrumentenbasierten Pfads (Highlight
  einer Observable Property im Editor) steht aus, seit CF1-013 das Demo-
  Projekt entfernt hat — AC 1 bleibt deshalb offen und ist im Test
  gegen die Fixture-Serialisierung abgedeckt. PLAN.md Phase 3 aktualisiert
  (Dataset/column navigator 🟡 Stage 1, Term-Picker → Stage 3).
- *2026-11-23:* **Stage 3 (Teil 1) umgesetzt — Empfehlungs-Endpoints in socket-ux**
  (Commit `07c6f06` im edo-Repo): `components/socket-ux/src/socket_ux/ontology.py` —
  SPARQL-SELECT über Fuseki `/projects` (Labels: `rdfs:label`, `skos:prefLabel/altLabel`,
  `dcterms:title`; Beschreibungen: `rdfs:comment`, `skos:definition`, `dcterms:description`),
  SPARQL-Substring-Prefilter (`CONTAINS(LCASE(STR(?label)), …)`, LIMIT 200) plus
  deterministisches clientseitiges Ranking (`score_label`: exakt 300 > alle Tokens an
  Wortgrenze 240 > beginnt-mit 200 > Teil-Tokens 120+ > Substring 60;
  `confidence_score` = score/300, gekappt bei 1,0). `recommend_for_columns()`: pro Spalte
  Strategien Vollname → einzelne Tokens → (falls leer) erster Nicht-Proxy-Samplewert,
  merge dedupliziert nach IRI. Endpoints: `GET /api/v1/ontology/terms?q=&limit=` und
  Batch-`POST /api/v1/cca/recommendations` (Body `columns[{name, sample_values?}]`,
  Limit 1–50), beide 502 bei Fuseki-Fehler; 9 neue Tests (79 insgesamt), live gegen
  Fuseki :3031 verifiziert. **Ehrliche Leerheit (CF1-013):** der Graph trägt fast kein
  Vokabular — `regimo-ontology` ist ein Stub, Kandidaten können legitim leer sein;
  der Pool wächst mit Stage 2 / dem Ontologie-Ausbau.
- *2026-11-23:* **Stage 3 (Teil 2) umgesetzt — CSV-Spalten + Empfehlungs-UI im
  CCA-Workbench** (vue-frontend, Branch `uplift`, Commit `0c6bb30`). Entscheidung
  Option C umgesetzt: der Fellow lädt eine lokale CSV-Datei („Add CSV columns“,
  versteckter File-Input, nur bei gewähltem Datensatz aktiv); die Datei verlässt den
  Browser nie — `lib/csvColumns.ts` parst Headerzeile plus bis zu 5 Beispielwerte pro
  Spalte (Quotes, escaped Quotes, Newlines in Quotes, CRLF, BOM, Frühabbruch wenn
  alle Spalten voll), 7 Vitest-Tests. CSV-Spalten erscheinen als lokale Draft-Spalten
  unterhalb der Graph-Spalten (Chip „csv“, Dateiname, Annotation-Chip), auch für
  nicht-instrumentenbasierte Datensätze — der ehrliche Leerzustand verweist jetzt
  zusätzlich auf den CSV-Import. Term-Inspector: für jede gewählte Spalte (Graph
  oder CSV) „Recommend terms“ (Batch-Endpoint mit Name + Samplewerten) oder
  Freitext-Suche (`searchTerms`); Kandidatenliste mit Label, IRI, RDF-Typen und
  Konfidenz; Klick setzt die Annotation als **lokales SUGGESTED-Draft**
  (Graph-Spalten keyed `<datasetId>|<columnKey>`, CSV-Drafts direkt am Objekt) —
  Persistenz/Review kommen mit UPL-001/002. CSV-Spalten heben nichts im Editor
  hervor (kein Crate-Entity — ehrlich gemeldet). Verifikation: `pnpm type-check`
  grün (zuvor `noUncheckedIndexedAccess`-Fehler in `csvColumns.ts`/`.spec.ts`
  behoben), 32 Vitest-Tests, Lint grün; socket-ux-Container neu gebaut
  (`docker compose up -d --build socket-ux`) und beide Endpoints live geprüft
  (`q=power` → Datensatz-Titel des PV-Projekts 0.8; Batch-Empfehlung für
  `active_power` liefert Kandidaten). Fuseki war zwischenzeitlich gestoppt und
  wurde via `fuseki-proto start` neu gestartet (166 Tripel intakt).
- *2026-11-23:* **Instrument-PIDInst im CCA-Workbench (Stage 3, Teilergebnis; vue-frontend
  `uplift` `4cd5796`).** Fellow/Steward können einem Projekt jetzt eine dauerhafte
  Instrument-Kennung (PIDInst) zuweisen. **Design-Entscheidung:** der PIDInst lebt im
  **committed RO-Crate** (UPL-001 Entscheidung (a), benannter Fuseki-Graph
  `urn:edo:crate:<pid>`) — nicht im Pivot-Graphen (sync-owned, würde von regimo-core
  überschrieben) und nicht in SMS-Curated-Records (keine SMS-Daten vorhanden; Projekte
  #15–17 sind DOI-/Datapackage-Projekte ohne Instrumentierung). Begründung: überlebt
  Syncs, publikationsseitig relevant (FEP), nutzt den bestehenden OCC-Commit-Pfad
  (`editCrate`, If-Match/409) wieder. **Crate-Repräsentation:** die `identifier`-Property
  der `sosa:Sensor`-Entität (abgeleitete Crate-Konvention aus `crate.py` S5/S6:
  `identifier = pid ?? Entity-Key`); fehlt keine Sensor-Entität, wird `#instrument`
  erzeugt (`@type: sosa:Sensor`, Name default „Instrument“). Keine erfundene
  Vokabular-IRI. **Fallback-Heuristik:** `identifier === entity["@id"]` ⇒ gemeldet als
  `pid: null` (kein echter PID eingetragen) — ehrlicher Zustand statt fabrizierter IDs.
  **Implementierung:** neu `lib/pidinst.ts` (`findInstrument(doc)` → erste
  `sosa:Sensor`-Entität `{id, name, pid}`, `setInstrumentPid(doc, {pid, name?})` —
  immutable Update, `#instrument`-Anlage bei Bedarf); 9 Vitest-Tests in
  `pidinst.spec.ts`. **UI in `ProjectCcaView.vue`** (Scheibe 1, Abschnitt „Instrument
  (PIDInst)“): ehrlicher Zustand bei fehlendem Crate, Name- und PID-Anzeige, Hinweis
  „No PID recorded yet“, Add/Edit-Button an `can("editCrate")` gekoppelt; Dialog
  (PID Pflichtfeld, Name optional, „Save & commit“) führt `setInstrumentPid` →
  `setCurrentCrate` → `crateOcc.noteEdited(pid)` → `commitCurrentCrate()` aus — der
  Commit teilt sich den Crate-Draft mit dem eingebetteten NovaCrate-Editor
  (TheEditor-`activeCrate`-Watcher lädt nach, CRATE_CHANGED-Echo mit
  Equality-Guard gegen Loops). Ergebnisbehandlung: committed (Token-Übernahme,
  `source="committed"`, Erfolgsmeldung), Conflict (Dialog schließt, Verweis auf den
  sich automatisch öffnenden TheEditor-Conflict-Dialog — dessen „keep my version“
  committet denselben Draft inkl. pidinst), forbidden, failed. **Verifikation:**
  `pnpm type-check` grün, 41 Vitest-Tests, Lint grün; Live-Round-Trip gegen den Stack
  (setzen → Commit → entfernen → Commit) im Zuge der UPL-001-Fehlerbehebung
  (POST→PUT) bestätigt Replace-Semantik und sauberen Endzustand
  (committed ≡ abgeleitet, kein `#instrument` mehr im Graphen). **Offen:** der
  Fallback `identifier === Entity-Key` deckt auch den Fall „Sensor existiert mit
  Key-identifier aus der Ableitung“ ab — ein späterer echter PID überschreibt ihn
  transparent.
- *2026-11-23:* **Ehrlicher Leerzustand PIDInst-bewusst gemacht** (vue-frontend `uplift`
  `c79cf59`): Nutzerfeedback — der Leerzustand „No column structure known“ erschien,
  obwohl eine PIDInst committed war (Verwechslungsgefahr: PIDInst ≠ Spaltenstruktur).
  Der Leerzustand nennt jetzt das im Crate eingetragene Instrument (Name + PIDInst)
  und stellt klar, dass eine PIDInst das Instrument identifiziert, aber keine
  Observable Properties erzeugt; der Rest des Hinweises (Spalten kommen mit der
  Datendatei bzw. dem CSV-Import) bleibt unverändert. Live gegen Fuseki verifiziert:
  `#instrument` „Weather Station" mit Handle-PID sitzt im Graphen
  `urn:edo:crate:<pid>`, keine `sosa:observes`-Tripel — Leerzustand korrekt.
  `pnpm type-check`, 41 Vitest-Tests, Lint grün.
- *2026-11-23:* **Stage 2, Entscheidung A implementiert — der Data-File-Publisher
  besitzt die Spaltenstruktur.** Neuer Transformationskatalog **C1–C6**
  (`columns-to-internal.linkml-map.yaml`, Schema `05_P05_S05_columns-schema.yaml`):
  OEMetadata-`schema.fields` werden als W3C-CSVW-`csvw:Column`-Knoten
  (`csvw:name`, `csvw:datatype`, `edo:unit` als String, `dcterms:description`,
  `edo:nullable`) per `edo:hasColumn` an das maDMP-Dataset gehängt. **C6
  (Join-Strategie, tool-seitig):** Manifest-Eintrag → maDMP-Dataset nach
  Priorität `dataset_id` → `dataset_title` → Order-Fallback (nur wenn das
  Manifest alle Datasets abdeckt, mit Warnung); nicht zuordenbare Einträge
  werden mit Warnung übersprungen (CF1-013, keine fabrizierten Daten).
  **regimo-core:** `SyncEngine` lädt `data/regimo-core/columns/<pid>/columns.json`
  (`--columns-extras-dir`, `REGIMO_COLUMNS_EXTRAS`), übergibt die Datasets an
  `transform_madmp`, und das Manifest geht in den Change-Digest ein
  (Manifest-Änderung → Re-Transformation; 51 Pytest-Tests, neuer Test
  `test_columns_extras_are_passed_to_the_transform`; arities werden per
  `inspect.signature` erkannt statt TypeError-Fallback — der maskierte interne
  Fehler von Test-Doubles war die Ursache für einen stillen Skip).
  **Fuseki-proto:** `agnostic_trip transform/verify` nimmt `--columns`/
  `--columns-map`; Schema-Erweiterung `Column`/`has_column` (csvw-Prefix in
  TTL- und SPARQL-Präfixen; SHACL unberührt — keine `sh:closed`).
  **edo-infra:** `create-project-from-datapackage` schreibt das Manifest beim
  Anlegen automatisch (`--columns-out`, default
  `data/regimo-core/columns`, `--skip-columns-manifest`); neuer Befehl
  `edo-infra write-columns-manifest --datapackage … --project-id <pk>` für
  bestehende Projekte (PV-Fixtur, Projekt 20, 3 Spalten: id/bigint,
  datetime/timestamp, active_power/float/KW). **socket-ux:** `csvw`-Prefix in
  `INTERNAL_CONTEXT` (Kompaktierung der Spaltenknoten für die values-Antwort);
  Docker-Image neu gebaut. **vue-frontend (`uplift`):** `ccaColumns.ts` parst
  `edo:hasColumn` → `CcaColumn` mit `origin: "sensor" | "datafile"`,
  `datatype`, `description`, `nullable`; die Workbench zeigt Data-File-Spalten
  mit „data file“-Chip, Datentyp und Beschreibung neben den Sensor-Spalten;
  der ehrliche Leerzustand nennt jetzt beide Quellen (Sensor-Lineage und
  `edo:hasColumn`) und den Re-Transform-Weg über das Manifest. **Verifikation
  live:** Transform offline (madmp-11 + Test-Manifest → `csvw:Column`-Knoten im
  Turtle), Sync gegen den Stack (`updated: [20]`, SPARQL-Zählung
  `edo:hasColumn` = 3), socket-ux values-Antwort liefert die drei Spalten
  kompakt (`csvw:name`/`csvw:datatype`/`edo:unit`), Digest-Verhalten
  (Manifest-Änderung → Re-Transform, unverändert → no-op). **Stolperstein:** ein
  alter `regimo-core sync --loop`-Prozess (vor dem Feature gestartet, ohne
  `REGIMO_COLUMNS_EXTRAS`) hat die Spalten jede Runde wieder weggeschrieben
  (3→0-Flattern); Loop beendet, nach Neustart mit aktueller Env stabil.
  **Backport:** Schema, Columns-Schema, Map und patterns.md (inkl. der bereits
  im Tool-Stand vorhandenen P43–P47-Funding-Regeln) tool → `projecting_spaces`
  kopiert. `pnpm type-check`, 44 Vitest-Tests, Lint grün; 51 Pytest (core),
  80 Pytest (socket-ux).
