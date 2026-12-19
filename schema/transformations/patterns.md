# SHACL Transformation Patterns: Metadata Interoperability

This document outlines standardized patterns for mapping metadata schemas using SHACL-based transformation rules. These patterns address common challenges in achieving data interoperability between domain-specific vocabularies and broader standards like DCAT.

The full abstract taxonomy of transformation patterns — including class-level, conditional/guard-based, and structural reconstruction patterns — is maintained in `planning/Metadata Crosswalk - Patterns Map.md`. The catalogue below lists the pattern identifiers that the interactive creation CLI (see the last section) tags decisions with; the first two sections of this document then discuss the *Target Class Problem* and a concrete first pattern instance.

## Pattern Catalogue (Identifiers used by the interactive CLI)

| Identifier | Pattern | Category |
| --- | --- | --- |
| `direct-class-mapping` | Direct Class Mapping | Entity/Class-Level |
| `class-specialisation` | Class Specialisation / Splitting | Entity/Class-Level |
| `class-generalisation` | Class Generalisation / Merging | Entity/Class-Level |
| `direct-property-mapping` | Direct Property Mapping | Property-Level |
| `literal-transformation` | Literal Transformation / Casting | Property-Level |
| `inverse-property-mapping` | Inverse Property Mapping | Property-Level |
| `literal-to-node-promotion` | Literal-to-Node Promotion (Value-Driven Selection) | Property-Level |
| `type-conditional` | Type-Conditional Property Mapping | Conditional / Guard-Based |
| `value-conditional` | Value-Conditional Mapping | Conditional / Guard-Based |
| `existence-conditional` | Existence-Conditional Mapping | Conditional / Guard-Based |
| `flattening` | Flattening / Unnesting | Structural Reconstruction |
| `nesting` | Nesting / Aggregation | Structural Reconstruction |
| `reification` | Reification / Association Mapping | Structural Reconstruction |
| `default-injection` | Default Injection / Mandatory Attribute Completion | Structural Reconstruction |

Notes on the two value-driven patterns:

* **`literal-to-node-promotion`** — a literal in the input is used as a lookup key to *select* the target subject, predicate, or object (e.g. choosing the target class) instead of being carried over as a value. The interview collects the value→target lookup table.
* **`default-injection`** — when a target class is instantiated whose schema declares mandatory attributes (minCount ≥ 1) that the source lacks, schema-compliant defaults (fixed constants, minted/derived values via templates) are injected so the generated object stays valid. It is the target-driven counterpart of `existence-conditional`.

---

# EDO Transformation Catalogue: maDMP, SMS, Columns, DOI, ROR & PIDINST → Internes Format

This section is the CF2-003 deliverable (fragment `[[06_Transformationen]]`):
it tags **every** transformation from the EDO sources into the internal format
(the pivot, spec `schema/target_models/regimo/internal-format-spec.md`
v0.2; CF1-006) with a pattern identifier from the catalogue above. This is a
*different layer* than the existing RDMO→maDMP plugin mapping
(`components/socket-rdmo/madmp-exporter/src/rdmo_madmp_exporter/transfo_spec/madmp-export.mapping.yaml`,
CF1-004): here the source is the **maDMP document** (DMP) already produced by
that plugin, plus the **SMS device/property JSON** (`testing/sms/`). The
targets are the internal-format
classes. The socket-resolver knowledge sources — **DOI (DataCite)**, **ROR**
and **PIDINST** (card REF-011) — follow in the last sections, merged from
their former temporary logs (`patterns_doi.md`, `patterns_ror.md`,
`patterns_pidinst.md`); the declarative-failure finding for ORCID stays in
[`patterns_orcid.md`](patterns_orcid.md), and the `rdmo__to__madmp`
declarative-feasibility finding (same class as ORCID, card REF-014, no
rules authored) lives in
[`rdmo__to__madmp/README.md`](rdmo__to__madmp/README.md).

Each table row answers the four questions of CF2-003 / fragment 06 in the two
right-most columns:

* **1:1?** — is the value carried over unchanged (`1:1`) or re-encoded
  (`cast` type change, `derive` computed value, `split` items list, `join`
  multi-value, `translate` CV/term lookup, `mint` generated identifier,
  `fixed` constant, `n/a` purely structural)?
* **Missing →** — what happens when the source value is absent (`omit` drop the
  slot, `default` fallback value, `null` optional nullable slot, `datasheet`
  authoritative override, `manual` provisioned on EDO level, `n/a` not
  applicable). **Lost information** appears as `omit` rows and is summarised
  after each DMP/SMS block. When the source value is a controlled-vocabulary
  term, the internal format keeps the CV term (option-map vocabulary passed
  through); only where the spec mandates a target-side dictionary (formats →
  IANA, contributor roles → RDA CV, accuracy override) is the value
  retranslated here.

## DMP → Internes Format

### Project class (from `dmp/project`, `dmp`, `dmp/contact`, `dmp/contributor`, `dmp/cost`, `dmp/dmp_id`)

| # | Source (maDMP) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P1 | `project/title` | Project `dcterms:title` | `direct-property-mapping` (Property-Level) | 1:1 | default (maDMP title template) |
>
> **F3:** `dcterms:title` wird aus `project/title` gespeist **nicht** aus dem
> DMP-Dokumententitel (`dmp/title`). Die Spezifikation §4 Example ist
> entsprechend harmonisiert (2026-11-19).
| P2 | `project/description` | Project `dcterms:description` | `direct-property-mapping` (Property-Level) | 1:1 | null (optional) |
| P3 | `language` | Project `dcterms:language` | `direct-property-mapping` (Property-Level) | 1:1 (CV) | omit → fall back to `eng` |
| P4 | `project/start`, `project/end` | Project `time:hasInterval` → **Interval** node (`begin`/`end`) | `nesting` (Structural) + `direct-property-mapping` per date | cast (→date) | null (interval optional) |
| P5 | `dmp_id` (minted `urn:uuid`, uuid5 `rdmo:project:{pk}`) | Project `edo:dmpId` → **Identifier** node | `default-injection` (minted value, Structural) + `nesting` | mint | always present (minted) |
| P6 | `contact` | Project `edo:hasContact` → **Person** node | `nesting` (Structural) | 1:1 | omit (contact optional) |
| P7 | `contributor` | Project `edo:hasContribution` → **Contribution** node | `nesting` + `class-specialisation` (Entity/Class-Level) | n/a (agent split) | omit |
| P8 | `contributor.role_template` (free text) | Contribution `dcterms:type` (RDA maDMP contributor-type CV) | `literal-transformation` (free text → CV lookup, Property-Level) | translate | default `Other` (unmapped template) |
| P9 | `cost[]` | Project `edo:hasCost` → **Cost** nodes | `nesting` (Structural) | n/a | omit |

> **Lost (Project):** the RDMO `role_template` free text itself is not carried
> into the v0.2 Project class (only its CV translation, P8). Since the
> CF2-004 v0.2 follow-up the funder/grant information **is** carried
> (P43–P47) — schema and map extended accordingly.

### Funding / Funder class (from `dmp/funding`)

| # | Source (maDMP) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P43 | `funding[]` | Project `edo:hasFunding` → **Funding** nodes | `nesting` (Structural) | n/a | omit (funding optional; not yet exported by the plugin) |
| P44 | `funding/funder/name` | Funding `edo:funder` → **Funder** node `foaf:name` | `nesting` (Structural) + `direct-property-mapping` per field | 1:1 | omit (funder without name) |
| P45 | `funding/funder/funder_id` | Funder `edo:identifier` → **Identifier** node (`fundref`/`url`/`other` CV) | `nesting` (Structural) + `direct-property-mapping` (CV) | 1:1 (CV type) | omit |
| P46 | `funding/grantId[]` | Funding `edo:grantId` → **Identifier** nodes | `nesting` (Structural) | n/a | omit |
| P47 | `funding/funding_status` | Funding `edo:fundingStatus` (planned / applied / granted / rejected) | `direct-property-mapping` (Property-Level) | 1:1 | omit (optional) |

### Person class (contact / contributor agent)

| # | Source (maDMP) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P10 | `contact.name` / `contributor.name` | Person `foaf:name` | `direct-property-mapping` (Property-Level) | 1:1 | omit (person without name) |
| P11 | `contact.mbox` / `contributor.mbox` | Person `foaf:mbox` | `direct-property-mapping` (Property-Level) | 1:1 | null (optional) |
| P12 | `contact.identifier` / `contributor.identifier` (e.g. ORCID) | Person `edo:identifier` → **Identifier** node | `nesting` (Structural) | 1:1 (CV type) | omit |

### Cost class

| # | Source (maDMP) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P13 | `cost.title` | Cost `dcterms:title` | `direct-property-mapping` (Property-Level) | 1:1 | n/a (title always set) |
| P14 | `cost.value` | Cost `edo:value` | `direct-property-mapping` (Property-Level) | cast (→decimal) | null (value optional, gap #13) |
| P15 | `cost.currency` | Cost `edo:currency` (ISO 4217) | `existence-conditional` (guard: only when present; yesterday not produced — gap #13) | translate (CV) | omit (gap #13) |

### Identifier class (dmp_id, dataset_id, person_id, sensor PID)

| # | Source | Target | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P16 | id value | Identifier `dcterms:identifier` | `direct-property-mapping` (Property-Level) | 1:1 | mint fallback |
| P17 | id type CV (+ fallback `other`) | Identifier `dcterms:type` | `direct-property-mapping` (CV) or `default-injection` (fallback `other`) | translate (CV) | default `other` |

### Dataset class (from `dmp/dataset`) — one dataset per `set` element

| # | Source (maDMP) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P18 | `dataset_id` (+ fallback to dataset set value) | Dataset `edo:identifier` → **Identifier** node | `nesting` + `default-injection` (fallback id, type `other`) | translate (CV) | default (fallback to set value, type `other`) |
| P19 | `title` (+ `title_fallback` "Dataset #n") | Dataset `dcterms:title` | `direct-property-mapping` + `default-injection` (fallback) | 1:1 | default `Dataset #n` |
| P20 | `description` | Dataset `dcterms:description` | `direct-property-mapping` (Property-Level) | 1:1 | null (optional) |
| P21 | `issued` (`data_publication_date`) | Dataset `dcterms:issued` | `literal-transformation` (ISO date cast, Property-Level) | cast (→date) | omit (not yet published) |
| P22 | `type` | Dataset `dcterms:type` | `direct-property-mapping` (Property-Level) | 1:1 (CV) | default (RDMO dataset type template) |
| P23 | `keyword[]` | Dataset `dcat:keyword[]` | `direct-property-mapping` (multivalued, Property-Level) | 1:1 (array) | omit (no keywords) |
| P24 | `personal_data` (bool) | Dataset `edo:personalData` | `direct-property-mapping` (Property-Level) | 1:1 | default (`false`) |
| P25 | `sensitive_data` (bool) | Dataset `edo:sensitiveData` | `direct-property-mapping` (Property-Level) | 1:1 | default (`false`) |
| P26 | `data_quality_assurance` (items list, "- "-prefixed lines) | Dataset `edo:qualityAssurance[]` | `direct-property-mapping` + `literal-transformation` (items-list split, Property-Level) | split (items list → array) | omit (empty list) |
| P27 | `preservation_statement` (joined `value_list`) | Dataset `edo:preservationStatement` | `direct-property-mapping` (join, Property-Level) | join (multi-value → string) | omit |
| P28 | `security_and_privacy` | (*no target in v0.2 — carried as free text / later*) | — | n/a (lost) | n/a |
| P29 | `distribution` (during + after) | Dataset `dcat:distribution` → **Distribution** nodes × 2 | `nesting` (Structural) | n/a (structural) | default (two distributions always emitted) |
| P30 | dataset↔sensor (today only `PIDINST:` free text in `description`) | Dataset `prov:wasGeneratedBy` → **Sensor** | `existence-conditional` (guard on present PID) / future — gap #18 | derive (extract PID) | **provisioned on EDO level / manual (CF2-005)** — machine-readable PID (gap #18) would make it map-able |

> **Lost (Dataset):** `security_and_privacy` has no v0.2 target (P28, carried as
> free text / future spec revision); the machine-readable dataset↔sensor link is
> not yet transformed from the source documents — today only a `PIDINST:`
> free-text fragment in `description` survives (P30, gap #18). The link is
> **provisioned on the EDO level / manually** per the CF2-005 decision (reference
> `Dataset prov:wasGeneratedBy Sensor`, join key = sensor PID; see
> `schema/target_models/regimo/linkage-strategy.md` + `projecting_spaces/EDO/Artefacts/04_Instantiations/linked-instance.example.json`).

### Distribution class

| # | Source (maDMP) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P31 | during/after `title` (fixed constants) | Distribution `dcterms:title` | `default-injection` (fixed value, Structural) | fixed | always present |
| P32 | during `access_url` | Distribution `dcat:accessURL` | `direct-property-mapping` (Property-Level) | 1:1 (URI) | null (optional) |
| P33 | `data_access` (during: option CV; after: **derived** open⇔during-open else closed) | Distribution `edo:dataAccess` | `direct-property-mapping` (during) + `literal-transformation` (after: value derivation, Property-Level) | 1:1 (during) / derive (after) | default (`closed` when derivation ambiguous) |
| P34 | `format[]` | Distribution `dcat:format[]` (Media-Type-**IRI**, §3.3/F5) | `direct-property-mapping` + `literal-transformation` (Freitext → IANA-Media-Type-IRI `http://purl.org/NET/mediatypes/<type>`; substring-basiert wie F10/CF2-004) | translate (CV → IANA-IRI) | omit |
| P35 | after `certified_with` | Distribution `edo:certifiedWith[]` | `direct-property-mapping` (CV, Property-Level) | 1:1 (CV) | omit (none certified) |
| P36 | after `pid_system` | Distribution `edo:pidSystem[]` | `direct-property-mapping` (CV, Property-Level) | 1:1 (CV) | omit |
| P37 | after `host` (repository title) | Distribution `edo:hostedBy` → **Host** node | `nesting` + `direct-property-mapping` (title) | 1:1 | omit (host optional) |
| P38 | after `license_ref` (option CV) | Distribution `edo:license` → **License** node | `nesting` + `direct-property-mapping` (value-conditional via license options) | translate (option CV) | omit (not licensed) |
| P39 | after `license_start_date` | License `time:hasBeginning` | `literal-transformation` (date, Property-Level) | cast (→date) | omit |

> **Lost (Distribution):** the exact `format` free-text *label* (e.g. „CSV“) is
> dropped — P34 maps it to the Media-Type-**IRI** only (substring-based, F10),
> not to both; the internally-vs- externally-accessible distinction carried by
> the during/after `data_access` derivation (P33) is a simplification of the
> RDMO source options.

### Host class

| # | Source (maDMP) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P40 | `host` (repository) / `access_url` | Host `dcterms:title`, Host `edo:url` | `direct-property-mapping` (`edo:url` nullable → `existence-conditional`) | 1:1 | null (url optional) |

### License class

| # | Source (maDMP) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| P41 | `license_ref` | License `dcterms:license` | `direct-property-mapping` (value-conditional via `license_ref_options`) | translate (option CV) | omit (not licensed) |
| P42 | `license_start_date` | License `time:hasBeginning` | `literal-transformation` (date, Property-Level) | cast (→date) | omit |

## SMS → Internes Format

### Sensor class (from SMS device JSON:API `attributes`)

| # | Source (SMS) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| S1 | device `short_name` | Sensor `dcterms:title` | `direct-property-mapping` (Property-Level) | 1:1 | manual (fall back to `long_name`, then device URI) |
| S2 | device `model` | Sensor `edo:model` | `direct-property-mapping` (Property-Level) | 1:1 | omit (not modelled) |
| S3 | device `manufacturer_name` | Sensor `edo:manufacturer` | `direct-property-mapping` (Property-Level) | 1:1 | null (optional) |
| S4 | device `device_type_uri` | Sensor `dcterms:type` (SMS-CV equipment-type URI) | `direct-property-mapping` (URI passthrough) | 1:1 (URI) | manual (SMS-CV equipment type not linked to RDA CV, CF1-009-G2) |
| S5 | device `persistent_identifier` (handle) | Sensor `edo:identifier` → **Identifier** node | `nesting` + `default-injection` (type `handle`) | 1:1 (URI) | mint (handle fallback when absent) |
| S6 | device URL (`…/devices/67`) | Sensor `@id` (instance IRI) | `direct-property-mapping` (URI reuse, identifier strategy) | 1:1 (URI) | always present |

> **Lost (Sensor):** SMS carries additional device attributes not surfaced in the
> v0.2 Sensor class — e.g. `status_uri`, `inventory_number`, `created_at`/
> `updated_at`, `archived`, and the owner/group — together with the SMS-CV
> *names* for equipment types (the URI survives, the human label is dropped).

### MeasuredProperty class (from SMS device-property JSON) — one per `device_properties[]`

| # | Source (SMS) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| S7 | `property_uri` | MeasuredProperty `smscv:` property URI | `direct-property-mapping` (URI passthrough) | 1:1 (URI) | always present |
| S8 | `property_name` | MeasuredProperty `dcterms:title` | `direct-property-mapping` (Property-Level) | 1:1 | manual (fall back to property URI) |
| S9 | `unit_uri` | MeasuredProperty `edo:unit` (SMS-CV unit URI) | `direct-property-mapping` (URI passthrough) | 1:1 (URI) | omit (dimensionless) |
| S10 | `measuring_range_min` / `max` → **datasheet −40…+80** (⚠️ SMS says −80…60) | MeasuredProperty `edo:measuringRangeMin/Max` | `literal-transformation` + **override via `default-injection`** (datasheet is authority, CF1-005) | cast (→decimal) + override | datasheet (authoritative override) |
| S11 | `accuracy` = **null** → datasheet "±0.3 K @ 25 °C" | MeasuredProperty `edo:accuracy` | `default-injection` (datasheet fixed value; SMS missing, Structural) | derive (datasheet text) | datasheet (authoritative override) |
| S12 | `resolution` = **null** → datasheet 0.1 K | MeasuredProperty `edo:resolution` | `default-injection` (datasheet fixed value; SMS missing, Structural) | derive (datasheet value) | datasheet (authoritative override) |
| S13 | `sampling_media_uri` | MeasuredProperty `smscv:` sampling media URI | `direct-property-mapping` (URI passthrough) | 1:1 (URI) | manual (no sampling medium — gap) |
| S14 | `compartment_uri` | MeasuredProperty `smscv:` compartment URI | `direct-property-mapping` (URI passthrough) | 1:1 (URI) | omit |
| S15 | `aggregation_type_uri` | MeasuredProperty `edo:aggregationType` | `direct-property-mapping` (URI passthrough) | 1:1 (URI) | manual (aggregation type not in SMS-CV — gap) |
| S16 | device `device_properties[]` (many) | Sensor `sosa:observes` → **MeasuredProperty[]** | `nesting` (Structural) | n/a (structural) | omit (empty property list) |

> **Lost (MeasuredProperty):** the SMS-CV *names* for property / unit /
> sampling-media / compartment / aggregation type are dropped, leaving only the
> URIs (S7–S15); SMS `label` and any `status` are not carried. The datasheet
> overrides for range / accuracy / resolution (S10–S12) supercede the (sometimes
> contradictory, sometimes null) SMS values per CF1-005.

## Columns → Internes Format (UPL-004 Stage 2, decision A)

Source: the **columns manifest** written by the data-file publisher
(`data/regimo-core/columns/<project_id>/columns.json`, OEMetadata v2
`schema.fields` verbatim subset, `type` renamed to `datatype`). The engine loads
it per project (`REGIMO_COLUMNS_EXTRAS`), passes it to the transform, and it
participates in the change digest (a manifest change re-transforms). Rule C6
(matching) is tool-side, like the SMS envelope unwrapping.

Map file: `columns-to-internal.linkml-map.yaml` (schema
`schema/source_models/pigeon/variants/oep/schema/oep-columns-schema.yaml` →
target class `Column`, class_uri `csvw:Column`).

| # | Source (manifest) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| C1 | `columns[]/name` | Column `csvw:name` (required key of `Column`) | `direct-property-mapping` (Property-Level) | 1:1 | omit (nameless column) |
| C2 | `columns[]/datatype` | Column `csvw:datatype` | `direct-property-mapping` (`expr: datatype or None`) | 1:1 | omit |
| C3 | `columns[]/unit` | Column `edo:unit` (**string** — OEMetadata unit codes like "KW", not CV IRIs; documented divergence from `MeasuredProperty.unit`'s uriorcurie) | `direct-property-mapping` | 1:1 | omit |
| C4 | `columns[]/description` | Column `dcterms:description` | `direct-property-mapping` | 1:1 | omit |
| C5 | `columns[]/nullable` | Column `edo:nullable` (boolean; fallback predicate `edo:nullable` via the serializer's lowerCamel default) | `direct-property-mapping` | 1:1 | omit |
| C6 | manifest entry → maDMP dataset | Dataset `edo:hasColumn` → **Column[]** | tool-side matching (outside the map), priority: `dataset_id` (dcterms:identifier) → `dataset_title` (dcterms:title) → order fallback (only when the manifest covers every dataset of the project, with warning) | n/a | entry skipped with a warning — never force-attached (CF1-013: no fabricated data) |

> **Notes (Columns):** the vocabulary is **W3C CSVW** (`csvw:Column`,
> `csvw:name`, `csvw:datatype`) linked via the minted `edo:hasColumn` —
> consistent with the `edo:hasFunding` practice. Unmatched manifest entries are
> skipped with a warning, never attached to a guessed dataset (CF1-013).
> SHACL safety: `project-claim-shapes.ttl` has no `sh:closed`, so the new
> predicates do not break validation.

## R4 / neue Klassen (MeasurementSeries, SamplingPlan) — keine maschinenlesbare Quelle

These target classes have **no machine-readable source** today (gap register
#16 sampling interval, #17 measurement-series timeframe, #18 dataset↔sensor
link — `components/socket-rdmo/madmp-exporter/docs/catalog-gaps.md`). Until
CF2-001/CF2-002
add the needed catalog questions (or an ELN feeds it), the values are provisioned
on the EDO level:

| # | Value | Target | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| N1 | series title (e.g. "Weatherstation Q3-2026") | MeasurementSeries `dcterms:title` | `default-injection` (manual, EDO level) | n/a (human) | manual (EDO-level provision) |
| N2 | measurement-series timeframe `2026-07-01…2026-09-30` | MeasurementSeries `time:hasInterval` | `default-injection` (manual) — `existence-conditional` once an ELN/question source exists (gap #17) | n/a (human) | manual — `existence-conditional` later (gap #17) |
| N3 | sampling interval "PT15M" | SamplingPlan `edo:samplingInterval` | `default-injection` (manual) — `existence-conditional` once routed via RDMO/ELN (gap #16) | n/a (human) | manual — `existence-conditional` later (gap #16) |
| N4 | `sampling_interval_source` (manual / ELN / catalog) | SamplingPlan `edo:samplingIntervalSource` | `default-injection` (provenance marker, interim) | fixed | `manual` (default marker) |
| N5 | sampling media (SMS-CV URI reuse) | SamplingPlan `edo:samplingMedia` | `direct-property-mapping` (reuse SMS-CV, derived alongside #16) | 1:1 (URI) | manual |
| N6 | dataset↔sensor link | Dataset `prov:wasGeneratedBy` → Sensor / MeasurementSeries | future `reification` or direct link — gap #18 (today free text); decision (CF2-005): **reference** unless-listed | n/a | `existence-conditional` later (gap #18); provisioned on EDO level / manual today (CF2-005) |

> **Lost / manual (R4):** these target classes have no machine-readable source, so
> the values are provisioned **manually on the EDO level** (`default-injection`)
> rather than transformed. The dataset↔sensor link (N6) is not representable
> today (gap #18) and would move from a manual link to a concrete pattern once a
> catalog/ELN source exists. Linkage **decision** made in CF2-005: reference
> (`Dataset prov:wasGeneratedBy Sensor`), join key = sensor PID; see
> `schema/target_models/regimo/linkage-strategy.md` + `projecting_spaces/EDO/Artefacts/04_Instantiations/linked-instance.example.json`).

## DOI (DataCite) → Internes Format (Publication)

> Merged from the former temporary log `patterns_doi.md` (card **REF-011**,
> 2026-12-19). Rule ids are stable (`D1`, `D2`, ...). Source is the full
> DataCite REST API JSON:API document (`https://api.datacite.org/dois/<doi>`,
> fixture `testing/doi/datacite-10.5445-ir-1000162908.json`); target is the
> regimo `Publication` class (`schema/target_models/regimo/regimo-schema.yaml`).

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

### Publication class (from DataCite DOI JSON:API `data.attributes`)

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

### Documented omissions (DOI)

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

## ROR → Internes Format (Organization / Funder)

> Merged from the former temporary log `patterns_ror.md` (card **REF-011**,
> 2026-12-19). Map folder: [`ror__to__regimo/`](ror__to__regimo/) —
> specification `ror__to__regimo/map.linkml-map.yaml`, id
> `https://w3id.org/edo/trafos/ror-to-regimo`.

Canonical source schema:
`schema/ontology/sockets/socket-publisher/ror-organization-schema.yaml`
(root class `RorRecord` `{id, names: RorName[{value, types}], types}`, added
alongside the existing `Organization` stub). The socket-founder stub
`ror-funder-schema.yaml` keeps `Funder`/`FundingAward` and documents the
canonical source. Target schema:
`schema/target_models/regimo/regimo-schema.yaml` (`Organization`, `Funder`,
`Identifier`).

### Rules (ROR)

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

### Provenance: bespoke baseline → linkml-map → verify (ROR)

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

### Omitted fields (ROR)

No regimo slot in the v0.2 `Organization`/`Funder` classes (out of RESOLVER
scope; retained in the source schema stubs for future slices):

| ROR v2 field | Reason |
|---|---|
| `aliases` (non-display `names[]` entries) | no regimo slot emitted by the resolvers |
| `country` | no regimo slot |
| `website` | no regimo slot |
| `grant_symbol` | no regimo slot (funder-specific, future slice) |

Fixtures: `testing/sockets/ror/{ror-record-funder.json,
ror-record-label-only.json, ror-record-minimal.json,
ror-record-non-funder.json}`. Verification:

```sh
.venv/bin/python schema/transformations/ror__to__regimo/verify_organization.py
.venv/bin/python schema/transformations/ror__to__regimo/verify_funder.py
```

Both scripts run `rdmo_steward.transform_registry.discover` (clean, spec found
with id `https://w3id.org/edo/trafos/ror-to-regimo`, class count 2).

## PIDINST → Internes Format (Sensor)

> Merged from the former temporary log `patterns_pidinst.md` (card **REF-011**,
> 2026-12-19). **Scope:** the PIDINST instrument knowledge sources resolved by
> `socket-instrument` (`kit-sms` KIT SMS device JSON:API and `b2inst` HZDR
> B2INST record), compiled into the linkml-map transformation
> `schema/transformations/pidinst__to__regimo/` (rule ids `PI1`…`PI14`).

Source: the record fetched as-is by `socket_instrument.resolver.PIDINSTResolver`
— either the KIT SMS device JSON:API document (`data/attributes/…`) or the
B2INST record (`metadata/…`). Target: regimo `Sensor`
(`schema/target_models/regimo/regimo-schema.yaml`). Node notation in the
Source column follows the bespoke `SERVICE_MAPPINGS` `/`-joined paths.

### Sensor class (from PIDINST service records)

| # | Source (PIDINST) | Target (internal) | Pattern (Category) | 1:1? | Missing → |
|---|---|---|---|---|---|
| PI1 | `kit-sms` · `data/attributes/short_name` → fallback `data/attributes/long_name` | Sensor `dcterms:title` (`title`) | `direct-property-mapping` (Property-Level) + fallback | 1:1 | omit (None when both empty; `data` absent selects B2INST) |
| PI2 | `b2inst` · `metadata/Name` | Sensor `dcterms:title` (`title`) | `direct-property-mapping` (Property-Level) | 1:1 | omit (None when empty) |
| PI3 | `kit-sms` · `data/attributes/model` | Sensor `model` | `direct-property-mapping` | 1:1 | omit (B2INST carries no model) |
| PI4 | `kit-sms` · `data/attributes/manufacturer_name` | Sensor `manufacturer` | `direct-property-mapping` | 1:1 | omit |
| PI5 | `b2inst` · `metadata/Manufacturer/0/manufacturerName` | Sensor `manufacturer` | `direct-property-mapping` (list indexing) | 1:1 | omit (empty `Manufacturer` list guarded) |
| PI6 | `kit-sms` · `data/attributes/serial_number` | Sensor `serial_number` | `direct-property-mapping` | 1:1 | omit (fixture value empty) |
| PI7 | `kit-sms` · `data/attributes/device_type_name` | Sensor `sensor_type` | `direct-property-mapping` (plain label; **range discrepancy** vs `uriorcurie`, see caveats) | 1:1 | omit |
| PI8 | `b2inst` · `metadata/InstrumentType/0/instrumentTypeIdentifier/instrumentTypeIdentifierValue` | Sensor `sensor_type` | `direct-property-mapping` (URI passthrough) | 1:1 (URI) | omit; `instrumentTypeName` label dropped |
| PI9 | `kit-sms` · `data/attributes/persistent_identifier` | Sensor `identifier` → **Identifier** node (`identifier_value`, `identifier_type: handle`) | `nesting` + `default-injection` (type `handle`) | 1:1 | omit (None when empty); driver verifies/overwrites handle |
| PI10 | `b2inst` · `metadata/Identifier/identifierValue` | Sensor `identifier` → **Identifier** node (`identifier_value`, `identifier_type: handle`) | `nesting` + `default-injection` (type `handle`) | 1:1 | omit (None when empty); driver verifies/overwrites handle |
| PI11 | record shape dispatch: `data` present → SMS; otherwise `metadata` → B2INST | all Sensor slots | `conditional-shape-selection` (lazy `X if data else Y`) | n/a | None (empty record → all slots omitted) |
| PI12 | driver-verified requested handle (after source identifier check) | Sensor `identifier` (typed node overwritten by driver) | driver-side `identifier-verification` + overwrite (not in the map) | 1:1 | loud `ResolverError` (missing/mismatch) |
| PI13 | SMS `data/attributes/description` (B2INST none) | *(none — regimo `Sensor` has no `description` slot)* | documented omission | n/a | omitted by design |
| PI14 | empty source value (`""` / absent / empty list) | all mapped slots | map-side omission (`… or None`, guarded list indexing) | n/a | omitted (None), never invented |

> **Caveats / Lost (Sensor):** regimo `Sensor.sensor_type` has range
> `uriorcurie`, but the KIT SMS service provides a plain label
> (`device_type_name` = `"Weather station"`); the bespoke `kit-sms` mapping
> passes it through and the socket test expects the plain string, so the map
> does not invent a URI (linkml-map applies no target-range coercion to
> expr-derived values; the B2INST shape does provide the equipment-type URI).
> `description` is not mapped because the target class has no such slot (the
> bespoke `SENSOR_SLOTS` lists it; fixture/real records are empty and the
> socket tests assert it absent). B2INST `instrumentTypeName` label,
> `LandingPage`, B2INST `id`, SMS envelope `type`/`id`/`links`/`relationships`/
> `jsonapi`, and SMS attributes the resolver never reads (status, inventory
> number, timestamps, flags, owner groups, keywords, manufacturer URI) are not
> carried.

### Provenance trace (bespoke → linkml-map → verify) (PIDINST)

Bespoke baseline: `components/socket-instrument/src/socket_instrument/resolver.py`
(`SERVICE_MAPPINGS`, `_first_non_empty`, `_map_fields`, `_verify_identifier`,
`resolve`). Map: `schema/transformations/pidinst__to__regimo/map.linkml-map.yaml`
(one class derivation `Sensor`, populated_from `PidinstRecord`). Verify:
`schema/transformations/pidinst__to__regimo/verify_sensor.py`.

| Rule | Bespoke baseline (`SERVICE_MAPPINGS` / resolver) | Map derivation (`class_derivations.Sensor.slot_derivations`) | Verify check(s) |
|---|---|---|---|
| PI1 | `kit-sms` `fields["title"] = ["data/attributes/short_name", "data/attributes/long_name"]` (`_first_non_empty`) | `title` (SMS branch) | `SMS:title`, `SMS:PI1:fallback_long_name`, `SMS:PI1:both_empty_omitted`, `SMS:PI1:long_name_missing_omitted` |
| PI2 | `b2inst` `fields["title"] = ["metadata/Name"]` | `title` (B2INST branch) | `B2INST:title`, `B2INST:PI2:empty_title_omitted` |
| PI3 | `kit-sms` `fields["model"] = ["data/attributes/model"]` | `model` | `SMS:model`, `SMS:PI3:empty_model_omitted` |
| PI4 | `kit-sms` `fields["manufacturer"] = ["data/attributes/manufacturer_name"]` | `manufacturer` (SMS branch) | `SMS:manufacturer`, `SMS:PI4:empty_manufacturer_omitted` |
| PI5 | `b2inst` `fields["manufacturer"] = ["metadata/Manufacturer/0/manufacturerName"]` | `manufacturer` (B2INST branch) | `B2INST:manufacturer`, `B2INST:PI5:empty_manufacturer_list_omitted` |
| PI6 | `kit-sms` `fields["serial_number"] = ["data/attributes/serial_number"]` | `serial_number` | `SMS:serial_number_absent`, `SMS:PI6:serial_number_maps`, `SMS:PI6:empty_serial_number_omitted`, `B2INST:serial_number_absent` |
| PI7 | `kit-sms` `fields["sensor_type"] = ["data/attributes/device_type_name"]` | `sensor_type` (SMS branch) | `SMS:sensor_type`, `SMS:PI7:empty_sensor_type_omitted` |
| PI8 | `b2inst` `fields["sensor_type"] = ["metadata/InstrumentType/0/instrumentTypeIdentifier/instrumentTypeIdentifierValue"]` | `sensor_type` (B2INST branch) | `B2INST:sensor_type`, `B2INST:PI8:empty_instrument_type_list_omitted`, `B2INST:PI8:missing_instrument_type_identifier_omitted` |
| PI9 | `kit-sms` `identifier_path="data/attributes/persistent_identifier"` (`_verify_identifier`) + `content["identifier"]` | `identifier` (SMS branch) | `SMS:identifier`, `SMS:PI9:empty_identifier_omitted` |
| PI10 | `b2inst` `identifier_path="metadata/Identifier/identifierValue"` (`_verify_identifier`) + `content["identifier"]` | `identifier` (B2INST branch) | `B2INST:identifier`, `B2INST:PI10:empty_identifier_omitted`, `B2INST:PI10:missing_identifier_omitted` |
| PI11 | `_mapping_for(url)` selects `kit-sms` vs `b2inst` by URL prefix (driver) | all slot `expr`s: `X if data else Y` | `SMS:*`, `B2INST:*`, `BOTH:empty_record_all_none` |
| PI12 | `resolve()`: `_verify_identifier` then `content["identifier"] = {"identifier_value": handle, "identifier_type": "handle"}`; `instrument_iri(handle)`; loud `ResolverError` | not in map (map produces the same Identifier shape from the source PID) | `SMS:identifier`, `B2INST:identifier`, `SMS:content_keys`, `B2INST:content_keys` |
| PI13 | `SENSOR_SLOTS` includes `"description"`; `kit-sms` `fields["description"] = ["data/attributes/description"]`; real records empty; tests assert `"description" not in content` | mapped slots omit `description` (no regimo slot) | `SMS:description_absent`, `B2INST:description_absent`, `BOTH:empty_record_all_none` |
| PI14 | `_map_fields`: `if value not in (None, ""): content[slot] = value` | every slot `expr`: `… or None` / guarded indexing | `SMS:serial_number_absent`, `SMS:PI1:both_empty_omitted`, `SMS:PI3/PI4/PI7/PI9:*empty*`, `B2INST:PI2/PI5/PI8/PI10:*`, `BOTH:empty_record_all_none` |

### Driver-side responsibilities (not in the map) (PIDINST)

HTTP fetch (`Transport`), handle API resolution, service selection by URL
prefix, B2INST `api_prefix` rewrite (`/records/<id>` → `/api/records/<id>`),
source-handle verification and overwrite, loud `ResolverError`,
`Notification.emit`, `Socket.publish`, and the statement IRI
`https://hdl.handle.net/<handle>`.

### Documented omissions (PIDINST)

* `description` — no regimo `Sensor` slot (PI13).
* B2INST `metadata.InstrumentType[0].instrumentTypeName` — human label
  dropped; `sensor_type` takes the URI (PI8).
* Opaque/unmapped keys: B2INST `LandingPage`, B2INST `id`; SMS envelope
  `type`/`id`/`links`/`relationships`/`jsonapi`; SMS attributes not read by
  the resolver (status, inventory number, timestamps, flags, owner groups,
  keywords, manufacturer URI).
* `sensor_type` plain label vs `uriorcurie` range discrepancy (PI7) —
  documented caveat; no fabricated URI.

Related cards: REF-010 · REF-011 · FEAT-015 · CF2-004 · CF2-012.

## Notes

* The pattern identifiers above are exactly those of the **Pattern Catalogue**; downstream SHACL-rule generation can select the `CONSTRUCT` block per identifier as described for the interactive CLI.
* CV passthrough (DMP/SMS → internal keeps the CV term/URI) is uniformly `direct-property-mapping`; target-side re-encodings (free text → RDA contributor CV, items list → array, datasheet overrides) are `literal-transformation` / `default-injection`.
* `security_and_privacy` (internal-format gap) and a machine-readable dataset↔sensor link are not yet represented in the v0.2 target classes; they are listed here for completeness and would switch from `—`/`existence-conditional` to concrete patterns in a later spec revision.

## The 'Target Class' Problem

In RDF-based metadata mapping, a fundamental challenge arises when the source schema and the target schema define entity boundaries differently. 

The **'Target Class' Problem** refers to the requirement of defining the scope of a transformation rule. When using SHACL for inference or transformation (e.g., using `sh:nodeShape` to define rules), we must determine:
1.  **Which entities** are subject to the transformation (the `sh:targetClass`).
2.  **How to handle** entities that might exist in the source dataset but do not have an explicit class definition matching the expected source `sh:targetClass`.

If the source graph is loosely typed or relies on implicit property-based typing, using `sh:targetClass` might fail to capture all intended instances. Conversely, over-broad targets lead to computational overhead and potential "collisions" where properties are incorrectly mapped to entities that share the same class but exist in different contexts.

---

## Pattern 1: Property-to-Property Mapping (Simple)

This pattern represents the simplest form of transformation: a direct mapping of a literal value from a source property in `oemetadata` to a target property in `dcat`.

### Description
We want to map the title field of a dataset entry defined in the `oemetadata` schema to the `dcterms:title` field within the `dcat:Record` (or `dcat:Dataset`) structure. This does not involve structural changes, only the projection of a value from a specific property path to a new predicate.

### SHACL Transformation Rule

```turtle
@prefix sh: [http://www.w3.org/ns/shacl#](http://www.w3.org/ns/shacl#) .
@prefix dcterms: [http://purl.org/dc/terms/](http://purl.org/dc/terms/) .
@prefix oemetadata: [https://github.com/OpenEnergyPlatform/oemetadata/blob/develop/oemetadata/v2/v20/context.json] .
@prefix dcat: [http://www.w3.org/ns/dcat#](http://www.w3.org/ns/dcat#) .

# Pattern: Direct Property Mapping
# This shape assumes the subject is an instance of an Oemetadata Dataset
ex:TopElementToDatasetRule
    a sh:NodeShape ;
    sh:targetSubjectsOf owl:versionInfo ;
    sh:rule [
        a sh:SPARQLRule ;
        sh:construct """
            PREFIX dac4: <http://datacite.org/schema/kernel-4#>
            PREFIX owl: <http://www.w3.org/2002/07/owl#>
            CONSTRUCT {
                $this a dcat:Dataset ;
                $this dct:title ?title .
            }
            WHERE {
                $this owl:versionInfo ?_ ;
                $this  dct:title ?title .
            }
        "" ;
    ] .

---

## Interactive Creation of Transformation Specifications

The script `src/omi/crosswalks/interactive_creation.py` implements the CLI-guided workflow from `planning/Metadata Crosswalk - Interactive Creation.md`. It interviews the user about their data and the target schema — in data terms, never in pattern jargon — and derives the applicable patterns from the answers.

### Usage

```bash
python -m omi.crosswalks.interactive_creation new \
    --name oemetadata_to_dcat --source oemetadata-2.0.4 --target dcat-3 \
    --direction uplift

python -m omi.crosswalks.interactive_creation resume oemetadata_to_dcat
```

The interview is resumable: every answer is written to `<name>.cw-session.json`. At every question `b` goes back one step (inside a key's question group it restarts that group; at the group's first question it returns to the previous key, whose decisions are discarded for a clean redo), `s` skips (recorded as TODO), `?` prints an explanation, and `q` saves and quits.

### Understandability Features

* **Explicit questions.** The routing question spells out what property / container / class means in data terms with source examples; every pattern choice prints a one-line hint underneath each option, so the distinction is visible without pressing `?`. Guard, identifier, and constraint questions list their options with hints the same way.
* **Hierarchical target proposals.** Target properties and classes are shown **grouped by where they live in the target schema** (e.g. DataCite properties under *Resource — core attributes* vs. *GeoLocation — geographic attributes*), not as a flat list. The group label acts as the taxonomical place of each proposal.
* **Recommendation with neighbourhood.** When the project crosswalk (`OEMeta_mappings.md`, Patterns Map) recommends a target term for a source key, the header names the recommendation, its group, and its **neighbours** (the sibling terms of the same group), and the entry is marked inline; plain Enter accepts it.
* **Mandatory-attribute hints.** At the constraint check, well-known mandatory attributes of the created target class (per DCAT-AP / DataCite 4.x, e.g. DataCite `Resource` requires identifier, creator, title, publisher, publicationYear, resourceType) are listed, marked as already mapped or still needed, with an explicit *please verify against the target profile* note.

### Question → Pattern Mapping

| Stage | CLI Question | Answer leads to |
| --- | --- | --- |
| Setup | source / target / direction / scope | session metadata |
| Per key | What kind of information is it (property / container / class)? | routes to Q1/Q4/Q6 question sets |
| Q1 (class) | How does this key correspond to target classes? | `direct-class-mapping`, `class-specialisation` (with value→class lookup), `class-generalisation`, `literal-to-node-promotion` |
| Q4 (property) | Which target situation applies? | `direct-property-mapping`, `literal-transformation` (with cast note), `inverse-property-mapping`, `literal-to-node-promotion` (with value→predicate lookup) |
| Q5 (guard) | Should the mapping always apply? | `type-conditional`, `value-conditional`, `existence-conditional`, or no guard |
| Q6 (container) | How is the container represented? | `nesting`, `flattening`, `reification` (with child properties) |
| Q7 (identifier) | How is the target node identified? | URI minting template / blank node / source IRI |
| Constraint check | Which mandatory attributes are missing? | `default-injection` (fixed value or `{parent}` template) — the counterpart of `existence-conditional` |
| Review | Accept and emit? | writes `<name>.cw.yaml` |

### Emitted Artifacts

* **`<name>.cw-session.json`** — the full interview state (resumable, diffable).
* **`<name>.cw.yaml`** — the transformation specification, grouped into `classes`, `properties`, `containers`, `defaults`, and `todo` sections; each entry carries its pattern identifier from the catalogue above so downstream SHACL-rule generation (see below and the TTL files in this directory) can select the right `CONSTRUCT` block template per pattern.

### From Specification to SHACL Rules

`src/omi/crosswalks/generate_shacl.py` turns a finished specification into a SHACL SPARQL-rule skeleton:

```bash
uv run generate_shacl.py experiment_01        # reads experiment_01.cw.yaml -> experiment_01.ttl
uv run generate_shacl.py experiment_01 --out my_rules.ttl
```

One `sh:NodeShape` with one `sh:SPARQLRule` is emitted per specification entry, following the structure of the hand-written crosswalks in this directory (e.g. `oemetadata_2-0-4_to_dcat_3.ttl`). The `CONSTRUCT`/`WHERE` body is selected by the pattern identifier:

| Pattern | Generated rule body |
| --- | --- |
| `direct-property-mapping` | `$this <target> ?value` from `$this oem:<key> ?value` |
| `literal-transformation` | adds `BIND(<cast>(?value) AS ?cast)` parsed from the cast note (e.g. `string -> xsd:date`) |
| `inverse-property-mapping` | direction reversed: `?value <target> $this` |
| `literal-to-node-promotion` | `VALUES` lookup table from the spec's `lookup` |
| `nesting` | creates a child node (`?node a <class>` with the child properties), linked via a parent link property; node URI minted from the identifier strategy |
| `flattening` | child properties attached directly to `$this` |
| `reification` | child node as association (`?assoc`), blank-node identifier |
| `default-injection` | `FILTER NOT EXISTS` guard plus a fixed value or `{parent}` URI template |

The output is a **skeleton**: rule structure and pattern bodies are generated mechanically, but two modelling decisions remain open and are flagged with `# TODO` comments at the top of the file:

1. **Source representation** — which IRIs represent the source keys (the generated rules assume `oem:<key>` predicates under `https://openenergyplatform.org/oemetadata/2.0.4/#`; adjust the namespace to whatever your JSON -> RDF step produces).
2. **Target vocabulary binding** — DataCite terms are mapped to common RDF equivalents (`title` -> `dcterms:title`, `pointLatitude` -> `geo:lat`, ...) where one exists; anything else becomes a `target:` placeholder to replace.

Hand-finish those bindings, then validate and execute the rules with pySHACL's advanced features (`pyshacl --advanced` supports SHACL Rules), and integrate the file like the other crosswalks in this directory.
