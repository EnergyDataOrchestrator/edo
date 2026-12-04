---
id: "REF-002 — ACL check: RDMO Django ORM behind rdmo_bridge (DDD Phase 2, WP3)"
type: task
priority: medium
assignee: "@me"
status: done
epic: "[[REF-001-Pigeon-questionary]] · DDD refactoring (Context Map §5, Phase 2)"
created: 2026-12-04
due: 07.12.2026
tags:
  - task
  - ddd
  - acl
  - anti-corruption-layer
---

> **Trigger:** Context Map §5, Phase 2 (boundary enforcement) — *"ACL check: RDMO Django ORM stays behind `rdmo_bridge.py` (verify no leakage)"*. Audited 2026-12-04; **verdict: boundary intact, no leakage**. Made durable by the AST guard `rdmo-questionary-tui/tests/test_acl_boundary.py` (27 checks).

# [[REF-002-ACL-check]] — ACL check: RDMO Django ORM behind `rdmo_bridge.py`

## Business Context
> **As a** maintainer of the socket-rdmo bounded context
> **I want to** verify that no RDMO Django ORM dependency leaks past `rdmo_bridge.py` into the outer env (TUI / root workspace)
> **So that** socket-rdmo stays an ontology-aware *socket* to RDMO — replaceable without RDMO, and RDMO stays replaceable without touching the orchestrator.

## Method
Repo-wide import audit over `components/socket-rdmo` (TUI + madmp-exporter), cross-checked against `core` and `infrastructure`:

1. grep for code-level `import django` / `from rdmo.*` across the context;
2. classify each hit: inner-phase payload (string body), in-RDMO Django app module, or outer-env code;
3. verify the only subprocess path into the instance env is `rdmo_bridge` (+ package installation in `exporters.py`);
4. encode the boundary as an AST-based regression test (a string payload is invisible to the AST — which is exactly what makes the scan correct).

## Findings

| Location | What | Classification |
|---|---|---|
| `rdmo_questionary_tui/orm_ops.py` | ALL Django/`rdmo.*` imports live **inside string payload bodies** (`_REMOVE_BODY`, `_CREATION_BODY`, …) | ✅ inner-phase payloads, executed via `rdmo_bridge` in the instance env |
| `rdmo_questionary_tui/rdmo_bridge.py` | the only `subprocess` payload executor | ✅ the ACL itself |
| `rdmo_questionary_tui/exporters.py` | `subprocess` — only `uv pip install -e` probes/installs into the instance env | ✅ env management, no ORM |
| `rdmo_madmp_exporter/{rdmo,api,urls,traceability}.py` | real Django imports | ✅ the in-RDMO Django app side — runs INSIDE RDMO by design; not in the TUI import surface |
| `rdmo_madmp_exporter/{__init__,transformation,mapping,renderer,validation}.py` | the modules the TUI imports | ✅ Django-free at import time (stdlib + yaml only) |
| `infrastructure/edo_infra/instance.py` | `django.setup()` inside `instance_child` (inner-phase re-exec helper) | ✅ same two-phase pattern, adjacent context |
| `core` | no django/rdmo imports at all | ✅ clean |

## Verdict
**The ACL holds.** The boundary is: `rdmo_bridge.py` (outer) → payload strings (`orm_ops._*_BODY`) → instance-env python with `django.setup()` (inner). The guard test now fails loudly (`ACL violation: … see card REF-002`) if any real `django`/`rdmo.*` import appears in the outer-env import surface — TUI package or the exporter modules the TUI consumes.

## Follow-ups
- None blocking. If a future feature needs ORM data in the outer env, it MUST go through a `rdmo_bridge` payload returning structured JSON — never a direct import.
