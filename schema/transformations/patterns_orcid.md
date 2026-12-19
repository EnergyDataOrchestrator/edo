# ORCID → regimo — pattern log (REF-012, procedural java-class)

> Temporary pattern/provenance log for the socket-resolver ORCID map authored
> under card **REF-012** (2026-12-19). It follows the rule-table format of
> [`patterns.md`](patterns.md) and will be merged into it later; `patterns.md`
> is intentionally not edited in this slice.

Map folder: [`orcid__to__regimo/`](orcid__to__regimo/) — **procedural**
java-class transformation, descriptor
`orcid__to__regimo/map.java-class.yaml` (kind `java-class`), id
`https://w3id.org/edo/trafos/orcid-to-regimo`, rule plan
`orcid__to__regimo/plan.yaml`.

Canonical source schema:
`schema/ontology/sockets/socket-publisher/orcid-schema.yaml` (wire classes
`OrcidPublicRecord` → `OrcidIdentifier`, `OrcidPerson` → `OrcidName`,
`OrcidValue`, `ActivitiesSummary` → `Employments` → `AffiliationGroup` →
`SummaryEntry` → `EmploymentSummary` → `OrcidOrganization` →
`DisambiguatedOrganization`). Target schema:
`schema/target_models/regimo/regimo-schema.yaml` (`Person`,
`Organization`, `Identifier`).

> **Why this is not a linkml-map (the REF-011 finding).** The declarative
> `orcid__to__regimo` attempt failed on the ORCID v3.0 public API record:
> the payload keys are hyphenated at every level (`orcid-identifier`,
> `credit-name`, `activities-summary`, `disambiguation-source`), which are
> unreachable as linkml-map expression variables while underscore aliases
> resolve to `None`; the rules are imperative control flow (name precedence,
> first employment with a named organisation, conditional ROR derivation),
> not expressible as lazy per-slot expressions without engine-level hacks
> (`case()` evaluates eagerly). REF-012 therefore introduces the second
> transformation artifact kind **java-class**: a structured plan +
> Jinja2 template are rendered into a checked-in Java class by
> `schema/codegen/generate_java_transformation.py`, and the shared runner
> `regimo_core.socket.run_transformation` dispatches on the descriptor kind.

## Rules

| # | Source (ORCID v3.0 record) | Target (regimo) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| O1 | `orcid-identifier/path` | `Person.identifier` → **Identifier** node (`identifier_value` = bare ORCID iD, `identifier_type` = `orcid`) | `direct-property-mapping` + identifier normalisation/type injection | 1:1 | transformation raises loud `TransformationException` ("no persistent identifier"); driver `_verify_identifier` raises loud `ResolverError` on missing/mismatch |
| O2 | `person/name/credit-name/value` else `person/name/given-names/value` + `" "` + `person/name/family-name/value` | `Person.name` | `conditional-precedence` + string join (procedural) | n:1 | fall back to given+family; empty both → O3 |
| O3 | no `credit-name` and no `given-names`/`family-name` | `Person.name` (error) | `missing-value-refusal` | — | transformation raises loud `TransformationException` ("no name"); driver maps to `ResolverError` |
| O4 | first `activities-summary/employments/affiliation-group/*/summaries/*/employment-summary` whose `organization/name` is non-empty → `affiliated_with.name` | `Person.affiliated_with` → **Organization** node `name` | `list-selection` + `nesting` (first matching element) | 1:1 (first match) | no matching summary → `affiliated_with` omitted (no fabricated organisation) |
| O5 | `organization/disambiguated-organization/disambiguated-organization-identifier` when `disambiguation-source == "ROR"` or the identifier contains `ror.org/` (prefixes `https://ror.org/`, `http://ror.org/`, `ror.org/`, `ror:` stripped, lowercased, `^0[a-z0-9]{8}$`) | `affiliated_with.identifier` → **Identifier** node (`identifier_value` = bare ROR id, `identifier_type` = `ror`) | `conditional-derivation` + identifier normalisation/type injection | 1:1 | no matching disambiguated organisation → identifier omitted (name-only affiliation) |
| O6 | disambiguated organisation with a non-ROR source (e.g. `Ringgold`) or non-ROR identifier | `affiliated_with.identifier` (dropped) | `conditional-drop` | — | Ringgold/non-ROR identifier is dropped; affiliation keeps its name without `identifier` |

> **Procedural ordering matters.** O4 selects the first employment summary
> with a named organisation; O5 derives the ROR identifier from that same
> summary; O6 drops any non-ROR identifier (Ringgold) rather than
> mis-typing it as `ror`. These guards are ordered `if`/`continue`/`return`
> statements in the generated class — the structural reason a linkml-map slot
> expression cannot carry them.

> **Both derivations reuse the same rules.** The generated class emits the
> `Person` content dict (`name`, optional `affiliated_with` with optional
> `identifier`, `identifier`). `Organization`/`Identifier` are nested nodes
> built by the same procedural path.

> **Other driver responsibilities (not in the transformation):** HTTP fetch
> of `https://pub.orcid.org/v3.0/<orcid>` with injectable transport;
> ORCID iD normalisation (`normalize_orcid`) and validation;
> requested-vs-record identifier verification (`_verify_identifier`: missing
> identifier or mismatch raises loud `ResolverError`) and overwriting the
> emitted `identifier.identifier_value` with the verified requested ORCID;
> `Statement` IRI `https://orcid.org/<orcid>`; name search/ambiguity
> handling (`resolve_name`); loud `ResolverError` mapping of transformation
> failures; `Notification`/publish contract.

## Provenance: bespoke baseline → procedural java-class → verify

Bespoke baseline (REF-010 interim, kept runnable for A/B comparison,
`method="bespoke"`):

* `components/socket-publisher/src/socket_publisher/resolver.py` —
  `ORCID_MAPPING = ServiceMapping(name="orcid", ...)` with `FieldRule`s for
  `name` (credit-name precedence, given+family fallback) and the
  affiliation/ROR derivation helpers `_map_fields`, `_map_affiliation`,
  `_affiliation_ror`, plus `_verify_identifier`.

Procedural java-class path (REF-012, `method="java-class"`):

* `schema/transformations/orcid__to__regimo/plan.yaml` — structured,
  self-describing source of rules O1–O6 (paths, join, guards, error
  messages, ROR regex/prefixes) plus the generic generator contract
  (`target_bindings`, `target_enums`, `contract`).
* `schema/transformations/orcid__to__regimo/template/OrcidToRegimo.java.jinja2`
  — code template rendering the plan into Java.
* `schema/codegen/generate_java_transformation.py` — generic generator
  (REF-013): discovers `map.java-class.yaml` descriptors, validates the
  self-describing plan against the source/target LinkML schemas and renders the
  class (deterministic; `--check` fails on drift). Carries no ORCID-specific
  rules.
* `schema/transformations/orcid__to__regimo/java/.../OrcidToRegimo.java` —
  checked-in generated class (never hand-edited).
* `core/src/regimo_core/socket.py` — shared runner
  (`resolve_transformation_path`, `run_java_class`, `run_transformation`)
  used by the socket and by every verify script.
* `components/socket-publisher/src/socket_publisher/resolver.py` —
  `ORCIDResolver(method="java-class")` dispatches to the shared runner.

| Rule | Bespoke baseline | Procedural plan / generated class | Verify script checks |
|---|---|---|---|
| O1 | `ORCID_MAPPING` identifier path/type + `_verify_identifier` overwrite | `plan.yaml` `identifier.path`, `identifier_type: orcid`; `OrcidToRegimo.transform` `IDENTIFIER_PATH` guard | `verify_person.py`: `A:*`, `loud:bespoke_missing_identifier`, `loud:java_missing_identifier`, `loud:bespoke_identifier_mismatch`, `loud:java-class_identifier_mismatch` |
| O2 | `ORCID_MAPPING` `FieldRule("name", ...)` precedence + `_map_fields` join | `plan.yaml` `name.preferred_path` / `given_path` / `family_path` / `join_with: " "`; `resolveName` in `OrcidToRegimo` | `verify_person.py`: `A:bespoke_expected:*`, `A:java_matches_bespoke:*`, `A:driver_content_equal:*` |
| O3 | `_map_fields` loud `ResolverError` when no name | `plan.yaml` `name.missing_error`; `TransformationException` in `resolveName` | `verify_person.py`: `loud:bespoke_missing_name`, `loud:java_missing_name` |
| O4 | `_map_affiliation` first employment with non-empty organization name | `plan.yaml` `affiliation.path`, `first_with_name: true`; `mapAffiliation` in `OrcidToRegimo` | `verify_person.py`: `A:*ringgold*`, `A:*ror*` (affiliation selected), `A:*credit-name*` (no affiliation) |
| O5 | `_affiliation_ror` ROR disambiguation/`ror.org/` prefix strip + `^0[a-z0-9]{8}$` | `plan.yaml` `affiliation.ror` (`source_value: ROR`, `identifier_marker: ror.org/`, `prefixes`, `pattern`, `identifier_type: ror`); `affiliationRor` in `OrcidToRegimo` | `verify_person.py`: `A:java_matches_bespoke:orcid-record-ror.json`, `A:driver_content_equal:orcid-record-ror.json` |
| O6 | `_affiliation_ror` returns empty for non-ROR source (Ringgold) | `plan.yaml` `affiliation.ror.drop_rule_id: O6`; `affiliationRor` drop branch | `verify_person.py`: `A:java_matches_bespoke:orcid-record-ringgold.json`, `A:driver_content_equal:orcid-record-ringgold.json` |

Driver-only behaviours remain in the resolver and are **not** rules of the
transformation: HTTP fetch, ORCID iD normalisation/validation, requested-vs-
record mismatch verification, overwrite of the verified identifier,
`Statement` IRI `https://orcid.org/<orcid>`, name search/ambiguity, loud
`ResolverError`, `Notification`/publish/dry-run.

## Omitted fields

No regimo slot in the v0.2 `Person` class / out of RESOLVER scope (retained
in the source schema wire classes for future slices):

| ORCID v3.0 field | Reason |
|---|---|
| `person/biography`, `keywords`, `researcher-urls` | no regimo slot emitted by the resolver |
| `activities-summary/educations`, `works`, `fundings`, `peer-reviews` | no regimo slot in the Person resolver scope |
| additional employments beyond the first named summary | first-match policy (O4) |
| `external-identifiers` | not carried into regimo `Person` content |
| `emails` | no regimo slot in the Person resolver scope |

## Fixtures and verification

Fixtures: `testing/sockets/orcid/`:

* `orcid-record-ringgold.json` — Ringgold-only affiliation (O4 name, O6 drop).
* `orcid-record-ror.json` — ROR disambiguated affiliation (O4 name, O5 ROR id
  `04t5xt781`).
* `orcid-record-credit-name.json` — `credit-name` precedence (O2), no
  affiliations.
* `orcid-record-no-name.json` — missing name (O3 loud error).

```sh
.venv/bin/python schema/codegen/generate_java_transformation.py --check
.venv/bin/python schema/transformations/orcid__to__regimo/verify_person.py
```

`verify_person.py` runs `rdmo_steward.transform_registry.discover` (clean,
spec found with kind `java-class`, id
`https://w3id.org/edo/trafos/orcid-to-regimo`, java_class
`org.edo.transformations.orcid.OrcidToRegimo`), checks the descriptor
contract and plan rule ids O1–O6, runs the generator `--check`, verifies the
A/B equivalence of the bespoke `ORCIDResolver` and the Java-class
transformation on all shared fixtures, and asserts the loud failures
(missing name, missing identifier, identifier mismatch) on both methods.
