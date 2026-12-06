# testing/ — shared test data for the whole edo checkout

**Every** fixture in the project lives here — one canonical copy serves all
test suites (rdmo-steward, edo-infra, madmp-exporter, transformation verify
runs). Packages keep no private `tests/fixtures/` folders anymore; they
reference these files through a small repo-root helper (see
`components/socket-rdmo/rdmo-steward/tests/conftest.py` for the pattern).

## Layout

```
testing/
  README.md                                # this convention
  doi/                                     # DataCite DOI metadata payloads
    datacite-10.5445-ir-1000162908.json    # "Semantico" DOI record (feasibility/drop-in tests)
    doi-infeasible-probe.json              # minimal infeasible record (reference probe)
  ro-crate/                                # RO-Crate / PIDINST reference payloads
    Effective use of PIDINST … .json       # published article (RO-Crate JSON-LD)
    Effective use of PIDINST … .xml        # same, JATS XML
  rdmo/                                    # RDMO questionary & instance data
    attributes.xml                         # trimmed RDMO attributes XML (model convert/TUI tests)
    doi-*.project.xml                      # re-importable RDMO project XML exports
    datapackage-*.project.xml              #   (default --xml-out target of the steward/edo-infra CLIs)
    iai_active_power_pv_202302/            # OEMetadata v2 datapackage fixture (+ CSV)
    project-measurement-02/                # seed of the CF1-008 walkthrough project
    seed_project.py                        # instantiate the seed in a running instance
  madmp/                                   # maDMP → regimo transformation fixtures
    bnetza/                                # BNetzA Vorhabenpunkte (XML/JSON/CSV + lifted maDMP)
    measurement_02/                        # Measurement_02 renders, versions, ground truth
    semantico/                             # Semantico maDMP record
```

## Conventions

* Everything here is **input data** or **re-importable evidence** — throwaway
  artefacts a test produces belong in the producing package's `tests/`
  (git-ignored) or in `infrastructure/fuseki-proto/inputs/` (evidence).
* The RDMO XML exports (`rdmo/doi-*.project.xml`) double as the **default
  output location** of the steward / edo-infra `--xml-out` flags: a CLI
  export lands next to the other fixtures so it can be re-imported into any
  RDMO instance immediately.
* Reference files from tests via the edo-root-relative path — e.g.
  `EDO_ROOT / "testing" / "doi" / "datacite-10.5445-ir-1000162908.json"`
  (see `components/socket-rdmo/rdmo-steward/tests/conftest.py` for the
  `EDO_ROOT` helper and `infrastructure/edo_infra/src/edo_infra/paths.py`
  for the infrastructure-side defaults).
* RDMO seeds are **instantiable**: `seed_project.py` imports the project XML
  into a running instance when a project with the seed title is not present,
  so no test depends on a hard-coded project id (locate by title instead).

## Seed entry points

All of them run the same idempotent logic (`seed_project.py`): locate by
**title**, import only when absent.

| Entry point | Invocation |
| --- | --- |
| runner script (instance env) | `infrastructure/Servers/rdmo-app/env/bin/python testing/rdmo/seed_project.py` |
| steward CLI | `rdmo-steward seed-project [--xml --title --owner]` |
| steward TUI | press `s` in `rdmo-steward tui` |
| madmp-exporter live tests | auto-instantiate via `seed_project.ensure_project` when the seed is absent |
