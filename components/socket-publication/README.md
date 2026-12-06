# socket-publication — the DOI (DataCite) enrichment socket

One of the first batch of **PID source sockets** (pigeon-to-regimo usability
plan, Phase 4, decisions §5). Sockets are the EDO answer to "persistent
identifiers as knowledge sources": the steward's questionary knows *that* a
publication exists (title, DOI, …); this socket turns that into *knowledge*
on the bus.

## Conversation (planned)

1. **consume** a PID *request* Notification — what is already known about the
   publication (a DOI, or metadata to resolve one),
2. **resolve** against the DOI knowledge server (DataCite REST behind
   `doi.org`),
3. **emit** the resolved knowledge as Statements in regimo terms — consumed
   statements become **Records** immediately (Context Map §7.7). A DOI that
   does not resolve surfaces *loudly* (no fabricated answers, CF1-013 rule).

Machinery precedent: the FEAT-013 DOI drop-in
(`components/socket-rdmo/rdmo-steward`, `rdmo_steward/doi_plan.py`) — this
socket generalises it from "DOI → answers" to "DOI → bus knowledge".

## Ontology

`schema/ontology/sockets/socket-publication/` — the LinkML description of the
DOI/DataCite knowledge this socket brings onto the bus.

## Status

Reaction wired: the socket declares its identity, ingests the PID request
(`edo.pid.request.v1`) and emits resolved knowledge on `edo.pid.v1` — the
reaction is driven by the engine in core (`regimo_core.consume.run_consuming_loop`).
The **resolver is pending**: the declarative DataCite mapping table (FEAT-015
paradigm — no bespoke logic). Until it lands, a request surfaces a loud
`NotImplementedError` instead of an answer.

## Tests

```
uv run pytest components/socket-publication/tests -q
```
