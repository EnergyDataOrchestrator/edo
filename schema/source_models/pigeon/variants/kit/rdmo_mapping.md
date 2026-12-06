# KIT Publication variant — mapping to the RDMO domain

The **KIT variant** (catalog `https://kit.edu/terms/questions/catalog/pigeon_kit`,
shown in RDMO as **“KIT Publication Catalog”**) asks for what a KIT data
publication needs: the publication-focused **Publication Target** and
**Instrument Identification** sections, plus the **RADAR Publication Record**
section asking the **full RADAR 9.3 metadata record** (derived from
`schema/RadarElements.xsd`, grounded in the controlled vocabularies of
`schema/RadarTypes.xsd`, DataCite 4.7-aligned).
It does *not* include the OEP/maDMP Dataset Description section — use the OEP
or Dublin-Core variant for a full dataset description.

## How the questionary maps onto the RDMO domain

| Question (askable) | RDMO attribute (answer sink) | Widget | Options |
|---|---|---|---|
| On which platform do you plan to publish your data? | `project/dataset/publication/platform` | checkbox | `publication_platforms`: OEP, Zenodo (test), Internal |
| Which instrument do you plan to use to generate your data? | `project/dataset/instrument/pidinst` | textarea | — |

All URIs live under the internal namespace `https://kit.edu/terms/…`.

## RADAR Publication Record (full RADAR 9.3 field set)

All RADAR attributes sit under the parent
`project/dataset/publication/radar/…`; the section has **six pages** (titles
in document order). Mandatory RADAR fields are `is_optional=False` with
“(required)” in the question text; repeatable values are collection questions
(`is_collection=True`); repeatable records are collection questionsets whose
member questions are collection-valued.

### Page “Publication” (`pigeon_kit_radar_publication`)

| Question (askable) | RDMO attribute (answer sink) | Widget | Options | RADAR element |
|---|---|---|---|---|
| What is the identifier of the publication (e.g. the DOI or Handle)? (required) | `…/radar/identifier` | text | — | `identifier` |
| What type is the identifier of the publication? (required) | `…/radar/identifier_type` | dropdown | `identifier_types`: DOI, Handle, RADAR | `identifier/@identifierType` |
| What is the title of the publication? (required) | `…/radar/title` | text | — | `title` |
| Who is the publisher of the publication? (required) | `…/radar/publisher` | text | — | `publishers/publisher` |
| In which year was the publication published (YYYY)? (required) | `…/radar/publication_year` | text | — | `publicationYear` |
| In which year was the resource produced (YYYY, YYYY-YYYY or “unknown”)? | `…/radar/production_year` | text | — | `productionYear` |
| Which version of the resource is being published? | `…/radar/version` | text | — | `version` (new in 9.3) |
| What is the main language of the resource (RADAR uses ISO 639-3 codes)? | `…/radar/language` | dropdown | `kit_languages` (185 ISO 639-3 codes) | `language` |
| *(repeatable set “Creator”)* name (required), name identifier, identifier scheme (`kit_name_identifier_schemes`: Other/ORCID/ROR), affiliation | `…/radar/creator/{name,name_identifier,name_identifier_scheme,affiliation}` | text/select | — | `creators/creator/*` |
| *(repeatable set “Additional Title”)* text (required), type (required, `kit_additional_title_types`) | `…/radar/additional_title/{text,type}` | text/select | — | `additionalTitles/additionalTitle/*` |

### Page “Data Resource” (`pigeon_kit_radar_resource`)

| Question (askable) | RDMO attribute (answer sink) | Widget | Options | RADAR element |
|---|---|---|---|---|
| What is the name of the data resource being published? (required) | `…/radar/resource` | text | — | `resource` |
| What is the type of the data resource (e.g. dataset)? (required) | `…/radar/resource_type` | dropdown | `kit_resource_types` (19, DataCite resourceTypeGeneral list) | `resource/@resourceType` |
| Under which rights (licence) is the data resource published? (required) | `…/radar/controlled_rights` | dropdown | `kit_rights_types` (22) | `rights/controlledRights` |
| Which additional rights statement should be recorded? | `…/radar/additional_rights` | textarea | — | `rights/additionalRights` |
| What is the origin of the data …? (one entry per data source) | `…/radar/data_source` | dropdown (collection) | `kit_data_source_details` (8) | `dataSources/dataSource/@dataSourceDetail` |
| *(repeatable set “Subject Area”)* controlled area (required, `kit_subject_areas`, 32), additional name | `…/radar/subject_area/{controlled,additional}` | select/text | — | `subjectAreas/subjectArea/*` |
| *(repeatable set “Rights Holder”)* name (required), name identifier, scheme | `…/radar/rights_holder/{name,name_identifier,name_identifier_scheme}` | text/select | — | `rightsHolders/rightsHolder/*` |

### Page “People & Contributions” (`pigeon_kit_radar_people`)

*(repeatable set “Contributor”)*: name (required), type (required,
`kit_contributor_types`, 21), name identifier, identifier scheme, affiliation
→ `…/radar/contributor/{name,type,name_identifier,name_identifier_scheme,affiliation}`
= `contributors/contributor/*`.

### Page “Descriptions & Keywords” (`pigeon_kit_radar_descriptions`)

- *(repeatable set “Description”)* text (required, textarea), type (required,
  `kit_description_types`, 8) → `…/radar/description/{text,type}` =
  `descriptions/description/*`.
- *(repeatable)* keyword → `…/radar/keyword` = `keywords/keyword`.

### Page “Related Resources & Geolocation” (`pigeon_kit_radar_related`)

- *(repeatable set “Alternate Identifier”)* value (required), type (required,
  free text per XSD) → `…/radar/alternate_identifier/{value,type}` =
  `alternateIdentifiers/alternateIdentifier/*`.
- *(repeatable set “Related Identifier”)* value (required), type (required,
  `kit_related_identifier_types`, 24), relation (required,
  `kit_relation_types`, 38) → `…/radar/related_identifier/{value,type,relation}`
  = `relatedIdentifiers/relatedIdentifier/*`.
- *(repeatable set “Geolocation”)* country (`kit_geo_countries`, 249 ISO 3166
  names), region, point, bounding-box corners →
  `…/radar/geo_location/{country,region,point,box_south_west,box_north_east}`
  = `geoLocations/geoLocation/*`.

### Page “Software, Processing & Funding” (`pigeon_kit_radar_processing`)

- *(repeatable set “Software”)* name (required), version (required), type
  (required, `kit_software_types`, 4), alternative name/version →
  `…/radar/software/{name,version,type,alternative_name,alternative_version}` =
  `software/softwareType/*`.
- *(repeatable)* data-processing step (textarea) → `…/radar/data_processing` =
  `processing/dataProcessing`.
- *(repeatable set “Related Information”)* value (required), type →
  `…/radar/related_information/{value,type}` = `relatedInformations/relatedInformation/*`.
- *(repeatable set “Funding Reference”)* funder name (required), funder
  identifier, identifier type (`kit_funder_identifier_types`, 5), award
  number/URI/title →
  `…/radar/funding_reference/{funder_name,funder_identifier,funder_identifier_type,award_number,award_uri,award_title}`
  = `fundingReferences/fundingReference/*`.

## Documented interpretation of “mandatory”

The XSD defines **global elements only** — it does *not* encode a root record
element or its composition, so the mandatory set is a **documented
interpretation** derived from the content models of the elements (minOccurs /
notNull in `RadarElements.xsd`): `identifier` (with the **required**
`identifierType`), `title`, `creators → creator ≥1` (`creatorName`),
`publishers → publisher ≥1`, `publicationYear`, `subjectAreas → subjectArea
≥1` (`controlledSubjectAreaName`), `resource` (with the **required**
`resourceType`), `rights → controlledRights`. Within repeatable records the
per-entry mandatory sub-fields (e.g. `contributorName`, `@contributorType`,
`funderName`, `softwareName` + `@softwareVersion`) are also marked required.

## Deviations from the XSD

- **One nesting level less for `software`**: the XSD nests `softwareType`
  (1..n) inside `software` and `softwareName`/`alternativeSoftwareName`
  (1..n each) inside `softwareType`; the form asks one flat repeatable
  software entry with name/version/type/alternatives.
- **`geoLocationBox` is asked as two text questions** (south-west and
  north-east corner, “latitude, longitude”) instead of nested `geoPoint`
  elements.
- **`givenName`/`familyName` are not asked separately** for creators and
  contributors — `creatorName`/`contributorName` carry “Family, Given” (the
  optional given/family splits stay unasked).
- **`keyword` scheme attributes** (`keywordScheme`, `valueURI`,
  `classificationCode`, `ontologyURI`, `ontologyId`) are not asked — keywords
  are plain repeatable text (the RADAR keywordScheme list has only GND/Other).
- **Attribute-style sub-fields of `publisher`** (`nameIdentifierScheme`,
  `nameIdentifier`, `schemeURI`) are not asked.
- **`nameIdentifier` scheme**: RADAR requires the scheme whenever a name
  identifier is present, so the scheme is asked alongside it (optional
  question, controlled list Other/ORCID/ROR).
- **`identifierType`** now offers the full XSD list (DOI, Handle, **RADAR**).

## DOI drop-in coverage

See `doi_mapping.yaml`: `creator`, `keyword`, `publication_year`, `publisher`,
`abstract` (→ first description entry), `funder_name`, `funder_id`,
`dataset_description` (→ title), `dataset_pid` (→ identifier) and `rights`
(→ `additional_rights`) fill automatically. The controlled selects
(`resource_type`, `language`, `subject_area/controlled`, `controlled_rights`)
stay open — the engine emits text payloads that cannot resolve options —
and surface in the feasibility report.

## What this variant does *not* install

- The **Dataset Description** section (the repeatable `distribution/*`
  questionset) is absent — use the OEP or Dublin-Core variant when a full
  dataset description is needed.
- The `xml/attributes.xml` and `xml/options.xml` of the **kit** variant are
  **no longer identical copies** of the OEP/Dublin-Core ones: kit carries the
  `radar/*` attribute subtree, the `identifier_types` option set (DOI,
  Handle, RADAR) and the 14 `kit_*` RADAR vocabulary option sets. See the
  repository README.

## Collection semantics

- The `publication/platform` question is multi-select via checkbox and is an
  EDO-internal routing attribute for the publishing workflow (FEAT-007), not a
  publication metadata field.
- All RADAR record sets are `is_collection=True`; inside them the member
  questions are collection-valued (except the per-entry `type`/scheme
  selects, which are single-valued by design — one type per entry). The flat
  repeatable values (`keyword`, `data_source`, `data_processing`) are
  collection questions.

## Structure of this folder

- `schema/` — the RADAR metadata schema (`RadarElements.xsd` + the controlled
  vocabularies `RadarTypes.xsd`, both RADAR 9.3, DataCite-aligned; see
  `schema/README.md` for provenance and honest caveats).
- `xml/attributes.xml → options.xml → sections.xml → catalog.xml` — the
  importable artifacts in hard dependency order (RDMO resolves references
  while importing; keep this order).
- `rdmo_mapping.md` — this file.
