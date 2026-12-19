---
id: "REF-013 — Business-imperative movement: move procedural transformation logic out of schema/codegen into plan.yaml"
type: task
priority: medium
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3; feasibility steps 03/08 enrichment)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - transformation
  - procedural
  - abstraction
  - java
  - code-generation
  - orcid
  - linkml
  - linkml-map
---

> **Trigger:** the REF-012 commit (`76782f5`) records the next step:
> *move business logic out from `schema/codegen` into
> `schema/transformations/orcid__to__regimo/plan.yaml`, then create a new card
> to document this procedural abstraction step.* User directive 2026-12-19.

# [[REF-013-business-imperative-movement]] — Business-imperative movement into plan.yaml

## Business Context
> **As a** EDO maintainer / transformation author
> **I want** `schema/codegen/generate_java_transformation.py` to remain a
> **generic** code generator (descriptor loading, LinkML schema validation,
> deterministic plan + template rendering, drift check) while **all
> procedural business/imperative logic for ORCID → regimo lives inside the
> transformation artifact** under
> `schema/transformations/orcid__to__regimo/` (`plan.yaml`, descriptor,
> template, generated class)
> **So that** FEAT-015 holds for procedural transformations too: a
> transformation stays an installable, reviewable artifact, and the codegen
> tree does not become a hidden registry of ORCID-specific rules, target
> slots, enum values and error messages.

## Current state (verified 2026-12-19, code)
- **The transformation artifact exists** under
  `schema/transformations/orcid__to__regimo/`:
  `map.java-class.yaml` (descriptor), `plan.yaml` (`plan_version: 1`, rules
  O1–O6 as structured data), `template/OrcidToRegimo.java.jinja2`,
  checked-in `java/src/main/java/org/edo/transformations/orcid/OrcidToRegimo.java`,
  Maven `java/pom.xml` + Java test, `verify_person.py`, `README.md`.
  Generator `--check` is clean and `verify_person.py` was 54/54 in REF-012
  (A/B against the bespoke `ORCIDResolver` passing).
- **Business logic is still embedded in `schema/codegen/generate_java_transformation.py`:**
  - `DEFAULT_DESCRIPTOR` hardcodes
    `schema/transformations/orcid__to__regimo/map.java-class.yaml`.
  - Hardcoded ORCID target bindings: `TARGET_SLOTS`
    (`Person: name, identifier, affiliated_with`; `Organization: name,
    identifier`; `Identifier: identifier_value, identifier_type`) and
    `IDENTIFIER_TYPE_ENUM = "IdentifierTypeEnum"`.
  - `_validate_source_paths()` traverses ORCID-specific plan sections and
    keys (`identifier.path`, `name.preferred_path` / `given_path` /
    `family_path`, `affiliation.path` / `organization_key` / `name_key`,
    `affiliation.ror.disambiguated_key` / `identifier_key` / `source_key`).
  - `_load_plan()` hardcodes the ORCID plan grammar and constraints (rule
    ids `O1`–`O6`, non-empty `missing_error` texts, non-empty `join_with`,
    `first_with_name is True`, non-empty ROR `prefixes`,
    `identifier_type in ("orcid", "ror")` for identifier and ROR).
  - `_validate_target_schema()` asserts specific target slots and enum
    values `orcid` / `ror`.
  - `_render()` builds ORCID-specific Jinja context keys
    (`identifier_path_expr`, `name_preferred_path_expr`,
    `ror_disambiguated_key_expr`, `name_slot_expr`, …) and binds hardcoded
    target slot names from `TARGET_SLOTS`.
  - `main()` help text and `--descriptor` default name ORCID explicitly.
- **What is already transformation-local:** the imperative Java algorithm
  (name precedence, first employment with named organisation, ROR
  normalisation/regex, Ringgold drop, JSON path helpers) is rendered from
  `template/OrcidToRegimo.java.jinja2` inside the transformation folder —
  the template is an artifact of `orcid__to__regimo`, not of
  `schema/codegen`.
- **Related cards:** [[REF-012-procedural-transformation-java-codegen]],
  [[REF-011-socket-resolver-linkml-maps]],
  [[REF-010-pid-resolvers-socket-enrichment]],
  [[FEAT-015-transformation-registry]],
  [[CF2-004-LinkML-Map]], [[CF1-007-LinkML-descriptions]].

## Scope
1. **Define the generic procedural-plan contract** (documented in
   `schema/codegen/README.md`): a descriptor + a self-describing `plan.yaml`
   that declares the rule ids, source paths, target slot bindings, enum
   constraints, error messages, helper values and the template context the
   transformation requires. The generator validates against this contract
   and against the LinkML schemas, not against ORCID-shaped keys.
2. **Move ORCID-specific business logic into
   `schema/transformations/orcid__to__regimo/plan.yaml`:** target bindings
   (`Person` / `Organization` / `Identifier` slots, `IdentifierTypeEnum`),
   rule ids/constraints (`first_with_name`, enum values `orcid`/`ror`,
   prefix/pattern/type), template context keys and messages. The descriptor
   (not a hardcoded default in the generator) points at the plan, template,
   schemas and java source.
3. **Reduce `schema/codegen/generate_java_transformation.py` to generic
   infrastructure:** descriptor loading (path supplied explicitly), LinkML
   `SchemaView` loading/validation driven by the plan's declared paths and
   target bindings, generic plan-contract validation, deterministic Jinja2
   rendering with plan/provenance context, `--check` drift mode, loud
   `GenerationError`. No ORCID identifiers, paths, slot names, enum values,
   messages or default descriptor.
4. **Keep output and behaviour identical:** regenerated
   `OrcidToRegimo.java` byte-identical (or deterministic and documented);
   `generate_java_transformation.py --check` OK; `verify_person.py` 54/54;
   Maven `test package` green; A/B equivalence of `ORCIDResolver` bespoke
   vs `java-class` unchanged.
5. **Update documentation and references:** `schema/codegen/README.md`
   (generic generator + plan contract), `orcid__to__regimo/README.md`,
   `schema/transformations/patterns_orcid.md`, and card
   [[REF-012-procedural-transformation-java-codegen]] outcome.
6. **Out of scope:** changing ORCID rules O1–O6 or resolver behaviour,
   DOI/ROR/PIDINST maps, new transformations, socket/runner contracts,
   Pigeon UI.

## Done Means…
- `schema/codegen/generate_java_transformation.py` contains no ORCID-specific
  business logic (no hardcoded plan keys, target slots, enum values, rule
  ids, messages or default descriptor); it is generic over procedural
  descriptors/plans following the documented contract.
- All procedural business/imperative logic for ORCID → regimo lives in
  `schema/transformations/orcid__to__regimo/plan.yaml` (plus its descriptor
  and template artifacts).
- `generate_java_transformation.py --check` OK; `verify_person.py` 54/54;
  `mvn -q -B -f schema/transformations/orcid__to__regimo/java/pom.xml test
  package` green; generated Java output unchanged.
- Documentation updated so a future procedural transformation can author a
  plan/template/descriptor without editing `schema/codegen`.

## Notes / Decisions
- **This card is the procedural abstraction step documented after REF-012:**
  REF-012 introduced the `java-class` artifact kind and a working
  plan → generator → template → Java pipeline; the remaining leakage is that
  the generator itself still knows the ORCID plan grammar and target
  bindings. The business-imperative movement removes that leakage.
- **FEAT-015 relation:** the transformation remains an installable artifact
  (descriptor + plan + template + checked-in Java class) executed by generic
  engines (`regimo_core.socket.run_transformation`) — plan.yaml is the
  reviewable procedural counterpart of a linkml-map for rules that are
  inherently imperative.
- **Open points to settle during implementation:** plan contract/versioning
  (e.g. `plan_version: 2` vs additive keys), how validation constraints are
  expressed declaratively in `plan.yaml` (e.g. enum allowed values, required
  rule ids, non-empty checks), whether the generic generator exposes a
  declarative template-context mapping from plan keys, and how other future
  imperative transformations reuse the same contract.

## Outcome (2026-12-19)

- **Generic generator achieved.** `schema/codegen/generate_java_transformation.py`
  now carries no ORCID-specific logic: removed `DEFAULT_DESCRIPTOR`,
  `TARGET_SLOTS`, `IDENTIFIER_TYPE_ENUM`, the ORCID-shaped
  `_validate_source_paths` / `_validate_target_schema` / `_load_plan` grammar
  and the ORCID template-context keys. It now:
  - discovers every `schema/transformations/*/map.java-class.yaml`
    (`--descriptor <path>` optional to select one);
  - validates the plan metadata (`plan_version`, `id`, `source_class`,
    `target_class`, `contract`) and the self-describing plan contract:
    `contract.source_paths` (`ref`, `append_refs`, `must_end_on_class`,
    `label`), `contract.required_true`, `contract.enum_fields`,
    `target_bindings`, `target_enums` — walked/checked through LinkML
    `SchemaView` on the source and target schemas;
  - renders deterministically with a generic context (`plan` + provenance) and
    the `java_string` / `java_string_list` Jinja filters.
- **Business logic moved into the artifact.**
  `schema/transformations/orcid__to__regimo/plan.yaml` is now
  self-describing: added `target_bindings` (Person/Organization/Identifier),
  `target_enums` (`IdentifierTypeEnum` with `permitted: [orcid, ror]` and
  slot binding) and `contract` (`source_paths` with `append_refs`,
  `required_true: [affiliation.first_with_name]`, `enum_fields`). The rule
  keys O1–O6 are unchanged.
  `template/OrcidToRegimo.java.jinja2` now reads the plan directly
  (`plan.identifier.path | java_string_list`, `plan.target_bindings.*`, …)
  instead of generator-supplied `*_expr` variables.
- **Verification:**
  - `generate_java_transformation.py --check` OK (discovery, and with
    `--descriptor`);
  - generated `OrcidToRegimo.java` differs from the REF-012 baseline only in
    the `plan.yaml` sha256 provenance header line (body byte-identical);
  - `schema/transformations/orcid__to__regimo/verify_person.py` →
    **54/54 checks passed**;
  - `mvn -q -B -f schema/transformations/orcid__to__regimo/java/pom.xml test
    package` green.
- **Documentation updated:** `schema/codegen/README.md` (generic generator +
  self-describing plan contract), `orcid__to__regimo/README.md`,
  `patterns_orcid.md` provenance, `schema/transformations/README.md`
  `map.java-class.yaml` convention.

## Traceability
- Preceding commits 2026-12-19: `76782f5` (REF-010..REF-012; commit message
  records this next step) and `76d01bd` (REF-008; commit message repeats
  the next step).
- User directive 2026-12-19: document and perform the business-imperative
  movement.
- Cards: [[REF-012-procedural-transformation-java-codegen]],
  [[REF-011-socket-resolver-linkml-maps]],
  [[REF-010-pid-resolvers-socket-enrichment]],
  [[FEAT-015-transformation-registry]], [[CF2-004-LinkML-Map]].
- Generalisation to RDMO documented in
  [[REF-014-rdmo-to-madmp-declarative-feasibility]] (`rdmo__to__madmp`,
  procedural `java-class` recommended, path decision open in REF-009).
- Code: `schema/codegen/generate_java_transformation.py`,
  `schema/codegen/README.md`,
  `schema/transformations/orcid__to__regimo/plan.yaml`,
  `schema/transformations/orcid__to__regimo/map.java-class.yaml`,
  `schema/transformations/orcid__to__regimo/template/OrcidToRegimo.java.jinja2`,
  `schema/transformations/orcid__to__regimo/java/`,
  `schema/transformations/orcid__to__regimo/verify_person.py`,
  `schema/transformations/patterns_orcid.md`,
  `core/src/regimo_core/socket.py`.
