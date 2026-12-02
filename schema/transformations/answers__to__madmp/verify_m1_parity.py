#!/usr/bin/env python
"""verify_m1_parity.py — M1 verification harness (CF2-013-T01-S03):
the linkml-map engine v2 must render the SAME maDMP document as the
bespoke renderer on the seed answers.

Acceptance (CF2-013-T01-S03):
  * field-level equality of the FULL documents (bespoke vs linkml-map)
    for all migrated sections — every differing leaf path is reported loudly
  * structural gate: `validation.structural_checks` passes for BOTH outputs
  * Django-free, runs in the parent .venv (two-env bridge pattern)

Documented normalisations (same as the pytest parity suite
``tests/test_transformation_linkml.py::test_full_document_parity_*``):
  * bespoke nested ``distribution.license`` list is flattened to the EDO
    wire form (``license_ref`` / ``license_start_date``) on the bespoke side
  * cost ORDER is engine-dependent — both sides are sorted by ``title``
  * dates are compared via JSON round-trip (``date`` → ISO string)

Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
(seed only — no synthetic rows; the enriched variant lives in the pytest suite).

Exit code 0 = M1 verified, 1 = deviation (loud report).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
EXPORTER = REPO / "components/socket-rdmo/madmp-exporter"
TUI_SRC = REPO / "components/socket-rdmo/rdmo-questionary-tui/src"
GROUND_TRUTH = REPO / "testing/rdmo/project-measurement-02/ground-truth-answers.json"
MAP_FILE = REPO / "schema/transformations/answers__to__madmp/map.linkml-map.yaml"
BESPOKE_MAP = (EXPORTER / "src/rdmo_madmp_exporter/data"
               / "madmp-export.mapping.yaml")

for p in (EXPORTER / "src", EXPORTER / "tests", TUI_SRC):
    sys.path.insert(0, str(p))

from rdmo_madmp_exporter.transformation import from_file  # noqa: E402
from rdmo_madmp_exporter.validation import (  # noqa: E402
    structural_checks,
    summarize_checks,
)
from fakes import FakeExport  # type: ignore[import-not-found]  # noqa: E402
from rdmo_questionary_tui.transformation_linkml import (  # noqa: E402
    LinkmlMapTransformation,
    RowsExport,
)


# ----------------------------------------------------------------------
# normalisations (documented — see module docstring)
# ----------------------------------------------------------------------

def _flatten_bespoke_license(doc: dict) -> None:
    """Bespoke nested ``license`` list → EDO flat wire form, in place."""
    for dataset in doc.get("dataset", []):
        for distribution in dataset.get("distribution", []):
            license = distribution.pop("license", None)
            if license:
                first = (license or [{}])[0]
                distribution["license_ref"] = first.get("license_ref")
                distribution["license_start_date"] = first.get("start_date")


def _norm(doc: dict) -> dict:
    """JSON round-trip so ``date`` objects become ISO strings on both sides."""
    return json.loads(json.dumps(doc, default=str))


# ----------------------------------------------------------------------
# field-level diff
# ----------------------------------------------------------------------

def _diff(b: object, l: object, path: str, out: list[str]) -> int:
    """Collect differing leaf paths; return the number of leaf paths visited."""
    if isinstance(b, dict) and isinstance(l, dict):
        n = 0
        for key in sorted(set(b) | set(l)):
            if key not in b:
                out.append(f"{path}.{key}: MISSING on bespoke (linkml={l[key]!r})")
                n += 1
            elif key not in l:
                out.append(f"{path}.{key}: MISSING on linkml (bespoke={b[key]!r})")
                n += 1
            else:
                n += _diff(b[key], l[key], f"{path}.{key}", out)
        return n
    if isinstance(b, list) and isinstance(l, list):
        if len(b) != len(l):
            out.append(f"{path}: list length bespoke={len(b)} linkml={len(l)}")
        n = 1
        for i in range(min(len(b), len(l))):
            n += _diff(b[i], l[i], f"{path}[{i}]", out)
        return n
    if b != l:
        out.append(f"{path}: bespoke={b!r} linkml={l!r}")
        return 1
    return 1


def main() -> int:
    answers = json.loads(
        GROUND_TRUTH.read_text(encoding="utf-8"))["answers"]
    print(f"seed: {GROUND_TRUTH.relative_to(REPO)} "
          f"({len(answers)} answer rows)")

    # one wrapping rule for both engines (same project object on the
    # bespoke side so templates/created/modified/dmp_id are comparable)
    rows_provider = RowsExport(answers)
    bespoke_doc = from_file(BESPOKE_MAP).transform(
        FakeExport(answers, project=rows_provider.project))
    linkml_doc = LinkmlMapTransformation.from_spec(MAP_FILE).transform(answers)

    # --- structural gate on BOTH outputs ------------------------------
    gate_ok = True
    for name, doc in (("bespoke", bespoke_doc), ("linkml-map", linkml_doc)):
        summary = summarize_checks(structural_checks({"dmp": doc}))
        status = "OK" if not summary["failed"] else "FAILED"
        print(f"structural gate [{name}]: {summary['passed']}/{summary['total']} "
              f"passed {status}")
        for failed in summary["failed"]:
            print(f"  FAILED: {failed}")
        gate_ok = gate_ok and not summary["failed"]

    # --- field-level parity --------------------------------------------
    bespoke, linkml = _norm(bespoke_doc), _norm(linkml_doc)
    _flatten_bespoke_license(bespoke)
    bespoke["cost"] = sorted(bespoke.get("cost", []), key=lambda c: c["title"])
    linkml["cost"] = sorted(linkml.get("cost", []), key=lambda c: c["title"])

    deviations: list[str] = []
    leaves = _diff(bespoke, linkml, "dmp", deviations)
    sections = sorted(set(bespoke) | set(linkml))
    if deviations:
        print(f"field-level parity: {len(deviations)} DEVIATION(S) "
              f"over {leaves} leaf paths")
        for d in deviations:
            print(f"  {d}")
    else:
        print(f"field-level parity: OK — bespoke ≡ linkml-map over {leaves} "
              f"leaf paths, sections: {', '.join(sections)}")

    ok = gate_ok and not deviations
    print("M1 VERIFIED — bespoke ≡ v2 (linkml-map) on the seed"
          if ok else "M1 NOT VERIFIED — deviations above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
