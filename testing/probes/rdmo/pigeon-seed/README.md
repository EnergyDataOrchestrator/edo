# pigeon-seed — the canonical pigeon seed project

**One pigeon-catalog RDMO project** merging the knowledge of the existing
RDMO examples (which are *not* pigeon-projects on their own), so the
pigeon → RDMO → maDMP → regimo pipeline has a canonical seed exercising
multiple attribute families and multiple datasets.

## What is merged (and where it comes from)

| Dataset set | Knowledge | Source examples |
|---|---|---|
| 0 | the Semantico publication `10.5445/IR/1000162908` — pigeon-catalog + kit (radar), oep and dublin-core variant families of the same DOI | `testing/rdmo/doi-10.5445-ir-1000162908.{pigeon-catalog,kit,oep,dublin-core}.project.xml` |
| 1 | Zenodo publication `10.5281/zenodo.10671031` ("Automatic Metadata Registration using regimo") | `testing/rdmo/doi-10.5281-zenodo.10671031.kit.project.xml` |
| 2 | Zenodo publication `10.5281/zenodo.20053864` | `testing/rdmo/doi-10.5281-zenodo.20053864.kit.project.xml` |
| 3 | the PV measurement dataset (February 2023) | `testing/rdmo/project-measurement-02/Measurement_02.project.xml` |

Project-level values (coordination, funder, research question, costs,
schedule, …) come from the pigeon-catalog base; `Measurement_02` adds only
attributes the base does not carry — **nothing is fabricated, nothing
overwrites the base** (merge precedence: pigeon-catalog > kit > oep >
dublin-core).

## Provenance

Every value carries its source file in `<external_id>`
(`source:<filename>;…`). The merge is deterministic and idempotent —
**regenerate, never hand-edit**:

```
python3 testing/rdmo/pigeon-seed/merge_examples.py
```

## Instantiating the seed in a running RDMO

```
infrastructure/Servers/rdmo-app/env/bin/python testing/rdmo/seed_project.py \
    --xml testing/rdmo/pigeon-seed/pigeon-seed.project.xml \
    --title "Pigeon seed — merged examples (Semantico, Zenodo x2, PV Measurement 02)"
```

(`seed_project.py` locates the project by title, so it is idempotent.)

## Answers export

The steward's ground-truth answers flow for this seed: once instantiated,
export the answers (steward `--xml-out` / RDMO project export) next to this
folder and use them as the Phase-1 input of the pigeon-to-regimo usability
plan (`projecting_spaces/EDO/Artefacts/03_Methods/Pigeon-to-regimo-usability-plan.md`).
