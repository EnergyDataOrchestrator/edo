# socket-publisher — the ORCID/ROR publisher and person enrichment socket

One of the first batch of **PID source sockets** (pigeon-to-regimo usability
plan, Phase 4, decisions §5). By decree it realises **ORCID and ROR**
enrichment for the *publisher/contributor* side:

* **ORCID** (public API) — persons: verified names, employments, works,
* **ROR** (REST API) — organizations behind publishers and contributors.

(socket-founder resolves the *funder* side of ROR — same authority, different
enrichment target.)

## Conversation

1. **consume** a PID *request* Notification — what is already known about the
   person/organization (name, affiliation, maybe an ORCID/ROR id),
2. **resolve** against the ORCID public API and/or the ROR REST API via
   `socket_publisher.resolver.PublisherResolver`,
3. **emit** the resolved knowledge as Statements in regimo terms — consumed
   statements become **Records** immediately (Context Map §7.7). Ambiguous
   person matches surface *loudly* (`ResolverError`, no fabricated answers,
   CF1-013 rule).

## Resolver

`PublisherResolver` routes a request to `ORCIDResolver` (persons) or
`RORResolver` (organizations) through an injectable transport (`get(url)`
returning a response with `status_code`/`json()`, satisfied by `httpx.Client`;
the real client is created lazily and sends `Accept: application/json` for
ORCID). Per-authority mapping onto regimo slots emits one Statement per
record:

* **ORCID** (`https://pub.orcid.org/v3.0/`) — direct iD `resolve(orcid)` or
  expanded name+affiliation search `resolve_name(name, affiliation)`
  (`given-names` + `family-name` + optional `affiliation-org-name`; ambiguous
  or empty search results are loud). Maps `person/name/credit-name` (or
  `given-names` + `family-name`) → `Person.name`, the first employment
  organization → `Person.affiliated_with` (inlined `Organization`, with a ROR
  `identifier` when the disambiguation source is ROR), and the verified
  ORCID → `identifier`. `iri` is `https://orcid.org/<orcid>`.
* **ROR** (`https://api.ror.org/v2/organizations`) — direct id `resolve(ror)`
  or search `resolve_name(name)` (exact-name match wins; ambiguous or empty
  search results are loud). Maps the `ror_display` / label / first name →
  `Organization.name` and the verified ROR → `identifier`. `iri` is
  `https://ror.org/<ror>`.

The socket is **parameterised by method** (REF-011 Wave 2, REF-012):

* **ORCID** — `ORCIDResolver(..., method="bespoke" | "java-class")`;
  `PublisherResolver(..., orcid_method=...)` forwards the choice;
  `publisher_socket(..., orcid_method=...)` registers the PID ingest with
  `impl_kind="java-class"` (and `spec_ref="orcid__to__regimo"`) when the
  schema-derived default selects `java-class`. The procedural `java-class`
  transformation lives in `schema/transformations/orcid__to__regimo/`
  (descriptor `map.java-class.yaml`, plan + template → checked-in
  `OrcidToRegimo`, rules O1–O6 in `patterns_orcid.md`); the declarative
  linkml-map attempt failed (REF-012), the bespoke mapping table stays
  runnable for A/B comparison via explicit `method="bespoke"`.
* **ROR** — declarative `ror__to__regimo` linkml-map (REF-011) is the
  default derived from `schema/transformations/ror__to__regimo/`
  (rules R1–R4 in `patterns.md`, section "ROR → Internes Format"); the
  bespoke `ROR_MAPPING` is only used
  when requested explicitly with `method="bespoke"`. When both ORCID and ROR
  are non-bespoke, the single shared PID ingest map exposes the ORCID
  `java-class` declaration (ORCID takes precedence).

The shared runner in `regimo_core.socket` (`run_transformation` dispatching
`linkml-map` / `java-class`) executes the transformation; fetch, transport
injection, normalisation, mismatch verification, loud `ResolverError`,
`Notification`/publish/dry-run stay in the socket.

Only regimo schema slots are emitted (`name`, `affiliated_with`, `identifier`);
source fields without a regimo slot (aliases, country, website, works, …)
stay in the socket ontology for the planned linkml-map slice. Loud errors:
invalid identifiers, HTTP 404/5xx, non-JSON/malformed bodies, missing names,
identifier mismatches, and empty/ambiguous searches.

## Ontology

`schema/ontology/sockets/socket-publisher/` — ORCID person/work and ROR
organization knowledge this socket brings onto the bus.

## Status

Reaction wired with a **real resolver by default**: the socket ingests the PID
request (`edo.pid.request.v1`), resolves via `PublisherResolver` and emits the
resulting `pid` Notification on `edo.pid.v1`, driven by the engine in core
(`regimo_core.consume.run_consuming_loop`). Without a bus client it resolves
and returns the notification without publishing (dry run). Inject a resolver
with a fake transport for deterministic tests.

**Transformation status:** ORCID — procedural `java-class` declared/verified
(`schema/transformations/orcid__to__regimo/`, REF-012; bespoke baseline kept
for A/B); ROR — declarative `ror__to__regimo` declared/verified (REF-011).
Defaults are derived from the transformation folders (`java-class` for ORCID,
`linkml-map` for ROR); `bespoke` is explicitly selectable only. Socket
declarations expose `impl_kind` (`linkml-map` | `java-class`).

## Tests

```
uv run pytest components/socket-publisher/tests -q
```
