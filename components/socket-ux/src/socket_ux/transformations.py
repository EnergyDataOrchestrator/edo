"""Transformation listing (AMT3, Step 6 — Socket selector + Emit map).

A *Transformation* lives under ``schema/transformations/<source>__to__<target>/``
as a linkml-map ``map.linkml-map.yaml`` next to its ``README.md`` (glossary:
``schema/README.md``). The executing software is agnostic to source and target
schema — it only reads the specification. This module walks the directory and
reports what the specifications declare (id, title, source/target schema
paths, class-mapping count); it never executes anything.

The canonical implementation now lives in
:func:`regimo_core.socket.list_transformations` (shared kernel). socket-ux is
a non-workspace member with its own virtualenv, so when ``regimo_core`` is not
importable the identical fallback below keeps the listing working standalone.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

try:
    from regimo_core.socket import (
        list_transformations as _core_list_transformations,
    )
except ImportError:  # pragma: no cover - isolated socket-ux virtualenv
    _core_list_transformations = None


def _fallback_list_transformations(schema_dir: Path) -> list[dict[str, Any]]:
    """Standalone implementation identical to ``regimo_core.socket``."""
    root = schema_dir / "transformations"
    if not root.is_dir():
        return []

    out: list[dict[str, Any]] = []
    for spec_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        if "__to__" not in spec_dir.name:
            continue
        source, _, target = spec_dir.name.partition("__to__")
        entry: dict[str, Any] = {
            "name": spec_dir.name,
            "source": source,
            "target": target,
            "has_map": False,
            "id": "",
            "title": "",
            "source_schema": "",
            "target_schema": "",
            "class_mappings": 0,
        }
        map_file = spec_dir / "map.linkml-map.yaml"
        if map_file.is_file():
            try:
                spec = yaml.safe_load(map_file.read_text())
            except yaml.YAMLError as exc:
                entry["error"] = f"map.linkml-map.yaml is not parsable: {exc}"
                out.append(entry)
                continue
            if isinstance(spec, dict):
                entry["has_map"] = True
                entry["id"] = str(spec.get("id", ""))
                entry["title"] = str(spec.get("title", ""))
                entry["source_schema"] = str(spec.get("source_schema", ""))
                entry["target_schema"] = str(spec.get("target_schema", ""))
                mappings = spec.get("class_mappings")
                if not isinstance(mappings, (list, dict)):
                    # linkml-map's ObjectTransformer form uses class_derivations
                    mappings = spec.get("class_derivations")
                entry["class_mappings"] = (
                    len(mappings) if isinstance(mappings, (list, dict)) else 0)
        else:
            entry["error"] = "map.linkml-map.yaml missing"
        out.append(entry)
    return out


def list_transformations(schema_dir: Path) -> list[dict[str, Any]]:
    """All Transformation specifications under ``<schema_dir>/transformations/``.

    Only directories matching ``<source>__to__<target>`` are listed. A missing
    or unparsable map is reported honestly (``has_map: false`` / ``error``) —
    the listing stays usable for the directories that do parse.
    """
    if _core_list_transformations is not None:
        return _core_list_transformations(schema_dir)
    return _fallback_list_transformations(schema_dir)
