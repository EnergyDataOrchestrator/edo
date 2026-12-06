# KIT Publication variant — target schema

This questionary variant is developed for the **KIT publication workflow**; its
target schema is the **RADAR metadata schema** used by the RADAR data
publication service (KIT publications).

## Contents

- **`RadarElements.xsd`** — the RADAR metadata schema, version **9.3**
  (2026-06-11), © FIZ Karlsruhe, Apache License 2.0. It is aligned with the
  **DataCite Metadata Schema 4.7** and defines the record elements for a RADAR
  data publication: `identifier`, `title`, `creator`, `publisher`,
  `publicationYear`, `subjectArea`, `keywords`, `descriptions`, `rights`,
  `fundingReferences`, `geoLocations`, `relatedIdentifiers`, `dataSource(s)`,
  `dataProcessing`, `software`, `version` and more (see the revision-history
  comment at the top of the file).
- **`RadarTypes.xsd`** — the controlled vocabularies for the RADAR record
  elements (fetched 2026-12-06 from
  `https://www.radar-service.eu/schemas/descriptive/radar/v09/RadarTypes.xsd`,
  version 9.3): `subjectArea` (32 values), `rightsType` (22), `resourceType`
  (19, the DataCite resourceTypeGeneral list), `additionalTitleType` (4),
  `descriptionType` (8), `contributorType` (21), `relatedIdentifierType` (24),
  `relationType` (38), `dataSourceDetail` (8), `softwareType` (4),
  `funderIdentifierType` (5), `nameIdentifierScheme` (3: Other, ORCID, ROR),
  `keywordScheme` (2), `identifierType` (3: DOI, Handle, RADAR), `language`
  (185 ISO 639-3 codes), `ISO3166-Country-Name` (249). All of these except
  `keywordScheme` are exposed as `kit_*` option sets in `../xml/options.xml`.

## Honest caveats

- The schema **imports one remote dependency**: `dcterms.xsd` is imported from
  the remote RADAR URL (`dct:` types are only referenced in comments, so this
  does not affect the field set).
- The RADAR schema has **no `instrument` / `platform` elements**. The two
  workflow questions of the KIT variant (`publication/platform`,
  `instrument/pidinst`) capture workflow-routing and provenance (PIDINST
  instrument identifier); how they feed a RADAR record (e.g. via
  `dataSource`/`dataProcessing` or `relatedIdentifier`) is **open work**.
- The XSDs define **global elements only** — no root record element is
  encoded, so the set of *mandatory* fields asked by the RADAR Publication
  Record section is a documented interpretation of the element content models
  (see `../rdmo_mapping.md`).
- **Form-shape deviations** from the XSD nesting (flat software entry,
  two-question bounding box, no separate given/family names, no keyword
  scheme attributes) are documented in `../rdmo_mapping.md`
  (“Deviations from the XSD”).

## Coverage

The RADAR Publication Record section now asks **every record element** of
`RadarElements.xsd` v9.3 (24 top-level elements): identifier (+type), title,
creators, publishers, publicationYear, productionYear, subjectAreas,
resource (+type), rights (+holders), additionalTitles, descriptions, keywords,
contributors, language, alternateIdentifiers, relatedIdentifiers,
geoLocations, dataSources, software, processing, relatedInformations,
fundingReferences and version — with the controlled vocabularies wired as
option sets. The DOI drop-in still fills only the intents documented in
`../doi_mapping.yaml`.
