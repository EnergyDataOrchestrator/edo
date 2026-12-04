---
id: edo-infra — Definitionen für das Infrastruktur-Script-Modul
type: user-story
epic: "[[CF1]]"
status: done
priority: medium
assignee: "@me"
created: 2026-11-23
due: 22.11.2026
tags:
  - infrastructure/scripts
  - edo-infra
---

## Business Context
> **As a** EDO maintainer
> **I want to** have the operational infrastructure scripts as one maintainable, testable CLI module instead of loose admin scripts
> **So that** infrastructure maintenance (RDMO instance admin, fixture XMLs, plugin installation) is reproducible, programmable and consistent with the tooling conventions of the rest of EDO

This card records the **definitions that guided the implementation** of `infrastructure/scripts` (package `edo-infra`). They were given as requirements during the 2026-11-22 session and are captured here as the decision record; the implementation already exists (commits `4378110`, `b51545d`, `c36e6f7`).

---

## Definitions (the decisions that shaped `edo-infra`)

1. **Placement & scope.** Operational scripts for the infrastructure parts that live *outside* Docker belong under `infrastructure/`, next to what they operate (`Servers/rdmo-app`, `fixtures/rdmo/`, plugins) — not scattered as ad-hoc admin scripts, and not inside the domain packages (`core`, `fuseki-proto`).
2. **Module with its own CLI, not a script collection.** The loose standalone scripts were turned into **one installable Python package with a single CLI entrypoint** (`edo-infra`). One module, one help text, discoverable commands — "modify the script collection … to a python module with its own cli".
3. **House CLI pattern.** The CLI takes its inspiration from the existing CLIs of the main project (`fuseki-proto`, `regimo-core`): a **Click command group**, per-command options with **sane defaults derived from the repository layout** (`--rdmo-app` defaults to `infrastructure/Servers/rdmo-app`, `--xml`/`--xml-out` to `infrastructure/fixtures/rdmo`), **`--dry-run`/`--list` previews** for destructive or side-effecting operations, and **idempotent** behaviour (re-running is safe: `install-exporter` verifies before acting, `add-dataset` aborts on an existing dataset name).
4. **src layout.** The package uses the src layout (`src/edo_infra/`, `package-dir = { "" = "src" }`) — same packaging style as `rdmo-madmp-exporter` and the other EDO packages, so the importable code never sits on the packaging root.
5. **Runs via `uv` from the repo root.** `uv run --project infrastructure/scripts edo-infra <cmd>`; the outer CLI depends only on Python ≥ 3.10 and `click`, so it starts fast and has no heavy imports.
6. **Environment re-exec for Django commands.** Commands that must touch the RDMO database (Django ORM) **re-execute themselves under the instance environment** (`Servers/rdmo-app/env/bin/python`) instead of requiring the caller to activate it — the outer CLI stays dependency-free, the ORM work runs where Django lives.
7. **Programmability over hand-editing.** Fixture changes (e.g. adding a dataset to a project XML) must be realisable **programmatically and repeatable** — data-driven options (`add-dataset --papers CSV` with Author/Publication-Date/Title columns) instead of manual XML edits.

---

## Acceptance Criteria
- [x] **Scenario:** Script collection is a module with its own CLI (2026-11-23, see activity log)
	- **Given:** Standalone admin scripts under `infrastructure/scripts` (reset, DOI import, exporter install)
	- **When:** The collection is converted into the package `edo-infra` with a Click CLI
	- **Then:** `uv run --project infrastructure/scripts edo-infra --help` lists all commands from one entrypoint
- [x] **Scenario:** Package follows the house conventions
	- **Given:** Definitions 3–6 above (house CLI pattern, src layout, uv invocation, env re-exec)
	- **When:** `pyproject.toml` and `src/edo_infra/` are inspected and the commands are run
	- **Then:** src layout present, click-only outer dependency, defaults per repo layout, `--dry-run`/`--list` previews, idempotent commands, Django commands re-exec under the RDMO env
- [x] **Scenario:** Fixture additions are programmatic
	- **Given:** A fixture project XML and a papers CSV (Author, Publication Date, Title)
	- **When:** `edo-infra add-dataset --papers …` runs
	- **Then:** The dataset block (and paper rows) is added to the XML without hand-editing; re-running with the same dataset name aborts (idempotent)

---

## Technical Context & Resources
- **Package:** `infrastructure/scripts/` — `pyproject.toml` (name `edo-infra`, entrypoint `edo-infra = "edo_infra.cli:cli"`, src layout, `[tool.uv] package = true`), `src/edo_infra/`, `tests/`, `README.md` (command table + examples).
- **Commands (as of 2026-11-23):** `install-exporter`, `create-project-from-doi`, `create-project-from-datapackage`, `reset-projects`, `add-dataset`.
- **Session commits:** `4378110` (scripts → edo-infra CLI package, 2026-11-22), `b51545d` (add-dataset + papers fixture, 2026-11-22), `c36e6f7` (RDMO set_prefix scheme fix, 2026-11-23).
- **Convention sources:** `infrastructure/fuseki-proto/tool` (Click CLI with defaults + verification), `core` (regimo-core CLI), `components/socket-rdmo/madmp-exporter` (src-layout packaging).
- **Runbook:** `uv run --project infrastructure/scripts edo-infra --help` from the repo root (note: `uv run --project scripts …` from a subdirectory fails — the project path must resolve from the invocation directory).

## Activity Log / Notes
- *2026-11-22:* The definitions were given during the session and immediately realised: standalone scripts became the `edo-infra` CLI package (`4378110`), the `add-dataset` fixture command followed (`b51545d`).
- *2026-11-23:* `set_prefix` fix for RDMO value writes (`c36e6f7`); all four commands exercised during the session (exporter installed + token created, project #11 "Semantico" created from DOI, projects reset, papers dataset added).
- *2026-11-23:* Card created (retrospectively) to record the definitions as the durable decision record for the module; ACs ticked against the verified session evidence above.
- *2026-11-23:* Neues Kommando `create-project-from-datapackage` (`0635f1d`): erzeugt ein RDMO-Projekt aus einem OEMetadata-v2-Datapackage (Pendant zu `create-project-from-doi`), modelliert auf `doi_project.py` mit demselben Two-Phase-Muster (Click-Wrapper, Re-Exec im Instanz-Umfeld, `child_dispatch`). Werteplan: Kontakt/Frage/Förderer auf Top-Level, pro Ressource ein Dataset-Set (Beschreibung inkl. Pfad/Zeitabdeckung/Lizenz/Spalten, Format inkl. CSV-Form aus Begleit-CSV, Origin/Sharing-Optionen). Bewusst **keine** fabrizierten Antworten (CF1-013): Personenbezogene Daten, PIDs, Langzeitarchivierung bleiben offen, wenn das Package sie nicht trägt. End-to-end verifiziert: Projekt #15 aus `infrastructure/fixtures/rdmo/iai_active_power_pv_202302/datapackage.json` (10 Werte, 1 Dataset-Set), XML nach `infrastructure/fixtures/rdmo/datapackage-…project.xml` exportiert.
- *2026-11-23:* Fix `4f39e62`: relative Pfad-Optionen (`--datapackage`, `--rdmo-app`, `--xml-out`, `--doi-json`) werden jetzt gegen das **Aufrufverzeichnis** aufgelöst — der Instanz-Kind-Prozess läuft mit cwd = rdmo-app, daher brach ein relativer Pfad wie `--datapackage fixtures/…` mit „datapackage not found“ ab. `EDO_INFRA_INSTANCE_CWD` wird beim Re-Exec gesetzt und in `datapackage_project`/`doi_project` über `resolve_invocation_path()` verwendet.
- *2026-11-23:* Fix `d03c600`: im Datapackage-Kommando fehlte der **Set-Value** `project/dataset/id` — `attributes` lud nur die Plan-Pfade, der Set-Attribut-Pfad fehlte in der Abfrage (im DOI-Kommando korrekt vorhanden), damit zeigte RDMO **kein Dataset** an, obwohl alle Member-Werte existierten. Der Set-Value wird jetzt pro Ressource erzeugt (Ressourcen-Titel als Dataset-Name) und ein WARN ausgegeben, falls das Attribut fehlt. Verifiziert: Projekt #17 mit 11 Werten, XML enthält `project/dataset/id`.
