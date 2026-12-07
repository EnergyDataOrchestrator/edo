"""Tests for the Transformation listing (transformations.py) — tmp-dir fixtures."""

from __future__ import annotations

from pathlib import Path

from socket_ux import transformations


def _write_spec(root: Path, name: str, map_body: str | None) -> None:
    spec_dir = root / "transformations" / name
    spec_dir.mkdir(parents=True)
    (spec_dir / "README.md").write_text(f"# {name}")
    if map_body is not None:
        (spec_dir / "map.linkml-map.yaml").write_text(map_body)


VALID_MAP = """
id: https://w3id.org/edo/trafos/test
title: Test transformation
source_schema: ../../source_models/x.yaml
target_schema: ../../target_models/y.yaml
class_derivations:
  A:
    populated_from: SrcA
  B:
    populated_from: SrcB
"""


def test_list_transformations_reads_specs(tmp_path):
    _write_spec(tmp_path, "pigeon__to__rdmo", VALID_MAP)
    _write_spec(tmp_path, "rdmo__to__madmp", None)  # no map yet
    _write_spec(tmp_path, "not-a-transformation", VALID_MAP)  # filtered out

    specs = transformations.list_transformations(tmp_path)
    assert [s["name"] for s in specs] == ["pigeon__to__rdmo", "rdmo__to__madmp"]
    pigeon = specs[0]
    assert pigeon["source"] == "pigeon" and pigeon["target"] == "rdmo"
    assert pigeon["has_map"] is True
    assert pigeon["class_mappings"] == 2
    assert pigeon["source_schema"] == "../../source_models/x.yaml"
    assert specs[1]["has_map"] is False
    assert "missing" in specs[1]["error"]


def test_list_transformations_unparsable_map(tmp_path):
    _write_spec(tmp_path, "a__to__b", "key: [unclosed")
    specs = transformations.list_transformations(tmp_path)
    assert specs[0]["has_map"] is False
    assert "not parsable" in specs[0]["error"]


def test_list_transformations_missing_root(tmp_path):
    assert transformations.list_transformations(tmp_path) == []
