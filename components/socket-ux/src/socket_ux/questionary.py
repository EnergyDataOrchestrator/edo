"""Catalog variant listing for the Questionary Wizard (AMT3, Step 1 SelectVariant).

A *Catalog* is a Questionary in RDMO terms (glossary). The pigeon source model
ships one Catalog per variant under
``schema/source_models/pigeon/variants/<key>/xml/`` as the standard RDMO
export files (``catalog.xml``, ``sections.xml``, ``questions.xml``,
``options.xml``). This module parses those files with the standard library
only — no RDMO import — and reports exactly what the XML carries (titles,
section/question counts); nothing is inferred beyond it.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

_RDMO_NS = "https://github.com/rdmorganiser/rdmo-catalog"  # not used; files are namespace-free


def _lang_text(element: ET.Element | None, lang: str = "en") -> str:
    """Text content of the ``<title lang="…">`` child matching ``lang`` (first match)."""
    if element is None:
        return ""
    for child in element:
        if child.tag == "title" and child.get("lang") == lang:
            return (child.text or "").strip()
    return ""


def _first_text(element: ET.Element, tag: str) -> str:
    child = element.find(tag)
    return (child.text or "").strip() if child is not None else ""


def list_variants(schema_dir: Path) -> list[dict[str, Any]]:
    """All pigeon Catalog variants under ``<schema_dir>/source_models/pigeon/variants/``.

    Returns one entry per variant directory that carries a parsable
    ``xml/catalog.xml``: key, English title, section and question counts.
    A variant whose XML cannot be parsed is skipped with a warning entry in
    ``error`` — the wizard shows it as unavailable instead of crashing.
    """
    variants_root = schema_dir / "source_models" / "pigeon" / "variants"
    if not variants_root.is_dir():
        return []

    variants: list[dict[str, Any]] = []
    for variant_dir in sorted(p for p in variants_root.iterdir() if p.is_dir()):
        catalog_file = variant_dir / "xml" / "catalog.xml"
        sections_file = variant_dir / "xml" / "sections.xml"
        entry: dict[str, Any] = {"key": variant_dir.name, "title": "", "sections": 0, "questions": 0}
        if catalog_file.is_file():
            try:
                catalog = ET.parse(catalog_file).getroot()
            except ET.ParseError:
                entry["error"] = "catalog.xml is not parsable"
                variants.append(entry)
                continue
            cat = catalog.find("catalog")
            entry["title"] = _lang_text(cat, "en")
            entry["sections"] = len(cat.findall("sections/section")) if cat is not None else 0
        else:
            entry["error"] = "xml/catalog.xml missing"
        if sections_file.is_file():
            try:
                sections = ET.parse(sections_file).getroot()
                entry["questions"] = len(sections.findall(".//question"))
            except ET.ParseError:
                entry["error"] = entry.get("error") or "sections.xml is not parsable"
        variants.append(entry)
    return variants
