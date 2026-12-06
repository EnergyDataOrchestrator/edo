# Zenodo deposit metadata — curated extract of the field table

Source: <https://developers.zenodo.org/#representations> (“Deposit metadata”),
fetched 2026-11-30.  Only the fields relevant to this questionary are
reproduced here; see the source page for the full table.

## Required fields (every deposit)

| Field | Type | Notes |
| --- | --- | --- |
| `upload_type` | string | Controlled: `publication`, `poster`, `presentation`, `dataset`, `image`, `video`, `software`, `lesson`, `physicalobject`, `other` |
| `publication_date` | string | ISO 8601 `YYYY-MM-DD` |
| `title` | string | |
| `creators` | array of objects | ≥ 1; `name` (format *Family name, Given names*, required), `affiliation`, `orcid`, `gnd` optional |
| `description` | string | allows a restricted HTML tag set |
| `access_right` | string | Controlled: `open` (default), `embargoed`, `restricted`, `closed` |

## Conditionally required

| Field | Required when |
| --- | --- |
| `publication_type` | `upload_type = publication`.  Controlled (18): `annotationcollection`, `book`, `section`, `conferencepaper`, `datamanagementplan`, `article`, `patent`, `preprint`, `deliverable`, `milestone`, `proposal`, `report`, `softwaredocumentation`, `taxonomictreatment`, `technicalnote`, `thesis`, `workingpaper`, `other` |
| `image_type` | `upload_type = image`.  Controlled (6): `figure`, `plot`, `drawing`, `diagram`, `photo`, `other` |
| `license` | `access_right = open` or `embargoed`.  SPDX-like id from `/api/licenses`; defaults `cc-zero` (datasets) / `cc-by` (else) |
| `embargo_date` | `access_right = embargoed`.  Date |
| `access_conditions` | `access_right = restricted`.  HTML string |

## Optional fields asked by the questionary

| Field | Type | Notes |
| --- | --- | --- |
| `doi` | string | already-assigned DOI; empty → Zenodo registers one |
| `prereserve_doi` | object/bool | reserve a DOI before publishing (API request flag) |
| `keywords` | array of strings | free form |
| `version` | string | semver suggested |
| `language` | string | ISO 639-2/3 |
| `related_identifiers` | array of objects | `identifier` + `relation` required per entry; `resource_type` optional.  `relation` controlled (32): `isCitedBy`, `cites`, `isSupplementTo`, `isSupplementedBy`, `isContinuedBy`, `continues`, `isDescribedBy`, `describes`, `hasMetadata`, `isMetadataFor`, `isNewVersionOf`, `isPreviousVersionOf`, `isPartOf`, `hasPart`, `isReferencedBy`, `references`, `isDocumentedBy`, `documents`, `isCompiledBy`, `compiles`, `isVariantFormOf`, `isOriginalFormof`, `isIdenticalTo`, `isAlternateIdentifier`, `isReviewedBy`, `reviews`, `isDerivedFrom`, `isSourceOf`, `requires`, `isRequiredBy`, `isObsoletedBy`, `obsoletes` |
| `contributors` | array of objects | `name` + `type` required per entry; `type` controlled (21, DataCite): `ContactPerson`, `DataCollector`, `DataCurator`, `DataManager`, `Distributor`, `Editor`, `HostingInstitution`, `Producer`, `ProjectLeader`, `ProjectManager`, `ProjectMember`, `RegistrationAgency`, `RegistrationAuthority`, `RelatedPerson`, `Researcher`, `ResearchGroup`, `RightsHolder`, `Supervisor`, `Sponsor`, `WorkPackageLeader`, `Other`; `affiliation`/`orcid`/`gnd` optional |
| `grants` | array of objects | `id` required per entry; funder-DOI-prefixed form recommended (e.g. `10.13039/501100000780::283595`) |
| `communities` | array of objects | `identifier` required per entry |
| `journal_title` / `journal_volume` / `journal_issue` / `journal_pages` | string | published-article bibliographic details |
| `conference_title` / `conference_acronym` / `conference_dates` / `conference_place` / `conference_url` / `conference_session` / `conference_session_part` | string | 7 fields; title or acronym required when dates/place/session are given |
| `imprint_publisher` / `imprint_isbn` / `imprint_place` | string | book/report imprint |
| `partof_title` / `partof_pages` | string | book a chapter is part of |
| `thesis_supervisors` | array of objects | same format as `creators` (name/affiliation/orcid/gnd) |
| `thesis_university` | string | awarding university |
| `subjects` | array of objects | `term` required, `identifier`/`scheme` optional; taxonomy terms (free text → `keywords`) |
| `locations` | array of objects | `place` required; `lat`/`lon`/`description` optional |
| `dates` | array of objects | `start`/`end` (at least one), `type` controlled (3): `Collected`, `Valid`, `Withdrawn`; `description` optional |
| `notes` | string (HTML) | additional notes |
| `method` | string (HTML) | methodology employed for the study/research |
| `references` | array of strings | free-form reference strings |

## Fields not asked (future work)

`publisher` (Zenodo sets it itself — no deposit-metadata field),
`creators[].gnd` / `contributors[].gnd` / `thesis_supervisors[].gnd`
(region-specific, deliberately omitted).
