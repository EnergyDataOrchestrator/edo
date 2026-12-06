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

Scaffold. Identity is declared (`socket_wiring.py`); **topic wiring is
pending** the PID conversation design with the steward (bus is restored;
`edo.pid.request.v1` / `edo.pid.v1` are proposals). Next steps: confirm the
topics, declare the ingest/emit maps, implement the DataCite resolver as a
declarative mapping table (per the FEAT-015 paradigm — no bespoke logic).

## Tests

```
uv run pytest components/socket-publication/tests -q
```
