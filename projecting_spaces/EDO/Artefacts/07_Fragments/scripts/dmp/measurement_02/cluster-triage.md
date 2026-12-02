# CF1-009-T01-S02 — Cluster triage of the answered-but-not-exported gap list

*Source:* `validation-report.md` (run 2026-12-02, project 4 "Measurement_02", 49 candidate gaps) · *Clusters:* [[CF1-009]] scenario (a)–(f) · *Decision tasks:* [[CF1-009-T02]] (a)+(b), [[CF1-009-T03]] (c)+(d), [[CF1-009-T04]] (e)+(f)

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

| attribute | text |
|---|---|
| `project/dataset/uri` | https://openenergyplatform.org/database/tables/bnetza_mastr_rli_v2_5_5_biomass_clean |
| `project/dataset/reuse_scenario` | Data are open to be reused under GeoNutzV. No PII are published. |
| `project/dataset/reuse_scenario_usage` | Research and analysis on power grid expansion projects in Germany. |
| `project/dataset/usage_description` | BBPlG power line project point dataset and metadata schema (variant 2) for trumph testing ecosystem integration. |
| `project/dataset/usage_support` | No |
| `project/dataset/usage_technology` | Python pandas and OEMETADATA specification. |
| `project/dataset/interoperability` | CSV and JSON |
| `project/dataset/interoperability` | Testing ecosystem |
| `project/dataset/interoperability` | Available on Open Testing ecosystem Platform |

## (d) Metadata & quality — 8 values → decided in [[CF1-009-T03]]

| attribute | text | note |
|---|---|---|
| `project/dataset/metadata/scope` | DMP | |
| `project/dataset/metadata/standards` | OEMETADATA Standard | |
| `project/dataset/metadata/standards` | Open trumph testing ecosystem Ontology | |
| `project/dataset/metadata/mappings` | 0 | |
| `project/dataset/metadata/creation_automatic` | Most of. | |
| `project/dataset/reproducibility` | Fully reproducible via official BNetzA sources[cite: 2] and OEMETADATA specification. | |
| `project/dataset/creation_methods` | Bundesnetzagentur (BNetzA) BBPlG network expansion variant 2 data extraction pipeline. | |
| `project/research_question/title` | Analysis of BNetzA power line project points (variant 2) under BBPlG. | no literal cluster match — assigned to (d) as context/quality metadata; decision may also be "EDO-internal" |

## (e) People & funders — 6 values → decided in [[CF1-009-T04]]

| attribute | text |
|---|---|
| `project/coordination/name` | A. Koubaa |
| `project/coordination/name` | Institute for Automation and Applied Informatics |
| `project/funder/id` | HMC |
| `project/funder/name` | Helmholtz Metadata Collaboration |
| `project/funder/rdm_policy` | German Research Foundation (DFG). |
| `project/preservation/responsible_person/name` | A. Koubaa |

## (f) Sharing & legal — 12 values → decided in [[CF1-009-T04]]

| attribute | text | note |
|---|---|---|
| `project/dataset/sharing/repository` | - The open energy platform - zenodo - KIT-Open | |
| `project/dataset/preservation/embargo_period` | No. Data is available without embargo. | |
| `project/dataset/preservation/certification` | 0 | **MAPPED-BUT-MISSING-IN-OUTPUT** (report run 2026-12-02) — the only gap that is mapped but lost; option-map entry needed |
| `project/dataset/preservation/yesno` | 1 | preservation flag — assigned here as a sharing/preservation decision |
| `project/dataset/preservation/repository_arrangements` | 0 | |
| `project/dataset/preservation/selection_criteria` | Publication under GeoNutzV standards. | |
| `project/legal_aspects/international_yesno` | 0 | |
| `project/legal_aspects/ipr/yesno` | 0 | |
| `project/legal_aspects/official_approval/data_access_committee` | 0 | |
| `project/dataset/pids/yesno` | 1 | |
| `project/dataset/data_security/access_permissions` | every one | assigned here as access/security (sharing) |
| `project/dataset/sensitive_data/other/yesno` | 0 | assigned here as sensitive-data/legal |

---
*Total: 8 + 6 + 9 + 8 + 6 + 12 = 49 — partition complete (CF1-009-T01 acceptance criterion).*
