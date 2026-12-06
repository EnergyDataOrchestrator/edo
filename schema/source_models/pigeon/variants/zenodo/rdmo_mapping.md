# Zenodo Deposit Catalog — mapping to the RDMO domain

The Zenodo variant is grounded in the **Zenodo deposit metadata** documented
at <https://developers.zenodo.org/#representations> (see
[`schema/README.md`](schema/README.md) for provenance and
[`schema/deposit_metadata.md`](schema/deposit_metadata.md) for the curated
extract).  All attributes live under
`https://kit.edu/terms/domain/project/dataset/publication/zenodo/…`, sibling
of the RADAR subtree used by the KIT variant.

The catalog is `https://kit.edu/terms/questions/catalog/pigeon_zenodo`
(“Zenodo Deposit Catalog”) with the shared sections *Publication Target* and
*Instrument Identification* plus the variant-owned section
**Zenodo Deposit Record** (`sections/pigeon_zenodo_deposit_record`).

## Zenodo Deposit Record — pages and questions

| Page | Question | attribute (`…/publication/zenodo/`) | Widget | Zenodo field |
| --- | --- | --- | --- | --- |
| Deposit Type | What is the upload type … (required) | `upload_type` | select | `upload_type` (required) |
| Deposit Type | If this deposit is a publication, what is its publication type? | `publication_type` | select | `publication_type` (if publication) |
| Deposit Type | If this deposit is an image, what is its image type? | `image_type` | select | `image_type` (if image) |
| Description | What is the title … (required) | `title` | text | `title` (required) |
| Description | What is the publication date … (required) | `publication_date` | text | `publication_date` (required) |
| Description | Please describe (abstract of) this deposit. (required) | `description` | textarea | `description` (required) |
| Description | Which free-form keywords describe this deposit? (comma-separated) | `keywords` | text | `keywords[]` |
| Description | Did a publisher already assign a DOI …? | `doi` | text | `doi` |
| Description | What is the version …? | `version` | text | `version` |
| Description | What is the main language …? | `language` | text | `language` |
| Creators (collection `creator`) | What is the name of this creator? (required) | `creator/name` | text | `creators[].name` (required) |
| Creators | What is the affiliation of this creator? | `creator/affiliation` | text | `creators[].affiliation` |
| Creators | What is the ORCID of this creator? | `creator/orcid` | text | `creators[].orcid` |
| Access & License | What is the access right …? (required) | `access_right` | select | `access_right` (required) |
| Access & License | Which license applies …? (required for open/embargoed) | `license` | text | `license` (conditional) |
| Access & License | When will the deposited files be made publicly available? (required for embargoed) | `embargo_date` | text | `embargo_date` (conditional) |
| Access & License | Under which conditions do you grant access …? (required for restricted) | `access_conditions` | textarea | `access_conditions` (conditional) |
| Related Material (collection `related_identifier`) | What is the persistent identifier …? (required) | `related_identifier/identifier` | text | `related_identifiers[].identifier` |
| Related Material | How is this deposit related to the resource? (required) | `related_identifier/relation` | select | `related_identifiers[].relation` |
| Related Material | What is the resource type of the related resource? | `related_identifier/resource_type` | text | `related_identifiers[].resource_type` |
| Related Material (collection `contributor`) | What is the name of this contributor? (required) | `contributor/name` | text | `contributors[].name` |
| Related Material | What is the role of this contributor? | `contributor/type` | select | `contributors[].type` |
| Related Material | What is the affiliation of this contributor? | `contributor/affiliation` | text | `contributors[].affiliation` |
| Communities & Funding (collection `grant`) | What is the grant ID? (required) | `grant/id` | text | `grants[].id` |
| Communities & Funding (collection `community`) | What is the identifier of the Zenodo community? (required) | `community/identifier` | text | `communities[].identifier` |
| Description | Should Zenodo pre-reserve a DOI for this deposit? | `prereserve_doi` | yesno | `prereserve_doi` |
| Journal Publication | What is the title of the journal …? | `journal_title` | text | `journal_title` |
| Journal Publication | What is the volume of the journal? | `journal_volume` | text | `journal_volume` |
| Journal Publication | What is the issue of the journal? | `journal_issue` | text | `journal_issue` |
| Journal Publication | Which pages of the journal …? | `journal_pages` | text | `journal_pages` |
| Conference Publication | What is the title of the conference? | `conference_title` | text | `conference_title` |
| Conference Publication | What is the acronym of the conference? | `conference_acronym` | text | `conference_acronym` |
| Conference Publication | When did the conference take place? | `conference_dates` | text | `conference_dates` |
| Conference Publication | Where did the conference take place? | `conference_place` | text | `conference_place` |
| Conference Publication | What is the URL of the conference? | `conference_url` | text | `conference_url` |
| Conference Publication | Which session within the conference …? | `conference_session` | text | `conference_session` |
| Conference Publication | Which part within the session …? | `conference_session_part` | text | `conference_session_part` |
| Book, Report & Part-of | Who is the publisher of the book/report/chapter? | `imprint_publisher` | text | `imprint_publisher` |
| Book, Report & Part-of | Where was the book/report/chapter published? | `imprint_place` | text | `imprint_place` |
| Book, Report & Part-of | What is the ISBN of the book/report? | `imprint_isbn` | text | `imprint_isbn` |
| Book, Report & Part-of | What is the title of the book this chapter is part of? | `partof_title` | text | `partof_title` |
| Book, Report & Part-of | Which pages of the book …? | `partof_pages` | text | `partof_pages` |
| Thesis | Which university awarded the thesis? | `thesis_university` | text | `thesis_university` |
| Thesis (collection `thesis_supervisor`) | What is the name of this thesis supervisor? (required) | `thesis_supervisor/name` | text | `thesis_supervisors[].name` |
| Thesis | What is the affiliation of this thesis supervisor? | `thesis_supervisor/affiliation` | text | `thesis_supervisors[].affiliation` |
| Thesis | What is the ORCID of this thesis supervisor? | `thesis_supervisor/orcid` | text | `thesis_supervisors[].orcid` |
| Subjects, Dates & Locations (collection `subject`) | What is the term from the taxonomy …? (required) | `subject/term` | text | `subjects[].term` |
| Subjects, Dates & Locations | What is the unique identifier of this subject term? | `subject/identifier` | text | `subjects[].identifier` |
| Subjects, Dates & Locations | Which persistent identifier scheme …? | `subject/scheme` | text | `subjects[].scheme` |
| Subjects, Dates & Locations (collection `date`) | When did this interval start? | `date/start` | text | `dates[].start` |
| Subjects, Dates & Locations | When did this interval end? | `date/end` | text | `dates[].end` |
| Subjects, Dates & Locations | What is the type of this date interval? (required) | `date/type` | select | `dates[].type` |
| Subjects, Dates & Locations | How would you describe this date interval? | `date/description` | text | `dates[].description` |
| Subjects, Dates & Locations (collection `location`) | What is the name of this place? (required) | `location/place` | text | `locations[].place` |
| Subjects, Dates & Locations | What is the latitude of this place? | `location/lat` | text | `locations[].lat` |
| Subjects, Dates & Locations | What is the longitude of this place? | `location/lon` | text | `locations[].lon` |
| Subjects, Dates & Locations | How would you describe this place? | `location/description` | text | `locations[].description` |
| Notes, Method & References | Do you have additional notes for this deposit? | `notes` | textarea | `notes` |
| Notes, Method & References | What methodology was employed …? | `method` | textarea | `method` |
| Notes, Method & References (repeatable) | Please add the references of this deposit. (one per entry) | `references` | text | `references[]` |

Also on the Description page: the `keywords` question is a **repeatable**
collection (one keyword per entry — Zenodo stores `keywords` as a string
array, and the DOI drop-in writes one answer per `collection_index`).

## Controlled vocabularies (optionsets)

| Optionset | Values | Zenodo field |
| --- | --- | --- |
| `zenodo_upload_types` | 10 (publication … other) | `upload_type` |
| `zenodo_publication_types` | 18 (annotationcollection … other) | `publication_type` |
| `zenodo_image_types` | 6 (figure … other) | `image_type` |
| `zenodo_access_rights` | 4 (open, embargoed, restricted, closed) | `access_right` |
| `zenodo_relations` | 32 (isCitedBy … obsoletes) | `related_identifiers[].relation` |
| `zenodo_contributor_types` | 21 (ContactPerson … Other) | `contributors[].type` |
| `zenodo_date_types` | 3 (Collected, Valid, Withdrawn) | `dates[].type` |

## Deviations / notes

* **Conditional requiredness** (license / embargo date / access conditions,
  and conference title/acronym when dates/place/session are given) is stated
  in the question texts; RDMO has no conditional requiredness.
* `creators[].gnd` / `contributors[].gnd` / `thesis_supervisors[].gnd` not
  asked (region-specific).
* `keywords` and `references` are repeatable questions (Zenodo stores them as
  string arrays; the DOI drop-in writes one answer per `collection_index`).
* `publisher` not asked — Zenodo sets the record's publisher itself; the
  deposit metadata has no publisher field.
* Fields deliberately not asked — see `schema/README.md` ("What was used").
* Publication date is a plain text question (project convention; the
  `date` widget semantics were not verified).
* `prereserve_doi` uses the boolean/`yesno` widget pair (likewise not
  verified against this RDMO version).
* **DOI drop-in coverage:** the drop-in fills the intents listed in
  [`doi_mapping.yaml`](doi_mapping.yaml) only — the newly asked fields are
  manual until the engine's plan (see
  `components/socket-rdmo/rdmo-steward/src/rdmo_steward/doi_plan.py`)
  grows corresponding intents.
