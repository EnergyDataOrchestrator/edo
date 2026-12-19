---
id: "REF-011 — Socket resolver linkml-maps and shared generic map runner in regimo_core.socket"
type: task
priority: medium
assignee: "@me"
status: in-progress
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3; feasibility steps 03/08 enrichment)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pid
  - enrichment
  - sockets
  - transformation
  - linkml-map
  - declarative
  - datacite
  - orcid
  - ror
  - pidinst
---

> **Trigger:** REF-010 ([[REF-010-pid-resolvers-socket-enrichment]]) shipped the PID resolvers for `socket-publication`, `socket-publisher` and `socket-founder` with **interim Python mapping tables** (`DATACITE_MAPPING`, `ORCID_MAPPING`, `ROR_MAPPING`, `ROR_FUNDER_MAPPING`). That violates the FEAT-015 paradigm ("every EDO transformation is fully described by a linkml-map TransformationSpecification; engines are generic drivers") and duplicates a per-socket field-path engine. User directive 2026-12-19: keep the interim resolvers for now, create this card, author the maps with `.agents/skills/linkml-map-seed`, and make the generic map run **unique** in `core/src/regimo_core/socket.py`, extended by every socket.

# [[REF-011-socket-resolver-linkml-maps]] — Socket resolver linkml-maps and shared generic map runner

## Business Context
> **As a** data steward / EDO maintainer
> **I want** the identifier → regimo enrichment of the PID sockets expressed as declarative linkml-map specs (`doi__to__regimo`, `orcid__to__regimo`, `ror__to__regimo`) executed by one shared, generic map runner in `regimo_core.socket`
> **So that** FEAT-015 holds for socket resolvers too: mapping intelligence lives only in `schema/transformations/**`, engines stay generic, and every socket (including `socket-instrument`) runs the same map-run path instead of bespoke field tables.

## Current state (verified 2026-12-19, code)
> **Update 2026-12-19 (progress):** Wave 1 delivered declarative maps for **DOI**, **ROR** and **PIDINST** (`schema/transformations/{doi,ror,pidinst}__to__regimo/`, with verify scripts and `patterns_{doi,ror,pidinst}.md`). The **ORCID** declarative slice was attempted and **failed** — see Notes / Decisions and [[REF-012-procedural-transformation-java-codegen]]. Wave 2 (socket parameterisation across the bespoke / `linkml-map` / `java-class` implementation kinds — the socket registers which kind it provides and the shared transformer dispatches on it — README/patterns merge, status updates) is still open.
>
> **Update 2026-12-19 (Wave 2 / java-class part delivered under REF-012):** the shared runner dispatches on the declared `impl_kind` (`linkml-map` / `java-class`), `Socket.declaration()` exposes it, and `socket-publisher`'s ORCID resolver is parameterised across `bespoke` | `java-class` with A/B tests (`schema/transformations/orcid__to__regimo/`). Parameterising the remaining sockets (`doi`, `ror`, `pidinst`) across `bespoke` | `linkml-map` remains open.
- **Rule (FEAT-015):** `schema/transformations/README.md` — every transformation is fully described by a linkml-map TransformationSpecification in `schema/transformations/<source>__to__<target>/` with `map.linkml-map.yaml`, `README.md` and one verify script per slice; engines are generic drivers. `schema/transformations/patterns.md` currently carries P (maDMP), S (SMS), C (columns) rule tables; Wave 1 added `patterns_doi.md`, `patterns_ror.md`, `patterns_pidinst.md` (not yet merged into `patterns.md`), **no ORCID rules** (failed declaratively → REF-012).
- **Transformations present (verified 2026-12-19):** `schema/transformations/` contains `doi__to__regimo`, `ror__to__regimo`, `pidinst__to__regimo` (Wave 1, declarative) plus `madmp__to__regimo`, `pigeon__to__madmp`, `pigeon__to__rdmo`, `rdmo__to__madmp`, `sms__to__regimo`. There is **no** `orcid__to__regimo` folder (failed declaratively → [[REF-012-procedural-transformation-java-codegen]]).
- **Interim Python mapping tables to be replaced (REF-010 output plus existing instrument code):**
  - `components/socket-publication/src/socket_publication/resolver.py` — `DATACITE_MAPPING` (`ServiceMapping`), `_get_path`, IRI base `https://doi.org/`.
  - `components/socket-publisher/src/socket_publisher/resolver.py` — `ORCID_MAPPING`, `ROR_MAPPING`, `FieldRule(join=...)`, `_iter_path` (`*` wildcards, `?types=...` selectors), `split_name`, `_map_affiliation`.
  - `components/socket-founder/src/socket_founder/resolver.py` — `ROR_FUNDER_MAPPING` (`required_types=("funder",)`), duplicated `_iter_path`/`_map_fields`.
  - `components/socket-instrument/src/socket_instrument/resolver.py` — `PIDINSTResolver`, `SERVICE_MAPPINGS` (kit-sms + b2inst); its docstring already says promotion to linkml-map is planned next slice. `_iter_path`/`_map_fields` is duplicated per socket — a direct symptom of the missing shared runner.
- **What legitimately stays in resolver code (not transformation spec):** HTTP fetch + injectable `Transport`, endpoint URLs, identifier normalisation/validation (DOI/ORCID/ROR/PMCID), identifier-mismatch verification, funder-type filtering, name search/ambiguity handling, loud `ResolverError`, `Notification.emit`, `Socket.publish`/dry-run.
- **Source schema stubs exist:** `schema/ontology/sockets/socket-publication/doi-schema.yaml` (DataCite kernel 4.5 `Publication` + `Creator`), `socket-publisher/{orcid-schema.yaml,ror-organization-schema.yaml}`, `socket-founder/ror-funder-schema.yaml`, `socket-instrument/pidinst-schema.yaml`. Each README states the transformation will be declared as a linkml-map under `schema/transformations/` (FEAT-015) and "Status: stub — extend per slice with verify scripts (linkml-map-seed procedure)".
- **Target schema:** `schema/target_models/regimo/regimo-schema.yaml` (Publication, Person, Organization, Funder, Identifier; Sensor for instrument).
- **`core/src/regimo_core/socket.py` already exists** (Phase 2 WP2): `Socket`, `SocketError`, `EmitMap(topic, spec_ref="")`, `IngestMap(topic, spec_ref="", handler=None)`; fluent `.emits()`, `.ingests()`, `.handles()`, `.register(registry)`, `.handle()`, `.publish()`, `.declaration()`. `spec_ref` already names a transformation (registry key). **`regimo_core` currently has no linkml-map/ObjectTransformer/transform_registry import** — the runner must be added here.
- **Socket wiring:** e.g. `components/socket-publication/src/socket_publication/socket_wiring.py` — `publication_socket(bus_client=None, resolver=None)`, default `DataCiteResolver()`, `react(payload)` calls `resolver.resolve_payload(payload)` → `Notification.emit(...)` → publish or dry-run. Existing socket tests (4 packages) pass: 165 passed.
- **Skill to follow:** `.agents/skills/linkml-map-seed/SKILL.md` (seed one slice, verify script with `ObjectTransformer(unrestricted_eval=True)` + `SchemaView`, run `rdmo_steward.transform_registry.discover` after every edit, document driver responsibilities, multiple class_derivations require explicit `class_derivation=`).
- **Related cards:** [[REF-010-pid-resolvers-socket-enrichment]], [[CF2-004-LinkML-Map]], [[CF2-012-transformation-registry]], [[CF1-007-LinkML-descriptions]], [[FEAT-015-transformation-registry]].

## Scope
1. **Author three declarative maps** with the **linkml-map-seed** procedure, one verified slice at a time (README + per-slice verify scripts, `discover` green):
   - `schema/transformations/doi__to__regimo/` — DataCite DOI JSON → regimo `Publication` (and `Creator`), including the doi.org identifier and the verified-identifier injection currently done in `DataCiteResolver`.
   - `schema/transformations/orcid__to__regimo/` — **attempted and failed (2026-12-19)**; ORCID → regimo is procedural (hyphenated keys, name precedence, first-named-affiliation, conditional ROR/Ringgold rules) and was re-scoped to [[REF-012-procedural-transformation-java-codegen]] (generated Java class instead of a linkml-map).
   - `schema/transformations/ror__to__regimo/` — ROR v2 record → regimo `Organization` and `Funder` derivations (source schemas `ror-organization-schema.yaml` / `ror-funder-schema.yaml`); funder-type filtering stays a documented driver concern.
   Extend the source schemas under `schema/ontology/sockets/**` backward-compatibly where the map needs slots; record fixture strategy (e.g. `testing/sockets/**` or per-map fixtures) and note the `socket-ontology` submodule boundary.
2. **Implement the unique generic map runner in `core/src/regimo_core/socket.py`** — one shared entry point that resolves a `spec_ref` / map folder (by transformations root / `EDO_TRANSFORMATIONS_ROOTS` / discovery convention), loads the linkml-map spec, and transforms a source object dict into the target class dict via linkml-map `ObjectTransformer` + `SchemaView`. Explicit class-derivation selection for multi-derivation specs. No field paths, no `*` wildcard engine, no transformation logic in code; errors are loud and typed. Document driver responsibilities (fetch, normalisation, filtering, verification, notification/publish) in the spec description and READMEs.
3. **Make the socket resolvers parametrable across the declared implementation kinds** — **bespoke** (interim Python mapping tables), **`linkml-map`** (declarative spec) and **`java-class`** (generated procedural Java class, [[REF-012-procedural-transformation-java-codegen]]) — so every method stays runnable side by side for A/B comparison (same spirit as the linkml-map-seed baseline rule). A socket **registers which implementation kind it provides**: the emit/ingest map declaration records `impl_kind` (`linkml-map` default, or `java-class`; the bespoke branch is the resolver's own interim parameter), and the **one shared transformer in `core/src/regimo_core/socket.py` dispatches on the declared kind** — `run_map` for `linkml-map`, a generic Java execution bridge (`run_java_class` / `run_transformation`) for `java-class` — with loud typed errors when the declared kind is unknown, missing or mismatched. The transformer behaviour for a `java-class` registration is therefore part of Wave 2: the socket declaration exposes the kind + Java class reference, the shared runner executes the generated class generically, and the resolver tests cover the same behaviours for all methods. Affected resolvers:
   - `socket-publication` (`DATACITE_MAPPING`, `_get_path`),
   - `socket-publisher` (`ORCID_MAPPING`, `ROR_MAPPING`, `FieldRule`, `_iter_path`, `split_name`, `_map_affiliation`),
   - `socket-founder` (`ROR_FUNDER_MAPPING`, duplicated `_iter_path`/`_map_fields`),
   - `socket-instrument` (`SERVICE_MAPPINGS`) — author `pidinst__to__regimo` (or explicitly decide and document the instrument mapping name) so every socket can use the shared runner.
   The selection should be an explicit, documented parameter (constructor/wiring option or environment default) with a clearly named default; `socket-instrument`'s duplicated `_iter_path`/`_map_fields` may remain as the bespoke branch until a later decision removes it. For `socket-publisher`'s ORCID resolver the third method (`java-class`) runs the generated `schema/transformations/orcid__to__regimo/` class through the shared runner. Keep fetch, transport injection, normalisation, mismatch verification, error handling and `Notification`/`publish` behaviour from REF-010 unchanged in all methods.
4. **Tests and verification:** per-map verify scripts (Django-free, parent `.venv`), socket resolver/wiring tests updated to the runner with the same success/fail coverage (currently 165 tests across the four socket packages), discovery validation for all new maps, and a regression run of existing transformation verify scripts.
5. **Documentation:** update `schema/transformations/README.md` current-transformations list, add DOI/ORCID/ROR/PIDINST rule sections to `schema/transformations/patterns.md`, update each socket ontology README status from “stub” to declared/verified, and note the runner in `core` docs/`packages`. **In `patterns.md`, document the path towards the linkml-maps as tabular logs** (following the existing P/S/C rule-table format, with stable rule ids per map — e.g. D1…, O1…, R1…, PI1… — and columns such as Source → Target, pattern category, 1:1?, missing →), recording the mapping decision history from the interim bespoke Python tables to each linkml-map derivation (rule id → derivation slice/class_derivation → verify script), so the provenance of every linkml-map field is traceable and findable.
6. **Out of scope:** changing bus topics or the `Notification` contract, REF-010 HTTP/resolver behaviour, regimo schema changes beyond what the declarative maps require, Pigeon UI validation of resolved PIDs ([[CF3-004-T05]]), re-authoring `columns__to__regimo`.

## Done Means…
- `schema/transformations/{doi,ror,pidinst}__to__regimo/` exist with `map.linkml-map.yaml`, README and passing verify scripts; `rdmo_steward.transform_registry.discover` reports no errors. (`orcid__to__regimo` is explicitly **not** a declarative Done Mean — moved to [[REF-012-procedural-transformation-java-codegen]].)
- `core/src/regimo_core/socket.py` exposes the single generic transformation-run entry point usable by every socket resolver, dispatching on the socket-declared implementation kind (`linkml-map` or `java-class`); a socket declaration records its `impl_kind` and, for `java-class`, the Java class reference; unknown/mismatched kinds are loud. Each of the four sockets can be selected to use either the bespoke interim method or the declared shared-runner kind, with a documented default.
- `socket-publication`, `socket-publisher`, `socket-founder` and `socket-instrument` resolver/wiring tests are green for the available methods (bespoke and `linkml-map`; `java-class` for ORCID/socket-publisher) with the same behaviours (normalise, verify mismatch, loud `ResolverError`, notification/publish/dry-run), and the `java-class` transformer behaviour when a socket registers a Java class is exercised.
- No transformation logic outside `schema/transformations/**` on the linkml-map path; docs/README/patterns updated, `patterns.md` carries the tabular provenance log tracing each linkml-map rule back to the interim bespoke tables, and the socket ontology READMEs reflect the new status.

## Notes / Decisions
- **Failure (2026-12-19, verified): the declarative `orcid__to__regimo` linkml-map attempt failed.** Evidence:
  - ORCID v3.0 public records use **hyphenated JSON keys at every level** (`orcid-identifier`, `person.name.credit-name`, `.../employment-summary.organization.disambiguated-organization/disambiguation-source`). LinkML accepts hyphenated slot names, but **linkml-map's expression evaluator cannot reference them as variables** — underscore aliases (`orcid_identifier`, `activities_summary`, `credit_name`, …) resolve to `None` in the installed linkml-map 0.5.2 `ObjectTransformer`; the only workaround (opaque `string` slots + raw-dict subscripts) is unmaintainable and not declarative.
  - The mapping rules are **imperative control flow**, not path projections: name precedence (`credit-name` else join non-empty given/family with `" "`), iterate employment summaries and take the **first** organization with a non-empty name (`_map_affiliation`), and conditional ROR identifier derivation (emit only if `disambiguation-source == ROR` or identifier contains `ror.org/`, strip prefix, validate 9-char ROR regex, drop Ringgold).
  - An externally shaped draft map (`source_schema: https://w3id.org/orcid-linkml/orcid_record`, underscore names, `target_schema: .../internal-format`, undefined `extract_doi_or_primary_id`, extra `Work`/`Funding`/`Funder` derivations) does not match the local `orcid-schema.yaml` or ORCID v3.0 fixtures and is not runnable.
  - Consequence: ORCID is re-scoped to **[[REF-012-procedural-transformation-java-codegen]]** (procedural plan generated as a Java class; the socket registers `java-class` instead of `linkml-map`). DOI, ROR and PIDINST stay declarative.
- **Decision (2026-12-19, user):** keep the REF-010 Python mapping-table resolvers as **interim**; sockets must be parametrable to choose the bespoke or the linkml-map method instead of deleting the interim tables outright. This still applies to DOI, ROR and PIDINST; ORCID is covered by REF-012.
- **Decision (2026-12-19, user):** author the maps with `.agents/skills/linkml-map-seed`; the generic map run must be **unique** and live in `core/src/regimo_core/socket.py`, extended by every socket.
- **Decision (2026-12-19, user):** Wave 2 includes the transformer behaviour when a socket registers a `java-class` implementation instead of a `linkml-map`: the socket declaration records the implementation kind, and the shared transformer in `core/src/regimo_core/socket.py` dispatches on it (contract selected in [[REF-012-procedural-transformation-java-codegen]]).
- **Decision (2026-12-04, FEAT-015):** every transformation is fully described by a linkml-map TransformationSpecification; engines are generic drivers.
- **`spec_ref` link:** `EmitMap`/`IngestMap` already carry `spec_ref`, so the runner can resolve the map from the socket declaration — insight for the runner API; check whether `transform_registry` is importable from `regimo_core` or whether the runner resolves by folder convention / `EDO_TRANSFORMATIONS_ROOTS`.
- **Submodule boundary:** `schema/ontology` is a submodule — extend socket source-schema stubs there deliberately and commit per submodule convention.

## Progress (2026-12-19)
- **Wave 1 delivered** (commit `76782f5`): declarative `schema/transformations/{doi,ror,pidinst}__to__regimo/` maps with README + verify scripts (`verify_publication.py`, `verify_organization.py`/`verify_funder.py`, `verify_sensor.py`) and `patterns_{doi,ror,pidinst}.md`. ORCID declarative attempt failed → re-scoped to [[REF-012-procedural-transformation-java-codegen]].
- **Shared runner landed** (core submodule commit `483fe12`, root bump in `130ae95`): `core/src/regimo_core/socket.py` exposes `run_map`, `run_java_class` and the kind-dispatching `run_transformation`; `EmitMap`/`IngestMap` carry `impl_kind` (`linkml-map` | `java-class`, validated loudly) and socket declarations expose it.
- **ORCID parameterised** (commit `76782f5` / `130ae95`): `ORCIDResolver(method="bespoke" | "java-class")`, `PublisherResolver(orcid_method=...)`, `publisher_socket(orcid_method=...)` with A/B tests through the shared runner.
- **Open:** parameterise `doi`/`ror`/`pidinst` resolvers across `bespoke` | `linkml-map` via the shared runner; make `socket-instrument` use `pidinst__to__regimo`; merge `patterns_{doi,ror,pidinst}.md` into `patterns.md` as tabular provenance logs; update socket ontology README status from “stub” to declared/verified.

## Traceability
- Trigger: REF-010 interim resolvers; user directive 2026-12-19.
- [[REF-010-pid-resolvers-socket-enrichment]] (interim Python mapping tables), [[REF-012-procedural-transformation-java-codegen]] (ORCID declarative failure → generated Java class), [[CF2-004-LinkML-Map]], [[CF2-012-transformation-registry]], [[CF1-007-LinkML-descriptions]], [[FEAT-015-transformation-registry]].
- `schema/transformations/README.md`, `schema/transformations/patterns.md`, `.agents/skills/linkml-map-seed/SKILL.md`.
- `schema/ontology/sockets/{socket-publication,socket-publisher,socket-founder,socket-instrument}/**`, `schema/target_models/regimo/regimo-schema.yaml`.
- `core/src/regimo_core/socket.py`.
- `components/socket-publication/src/socket_publication/{resolver.py,socket_wiring.py}`,
  `components/socket-publisher/src/socket_publisher/{resolver.py,socket_wiring.py}`,
  `components/socket-founder/src/socket_founder/{resolver.py,socket_wiring.py}`,
  `components/socket-instrument/src/socket_instrument/{resolver.py,socket_wiring.py}`.
- `projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md` open item #3.
