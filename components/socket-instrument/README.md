# socket-instrument — the PIDINST (SMS/B2INST) enrichment socket

One of the first batch of **PID source sockets** (pigeon-to-regimo usability
plan, Phase 4, decisions §5). By decree it realises **PIDINST** enrichment:

* resolve instrument metadata for an existing PIDINST handle (KIT **SMS**,
  HZDR **B2INST**),
* (follow-up) mint a new instrument PID when none exists.

This covers the `instrument` attribute family in the pigeon variants
(`project/dataset/instrument/*` in the rdmo_mapping tables).

## Conversation (realised)

1. **consume** a PID *request* Notification on `edo.pid.request.v1` — the
   declared payload is the serialized pid-request Notification emitted by
   `regimo-core pid-request`; its statement IRI is
   `https://hdl.handle.net/<handle>` and the statement content carries
   `sought`/`handle` (parsed via `PIDRequest.from_payload` in core; the
   legacy plain `{"request": {…}}` form is still tolerated),
2. **resolve** the handle: handle.net REST API → resolved URL → the
   declarative service mapping table (`resolver.SERVICE_MAPPINGS`, today the
   KIT SMS device record; B2INST follows the same table pattern),
3. **emit** a Notification (kind `pid`) on `edo.pid.v1` whose statements are
   expressed in regimo terms (a `Sensor` instance; statement IRI
   `https://hdl.handle.net/<handle>`) — the core's recorder
   (`regimo-core pid-record`) marks it consumed and persists the statements
   into the graph store. An unresolvable instrument surfaces *loudly* (no
   fabricated answers, CF1-013 rule).

## Ontology

`schema/ontology/sockets/socket-instrument/` — the PIDINST instrument
knowledge this socket brings onto the bus.

## Status

**Resolver real** for the KIT SMS service: `PIDINSTResolver` resolves the
handle via the handle.net REST API, matches the resolved URL against the
declarative `SERVICE_MAPPINGS` table (FEAT-015 paradigm — URL prefix → JSON
field paths → regimo `Sensor` slots) and verifies that the record's own
`persistent_identifier` repeats the requested handle before enriching.

The socket is parameterised by method (REF-011 Wave 2): the default derives
from `schema/transformations/pidinst__to__regimo/` — its
`map.linkml-map.yaml` is present, so `linkml-map` is the default and the PID
ingest declares `spec_ref="pidinst__to__regimo"` / `impl_kind="linkml-map"`.
`bespoke` (the in-code `SERVICE_MAPPINGS` table) stays explicitly selectable
(`--method bespoke`).

The round end to end:

```
# 1. trigger (scans the project values for the instrument/pidinst attribute)
regimo-core pid-request --project 16 --kafka localhost:9092
# 2. react (resolves the handle, publishes the knowledge)
socket-instrument consume --kafka localhost:9092 --max-events 1
# 3. record (consumes edo.pid.v1, persists the statements into Fuseki)
regimo-core pid-record --kafka localhost:9092 --max-events 1
```

B2INST (HZDR) needs a service entry in `SERVICE_MAPPINGS` once a resolved
URL of that service is available; SMS/B2INST write access (minting new
instrument PIDs) stays a follow-up capability beyond resolving.

## Tests

```
uv run pytest components/socket-instrument/tests -q
```
