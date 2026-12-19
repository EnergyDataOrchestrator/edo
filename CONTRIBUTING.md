# Contributing

Thanks for your contribution in the name of any one, who will use the software.

If you want to categorize your commits, please have a look on the table below.

### Semantic Commit Categories

Every commit should communicate **why** a change was made and **what shifted in meaning**, rather than merely listing edited files. Format commit headers using [Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(<scope>): <imperative summary in Oxford English>
```

| Priority | Category | Semantic Role (What Changed in Meaning) | Typical Artefacts | Disambiguating Signal |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `schema` / `model` | Alters conceptual structure, slots, types, constraints, ontologies, or wire contracts | LinkML `.yaml`, OWL/TTL, SHACL shapes, `.proto`, JSON Schema | Downstream consumers or validators must re-check compatibility |
| 2 | `feat` | Introduces new observable capability, endpoint, pipeline stage, or domain rule | Application code, CLI commands, transformers, DAG/bus workers | A user or caller can do something that was previously impossible |
| 3 | `fix` | Corrects a defect where actual behaviour diverged from intended specification | Bug-patched code, regression tests, mapping guards | Reproduces and resolves an incorrect output, crash, or state error |
| 4 | `refactor` | Restructures internals without changing external contracts or observable behaviour | Modules, classes, functions, query builders | All existing tests and schema validations pass unchanged |
| 5 | `perf` | Improves latency, throughput, memory, or graph/index cost without changing semantics | Batching, caching, indexing, `uv`/solver flags, streaming | Measurable resource/runtime improvement is the primary motive |
| 6 | `test` | Adds or strengthens verification coverage without altering production logic | `pytest` suites, fixtures, SHACL test graphs, golden files | Only test harnesses or assertions change |
| 7 | `docs` | Clarifies intent, architecture, specifications, or operational guidance | Markdown, ADRs, READMEs, docstrings, LaTeX prose | No runtime logic, build tooling, or formal schema rules change |
| 8 | `build` / `ci` | Changes compilation, packaging, dependency locking, or automated pipelines | `pyproject.toml`, `uv.lock`, Dockerfiles, CI workflows, LaTeX build scripts | Affects how artefacts are assembled or verified, not domain meaning |
| 9 | `chore` / `style` | Routine maintenance, formatting, or housekeeping with zero semantic impact | Whitespace, lint fixes, `.gitignore` entries, dead-file removal | Lowest-precedence catch-all; never hides a `feat`, `fix`, or `schema` |
| 10 | `org` (optional) | Repository governance, ownership, issue/story cross-links, or workspace layout | `CODEOWNERS`, templates, folder moves without code/schema edits | Concerns team/project administration rather than technical semantics |