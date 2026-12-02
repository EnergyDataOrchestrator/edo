#!/usr/bin/env python
"""verify_dataset_fields.py — equivalence harness for the answers__to__madmp
dataset-fields slice (CF2-013-T01-S01).

Acceptance: the linkml-map dataset derivations (DatasetDescription, DatasetQa,
DatasetTitle, DatasetIdentifier, DataAccess, DistributionFormat, PidSystem,
LicenseRef, LicenseStartDate, DatasetIssued, Keyword, DatasetLanguage,
PersonalData, SensitiveData, PreservationStatement, SecurityAndPrivacy,
DatasetType) plus the documented driver assembly must reproduce the bespoke
``MaDMPRenderer.get_dataset`` document on the shared fixtures.

Django-free (parent .venv):
  * bespoke side: madmp-exporter ``renderer.py`` + ``tests/fakes.py``
    (FakeExport provider + FakeProject) + the bundled
    ``madmp-export.mapping.yaml``
  * linkml side: the ``map.linkml-map.yaml`` in this folder, executed by the
    linkml-map ObjectTransformer with explicit class_derivation pickers, plus
    a driver-emulation assembly step clearly labelled T01-S02 prototype:
    unanswered-row filtering, CV translations, yes/no/unknown coercion,
    items/value-list joins, date normalisation, during/after distribution
    placement and the derived after data_access.

Ground truth: testing/rdmo/project-measurement-02/ground-truth-answers.json
+ synthetic rows for every field the seed leaves unanswered (QA, publication
date, personal/sensitive data, preservation purpose, access authentication,
type, dataset_identifier, keywords, dataset language, pids/system).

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

SET_ATTR = "project/dataset/id"


def row(attribute, text=None, value=None, option=None, set_index=0,
        collection_index=0):
    return {"attribute": attribute, "set_prefix": "", "set_index": set_index,
            "collection_index": collection_index, "text": text, "value": value,
            "unit": None, "option": option}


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
    return next(c for c in tr.specification.class_derivations or []
                if getattr(c, "name", None) == name)


def synthetic_rows() -> list[dict]:
    """Every dataset field the seed leaves unanswered, answered synthetically."""
    return [
        row("project/dataset/quality_assurance",
            "- automated plausibility checks\n- manual spot checks"),
        row("project/dataset/dataset_identifier", "10.5445/IR/1000162908"),
        row("project/dataset/pids/system", None, option="pid_types/123"),
        row("project/dataset/data_publication_date", "2023-03-13"),
        row("project/research_question/keywords", "photovoltaics"),
        row("project/research_question/keywords", "active power", set_index=0,
            collection_index=1),
        row("project/dataset/language", None, option="lang_options/de"),
        row("project/dataset/sensitive_data/personal_data_yesno/yesno", "0"),
        row("project/dataset/sensitive_data/personal_data/bdsg_3_9", "1"),
        row("project/dataset/preservation/purpose", None,
            value="Long-term archiving at KIT", collection_index=0),
        row("project/dataset/preservation/purpose", None,
            value="Reuse by third parties", collection_index=1),
        row("project/dataset/preservation/access_authentication",
            "Credentials required"),
        row("project/dataset/type", "Experimental data"),
        row("project/dataset/metadata/standards", "DataCite",
            collection_index=0),
        row("project/dataset/metadata/standards", "ISO 8601",
            collection_index=1),
    ]


def yes_no_unknown(raw: str | None) -> str:
    """Driver semantics: renderer.get_bool + yes_no_unknown."""
    if raw is None:
        return "unknown"
    return "yes" if raw.strip() in ("1", "true", "True", "yes") else "no"


def split_items(raw: str | None) -> list[str]:
    """Driver semantics: renderer._split_items."""
    if not raw:
        return []
    items = []
    for line in str(raw).splitlines():
        line = line.strip()
        if line.startswith("-"):
            line = line[1:].strip()
        if line:
            items.append(line)
    return items


def assemble_dataset(tr: ObjectTransformer, rows: list[dict], set_text: str,
                     mapping: dict) -> dict:
    """T01-S02 prototype: map every row through its derivation, then apply the
    documented driver assembly to build one maDMP dataset dict."""
    options = mapping.get("options", {})
    values: dict[str, list[dict]] = {}
    cd_cache: dict[str, object] = {}

    def mapped(r: dict, name: str) -> dict:
        cd = cd_cache.setdefault(name, derivation(tr, name))
        src = {k: r.get(k) for k in ("attribute", "set_prefix", "set_index",
                                     "collection_index", "text", "value",
                                     "unit", "option")}
        return tr.map_object(src, source_type="AnswerRow", class_derivation=cd)

    def first(name: str, slot: str, attr: str | None = None):
        for r in rows:
            if attr and r["attribute"] != attr:
                continue
            obj = mapped(r, name)
            if obj.get(slot) is not None:
                return obj[slot]
        return None

    def collect(name: str, slot: str, attr: str):
        out = []
        for r in rows:
            if r["attribute"] == attr:
                obj = mapped(r, name)
                if obj.get(slot) is not None:
                    out.append(obj[slot])
        return out

    ds: dict = {}

    # data_quality_assurance: derivation emits raw text, driver splits items
    qa_raw = first("DatasetQa", "raw")
    qa_items = split_items(qa_raw)
    if qa_items:
        ds["data_quality_assurance"] = qa_items

    description = first("DatasetDescription", "description")
    if description:
        ds["description"] = description

    # dataset_id: explicit identifier, else the set text with type other
    ident = first("DatasetIdentifier", "identifier")
    if ident:
        ds["dataset_id"] = {"identifier": ident, "type": "other"}
    elif set_text:
        ds["dataset_id"] = {"identifier": set_text, "type": "other"}

    # ---- during distribution ----
    during: dict = {"title": "Storage during the project"}
    access_url = first("AccessUrl", "access_url", "project/dataset/storage/uri")
    if access_url:
        during["access_url"] = access_url
    da_option = first("DataAccess", "option")
    da_cv = options.get("data_access_options", {}).get(da_option) if da_option else None
    if da_cv:
        during["data_access"] = da_cv
    fmt = collect("DistributionFormat", "format", "project/dataset/format")
    if fmt:
        during["format"] = fmt
    host_title = first("Host", "title", "project/dataset/storage/type")
    if host_title:
        during["host"] = {"title": host_title}
    if len(during) > 1:
        ds["distribution"] = [during]

    # ---- after distribution ----
    after: dict = {"title": "Preservation after the project",
                   "data_access": "open" if during.get("data_access") == "open"
                   else "closed"}
    cert = first("Host", "title", "project/dataset/preservation/repository") \
        or first("Host", "title", "project/dataset/sharing/repository")
    if cert:
        after["host"] = {"title": cert}
    pid_option = first("PidSystem", "option")
    pid_cv = options.get("pid_system_options", {}).get(pid_option) if pid_option else None
    if pid_cv:
        after["pid_system"] = pid_cv  # bespoke wire form is the scalar; the
        # target slot is multivalued - the T01-S02 adapter decides the form
    access_url_after = first("AccessUrl", "access_url", "project/dataset/uri")
    if access_url_after:
        after["access_url"] = access_url_after
    lic_option = first("LicenseRef", "option")
    lic_cv = options.get("license_ref_options", {}).get(lic_option) if lic_option else None
    if lic_cv:
        after["license_ref"] = lic_cv
        start = first("LicenseStartDate", "start_date")
        if start:
            after["license_start_date"] = start
    if len(after) > 2:
        ds.setdefault("distribution", []).append(after)

    metadata = collect("MetadataStandard", "standard",
                       "project/dataset/metadata/standards")
    if metadata:
        # the DRIVER owns the maDMP wire form: metadata_standard_id
        # (CF1-009-T03 #22) — T01-S02 corrected the prototype's 'standard'
        # key, which no fixture exercised before
        ds["metadata"] = [{"metadata_standard_id": m} for m in metadata]

    issued = first("DatasetIssued", "issued")
    if issued:
        ds["issued"] = dt.date.fromisoformat(str(issued)[:10])

    keywords = collect("Keyword", "keyword", "project/research_question/keywords")
    if keywords:
        ds["keyword"] = keywords

    lang_option = first("DatasetLanguage", "option")
    lang_cv = options.get("language_options", {}).get(lang_option) if lang_option else None
    if lang_cv:
        ds["language"] = lang_cv

    ds["personal_data"] = yes_no_unknown(first("PersonalData", "raw"))
    ds["sensitive_data"] = yes_no_unknown(first("SensitiveData", "raw"))

    purpose_values = [obj.get("raw") for r in rows
                      if r["attribute"] == "project/dataset/preservation/purpose"
                      for obj in [mapped(r, "PreservationStatement")]
                      if obj.get("raw") is not None]
    if purpose_values:
        ds["preservation_statement"] = "; ".join(str(v) for v in purpose_values)

    sp_title = first("SecurityAndPrivacy", "title", )
    sp_desc = first("SecurityAndPrivacy", "description")
    if sp_desc is not None:
        ds["security_and_privacy"] = [{"title": sp_title, "description": sp_desc}]

    ds_type = first("DatasetType", "type")
    if ds_type:
        ds["type"] = ds_type

    ds["title"] = set_text or "Dataset #1"
    return ds


def compare(bespoke: dict, linkml: dict, path: str, problems: list[str]) -> None:
    """Field-by-field comparison; the EDO subset flattens the bespoke
    license list into license_ref/license_start_date on the distribution."""
    keys = set(bespoke) | set(linkml)
    for k in sorted(keys):
        b, l = bespoke.get(k), linkml.get(k)
        if k == "distribution":
            bd = {d["title"]: d for d in (b or [])}
            ld = {d["title"]: d for d in (l or [])}
            for title in sorted(set(bd) | set(ld)):
                bd2 = dict(bd.get(title) or {})
                ld2 = dict(ld.get(title) or {})
                if "license" in bd2:  # flatten bespoke license list
                    lic = (bd2.pop("license") or [{}])[0]
                    bd2["license_ref"] = lic.get("license_ref")
                    bd2["license_start_date"] = lic.get("start_date")
                compare(bd2, ld2, f"{path}.distribution[{title}]", problems)
            continue
        if isinstance(b, dict) and isinstance(l, dict):
            compare(b, l, f"{path}.{k}", problems)
            continue
        if isinstance(b, list) and isinstance(l, list) and k in (
                "data_quality_assurance", "format", "keyword",
                "security_and_privacy", "metadata"):
            if b != l:
                problems.append(f"{path}.{k}: bespoke={b!r} linkml={l!r}")
            continue
        if k in ("issued",):
            b = b.isoformat() if hasattr(b, "isoformat") else b
            l = l.isoformat() if hasattr(l, "isoformat") else l
        if b != l:
            problems.append(f"{path}.{k}: bespoke={b!r} linkml={l!r}")


def main() -> int:
    mapping = load_mapping()
    gt = json.loads(GROUND_TRUTH.read_text())
    gt = gt["answers"] if isinstance(gt, dict) else gt
    rows = gt + synthetic_rows()
    problems: list[str] = []

    # 1. full-document equivalence on the enriched seed (bespoke vs the
    #    linkml derivations + documented driver assembly)
    provider = FakeExport(rows)
    bespoke_dmp = MaDMPRenderer(mapping, provider).get_dmp()
    bespoke_ds = bespoke_dmp["dataset"][0]

    tr = linkml_transformer()
    set_text = next(r["text"] for r in rows if r["attribute"] == SET_ATTR)
    linkml_ds = assemble_dataset(tr, rows, set_text, mapping)

    compare(bespoke_ds, linkml_ds, "dataset", problems)

    # 2. seed-only regression: with the ground truth alone, the assembled
    #    dataset must equal the bespoke one (no synthetic help)
    set_text_gt = next(r["text"] for r in gt if r["attribute"] == SET_ATTR)
    bespoke_seed = MaDMPRenderer(mapping, FakeExport(gt)).get_dmp()["dataset"][0]
    linkml_seed = assemble_dataset(tr, gt, set_text_gt, mapping)
    compare(bespoke_seed, linkml_seed, "dataset[seed]", problems)

    n_synth = len(synthetic_rows())
    print(f"rows: ground truth {len(gt)} + synthetic {n_synth}; "
          f"bespoke dataset fields={len(bespoke_ds)} linkml={len(linkml_ds)}")

    if problems:
        print("\nFAIL — deviations:")
        for p in problems:
            print("  -", p)
        return 1
    print("\nPASS — dataset derivations + documented driver assembly reproduce "
          "bespoke get_dataset on the enriched seed AND on the seed alone "
          "(license flattened to license_ref/license_start_date, EDO subset).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
