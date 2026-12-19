---
id: "REF-012 — Procedural transformation plans generated as Java classes (ORCID → regimo case)"
type: task
priority: medium
assignee: "@me"
status: done
epic: "Pigeon steward interface ([[Pigeon Context Map]] §7, Phase 3; feasibility steps 03/08 enrichment)"
created: 2026-12-19
tags:
  - task
  - pigeon
  - pid
  - enrichment
  - sockets
  - transformation
  - code-generation
  - java
  - linkml
  - linkml-map
  - procedural
  - orcid
---

> **Trigger:** the declarative `orcid__to__regimo` linkml-map attempt under
> [[REF-011-socket-resolver-linkml-maps]] failed (2026-12-19): the ORCID →
> regimo mapping could not be expressed acceptably as a linkml-map
> TransformationSpecification. User directive 2026-12-19: *in many cases
> transformations are not expressible in a declarative way but only in
> procedural (imperative) style. Use the LinkML description of ORCID, the
> LinkML description of regimo and a Java code template to generate
> automatically a transformation plan, i.e. a Java class. The socket should
> register that it provides a Java class instead of a linkml-map. Use LinkML
> capabilities to generate code for this.*

# [[REF-012-procedural-transformation-java-codegen]] — Procedural transformation plans generated as Java classes

## Business Context
> **As a** data steward / EDO maintainer
> **I want** transformations that cannot be expressed faithfully as a
> declarative linkml-map (first case: ORCID → regimo) to be **generated as
> procedural Java transformation classes** from the LinkML descriptions of
> the source (ORCID) and target (regimo) schemas via a Java code template,
> and the providing socket to **register a `java-class` implementation
> instead of a linkml-map**
> **So that** the FEAT-015 paradigm (mapping logic is an installable
> artifact, engines are generic drivers) still holds when the rules are
> inherently imperative — without forcing them into unmaintainable
> expression strings or hiding them in hand-written resolver code.

## Current state (verified 2026-12-19)
- **Declarative failure recorded in [[REF-011-socket-resolver-linkml-maps]].**
  `schema/transformations/orcid__to__regimo/` does not exist. The ORCID slice
  of REF-011 was attempted and aborted; DOI, ROR and PIDINST maps did succeed
  declaratively (`schema/transformations/{doi,ror,pidinst}__to__regimo/`).
- **Concrete verified obstacles (why ORCID is procedural):**
  - ORCID v3.0 public records use **hyphenated JSON keys at every level**:
    `orcid-identifier`, `person.name.credit-name`
    (`person.name.given-names` / `family-name`),
    `activities-summary.employments.affiliation-group[].summaries[].employment-summary.organization.disambiguated-organization`
    (`disambiguation-source`,
    `disambiguated-organization-identifier`). LinkML accepts hyphenated slot
    names, but **linkml-map's expression evaluator cannot reference them as
    variables**: underscore aliases (`orcid_identifier`, `activities_summary`,
    `credit_name`, …) resolve to `None` (prototyped with the installed
    linkml-map 0.5.2 `ObjectTransformer`). The only workaround is declaring
    the subtrees as opaque scalar `string` slots and embedding raw-dict
    subscripts such as `person["name"]["credit-name"]["value"]` — neither
    declarative nor robust.
  - The rules are **imperative control flow**, not path projections:
    - name precedence: `credit-name` if present/non-empty, else join
      non-empty `given-names` + `family-name` with `" "` (`_map_fields`
      `FieldRule(join=" ")` in `ORCIDResolver`);
    - affiliation: **iterate** every
      `.../affiliation-group/*/summaries/*/employment-summary`, skip entries
      whose `organization.name` is empty, and take the **first** matching
      organization (`_map_affiliation`);
    - conditional identifier derivation: emit a ROR identifier only when
      `disambiguation-source` is `ROR` **or** the identifier contains
      `ror.org/`; strip the prefix, **validate** the 9-char ROR regex
      (`_affiliation_ror` / `normalize_ror`), and drop Ringgold ids.
  - **Draft spec mismatch:** an externally shaped draft map
    (`source_schema: https://w3id.org/orcid-linkml/orcid_record`,
    underscore names like `credit_name` / `external_identifiers`,
    `target_schema: .../internal-format`, an undefined
    `extract_doi_or_primary_id`, extra `Work`/`Funding`/`Funder`
    derivations) does not match the local
    `schema/ontology/sockets/socket-publisher/orcid-schema.yaml` or the actual
    ORCID v3.0 record shape/fixtures and is not runnable.
  - The bespoke baseline/oracle is
    `components/socket-publisher/src/socket_publisher/resolver.py`
    (`ORCID_MAPPING`, `ORCIDResolver`, `_map_affiliation`,
    `_affiliation_ror`, identifier verification, `Statement` IRI
    `https://orcid.org/<id>`) with tests in
    `components/socket-publisher/tests/test_publisher_resolver.py` and
    `test_publisher_wiring.py`.
- **LinkML code-generation capabilities are available:** installed `linkml`
  ships `linkml.generators.javagen.JavaGenerator` (plus `pythongen`,
  `python`, `projectgen`, and a generator API for custom templates). Existing
  Java/Maven projects in the repo: `schema/crating/pom.xml` (Java 17+,
  `ro-crate-java` probe) and `infrastructure/pigeon/pom.xml` (Spring Boot).
- **Registration/runner today is linkml-map-only:**
  - `schema/transformations/README.md` and
    `components/socket-rdmo/rdmo-steward/src/rdmo_steward/transform_registry.py`
    recognise only `map.linkml-map.yaml` folders and require `id`,
    `source_schema`, `target_schema`, `class_derivations`.
  - `core/src/regimo_core/socket.py` exposes `run_map(...)` (linkml-map via
    `ObjectTransformer`) and `EmitMap`/`IngestMap` carry only a `spec_ref`
    string; there is **no implementation-kind concept** (`linkml-map` vs
    `java-class`) and no Java execution path.
- **Source/target LinkML schemas:** source
  `schema/ontology/sockets/socket-publisher/orcid-schema.yaml` (stub
  `Person`/`Employment`/`Work`), target
  `schema/target_models/regimo/regimo-schema.yaml`
  (`Person`/`Organization`/`Identifier`, `IdentifierTypeEnum` includes
  `orcid` and `ror`).

## Scope
1. **Java code template + LinkML schemas → transformation plan.** Build a
   reproducible Python generator/template (using LinkML's generator
   capabilities — `linkml.generators.javagen.JavaGenerator` and/or a custom
   LinkML generator/template) that takes the LinkML description of ORCID and
   the LinkML description of regimo and emits a **Java transformation class**
   (the procedural plan). The procedural rules (name precedence, first named
   affiliation, ROR/Ringgold condition/normalisation/validation, identifier
   typing) must be structured inputs to the template/generator (plan
   parameters or a small plan description) so generation is deterministic
   and reviewable; done-by-hand Java edits are not the artifact.
2. **Generated ORCID → regimo Java class.** Deliver the generated Java source
   for ORCID → regimo `Person` (with `name`, `identifier`,
   `affiliated_with` incl. conditional ROR identifier) under a deterministic
   transformation artifact location (decide: descriptor file + generated
   source; proposed folder
   `schema/transformations/orcid__to__regimo/`), with Java unit tests against
   fixtures mirroring the resolver tests (Ringgold affiliation → name only;
   ROR affiliation → name + `ror` identifier `04t5xt781`; credit-name
   precedence; no affiliation omitted; missing name → loud error) and a
   compile check (`mvn -q compile`, Java 17+).
3. **Socket registers a `java-class` instead of a linkml-map.** Extend the
   transformation discovery/registry and socket declaration so a
   transformation implementation declares its artifact kind (`linkml-map`
   default, or `java-class`) plus the Java class reference (fully-qualified
   class name / artifact coordinate / path), source & target schema ids, and
   generator provenance (template + schema versions/checksums). The socket
   (`EmitMap`/`IngestMap` `spec_ref` or declaration snapshot) records that
   the socket provides a Java class; `rdmo_steward.transform_registry`
   (or its successor) must discover and validate both kinds loudly, and
   `schema/transformations/README.md` must document the convention.
4. **Execution integration.** Define and implement how the generated Java
   class is executed generically (e.g. Java runner invoked by the socket /
   JVM bridge / CLI contract) and returns the regimo statement payload on the
   existing bus contract (`edo.pid.v1`, `Notification.emit`, `Socket.publish`).
   Keep HTTP fetch, transport injection, identifier normalisation and
   mismatch verification (where driver-side), loud `ResolverError`-equivalent
   failures, and notification/publish behaviour aligned with the bespoke
   ORCID resolver so both stay runnable for A/B comparison.
5. **Tests & verification.** Generator determinism check (regenerate →
   byte-identical / `--check` mode), Java compile + unit tests, Python
   integration/A-B test comparing the generated Java plan output with the
   bespoke `ORCIDResolver` on the same fixtures, discovery/registration
   tests for `java-class` vs `linkml-map`, and loud failure tests.
6. **Documentation.** Record the declarative failure and the generated
   Java-class path in this card and in `schema/transformations/README.md`
   (when implemented); add ORCID procedural rules/provenance to
   `schema/transformations/patterns.md` (rule ids O1…, tracing bespoke table
   → generated Java class → tests) when the implementation lands.
7. **Out of scope for this first slice:** re-implementing DOI/ROR/PIDINST
   (they stay declarative linkml-maps), changing bus topics or the
   `Notification` contract, regimo schema redesign beyond ORCID needs,
   Pigeon UI, and `columns__to__regimo`.

## Done Means…
- A reproducible Python template/generator using the LinkML descriptions of
  ORCID and regimo generates the ORCID → regimo Java transformation class;
  regeneration is deterministic (`--check` clean) and the generated Java
  compiles (Java 17+/Maven).
- The generated Java class reproduces the bespoke ORCID resolver behaviour on
  the fixtures (name precedence, identifier override/type, affiliated_with
  with ROR-only identifier and Ringgold dropped, loud failure on missing
  name) and an A/B comparison is recorded.
- A transformation can be registered as a `java-class` implementation instead
  of a `linkml-map`; socket declarations expose the artifact kind + Java
  class reference; discovery/validation is loud; `linkml-map` remains the
  default for declarative transformations.
- The declarative ORCID failure is documented in
  [[REF-011-socket-resolver-linkml-maps]] with a reference to this card, and
  the boundary "when linkml-map suffices vs when a generated procedural Java
  class is chosen" is documented.

## Notes / Decisions
- **Decision (2026-12-19, user):** the ORCID → regimo declarative map attempt
  is a demonstrated failure; adopt a procedural path: generate a Java
  transformation class from the LinkML descriptions of ORCID and regimo via a
  Python code template; the socket registers that it provides a Java class
  instead of a linkml-map. Start with this card.
- **Selected contract (2026-12-19, user directive + design selection):**
  - **Artifact layout** — `schema/transformations/orcid__to__regimo/`:
    - `map.java-class.yaml` — the descriptor (the java-class twin of
      `map.linkml-map.yaml`), keys: `id`, `kind: java-class`, `title`,
      `description`, `source_schema`, `target_schema`, `source_class`,
      `target_class`, `java_class` (fully-qualified class, e.g.
      `org.edo.transformations.orcid.OrcidToRegimo`), `java_source`,
      `build` (`dir`, `jar`, `main_class`), `plan` (`plan.yaml`),
      `template` (`template/OrcidToRegimo.java.jinja2`) and `generator`.
      `source_schema`/`target_schema` follow the existing relative-path
      convention; `schema/transformations/README.md` documents the kind.
    - `plan.yaml` — the structured, reviewable procedural plan (rule ids
      O1…O6: identifier path/type, name precedence and join, missing-name
      error text, affiliation path + first named organisation, ROR
      disambiguation source/prefix/normalisation/regex/type, Ringgold drop).
    - `template/OrcidToRegimo.java.jinja2` — the Java code template consuming
      the plan (a Jinja2 template; LinkML `SchemaView` supplies validation
      and schema provenance, not the POJO generator — `JavaGenerator`'s
      default Lombok POJOs do not fit a transformation plan).
    - `java/pom.xml` — Maven module (Java 17, Jackson databind 2.22.4,
      maven-shade-plugin fat jar `java/target/orcid-to-regimo.jar`).
    - `java/src/main/java/org/edo/transformations/orcid/OrcidToRegimo.java`
      — generated, checked in, byte-reproducible.
    - `java/src/test/java/org/edo/transformations/orcid/OrcidToRegimoTest.java`
      — Java unit tests on the resolver fixtures.
    - `verify_person.py` — slice verification (discovery, generator
      `--check`, contract, A/B against the bespoke resolver, edge cases).
    - `README.md` — provenance, driver responsibilities, verification.
  - **Generator** — `schema/codegen/generate_java_transformation.py` (plus
    `schema/codegen/README.md`): reads the descriptor/plan, uses LinkML
    `SchemaView` to validate that `source_class`/`target_class` exist, that
    every plan path traverses declared source slots (hyphenated wire slot
    names included, `*` wildcards skipped) and that the target slots
    (`Person.name`, `Person.identifier`, `Person.affiliated_with`,
    `Organization.name`, `Organization.identifier`, `Identifier.identifier_value`,
    `Identifier.identifier_type`) and enum values (`orcid`, `ror`) exist;
    renders the template with schema ids/versions + sha256 checksums
    (provenance); deterministic output; `--check` mode fails on drift.
  - **Java class contract** — package `org.edo.transformations.orcid`,
    class `OrcidToRegimo`; `map transform(Map<String,Object> source)`
    returning the regimo `Person` content dict; CLI `main` reads one JSON
    object from stdin, writes the mapped JSON object to stdout, errors to
    stderr with exit code 1 (loud `TransformationException` on missing
    identifier/name, malformed input). It reproduces the bespoke
    `ORCIDResolver` mapping exactly: `name` (credit-name else joined
    given/family with `" "`), optional `affiliated_with` (first employment
    with a non-empty organisation name; ROR identifier only when
    `disambiguation-source == ROR` or the identifier contains `ror.org/`;
    prefixes stripped, lowercase, `^0[a-z0-9]{8}$`; Ringgold dropped),
    `identifier` `{identifier_value: <record orcid path>, identifier_type:
    orcid}`. HTTP fetch, ORCID normalisation/validation, requested-vs-record
    verification, `Statement` IRI and `Notification`/publish stay in the
    resolver driver.
  - **Registry** — `rdmo_steward.transform_registry` gains
    `JAVA_CLASS_FILENAME = "map.java-class.yaml"`, `TransformSpec.kind`
    (`linkml-map` default, or `java-class`) and `java_class`; discovery scans
    both filenames; validation branches on `kind` (`java-class` requires
    `id`, `source_schema`, `target_schema`, `java_class`, `java_source`;
    unknown kinds are loud); `render()` shows the kind; all existing
    linkml-map behaviour/text stays unchanged.
  - **Shared runner** — `core/src/regimo_core/socket.py` gains
    `run_transformation(spec_ref, source, ...)` (resolves either descriptor
    and dispatches on `kind`), `run_java_class(...)` (generic subprocess
    bridge: JSON stdin/stdout, builds the Maven fat jar when missing/stale,
    loud `MapRunError` subclass on any failure) and exports them. `EmitMap`
    and `IngestMap` gain `impl_kind: str = "linkml-map"`; `Socket.emits` /
    `ingests` accept it (validated against `linkml-map` / `java-class`, loud
    otherwise); `Socket.declaration()` exposes `impl_kind` per map. The
    linkml-map path keeps `resolve_map_path` / `run_map` unchanged.
  - **Socket resolver parameterisation (Wave 2)** — `ORCIDResolver` gains an
    explicit method parameter (`bespoke` interim Python table | `java-class`
    via the shared runner), the socket wiring passes/registers the chosen
    `impl_kind` (`java-class` for the shared runner), and A/B tests assert
    identical `Statement` content for both methods on the same fixtures.
    The bespoke resolver stays as oracle until equivalence is confirmed.
  - **Documentation** — `schema/transformations/README.md` documents
    `java-class` descriptors and lists `orcid__to__regimo`;
    `schema/transformations/patterns_orcid.md` logs rules O1…O6 (bespoke
    table → generated Java class → tests) for later merging into
    `patterns.md`; `orcid__to__regimo/README.md` records provenance and
    driver responsibilities.
- **Keep the bespoke ORCID resolver** (`ORCIDResolver` + `ORCID_MAPPING`) as
  interim oracle until the generated Java class is verified equivalent; do
  not delete the interim tables in this slice.
- **Paradigm relation:** FEAT-015 stays: a transformation is still an
  installable artifact with a generic engine; this card adds a second
  artifact kind (`java-class`, generated) for cases where declarative
  linkml-map expressions are inadequate.

## Outcome (2026-12-19)
- Delivered: `schema/transformations/orcid__to__regimo/` (`map.java-class.yaml`, `plan.yaml` rules O1–O6, `template/OrcidToRegimo.java.jinja2`, checked-in `OrcidToRegimo.java`, Maven `pom.xml`, Java tests), generator `schema/codegen/generate_java_transformation.py` (+ `schema/codegen/README.md`), registry `map.java-class.yaml`/`kind`/`java_class` support, shared runner `run_transformation` / `run_java_class` in `core/src/regimo_core/socket.py` with `impl_kind` on socket declarations, `ORCIDResolver(method="bespoke" | "java-class")` + `PublisherResolver(orcid_method=...)` + `publisher_socket(orcid_method=...)` with A/B tests, `patterns_orcid.md`, `orcid__to__regimo/README.md`, and documentation updates (`schema/transformations/README.md`, `core/README.md`, `components/socket-publisher/README.md`, `schema/ontology/sockets/socket-publisher/README.md`).
- Verified: `generate_java_transformation.py --check` OK; `verify_person.py` 54/54 checks; `mvn test package` green; full `.venv/bin/pytest` suites green (719 passed); DOI/ROR/PIDINST verify scripts still pass; `orcid__to__regimo` discovered with kind `java-class`.
- Follow-up: [[REF-013-business-imperative-movement]] — move the remaining ORCID-specific business logic out of `schema/codegen` into `schema/transformations/orcid__to__regimo/plan.yaml` (procedural abstraction step).

## Traceability
- Failure documented in [[REF-011-socket-resolver-linkml-maps]]
  (Notes / Decisions + ORCID scope).
- User directive 2026-12-19 (ORCID declarative fail → generated Java class).
- Cards: [[REF-011-socket-resolver-linkml-maps]],
  [[REF-010-pid-resolvers-socket-enrichment]], [[CF2-004-LinkML-Map]],
  [[CF2-012-transformation-registry]], [[FEAT-015-transformation-registry]],
  [[CF1-007-LinkML-descriptions]].
- Same failure class documented later for RDMO:
  [[REF-014-rdmo-to-madmp-declarative-feasibility]] (`rdmo__to__madmp`).
- Code: `components/socket-publisher/src/socket_publisher/resolver.py`,
  `components/socket-publisher/tests/test_publisher_resolver.py`,
  `components/socket-publisher/tests/test_publisher_wiring.py`,
  `schema/ontology/sockets/socket-publisher/orcid-schema.yaml`,
  `schema/target_models/regimo/regimo-schema.yaml`,
  `core/src/regimo_core/socket.py`,
  `components/socket-rdmo/rdmo-steward/src/rdmo_steward/transform_registry.py`,
  `schema/transformations/README.md`,
  `schema/crating/pom.xml`, `infrastructure/pigeon/pom.xml`.
- LinkML codegen: `linkml.generators.javagen.JavaGenerator` (installed
  linkml); `.agents/skills/linkml-map-seed/SKILL.md` (seed conventions and
  lessons).
