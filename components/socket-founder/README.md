# socket-founder — the ROR funder enrichment socket

One of the first batch of **PID source sockets** (pigeon-to-regimo usability
plan, Phase 4, decisions §5). By decree it realises **ROR** enrichment for
the *funder* side:

* funder records (ROR ids, names, aliases, websites, grant symbol),
* funding awards (where the funder's own services expose them).

(socket-publisher resolves the *organization* side of ROR behind publishers
and contributors — same authority, different enrichment target.)

## Conversation (planned)

1. **consume** a PID *request* Notification — what is already known about the
   funder/funding award (name, grant number, maybe a ROR id),
2. **resolve** against the ROR REST API (and the funder's award services),
3. **emit** the resolved knowledge as Statements in regimo terms — consumed
   statements become **Records** immediately (Context Map §7.7). An
   unresolvable funder surfaces *loudly* (no fabricated answers, CF1-013
   rule).

## Ontology

`schema/ontology/sockets/socket-founder/` — the ROR funder knowledge this
socket brings onto the bus.

## Status

Scaffold. Identity is declared (`socket_wiring.py`); **topic wiring is
pending** the PID conversation design with the steward (bus is restored;
`edo.pid.request.v1` / `edo.pid.v1` are proposals). Next steps: confirm the
topics, declare the ingest/emit maps, implement the ROR funder resolver as a
declarative mapping table (per the FEAT-015 paradigm — no bespoke logic).

## Tests

```
uv run pytest components/socket-founder/tests -q
```
