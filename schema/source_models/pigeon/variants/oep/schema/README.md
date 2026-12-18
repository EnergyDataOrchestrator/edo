# OEP variant — target schema

This questionary variant is developed for the **Open Energy Platform (OEP)**
dataset description: the answers gathered here are meant to be transformed into
an OEP-suitable, machine-readable dataset description.

## Contents

- **`oep-columns-schema.yaml`** — the per-project **columns manifest**
  schema (UPL-004 Stage 2): OEMetadata `resources[].schema.fields` subset
  (`name`, `type` → `datatype`, `unit`, `description`, `nullable`), written
  by the data-file publisher and transformed into the regimo internal format
  (`Column`).
- **`schema.json`** — the **OEMetadata JSON Schema** (JSON Schema draft
  2020-12), dropped here by the user on 2026-11-30. Its `$id` points to
  `https://raw.githubusercontent.com/OpenEnergyPlatform/oemetadata/production/oemetadata/latest/schema.json`
  (OpenEnergyPlatform / oemetadata, production branch). It defines the full
  OEMetadata record: `@context`, `@id`, `name`, `title`, `description`,
  `topics`, `languages`, `version`, `subject`, `keywords`, `projectContext`,
  `contributors`, `datasetLicenses`, `review`, `resources` (with `spatial`,
  `temporal`, `sources`, `licenses`, `embargoPeriod`, `schema` with
  fields/primaryKey/foreignKeys, `dialect`) and `metaMetadata`.

## Metadata-quality badges (information used for the questionary)

Every property in the schema carries a **`badge`** annotation
(“A badge of either Iron, Bronze, Silver, Gold or Platinum is used to label the
quality of the metadata”); the energy-system extension fields carry a
**`Module`** badge. Counts in this file (as parsed on **2026-12-06**; the
drop of 2026-11-30 said Silver 27 / Gold 22 / Platinum 22 and had no Module
tier — the upstream schema drifted):

| Badge | badged schema nodes | meaning for the questionary |
|---|---|---|
| **Iron** | 14 | minimum data-table structure: dataset `name`, `resources` (name, `schema.fields` name/type/nullable, `primaryKey`, `foreignKeys` incl. reference) |
| **Bronze** | 53 | descriptive metadata: `title`, `description`, `topics`, `contributors`, `datasetLicenses`, `projectContext.publisher`, `resources` path/publicationDate/`embargoPeriod`/`sources`/`resourceLicenses`/`topics` |
| **Silver** | 29 | coverage + packaging: `keywords`, `version`, `referenceDate`, `spatialCoverage`, `resources[].title/description/keywords`, `spatial` (location/extent), `temporal` (incl. `timeseries`), `dialect` |
| **Gold** | 22 | project context + formats: `projectContext` (title/homepage/documentation/sourceCode/publisherLogo/contact/fundingAgency/fundingAgencyLogo/grantNo), `image`, `languages`, `resources[].type/format/encoding`, lat/lon, bounding box, CRS |
| **Platinum** | 25 | ontology/identity: `@context`, `databusId`, `subject[]` (dataset + resource level), spatial/temporal/extent IRIs |
| **Module** | 38 | OEP energy-system extension: `moduleEnergySystems` (supply technologies, storage technologies, supply grid, final energy carrier, demand sectors), `moduleMeasurementData`, `moduleDataTransformationSoftware` |

The **OEP Metadata** section of the questionary
(`../xml/sections.xml`, attributes under `…/domain/project/dataset/oep/…`)
asks **every badged field of every tier** — Iron, Bronze, Silver, Gold,
Platinum and Module; the questionset structure mirrors the JSON arrays
(subject, contributors, licenses, resources, sources, fields, foreign keys,
energy modules, measurement data, transformation software).
`is_optional=False` is used **only where the schema itself requires** a field
(`schema.fields[].{name,type,nullable}`, `primaryKey`, `foreignKeys[].fields`,
`foreignKeys[].reference.{resource,fields}`); all other fields are optional
per the schema (top-level `required` is only `["resources"]`). The
full field-by-field mapping lives in `../rdmo_mapping.md`.

## Honest caveats

- No enums: the schema does **not** constrain `topics`, contributor `roles`,
  license `name` or field `type` with enums (only examples), so the questionary
  asks them as free text. If the OEP later publishes controlled vocabularies,
  these should become RDMO option sets.
- Dates (`publicationDate`, `embargoPeriod.start/end`, `contributors.date`) are
  plain text questions; a date widget can be introduced when the export format
  is fixed (FEAT-008).
- The schema has **no instrument/platform elements** — the Publication Target
  and Instrument Identification sections stay EDO-internal (routing/provenance),
  as documented in `../rdmo_mapping.md`. The instrument family's enrichment
  slots (name, manufacturer, model, serial_number, sensor_type, location,
  description) are fed from the PIDINST knowledge source via the bus, not from
  the OEMetadata schema.
- `$id` says `latest`; pin the exact OEMetadata version when the export mapping
  (FEAT-008) is written.
- **Schema drift:** upstream re-badges fields between releases (this drop
  moved fields between Silver/Gold/Platinum and added the `Module` tier plus
  the top-level `databusId`, `path`, `spatialCoverage`, `referenceDate`,
  `image` fields). The questionary is grounded in the **paths** of this
  `schema.json`; if upstream adds paths, re-run the variant workflow
  (`.agents/skills/rdmo-questionary-variant/SKILL.md`) to extend it.

## Next step

When the OEP LinkML map (FEAT-008) is written, extend this folder with the
mapping so it stays the single anchor for the OEP variant. The questionary
side is complete (all badged fields are asked); remaining work is the
export/transform direction (answers → OEMetadata JSON) and pinning the
OEMetadata version.
