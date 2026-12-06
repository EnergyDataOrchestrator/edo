# OEP variant — mapping to the RDMO domain

The **OEP variant** (catalog `https://kit.edu/terms/questions/catalog/pigeon`,
shown in RDMO as **“OEP Catalog”**) is the full questionary: it covers the
Publication Target, Instrument Identification, a repeatable **Dataset
Description** section whose answers feed an OEP / maDMP-style dataset
description, and the **OEP Metadata** section asking **every badged OEMetadata
field** — Iron, Bronze, Silver, Gold, Platinum *and* the Module tier (see
`schema/README.md`).

## OEP Metadata (all badges)

The **OEP Metadata** section mirrors the OEMetadata JSON schema
(`schema/schema.json`) for **all badged fields**. Attributes sit
under the parent `project/dataset/oep/…`; the questionset structure mirrors
the JSON arrays (repeatable questionsets), and structural 1:1 JSON objects
(`embargoPeriod`, `schema`, `projectContext`, `spatialCoverage`, `spatial`,
`temporal`, `dialect`, `moduleEnergySystems`) are kept as attribute-path
segments while their leaves are asked directly. The only schema fields **not**
asked are the unbadged structural ones (`review`, `metaMetadata`) and the
top-level array/aggregate containers themselves.

### Page “Dataset”

| Question (askable) | RDMO attribute (answer sink) | Widget | Badge | OEMetadata path |
|---|---|---|---|---|
| What is the (technical) name of the dataset, e.g. model_draft? | `…/oep/name` | text | Iron | `name` |
| What is the human-readable title of the dataset? | `…/oep/title` | text | Bronze | `title` |
| Please describe the dataset. | `…/oep/description` | textarea | Bronze | `description` |
| Which OEP topic(s) does the dataset belong to? *(multi-value)* | `…/oep/topics` | text | Bronze | `topics[]` |
| Who is the publisher of the project context? | `…/oep/project_context/publisher` | text | Bronze | `projectContext.publisher` |

### Page “Contributors” — repeatable questionset `oep/contributors`

| Question | RDMO attribute | Badge | OEMetadata path |
|---|---|---|---|
| What is the name of this contributor? | `…/oep/contributors/title` | Bronze | `contributors[].title` |
| What is the organisation of this contributor? | `…/oep/contributors/organization` | Bronze | `contributors[].organization` |
| What is the identifier (e.g. ORCID) or path of this contributor? | `…/oep/contributors/path` | Bronze | `contributors[].path` |
| Which role(s) did this contributor have? *(multi-value)* | `…/oep/contributors/roles` | Bronze | `contributors[].roles[]` |
| When did this contribution happen? | `…/oep/contributors/date` | Bronze | `contributors[].date` |
| Which object did this contributor work on? | `…/oep/contributors/object` | Bronze | `contributors[].object` |
| Any comment on this contribution? | `…/oep/contributors/comment` | Bronze | `contributors[].comment` |

### Page “Dataset Licenses” — repeatable questionset `oep/dataset_licenses`

| Question | RDMO attribute | Badge | OEMetadata path |
|---|---|---|---|
| What is the SPDX identifier of this license? | `…/dataset_licenses/name` | Bronze | `datasetLicenses[].name` |
| What is the official name of this license? | `…/dataset_licenses/title` | Bronze | `datasetLicenses[].title` |
| What is the URL of the license text? *(url)* | `…/dataset_licenses/path` | Bronze | `datasetLicenses[].path` |
| Any special instruction on how to apply this license? | `…/dataset_licenses/instruction` | Bronze | `datasetLicenses[].instruction` |
| Who must be attributed under this license? | `…/dataset_licenses/attribution` | Bronze | `datasetLicenses[].attribution` |
| What is the copyright statement for this license? | `…/dataset_licenses/copyright_statement` | Bronze | `datasetLicenses[].copyrightStatement` |

### Page “Resources” — repeatable questionset `oep/resources`

Direct questions on each resource:

| Question | RDMO attribute | Badge | OEMetadata path |
|---|---|---|---|
| What is the (technical) name of this resource? | `…/oep/resources/name` | Iron | `resources[].name` |
| What is the path (e.g. file name) of this resource? | `…/oep/resources/path` | Bronze | `resources[].path` |
| When was this resource published? | `…/oep/resources/publication_date` | Bronze | `resources[].publicationDate` |
| When does the embargo period of this resource start? | `…/oep/resources/embargo_period/start` | Bronze | `resources[].embargoPeriod.start` |
| When does the embargo period of this resource end? | `…/oep/resources/embargo_period/end` | Bronze | `resources[].embargoPeriod.end` |
| Is the embargo period of this resource currently active? *(yes/no)* | `…/oep/resources/embargo_period/is_active` | Bronze | `resources[].embargoPeriod.isActive` |
| Which field(s) form the primary key of this resource? *(multi-value, required)* | `…/oep/resources/schema/primary_key` | Iron | `resources[].schema.primaryKey[]` |

Nested repeatable questionsets:

- **Sources** (`…/oep/resources/sources`): title, description, DOI (`path`),
  publication year, authors *(multi-value)* — Bronze
  (`resources[].sources[]`), plus a nested **Source Licenses** questionset
  (`…/sources/source_licenses/{name,title,path,instruction,attribution,
  copyright_statement}`, Bronze; `path` as url).
- **Resource Licenses** (`…/oep/resources/resource_licenses/{name,title,path,
  instruction,attribution,copyright_statement}`, Bronze; `path` as url).
- **Fields** (`…/oep/resources/schema/fields`): name, type *(both required)*
  and nullable *(yes/no, required)* — Iron (`resources[].schema.fields[]`).
- **Foreign Keys** (`…/oep/resources/schema/foreign_keys`): local field(s)
  *(multi-value, required)*, plus a nested **Reference** questionset
  (`…/foreign_keys/reference/{resource,fields}`, both required, `fields`
  multi-value) — Iron (`resources[].schema.foreignKeys[]`).
- **Subject** (`…/oep/resources/subject`): name + id (IRI) in ontology terms —
  Platinum (`resources[].subject[]`).
- **Timeseries** (`…/oep/resources/temporal/timeseries`): start, end,
  resolution value/unit, alignment, aggregation type — Silver
  (`resources[].temporal.timeseries[]`).

Additional direct questions on each resource (Silver/Gold/Platinum tiers):

| Question | RDMO attribute | Badge | OEMetadata path |
|---|---|---|---|
| What is the human-readable title of this resource? | `…/oep/resources/title` | Silver | `resources[].title` |
| Please describe this resource. *(textarea)* | `…/oep/resources/description` | Silver | `resources[].description` |
| What is the identifier of this resource on the Open Energy Databus? | `…/oep/resources/databus_id` | Platinum | `resources[].databusId` |
| What is the type of this resource (e.g. 'table')? | `…/oep/resources/type` | Gold | `resources[].type` |
| What is the file format of this resource? | `…/oep/resources/format` | Gold | `resources[].format` |
| Which character encoding does this resource use? | `…/oep/resources/encoding` | Gold | `resources[].encoding` |
| Which predefined OEP topic(s) does this resource belong to? *(multi-value)* | `…/oep/resources/topics` | Bronze | `resources[].topics[]` |
| Which freely selectable keywords describe this resource? *(multi-value)* | `…/oep/resources/keywords` | Silver | `resources[].keywords[]` |
| What is the reference date of this resource? *(ISO 8601)* | `…/oep/resources/temporal/reference_date` | Silver | `resources[].temporal.referenceDate` |
| What is the postal address of the location of this resource? | `…/oep/resources/spatial/location/address` | Silver | `resources[].spatial.location.address` |
| Which IRI (e.g. Wikidata) identifies the location? *(url)* | `…/oep/resources/spatial/location/id` | Platinum | `resources[].spatial.location.id` |
| What is the latitude of the location? | `…/oep/resources/spatial/location/latitude` | Gold | `resources[].spatial.location.latitude` |
| What is the longitude of the location? | `…/oep/resources/spatial/location/longitude` | Gold | `resources[].spatial.location.longitude` |
| What is the name of the region covered by this resource? | `…/oep/resources/spatial/extent/name` | Silver | `resources[].spatial.extent.name` |
| What is the URI reference for the region? *(url)* | `…/oep/resources/spatial/extent/id` | Platinum | `resources[].spatial.extent.id` |
| What is the value of the spatial resolution? | `…/oep/resources/spatial/extent/resolution_value` | Silver | `resources[].spatial.extent.resolutionValue` |
| What is the unit of the spatial resolution? | `…/oep/resources/spatial/extent/resolution_unit` | Silver | `resources[].spatial.extent.resolutionUnit` |
| Which bounding box [minLon, minLat, maxLon, maxLat] covers this resource? | `…/oep/resources/spatial/extent/bounding_box` | Gold | `resources[].spatial.extent.boundingBox[]` |
| Which coordinate reference system (EPSG code) applies? | `…/oep/resources/spatial/extent/crs` | Gold | `resources[].spatial.extent.crs` |
| Which character sequence separates the fields of this resource? | `…/oep/resources/dialect/delimiter` | Silver | `resources[].dialect.delimiter` |
| Which symbol separates the integer from the fractional part of numbers? | `…/oep/resources/dialect/decimal_separator` | Silver | `resources[].dialect.decimalSeparator` |

### Page “Context & Coverage” — dataset-level Silver/Gold/Platinum fields

| Question | RDMO attribute | Widget | Badge | OEMetadata path |
|---|---|---|---|---|
| What is the unique identifier (path) of the dataset? | `…/oep/path` | text | Bronze | `path` |
| What is the identifier of this dataset on the Open Energy Databus? | `…/oep/databus_id` | text | Platinum | `databusId` |
| What is the @context IRI explaining the metadata keys in ontology terms? | `…/oep/at_context` | text (url) | Platinum | `@context` |
| What is the name of the spatial coverage of the dataset? | `…/oep/spatial_coverage/name` | text | Silver | `spatialCoverage.name` |
| What is the URI reference for the region covered by the dataset? | `…/oep/spatial_coverage/id` | text (url) | Platinum | `spatialCoverage.id` |
| What is the reference date of the dataset? *(ISO 8601)* | `…/oep/reference_date` | text | Silver | `referenceDate` |
| Which version string identifies this dataset? | `…/oep/version` | text | Silver | `version` |
| Which image should be used for this data package (URL)? | `…/oep/image` | text (url) | Gold | `image` |
| Which language(s) are used in the data structures or metadata? *(multi-value)* | `…/oep/languages` | text | Gold | `languages[]` |
| Which freely selectable keywords describe this dataset? *(multi-value)* | `…/oep/keywords` | text | Silver | `keywords[]` |

plus a repeatable **Subject** questionset (`…/oep/subject`): name + id (IRI)
in ontology terms — Platinum (`subject[]`).

### Page “Project Context” — Gold projectContext fields

All attributes under `…/oep/project_context/…` (`projectContext.*`):

| Question | RDMO attribute | Widget | Badge | OEMetadata path |
|---|---|---|---|---|
| What is the title of the project associated with this dataset? | `…/oep/project_context/title` | text | Gold | `projectContext.title` |
| What is the homepage URL of the project? | `…/oep/project_context/homepage` | text (url) | Gold | `projectContext.homepage` |
| What is the URL of the project documentation? | `…/oep/project_context/documentation` | text (url) | Gold | `projectContext.documentation` |
| What is the URL of the project's source code? | `…/oep/project_context/source_code` | text (url) | Gold | `projectContext.sourceCode` |
| What is the URL of the publisher's logo? | `…/oep/project_context/publisher_logo` | text (url) | Gold | `projectContext.publisherLogo` |
| Who can be contacted about this dataset (email or GitHub handle)? | `…/oep/project_context/contact` | text | Gold | `projectContext.contact` |
| Which entity provides the funding for this project? | `…/oep/project_context/funding_agency` | text | Gold | `projectContext.fundingAgency` |
| What is the URL of the funding agency's logo? | `…/oep/project_context/funding_agency_logo` | text (url) | Gold | `projectContext.fundingAgencyLogo` |
| What is the grant number assigned by the funding agency? | `…/oep/project_context/grant_no` | text | Gold | `projectContext.grantNo` |

(`projectContext.publisher` — Bronze — is asked on the “Dataset” page.)

### Page “Energy Modules” — Module-tier OEMetadata extensions

The Module badge labels the OEP energy-system extension fields. The page asks
`moduleEnergySystems.moduleDescription` directly and wires the arrays as
repeatable questionsets, each with `name` + ontology `@id` (`at_id`):

| Questionset | RDMO attribute | OEMetadata path |
|---|---|---|
| Supply Technology | `…/oep/module_energy_systems/supply_technologies` | `moduleEnergySystems.supplyTechnologies[]` |
| Storage Technology | `…/oep/module_energy_systems/storage_technologies` | `moduleEnergySystems.storageTechnologies[]` |
| Supply Grid | `…/oep/module_energy_systems/supply_grid` | `moduleEnergySystems.supplyGrid[]` |
| Final Energy Carrier | `…/oep/module_energy_systems/final_energy_carrier` | `moduleEnergySystems.finalEnergyCarrier[]` |
| Demand Sector | `…/oep/module_energy_systems/demand_sectors` | `moduleEnergySystems.demandSectors[]` |

plus two repeatable questionsets for the other Module objects:

- **Measurement Data** (`…/oep/module_measurement_data`):
  instrument identifier/name/path/owner, manufacturer name, module description
  (`moduleMeasurementData[]`).
- **Transformation Software** (`…/oep/module_data_transformation_software`):
  software name/path/version/type, programming language, module description
  (`moduleDataTransformationSoftware[]`).

### Requiredness and honesty notes

- `is_optional=False` is used **only where the schema requires** a field:
  `schema.fields[].{name,type,nullable}`, `schema.primaryKey`,
  `foreignKeys[].fields`, `foreignKeys[].reference.{resource,fields}`.
  The schema’s top-level `required` is only `["resources"]`, so dataset
  `name`/`title`/`description` stay optional even though they are Iron/Bronze
  — an OEP upload in practice needs them, but the questionary follows the
  schema, not folklore. **Every** Silver/Gold/Platinum/Module field is asked
  optional — none of them is in a schema `required` list.
- The only controlled vocabulary in the schema is
  `schema.fields[].isAbout[].mappingRelation`
  (`skos:exactMatch / skos:narrowMatch / skos:broadMatch / skos:closeMatch /
  skos:relatedMatch`); it is asked as a select backed by the
  `oep_skos_mapping_relations` option set (`xml/options.xml`). The same option
  set also backs `valueReference[].mappingRelation` (the schema defines no
  enum there — both questions offer the SKOS set).
- No enums exist for `topics`, `roles`, license `name`, field `type`, resource
  `format`/`encoding`, so they stay free text; controlled option sets can be
  added when the OEP vocabularies are pinned.
- Badge counts drift between OEMetadata releases — the counts used for this
  mapping are recorded in `schema/README.md` (as parsed 2026-12-06: Iron 14,
  Bronze 53, Silver 29, Gold 22, Platinum 25, Module 38). The **questionary
  follows the schema paths, not the badge counts**, so a badge re-labelling in
  a future OEMetadata drop only affects the badge labels shown in question
  texts, not the structure.
- Dates (`publicationDate`, `embargoPeriod.start/end`, `referenceDate`,
  `contributors.date`) are plain text questions (ISO 8601 noted in the
  question text); a date widget can be introduced when the export format is
  fixed (FEAT-008).
- The schema has **no instrument/platform elements** — the Publication Target
  and Instrument Identification sections stay EDO-internal (routing/
  provenance), as documented below.

## How the questionary maps onto the RDMO domain

RDMO separates the **domain** (attribute tree that holds the answers) from the
**questionary** (catalog → sections → pages → questionsets/questions that ask
for the attributes). This variant installs both sides for its scope:

| Question (askable) | RDMO attribute (answer sink) | Widget | Options |
|---|---|---|---|
| On which platform do you plan to publish your data? | `project/dataset/publication/platform` | checkbox | `publication_platforms`: OEP, Zenodo (test), Internal |
| Which instrument do you plan to use to generate your data? | `project/dataset/instrument/pidinst` | textarea | — |
| What is the name of the instrument? | `project/dataset/instrument/name` | text | — |
| Who manufactures the instrument? | `project/dataset/instrument/manufacturer` | text | — |
| What is the model of the instrument? | `project/dataset/instrument/model` | text | — |
| What is the serial number of the instrument? | `project/dataset/instrument/serial_number` | text | — |
| What kind of sensor does the instrument use? | `project/dataset/instrument/sensor_type` | text | — |
| Where is the instrument located? | `project/dataset/instrument/location` | text | — |
| Describe the instrument. | `project/dataset/instrument/description` | textarea | — |
| What is the title of this distribution? | `project/dataset/distribution/title` | text | — |
| In which file format(s) is the data distributed? | `project/dataset/distribution/format` | checkbox | `data_formats`: CSV, JSON, XLSX, NetCDF, Parquet |
| What is the access URL of this distribution? | `project/dataset/distribution/access_url` | text (url) | — |

All URIs live under the internal namespace `https://kit.edu/terms/…`
(`project/dataset/…` inside the RDMO domain tree).

## Collection semantics

- The `distribution` attribute (`project/dataset/distribution`) is a
  **collection**: the Dataset Description section wires its three leaves into a
  repeatable (`is_collection`) questionset, so a dataset can declare any number
  of distributions (title / format / access URL each).
- The multi-valued questions (`publication/platform`, `distribution/format`)
  are checkboxes backed by the option sets imported from `xml/options.xml`.

## Standard catalog vs. extension attributes

- The **standard RDMO catalog** already supplies the dataset skeleton this
  variant builds on (`project/dataset/title`, `…/description`,
  `…/format`, `…/type`, `…/pids/...`, keywords, licensing, etc.). The variant
  does **not** redefine them.
- The variant **extends** the domain with the `publication/*`, `instrument/*`,
  `distribution/*` and (imported for downstream tooling) `column/*` attribute
  subtrees — the extra attributes are imported with the questionary
  (`xml/attributes.xml`) and are ready for the downstream EDO components
  (maDMP lightmodel, OEP LinkML map, publishing workflow).
- The `instrument/*` leaves beyond `pidinst` (`name`, `manufacturer`, `model`,
  `serial_number`, `sensor_type`, `location`, `description`) are the
  **enrichment slots**: `socket-instrument` fills them from the PIDINST
  knowledge source (handle.net → SMS/B2INST) once the core has emitted the
  `edo.pid.request.v1` notification and recorded the returned statements on
  `edo.pid.v1`. They are askable questions, so a steward can also fill or
  correct them by hand.

## Structure of this folder

- `schema/` — the metadata schema this variant serves (see `schema/README.md`).
- `xml/attributes.xml → options.xml → sections.xml → catalog.xml` — the
  importable artifacts in hard dependency order (RDMO resolves references while
  importing; keep this order).
- `rdmo_mapping.md` — this file.
