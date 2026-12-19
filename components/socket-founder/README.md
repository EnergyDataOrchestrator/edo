# socket-founder — the ROR funder enrichment socket

One of the first batch of **PID source sockets** (pigeon-to-regimo usability
plan, Phase 4, decisions §5). By decree it realises **ROR** enrichment for
the *funder* side:

* funder records (ROR ids, names, aliases, websites, grant symbol),
* funding awards (where the funder's own services expose them).

(socket-publisher resolves the *organization* side of ROR behind publishers
and contributors — same authority, different enrichment target.)

## Conversation

1. **consume** a PID *request* Notification — what is already known about the
   funder/funding award (name, grant number, maybe a ROR id),
2. **resolve** against the ROR REST API via
   `socket_founder.resolver.RORFunderResolver`,
3. **emit** the resolved knowledge as Statements in regimo terms — consumed
   statements become **Records** immediately (Context Map §7.7). An
   unresolvable funder surfaces *loudly* (`ResolverError`, no fabricated
   answers, CF1-013 rule).

## Resolver

`RORFunderResolver` fetches `https://api.ror.org/v2/organizations/<id>` (or
searches `https://api.ror.org/v2/organizations?query=…`) through an injectable
transport (`get(url)` returning a response with `status_code`/`json()`,
satisfied by `httpx.Client`; the real client is created lazily). A declarative
mapping table (`ROR_FUNDER_MAPPING`, FEAT-015 paradigm) maps the ROR v2 record
onto the regimo `Funder` slots:

| regimo slot  | source (ROR v2)                                          |
|--------------|----------------------------------------------------------|
| `name`       | `names[types contains ror_display].value` (label, then first) |
| `identifier` | verified ROR id (`id`, normalised to the bare 9-char form) |

Only records typed `funder` are accepted: search candidates are filtered to
`types` containing `funder`, and a direct non-funder record is refused loudly.
The resolved Statement's `iri` is `https://ror.org/<id>`; its `content` is the
regimo LinkML instance. Loud errors: invalid ROR id, HTTP 404/5xx,
non-JSON/malformed bodies, non-funder records, missing names, identifier
mismatches, and empty/ambiguous searches.

The resolver is parameterised by method (REF-011 Wave 2). The default derives
from `schema/transformations/ror__to__regimo/`: `map.linkml-map.yaml` is
present, so `linkml-map` is selected and the PID ingest declares
`spec_ref="ror__to__regimo"` / `impl_kind="linkml-map"`; `bespoke` (the
`ROR_FUNDER_MAPPING` table) stays explicitly selectable only.

## Ontology

`schema/ontology/sockets/socket-founder/` — the ROR funder knowledge this
socket brings onto the bus.

## Status

Reaction wired with a **real resolver by default**: the socket ingests the PID
request (`edo.pid.request.v1`), resolves via `RORFunderResolver` and emits the
resulting `pid` Notification on `edo.pid.v1`, driven by the engine in core
(`regimo_core.consume.run_consuming_loop`). Without a bus client it resolves
and returns the notification without publishing (dry run). Inject a resolver
with a fake transport for deterministic tests.

## Tests

```
uv run pytest components/socket-founder/tests -q
```
