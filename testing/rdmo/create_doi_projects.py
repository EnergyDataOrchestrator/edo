#!/usr/bin/env python3
"""Create RDMO projects from the energy-domain DOI corpus on the live instance.

Reads the verified DOI list from ``testing/doi/energy-domain-dois.md`` and,
for every DOI x every installed questionary catalog (or the ``--catalogs``
subset), runs the steward drop-in pipeline against the running RDMO
instance:

    fetch DOI metadata -> intent plan -> catalog mapping -> feasibility
    evaluation -> project creation (mapped values only, XML export)

The metadata fetch caches payloads under ``testing/doi/cache/`` (DataCite
API first; a Crossref fallback converts paper DOIs that DataCite does not
serve, e.g. 10.1038/10.1016/10.1145/10.1109, into the DataCite attribute
shape ``doi_plan.extract_metadata`` understands).

Usage (any python >= 3.10 with network access; the script bootstraps
``rdmo_steward`` from the checkout and runs the ORM payloads through the
instance env itself):

    python3 testing/rdmo/create_doi_projects.py                 # all DOIs, all installed catalogs
    python3 testing/rdmo/create_doi_projects.py --dry-run       # feasibility only, no projects
    python3 testing/rdmo/create_doi_projects.py --catalogs zenodo,kit
    python3 testing/rdmo/create_doi_projects.py --filter zenodo # DOI substring match
    python3 testing/rdmo/create_doi_projects.py --refresh       # ignore the fetch cache

When a DOI is dropped into more than one catalog, the project title gets a
``[<variant>]`` suffix so the sibling projects stay distinguishable (and
re-runs collide only on exact same title — pass ``--force`` to duplicate
deliberately).  The run ends with a summary table and a markdown report at
``testing/rdmo/doi-projects-report.md``; exit code 1 only if some DOI
fetches/creations *errored* (a NOT FEASIBLE verdict is a legitimate result,
not an error).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

EDO_ROOT = Path(__file__).resolve().parents[2]
_CORPUS = EDO_ROOT / "testing" / "doi" / "energy-domain-dois.md"
_CACHE_DIR = EDO_ROOT / "testing" / "doi" / "cache"
_REPORT = EDO_ROOT / "testing" / "rdmo" / "doi-projects-report.md"

# rdmo-steward lives in the component checkout — make it importable
sys.path.insert(0, str(EDO_ROOT / "components" / "socket-rdmo" / "rdmo-steward" / "src"))

from rdmo_steward import creation, orm_ops  # noqa: E402
from rdmo_steward.doi_plan import extract_metadata, map_plan, build_value_plan  # noqa: E402
from rdmo_steward.dropin import DropinResult, parse_inspect  # noqa: E402
from rdmo_steward.feasibility import evaluate  # noqa: E402
from rdmo_steward.rdmo_bridge import (  # noqa: E402
    HostRdmoConnection, default_rdmo_app, run_in_host,
)
from rdmo_steward.variants import QuestionaryVariant, all_variants, get_variant  # noqa: E402

DATACITE_API = "https://api.datacite.org/dois/"
CROSSREF_API = "https://api.crossref.org/works/"
_TIMEOUT = 60


# ---------------------------------------------------------------------------
# corpus parsing
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class CorpusEntry:
    n: int
    title: str
    doi: str
    source: str


def load_corpus(path: Path = _CORPUS) -> list[CorpusEntry]:
    """Parse the markdown table (| # | Title | DOI | Source |) — one entry/row."""
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not cells[0].isdigit():
            continue  # header / separator
        entries.append(CorpusEntry(
            n=int(cells[0]),
            title=cells[1],
            doi=cells[2].strip("`"),
            source=cells[3] if len(cells) > 3 else "",
        ))
    if not entries:
        raise RuntimeError(f"no DOI rows parsed from {path}")
    return entries


# ---------------------------------------------------------------------------
# metadata fetch: cache -> DataCite API -> Crossref fallback
# ---------------------------------------------------------------------------
def _http_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "edo-testing/1.0"})
    with urllib.request.urlopen(req, timeout=_TIMEOUT) as response:
        return json.loads(response.read().decode("utf-8"))


def _cache_path(kind: str, doi: str) -> Path:
    return _CACHE_DIR / f"{kind}-{doi.replace('/', '-')}.json"


def _crossref_to_datacite(work: dict) -> dict:
    """Convert a Crossref ``work`` into the DataCite attribute shape that
    ``doi_plan.extract_metadata`` reads (only the fields it consumes)."""
    def clean(text: str) -> str:
        return re.sub(r"<[^>]+>", " ", text or "").strip()

    creators = [{"givenName": a.get("given", ""),
                 "familyName": a.get("family", "")}
                for a in work.get("author", [])]
    year = (work.get("issued", {}).get("date-parts") or [[None]])[0][0]
    descriptions = ([{"description": clean(work["abstract"]),
                      "descriptionType": "Abstract"}]
                    if work.get("abstract") else [])
    rights = [{"rights": lic["URL"]}
              for lic in work.get("license", []) if lic.get("URL")]
    subjects = [{"subject": s} for s in work.get("subject", [])]
    crtype = work.get("type", "")
    resource_type = {"dataset": "Dataset"}.get(crtype, "Text")
    return {"data": {"attributes": {
        "doi": work.get("DOI", ""),
        "titles": [{"title": (work.get("title") or [""])[0]}],
        "creators": creators,
        "publicationYear": year,
        "publisher": work.get("publisher", "") or "",
        "language": work.get("language", "") or "",
        "url": work.get("URL", "") or "",
        "rightsList": rights,
        "descriptions": descriptions,
        "subjects": subjects,
        "types": {"resourceTypeGeneral": resource_type},
        "fundingReferences": [{"funderName": f.get("name", "")}
                              for f in work.get("funder", [])
                              if f.get("name")],
    }}}


def fetch_metadata(doi: str, refresh: bool = False) -> dict:
    """Cached DataCite payload for ``doi``, with a Crossref fallback.

    Raises ``RuntimeError`` with the reason when both sources fail.
    """
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    dc = _cache_path("datacite", doi)
    cr = _cache_path("crossref", doi)
    if not refresh:
        if dc.exists():
            return json.loads(dc.read_text(encoding="utf-8"))
        if cr.exists():
            return json.loads(cr.read_text(encoding="utf-8"))
    quoted = urllib.parse.quote(doi, safe="")
    try:
        payload = _http_json(DATACITE_API + quoted)
        dc.write_text(json.dumps(payload), encoding="utf-8")
        return payload
    except Exception as dc_exc:
        try:
            payload = _http_json(CROSSREF_API + quoted)
            converted = _crossref_to_datacite(payload["message"])
            cr.write_text(json.dumps(converted), encoding="utf-8")
            return converted
        except Exception as cr_exc:
            raise RuntimeError(
                f"no metadata: DataCite ({dc_exc}) / Crossref ({cr_exc})"
            ) from cr_exc


# ---------------------------------------------------------------------------
# the batch
# ---------------------------------------------------------------------------
@dataclass
class Row:
    doi: str
    catalog: str
    outcome: str          # CREATED | NOT FEASIBLE | DRY-RUN FEASIBLE | ERROR
    detail: str = ""


def feasibility(conn, doi: str, variant: QuestionaryVariant,
                payload: dict) -> DropinResult:
    """Same read-only phase as ``dropin.run_feasibility`` — but on a
    pre-fetched payload (the corpus fetch happens once per DOI, not per
    catalog)."""
    meta = extract_metadata(payload)
    mapped = map_plan(build_value_plan(meta), variant)
    report = evaluate(conn, variant, mapped)
    return DropinResult(doi=doi, variant=variant, meta=meta,
                        mapped=tuple(mapped), report=report)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--catalogs", default="",
                        help="comma-separated variant keys (default: all installed)")
    parser.add_argument("--filter", default="",
                        help="only DOIs containing this substring")
    parser.add_argument("--dry-run", action="store_true",
                        help="feasibility evaluation only — no projects created")
    parser.add_argument("--force", action="store_true",
                        help="allow duplicate project titles")
    parser.add_argument("--owner", default="admin")
    parser.add_argument("--refresh", action="store_true",
                        help="re-fetch cached DOI metadata")
    args = parser.parse_args(argv)

    entries = load_corpus()
    if args.filter:
        entries = [e for e in entries if args.filter.lower() in e.doi.lower()]
    print(f"{len(entries)} DOI(s) loaded from {_CORPUS.name}")

    conn = HostRdmoConnection(rdmo_app=default_rdmo_app())
    print("RDMO instance:", conn.rdmo_app)

    if args.catalogs:
        targets = [get_variant(k.strip()) for k in args.catalogs.split(",")]
    else:
        targets = []
        for variant in all_variants():
            stdout = run_in_host(conn, "inspect",
                                 orm_ops.inspect_script(variant))
            if parse_inspect(stdout).get("catalogs"):
                targets.append(variant)
        print(f"installed catalogs: {', '.join(v.key for v in targets)}")
    if not targets:
        print("ERROR: no target catalogs (nothing installed?)", file=sys.stderr)
        return 1

    rows: list[Row] = []
    for entry in entries:
        try:
            payload = fetch_metadata(entry.doi, refresh=args.refresh)
        except RuntimeError as exc:
            for v in targets:
                rows.append(Row(entry.doi, v.key, "ERROR", str(exc)))
            print(f"[{entry.n:2d}] {entry.doi}: {exc}")
            continue

        multi = len(targets) > 1
        base_title = ""
        for variant in targets:
            label = f"[{entry.n:2d}] {entry.doi} -> {variant.key}"
            try:
                result = feasibility(conn, entry.doi, variant, payload)
            except Exception as exc:  # feasibility payload / mapping failure
                rows.append(Row(entry.doi, variant.key, "ERROR", str(exc)))
                print(f"{label}: ERROR {exc}")
                continue
            if not result.feasible:
                blockers = "; ".join(
                    f"{b.intent}: {b.status}"
                    for b in result.report.blockers) or "see report"
                rows.append(Row(entry.doi, variant.key, "NOT FEASIBLE", blockers))
                print(f"{label}: NOT FEASIBLE ({blockers})")
                continue
            if args.dry_run:
                n = len(result.report.writable)
                rows.append(Row(entry.doi, variant.key, "DRY-RUN FEASIBLE",
                                f"{n} writable value(s)"))
                print(f"{label}: feasible ({n} writable value(s))")
                continue
            if multi:  # keep sibling projects distinguishable
                if not base_title:
                    base_title = result.meta.get("title", "")
                result.meta["title"] = f"{base_title} [{variant.key}]"
            try:
                created = creation.create_project(
                    conn, result, owner=args.owner, force=args.force)
            except Exception as exc:
                rows.append(Row(entry.doi, variant.key, "ERROR", str(exc)))
                print(f"{label}: ERROR {exc}")
                continue
            skipped = ", ".join(i for i, _ in created.skipped)
            rows.append(Row(entry.doi, variant.key, "CREATED",
                            f"project #{created.project_id}, "
                            f"{created.values} value(s)"
                            + (f", skipped: {skipped}" if skipped else "")))
            print(f"{label}: {rows[-1].outcome} {rows[-1].detail}")

    # summary
    print("\n" + "=" * 72)
    print(f"{'DOI':<44} {'CATALOG':<12} OUTCOME")
    for r in rows:
        print(f"{r.doi:<44} {r.catalog:<12} {r.outcome}  {r.detail}")
    counts: dict[str, int] = {}
    for r in rows:
        counts[r.outcome] = counts.get(r.outcome, 0) + 1
    print("=" * 72)
    print("  ".join(f"{k}: {v}" for k, v in sorted(counts.items())))

    _REPORT.write_text(
        "# DOI drop-in batch report\n\n"
        f"Corpus: `{_CORPUS.name}` — "
        f"{', '.join(f'{k} {v}' for k, v in sorted(counts.items()))}\n\n"
        "| DOI | Catalog | Outcome | Detail |\n|---|---|---|---|\n"
        + "".join(f"| `{r.doi}` | {r.catalog} | {r.outcome} | {r.detail} |\n"
                  for r in rows),
        encoding="utf-8")
    print(f"report written to {_REPORT}")

    return 1 if counts.get("ERROR") else 0


if __name__ == "__main__":
    raise SystemExit(main())
