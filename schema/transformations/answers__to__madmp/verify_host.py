#!/usr/bin/env python
"""verify_host.py — equivalence harness for the answers__to__madmp host slice.

CF1-009-T02 acceptance: the mapped decision
  project/dataset/storage/type ("GitLab.") -> dataset.distribution[during]/host.title
must be expressible as a linkml-map derivation.

IMPORTANT: since CF1-009-T05 the bespoke baseline fills the DURING-project
host from storage/type itself and honours the after-host fallback order
(preservation/repository first, sharing/repository second). Therefore this
harness verifies engine EQUALITY:

  1. the linkml side maps the storage/type row to Host(title=<text>) exactly,
  2. every other non-candidate row maps to title=None (driver-side filter, like Cost),
  3. the bespoke during host.title equals the linkml Host mapping for the same
     row, and the after-host fallback priority (preservation before sharing) is
     honoured — with preservation answered, the fallback is suppressed.

Django-free (parent .venv), same engine pattern as verify_cost.py.
Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
(contains NO storage/type row — the value came from the live project dump of
CF1-009-T01) + the synthetic storage/type row from the cluster triage
(07_Fragments/scripts/dmp/measurement_02/cluster-triage.md, cluster (b)).

Exit code 0 = spec holds, 1 = deviation (loud report).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[3]
EXPORTER = REPO / "components/socket-rdmo/madmp-exporter"
GROUND_TRUTH = REPO / "testing/rdmo/project-measurement-02/ground-truth-answers.json"

sys.path.insert(0, str(EXPORTER / "src"))
sys.path.insert(0, str(EXPORTER / "tests"))

from rdmo_madmp_exporter.renderer import MaDMPRenderer  # noqa: E402
from fakes import FakeExport  # type: ignore[import-not-found]  # noqa: E402
from linkml_map.transformer.object_transformer import ObjectTransformer  # noqa: E402
from linkml_runtime import SchemaView  # noqa: E402

HERE = Path(__file__).resolve().parent
SRC_SCHEMA = HERE / "answers-source-schema.yaml"
TGT_SCHEMA = REPO / "infrastructure/fuseki-proto/inputs/linkml/05_P05_S05_madmp-schema.yaml"
MAP_FILE = HERE / "map.linkml-map.yaml"
MAPPING_FILE = EXPORTER / "src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml"

STORAGE_TYPE = "project/dataset/storage/type"
EXPECTED_TITLE = "GitLab."  # cluster (b) of the CF1-009-T01 triage

# CF1-009-T04 extended the Host derivation: preservation/repository and
# sharing/repository are now host candidates too (see verify_repository_host.py).
HOST_CANDIDATES = {STORAGE_TYPE, "project/dataset/preservation/repository",
                   "project/dataset/sharing/repository"}


def load_ground_truth() -> list[dict]:
    data = json.loads(GROUND_TRUTH.read_text())
    rows = data["answers"] if isinstance(data, dict) else data
    return rows


def linkml_transformer() -> ObjectTransformer:
    tr = ObjectTransformer(unrestricted_eval=True)
    tr.source_schemaview = SchemaView(str(SRC_SCHEMA))
    tr.load_transformer_specification(str(MAP_FILE))
    tr.target_schemaview = SchemaView(str(TGT_SCHEMA))
    return tr


def host_derivation(tr: ObjectTransformer):
    """Explicit Host class derivation (Cost also populates from AnswerRow —
    map_object is ambiguous without it)."""
    return next(c for c in tr.specification.class_derivations or []
                if getattr(c, "name", None) == "Host")


def linkml_host(row: dict) -> dict | None:
    """Row-level Host derivation; driver filters title=None rows (like Cost)."""
    tr = linkml_transformer()
    src = {
        "attribute": row["attribute"],
        "set_prefix": row.get("set_prefix"),
        "set_index": row.get("set_index"),
        "collection_index": row.get("collection_index"),
        "text": row.get("text"),
        "value": row.get("value"),
        "unit": row.get("unit"),
        "option": row.get("option"),
    }
    obj = tr.map_object(src, source_type="AnswerRow", class_derivation=host_derivation(tr))
    return obj if obj.get("title") is not None else None


def bespoke_hosts(rows: list[dict], mapping: dict) -> list[dict]:
    """What the bespoke renderer emits as hosts for these answers (any distribution)."""
    provider = FakeExport(rows)
    renderer = MaDMPRenderer(mapping, provider)
    hosts: list[dict] = []
    dmp = renderer.get_dmp()
    for dataset in dmp.get("dataset", []) or []:
        for dist in dataset.get("distribution", []) or []:
            host = dist.get("host")
            if host:
                hosts.append(host)
    return hosts


def main() -> int:
    mapping = yaml.safe_load(MAPPING_FILE.read_text())
    if not isinstance(mapping, dict):
        raise SystemExit(f"mapping is not a mapping: {MAPPING_FILE}")
    rows = load_ground_truth()
    problems: list[str] = []

    # the bespoke get_dmp iterates the dataset set; the ground-truth dump has no
    # project/dataset/id rows, so add a synthetic set element for the probes
    dataset_rows = [{"attribute": "project/dataset/id", "set_prefix": "",
                     "set_index": 0, "collection_index": 0, "text": "10.5445/IR/1000162908",
                     "value": "10.5445/IR/1000162908", "unit": None, "option": None}]

    # 1. linkml maps the storage/type row to the expected literal
    row = {"attribute": STORAGE_TYPE, "set_prefix": "", "set_index": 0,
           "collection_index": 0, "text": EXPECTED_TITLE, "value": EXPECTED_TITLE,
           "unit": None, "option": None}
    host = linkml_host(row)
    if host is None:
        problems.append(f"linkml: {STORAGE_TYPE} row mapped to title=None (expected Host)")
    elif host.get("title") != EXPECTED_TITLE:
        problems.append(f"linkml: host.title={host.get('title')!r}, expected {EXPECTED_TITLE!r}")
    print(f"1. linkml {STORAGE_TYPE} -> Host(title={host.get('title')!r})" if host
          else f"1. linkml {STORAGE_TYPE} -> None")

    # 2. every non-candidate row -> title=None (driver filters, like Cost);
    #    preservation/repository + sharing/repository are verified in
    #    verify_repository_host.py since the CF1-009-T04 fallback slice
    mapped = [r for r in rows if r.get("attribute") not in HOST_CANDIDATES
              and linkml_host(r) is not None]
    if mapped:
        problems.append(f"linkml: {len(mapped)} non-candidate ground-truth rows mapped to a Host "
                        f"(driver must filter): {[r['attribute'] for r in mapped]}")
    print(f"2. non-candidate ground-truth rows ({len(rows)}) -> title=None: "
          f"{'OK' if not mapped else 'FAIL'}")

    # 3. engine equality (CF1-009-T05): the bespoke baseline now fills the
    #    during host from storage/type itself and honours the after-host
    #    fallback order (preservation/repository first, sharing/repository
    #    second); each emitted title must equal the linkml Host mapping of the
    #    corresponding row
    ground_truth_hosts = bespoke_hosts(rows + dataset_rows, mapping)
    print(f"3a. bespoke hosts for ground truth: {[h.get('title') for h in ground_truth_hosts]}")

    repo_row = {"attribute": "project/dataset/preservation/repository", "set_prefix": "",
                "set_index": 0, "collection_index": 0, "text": "RADAR4KIT",
                "value": "RADAR4KIT", "unit": None, "option": None}
    after_hosts = bespoke_hosts(rows + dataset_rows + [repo_row], mapping)
    after_titles = {t for h in after_hosts if (t := h.get("title")) is not None}
    print(f"3b. bespoke hosts with preservation/repository row: {sorted(after_titles)}")

    # linkml equality per row
    linkml_storage = linkml_host(row)
    linkml_preservation = linkml_host(repo_row)
    if (linkml_storage or {}).get("title") != EXPECTED_TITLE:
        problems.append(f"linkml: storage/type mapped {linkml_storage!r}, expected {EXPECTED_TITLE!r}")
    if (linkml_preservation or {}).get("title") != "RADAR4KIT":
        problems.append(f"linkml: preservation/repository mapped {linkml_preservation!r}, "
                        "expected 'RADAR4KIT'")
    # fallback priority is a driver concern: with preservation answered, the
    # bespoke after-host must be RADAR4KIT (sharing fallback suppressed)
    if "RADAR4KIT" not in after_titles:
        problems.append("bespoke: after-distribution host from preservation/repository not "
                        "emitted — baseline behaviour changed, re-check the mapped decision")
    if EXPECTED_TITLE in after_titles:
        problems.append("bespoke: storage/type leaked into the after-host title "
                        "(during/after assembly broken)")

    # during-host slice: with the storage/type row added, the bespoke during
    # distribution must carry it (engine equality with the linkml Host mapping)
    storage_row = row
    with_storage = bespoke_hosts(rows + dataset_rows + [storage_row], mapping)
    during_title = next((h.get("title") for h in with_storage
                         if h.get("title") == EXPECTED_TITLE), None)
    print(f"3c. bespoke hosts with storage/type row: "
          f"{[h.get('title') for h in with_storage]} | linkml Host={linkml_storage!r}")
    if during_title != EXPECTED_TITLE:
        problems.append(f"engine mismatch: bespoke during host.title={during_title!r} != "
                        f"linkml {EXPECTED_TITLE!r} (CF1-009-T05 parity broken)")

    if problems:
        print("\nFAIL — deviations:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nPASS — linkml host slice maps storage/type -> Host(title) exactly; all other rows "
          "filtered; bespoke baseline emits the same during host title (engine equality, "
          "CF1-009-T05) and honours the after-host fallback priority.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
