"""Tests for the Catalog variant listing (questionary.py) — tmp-dir fixtures."""

from __future__ import annotations

from pathlib import Path

from socket_ux import questionary


def _write_variant(root: Path, key: str, title: str, sections: list[str],
                   questions_per_section: int = 1) -> None:
    xml_dir = root / "source_models" / "pigeon" / "variants" / key / "xml"
    xml_dir.mkdir(parents=True)
    section_refs = "".join(
        f'<section dc:uri="urn:s:{s}" order="{i}"/>' for i, s in enumerate(sections))
    (xml_dir / "catalog.xml").write_text(f"""<?xml version="1.0"?>
<rdmo xmlns:dc="http://purl.org/dc/elements/1.1/">
  <catalog dc:uri="urn:c:{key}">
    <key>{key}</key>
    <title lang="en">{title}</title>
    <sections>{section_refs}</sections>
  </catalog>
</rdmo>""")
    pages = ""
    for s in sections:
        questions = "".join(
            f'<question dc:uri="urn:q:{s}-{i}" order="{i}"/>' for i in range(questions_per_section))
        pages += f"""<section dc:uri="urn:s:{s}"><key>{s}</key>
          <pages><page dc:uri="urn:p:{s}"><questions>{questions}</questions></page></pages>
        </section>"""
    (xml_dir / "sections.xml").write_text(f"""<?xml version="1.0"?>
<rdmo xmlns:dc="http://purl.org/dc/elements/1.1/">{pages}</rdmo>""")


def test_list_variants_counts_sections_and_questions(tmp_path):
    _write_variant(tmp_path, "kit", "KIT Publication Catalog",
                   ["pub_settings", "instruments"], questions_per_section=2)
    _write_variant(tmp_path, "oep", "OEP Catalog", ["oep_only"])

    variants = questionary.list_variants(tmp_path)
    by_key = {v["key"]: v for v in variants}
    assert by_key["kit"]["title"] == "KIT Publication Catalog"
    assert by_key["kit"]["sections"] == 2
    assert by_key["kit"]["questions"] == 4
    assert by_key["oep"]["questions"] == 1
    assert all("error" not in v for v in variants)


def test_list_variants_reports_variant_without_xml_as_error(tmp_path):
    _write_variant(tmp_path, "kit", "KIT Catalog", ["s"])
    (tmp_path / "source_models" / "pigeon" / "variants" / "empty").mkdir(parents=True)

    variants = questionary.list_variants(tmp_path)
    by_key = {v["key"]: v for v in variants}
    assert by_key["kit"]["title"] == "KIT Catalog"
    # an unparsable/missing variant stays listed but flagged — the wizard shows
    # it as unavailable instead of silently hiding it
    assert by_key["empty"].get("error") == "xml/catalog.xml missing"


def test_list_variants_missing_root_is_empty(tmp_path):
    assert questionary.list_variants(tmp_path) == []


def test_list_variants_reports_unparsable_xml(tmp_path):
    xml_dir = tmp_path / "source_models" / "pigeon" / "variants" / "broken" / "xml"
    xml_dir.mkdir(parents=True)
    (xml_dir / "catalog.xml").write_text("not xml <<<")
    variants = questionary.list_variants(tmp_path)
    assert variants == [{"key": "broken", "title": "", "sections": 0, "questions": 0,
                         "error": "catalog.xml is not parsable"}]
