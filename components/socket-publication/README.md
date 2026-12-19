# socket-publication — the DOI (DataCite) enrichment socket

One of the first batch of **PID source sockets** (pigeon-to-regimo usability
plan, Phase 4, decisions §5). Sockets are the EDO answer to "persistent
identifiers as knowledge sources": the steward's questionary knows *that* a
publication exists (title, DOI, …); this socket turns that into *knowledge*
on the bus.

## Conversation

1. **consume** a PID *request* Notification — what is already known about the
   publication (a DOI, or metadata to resolve one),
2. **resolve** against the DOI knowledge server (DataCite REST behind
   `doi.org`) via `socket_publication.resolver.DataCiteResolver`,
3. **emit** the resolved knowledge as Statements in regimo terms — consumed
   statements become **Records** immediately (Context Map §7.7). A DOI that
   does not resolve surfaces *loudly* (`ResolverError`, no fabricated answers,
   CF1-013 rule).

## Resolver

`DataCiteResolver` fetches `https://api.datacite.org/dois/<doi>` through an
injectable transport (`get(url)` returning a response with
`status_code`/`json()`, satisfied by `httpx.Client`; the real client is
created lazily on first resolution). A declarative mapping table
(`DATACITE_MAPPING`, FEAT-015 paradigm) maps the DataCite kernel record onto
the regimo `Publication` slots:

| regimo slot  | source (DataCite)               |
|--------------|---------------------------------|
| `title`      | `data.attributes.titles[0].title` |
| `identifier` | requested DOI (verified against `data.attributes.doi`) |

The resolved Statement's `iri` is `https://doi.org/<doi>`; its `content` is
the regimo LinkML instance. Loud errors: empty DOI, invalid/mismatched DOI,
HTTP 404/5xx, non-JSON or non-object bodies, and records missing a title or
DOI. The transport is injectable so tests run without network.

The resolver is parameterised by method (REF-011 Wave 2). The default derives
from `schema/transformations/doi__to__regimo/`: `map.linkml-map.yaml` is
present, so `linkml-map` is selected and the PID ingest declares
`spec_ref="doi__to__regimo"` / `impl_kind="linkml-map"`; `bespoke` (the
`DATACITE_MAPPING` table) stays explicitly selectable only.

Machinery precedent: the FEAT-013 DOI drop-in
(`components/socket-rdmo/rdmo-steward`, `rdmo_steward/doi_plan.py`) — this
socket generalises it from "DOI → answers" to "DOI → bus knowledge"
(the DOI handling is kept local so this package does not depend on the
steward package).

## Ontology

`schema/ontology/sockets/socket-publication/` — the LinkML description of the
DOI/DataCite knowledge this socket brings onto the bus.

## Status

Reaction wired with a **real resolver by default**: the socket declares its
identity, ingests the PID request (`edo.pid.request.v1`), resolves the DOI
via `DataCiteResolver` and emits the resulting `pid` Notification on
`edo.pid.v1` — the reaction is driven by the engine in core
(`regimo_core.consume.run_consuming_loop`). Without a bus client it resolves
and returns the notification without publishing (dry run). Inject a resolver
with a fake transport for deterministic tests.

## Tests

```
uv run pytest components/socket-publication/tests -q
```
