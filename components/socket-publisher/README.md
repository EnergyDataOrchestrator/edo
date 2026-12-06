# socket-publisher — the ORCID/ROR publisher and person enrichment socket

One of the first batch of **PID source sockets** (pigeon-to-regimo usability
plan, Phase 4, decisions §5). By decree it realises **ORCID and ROR**
enrichment for the *publisher/contributor* side:

* **ORCID** (public API) — persons: verified names, employments, works,
* **ROR** (REST API) — organizations behind publishers and contributors.

(socket-founder resolves the *funder* side of ROR — same authority, different
enrichment target.)

## Conversation (planned)

1. **consume** a PID *request* Notification — what is already known about the
   person/organization (name, affiliation, maybe an ORCID/ROR id),
2. **resolve** against the ORCID public API and/or the ROR REST API,
3. **emit** the resolved knowledge as Statements in regimo terms — consumed
   statements become **Records** immediately (Context Map §7.7). Ambiguous
   person matches surface *loudly* (no fabricated answers, CF1-013 rule).

## Ontology

`schema/ontology/sockets/socket-publisher/` — ORCID person/work and ROR
organization knowledge this socket brings onto the bus.

## Status

Scaffold. Identity is declared (`socket_wiring.py`); **topic wiring is
pending** the PID conversation design with the steward (bus is restored;
`edo.pid.request.v1` / `edo.pid.v1` are proposals). Next steps: confirm the
topics, declare the ingest/emit maps, implement the ORCID/ROR resolvers as
declarative mapping tables (per the FEAT-015 paradigm — no bespoke logic).

## Tests

```
uv run pytest components/socket-publisher/tests -q
```
