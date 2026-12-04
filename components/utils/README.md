# rel-status

Collect the GitHub release status of a repository **and all its (nested)
submodules** into `REL_STATUS.md` — CLI + Textual TUI (card **TOOL-001**).

```
components/utils/
├── pyproject.toml
├── src/rel_status/
│   ├── collector.py   # GitHub REST + .gitmodules traversal + Markdown rendering
│   ├── cli.py         # rel-status collect <repo> [-o OUT] [--non-recursive] [--include-drafts] [--exclude SLUG_OR_PATH] [--token]
│   ├── app.py         # rel-status tui — status table, release detail pane, write action
│   └── __main__.py    # python -m rel_status → TUI
└── tests/             # offline unit tests + opt-in live test (EDO_LIVE_GITHUB=1)
```

## Install & run

```sh
cd components/utils
uv sync --extra test          # or: pip install -e ".[test]"
rel-status collect                                     # → ./REL_STATUS.md (default repo: EnergyDataOrchestrator/edo)
rel-status collect --target v0.4.0 --exclude StageHMC  # target override + skip a submodule (repeatable)
rel-status release --target v0.4.0 --dry-run           # preview the gh command + notes (no release created)
rel-status release --target v0.4.0 --exclude vue-frontend  # create the parent release via gh (refuses unless harmonised)
rel-status tui                # or: rel-status-tui (deprecated alias) / python -m rel_status
```

Token precedence: `--token` > `GITHUB_TOKEN` > `GH_TOKEN` (unauthenticated
works for public repos, 60 req/h core limit).

## Harmonisation (TOOL-004)

The train pattern is *tag the submodules, release only the parent*. `rel-status`
therefore reports, per repo: latest tag, subrepo HEAD revision, and the pointer
the parent records for the submodule (contents API). `rel-status release`
creates the parent release **only when the train is harmonised**: every repo's
latest tag equals the target (default: the root's latest tag, override with
`--target`) and every recorded pointer equals the subrepo HEAD. Repos outside
the train are skipped with `--exclude`. Unknown pointer/HEAD data blocks the
release — never a false "ready".

In the TUI: `h` shows the harmonisation table + verdict, `g` previews the
release (dry-run) and asks for confirmation before running `gh release create`.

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
