# rel-status

Collect the GitHub release status of a repository **and all its (nested)
submodules** into `REL_STATUS.md` — CLI + Textual TUI (card **TOOL-001**).

```
components/utils/
├── pyproject.toml
├── src/rel_status/
│   ├── collector.py   # GitHub REST + .gitmodules traversal + Markdown rendering
│   ├── cli.py         # rel-status collect <repo> [-o OUT] [--non-recursive] [--include-drafts] [--exclude SLUG_OR_PATH] [--token]
│   ├── app.py         # rel-status-tui — status table, release detail pane, write action
│   └── __main__.py    # python -m rel_status → TUI
└── tests/             # offline unit tests + opt-in live test (EDO_LIVE_GITHUB=1)
```

## Install & run

```sh
cd components/utils
uv sync --extra test          # or: pip install -e ".[test]"
rel-status collect EnergyDataOrchestrator/edo-fresh   # → ./REL_STATUS.md
rel-status collect org/edo --exclude StageHMC          # skip a submodule (repeatable)
rel-status-tui                # or: python -m rel_status
```

Token precedence: `--token` > `GITHUB_TOKEN` > `GH_TOKEN` (unauthenticated
works for public repos, 60 req/h core limit).

## TUI keys

| Key | Action |
|---|---|
| `r` | collect for the repo in the input row |
| `w` | write `REL_STATUS.md` from the last collection |
| `q` | quit |

## Tests

```sh
pytest tests                  # offline only (network mocked)
EDO_LIVE_GITHUB=1 pytest -m live tests   # opt-in live check
```
