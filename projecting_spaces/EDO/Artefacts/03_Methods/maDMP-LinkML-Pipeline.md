---
type: method-doc
title: "maDMP LinkML pipeline — from pigeon attribute-values to semantically enriched regimo records"
status: draft               # draft | review | accepted
created: 2026-12-06
owner: "@me"
tags:
  - madmp
  - linkml
  - transformation
  - regimo
related:
  - "[[Context Map]]"
  - "[[DDD]]"
  - "[[maDMP-model-1.2]]"
  - "[[REF-001]]"
---

# maDMP LinkML Pipeline — from pigeon attribute-values to semantically enriched regimo records

> **One-liner:** values captured against pigeon questionary attributes flow
> through RDMO into a machine-actionable DMP (RDA maDMP 1.2, expressed in
> LinkML), are transformed rule-by-rule into **regimo** — the EDO interlingua —
> and land as semantically enriched, stable-IRI records in the graph store,
> announcing themselves on the bus.

---

## 1 · The pipeline at a glance

```mermaid
flowchart TD
    P["pigeon attribute-values<br/>(schema/source_models/pigeon/variants —<br/>questionary XML + doi_mapping.yaml)"]
    R["RDMO instance<br/>(answers stored against RDMO attributes)"]
    D["maDMP document<br/>(RDA maDMP 1.2 — DMPData root,<br/>EDO subset madmp-edo.yaml)"]
    G["regimo records<br/>(schema/target_models/regimo/regimo-schema.yaml —<br/>Project, Dataset, Distribution, Person, …)"]
    S["semantic store<br/>(skolemized Turtle per project —<br/>Fuseki default graph, JSON-LD-compatible)"]
    B["bus notifications<br/>(edo.projects.v1 / edo.dmp.v1)"]

    P -->|"rdmo-steward add<br/>(attributes → options → sections → catalog)"| R
    P -->|"doi drop-in: DataCite metadata<br/>serialised into attribute-values"| R
    R -->|"madmp-exporter (bespoke renderer)<br/>/ linkml-map engines"| D
    D -->|"madmp__to__regimo<br/>(linkml-map spec, rules P1–P47)"| G
    G -->|"SyncEngine: digest → transform →<br/>skolemize → Turtle → upsert"| S
    S -->|"one event per change"| B
```

The layering doctrine behind this chain is stated in
`schema/ontology/README.md`: **many sources, one interlingua**. Every source
questionary is normalised to the standard RDMO domain, then lifted through
maDMP into regimo; the executing engines stay generic — the mapping logic
lives entirely in declarative LinkML / linkml-map artefacts.

## 2 · Stage by stage

### 2.1 · Pigeon attribute-values (the source)

*Pigeon* is the internal codename of the canonical EDO questionary
([[REF-001]]). Its **domain** lives at `schema/source_models/pigeon/pigeon-schema.yaml`
(a deliberately broad LinkML spectrum of attributes); its concrete
**variants** — OEP, KIT Publication, Dublin-Core, Zenodo — are attribute
*families* within that domain, each self-contained under
`schema/source_models/pigeon/variants/<key>/` with:

* `xml/` — the importable RDMO artefacts in hard dependency order
  (`attributes.xml → options.xml → sections.xml → catalog.xml`),
* `doi_mapping.yaml` — the declarative table that serialises a DOI's
  DataCite metadata into this catalog's attribute-values (no fabricated
  answers),
* `rdmo_mapping.md` — how the variant maps onto the RDMO domain.

The install/remove **code** is `components/socket-rdmo/rdmo-steward`
(TUI/CLI, `add`/`remove`/`preview`, DOI drop-in with feasibility check); it
resolves the variant folders by convention. Once installed, a datasteward
(or the DOI drop-in) fills **attribute-values** into RDMO — each answer is
anchored to a path in the `https://kit.edu/terms` namespace, e.g.
`project/dataset/publication/platform` or
`project/dataset/distribution/access_url`.

### 2.2 · RDMO standard domain (the pivot)

`schema/rdmo_model/rdmo.linkml.yaml` is the LinkML face of RDMO's own
attribute tree (generated from the upstream export by
`rdmo-steward model convert`). RDMO reuses keys such as `identifier`,
`title`, `name` across contexts; the pivot is therefore **not flat** — leaf
keys become *generic top-level slots* shared by many classes. This is the
normalisation target every source questionary can reach, which keeps the
next lift source-agnostic.

### 2.3 · maDMP document (the exchange format)

The values leave RDMO as a **machine-actionable DMP** in the RDA maDMP
Common Standard 1.2 shape:

* **inside RDMO:** the `madmp-exporter` plugin renders a project (including
  snapshots) straight from the answers — *intelligence in YAML, generic
  driver*: all catalog intelligence lives in a declarative mapping spec
  (`renderer.py` + `madmp-export.mapping.yaml`).
* **outside RDMO (outer env):** the linkml-map engines execute the
  declarative specs; `pigeon__to__madmp` (being re-authored declaratively
  over `sources/pigeon/pigeon-schema.yaml` →
  `schema/target_models/madmp/madmp-edo.yaml`) is the direct lift of the canonical
  questionary into maDMP, kept alongside the RDMO route.

The document's root is `DMPData` — high-level information about the DMP
(title, contact, ethical issues, costs, contributors) aggregating `Project`,
`Dataset` (with `Distribution`, `Host`, `Metadata`, security/privacy),
`Contributor`, `Cost`, `Funding` and identifier structures.

### 2.4 · The maDMP LinkML model — how it was generated

The master LinkML model `schema/target_models/madmp/maDMP-model-1.2.yaml` is
**generated** from the authoritative JSON Schema source
(`schema/target_models/madmp/maDMP-schema-1.2.json`). The first pipeline
step is the structural mediator
`schema/target_models/madmp/Translation-Bindings/maDMP-pre-process.py`, which turns the
source into `maDMP-schema-normalised-lifted.json`, the format optimised for
the `schema-automator` import:

* **OneOf normalisation** — complex `oneOf` unions are simplified into
  standard array types, ensuring a deterministic `multivalued: true`
  translation in the resulting LinkML model.
* **Definition registry (`$defs`) cleanup** — a deep-traversal discovery
  registers every entity, regardless of nesting depth, as a top-level
  definition; a flat, clean registry for the generator.
* **Reification of array containers** — *wrapper* structures (Costs,
  Datasets, Contributors, …) defined as raw arrays in the original schema
  become explicit object classes with an `items` property. This forces the
  generator to treat them as formal classes, enabling explicit composition
  relationships (`Costs *--> Cost`).

Impact on the generated model:

1. **No inlining artefacts** — centralising all references in `$defs`
   removes the redundant "inlined class" duplication in generated diagrams.
2. **Explicit class hierarchy** — reified containers yield formal slot
   definitions, bridging otherwise disconnected classes.
3. **Deterministic relationships** — cardinality and range of every property
   are explicit, never inferred from anonymous nested structures.

Workflow:

```
Structures/maDMP-schema-1.2.json
    │  maDMP-pre-process.py
    ▼  (normalisation → registry discovery → array reification)
Structures/maDMP-schema-normalised-lifted.json
    │  schema-automator import-json-schema
    ▼
Models/maDMP-model-1.2.yaml          (the master LinkML model)
Models/madmp-edo.yaml                (the EDO working subset actually exported)
```

The generated model is designed for direct RDF/OWL serialisation.
Domain-specific attributes required for the KIT research infrastructure
follow the `https://kit.edu/terms/` URI namespace, ensuring global
identifier uniqueness and schema alignment with existing triple stores.

### 2.5 · The maDMP 1.2 class model (reference diagram)

The full RDA maDMP Common Standard 1.2 class model as reified by the
pipeline above (containers as classes, enumerations — language, currency,
country, access, certification, funding status — as value classes).

Rendered images (regenerate from `figures/madmp-model-1.2.puml` with
`java -jar plantuml.jar -tsvg/-tpng <file>`):

- `figures/madmp-model-1.2.svg` — vector, for viewing and web embedding
- `figures/madmp-model-1.2.png` — 2331 × 1428 px, for LaTeX/Word inclusion

![RDA maDMP Common Standard 1.2 class model](figures/madmp-model-1.2.svg)

```plantuml
@startuml
skinparam nodesep 10
hide circle
hide empty members
class "TechnicalResources" [[{None}]] {

}
class "TechnicalResource" [[{None}]] {
    {field} description : string
    {field} name : string
}
class "Dataset" [[{None}]] {
    {field} data_quality_assurance : string  [0..*]
    {field} description : string
    {field} is_reused : boolean
    {field} issued : string
    {field} keyword : string  [0..*]
    {field} personal_data : personal_data_options
    {field} preservation_statement : string
    {field} rights : string
    {field} sensitive_data : sensitive_data_options
    {field} title : string
    {field} type : string
}
"TechnicalResources" *--> "0..*" "TechnicalResource" : "items"
"Dataset" *--> "0..1" "TechnicalResources" : "technical_resource"
class "TechnicalResourceID" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"TechnicalResource" *--> "0..*" "TechnicalResourceID" : "technical_resource_id"
class "ContributorRoles" [[{None}]] {

}
class "Contributors" [[{None}]] {

}
class "Costs" [[{None}]] {

}
class "Datasets" [[{None}]] {

}
class "Fundings" [[{None}]] {

}
class "Licenses" [[{None}]] {

}
class "PIDSystems" [[{None}]] {

}
class "SecurityAndPrivacyItems" [[{None}]] {

}
class "SecurityAndPrivacyItem" [[{None}]] {
    {field} description : string
    {field} title : string
}
"SecurityAndPrivacyItems" *--> "0..*" "SecurityAndPrivacyItem" : "items"
"Dataset" *--> "0..1" "SecurityAndPrivacyItems" : "security_and_privacy"
class "DMPData" [[{Provides high level information about the DMP, e.g. its title, modification date, etc. It is the root of this application profile. The majority of its fields are mandatory.}]] {
    {field} created : string
    {field} description : string
    {field} ethical_issues_description : string
    {field} ethical_issues_report : string
    {field} modified : string
    {field} title : string
}
class "RelatedIdentifier" [[{None}]] {
    {field} identifier : string
    {field} metadata_scheme : string
    {field} relation_type : string
    {field} resource_type : string
    {field} scheme_type : string
    {field} scheme_uri : string
    {field} type : string
}
"DMPData" *--> "0..*" "RelatedIdentifier" : "related_identifier"
"Dataset" *--> "0..*" "RelatedIdentifier" : "related_identifier"
class "RDADMPCommonStandardForMachine-actionableDataManagementPlans" [[{None}]] {

}
"RDADMPCommonStandardForMachine-actionableDataManagementPlans" *--> "1" "DMPData" : "dmp"
class "Project" [[{None}]] {
    {field} description : string
    {field} end : string
    {field} start : string
    {field} title : string
}
class "ProjectID" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"Project" *--> "0..*" "ProjectID" : "project_id"
"Project" *--> "0..1" "Fundings" : "funding"
"DMPData" *--> "0..*" "Project" : "project"
class "PIDSystemType" [[{None}]] {

}
class "Host" [[{To provide information on quality of service provided by infrastructure (e.g. repository) where data is stored.}]] {
    {field} availability : string
    {field} backup_frequency : string
    {field} backup_type : string
    {field} description : string
    {field} storage_type : string
    {field} title : string
    {field} url : string
}
"PIDSystems" *--> "0..*" "PIDSystemType" : "items"
"Host" *--> "0..1" "PIDSystems" : "pid_system"
class "Metadata" [[{None}]] {
    {field} description : string
}
class "MetadataStandardID" [[{None}]] {
    {field} identifier : string
    {field} type : type_options
}
"Metadata" *--> "1..*" "MetadataStandardID" : "metadata_standard_id"
class "LanguageCode" [[{Language of the metadata expressed using ISO 639-3.}]] {

}
"Metadata" *--> "1" "LanguageCode" : "language"
"Dataset" *--> "0..*" "Metadata" : "metadata"
class "Distribution" [[{None}]] {
    {field} access_url : string
    {field} available_until : string
    {field} byte_size : integer
    {field} description : string
    {field} download_url : string
    {field} issued : string
    {field} title : string
}
class "MIMEType" [[{None}]] {

}
"Distribution" *--> "0..*" "MIMEType" : "format"
class "License" [[{None}]] {
    {field} license_ref : string
    {field} start_date : string
}
"Licenses" *--> "0..*" "License" : "items"
"Distribution" *--> "0..1" "Licenses" : "license"
"DMPData" *--> "1" "LanguageCode" : "language"
"Dataset" *--> "1" "LanguageCode" : "language"
class "HostID" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"Host" *--> "0..*" "HostID" : "host_id"
class "Booleanish" [[{To indicate whether there are ethical issues related to data that this DMP describes. Allowed values: yes, no, unknown}]] {

}
class "CountryCode" [[{Physical location of the data expressed using ISO 3166-1 country code.}]] {

}
class "Certification" [[{Repository certified to a recognised standard. Allowed values: din31644, dini-zertifikat, dsa, iso16363, iso16919, trac, wds, coretrustseal}]] {

}
"Host" *--> "0..1" "Booleanish" : "support_versioning"
"Host" *--> "0..1" "CountryCode" : "geo_location"
"Host" *--> "0..1" "Certification" : "certified_with"
"Distribution" *--> "0..1" "Host" : "host"
class "Funding" [[{None}]] {

}
class "GrantID" [[{Grant ID of the associated project}]] {
    {field} identifier : string
    {field} type : string
}
"Funding" *--> "0..1" "GrantID" : "grant_id"
"Fundings" *--> "0..*" "Funding" : "items"
class "FundingStatus" [[{To express different phases of project lifecycle. Allowed values: planned, applied, granted, rejected}]] {

}
"Funding" *--> "0..1" "FundingStatus" : "funding_status"
class "FunderID" [[{Funder ID of the associated project}]] {
    {field} identifier : string
    {field} type : string
}
"Funding" *--> "1" "FunderID" : "funder_id"
class "DataAccess" [[{Indicates access mode for data. Allowed values: open, shared, closed}]] {

}
"Distribution" *--> "1" "DataAccess" : "data_access"
"Dataset" *--> "0..*" "Distribution" : "distribution"
"Datasets" *--> "0..*" "Dataset" : "items"
"DMPData" *--> "1" "Datasets" : "dataset"
class "DatasetID" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"Dataset" *--> "1" "DatasetID" : "dataset_id"
class "Creator" [[{None}]] {
    {field} mbox : string
    {field} name : string
}
class "AlternateIdentifier" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"Dataset" *--> "0..*" "Creator" : "creator"
"Dataset" *--> "0..*" "AlternateIdentifier" : "alternate_identifier"
class "DMPID" [[{Identifier for the DMP itself}]] {
    {field} identifier : string
    {field} type : string
}
"DMPData" *--> "1" "DMPID" : "dmp_id"
class "Contact" [[{Specifies the party which can provide any information on the DMP. This is not necessarily the DMP creator, and can be a person or an organisation.}]] {
    {field} mbox : string
    {field} name : string
}
"DMPData" *--> "1" "Booleanish" : "ethical_issues_exist"
"DMPData" *--> "0..1" "Costs" : "cost"
"DMPData" *--> "0..1" "Contributors" : "contributor"
"DMPData" *--> "1" "Contact" : "contact"
"DMPData" *--> "0..*" "AlternateIdentifier" : "alternate_identifier"
class "Cost" [[{None}]] {
    {field} description : string
    {field} title : string
    {field} value : float
}
class "CurrencyCode" [[{Allowed values defined by ISO 4217}]] {

}
"Cost" *--> "0..1" "CurrencyCode" : "currency_code"
class "CreatorID" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"Creator" *--> "1..*" "CreatorID" : "creator_id"
class "Affiliation" [[{None}]] {
    {field} name : string
}
"Creator" *--> "0..*" "Affiliation" : "affiliation"
"Costs" *--> "0..*" "Cost" : "items"
class "Contributor" [[{None}]] {
    {field} mbox : string
    {field} name : string
}
"Contributors" *--> "0..*" "Contributor" : "items"
class "ContributorRole" [[{Contributors role(s) within the process of data management (incl. planning). It is recommended to use contributor types of DataCite Metadata Schema (https://datacite-metadata-schema.readthedocs.io/en/4.5/appendices/appendix-1/contributorType/).}]] {

}
"ContributorRoles" *--> "0..*" "ContributorRole" : "items"
"Contributor" *--> "1" "ContributorRoles" : "role"
class "ContributorID" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"Contributor" *--> "1..*" "ContributorID" : "contributor_id"
"Contributor" *--> "0..*" "Affiliation" : "affiliation"
class "ContactID" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"Contact" *--> "1..*" "ContactID" : "contact_id"
"Contact" *--> "0..*" "Affiliation" : "affiliation"
class "AffiliationID" [[{None}]] {
    {field} identifier : string
    {field} type : string
}
"Affiliation" *--> "1" "AffiliationID" : "affiliation_id"
@enduml
```

Reading guide: `DMPData` is the root; every `*-->` composition with an
`items` property is a reified container (see §2.4); the leaf "classes" with
no fields (`LanguageCode`, `CurrencyCode`, `CountryCode`, `DataAccess`,
`Certification`, `FundingStatus`, `Booleanish`, …) are the standard's
**enumerations**, kept as classes so the LinkML model can pin their allowed
values.

### 2.6 · maDMP → regimo (the interlingua)

`schema/transformations/madmp__to__regimo/` carries the transformation
**specification** `map.linkml-map.yaml` — the single container of the
mapping logic: the DMP half of the pattern catalogue (`../patterns.md`,
rules **P1–P47**) compiled into a linkml-map TransformationSpecification
(card CF2-004). Its target schema is
`schema/target_models/regimo/regimo-schema.yaml`, the **regimo interlingua**
(formerly "EDO intermediate format", card CF1-006):

* JSON-LD-compatible; class and slot `mappings` fix the **vocabulary IRIs**
  (semantic enrichment is declared in the model itself, not bolted on:
  `Dataset ↔ dcat:Dataset`, `Distribution ↔ dcat:Distribution`,
  `Person ↔ foaf:Person`, `Contribution ↔ prov:Attribution`,
  `Sensor ↔ sosa:Sensor`, …).
* **PID-graph aligned** (2026-12-04): node types, PID schemes
  (RAiD, SWHID, IGSN, ORCID, ROR) and provenance/version edges follow the
  research-artefact PID-graph design; regimo's node types include
  `Project`, `Person`, `Contribution`, `Organization`, `Funder`, `Funding`,
  `Cost`, `Dataset`, `Distribution`, `License`, `Host`, `Sensor`,
  `MeasuredProperty`, `MeasurementSeries`, `SamplingPlan`, `Software`,
  `Publication`, `VocabularyTerm`, `PhysicalSample`, `Column`.
* Executed by generic engines — `fuseki-proto agnostic-trip` (the
  linkml-map ObjectTransformer) and the spec's verification fixtures;
  every transformation is verified declaratively (linkml-map spec +
  fixtures, FEAT-015) before it is trusted.

This is where pigeon attribute-values become **records**: a
`project/dataset/distribution/*` family of answers arrives as a maDMP
`Dataset` with `Distribution`s, `Host`, `License`s and identifiers, and
leaves the transformation as a regimo `Dataset` node with typed edges to
`Distribution`, `License`, `Host`, `Person`/`Organization` nodes — each
carrying its identifier, provenance and vocabulary bindings.

### 2.7 · Storage — semantically enriched, reproducible

`core/src/regimo_core/sync/engine.py` (the **SyncEngine**, CF1) does one
`run_once`:

1. list the projects on the RDMO instance (REST API, token auth),
2. pull each project's maDMP from the export-plugin endpoint and digest it
   (SHA-256 over the canonical JSON),
3. transform new/changed maDMPs into regimo, **skolemize blank nodes into
   stable project IRIs** (REV-001 #1) and write one **Turtle artifact** per
   project,
4. drop artifacts of projects that vanished on the RDMO side,
5. update the **Fuseki default graph**: per-project upsert/removal when
   every artifact is skolemized, whole-graph replace otherwise,
6. publish **one semantic event per change** on the `edo.projects.v1` topic.

Unchanged projects are skipped entirely (digest comparison); a per-project
artifact whose file is missing or whose digest no longer matches the
persisted state is re-transformed (self-healing). The dual representation
(regimo §6) keeps JSON-LD documents *and* the graph index; the DMP
statements also exist as **notifications** on the bus (`edo.dmp.v1`,
[[Context Map]] §4) — transportable collections of regimo-expressed
statements, consumable by services and humans alike.

---

## 3 · Where everything lives today

Folder taxonomy (2026-12-06 DDD restructuration): `schema/` is organised by
**model role** — `source_models/` (what a questionary asks), `rdmo_model/`
(the pivot every source normalises to), `target_models/` (what downstream
consumers receive) — with the declarative `transformations/` chaining them
(see `schema/README.md`). The steward's install/remove/drop-in **code**
lives in `components/socket-rdmo/rdmo-steward` (ubiquitous language: the
datasteward is the actor; the tool is the steward tool).

| Pipeline role | Location |
|---|---|
| Pigeon source schema | `schema/source_models/pigeon/pigeon-schema.yaml` |
| Questionary variants (attribute families) | `schema/source_models/pigeon/variants/<key>/` (`xml/`, `doi_mapping.yaml`, `rdmo_mapping.md`) |
| Install/remove/preview + DOI drop-in code | `components/socket-rdmo/rdmo-steward` |
| RDMO standard domain (pivot model) | `schema/rdmo_model/` (`attributes.xml` → `rdmo.linkml.yaml`) |
| maDMP master LinkML model | `schema/target_models/madmp/maDMP-model-1.2.yaml` |
| EDO maDMP working subset | `schema/target_models/madmp/madmp-edo.yaml` |
| maDMP JSON Schema source (+ normalised lift) | `schema/target_models/madmp/` (`maDMP-schema-1.2.json`, `maDMP-schema-normalised-lifted.json`) |
| Pre-processing mediator | `schema/target_models/madmp/Translation-Bindings/maDMP-pre-process.py` |
| maDMP exporter (in-RDMO rendering) | `components/socket-rdmo/madmp-exporter` |
| maDMP → regimo specification | `schema/transformations/madmp__to__regimo/map.linkml-map.yaml` |
| regimo interlingua | `schema/target_models/regimo/regimo-schema.yaml` (→ `regimo.ttl`, same folder) |
| Sync + skolemization + graph store + events | `core/src/regimo_core/sync/` |

---
*Maintained by: A. Koubaa, Karlsruhe Institute of Technology*
