# EDO Transformation Patterns — DOI (DataCite) → Internes Format (temporary log)

> Temporary pattern / provenance log for card **REF-011**
> (`schema/transformations/doi__to__regimo/`). The coordinator merges these
> rows into [`patterns.md`](patterns.md) later. Rule ids are stable (`D1`,
> `D2`, ...). Source is the full DataCite REST API JSON:API document
> (`https://api.datacite.org/dois/<doi>`, fixture
> `testing/doi/datacite-10.5445-ir-1000162908.json`); target is the regimo
> `Publication` class (`schema/target_models/regimo/regimo-schema.yaml`).

## Source → target overview

*Source schema:* `schema/ontology/sockets/socket-publication/doi-schema.yaml`
(extended backward-compatibly for REF-011 with the JSON:API envelope classes
`DataCiteDocument` → `DataCiteResource` → `DataCiteAttributes` →
`DataCiteTitle`).

*Map:* `schema/transformations/doi__to__regimo/map.linkml-map.yaml`
(`id: https://w3id.org/edo/trafos/doi-to-regimo`; class derivation
`Publication` with `populated_from: DataCiteDocument`).

*Bespoke interim baseline:*
`components/socket-publication/src/socket_publication/resolver.py`
(`DATACITE_MAPPING` / `ServiceMapping`: `fields["title"] =
["data/attributes/titles/0/title"]`, `identifier_path =
"data/attributes/doi"`, `_get_path`, `_first_non_empty`, `_verify_identifier`).

## Publication class (from DataCite DOI JSON:API `data.attributes`)

| # | Source (DataCite JSON) | Target (regimo Publication) | Pattern (Category) | 1:1? | Missing → | Provenance |
|---|---|---|---|---|---|---|
| D1 | `data.attributes.titles[0].title` | Publication `title` (`dcterms:title`) | `direct-property-mapping` (Property-Level) | 1:1 | null (map yields `None` for missing/empty `titles` or empty first title; driver raises `ResolverError` "carries no title") | Bespoke `DATACITE_MAPPING.fields["title"] = ["data/attributes/titles/0/title"]` (`_first_non_empty` + `_get_path`) → linkml-map `class_derivations.Publication.slot_derivations.title.expr` (`data.attributes.titles[0].title if data.attributes.titles and data.attributes.titles[0].title else None`) → `verify_publication.py` checks `D1:bespoke_path_title`, `D1:title`, `D1:title_matches_source`, `D1:empty_titles_none`, `D1:missing_titles_none`, `D1:empty_title_none`, `D1:only_first_title_consulted` |
| D2 | `data.attributes.doi` | Publication `identifier` → **Identifier** node (`identifier_value` = DOI, `identifier_type` = `doi`) | `nesting` + `default-injection` (typed Identifier, fixed type `doi`) | 1:1 (DOI string) + derived type | null (map yields `None` for missing/empty `doi`; driver `_verify_identifier` raises `ResolverError` and overwrites with verified requested DOI) | Bespoke `DATACITE_MAPPING.identifier_path = "data/attributes/doi"` (`_verify_identifier`: missing/mismatch raises `ResolverError`; `resolve()` overwrites `content["identifier"]` with the requested DOI case preserved and emits Statement IRI `https://doi.org/<doi>`) → linkml-map `class_derivations.Publication.slot_derivations.identifier.expr` (`{'identifier_value': data.attributes.doi, 'identifier_type': 'doi'} if data.attributes.doi else None`) → `verify_publication.py` checks `D2:bespoke_path_doi`, `D2:identifier`, `D2:identifier_shape`, `D2:identifier_value`, `D2:identifier_type`, `D2:missing_doi_none`, `D2:empty_doi_none`, `D2:doi_case_preserved_from_source`, `A:exact_content` |

> **Envelope (structural context):** the JSON:API envelope `data` → `id`,
> `type`, `attributes` is unwrapped **inside the map** through the source
> schema classes added for REF-011 (`DataCiteDocument.data` →
> `DataCiteResource.attributes` → `DataCiteAttributes`), mirroring the SMS map
> envelope pattern (SMS → regimo REF-008). Provenance: map
> `class_derivations.Publication.populated_from: DataCiteDocument`; verify
> checks `contract:fixture_root_keys_modelled`,
> `contract:fixture_resource_keys_modelled`,
> `contract:fixture_attribute_keys_modelled`, `A:envelope_unwrapped`.

> **Driver responsibilities (outside the map):** HTTP fetch of
> `https://api.datacite.org/dois/<doi>`, JSON parsing and loud `ResolverError`
> on transport/HTTP/JSON failures (CF1-013); DOI prefix normalisation
> (`normalize_doi`); DOI mismatch / missing-DOI verification
> (`_verify_identifier`); overwriting `content["identifier"]` with the verified
> requested DOI (case preserved); Statement IRI `https://doi.org/<doi>`;
> refusing a record without a title. Provenance: bespoke
> `DataCiteResolver.resolve` docstring + implementation; documented in
> `map.linkml-map.yaml` description and `doi__to__regimo/README.md`; verify
> checks `A:exact_content`, `A:no_extra_slots`, `D1:empty_titles_none`,
> `D2:missing_doi_none`.

## Documented omissions

These source fields stay in the socket ontology
(`schema/ontology/sockets/socket-publication/doi-schema.yaml`) and are **not**
mapped in this slice. Provenance for the decision: the bespoke resolver
docstring states: "Only regimo schema slots are emitted (`title` and the
inlined typed `identifier`); source fields without a regimo slot (publisher,
year, creators, resource type) stay in the socket ontology for the planned
linkml-map slice rather than inventing target keys." The Wave 2 socket tests
(`components/socket-publication/tests/test_publication_resolver.py`) assert
the exact content dict `{"title": ..., "identifier": {...}}`.

| # | Source (DataCite JSON) | Target candidate (regimo) | Status | Provenance |
|---|---|---|---|---|
| O1 | `data.attributes.publisher` | none in regimo `Publication` slots in scope (`regimo-schema.yaml` `Publication`: `title`, `identifier`, `issued`, `cites`) | omitted (source ontology slot `publisher` kept) | bespoke resolver docstring ("publisher ... stay in the socket ontology"); map `doi-schema.yaml` `DataCiteAttributes` opaque scalar slot; verify `A:no_extra_slots` |
| O2 | `data.attributes.publicationYear` (and `types.resourceType`) | `issued` candidate only via cast year→date, not emitted by bespoke resolver | omitted; mapping `issued` from `publicationYear` deferred (would break Wave 2 exact-content assertion) | bespoke resolver docstring ("year ... resource type"); `DATACITE_MAPPING.fields` contains only `title`, `identifier_path` only `data/attributes/doi`; verify `A:no_extra_slots` |
| O3 | `data.attributes.creators` / `Creator` (name, givenName, familyName, affiliation) | regimo has no `Creator` class in scope; `Publication` has no creator slot | omitted (source `Creator` class + `DataCiteAttributes.creators` slot kept opaque) | bespoke resolver docstring ("creators ... stay in the socket ontology"); `DATACITE_MAPPING.fields` has no creators entry; verify `A:no_extra_slots` |
| O4 | `subjects`, `language`, `rightsList`, `descriptions`, `fundingReferences`, `url`, `types` | no regimo `Publication` slot in scope | omitted; kept opaque (scalar-range slots) so `dynamic_object` passes values through unmapped | map description; `doi-schema.yaml` `DataCiteAttributes` slot descriptions; verify `contract:fixture_attribute_keys_modelled` (keys modelled, not mapped) and `A:no_extra_slots` |
| O5 | `data.attributes.doi` verification, normalisation, Statement IRI `https://doi.org/<doi>` | Statement IRI / driver concerns | outside the map (driver responsibility) | bespoke `DataCiteResolver.resolve` / `normalize_doi` / `_verify_identifier`; map description; verify `D2:missing_doi_none`, `D2:doi_case_preserved_from_source` |
