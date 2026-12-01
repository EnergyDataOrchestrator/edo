# testing/ — shared test data

Test fixtures needed by more than one repository/submodule live here, so a
single canonical copy serves every test suite (package-local `tests/data/`
folders are reserved for fixtures only that package needs).

## Layout

```
testing/
  README.md                                # this convention
  rdmo/
    project-measurement-02/                # seed of the CF1-008 walkthrough project
      Measurement_02.project.xml           # RDMO project XML export (re-importable)
      ground-truth-answers.json            # dumped answers (mock/live expectations)
      Measurement_02-fresh-ui.json         # UI-downloaded export (UI-identity check)
    seed_project.py                        # instantiate the seed in a running instance
```

## Conventions

* Everything here is **input data**, never generated output — artefacts a test
  produces belong in the producing package's `tests/` (git-ignored) or in
  `infrastructure/fuseki-proto/inputs/` (evidence).
* Reference files from tests via the repo-root-relative path (see
  `components/socket-rdmo/madmp-exporter/tests/conftest.py` for the pattern).
* RDMO seeds are **instantiable**: `seed_project.py` imports the project XML
  into a running instance when a project with the seed title is not present,
  so no test depends on a hard-coded project id (locate by title instead).

## Seed entry points

All of them run the same idempotent logic (`seed_project.py`): locate by
**title**, import only when absent.

| Entry point | Invocation |
| --- | --- |
| runner script (instance env) | `infrastructure/Servers/rdmo-app/env/bin/python testing/rdmo/seed_project.py` |
| questionary CLI | `rdmo-questionary-tui seed-project [--xml --title --owner]` |
| questionary TUI | press `s` in `rdmo-questionary-tui tui` |
| madmp-exporter live tests | auto-instantiate via `seed_project.ensure_project` when the seed is absent |
