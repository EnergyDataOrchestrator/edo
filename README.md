# edo
An Ontology-Aware Energy Data Orchestrator. A microservice-based framework for intelligent energy system integration
via Kafka. Developed at Karlsruhe Institute of Technology (KIT).

`edo` is the **umbrella repository** of the ecosystem. It does not contain all component code itself; components are
pinned as a **Git submodule** at a specific commit (ontology, core, socket-rdmo, infrastructure, vue-frontend) or
tracked directly in this repository (e.g. the `socket-ux`, `socket-founder`, `socket-instrument`,
`socket-publication`, `socket-publisher` sockets, `components/utils`, `qt-frontend`). Submodules keep ontology
definitions, infrastructure (Kafka) and functional microservices decoupled, with independent histories and release
cycles, while still being easy to orchestrate together.

## Project Structure

```orga
edo/                                    ← umbrella repo  (git@github.com:EnergyDataOrchestrator/edo.git)
├── core/                               ← submodule: regimo-core
├── schema/                             ← tracked in edo (model taxonomy: source → pivot → target)
│   ├── source_models/                  ←   source models (pigeon, sms, …)
│   ├── rdmo_model/                     ←   pivot model (RDMO attribute tree)
│   ├── target_models/                  ←   target models (madmp, regimo)
│   ├── transformations/                ←   linkml-map transformations
│   ├── crating/                        ←   RO-Crate profiles/templates
│   └── ontology/                       ← submodule: regimo-ontology (socket ontologies + metadata)
├── components/
│   ├── socket-rdmo/                    ← submodule: socket-rdmo
│   ├── socket-ux/                      ← tracked in edo (API socket for the vue-frontend)
│   ├── socket-founder/                 ← tracked in edo (ROR funder enrichment socket)
│   ├── socket-instrument/              ← tracked in edo (PIDINST instrument enrichment socket)
│   ├── socket-publication/             ← tracked in edo (DOI/DataCite enrichment socket)
│   ├── socket-publisher/               ← tracked in edo (ORCID/ROR enrichment socket)
│   └── utils/                          ← tracked in edo (helper scripts)
├── infrastructure/                     ← submodule: regimo-infrastructure (Kafka config, fuseki-proto graph DB, Servers/rdmo-app dev instance)
├── frontend/
│   ├── vue-frontend/                   ← submodule: vue-frontend
│   └── qt-frontend/                    ← tracked in edo (Qt desktop client)
├── testing/                            ← tracked in edo (canonical fixtures: rdmo, madmp, pidinst, doi, sms, ro-crate)
├── projecting_spaces/                  ← tracked in edo (research docs: cards CF1–CF4, fragments, artefacts)
├── docker-compose.yml                  ← full runtime stack: Kafka + Zookeeper (bus layer),
│                                         Schema Registry, socket-ux, socket-instrument, NovaCrate,
│                                         bus-view, regimo-core trigger/recorder (semantic layer)
├── pyproject.toml / uv.lock            ← shared Python tooling (linkml, linkml-map, regimo-core, fuseki-proto-tool, …)
├── LICENSE
└── .gitmodules                         ← submodule paths and URLs
```

> `fuseki-proto` moved from `projecting_spaces/…/scripts/` into `regimo-infrastructure`
> (2026-11-22); the research cards in `projecting_spaces/` still reference the old path
> in their dated activity logs — that is intentional history, not a stale link.

| Path | Repository | Category | Purpose |
| :--- | :--- | :--- | :--- |
| `core/` | `EnergyDataOrchestrator/regimo-core` | **Core** | Base abstractions and internal libraries: Kafka producer/consumer patterns, socket base classes, the 6-header message contract, telemetry, and the RDMO→Fuseki sync engine. |
| `schema/` | *this repo* (submodule `schema/ontology/` → `EnergyDataOrchestrator/regimo-ontology`) | **Schema** | Model taxonomy `source → pivot → target`: `source_models/`, `rdmo_model/`, `target_models/` (maDMP, regimo), `transformations/`, `crating/`; see `schema/README.md`. The `schema/ontology/` submodule holds the socket ontologies and the historical ontology metadata. |
| `components/socket-rdmo/` | `EnergyDataOrchestrator/socket-rdmo` | **Logic** | Bridge socket between the energy bus and RDMO: maDMP export plugin, semantic mapping of energy data to RDM metadata. |
| `components/socket-<unit>/` | *this repo* | **Logic** | Further microservices ("sockets") tracked directly in `edo` (`socket-ux`, `socket-founder`, `socket-instrument`, `socket-publication`, `socket-publisher`) handling specific energy data tasks. |
| `infrastructure/` | `EnergyDataOrchestrator/regimo-infrastructure` | **Ops** | Kafka configuration, Zookeeper setups, the Fuseki graph-database stack (`fuseki-proto/`), and the local RDMO dev instance (`Servers/rdmo-app`). |
| `frontend/vue-frontend/` | `EnergyDataOrchestrator/vue-frontend` | **UI** | Web frontend. |
| `components/socket-ux/`, `frontend/qt-frontend/`, `components/utils/`, `testing/`, `schema/` (outside `ontology/`), `projecting_spaces/`, `docker-compose.yml` | *this repo* | — | Code, fixtures and configuration that belongs to `edo` itself. |

> **Rule of thumb:** code inside a submodule directory belongs to *that component's repository* and is committed
> there. `edo` only records *which commit* of each component is used.

### Architecture
- **Core & Semantic Definitions.** Since the components are "ontology aware", the semantic models in `schema/`
  (`source_models/` → `rdmo_model/` → `target_models/`) are the single source of truth; generated class libraries
  (LinkML models, Pydantic models, Java POJOs) are consumed by the sockets. `regimo-core` provides the shared bus
  logic and socket interfaces.
- **Sockets.** Microservices are named `socket-<functional-unit>` and either live in their own repository (currently
  `socket-rdmo`, pinned as a submodule) or are tracked directly in `edo` (e.g. `socket-ux`, `socket-founder`,
  `socket-instrument`, `socket-publication`, `socket-publisher`). Planned: a `socket-template` repository with the
  Kafka connection logic and ontology parsing as boilerplate for new components.
- **Kafka Bus Integration.** Planned: a shared "Regimo-Bus-Adapter" library (hosted via GitHub Packages) as a
  dependency of every socket to handle standardised ontology-metadata headers and schema-based (de)serialisation.
- **Infrastructure & Orchestration.** Docker Compose defines how the Kafka bus and the sockets are wired together;
  planned: Kubernetes/Helm and centralised documentation (MkDocs/Sphinx on GitHub Pages).

## Getting Started

```bash
# Clone edo together with all submodules
git clone --recurse-submodules git@github.com:EnergyDataOrchestrator/edo.git
cd edo

# Already cloned without --recurse-submodules? Populate the submodules:
git submodule update --init --recursive

# Python tooling (creates .venv from pyproject.toml / uv.lock)
uv sync

# Start the full stack: bus (Kafka + Zookeeper) + semantic layer
# (Schema Registry :8081, socket-ux :8090, NovaCrate :3000, bus-view :8095,
# regimo-core-trigger/recorder, socket-instrument)
docker compose up -d

# Start the graph database (Fuseki Full, web UI at http://localhost:3031/)
uv run fuseki-proto start
# … or manually: cd infrastructure/fuseki-proto && docker compose build && docker compose up -d
uv run fuseki-proto status       # verify; datasets /projects (persisted) + /shapes

# Start the RDMO dev instance (details: infrastructure/README.md)
cd infrastructure/Servers/rdmo-app && source env/bin/activate && python manage.py runserver
# → http://127.0.0.1:8000/  (admin / admin — local dev only)
# Note: the vue-frontend dev proxy targets :8484 — for the vue dev server run
# `python manage.py runserver 127.0.0.1:8484` (or adjust vite.config.ts)

# One-time (idempotent): install the maDMP export plugin into RDMO
# (package + registration + GET /api/v1/madmp/projects/{pk}/ API route)
uv run edo-infra install-exporter
```

Running the semantic layer components **from source** instead of the compose
stack (useful while developing them):

```bash
# socket-ux API (http://localhost:8090)
cd components/socket-ux
uv venv .venv && uv pip install --python .venv/bin/python -e ".[test]"
.venv/bin/uvicorn socket_ux.api:app --port 8090 --reload

# vue-frontend dev server (http://localhost:5173; proxies /ux → :8090,
# /bus → :8090, /api → :8484 RDMO, /schema-registry → :8081)
cd frontend/vue-frontend
pnpm install && pnpm dev
```

After cloning, every submodule is checked out in **detached HEAD** at the commit pinned by `edo`. That is fine for
reading and running the code; before you *change* anything in a submodule, switch to a branch (see below).

## Workflow: Changing Something in a Submodule

A change to a component always needs **two commits in two repositories**:

1. a commit in the **component repository** (the actual change), and
2. a commit in **`edo`** that moves the submodule pointer to the new component commit.

Always push the component **before** pushing `edo`. Otherwise `edo` points to a commit that exists only on your
machine, and nobody else can check it out.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Comp as Component repo (e.g. regimo-ontology)
    participant Edo as edo repo
    Dev->>Comp: 1. checkout a branch, pull
    Dev->>Comp: 2. edit, commit
    Dev->>Comp: 3. push (and merge the PR into main)
    Dev->>Edo: 4. git add <submodule-path>, commit
    Dev->>Edo: 5. push
```

### Step by step (example: the ontology)

```bash
# 0. Start from an up-to-date edo
cd edo
git pull
git submodule update --init --recursive

# 1. Enter the submodule and leave detached HEAD by checking out a branch
cd schema/ontology
git switch main                  # or: git switch -c feature/my-change
git pull

# 2. Make and commit your change IN THE COMPONENT REPOSITORY
git add .
git commit -m "feat: add new energy ontology terms"

# 3. Push the component (open a PR and merge it into main if your team reviews changes)
git push -u origin HEAD

# 4. Back in edo: record the new submodule commit
cd ../..
git status                       # shows: modified: schema/ontology (new commits)
git add schema/ontology
git commit -m "chore: bump schema/ontology to latest regimo-ontology"

# 5. Push edo
git push
```

The same applies to every submodule; only the path changes (`core`, `components/socket-rdmo`, `infrastructure`,
`frontend/vue-frontend`).

**Feature branches:** you may point `edo` at a component feature branch while developing, but before merging into
`edo/main`, bump the pointer again to the component's merged `main` commit. Pointers to unmerged or deleted branches
break builds for others once the branch is cleaned up.

### Pulling a colleague's changes

```bash
# A colleague bumped a submodule pointer in edo → fetch edo and check out the pinned commits
git pull
git submodule update --init --recursive

# You want the *latest* main of all components (newer than what edo pins)
git submodule update --remote --merge
git add <changed submodule paths>
git commit -m "chore: bump submodules"
git push
```

Setting this once makes `git pull` update submodules automatically:

```bash
git config submodule.recurse true
```

### Changing files that belong to edo itself

Files outside submodule directories (e.g. `schema/` outside `schema/ontology/`, `components/socket-ux/` and the other
directly tracked sockets, `frontend/qt-frontend/`, `components/utils/`, `testing/`, compose files, `pyproject.toml`,
this README) are committed directly in `edo` with a single commit.

### Adding a new component

```bash
# e.g. a new socket
git submodule add git@github.com:EnergyDataOrchestrator/socket-<unit>.git components/socket-<unit>
git commit -m "feat: add socket-<unit> submodule"
git push
```

Do **not** copy a component's files into `edo` or delete its `.git` link to "simplify" things. That disconnects the
directory from its repository and history.

## Pitfalls

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `HEAD detached at …` inside a submodule | Normal after `git submodule update` | `git switch main` (or a feature branch) **before** committing |
| Commits made on detached HEAD | Committed without switching to a branch | `git switch -c rescue-branch`, then merge or push that branch |
| `modified: <path> (new commits)` in `edo` | Submodule is at a different commit than `edo` pins | Commit the pointer (`git add <path>`), or reset it with `git submodule update <path>` |
| `modified: <path> (modified content)` | Uncommitted changes inside the submodule | Commit or discard them **inside** the submodule |
| `modified: <path> (untracked content)` | Untracked files inside the submodule (e.g. `.DS_Store`) | Ignore them in the submodule's `.gitignore` or your global gitignore |
| `fatal: … not our ref` / missing commit on checkout | `edo` was pushed before the component | Push the component commit, then retry |
| Empty submodule directories | Cloned without `--recurse-submodules` | `git submodule update --init --recursive` |

## Command Reference

### Component commands

Some workspace packages expose a console command; interactive TUIs are **subcommands**
(`<command> tui`). Legacy `-tui` suffixed aliases (`rdmo-steward-tui`, `rel-status-tui`)
still work but are deprecated. Run commands from the repo root via `uv run <command>`.

| Command | Component | What it drives |
| :--- | :--- | :--- |
| `rdmo-steward` | `components/socket-rdmo/rdmo-steward` | RDMO questionary management + transformation registry; `rdmo-steward tui` = the interactive Textual app (legacy alias `rdmo-steward-tui` still works, deprecated) |
| `edo-infra` | `infrastructure/edo_infra` | instance administration CLI (install datapackage, questionaries, projects; admin TUI views) |
| `regimo-core` | `core` | internal engine CLI: RDMO→Fuseki sync (`sync`), bus consumption (`consume`), PID request/record (`pid-request`, `pid-record`) |
| `rel-status` | `components/utils` | release-train status collector + guarded release; `rel-status tui` = the interactive app (legacy alias `rel-status-tui` still works, deprecated) |
| `fuseki-proto` | `infrastructure/fuseki-proto/tool` | Fuseki prototype maintenance (`start`, `stop`, `restart`, `status`, `ping`, `load`, `backup`, `list-backups`, `restore`, `wipe`) |
| `socket-instrument` | `components/socket-instrument` | PIDINST instrument enrichment socket (`consume`) |
| `edo-client` | `frontend/qt-frontend/EdoClient` | Qt desktop client (not a workspace member) |

| Action | Command |
| :--- | :--- |
| **Clone everything** | `git clone --recurse-submodules git@github.com:EnergyDataOrchestrator/edo.git` |
| **First-time setup / sync to pinned commits** | `git submodule update --init --recursive` |
| **Show pinned commits and branches** | `git submodule status` |
| **Update all components to their latest remote `main`** | `git submodule update --remote --merge` |
| **Run a command in every submodule** | `git submodule foreach 'git status -sb'` |
| **Show submodule changes in `git diff` / `git status`** | `git config diff.submodule log` / `git config status.submodulesummary 1` |
| **Add a new component** | `git submodule add <url> <path>` |
| **Remove a component** | `git submodule deinit -f <path> && git rm <path> && rm -rf .git/modules/<path>` |
