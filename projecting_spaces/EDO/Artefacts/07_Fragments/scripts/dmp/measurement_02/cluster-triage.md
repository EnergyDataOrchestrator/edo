# CF1-009-T01-S02 — Cluster triage of the answered-but-not-exported gap list

*Source:* `validation-report.md` (run 2026-12-02, project 4 "Measurement_02", 49 candidate gaps) · *Clusters:* [[CF1-009-maDMP-remaining-mapping]] scenario (a)–(f) · *Decision tasks:* [[CF1-009-T02]] (a)+(b), [[CF1-009-T03]] (c)+(d), [[CF1-009-T04]] (e)+(f)

Every answered-but-not-exported value is assigned to exactly one cluster. Values that do not literally match the cluster patterns of the reference grouping are annotated with the assignment rationale.

## (a) Dates & phases — 8 values → decided in [[CF1-009-T02]]

| attribute | text | decision (2026-12-05) |
|---|---|---|
| `project/dataset/data_collection_start` | 2027-01-01 | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/data_collection_end` | 2027-03-31 | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/data_cleansing_start` | 2027-06-01 | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/data_cleansing_end` | 2027-06-13 | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/data_analysis_start` | 2027-06-13 | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/data_analysis_end` | 2027-07-31 | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/preservation/data_archiving_date` | 2027-01-22 | EDO-internal — maDMP 1.2 has no archiving slot; EDO target subset lacks `available_until`/`backup_*` (register #20) |
| `project/dataset/sensitive_data/personal_data/deletion` | 2027-01-15 | EDO-internal — no maDMP slot; S&P-entry alternative declined (register #20) |

## (b) Storage & versioning — 6 values → decided in [[CF1-009-T02]]

| attribute | text | decision (2026-12-05) |
|---|---|---|
| `project/dataset/storage/type` | GitLab. | **MAPPED** → `distribution[during]/host.title` — linkml-map `Host` derivation + `verify_host.py` (register #19) |
| `project/dataset/versioning_yesno` | 1 | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/versioning_strategy` | Internal GitLab (KIT) | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/versioning_tool` | KIT GitLab | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/software_documentation` | 1 | EDO-internal — no maDMP slot (register #20) |
| `project/dataset/size/volume` | 2 MBits | EDO-internal — byte-size schema extension declined (register #20) |

## (c) Reuse & usage — 9 values → decided in [[CF1-009-T03]]

| attribute | text | decision (2026-12-05) |
|---|---|---|
| `project/dataset/uri` | https://openenergyplatform.org/database/tables/bnetza_mastr_rli_v2_5_5_biomass_clean | **MAPPED** → `distribution[after]/access_url` — linkml-map `AccessUrl` derivation + `verify_access_url.py` (register #21) |
| `project/dataset/reuse_scenario` | Data are open to be reused under GeoNutzV. No PII are published. | EDO-internal — no maDMP slot (register #23) |
| `project/dataset/reuse_scenario_usage` | Research and analysis on power grid expansion projects in Germany. | EDO-internal — no maDMP slot (register #23) |
| `project/dataset/usage_description` | BBPlG power line project point dataset and metadata schema (variant 2) for trumph testing ecosystem integration. | EDO-internal — merge into `dataset/description` declined (register #23) |
| `project/dataset/usage_support` | No | EDO-internal — no maDMP slot (register #23) |
| `project/dataset/usage_technology` | Python pandas and OEMETADATA specification. | EDO-internal — no maDMP slot (register #23) |
| `project/dataset/interoperability` | CSV and JSON | EDO-internal — overlaps `distribution/format` (from `dataset/format`); dedupe declined, revisit CF2-013 (register #23) |
| `project/dataset/interoperability` | Testing ecosystem | EDO-internal — no maDMP slot (register #23) |
| `project/dataset/interoperability` | Available on Open Testing ecosystem Platform | EDO-internal — no maDMP slot (register #23) |

## (d) Metadata & quality — 8 values → decided in [[CF1-009-T03]]

| attribute | text | decision (2026-12-05) |
|---|---|---|
| `project/dataset/metadata/scope` | DMP | EDO-internal — no maDMP slot (register #23) |
| `project/dataset/metadata/standards` | OEMETADATA Standard | **MAPPED** → `dataset.metadata[*].standard` — linkml-map `MetadataStandard` derivation + `verify_metadata.py`; target schema extended (register #22) |
| `project/dataset/metadata/standards` | Open trumph testing ecosystem Ontology | **MAPPED** → `dataset.metadata[*].standard` (collection row 1; register #22) |
| `project/dataset/metadata/mappings` | 0 | EDO-internal — no maDMP slot (register #23) |
| `project/dataset/metadata/creation_automatic` | Most of. | EDO-internal — no maDMP slot (register #23) |
| `project/dataset/reproducibility` | Fully reproducible via official BNetzA sources[cite: 2] and OEMETADATA specification. | EDO-internal — merge into `data_quality_assurance` declined (register #23) |
| `project/dataset/creation_methods` | Bundesnetzagentur (BNetzA) BBPlG network expansion variant 2 data extraction pipeline. | EDO-internal — merge declined (register #23) |
| `project/research_question/title` | Analysis of BNetzA power line project points (variant 2) under BBPlG. | EDO-internal — project-level context, covered by DMP title/description (register #23) |

## (e) People & funders — 6 values → decided in [[CF1-009-T04]]

| attribute | text | decision (2026-12-06) |
|---|---|---|
| `project/coordination/name` | A. Koubaa | **MAPPED (already exported)** — bespoke contact fallback (`contact.base_attribute: [project/data_management, project/coordination]`, first candidate wins); NOT a real gap — the 49-list flagged it only because the trace matrix has no funding/contact rows (trace fix in [[CF1-009-T05]], register #24) |
| `project/coordination/name` | Institute for Automation and Applied Informatics | EDO-internal — no affiliation slot in maDMP 1.2; person wins the contact slot (register #26) |
| `project/funder/id` | HMC | **MAPPED (already exported)** — `funding.funder.funder_id` (`project/funder/id`, type options default `url`); trace-coverage artifact only (register #24, trace fix in T05) |
| `project/funder/name` | Helmholtz Metadata Collaboration | **MAPPED (already exported)** — `funding.funder.name` (`project/funder/name`); trace-coverage artifact only (register #24, trace fix in T05) |
| `project/funder/rdm_policy` | German Research Foundation (DFG). | EDO-internal — no maDMP 1.2 slot (register #26) |
| `project/preservation/responsible_person/name` | A. Koubaa | EDO-internal — would duplicate the already-exported dataset-level contributor (register #26) |

## (f) Sharing & legal — 12 values → decided in [[CF1-009-T04]]

| attribute | text | decision (2026-12-06) |
|---|---|---|
| `project/dataset/sharing/repository` | - The open energy platform - zenodo - KIT-Open | **MAPPED** → after-distribution `host.title` as **fallback** candidate behind `preservation/repository` — `Host` derivation extended + `verify_repository_host.py` (register #24) |
| `project/dataset/preservation/embargo_period` | No. Data is available without embargo. | EDO-internal — no maDMP slot (register #26) |
| `project/dataset/preservation/certification` | 0 | **KEEP-MAPPED** — spec entry exists (`certified_with_options`) but answer `0` is missing from the option map (MAPPED-BUT-MISSING-IN-OUTPUT); option-map entry `0` → empty added in [[CF1-009-T05]] (register #25) |
| `project/dataset/preservation/yesno` | 1 | preservation flag — assigned here as a sharing/preservation decision; EDO-internal (register #26) |
| `project/dataset/preservation/repository_arrangements` | 0 | EDO-internal — no maDMP slot (register #26) |
| `project/dataset/preservation/selection_criteria` | Publication under GeoNutzV standards. | EDO-internal — no maDMP slot (register #26) |
| `project/legal_aspects/international_yesno` | 0 | EDO-internal — no maDMP slot (register #26) |
| `project/legal_aspects/ipr/yesno` | 0 | EDO-internal — no maDMP slot (register #26) |
| `project/legal_aspects/official_approval/data_access_committee` | 0 | EDO-internal — no maDMP slot (register #26) |
| `project/dataset/pids/yesno` | 1 | EDO-internal — no maDMP slot (register #26) |
| `project/dataset/data_security/access_permissions` | every one | EDO-internal — free-text→CV for `distribution.data_access` declined for now; candidate fallback in CF2-013 (register #26) |
| `project/dataset/sensitive_data/other/yesno` | 0 | assigned here as sensitive-data/legal; EDO-internal (register #26) |

---
*Total: 8 + 6 + 9 + 8 + 6 + 12 = 49 — partition complete (CF1-009-T01 acceptance criterion).*
