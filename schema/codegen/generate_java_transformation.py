#!/usr/bin/env python3
"""Generate a Java transformation class from a procedural plan (REF-012).

The generator reads a ``map.java-class.yaml`` descriptor plus its structured
``plan.yaml`` and renders the Java class through a Jinja2 template.  It is
generic over descriptors of the same grammar; the concrete ORCID →
regimo instance lives in ``schema/transformations/orcid__to__regimo/``.

Validation is loud and schema-driven (LinkML ``SchemaView``):

* the descriptor declares ``kind: java-class`` and all required artifact keys;
* ``source_class`` / ``target_class`` exist in their LinkML schemas;
* every plan path traverses declared source slots (hyphenated wire slot names
  included; ``*`` wildcards must sit on multivalued slots);
* the target regimo slots (``Person.name``/``identifier``/``affiliated_with``,
  ``Organization.name``/``identifier``, ``Identifier.identifier_value``/
  ``identifier_type``) exist and the ``orcid``/``ror`` enum values are
  permissible in ``IdentifierTypeEnum``.

Generation is deterministic: the template receives precomputed Java literals
and file sha256 provenance — no timestamps, no environment-dependent data.
``--check`` exits non-zero when the checked-in Java source drifts from the
plan/template/schemas.

Usage (from the repo root)::

    .venv/bin/python schema/codegen/generate_java_transformation.py
    .venv/bin/python schema/codegen/generate_java_transformation.py --check
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DEFAULT_DESCRIPTOR = (
    REPO / "schema" / "transformations" / "orcid__to__regimo"
    / "map.java-class.yaml"
)

#: keys the generator requires on a java-class descriptor
REQUIRED_DESCRIPTOR_KEYS = (
    "id", "kind", "title", "source_schema", "target_schema",
    "source_class", "target_class", "java_class", "java_source",
    "plan", "template", "generator",
)

#: target regimo slots the generated class emits (validated in the schema)
TARGET_SLOTS: Dict[str, Sequence[str]] = {
    "Person": ("name", "identifier", "affiliated_with"),
    "Organization": ("name", "identifier"),
    "Identifier": ("identifier_value", "identifier_type"),
}

#: enum carrying the identifier type CV (must permit orcid + ror)
IDENTIFIER_TYPE_ENUM = "IdentifierTypeEnum"


class GenerationError(RuntimeError):
    """Loud generator error — nothing is written on failure."""


# -- small helpers ------------------------------------------------------------

def _yaml() -> Any:
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover - environment guard
        raise GenerationError(
            "the Java transformation generator needs PyYAML") from exc
    return yaml


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    """Repo-relative posix label (absolute fallback) — deterministic."""
    try:
        return path.resolve().relative_to(REPO).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def _java_string(value: str) -> str:
    """Render a Java string literal (deterministic escaping)."""
    escaped: List[str] = []
    for ch in str(value):
        if ch == "\\":
            escaped.append("\\\\")
        elif ch == '"':
            escaped.append('\\"')
        elif ch == "\n":
            escaped.append("\\n")
        elif ch == "\r":
            escaped.append("\\r")
        elif ch == "\t":
            escaped.append("\\t")
        elif ord(ch) < 0x20:
            escaped.append(f"\\u{ord(ch):04x}")
        else:
            escaped.append(ch)
    return '"' + "".join(escaped) + '"'


def _java_string_list(values: Sequence[str]) -> str:
    if not values:
        return "List.of()"
    return "List.of(" + ", ".join(_java_string(v) for v in values) + ")"


def _load_yaml(path: Path, label: str) -> Any:
    yaml = _yaml()
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise GenerationError(f"cannot read {label} {path}: {exc}") from exc


def _mapping(data: Any, label: str, path: Path) -> Dict[str, Any]:
    if not isinstance(data, dict):
        raise GenerationError(
            f"{label} {path} must be a YAML mapping, got "
            f"{type(data).__name__}")
    return data


def _resolve(base: Path, raw: Any, label: str) -> Path:
    if not isinstance(raw, str) or not raw.strip():
        raise GenerationError(f"{label} must be a non-empty path string")
    path = Path(raw.strip()).expanduser()
    if not path.is_absolute():
        path = base / path
    resolved = path.resolve()
    if not resolved.is_file():
        raise GenerationError(
            f"{label} {raw!r} does not resolve to an existing file "
            f"(looked at {resolved})")
    return resolved


# -- schema validation --------------------------------------------------------

def _schema_view(path: Path, label: str) -> Any:
    try:
        from linkml_runtime import SchemaView
    except ImportError as exc:  # pragma: no cover - environment guard
        raise GenerationError(
            "the Java transformation generator needs linkml-runtime "
            "(SchemaView) for schema validation") from exc
    try:
        return SchemaView(str(path))
    except Exception as exc:
        raise GenerationError(
            f"cannot load {label} schema {path}: {exc}") from exc


def _require_class(sv: Any, name: str, label: str, schema_label: str) -> None:
    if sv.get_class(name) is None:
        available = sorted(sv.all_classes())
        raise GenerationError(
            f"{schema_label} schema has no class {name!r} "
            f"(available: {', '.join(available)})")


def _induced_slots(sv: Any, class_name: str) -> Dict[str, Any]:
    return {slot.name: slot for slot in sv.class_induced_slots(class_name)}


def _walk_class_path(
    sv: Any,
    root_class: str,
    path: Sequence[str],
    label: str,
    schema_label: str,
) -> str | None:
    """Validate ``path`` against the schema; return the final class or None.

    ``*`` wildcards stay on the current class (the preceding slot must be
    multivalued).  Raises :class:`GenerationError` when any element is not a
    declared slot of the current class.
    """
    if (not isinstance(path, (list, tuple)) or not path
            or not all(isinstance(part, str) and part.strip()
                       for part in path)):
        raise GenerationError(
            f"{label}: path must be a non-empty list of non-empty strings")
    current: str | None = root_class
    for index, part in enumerate(path):
        is_wildcard = part == "*"
        if is_wildcard:
            continue
        if current is None:
            raise GenerationError(
                f"{label}: path element {part!r} follows a non-class range "
                f"(path {'.'.join(path)})")
        slots = _induced_slots(sv, current)
        slot = slots.get(part)
        if slot is None:
            raise GenerationError(
                f"{label}: {schema_label} class {current} has no slot "
                f"{part!r} (path {'.'.join(path)}); declared slots: "
                f"{', '.join(sorted(slots))}")
        if index + 1 < len(path) and path[index + 1] == "*" \
                and not slot.multivalued:
            raise GenerationError(
                f"{label}: wildcard follows single-valued slot {part!r} "
                f"on {schema_label} class {current}")
        slot_range = slot.range
        current = slot_range if slot_range in sv.all_classes() else None
    return current


def _validate_source_paths(
    sv: Any, source_class: str, plan: Dict[str, Any]
) -> Dict[str, str | None]:
    schema_label = "source"
    final: Dict[str, str | None] = {}

    identifier = _mapping(plan.get("identifier"), "plan.identifier", Path("."))
    final["identifier"] = _walk_class_path(
        sv, source_class, identifier.get("path"),
        "plan.identifier.path", schema_label)

    name = _mapping(plan.get("name"), "plan.name", Path("."))
    for key in ("preferred_path", "given_path", "family_path"):
        _walk_class_path(sv, source_class, name.get(key),
                         f"plan.name.{key}", schema_label)

    affiliation = _mapping(
        plan.get("affiliation"), "plan.affiliation", Path("."))
    employment_class = _walk_class_path(
        sv, source_class, affiliation.get("path"),
        "plan.affiliation.path", schema_label)
    if employment_class is None:
        raise GenerationError(
            "plan.affiliation.path must end on a class (the employment "
            "summary), not a scalar slot")
    organization_key = affiliation.get("organization_key")
    name_key = affiliation.get("name_key")
    _walk_class_path(
        sv, employment_class, [organization_key, name_key],
        "plan.affiliation organization/name keys", schema_label)
    ror = _mapping(
        affiliation.get("ror"), "plan.affiliation.ror", Path("."))
    _walk_class_path(
        sv, employment_class,
        [organization_key, ror.get("disambiguated_key"),
         ror.get("identifier_key")],
        "plan.affiliation.ror identifier path", schema_label)
    _walk_class_path(
        sv, employment_class,
        [organization_key, ror.get("disambiguated_key"), ror.get("source_key")],
        "plan.affiliation.ror source path", schema_label)
    return final


def _validate_target_schema(sv: Any, target_class: str) -> None:
    schema_label = "target"
    _require_class(sv, target_class, "target_class", schema_label)
    for class_name, slots in TARGET_SLOTS.items():
        _require_class(sv, class_name, "target slot holder", schema_label)
        induced = _induced_slots(sv, class_name)
        missing = [slot for slot in slots if slot not in induced]
        if missing:
            raise GenerationError(
                f"target schema class {class_name} is missing required "
                f"slot(s): {', '.join(missing)}")
    enums = sv.all_enums()
    enum_def = enums.get(IDENTIFIER_TYPE_ENUM)
    if enum_def is None:
        raise GenerationError(
            f"target schema has no enum {IDENTIFIER_TYPE_ENUM!r}")
    permissible = enum_def.permissible_values or {}
    for value in ("orcid", "ror"):
        if value not in permissible:
            raise GenerationError(
                f"target schema enum {IDENTIFIER_TYPE_ENUM} has no "
                f"permissible value {value!r}")
    identifier_type_range = _induced_slots(sv, "Identifier")[
        "identifier_type"].range
    if identifier_type_range != IDENTIFIER_TYPE_ENUM:
        raise GenerationError(
            f"target schema slot Identifier.identifier_type range is "
            f"{identifier_type_range!r}, expected {IDENTIFIER_TYPE_ENUM!r}")


# -- plan validation ----------------------------------------------------------

def _require_str(mapping: Dict[str, Any], key: str, label: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise GenerationError(f"{label}.{key} must be a non-empty string")
    return value


def _require_path(mapping: Dict[str, Any], key: str, label: str) -> List[str]:
    value = mapping.get(key)
    if (not isinstance(value, list) or not value
            or not all(isinstance(part, str) and part for part in value)):
        raise GenerationError(
            f"{label}.{key} must be a non-empty list of non-empty strings")
    return value


def _load_plan(plan_path: Path, descriptor: Dict[str, Any]) -> Dict[str, Any]:
    plan = _mapping(_load_yaml(plan_path, "plan"), "plan", plan_path)
    if plan.get("plan_version") != 1:
        raise GenerationError(
            f"plan {plan_path}: unsupported plan_version "
            f"{plan.get('plan_version')!r} (expected 1)")
    _require_str(plan, "id", "plan")
    source_class = _require_str(plan, "source_class", "plan")
    target_class = _require_str(plan, "target_class", "plan")
    if source_class != descriptor["source_class"]:
        raise GenerationError(
            f"plan {plan_path}: source_class {source_class!r} does not match "
            f"descriptor source_class {descriptor['source_class']!r}")
    if target_class != descriptor["target_class"]:
        raise GenerationError(
            f"plan {plan_path}: target_class {target_class!r} does not match "
            f"descriptor target_class {descriptor['target_class']!r}")

    identifier = _mapping(
        plan.get("identifier"), "plan.identifier", plan_path)
    for key in ("rule_id", "identifier_type", "missing_error"):
        _require_str(identifier, key, "plan.identifier")
    _require_path(identifier, "path", "plan.identifier")

    name = _mapping(plan.get("name"), "plan.name", plan_path)
    for key in ("rule_id", "missing_error_rule_id", "missing_error"):
        _require_str(name, key, "plan.name")
    join_with = name.get("join_with")
    if not isinstance(join_with, str) or join_with == "":
        raise GenerationError(
            "plan.name.join_with must be a non-empty string")
    for key in ("preferred_path", "given_path", "family_path"):
        _require_path(name, key, "plan.name")

    affiliation = _mapping(
        plan.get("affiliation"), "plan.affiliation", plan_path)
    for key in ("rule_id", "organization_key", "name_key"):
        _require_str(affiliation, key, "plan.affiliation")
    _require_path(affiliation, "path", "plan.affiliation")
    if affiliation.get("first_with_name") is not True:
        raise GenerationError(
            "plan.affiliation.first_with_name must be true (the generated "
            "Java class implements first-named-employment selection)")

    ror = _mapping(
        affiliation.get("ror"), "plan.affiliation.ror", plan_path)
    for key in ("rule_id", "drop_rule_id", "disambiguated_key",
                "identifier_key", "source_key", "source_value",
                "identifier_marker", "pattern", "identifier_type"):
        _require_str(ror, key, f"plan.affiliation.ror")
    prefixes = ror.get("prefixes")
    if (not isinstance(prefixes, list) or not prefixes
            or not all(isinstance(prefix, str) and prefix
                       for prefix in prefixes)):
        raise GenerationError(
            "plan.affiliation.ror.prefixes must be a non-empty list of "
            "non-empty strings")

    if identifier["identifier_type"] not in ("orcid", "ror"):
        raise GenerationError(
            f"plan.identifier.identifier_type {identifier['identifier_type']!r} "
            f"is not a validated regimo IdentifierTypeEnum value")
    if ror["identifier_type"] not in ("orcid", "ror"):
        raise GenerationError(
            f"plan.affiliation.ror.identifier_type "
            f"{ror['identifier_type']!r} is not a validated regimo "
            f"IdentifierTypeEnum value")
    return plan


# -- rendering ----------------------------------------------------------------

def _render(
    descriptor_path: Path,
    descriptor: Dict[str, Any],
    plan: Dict[str, Any],
    *,
    plan_path: Path,
    template_path: Path,
    source_schema: Path,
    target_schema: Path,
) -> str:
    source_sv = _schema_view(source_schema, "source")
    target_sv = _schema_view(target_schema, "target")

    source_class = _require_str(descriptor, "source_class", "descriptor")
    target_class = _require_str(descriptor, "target_class", "descriptor")
    _require_class(source_sv, source_class, "source_class", "source")
    _validate_source_paths(source_sv, source_class, plan)
    _validate_target_schema(target_sv, target_class)

    java_class = str(descriptor["java_class"]).strip()
    if "." not in java_class:
        raise GenerationError(
            f"descriptor java_class {java_class!r} must be a fully-qualified "
            f"class name")
    java_package, class_name = java_class.rsplit(".", 1)
    if not java_package.replace(".", "").replace("_", "").isalnum() \
            or not class_name.isalnum() or not class_name[0].isupper():
        raise GenerationError(
            f"descriptor java_class {java_class!r} is not a valid "
            f"fully-qualified Java class name")

    identifier = plan["identifier"]
    name = plan["name"]
    affiliation = plan["affiliation"]
    ror = affiliation["ror"]

    source_id = str(getattr(source_sv.schema, "id", "") or "")
    target_id = str(getattr(target_sv.schema, "id", "") or "")

    context: Dict[str, Any] = {
        "generator_label": _rel(Path(__file__)),
        "descriptor_label": _rel(descriptor_path),
        "plan_label": _rel(plan_path),
        "plan_sha": _sha256(plan_path),
        "source_schema_label": _rel(source_schema),
        "source_schema_id": source_id,
        "source_schema_sha": _sha256(source_schema),
        "target_schema_label": _rel(target_schema),
        "target_schema_id": target_id,
        "target_schema_sha": _sha256(target_schema),
        "map_id": str(descriptor["id"]),
        "map_id_expr": _java_string(str(descriptor["id"])),
        "map_title": str(descriptor.get("title") or descriptor["id"]),
        "source_class": source_class,
        "source_class_expr": _java_string(source_class),
        "target_class": target_class,
        "target_class_expr": _java_string(target_class),
        "java_package": java_package,
        "java_class_name": class_name,
        "identifier_path_expr": _java_string_list(identifier["path"]),
        "identifier_type_expr": _java_string(identifier["identifier_type"]),
        "identifier_missing_error_expr": _java_string(
            identifier["missing_error"]),
        "name_preferred_path_expr": _java_string_list(name["preferred_path"]),
        "name_given_path_expr": _java_string_list(name["given_path"]),
        "name_family_path_expr": _java_string_list(name["family_path"]),
        "name_join_with_expr": _java_string(name["join_with"]),
        "name_missing_error_expr": _java_string(name["missing_error"]),
        "affiliation_path_expr": _java_string_list(affiliation["path"]),
        "organization_key_expr": _java_string(affiliation["organization_key"]),
        "organization_name_key_expr": _java_string(affiliation["name_key"]),
        "ror_disambiguated_key_expr": _java_string(ror["disambiguated_key"]),
        "ror_identifier_key_expr": _java_string(ror["identifier_key"]),
        "ror_source_key_expr": _java_string(ror["source_key"]),
        "ror_source_value_expr": _java_string(ror["source_value"]),
        "ror_identifier_marker_expr": _java_string(ror["identifier_marker"]),
        "ror_prefixes_expr": _java_string_list(ror["prefixes"]),
        "ror_pattern_expr": _java_string(ror["pattern"]),
        "ror_identifier_type_expr": _java_string(ror["identifier_type"]),
        "name_slot_expr": _java_string(TARGET_SLOTS["Person"][0]),
        "identifier_slot_expr": _java_string(TARGET_SLOTS["Person"][1]),
        "affiliated_with_slot_expr": _java_string(TARGET_SLOTS["Person"][2]),
        "identifier_value_slot_expr": _java_string(TARGET_SLOTS["Identifier"][0]),
        "identifier_type_slot_expr": _java_string(TARGET_SLOTS["Identifier"][1]),
        "organization_name_slot_expr": _java_string(
            TARGET_SLOTS["Organization"][0]),
        "organization_identifier_slot_expr": _java_string(
            TARGET_SLOTS["Organization"][1]),
    }

    try:
        from jinja2 import Environment, FileSystemLoader, StrictUndefined
    except ImportError as exc:  # pragma: no cover - environment guard
        raise GenerationError(
            "the Java transformation generator needs Jinja2") from exc
    env = Environment(
        loader=FileSystemLoader(str(template_path.parent)),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    try:
        template = env.get_template(template_path.name)
        return template.render(**context)
    except Exception as exc:
        raise GenerationError(
            f"cannot render template {template_path}: {exc}") from exc


def _load_descriptor(descriptor_path: Path) -> Dict[str, Any]:
    descriptor = _mapping(
        _load_yaml(descriptor_path, "descriptor"), "descriptor",
        descriptor_path)
    missing = [key for key in REQUIRED_DESCRIPTOR_KEYS
               if descriptor.get(key) in (None, "")]
    if missing:
        raise GenerationError(
            f"descriptor {descriptor_path} is missing required key(s): "
            f"{', '.join(missing)}")
    if descriptor["kind"] != "java-class":
        raise GenerationError(
            f"descriptor {descriptor_path}: kind must be 'java-class', got "
            f"{descriptor['kind']!r}")
    return descriptor


def generate(descriptor_path: Path) -> tuple[Path, str]:
    """Validate and render one descriptor; return ``(output_path, source)``."""
    descriptor_path = Path(descriptor_path).resolve()
    descriptor = _load_descriptor(descriptor_path)
    base = descriptor_path.parent
    plan_path = _resolve(base, descriptor["plan"], "descriptor plan")
    template_path = _resolve(base, descriptor["template"],
                             "descriptor template")
    source_schema = _resolve(base, descriptor["source_schema"],
                             "descriptor source_schema")
    target_schema = _resolve(base, descriptor["target_schema"],
                             "descriptor target_schema")
    output_path = _resolve(base, descriptor["java_source"],
                           "descriptor java_source") \
        if Path(str(descriptor["java_source"]).replace("\\", "/")).is_absolute() \
        else (base / str(descriptor["java_source"])).resolve()
    plan = _load_plan(plan_path, descriptor)
    source = _render(
        descriptor_path, descriptor, plan,
        plan_path=plan_path, template_path=template_path,
        source_schema=source_schema, target_schema=target_schema)
    return output_path, source


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate a Java transformation class from a procedural "
                    "plan (REF-012).")
    parser.add_argument(
        "--descriptor", default=str(DEFAULT_DESCRIPTOR),
        help="path to map.java-class.yaml (default: ORCID → regimo)")
    parser.add_argument(
        "--check", action="store_true",
        help="do not write; fail when the checked-in Java source drifts")
    args = parser.parse_args(argv)

    try:
        output_path, source = generate(Path(args.descriptor))
        if args.check:
            if not output_path.is_file():
                print(
                    f"DRIFT: generated Java source is missing: {output_path}",
                    file=sys.stderr)
                return 1
            current = output_path.read_text(encoding="utf-8")
            if current != source:
                diff = difflib.unified_diff(
                    current.splitlines(keepends=True),
                    source.splitlines(keepends=True),
                    fromfile=f"{_rel(output_path)} (checked in)",
                    tofile=f"{_rel(output_path)} (generated)",
                )
                sys.stderr.write("".join(diff))
                print(
                    f"DRIFT: {_rel(output_path)} differs from the plan/template "
                    f"— regenerate with {_rel(Path(__file__))}",
                    file=sys.stderr)
                return 1
            print(f"OK: {_rel(output_path)} is up to date")
            return 0
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if output_path.is_file() and \
                output_path.read_text(encoding="utf-8") == source:
            print(f"unchanged: {_rel(output_path)}")
            return 0
        output_path.write_text(source, encoding="utf-8")
        print(f"generated: {_rel(output_path)}")
        return 0
    except GenerationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
