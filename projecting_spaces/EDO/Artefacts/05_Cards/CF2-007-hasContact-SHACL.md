---
id: hasContact SHACL-Entscheidung (F1) — Shape relaxieren vs. Kontakt in Export garantieren
type: user-story
epic: "[[CF2]]"
status: done
priority: high
assignee: "@me"
created: 2026-11-19
due: 26.03.2027
tags:
  - feado/06
  - cf2-003/finding-F1
---

## Business Context
> **As a** System architect
> **I want to** make the EDO Project claim SHACL conformance hold for real maDMP exports
> **So that** the transformation (CF2-003/CF2-004) passes the SHACL gate without requiring data that the source does not carry

---

## Acceptance Criteria
- [x] **Scenario:** hasContact conformance decided and consistent
	- **Given:** `edo:ProjectShape` demands ≥ 1 `edo:hasContact` (`sh:minCount 1`), but the maDMP export for project "Measurement_02" carries no `contact`
	- **When:** One of the decision options is implemented and propagated to all consumers that mirror the shape
	- **Then:** The SHACL stage passes (F1 closed) and the consistent choice is reflected in the shape, the internal-format spec, and `trip.py`/`agnostic_trip.py` if needed

---

## Decision options (choose one)
1. **Relax the shape** — set `sh:minCount 0` on `edo:hasContact` (contact optional, faithful P6 "omit"). Touches `shapes/project-claim-shapes.ttl` and the spec §3.2 / ERD.
2. **Guarantee contact in the (RDMO) export** — require a contact in the RDMO project; makes the source carry the data. Higher data-entry burden; may not hold for all projects.
3. **Derive a contact from a contributor** — fall back to the first contributor (or a `Contact Person`-type contribution) when `contact` is absent; synthesises a value rather than a faithful mapping.

**Decision (2026-11-23): option 2, realised as a candidate-list fallback in the exporter** — the maDMP export mapping's contact spec accepts a list of candidate base attributes (`project/data_management`, then `project/coordination`) and uses the first that answers. Projects created from a DOI without a dedicated DMP-contact question therefore still carry a contact (verified for project #11 → "Mohamed Anis Koubaa"). The shape stays at `sh:minCount 1`; faithful omission is retained only when **no** candidate answers (such projects would still trip F1 — accepted residual, see activity log).

> Open question to weigh: RO-Crate / OEP consumers may require a contact for their own validation — if so, "relax" only defers the problem to the downstream targets (see CF4-001).

---

## Technical Context & Resources
- **Origin:** finding **F1** in `scripts/trafos/README.md` §6 (the single remaining SHACL violation in CF2-003/CF2-004).
- **Shape:** `scripts/fuseki-proto/shapes/project-claim-shapes.ttl` — `edo:ProjectShape`, `sh:path edo:hasContact`, `sh:minCount 1` (with description "Claim: a conformant project record…").
- **Behaviour today:** catalogue P6 → omitted when absent (faithful mapping); `trip.py`/`agnostic_trip.py` follow P6.
- **Spec:** `scripts/internal-format/04_P04_S04_internal-format-spec.md` (§2 ERD `Project ||--|| Contact : has`, §3.2 `edo:hasContact` → Person).
- **ADUR example:** `scripts/fuseki-proto/data/sample-project.ttl` carries an `edo:hasContact` (person A. Koubaa).
- **Verification:** `fuseki-proto trip run` / `agnostic-trip run` SHACL stage ("exactly 1 violation: F1").

## Activity Log / Notes
- *2026-11-19:* Card created from backlog finding **F1** (CF2-003/CF2-004 findings catalogue). Decision deferred to this card so it can be weighed against downstream RO-Crate/OEP contact requirements (CF4-001).
- *2026-11-19:* Due moved forward to **26.03.2027** (kanban `@{2027-03-26}`) so the `edo:hasContact` decision lands **before** RO-Crate generation (CF2-006, 16.04.2027) which validates the linked crate against the shape.
- *2026-11-23:* **Decided & implemented — F1 closed for real exports.** Option 2 ("guarantee contact in the export") realised as a **candidate-list fallback** in the maDMP exporter (`components/socket-rdmo/madmp-exporter`, commit `6fe1632`): the contact spec's `base_attribute` became a list; the mapping tries `project/data_management` first, then `project/coordination` (new `resolve_contact` chain in the renderer). This fixes every project created from a DOI (no catalog has the DMP-contact question), with **no data churn**. The shape (`shapes/project-claim-shapes.ttl`) stays at `sh:minCount 1` — no relaxation; the internal-format spec and `trip.py`/`agnostic_trip.py` keep the faithful P6 omission unchanged (the guarantee lives at the source, not in the consumers).
- *2026-11-23:* **Verified with real data.** Live render of RDMO project #11 ("Semantico – Toolchain for literature classification", DOI-based) now carries `contact: {name: "Mohamed Anis Koubaa"}` via the `project/coordination` fallback (verified through the Django test client; UI re-download clicked and exported). Downstream proof: the sync chain (CF1 engine) transformed the maDMP, and **pyshacl against `project-claim-shapes.ttl` reports `Conforms: True`, 0 violations** for the resulting artifact (`data/regimo-core/artifacts/11.ttl`) — F1 no longer trips. Follow-up sync run reports "no changes" (digest-stable).
- *2026-11-23:* **Residual (honest):** a project answering **neither** candidate attribute still exports contact-less and would trip F1 again — the fallback widens coverage but cannot guarantee the shape for arbitrary projects. Accepted for now; revisitable via a mandatory contact question (CF2-001 catalog) if it bites.
