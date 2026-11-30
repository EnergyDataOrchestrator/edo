---

kanban-plugin: board

---

## 🗂️ EDO — Project Advancement Board



## Backlog

- [ ] [[Topic]] @{2026-12-31}
- [ ] [[CF1]] Access available source of Information @{2027-01-29}
- [ ] [[CF2]] Present information in suitable form to system subcomponents @{2027-04-16}
- [ ] [[CF3]] Present an easy way to edit metadata for the author @{2027-05-14}
- [ ] [[CF4]] Use programming interfaces of target platforms to publish and search metadata @{2027-06-11}
- [ ] [[12_High_Level_Wiederholung]] Auth Projekt (QDMP / Instanzen) — High Level Beispiel (Projektantrag) @{2027-07-09}
- [ ] Dissertation: RQ01 Epistemological Challenges in Interoperability
- [ ] Dissertation: RQ02 Standardisation Frameworks and Tacit Knowledge
- [ ] Dissertation: RQ03 The Erosion of Human Agency in Standardisation
- [ ] Dissertation: RQ04 FDOs, RO-Crates, and Reconciling Human Agency


## CF1 — Access Available Sources of Information

- [ ] [[CF1-002]] Implement the [[Databus]] within Pigeon / [[Search subject]] function
- [ ] [[CF1-008]] 06a — maDMP Kostenabbildung (Group 5, 18 `project/costs/**`) @{2027-01-08}
- [ ] [[CF1-009]] 06b — maDMP Restabbildung (Group 6, ~49 answered-but-unmapped values) @{2027-01-22}


## CF2 — Present Information in Suitable Form

- [ ] [[FEAT-001]] RDMO Questionary Install & Pigeon Catalog Toolchain (branch `feat/rdmo-questionary-install`)
- [ ] [[CF2-001]] Create a questionary for RDMO [[Pigeon questionar]]y @{2027-01-29}
  - [ ] [[CF2-001-T04]] Ground in Dublin-Core schema @{2026-12-29}
  - [ ] [[CF2-001-T05]] Scenario verification @{2027-02-12}
- [ ] [[CF2-0011]] Manage a workflow to add/update [[Questionar]]ies in [[RDMO]] @{2027-02-05}
  - [ ] [[CF2-0011-T04]] Automate add/update into `edo-infra` @{2027-02-05}
- [ ] [[CF2-002]] Create an internal data model [[maDMP-lightmodel]] for a project based on [[maDMP]] @{2027-02-12}
- [ ] [[CF2-0021]] Make the software ready for RAiD (Research Activity Identifier) @{2027-02-19}
- [ ] [[CF2-003]] 06 — Transformationen (DMP & SMS → internes Format) @{2027-03-05}
- [ ] [[CF2-004]] 07 — LinkML Map für Transformation ins interne Format @{2027-03-19}
- [ ] [[CF2-005]] 08 — Verknüpfung DMP & SMS @{2027-04-02}
- [ ] [[CF2-006]] 09 — Generierung RO Crate aus internem Format @{2027-04-16}
- [ ] [[CF2-008]] Databus — Semantische Suche & Gruppierung über Databus-Messages @{2027-01-14}


## CF3 — Easy Metadata Editing

- [ ] [[CF3-001]] Create and implement a [[Mapping]] procedure from [[Pigeon questionar]]y into [[maDMP-lightmodel]] @{2027-04-30}
- [ ] [[CF3-002]] 10 — NovaCrate: RO Crate laden, bearbeiten & Rücktransformation @{2027-05-14}


## CF4 — Publish & Search via Target Platforms

- [ ] [[CF4-001]] 11 — Veröffentlichung in Zielrepository (OEP) @{2027-05-28}
- [ ] [[CF4-002]] 11b — LinkML Map für OEP-Transformation @{2027-06-11}


## UI Uplift

- [ ] [[UPL-001]] UI Uplift — Optimistische Nebenläufigkeitskontrolle (Revision Tokens, If-Match/409, SSE-Invalidation) @{2027-01-15}
- [ ] [[UPL-002]] UI Uplift — RBAC — Rollen guest/fellow/steward/admin über alle Domains @{2027-02-12}
- [ ] [[UPL-003]] UI Uplift — CCA-Workbench — Datenseeds + NovaCrate-Highlight-Verknüpfung @{2027-02-12}
- [ ] [[UPL-004]] UI Uplift — CCA Spalten- & Zell-Ebene — Seeds, Eigentum & Review-Workflow @{2027-02-12}


## Sprint 1 (In Progress)

> **Sprint goal:** Finish [[FEAT-001]] — install & wire the Pigeon questionary into RDMO reproducibly (`2026-11-30 → 2026-12-04`). See [[Sprint 1 Planning]].

- [ ] [[CF2-001-T01]] Author Pigeon domain attributes @{2026-12-29}
- [ ] [[CF2-001-T02]] Author Pigeon option sets @{2026-12-29}
- [ ] [[CF2-001-T03]] Author Pigeon sections + catalog @{2026-12-29}
- [ ] [[CF2-0011-T01]] Automated catalog import (`import_pigeon.py`) @{2026-12-29}
- [ ] [[CF2-0011-T02]] Verify imported components @{2026-12-29}
- [ ] [[CF2-0011-T03]] Clean / replace `kit.edu` terms @{2027-01-22}


## Review & Feedback

- [ ] [[REV-001]] 12 — High Level Wiederholung: Skalierbarkeitsanalyse & Lessons Learned @{2027-06-25}
- [ ] Dissertation advisor review & feedback


## ✅ Done

- [x] [[CF1-004]] 02 — DMP Erstellung @{2026-11-20} @{2026-11-17}
- [x] [[CF1-001]] Implement the [[Databus]] as a separated Kafka-Broker @{2026-11-27} @{2026-11-18}
- [x] [[CF1-003]] 01 — Definition low level Beispiel (Messreihe) @{2026-11-20} @{2026-11-19}
- [x] [[CF1-005]] 03 — SMS Beschreibung @{2026-12-11} @{2026-11-19}
- [x] [[CF1-006]] 04 — Internes Format Beschreibung @{2026-12-18} @{2026-11-19}
- [x] [[CF1-010]] F7 — SMS Device-Properties vollständig exportieren (157–161) @{2027-02-05} @{2026-11-19}
- [x] [[CF1-007]] 05 — LinkML Beschreibung (DMP, SMS, internes Format) @{2027-01-15} @{2026-11-19}
- [x] [[CF2-007]] F1 — hasContact SHACL-Entscheidung @{2027-03-26} @{2026-11-23}
- [x] [[CF1-011]] edo-infra — Definitionen für das Infrastruktur-Script-Modul @{2026-11-22} @{2026-11-23}
- [x] [[CF1-012]] Databus — Kafka-Messages in der UI (Databus-Bridge in socket-ux) @{2026-12-17} @{2026-11-23}
- [x] [[CF1-013]] No demo data — graceful empty states (Weatherstation removal) @{2026-11-23} @{2026-11-23}
- [x] [[REL-001]] Release v0.1.0 — first verified end-to-end chain (tags in allen 6 Repos + CHANGELOGs) @{2026-11-23} @{2026-11-23}
- [x] [[REL-002]] Release v0.2.0 — observable bus (CF1-012) + no-demo-data UI (CF1-013) — follow-up verification run @{2026-11-23} @{2026-11-23}




%% kanban:settings
```
{"kanban-plugin":"board","list-collapse":[false,false,false,false,false,false,false,false]}
```
%%