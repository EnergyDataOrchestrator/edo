# ROR → regimo — pattern log (REF-011, temporary)

> Temporary pattern/provenance log for the socket-resolver maps authored under
> card **REF-011** (2026-12-19). It follows the rule-table format of
> [`patterns.md`](patterns.md) and will be merged into it later; `patterns.md`
> is intentionally not edited in this slice.

Map folder: [`ror__to__regimo/`](ror__to__regimo/) — specification
`ror__to__regimo/map.linkml-map.yaml`, id
`https://w3id.org/edo/trafos/ror-to-regimo`.

Canonical source schema:
`schema/ontology/sockets/socket-publisher/ror-organization-schema.yaml`
(root class `RorRecord` `{id, names: RorName[{value, types}], types}`, added
alongside the existing `Organization` stub). The socket-founder stub
`ror-funder-schema.yaml` keeps `Funder`/`FundingAward` and documents the
canonical source. Target schema:
`schema/target_models/regimo/regimo-schema.yaml` (`Organization`, `Funder`,
`Identifier`).

## Rules

| # | Source (ROR v2 record) | Target (regimo) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| R1 | `names/?types=ror_display/value` | Organization/Funder `name` | `direct-property-mapping` (list selector, first `ror_display` entry) | 1:1 | fall back to R2 (lazy conditional; `case()` is eager) |
| R2 | `names/?types=label/value` | Organization/Funder `name` | `direct-property-mapping` (fallback, first `label` entry) | 1:1 | fall back to R3 |
| R3 | `names/*/value` (first entry) | Organization/Funder `name` | `direct-property-mapping` (fallback, first name value) | 1:1 | map yields `None`; driver raises loud `ResolverError` (no fabricated name) |
| R4 | `id` | Organization/Funder `identifier` → **Identifier** node (`identifier_value` = bare lowercase ROR id, `identifier_type` = `ror`) | `nesting` + identifier normalisation/type injection | 1:1 (URI → bare id) | map omits when `id` absent; driver verifies/refuses loudly |

> **Both derivations reuse the same rules.** `Organization` and `Funder` are
> two `class_derivations` both `populated_from: RorRecord`, applying the same
> R1–R4 expressions and producing the same `name` + `identifier` dict. Because
> `populated_from` is shared, callers must pass an explicit
> `class_derivation=` (the linkml-map-seed ambiguity lesson).

> **Funder `types` filtering is driver-side.** The map deliberately does not
> filter on `types`: socket-founder applies
> `required_types=("funder",)` (`ROR_FUNDER_MAPPING` in
> `components/socket-founder/src/socket_founder/resolver.py`,
> `_check_required_types` and search-candidate filtering), refusing a
> non-funder record loudly with `ResolverError`. That refusal is covered by
> `components/socket-founder/tests/test_founder_resolver.py`, not by the map
> verify scripts; both verify scripts prove a non-funder record still maps to
> the same shape.

> **Other driver responsibilities (not in the map):** HTTP fetch with
> injectable transport; identifier normalisation/validation and mismatch
> verification (each resolver overwrites `content["identifier"]` with the
> verified bare id); name search and ambiguity handling; loud `ResolverError`;
> Statement IRI `https://ror.org/<id>`; `Notification`/publish contract.

## Provenance: bespoke baseline → linkml-map → verify

Bespoke baselines (REF-010 interim, kept runnable for A/B comparison):

* `components/socket-publisher/src/socket_publisher/resolver.py` —
  `ROR_MAPPING = ServiceMapping(name="ror", identifier_path="id",
  identifier_type="ror", iri_base=..., fields=(FieldRule("name",
  ("names/?types=ror_display/value",)), FieldRule("name",
  ("names/?types=label/value",)), FieldRule("name", ("names/*/value",))))`.
* `components/socket-founder/src/socket_founder/resolver.py` —
  `ROR_FUNDER_MAPPING` (same three `FieldRule`s plus
  `required_types=("funder",)`; `identifier_path="id"`,
  `identifier_type="ror"`).

| Rule | Bespoke baseline | linkml-map derivation / slot_derivation | Verify script checks |
|---|---|---|---|
| R1 | `ROR_MAPPING` / `ROR_FUNDER_MAPPING` first `FieldRule("name", ("names/?types=ror_display/value",))` | `Organization.name`, `Funder.name` — first list-comprehension branch | `verify_organization.py`: `R1/R4:funder_fixture_maps`, `R1:ror_display_selected_over_first_acronym`; `verify_funder.py`: `R1/R4:funder_fixture_maps`, `R1-R4:organization_and_funder_identical` |
| R2 | second `FieldRule("name", ("names/?types=label/value",))` | `Organization.name`, `Funder.name` — second branch | `verify_organization.py`: `R2:label_fallback`; `verify_funder.py`: `R2:label_fallback` |
| R3 | third `FieldRule("name", ("names/*/value",))` | `Organization.name`, `Funder.name` — third branch (`names[0].value` guarded) | `verify_organization.py`: `R3:first_name_fallback`, `R1-R3:empty_names_yields_no_name`, `R1-R3:absent_names_yields_no_name`; `verify_funder.py`: `R3:first_name_fallback` |
| R4 | `identifier_path="id"`, `identifier_type="ror"`, `normalize_ror`, `_verify_identifier`, `content["identifier"] = {...}` | `Organization.identifier`, `Funder.identifier` — `id.replace("https://ror.org/", "").strip("/").lower()` + `identifier_type: "ror"` | `verify_organization.py`: `R4:bare_lowercase_identifier`; `verify_funder.py`: `R1/R4:funder_fixture_maps` (expected `018mejw64`) |

Driver-only behaviours remain in the resolvers and are **not** rules of the
map: `required_types=("funder",)` filtering (socket-founder), HTTP fetch,
name search/ambiguity, mismatch verification, loud `ResolverError`,
`Statement(iri="https://ror.org/<id>", ...)`.

## Omitted fields

No regimo slot in the v0.2 `Organization`/`Funder` classes (out of RESOLVER
scope; retained in the source schema stubs for future slices):

| ROR v2 field | Reason |
|---|---|
| `aliases` (non-display `names[]` entries) | no regimo slot emitted by the resolvers |
| `country` | no regimo slot |
| `website` | no regimo slot |
| `grant_symbol` | no regimo slot (funder-specific, future slice) |

## Fixtures and verification

Fixtures: `testing/sockets/ror/{ror-record-funder.json,
ror-record-label-only.json, ror-record-minimal.json,
ror-record-non-funder.json}`.

```sh
.venv/bin/python schema/transformations/ror__to__regimo/verify_organization.py
.venv/bin/python schema/transformations/ror__to__regimo/verify_funder.py
```

Both scripts run `rdmo_steward.transform_registry.discover` (clean, spec found
with id `https://w3id.org/edo/trafos/ror-to-regimo`, class count 2).
