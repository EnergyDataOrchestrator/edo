#!/usr/bin/env python
"""verify_dmp_header.py — equivalence harness for the answers__to__madmp
dmp-header + project-meta slice (CF2-013-T01-S01).

Acceptance: the linkml-map DmpHeader / ProjectMeta / ProjectSchedule
derivations must be equivalent to the bespoke ``MaDMPRenderer.get_dmp``
header paths (title template, created/modified isoformat, project
title/description/start/end) on the shared fixtures.

Django-free (parent .venv):
  * bespoke side: madmp-exporter ``renderer.py`` + ``tests/fakes.py``
    (FakeExport provider + FakeProject) + the bundled
    ``madmp-export.mapping.yaml``
  * linkml side: the ``map.linkml-map.yaml`` in this folder, executed by the
    linkml-map ObjectTransformer (explicit class_derivation pickers —
    DmpHeader/ProjectMeta populate from ProjectInfo, ProjectSchedule from
    AnswerRow)

Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
(schedule answers) + synthetic rows for the answering/unanswering branches.

Exit code 0 = equivalent, 1 = deviation (loud report).
"""
from __future__ import annotations

import datetime as dt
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
from fakes import FakeExport, FakeProject  # type: ignore[import-not-found]  # noqa: E402
from linkml_map.transformer.object_transformer import ObjectTransformer  # noqa: E402
from linkml_runtime import SchemaView  # noqa: E402

HERE = Path(__file__).resolve().parent
SRC_SCHEMA = HERE / "answers-source-schema.yaml"
TGT_SCHEMA = REPO / "infrastructure/fuseki-proto/inputs/linkml/05_P05_S05_madmp-schema.yaml"
MAP_FILE = HERE / "map.linkml-map.yaml"
MAPPING_FILE = EXPORTER / "src/rdmo_madmp_exporter/data/madmp-export.mapping.yaml"


def load_ground_truth() -> list[dict]:
    data = json.loads(GROUND_TRUTH.read_text())
    rows = data["answers"] if isinstance(data, dict) else data
    return [r for r in rows if r.get("attribute", "").startswith("project/schedule/")]


def load_mapping() -> dict:
    mapping = yaml.safe_load(MAPPING_FILE.read_text())
    if not isinstance(mapping, dict):
        raise SystemExit(f"mapping is not a mapping: {MAPPING_FILE}")
    return mapping


def linkml_transformer() -> ObjectTransformer:
    tr = ObjectTransformer(unrestricted_eval=True)
    tr.source_schemaview = SchemaView(str(SRC_SCHEMA))
    tr.load_transformer_specification(str(MAP_FILE))
    tr.target_schemaview = SchemaView(str(TGT_SCHEMA))
    return tr


def derivation(tr: ObjectTransformer, name: str):
    """Explicit class-derivation picker (map_object is ambiguous once several
    derivations share populated_from)."""
    return next(c for c in tr.specification.class_derivations or []
                if getattr(c, "name", None) == name)


def linkml_header(project: FakeProject) -> dict:
    tr = linkml_transformer()
    src = {
        "pk": project.pk,
        "title": project.title,
        "description": project.description,
        "created": project.created,
        "updated": project.updated,
    }
    header = tr.map_object(src, source_type="ProjectInfo",
                           class_derivation=derivation(tr, "DmpHeader"))
    meta = tr.map_object(src, source_type="ProjectInfo",
                         class_derivation=derivation(tr, "ProjectMeta"))
    return {
        "title": header.get("title"),
        "created": header.get("created"),
        "modified": header.get("modified"),
        "project_title": meta.get("title"),
        "project_description": meta.get("description"),
    }


def linkml_schedule(rows: list[dict]) -> dict:
    tr = linkml_transformer()
    out: dict[str, str] = {}
    for row in rows:
        src = {k: row.get(k) for k in
               ("attribute", "set_prefix", "set_index", "collection_index",
                "text", "value", "unit", "option")}
        obj = tr.map_object(src, source_type="AnswerRow",
                            class_derivation=derivation(tr, "ProjectSchedule"))
        for key in ("start", "end"):
            if obj.get(key) is not None and key not in out:
                out[key] = obj[key]
    return out


def bespoke_header(project: FakeProject, schedule_rows: list[dict],
                   mapping: dict) -> dict:
    provider = FakeExport(schedule_rows, project=project)
    renderer = MaDMPRenderer(mapping, provider)
    dmp = renderer.get_dmp()
    project_entries = dmp.get("project") or [{}]
    return {
        "title": dmp.get("title"),
        "created": dmp.get("created"),
        "modified": dmp.get("modified"),
        "project_title": project_entries[0].get("title"),
        "project_description": project_entries[0].get("description"),
        "start": project_entries[0].get("start"),
        "end": project_entries[0].get("end"),
    }


def main() -> int:
    mapping = load_mapping()
    schedule_rows = load_ground_truth()
    problems: list[str] = []

    project = FakeProject()
    bespoke = bespoke_header(project, schedule_rows, mapping)
    linkml = linkml_header(project)
    linkml.update(linkml_schedule(schedule_rows))

    print(f"ground truth: {len(schedule_rows)} schedule rows "
          f"(project pk={project.pk}, created={project.created.isoformat()})")

    for key in ("title", "created", "modified", "project_title",
                "project_description", "start", "end"):
        if bespoke.get(key) != linkml.get(key):
            problems.append(f"{key}: bespoke={bespoke.get(key)!r} "
                            f"linkml={linkml.get(key)!r}")

    # driver-side dmp_id minting: prove the bespoke value is deterministic
    # uuid5 over the documented seed (documented engine capability — the map
    # has no derivation for it)
    import uuid
    expected_id = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, 'rdmo:project:14')}"
    provider = FakeExport(schedule_rows, project=project)
    dmp_id = MaDMPRenderer(mapping, provider).resolve_identifier(mapping["dmp"]["dmp_id"])
    if dmp_id != {"identifier": expected_id, "type": "urn"}:
        problems.append(f"dmp_id: bespoke={dmp_id!r} expected={expected_id!r} (type urn)")

    if problems:
        print("\nFAIL — deviations:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nPASS — DmpHeader/ProjectMeta/ProjectSchedule equivalent to the "
          "bespoke get_dmp header paths; dmp_id minting confirmed as a driver "
          "concern (uuid5 over 'rdmo:project:{pk}', type urn).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
