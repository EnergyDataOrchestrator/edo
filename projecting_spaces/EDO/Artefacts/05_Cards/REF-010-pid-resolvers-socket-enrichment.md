---
id: "REF-010 — Real PID resolvers for socket-publication, socket-publisher and socket-founder"
type: task
priority: medium
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3; feasibility steps 03/08 enrichment)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pid
  - enrichment
  - sockets
  - datacite
  - orcid
  - ror
---

> **Trigger:** feasibility report open item #3 — "**PID-Resolver** (DataCite/ORCID/ROR/PIDINST) real statt `NotImplementedError`" (`projecting_spaces/EDO/Artefacts/07_Fragments/00_reporting/2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md` line 371) and the verified socket wiring where publication, publisher and founder raise `NotImplementedError` when no resolver is injected. `socket-instrument` already has a real `PIDINSTResolver` and is the pattern.

# [[REF-010-pid-resolvers-socket-enrichment]] — Real PID resolvers for enrichment sockets

## Business Context
> **As a** data steward / EDO maintainer
> **I want** real PID resolvers wired by default for `socket-publication` (DataCite DOI), `socket-publisher` (ORCID + ROR) and `socket-founder` (ROR)
> **So that** PID enrichment reactions in feasibility steps 03/08 resolve statements instead of failing loudly with `NotImplementedError`, reusing the established pattern of `socket-instrument`.

## Current state (verified 2026-12-19, code)
- **Missing resolvers (raise `NotImplementedError` when resolver is `None`):**
  - `components/socket-publication/src/socket_publication/socket_wiring.py:68-70` —
    "socket-publication has no resolver yet; the DataCite mapping table is pending
    (FEAT-015 paradigm)".
  - `components/socket-publisher/src/socket_publisher/socket_wiring.py:70-72` —
    "socket-publisher has no resolver yet; the ORCID/ROR mapping tables are pending
    (FEAT-015 paradigm)".
  - `components/socket-founder/src/socket_founder/socket_wiring.py:71-73` —
    "socket-founder has no resolver yet; the ROR funder mapping table is pending
    (FEAT-015 paradigm)".
- **Existing pattern — do not redo:** `components/socket-instrument/src/socket_instrument/resolver.py:115`
  defines `PIDINSTResolver` (resolves a PIDINST handle into regimo Sensor statements via a
  `Transport` protocol satisfied by `httpx.Client`, with `ResolverError` for loud failures
  and `SERVICE_MAPPINGS`); it is wired in
  `components/socket-instrument/src/socket_instrument/cli.py:54` and covered by
  `components/socket-instrument/tests/test_instrument_resolver.py` and
  `test_instrument_wiring.py`.
- **Reaction shape:** each socket's `react(payload)` calls the resolver and publishes
  `PID_STATEMENTS_TOPIC` via `socket.publish(...)` when a bus client is present; without a
  bus client it returns the statements (dry-run). The wiring's loud failure must be
  preserved for genuinely unresolvable input.
- **Related material:** `rdmo_steward/doi_plan.py` is reusable machinery (report open #3
  names it); seed DOI test case `10.5445/IR/1000162908`; socket ontologies under
  `schema/ontology/sockets/{socket-publication,socket-publisher,socket-founder,socket-instrument}/`;
  link `schema/target_models/regimo/` and `linkage-strategy.md`.
- **Distinction:** [[CF3-004-suggestion-engine]] task [[CF3-004-T05]] is UI cross-reference
  validation (ORCiD/PIDINST/ROR) with context-aware messages — **not** socket resolver
  implementation. No duplicate.

## Scope
1. **Implement real resolvers** for the three sockets:
   - `socket-publication` — DataCite DOI resolution → publication statements in regimo terms.
   - `socket-publisher` — ORCID public API and ROR REST API resolution → contributor/publisher
     statements.
   - `socket-founder` — ROR REST API funder resolution → funder statements.
   Make the HTTP transport injectable (like `socket-instrument`) for tests and deterministic
   fixtures; keep errors loud (typed resolver error; never silently return empty).
2. **Declarative mapping tables** as named by the wiring errors (FEAT-015 paradigm), or an
   equivalent implementation consistent with the socket ontologies/regimo terms; do not move
   mapping semantics into a bespoke driver if a declarative mapping table is the established
   contract.
3. **Wire defaults** so the sockets use the real resolvers by default, while preserving
   injection for tests and the existing reaction/publish/dry-run behaviour.
4. **Reuse** `rdmo_steward/doi_plan.py` machinery where applicable (e.g. DOI handling) and
   record the seed DOI `10.5445/IR/1000162908` smoke test.
5. **Tests** for success, not-found, malformed, and HTTP-error paths with a mocked transport;
   wiring tests for each socket; update README/CLI help.
6. **Out of scope:** `socket-instrument`'s `PIDINSTResolver` (already real); UI
   cross-reference validation ([[CF3-004-T05]]); changing bus topics, socket ontology or
   publication semantics beyond what the resolvers require.

## Done Means…
- `socket-publication`, `socket-publisher` and `socket-founder` each have a real resolver
  wired by default; normal payloads no longer raise `NotImplementedError`.
- Resolver output matches the socket ontology/regimo terms and is covered by tests for
  success and failure paths; live smoke for the seed DOI is recorded.
- Reaction publishing and loud-failure behaviour are preserved; docs/README updated.
- `socket-instrument` remains unchanged except as reference.

## Notes / Decisions
- **Decision (2026-12-04, FEAT-015):** mapping logic is declarative spec data; execute it
  through generic engines/patterns.
- **Decision (2026-12-06, report):** PID enrichment extends steps 3/8; the report explicitly
  cites `rdmo_steward/doi_plan.py` and seed DOI `10.5445/IR/1000162908`.
- **Status correction:** the report groups all four sockets as "Resolver noch
  `NotImplementedError`"; `socket-instrument` is already real
  `resolver.py:115`, `cli.py:54`). This card covers the three missing ones.
- **Follow-up (2026-12-19):** the Python mapping tables shipped here are **interim**; the
  declarative linkml-map promotion and the shared generic map runner are tracked by
  [[REF-011-socket-resolver-linkml-maps]].

## Outcome (2026-12-19)
- Delivered (commit `76782f5`): real resolvers wired as defaults in `components/socket-{publication,publisher,founder}/src/socket_*/resolver.py` + `socket_wiring.py` — `DataCiteResolver` (socket-publication), `ORCIDResolver` + `RORResolver` (socket-publisher), `RORFunderResolver` (socket-founder); each with injectable transport and loud typed `ResolverError`. Fetch, transport injection, normalisation, identifier-mismatch verification, error handling and `Notification`/publish/dry-run preserved from `socket-instrument`'s pattern.
- Tests: `test_publication_resolver.py` / `test_publication_wiring.py`, `test_publisher_resolver.py` / `test_publisher_wiring.py`, `test_founder_resolver.py` / `test_founder_wiring.py` (mocked transport; seed DOI `10.5445/IR/1000162908` in publication fixtures — no live-network smoke recorded).
- Interim status: the Python mapping tables shipped here are the bespoke branch; the declarative linkml-map promotion + shared generic runner are tracked by [[REF-011-socket-resolver-linkml-maps]] (Wave 1 DOI/ROR/PIDINST maps delivered; ORCID re-scoped to [[REF-012-procedural-transformation-java-codegen]]).

## Traceability
- Report: `2026-12-18_2140_Machbarkeitsstudie-Realisationsstand.md` open item #3 (line 371)
  and §"Was die Studie NICHT vorsah" item 3 (around lines 353–354).
- [[Pigeon-EDO-Dependencies]] §2 (steps 03, 08), §5 item 4.
- [[Steward-Workflow-and-Pigeon]] §2 (steps 03, 08).
- Cards: [[CF2-005-DMP-SMS-linkage]], [[CF3-004-suggestion-engine]] /
  [[CF3-004-T05]] (UI validation, not resolvers), [[FEAT-009-se-and-knowledge-base]],
  [[FEAT-015-transformation-registry]].
- Code: `components/socket-publication/src/socket_publication/socket_wiring.py:68-70`,
  `components/socket-publisher/src/socket_publisher/socket_wiring.py:70-72`,
  `components/socket-founder/src/socket_founder/socket_wiring.py:71-73`,
  `components/socket-instrument/src/socket_instrument/resolver.py:115`,
  `components/socket-instrument/src/socket_instrument/cli.py:54`,
  `components/socket-rdmo/rdmo-steward/src/rdmo_steward/doi_plan.py`,
  `schema/ontology/sockets/**`, `schema/target_models/regimo/**`.
