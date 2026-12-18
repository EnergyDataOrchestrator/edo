# Machbarkeitstudie EDO — Realisationsstand (Status Report)

**Erstellt:** 2026-12-18, 21:40
**Basis:** Aktionsplan `../00_Index.md` (vom 2026-08-31) und die Fragmente `01`–`12`
**Berichtsumfang:** Abgleich jedes Studienschrifts mit dem Ist-Zustand des Repositories
`edo-fresh` (Stand: HEAD `63162f8` / infrastructure `2130e91` / core `efff88a` / schema/ontology `c51dad2`)

---

## Änderungen seit dem vorherigen Bericht (2026-12-07)

- **Fragment `02_DMP_Erstellung.md` korrigiert** (`63162f8`): Status auf
  ✅ Abgeschlossen gesetzt; Pipeline-Beschreibung an den tatsächlichen
  zweistufigen LinkML-Map-Lauf (`01_A01_answers_rdmo.json` → `Measurement_02.json`
  → `Measurement_02.dmp.json`), die realen Schema-/Mapping-Dateien und die
  Extraktionsregeln in `01_P01_S01_rdmo-answers-schema.yaml` angepasst; der
  offene Punkt Speicher-/Archivierungsstrategie bleibt vermerkt.
- **`core/docs/` in Themenordner reorganisiert** (`core` `796c4e2`, Parent-Bump
  `970b75e`): `semantic-web/` (Semantic-Web-Notizen + `kolloquium.pdf`),
  `regimo/` (inkl. `energy_research_pid_graph_schema_metadata_design.md`),
  `ic3k-2023/`, `design-science-research/`, `fair-digital-objects/`; die
  Pfad-Referenzen in `schema/ontology/CHANGELOG.md`,
  `schema/target_models/regimo/` und `Context Map.md` wurden nachgeführt.
- **`core/README.md`**: Mermaid-Sequenzdiagramm des `run_consuming_loop`-
  Kommunikationsmodells ergänzt (`core` `efff88a`, Parent-Bump `2d5c5fb`).
- **`projecting_spaces/EDO/Artefacts/03_Methods/`**: RDA-maDMP-1.2-Klassendiagramm
  als PlantUML-Quelle plus gerenderte SVG/PNG ergänzt (`7c3f665`).
- **Fragment-Status:** 02 ist nachgeführt; 06–10 tragen weiterhin veraltete
  „⏳ Ausstehend“-Marken (siehe Schlussbemerkung).

---

## Executive Summary

Die Machbarkeitstudie hat ein **funktionsfähiges End-to-End-System** hervorgebracht, das
weit über den ursprünglichen Plan hinausgewachsen ist. Die Kernkette der Studie —

> DMP (RDMO) + Sensor (SMS) → internes Format → RO-Crate → NovaCrate → Zielrepository

— ist bis einschließlich **NovaCrate (Schritt 10) realisiert und im Betrieb
verifiziert**; der Schritt 11 (Veröffentlichung im Zielrepository OEP) ist
**vorbereitet, aber nicht vollzogen**. Schritt 12 (High-Level-Wiederholung) ist
**teilweise** durchlaufen — nicht als geplanter Wiederholungslauf, sondern als
Nebenprodukt der Produktivisierung: 82 RDMO-Projekte (darunter Varianten-Familien
aus Publikations-Datensätzen) wurden Ende 2026 als regimo-Records transformiert und
in Fuseki persistiert.

Wesentliche Abweichungen vom Plan (alle dokumentiert und begründet):

1. Das „interne Format" ist zur **regimo-Interlingua** (`schema/target_models/regimo/`)
   geworden — nicht mehr ein Wegwerf-Zwischenformat, sondern das benannte
   Vokabular des Projekts (`edo:`-Terms, DCAT, FOAF, PROV, SOSA, SMS-CV).
2. Die Transformationen sind **vollständig deklarativ** (LinkML + linkml-map) —
   es gibt keine Transformationserkenntnisse mehr außerhalb von LinkML/linkml-map-Dateien
   (Nutzerentscheid 2026-12-04); der imperative SMS-Zweig wurde aus dem Schema-Korpus entfernt.
3. Die Quellebene wurde verallgemeinert: **pigeon** (kanonischer Fragebogen mit
   Varianten-Familien) → **RDMO-Standarddomäne** (Pivot) → **maDMP** → **regimo**.
4. Um das System herum entstand eine **Ereignisarchitektur** (Kafka-Bus, Core-Engine,
   Sockets, socket-ux, RBAC), die im Aktionsplan nicht vorkam.

---

## Schritt-für-Schrift-Abgleich

### Schritt 1 — Definition low level Beispiel ✅ (abgeschlossen, Fragment zutreffend)

Fragment: `01_Definition_low_level_Beispiel.md` (Status ✅)

| Studien-Soll | Ist-Zustand |
|---|---|
| Messreihen-Szenario „Weatherstation Q3-2026" | Realisiert als **Measurement_02**: RDMO-Projekt (Sensor PIDINST `21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8`, Lufttemperatur °C, 15-min-Sampling, 2026-07-01…09-30) |
| maDMP-Export aus RDMO | Realisiert — siehe Schritt 2 |
| Internes EDO-Format | Realisiert — siehe Schritte 4/5 (regimo-Interlingua) |
| RO-Crate | Realisiert — siehe Schritt 9 |
| OEP-Beschreibung (OEMetadata) | **Teilweise** — als pigeon-Variante `oep` umgesetzt (Fragebogen-Familie + `doi_mapping.yaml`), nicht als Publikationspfad (siehe Schritt 11) |

Aktuelle Artefakte: `testing/rdmo/project-measurement-02/`
(`Measurement_02.project.xml`, `Measurement_02-fresh-ui.json`,
`ground-truth-answers.json`), maDMP-Ausprägungen `testing/madmp/measurement_02/`.

**Abweichung:** Die im Fragment genannte RDMO-Instanz `localhost:8484` ist heute die
produktionsnahe Dev-Instanz unter `localhost:8000` (83 Projekte).

---

### Schritt 2 — DMP-Erstellung mit RDMO ✅ (vollständig, über Plan erfüllt)

Fragment: `02_DMP_Erstellung.md` (Status ✅ Abgeschlossen; am 2026-12-18 inhaltlich
an die tatsächliche Pipeline angepasst)

Realisiert und weit über das Studienszenario hinaus:

- **Laufende RDMO-Instanz** (`infrastructure/Servers/rdmo-app/`, Dev-Bring-up im
  README dokumentiert; 83 Projekte, Import via `testing/rdmo/seed_project.py`).
- **maDMP-Exporter** (`components/socket-rdmo/madmp-exporter/`): rendert aus
  RDMO-Antworten ein maDMP nach RDA maDMP 1.2 (EDO-Subset) — deklarativ über
  `madmp-export.mapping.yaml`, gemäß Karte CF1-004/CF2-002.
- **LinkML-Schema des EDO-maDMP-Subsets**: `schema/target_models/madmp/madmp-edo.yaml`
  (Klassen DMP, Project, Contact, Contributor, Cost, Funding, Dataset, Distribution,
  Identifier, License …).
- Das im Fragment beschriebene `answers_to_dmp.py` (linkml-map-Runner) ist in der
  Zwischenzeit zur **Transformation `answers__to__madmp`** verallgemeinert worden
  (RO-Crate-Artefakt `09_ROCrates/20261204-120717-answers__to__madmp/` belegt den
  Stand) und wird durch die geplante Transformation `rdmo__to__madmp`
  (`schema/transformations/rdmo__to__madmp/README.md`, Status: „to be authored")
  als Paritätspartner des Exporters abgelöst — die Paritätsentscheidung
  (Map ersetzt Exporter vs. parallel) ist noch offen.
- **Pigeon-Fragebogen**: statt eines beliebigen DMP-Fragebogens gibt es den
  kanonischen pigeon-Katalog mit Varianten-Familien (dublin-core, kit, zenodo,
  oep, workflow) unter `schema/source_models/pigeon/variants/`, installierbar über
  `components/socket-rdmo/rdmo-questionary` (RDMO-Questionary-Varianten, DOI-Drop-in).
- **Seed-Projekt**: `testing/rdmo/pigeon-seed/pigeon-seed.project.xml`
  (87 Werte, 4 Dataset-Sets: Semantico, zwei Zenodo-Publikationen, PV Measurement 02),
  importiert als RDMO-Projekt 16 — regenerierbar über `testing/rdmo/pigeon-seed/merge_examples.py`.

**Offen:** Speicher-/Archivierungsstrategie (Studien-Checkbox nie abgehakt), die
Transformation `rdmo__to__madmp` (Map statt/neben Exporter).

---

### Schritt 3 — SMS-Sensorbeschreibung ✅ (abgeschlossen; Datenbestand verlagert)

Fragment: `03_SMS_Beschreibung.md` (Status ✅)

- Sensor **Device 67** (KIT AtmoHub SMS) mit fünf Messgrößen
  (Lufttemperatur, Windgeschwindigkeit, Windrichtung, relative Feuchte,
  Luftdruck) ist maschinenlesbar beschrieben und im Repository konserviert:
  `projecting_spaces/EDO/Artefacts/07_Fragments/scripts/sms/`
  (`device-67.json` + vier Property-Dateien).
- PIDINST-Handle `21.11157/9b6cdfb9-…` bleibt das Instrumenten-PID;
  PIDINST/B2INST ist als **socket-instrument** angelegt (Komponente + Ontologie),
  Resolver steht noch aus (siehe „PID-Enrichment").
- Die dokumentierte Diskrepanz Messbereich (SMS-Eintrag −80…60 °C vs.
  Datenblatt −40…+80 °C) besteht in den konservierten Datensätzen fort.

**Abweichung:** Die SMS-**Transformation** wurde im Zuge der
DDD-Restructurierung (2026-12-04) aus dem Schema-Korpus entfernt
(Nutzerentscheid: keine Transformationserkenntnisse außerhalb LinkML/linkml-map;
der imperative SMS-Zweig von `agnostic_trip` ist deaktiviert). Die SMS-Datensätze
sind damit heute **Quellmaterial** (Fakten im regimo-Graphen über SOSA/SMS-CV),
nicht mehr ein aktiver Transformationspfad. Die Wiederanbindung der SMS als
eigene Quelle (linkml-map) ist ein offener Posten.

---

### Schritt 4 — Internes Format ✅ (abgeschlossen und productiviert)

Fragment: `04_Internes_Format_Beschreibung.md` (Status ✅)

- Spezifikation: `07_Fragments/internal-format-spec.md` (v0.2, Reviewer-
  Entscheidungen eingearbeitet: RDA-maDMP-Contributor-CV, IANA-Media-Types,
  JSON-LD-kompatibles JSON).
- Das Format lebt heute als **regimo-Interlingua**:
  `schema/target_models/regimo/regimo-schema.yaml` (+ `.json`, `.ttl`, `.md`,
  ERD `regimo-erd.mmd`). Vokabularprinzip wie geplant: Wiederverwendung von
  dcterms/dcat/foaf/prov/sosa/SMS-CV, neue `edo:`-URIs nur für EDO-Konzepte
  (u. a. Contribution, Cost, Funder, Sensor).
- Beide im Fragment dokumentierten Lücken wurden adressiert:
  Sampling-Intervall/Zeitfenster → RDMO-Katalogfragen (Gap-Register #16/#17),
  Dataset↔Sensor-Verknüpfung → Gap-Register #18 (interim: SMS-Geräte-PID),
  gebündelt in CF2-001 (pigeon-Katalog) / CF2-002.
- **Weiterentwicklung über die Studie hinaus:** das interne Format ist zur
  Aussagensprache des Systems geworden — *Statement* = Wissen in regimo-Terminologie,
  *Record* = persistiertes Statement; synchronisiert via
  `regimo-core sync` (core/src/regimo_core/sync/) in Fuseki TDB2 `/projects`.

---

### Schritt 5 — LinkML-Beschreibungen ✅ (abgeschlossen; Schemata gewandert)

Fragment: `05_LinkML_Beschreibung.md` (Status ✅)

| Studien-Deliverable | Heutiger Ort / Stand |
|---|---|
| maDMP-Schema | `schema/target_models/madmp/madmp-edo.yaml` (+ JSON-Schema und normalisierter Lift unter `schema/target_models/madmp/`) |
| SMS-Schema | **entfallen** als eigenständiges Schema (Transformation dissolved); SMS-Details fließen direkt in regimo (SOSA/SMS-CV). Die alte `sms-source-schema.yaml` wurde mit dem Ordner `sms__to__regimo` entfernt |
| Internes-Format-Schema | `schema/target_models/regimo/regimo-schema.yaml` (Klassen Project, Person, Contribution, Cost, Funding, Funder, Host, Organization, Dataset, Distribution, License, Identifier, Sensor …; URIs `https://w3id.org/edo/terms/`) |
| Modellentscheidungen | `07_Fragments/linkml-modelling-decisions.md` (IRI-Politik §2) + Schema-READMEs unter `schema/target_models/*/README.md` (Provenienz + Rekonstruktion) |

Die im Fragment verzeichnete Lektion (LinkML verwirft nicht definierte Top-Level-Slots
still) ist in den Schema-READMEs als Arbeitsnotiz erhalten geblieben.

---

### Schritt 6 — Transformationen ✅ (abgeschlossen — Fragment-Status „Ausstehend" ist veraltet)

Fragment: `06_Transformationen.md` (Status ⏳ — die Arbeit ist längst gemacht,
das Fragment wurde nie nachgeführt)

- Transformationsregeln DMP→intern: **regelwerk P1–P47** in
  `schema/transformations/patterns.md`, operiert durch
  `schema/transformations/madmp__to__regimo/map.linkml-map.yaml`.
- Datenkonvertierung/Edge Cases: dokumentiert je Regel im Map-File
  (z. B. mbox→`mailto:`-Cast mit Null-Durchgriff, Rolle-Freitext→RDA-CV per
  `case(...)`-Ausdruck, Kontakt-Fallback CF1-004, SHACL-Konflikt F1 bei
  fehlendem `edo:hasContact` — CF2-007).
- Verlorene Informationen: als „documented losses" im Trip-/Report-Mechanismus
  erfasst (`agnostic-trip-report.json`, Verifikationsstufe des CF2-004-Prototyps).
- **Produktivpfad:** `regimo-core sync` zieht maDMP-Dokumente vom
  madmp-exporter der laufenden RDMO-Instanz und transformiert sie über
  `fuseki_proto.agnostic_trip.transform` (core/src/regimo_core/sync/transform.py).
- **SMS→intern:** siehe Schritt 3 — Zweig deaktiviert, Wiederanbindung offen.

---

### Schritt 7 — LinkML Map ✅ (abgeschlossen — Fragment-Status veraltet)

Fragment: `07_LinkML_Map.md` (Status ⏳ — veraltet)

- **Map realisiert und im Betrieb**: `schema/transformations/madmp__to__regimo/map.linkml-map.yaml`
  (Klassenableitungen Project, Identifier, Cost, Person, Contribution, Dataset,
  Distribution, Funding, Funder, Host, License; Enum-Pass-throughs).
- Getestet/validiert auf drei Ebenen:
  1. **Prototyp-Verifikation** (`fuseki-proto agnostic-trip`): transform → store →
     dump → verify inkl. SHACL (`shapes/project-claim-shapes.ttl`), Artefakte unter
     `infrastructure/fuseki-proto/data/agnostic-trip/<timestamp>/`.
  2. **Sync-Produktivbetrieb**: `regimo-core sync --once` am 2026-12-06
     erstmals **alle 82 RDMO-Projekte** erfolgreich transformiert und als Records
     gespeichert (Fuseki `/projects`: 221 → **1098 Triples**), inkl. Pigeon-Seed
     (Projekt 16). Zwei Defekte mussten dafür behoben werden: veraltete
     Schema-Pfade in `fuseki_proto` (infrastructure `ae02eed`) und fehlende
     `Cost`-Klassenableitung in der Map (umbrella `e2de3ec`) — beide Belege, dass
     der End-to-End-Pfad real und regressionsempfindlich ist.
  3. **Testsuiten**: core 163 passed; Socket-Suiten 23 passed.
- Die Map-Seed-Methodik ist als Skill (`.agents/skills/linkml-map-seed/`)
  und via Transformationsspezifikations-Registry (CF2-012,
  `regimo_core` Transformation-Aggregat) verankert.
- **Nicht als linkml-map realisiert:** SMS→intern (siehe Schritt 3) und
  intern→OEP (siehe Schritt 11).

---

### Schritt 8 — Verknüpfung DMP + SMS ✅ (abgeschlossen — Fragment-Status veraltet)

Fragment: `08_Verknuempfung_DMP_SMS.md` (Status ⏳ — veraltet)

Beantwortung der Studienfragen mit Ist-Stand:

- **Wo?** Im internen Format, **bei der Transformation** — der Sensor wird als
  eigenständiger `Sensor`-Knoten (SOSA) in denselben Graphen serialisiert wie das
  Projekt (`agnostic_trip.transform`, SMS-Geräte-Basis-IRI), im Datenbestand der
  laufenden Pipeline über die Gap-Register-#18-Verknüpfung (SMS-Geräte-PID) am
  Dataset referenziert.
- **Wie?** Referenz über IRIs (Handle/PIDINST) + gemeinsamer Graph; keine Merge-Kopie.
- **Welche Metadaten?** Sensoridentität (PID), Messgrößen (SMS-CV URIs), Einheiten,
  DMP-Seite: Dataset-Titel/Deskriptoren, Distributionsformate (Media-Types).
- **Beispiel der verknüpften Instanz:** `07_Fragments/scripts/internal-format/linked-instance.example.json`
  (Weatherstation, Device 67, fünf Properties) — Delivarable der Karte CF2-005;
  Strategiedokument `07_Fragments/linkage-strategy.md`.
- **Bidirektional?** Einseitig verwirklicht (Dataset→Sensor-PID); die
  Gegenrichtung (Sensor→DMP) wäre Sache der socket-instrument-Enrichment-Runde.

---

### Schritt 9 — RO-Crate-Generierung ✅ (abgeschlossen, zwei Realisierungen)

Fragment: `09_Generierung_RO_Crate.md` (Status ⏳ — veraltet)

- **Batch-Generator (CF2-006):** `fuseki_proto/ro_crate.py`
  (`fuseki-proto crate generate`), auf Basis von `ro-crate-py` (pinned 0.16.0),
  erzeugt eine **selbstständige RO-Crate 1.1** aus der verknüpften internen Instanz
  (inkl. Validierungsbericht). Beispiel-Crate committed:
  `07_Fragments/scripts/ro-crate/cf2-006-weatherstation.crate/`
  (`ro-crate-metadata.json`, `validation-report.json`).
- **Interaktiver Pfad (CF3):** `socket-ux` bietet
  `GET /api/v1/projects/{pid}/crate` — ein **Metadaten-Crate** (Graph bleibt in der
  internen DB, `isBasedOn`-Referenz auf das Projekt), generiert on demand für den
  NovaCrate-Editor; Vue-Frontend (`frontend/vue-frontend/`) öffnet den NovaCrate-Iframe
  beim Projekt-Klick. Letzter Erweiterungszweig: CCA-Seed-View (Dataset-Entities im
  Crate + UPDATE_CRATE-Highlight).
- Zusätzliches Zeugnis des Studienstadiums: das
  `answers__to__madmp`-Provenance-RO-Crate unter
  `projecting_spaces/EDO/Artefacts/09_ROCrates/`.

---

### Schritt 10 — NovaCrate ⚠️ überwiegend realisiert (Roundtrip offen)

Fragment: `10_NovaCrate.md` (Status ⏳ — veraltet)

| Studienfrage | Ist-Stand |
|---|---|
| Import: Wie wird das Crate geladen? | **Realisiert** — NovaCrate als selbst gehosteter Dienst im Compose-Stack (`novacrate`, gebaut aus `kit-data-manager/NovaCrate#v1.14.2`, Port 3000, Iframe-Ursprung auf `localhost:5173` gebacken); Import über die socket-ux-Crate-URL im iframe (socket-ux README, Projekt-Drawer → NovaCrate) |
| Bearbeitung: Welche Änderungen möglich? | **Realisiert** — Bearbeitung des Metadaten-Crates im Editor; CCA-Seed-View zeigt Dataset-Entities und markiert UPDATE_CRATE |
| Export/Rückweg: Änderungen zurück ins interne Format/RDMO? | **Nicht realisiert** — es gibt keinen UPDATE_CRATE-Rückkanal vom Editor in Fuseki/RDMO; der Crate bleibt Metadaten-Sicht (`isBasedOn`), Persistierung der Edits offen |
| Roundtrip/Versionierung | **Offen** — keine Versionierung über Editor-Edits; Architektonisch vorgesehen über Bus-Events (`edo.*.v1`-Themen) und OCC-State (`occ.py` Revision-Tokens im socket-ux), aber nicht ausgebaut |

Bewertung: Anzeige + Bearbeitung im Editor funktionieren; der **Rücktrans-
formationsweg** (Studienkernfrage „Wie kommen die Änderungen zurück?") ist das
größte offene Einzelstück der Studie.

---

### Schritt 11 — Veröffentlichung OEP ❌ (nicht realisiert; Vorbereitung vorhanden)

Fragment: `11_Veroeffentlichung_OEP.md` (Status ⏳ — zutreffend, nichts vollzogen)

- **OEP-Anforderungen:** indirekt vorbereitet — die pigeon-Variante **oep**
  (`schema/source_models/pigeon/variants/oep/`: attributes/options/sections XML,
  `doi_mapping.yaml`, `rdmo_mapping.md`, JSON-Schema `schema.json`,
  `metadata_key_description.md`/`_details.md`, Badge-Audit-Skript) modelliert die
  OEP-/OEMetadata-Familie als Fragebogen — die „OEP-Beschreibung" des
  Low-Level-Beispiels existiert damit als **Antwortstruktur**, nicht als Deposit.
- **Transformation intern→OEP:** **fehlt** — keine `regimo__to__oep`-linkml-map,
  kein OEMetadata-Renderer, keine OEP-API-Anbindung (Authentifizierung unklar).
- **Testveröffentlichung/Screenshots:** nicht erfolgt.
- Architektonisch ist der Platz vorbereitet: socket-ux-K capabilities-Matrix
  enthält `depositPublish`; ein `socket-*` für Deposits ließe sich in das
  bestehende Bus-/Reaktionsmuster einreihen.

**Fazit:** Der letzte Meilenstein der Low-Level-Kette ist der am wenigsten
bearbeitete. Empfehlung: OEP als Ziel-Socket (deposit) mit
`regimo__to__oep`-linkml-map realisieren — Muster identisch mit den vier
PID-Sockets.

---

### Schritt 12 — High-Level-Wiederholung ⚠️ teilweise (informell erfüllt)

Fragment: `12_High_Level_Wiederholung.md` (Status ⏳)

- **Nicht** als geplanter Wiederholungslauf mit Projektantrag-Szenario durchgeführt.
- **Informell aber weit erfüllt:** die laufende Pipeline hat Ende 2026 **82
  Projekte** durch die Kette RDMO→maDMP→regimo transformiert und gespeichert —
  darunter **Varianten-Familien** (dublin-core/kit/oep/zenodo-Ausprägungen
  derselben Publikations-Datensätze: DOI-basierte Projekte, z. B.
  `10.1016/j.dib.2019.105084` in vier Varianten) und den Pigeon-Seed
  (Semantico + 2× Zenodo + PV Measurement 02). Das entspricht der
  Studienskala „mehrere Sensoren/Systeme, mehr Stakeholder" auf der
  DMP↔regimo-Ebene.
- **Nicht wiederholt:** die Schritte 9–11 für ein High-Level-Beispiel
  (größeres RO-Crate: nur Einzelfälle; NovaCrate-Roundtrip: generell offen;
  OEP: generell offen).
- **Skalierbarkeitsnachweis** liegt indirekt vor: eine Sync-Runde verarbeitet
  alle Projekte in ~25 s (82 Transforms inkl. Fuseki-Persistierung), die
  Fehlerbehandlung (skip + Warnung je Projekt) hat sich im
  Stale-Pfad-Vorfall als robust gezeigt.

---

## Was die Studie NICHT vorsah, aber inzwischen existiert

1. **pigeon → RDMO → maDMP → regimo-Kette** mit kanonischem Fragebogen und
   Varianten-Familien (`schema/source_models/pigeon/`, `schema/rdmo_model/`,
   `schema/target_models/`).
2. **Ereignisarchitektur**: Kafka-Bus (docker-compose: zookeeper/kafka/
   schema-registry), 6-Header-Nachrichtenvertrag, Themen-Registry
   (`edo.projects.v1`, `edo.sync.v1`, `edo.pid.request.v1`, `edo.pid.v1`),
   Core-Engine mit `run_consuming_loop` (Reaktionsmuster: Notification in →
   Socket-Aktion → Statements out).
3. **Socket-Landschaft**: socket-ux (Vue-Backend, RBAC-Matrix, SSE),
   socket-rdmo (steward-TUI, questionary-Verwaltung, madmp-exporter),
   socket-publication/publisher/founder/instrument (DOI/ORCID+ROR/ROR/PIDINST,
   Reaktionen verdrahtet, **Resolver noch `NotImplementedError`**).
4. **DDD-Ordnung des Repositories** (bounded contexts, ubiquitous language,
   Glossar in `projecting_spaces/EDO/Artefacts/02_Models/` und `schema/README.md`),
   Quellen-/Ziel-/Transformations-Taxonomie unter `schema/`.
5. **Semantic store**: Fuseki TDB2 mit 1098 Triples aus der ersten vollen
   Sync-Runde; SHACL-Formen und Verifikationsprotokoll.
6. **Forschungs-UI**: socket-ux-Metadaten-Crates für NovaCrate (CF3),
   RBAC (guest/steward/admin), Bus-Diagnostics-View.

---

## Offene Posten (konsolidiert, priorisiert)

| # | Posten | Studienbezug | Aufwandstendenz |
|---|---|---|---|
| 1 | **NovaCrate-Rückkanal** (UPDATE_CRATE → regimo-Records → ggf. RDMO) | Schritt 10 Kernfrage | mittel — Bus-Muster vorhanden, Persistierung fehlt |
| 2 | **OEP-Veröffentlichung** (regimo→OEMetadata-Map + Deposit-Socket) | Schritt 11 (komplett offen) | mittel — Muster der PID-Sockets wiederverwendbar |
| 3 | **PID-Resolver** (DataCite/ORCID/ROR/PIDINST) real statt `NotImplementedError` | erweitert Schritt 3/8 (Enrichment) | klein–mittel — `rdmo_steward/doi_plan.py`-Maschinerie wiederverwendbar; Seed-DOT `10.5445/IR/1000162908` als Testfall |
| 4 | **SMS-Wiederanbindung als deklarative Quelle** (sms linkml-map) | Schritte 3/6/7 | mittel — Datensätze konserviert, Muster vorhanden |
| 5 | **`rdmo__to__madmp`-Map** + Paritätsentscheidung gegen den Exporter | Schritt 2 | mittel — Gate für Transformation-Aggregat/`TransformationVerified` |
| 6 | **High-Level-Wiederholung als geplanter Lauf** (Projektantrag-Szenario) + Low/High-Vergleich | Schritt 12 | klein — Pipeline läuft bereits generisch |
| 7 | SHACL-Konflikt F1 (`hasContact` `sh:minCount 1`) klären | Schritt 6/7 (Edge Case) | klein |
| 8 | Speicher-/Archivierungsstrategie (Studien-Checkbox 2, nie abgehakt) | Schritt 2 | klein — Entscheidungsdokument |

---

## Verifikationsnachweise (Stichprobe)

- `regimo-core sync --once` (2026-12-06, nach Fix): `created: [14, 16]` bei
  Wiederholungslauf; Erstlauf: 82 Projekte neu angelegt, 0 skips.
- Fuseki `SELECT (COUNT(*) …)` auf `/projects`: **1098 Triples** (vorher 221).
- Compose-Stack: `edo-fresh-kafka-1`, `edo-fresh-zookeeper-1`,
  `edo-fresh-schema-registry-1`, `edo-fresh-socket-ux-1`, `edo-fresh-novacrate-1`
  up; `edo-fuseki-proto` up (healthy) — alle „Up 13 days" zum Berichtszeitpunkt.
- Tests: core 163 passed; socket reactions 23 passed (Stand 2026-12-06).
- Prototyp-Artefakte: `infrastructure/fuseki-proto/data/agnostic-trip/20261204-191356/`
  (`project-graph.ttl`, `agnostic-trip-report.json`).

---

## Schlussbewertung

**Die Machbarkeit ist bewiesen** — nicht als Laborprobe, sondern im
Produktivbetrieb einer Dev-Instanz: Fragebogen (pigeon-Varianten) → RDMO →
maDMP → regimo-Records → Fuseki → Abfrage via socket-ux → RO-Crate →
NovaCrate-Anzeige/Bearbeitung. Von den 12 Studienschriften sind **7 vollständig**
(1–8 mit Ausnahme des SMS-Transformationszweigs), **1 überwiegend** (10,
Roundtrip fehlt), **1 teilweise informell** (12), **1 nicht begonnen** (11)
realisiert. Der kritische Pfad zur vollständigen Erreichung der Studienziele
lautet: **NovaCrate-Rückkanal (10) → OEP-Deposit (11) → geplanter
High-Level-Lauf (12)**, flankiert von den PID-Resolvern als
Verknüpfungs-Enrichment (Vertiefung von 3/8).

---

*Bericht generiert aus dem Vault-Stand vom 2026-12-18; Quelldokumente unangetastet
lassen — dieser Report ersetzt keine Fragment-Statuspflege (die Fragmente
06–10 tragen weiterhin veraltete Statusmarken; deren Nachführung ist eigener Posten).*
