# doi__to__regimo — DOI (DataCite) publication knowledge → regimo

> Authored 2026-12-19 under card **REF-011**. Spec id
> `https://w3id.org/edo/trafos/doi-to-regimo`. The target schema is
> `regimo-schema.yaml` in `schema/target_models/regimo/`.

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the linkml-map
twin of the bespoke interim `DATACITE_MAPPING` in
`components/socket-publication/src/socket_publication/resolver.py`
(rules D1–D2 of the pattern log
[`../patterns.md`](../patterns.md), section "DOI (DataCite) → Internes Format").

## Provenance

* **Card:** **REF-011** (2026-12-19) — seed the declarative `doi__to__regimo`
  transformation for the socket-publication DOI knowledge source.
* **Bespoke baseline:** `DATACITE_MAPPING` (`ServiceMapping`) in
  `components/socket-publication/src/socket_publication/resolver.py`:
  `fields["title"] = ["data/attributes/titles/0/title"]` and
  `identifier_path = "data/attributes/doi"`.
* **Socket ontology:** `schema/ontology/sockets/socket-publication/doi-schema.yaml`
  extended backward-compatibly with the DataCite JSON:API envelope classes
  (`DataCiteDocument` -> `DataCiteResource` -> `DataCiteAttributes` ->
  `DataCiteTitle`) and opaque scalar-range slots for the attributes not mapped
  in this slice; the existing `Publication`/`Creator` classes and all existing
  slots are unchanged.
* **Fixtures:** reuses
  `testing/doi/datacite-10.5445-ir-1000162908.json`; no new fixtures were
  added under `testing/sockets/doi/`.
* **Target:** `Publication` class (`title`, `identifier`/`Identifier`) in
  `schema/target_models/regimo/regimo-schema.yaml`.
* **Pattern log:** [`../patterns.md`](../patterns.md), section "DOI
  (DataCite) → Internes Format".

## Map scope (A/B equivalence)

The map emits **only** what the bespoke resolver emits for the Wave 2 socket
tests (`components/socket-publication/tests/test_publication_resolver.py`):

| Rule | Source (DataCite JSON) | Target (regimo `Publication`) |
|---|---|---|
| D1 | `data.attributes.titles[0].title` | `title` (`dcterms:title`, 1:1) |
| D2 | `data.attributes.doi` | `identifier` → `Identifier` (`identifier_value` = DOI, `identifier_type` = `doi`) |

The JSON:API envelope is unwrapped inside the map by addressing the envelope
classes added to `doi-schema.yaml`: the map input is the full document
`{"data": {"id", "type", "attributes": {...}}}` and `Publication` is
`populated_from: DataCiteDocument`. All other fixture attribute keys
(`creators`, `publisher`, `publicationYear`, `subjects`, `language`, `types`,
`rightsList`, `descriptions`, `fundingReferences`, `url`) are declared with
scalar ranges so linkml-map's `dynamic_object` passes their values through
unchanged; they are not mapped (see Documented omissions).

## Engine / driver responsibilities

No bespoke mapping code lives in the map. The socket-publication resolver
`DataCiteResolver` remains the driver and owns:

* HTTP fetch of `https://api.datacite.org/dois/<doi>`, JSON parsing, and loud
  `ResolverError` on transport/HTTP/JSON failures (CF1-013);
* DOI prefix normalisation (`normalize_doi`) before fetching;
* DOI mismatch / missing-DOI verification (`_verify_identifier` compares the
  record's `data.attributes.doi` case-insensitively with the requested DOI and
  raises `ResolverError` on absence or mismatch);
* overwriting `content["identifier"]` with the verified requested DOI
  **case preserved** as `{"identifier_value": <requested DOI>,
  "identifier_type": "doi"}`;
* the Statement IRI `https://doi.org/<doi>` and the refusal of a title-less
  record (`ResolverError`).

## Decisions on empty / missing values

* **D1 `title`:** only `titles[0]` is consulted (matching the bespoke path
  `data/attributes/titles/0/title` and `_first_non_empty`). A missing or empty
  `titles` array, or an empty first title, yields `None`; the conditional is
  lazy so no out-of-range indexing occurs. A subsequent non-empty title is
  deliberately **not** scanned (the bespoke path addresses index 0 only). The
  driver raises `ResolverError` ("carries no title") before emitting.
* **D2 `identifier`:** a missing or empty `data.attributes.doi` yields `None`
  (the key is present with null in the map result); the driver's
  `_verify_identifier` raises `ResolverError` instead of emitting. The map
  preserves the source DOI's case; the driver overwrites the value with the
  requested DOI (case preserved).

## Documented omissions

Not mapped in this slice (no regimo slot in scope / no bespoke baseline
mapping), following the bespoke resolver docstring:

> "Only regimo schema slots are emitted (`title` and the inlined typed
> `identifier`); source fields without a regimo slot (publisher, year,
> creators, resource type) stay in the socket ontology for the planned
> linkml-map slice rather than inventing target keys."

* `publisher`, `publicationYear` / `types.resourceType`, `creators` /
  `Creator` — no matching regimo `Publication` slot in the socket scope
  (`regimo-schema.yaml` `Publication` has `title`, `identifier`, `issued`,
  `cites`); remain in `doi-schema.yaml` (`DataCiteAttributes` opaque slots and
  the existing `Publication`/`Creator` stub).
* `issued`, `cites` — not mapped because the bespoke resolver does not emit
  them; mapping `issued` from `publicationYear` would break the Wave 2
  exact-content assertion and is deferred as a documented decision.
* Other DataCite attributes (`subjects`, `language`, `rightsList`,
  `descriptions`, `fundingReferences`, `url`) — kept opaque in the source
  ontology; not mapped.

## Verification

Run from the repo root with the parent `.venv` (linkml-map 0.5.2):

```sh
.venv/bin/python schema/transformations/doi__to__regimo/verify_publication.py
```

`verify_publication.py` (Django-free, no CLI/network) verifies:

* **Contract:** spec id, relative source/target schema paths resolve,
  `class_derivations == ["Publication"]`, README present, source-schema
  extension is backward-compatible, and every fixture key is modelled on its
  source class.
* **Mapping:** the full fixture maps to
  `{"title": "Semantico – Toolchain for literature classification",
  "identifier": {"identifier_value": "10.5445/ir/1000162908",
  "identifier_type": "doi"}}` — identical to the bespoke resolver content
  dict; envelope keys and `issued`/`cites`/`creators` are absent.
* **Synthetic edge cases:** empty/missing `titles`, empty first title, a
  non-empty second title (still `None` — only `titles[0]` is consulted),
  missing/empty `doi` (`identifier` `None`), both missing, and source DOI case
  preservation.
* **Discovery:** `rdmo_steward.transform_registry.discover([Path("schema/transformations")])`
  reports no errors and finds `doi__to__regimo` with the expected id, class
  count and schema paths.

66/66 checks pass (verified 2026-12-19).

## Related cards

REF-011 · socket-publication DOI resolver (bespoke baseline)
