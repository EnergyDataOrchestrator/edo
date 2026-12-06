# Zenodo Deposit Metadata — grounding of the Zenodo variant

## Provenance

* **Source:** Zenodo REST API documentation — *Deposit metadata* table,
  <https://developers.zenodo.org/#representations> (section “Deposit
  metadata”).
* **Fetched:** 2026-11-30 (rendered page fetched as Markdown; the curated
  extract below is stored in [`deposit_metadata.md`](deposit_metadata.md)).
* **Schema nature:** Zenodo does not publish a downloadable JSON Schema for
  deposit metadata on the developers page; the *Deposit metadata* table **is**
  the normative field definition.  The page mentions a “legacy deposit JSON
  Schema” only for `.zenodo.json` validation, without a stable download URL,
  so we ground the questionary on the documented field table instead.
* **Version note:** the table documents the classic Zenodo (Invenio v2 style)
  deposit API.  Zenodo has been migrating to InvenioRDM; field names may
  change there.  When that happens, revisit `rdmo_mapping.md`.

## What was used

| Used from the source | Where it lands in the questionary |
| --- | --- |
| Required fields: `upload_type`, `publication_date`, `title`, `creators[]`, `description`, `access_right` | questions with `is_optional=false` |
| Conditionally required: `publication_type` (if publication), `image_type` (if image), `license` (if open/embargoed), `embargo_date` (if embargoed), `access_conditions` (if restricted) | optional questions whose *help text* states the condition (RDMO cannot express conditional requiredness) |
| Controlled vocabularies: `upload_type` (10), `publication_type` (18), `image_type` (6), `access_right` (4), `related_identifiers[].relation` (32), `contributors[].type` (21, DataCite contributor types), `dates[].type` (3: Collected, Valid, Withdrawn) | RDMO optionsets `zenodo_*` in `xml/options.xml` |
| Optional fields: `doi`, `keywords`, `version`, `language`, `prereserve_doi` | optional questions on the Description page |
| Collections: `creators`, `related_identifiers`, `contributors`, `grants`, `communities`, `subjects`, `dates`, `locations`, `thesis_supervisors`, `references` (string array) | repeatable (collection) questionsets / repeatable questions |
| Published-article fields: `journal_title/volume/issue/pages`, `conference_*` (7), `imprint_publisher/isbn/place`, `partof_title/pages`, `thesis_university`, `notes`, `method` | dedicated optional pages (Journal / Conference / Book, Report & Part-of / Thesis / Notes, Method & References) |

Fields **not** asked (documented future work): `publisher` (Zenodo sets it
itself) and the `gnd` sub-fields (region-specific).

## Honest caveats

* **No formal schema file:** unlike the OEP variant (`schema.json`) and the
  KIT variant (`RadarElements.xsd`), there is no machine-readable schema in
  this folder — only the curated extract of the documented field table.
* **Conditional requiredness** (license/embargo_date/access_conditions, and
  conference title/acronym when dates/place/session are given) is carried in
  the question help texts, not enforced.
* `keywords` and `references` are *arrays of strings* in Zenodo; the
  questionary models them as **repeatable** questions — one value per entry,
  which is also what the DOI drop-in writes (one answer per
  `collection_index`).
* Dates are plain `text` questions (documented convention of this project;
  the `date` widget semantics were not verified against this RDMO version).
  `prereserve_doi` uses the boolean/`yesno` widget pair — likewise not
  verified against this RDMO version.
* The `dates[].type` controlled vocabulary follows the documented field table
  exactly (Collected, Valid, Withdrawn); Zenodo's live form offers more types.
* License IDs are free text (SPDX id); Zenodo validates them against
  `/api/licenses` at deposit time, which RDMO cannot pre-validate.
* **DOI drop-in coverage:** the drop-in engine plans a fixed set of intents
  (`rdmo_steward.doi_plan.build_value_plan`, see
  `../../README.md`); the newly added fields (journal, conference, thesis,
  subjects, dates, locations, notes, method, references, …) are asked but
  **not yet filled automatically** by a DOI drop — see the scope note in
  [`../doi_mapping.yaml`](../doi_mapping.yaml).
