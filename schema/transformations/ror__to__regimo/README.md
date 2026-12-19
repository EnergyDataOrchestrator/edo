# ror__to__regimo — ROR v2 record → regimo

> Authored 2026-12-19 under card **REF-011**. The declarative replacement for
> the interim bespoke ROR mapping tables:
> `ROR_MAPPING` in `components/socket-publisher/src/socket_publisher/resolver.py`
> and `ROR_FUNDER_MAPPING` in
> `components/socket-founder/src/socket_founder/resolver.py`
> (REF-010 output). Target schema:
> `schema/target_models/regimo/regimo-schema.yaml` (`Organization`, `Funder`,
> `Identifier`).

**Specification:** [`map.linkml-map.yaml`](map.linkml-map.yaml) — the single
container of the transformation logic (linkml-map
TransformationSpecification, rules R1–R4 logged in
[`../patterns_ror.md`](../patterns_ror.md); the log is temporary and merged
into `../patterns.md` later).

## Canonical source-schema decision

**One canonical source schema:**
`schema/ontology/sockets/socket-publisher/ror-organization-schema.yaml`.

The ROR REST API returns one ROR v2 record shape for both sockets; splitting
the record across the two socket stubs would duplicate it. The canonical
schema therefore gains a root record class alongside the existing
`Organization` stub (kept unchanged for backward compatibility):

* `RorRecord` — root class, slots `id`, `names`, `types`.
* `RorName` — non-root entry class for `names[]`, slots `value`, `types`.

`schema/ontology/sockets/socket-founder/ror-funder-schema.yaml` keeps its
existing `Funder`/`FundingAward` classes/slots and now documents that the
declarative `ror__to__regimo` map derives regimo `Funder` from the canonical
`RorRecord` in `ror-organization-schema.yaml`; funder-type filtering is a
driver concern.

`schema/ontology` is a git submodule — the two stub files were extended
backward-compatibly (file edits only in this slice; commit per the submodule
convention).

## Class derivations (and the explicit-selection rule)

The map declares **two class derivations**, both populated from the same
canonical source root class `RorRecord`:

| Target derivation | `populated_from` | Rules | Verify script |
|---|---|---|---|
| `Organization` | `RorRecord` | R1–R4 (`name`, `identifier`) | `verify_organization.py` |
| `Funder` | `RorRecord` | R1–R4 (`name`, `identifier`) | `verify_funder.py` |

Both derivations apply the identical rules and produce the same
`{"name": ..., "identifier": {"identifier_value": ..., "identifier_type": "ror"}}`
dict. Because two derivations share `populated_from`, `map_object(src,
source_type="RorRecord")` is ambiguous and raises (the linkml-map-seed
lesson): **every caller must pass an explicit `class_derivation=`**.

## Rules compiled in the map

* **R1–R3 `name`** — `ror_display` selector (`names/?types=ror_display/value`),
  else `label` fallback (`names/?types=label/value`), else the first
  `names/*/value`; `None` when no names are present. Implemented as a lazy
  conditional with list comprehensions over the declared `RorName` entries
  (`case()` evaluates eagerly and is not used).
* **R4 `identifier`** — bare lowercase ROR id derived from the record `id`
  (`https://ror.org/018mejw64` -> `018mejw64`) with `identifier_type: ror`.

## Driver responsibilities (outside the map)

* **HTTP fetch** from the ROR API (`https://api.ror.org/v2/organizations/`)
  with an injectable transport.
* **Identifier normalisation/verification** — each resolver verifies and
  normalises the requested ROR id against the record `id` and overwrites
  `content["identifier"]` with the verified bare id
  (`_verify_identifier` in the resolvers).
* **Name search / ambiguity** handling.
* **Funder type filtering** — socket-founder uses
  `required_types=("funder",)` (`ROR_FUNDER_MAPPING`,
  `_check_required_types` and search-candidate filtering). The map
  deliberately does **not** filter on `types`; a non-funder record maps to
  the same shape here and the loud `ResolverError` refusal is asserted in
  `components/socket-founder/tests/test_founder_resolver.py`.
* **Loud `ResolverError`** on every gap (missing name, identifier mismatch,
  malformed body, etc.).
* **Statement IRI** `https://ror.org/<id>` and the `Notification`/publish
  contract.

## Documented omissions

Fields with no regimo slot / out of RESOLVER scope are omitted (and stay in
the source schema stubs for future slices):

* `aliases` (all non-display name entries),
* `country`,
* `website`,
* `grant_symbol`.

## Fixtures

`testing/sockets/ror/`:

* `ror-record-funder.json` — acronym first, `ror_display` second,
  `types: ["funder", "nonprofit"]`, id `https://ror.org/018mejw64`.
* `ror-record-label-only.json` — no `ror_display`, label fallback.
* `ror-record-minimal.json` — single alias name, no `types` key, first-name
  fallback.
* `ror-record-non-funder.json` — `types: ["nonprofit"]`, id
  `https://ror.org/0000000aa` (driver-filter case).

## Verification

Run from the repo root with the parent `.venv` (linkml-map 0.5.2):

```sh
.venv/bin/python schema/transformations/ror__to__regimo/verify_organization.py
.venv/bin/python schema/transformations/ror__to__regimo/verify_funder.py
```

* **`verify_organization.py`** — `discover` clean; contract (id, relative
  schema paths resolve, `Organization` + `Funder` derivations, README,
  canonical `RorRecord`/`RorName` classes, documented driver filter/omitted
  fields); maps `ror-record-funder.json` with explicit
  `class_derivation=derivation(tr, "Organization")` to the expected literal;
  `ror_display` wins over the first acronym; label and first-name fallbacks;
  synthetic empty/absent names -> `None`; non-funder record maps the same
  shape (filtering driver-side, documented).
* **`verify_funder.py`** — maps `ror-record-funder.json` with explicit
  `class_derivation=derivation(tr, "Funder")` to the same expected literal;
  confirms the Funder derivation reuses the R1–R3 fallbacks and matches the
  Organization derivation; non-funder record still maps (the loud
  `required_types=("funder",)` refusal belongs to the socket-founder tests);
  `discover` clean.
* **Discovery:** `rdmo_steward.transform_registry.discover([Path("schema/transformations")])`
  reports no errors and finds `ror__to__regimo` with id
  `https://w3id.org/edo/trafos/ror-to-regimo`.

## Related cards

REF-010 (interim bespoke mapping tables) · REF-011 (declarative maps and
shared map runner) · FEAT-015 (linkml-map-first).
