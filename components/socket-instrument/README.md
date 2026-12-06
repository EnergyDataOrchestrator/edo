# socket-instrument — the PIDINST (SMS/B2INST) enrichment socket

One of the first batch of **PID source sockets** (pigeon-to-regimo usability
plan, Phase 4, decisions §5). By decree it realises **PIDINST** enrichment:

* resolve instrument metadata for an existing PIDINST handle (KIT **SMS**,
  HZDR **B2INST**),
* (follow-up) mint a new instrument PID when none exists.

This covers the `instrument` attribute family in the pigeon variants
(`project/dataset/instrument/*` in the rdmo_mapping tables).

## Conversation (planned)

1. **consume** a PID *request* Notification — what is already known about the
   instrument (name, manufacturer, maybe a PIDINST handle),
2. **resolve** against the PIDINST services (SMS / B2INST),
3. **emit** the resolved knowledge as Statements in regimo terms — consumed
   statements become **Records** immediately (Context Map §7.7). An
   unresolvable instrument surfaces *loudly* (no fabricated answers,
   CF1-013 rule).

## Ontology

`schema/ontology/sockets/socket-instrument/` — the PIDINST instrument
knowledge this socket brings onto the bus.

## Status

Scaffold. Identity is declared (`socket_wiring.py`); **topic wiring is
pending** the PID conversation design with the steward (bus is restored;
`edo.pid.request.v1` / `edo.pid.v1` are proposals). SMS/B2INST instances need
credentials — the steward provides them when this socket is built out
(usability plan §5, decision 5).

## Tests

```
uv run pytest components/socket-instrument/tests -q
```
