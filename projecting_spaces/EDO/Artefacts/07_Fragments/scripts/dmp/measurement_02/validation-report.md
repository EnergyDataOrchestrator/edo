# maDMP export validation report — project 14 "Active power generation through a photovoltaic installation in February 2023"

*Run:* 2026-12-02T05:16:25.559434+00:00 · *plugin:* deployed `rdmo_madmp.exports.MaDMPExport` · *mapping:* `src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml`

## Summary

- mapping-spec rows: 74
- `NOT-ANSWERED`: 24
- `OK`: 35
- `PATH-MISSING-IN-CATALOG`: 14
- `RESOLVED-EMPTY`: 1
- answered-but-not-exported values: 3
- structural checks: 37/37 passed
- UI export vs. offline render: not compared
## Traceability matrix (mapping spec -> RDMO -> maDMP)

| location | rdmo path | in catalog | answered | resolved | in output | status |
|---|---|---|---|---|---|---|
| `dmp/title` | `(project title)` |  |  | `maDMP for Active power generation through a photovoltaic installation in February 2023` | True | **OK** |
| `dmp/created` | `project.created` |  |  | `2026-11-23T03:36:20.248886+00:00` | True | **OK** |
| `dmp/modified` | `project.updated` |  |  | `2026-12-01T20:37:09.887648+00:00` | True | **OK** |
| `dmp/contact/name` | `project/data_management/name` | True | False | `None` | False | **NOT-ANSWERED** |
| `dmp/contact/mbox` | `project/data_management/mbox` | True | False | `None` | False | **NOT-ANSWERED** |
| `dmp/contact/identifier` | `project/data_management/identifier` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contact/identifier_type` | `project/data_management/identifier_type` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contact/name` | `project/coordination/name` | True | True | `mohamed.koubaa@kit.edu` | True | **OK** |
| `dmp/contact/mbox` | `project/coordination/mbox` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contact/identifier` | `project/coordination/identifier` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contact/identifier_type` | `project/coordination/identifier_type` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contributor[0]/name` | `project/dataset/preservation/responsible_person/name` | True | False | `None` | False | **NOT-ANSWERED** |
| `dmp/contributor[0]/mbox` | `project/dataset/preservation/responsible_person/email` | True | False | `None` | False | **NOT-ANSWERED** |
| `dmp/contributor[0]/identifier` | `project/dataset/preservation/responsible_person/identifier` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contributor[0]/identifier_type` | `project/dataset/preservation/responsible_person/identifier_type` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contributor[1]/name (set: project/dataset/id)` | `project/dataset/metadata/responsible_person/name` | True | False | `None` | False | **NOT-ANSWERED** |
| `dmp/contributor[1]/mbox (set: project/dataset/id)` | `project/dataset/metadata/responsible_person/email` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contributor[1]/identifier (set: project/dataset/id)` | `project/dataset/metadata/responsible_person/identifier` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/contributor[1]/identifier_type (set: project/dataset/id)` | `project/dataset/metadata/responsible_person/identifier_type` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/cost[0] "Personal costs for data creation"` | `project/costs/creation/personnel` | True | True | `2.0` | True | **OK** |
| `dmp/cost[1] "Non personal costs for data creation"` | `project/costs/creation/non_personnel` | True | True | `5000` | True | **OK** |
| `dmp/cost[2] "Personal costs for data usage"` | `project/costs/usage/personnel` | True | True | `0` | True | **OK** |
| `dmp/cost[3] "Non personal costs for data usage"` | `project/costs/usage/non_personnel` | True | True | `1500` | True | **OK** |
| `dmp/cost[4] "Personal costs for data storage"` | `project/costs/storage/personnel` | True | True | `0` | True | **OK** |
| `dmp/cost[5] "Non personal costs for data storage"` | `project/costs/storage/non_personnel` | True | True | `2400` | True | **OK** |
| `dmp/cost[6] "Personal costs for metadata curation"` | `project/costs/metadata/personnel` | True | True | `0.5` | True | **OK** |
| `dmp/cost[7] "Non personal costs for metadata curation"` | `project/costs/metadata/non_personnel` | True | True | `1000` | True | **OK** |
| `dmp/cost[8] "Personal costs for PID curation"` | `project/costs/pid/personnel` | True | True | `0` | True | **OK** |
| `dmp/cost[9] "Non personal costs for PID curation"` | `project/costs/pid/non_personnel` | True | True | `200` | True | **OK** |
| `dmp/cost[10] "Personal costs for data anonymization"` | `project/costs/sensitive_data/anonymization/personnel` | True | True | `0` | True | **OK** |
| `dmp/cost[11] "Non personal costs for data anonymization"` | `project/costs/sensitive_data/anonymization/non_personnel` | True | True | `0` | True | **OK** |
| `dmp/cost[12] "Personal costs for data security"` | `project/costs/sensitive_data/security/personnel` | True | True | `0` | True | **OK** |
| `dmp/cost[13] "Non personal costs for data security"` | `project/costs/sensitive_data/security/non_personnel` | True | True | `0` | True | **OK** |
| `dmp/cost[14] "Personal costs for intellectual property rights"` | `project/costs/ipr/personnel` | True | True | `0.25` | True | **OK** |
| `dmp/cost[15] "Non personal costs for intellectual property rights"` | `project/costs/ipr/non_personnel` | True | True | `0` | True | **OK** |
| `dmp/cost[16] "Personal costs for preservation"` | `project/costs/preservation/personnel` | True | True | `0.5` | True | **OK** |
| `dmp/cost[17] "Non personal costs for preservation"` | `project/costs/preservation/non_personnel` | True | True | `1800` | True | **OK** |
| `dmp/cost[18] "Personal costs for other research output"` | `project/costs/other_research_output/personnel` | True | False | `None` | False | **NOT-ANSWERED** |
| `dmp/cost[19] "Non personal costs for other research output"` | `project/costs/other_research_output/non_personnel` | True | False | `None` | False | **NOT-ANSWERED** |
| `dmp/funding/funder/name` | `project/funder/name` | True | True | `Helmholtz Metadata Collaboration` | True | **OK** |
| `dmp/funding/funder/funder_id/identifier` | `project/funder/id` | True | False | `None` | False | **NOT-ANSWERED** |
| `dmp/dmp_id/identifier` | `(generated)` |  |  | `urn:uuid:5b62b83d-2872-5695-85f2-4b237404dec1` | True | **OK** |
| `dmp/dmp_id/type` | `(fixed)` |  |  | `urn` | True | **OK** |
| `dmp/language` | `project/language` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dmp/project/start` | `project/schedule/project_start` | True | True | `2017-01-01` | True | **OK** |
| `dmp/project/end` | `project/schedule/project_end` | True | True | `2017-07-31` | True | **OK** |
| `dmp/project/title` | `project.title` |  |  | `Active power generation through a photovoltaic installation in February 2023` | True | **OK** |
| `dmp/project/description` | `project.description` |  |  | `Measured active power produced` | True | **OK** |
| `dataset/fields/data_quality_assurance` | `project/dataset/quality_assurance` | True | False | `[]` | False | **NOT-ANSWERED** |
| `dataset/fields/description` | `project/dataset/description` | True | True | `Measured active power produced Published at: https://openenergy-platform.org/dataedit/view/model_draft/iai_active_power_pv_202303 Temporal coverage: 2023-02-01 … 2023-02-28 (resolution 1 h, aggregation mean). License: CC-BY-4.0 (Creative Commons Attribution 4.0 International) — https://creativecommons.org/licenses/by/4.0/legalcode. Columns (3): - id (bigint) — unique identifier like generated for the panda data frame - datetime (timestamp) — Date and time in yyyy-MM-dd hh:mm:ss - active_power (float, unit KW) — Active power generated by the photovoltaic installation` | True | **OK** |
| `dataset/fields/metadata` | `project/dataset/metadata/standards` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/issued` | `project/dataset/data_publication_date` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/keyword` | `project/research_question/keywords` | True | False | `[]` | False | **NOT-ANSWERED** |
| `dataset/fields/language` | `project/dataset/language` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dataset/fields/personal_data` | `project/dataset/sensitive_data/personal_data_yesno/yesno` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/preservation_statement` | `project/dataset/preservation/purpose` | True | False | `` | False | **NOT-ANSWERED** |
| `dataset/fields/security_and_privacy[0] "Access authentication"` | `project/dataset/preservation/access_authentication` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/sensitive_data` | `project/dataset/sensitive_data/personal_data/bdsg_3_9` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/type` | `project/dataset/type` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/title_fallback` | `project/dataset/id` | True | True | `Active power generation through a photovoltaic installation in February 2023` | True | **OK** |
| `dataset/fields/dataset_id/identifier` | `project/dataset/dataset_identifier` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dataset/fields/dataset_id/type` | `project/dataset/dataset_identifier` | False | False | `None` | False | **PATH-MISSING-IN-CATALOG** |
| `dataset/fields/dataset_id/fallback_identifier` | `project/dataset/id` | True | True | `Active power generation through a photovoltaic installation in February 2023` | True | **OK** |
| `dataset/fields/distribution/during/host` | `project/dataset/storage/type` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/distribution/during/access_url` | `project/dataset/storage/uri` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/distribution/during/data_access` | `project/dataset/sharing/yesno` | True | True | `open` | True | **OK** |
| `dataset/fields/distribution/during/format` | `project/dataset/format` | True | True | `['CSV (672 rows x 3 columns; columns: id, datetime, active_power)']` | True | **OK** |
| `dataset/fields/distribution/after/certified_with` | `project/dataset/preservation/certification` | True | False | `` | False | **NOT-ANSWERED** |
| `dataset/fields/distribution/after/pid_system` | `project/dataset/pids/system` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/distribution/after/host` | `project/dataset/preservation/repository` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/distribution/after/host/fallback` | `project/dataset/sharing/repository` | True | True | `OpenEnergy Platform` | True | **OK** |
| `dataset/fields/distribution/after/access_url` | `project/dataset/uri` | True | False | `None` | False | **NOT-ANSWERED** |
| `dataset/fields/distribution/after/license_ref` | `project/dataset/sharing/conditions` | True | True | `None` | False | **RESOLVED-EMPTY** |
| `dataset/fields/distribution/after/license_start_date` | `project/dataset/data_publication_date` | True | False | `None` | False | **NOT-ANSWERED** |

## Answered but not exported (candidate gaps)

| attribute | set_index | text | note |
|---|---|---|---|
| `project/dataset/creation_methods` | 0 | Data published 2023-03-13, provided as an OEMetadata datapackage (OEMetadata-2.0.4). | no mapping spec (not part of the maDMP export) |
| `project/dataset/sharing/conditions` | 0 | CC-BY-4.0 (Creative Commons Attribution 4.0 International) — https://creativecommons.org/licenses/by/4.0/legalcode | MAPPED-BUT-MISSING-IN-OUTPUT \| option not in any option map |
| `project/research_question/title` | 0 | Measured active power produced | no mapping spec (not part of the maDMP export) |

## Structural checks (madmp-lightmodel conformance)

| check | ok | detail |
|---|---|---|
| tree root object has "dmp" | yes |  |
| dmp/title required and non-empty | yes |  |
| dmp/created is ISO-8601 timestamp | yes | 2026-11-23T03:36:20.248886+00:00 |
| dmp/modified is ISO-8601 timestamp | yes | 2026-12-01T20:37:09.887648+00:00 |
| dmp/contact has name (str) | yes |  |
| dmp/contact mbox absent or str | yes |  |
| dmp/cost[0] has title and numeric value | yes |  |
| dmp/cost[1] has title and numeric value | yes |  |
| dmp/cost[2] has title and numeric value | yes |  |
| dmp/cost[3] has title and numeric value | yes |  |
| dmp/cost[4] has title and numeric value | yes |  |
| dmp/cost[5] has title and numeric value | yes |  |
| dmp/cost[6] has title and numeric value | yes |  |
| dmp/cost[7] has title and numeric value | yes |  |
| dmp/cost[8] has title and numeric value | yes |  |
| dmp/cost[9] has title and numeric value | yes |  |
| dmp/cost[10] has title and numeric value | yes |  |
| dmp/cost[11] has title and numeric value | yes |  |
| dmp/cost[12] has title and numeric value | yes |  |
| dmp/cost[13] has title and numeric value | yes |  |
| dmp/cost[14] has title and numeric value | yes |  |
| dmp/cost[15] has title and numeric value | yes |  |
| dmp/cost[16] has title and numeric value | yes |  |
| dmp/cost[17] has title and numeric value | yes |  |
| dmp/funding[0].funder has name (str) | yes |  |
| dmp/funding[0].funding_status in planned|applied|granted|rejected | yes | granted |
| dmp/dataset is a list | yes |  |
| dmp/dataset[0] has title (str) | yes |  |
| dmp/dataset[0].personal_data in ['no', 'unknown', 'yes'] | yes | unknown |
| dmp/dataset[0].sensitive_data in ['no', 'unknown', 'yes'] | yes | unknown |
| dmp/dataset[0].dataset_id has identifier (str) | yes |  |
| dmp/dataset[0].dataset_id.type present | yes | other |
| dmp/dataset[0].distribution is a list | yes |  |
| dmp/dataset[0].distribution[0] has title (str) | yes |  |
| dmp/dataset[0].distribution[0].data_access in open|shared|closed|external | yes | open |
| dmp/dataset[0].distribution[1] has title (str) | yes |  |
| dmp/dataset[0].distribution[1].data_access in open|shared|closed|external | yes | open |

Note: the plugin emits the full RDA maDMP shape (contributor, cost, project, …); `madmp-lightmodel.yaml` is the EDO target subset, so unknown top-level keys are expected and not flagged here.
