#!/usr/bin/env python3
"""Generate a Java transformation class from a procedural plan (REF-013).

The generator reads a ``map.java-class.yaml`` descriptor plus its structured
``plan.yaml`` and renders the Java class through a Jinja2 template.  It is
generic over procedural plans: the plan is self-describing and declares its
own schema and validation contract, so this module carries no
invention-specific business logic, target slots, enum values or error texts.

Validation is loud and schema-driven (LinkML ``SchemaView``) and driven by the
plan's ``contract``:

* the descriptor declares ``kind: java-class`` and all required artifact keys;
* plan scalars/lists are non-empty, ``plan_version`` is supported and
  ``source_class`` / ``target_class`` match the descriptor;
* every ``contract.source_paths`` entry traverses declared source slots
  (``*`` wildcards must sit on multivalued slots; ``append_refs`` resolve
  scalar slot names from the plan and append them to the base path);
* every ``target_bindings`` class/slot and ``target_enums`` enum/permitted
  value/slot range exists in the target schema;
* ``contract.required_true`` literals are true and ``contract.enum_fields``
  values are permitted by their declared target enum.

Generation is deterministic: the template receives the plan, descriptor
metadata and file sha256 provenance — no timestamps, no environment-dependent
data.  ``--check`` exits non-zero when a checked-in Java source drifts from the
plan/template/schemas.

Usage (from the repo root)::

    .venv/bin/python schema/codegen/generate_java_transformation.py
    .venv/bin/python schema/codegen/generate_java_transformation.py --check
    .venv/bin/python schema/codegen/generate_java_transformation.py \\
        --descriptor schema/transformations/<source>__to__<target>/map.java-class.yaml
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
TRANSFORMATIONS_DIR = REPO / "schema" / "transformations"
DESCRIPTOR_FILENAME = "map.java-class.yaml"
DESCRIPTOR_GLOB = f"*/{DESCRIPTOR_FILENAME}"

#: keys the generator requires on a java-class descriptor
REQUIRED_DESCRIPTOR_KEYS = (
    "id", "kind", "title", "source_schema", "target_schema",
    "source_class", "target_class", "java_class", "java_source",
    "plan", "template", "generator",
)

#: plan metadata keys every procedural plan must declare
PLAN_METADATA_KEYS = ("id", "source_class", "target_class", "contract")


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


# -- plan contract validation --------------------------------------------------

def _resolve_ref(plan: Dict[str, Any], ref: str, label: str) -> Any:
    """Resolve a dotted key reference against the plan mapping."""
    if not isinstance(ref, str) or not ref.strip():
        raise GenerationError(f"{label} must be a non-empty dotted reference")
    current: Any = plan
    for part in ref.split("."):
        if not isinstance(current, dict) or part not in current:
            raise GenerationError(
                f"{label}: reference {ref!r} does not exist in the plan "
                f"(missing {part!r})")
        current = current[part]
    return current


def _require_path(value: Any, label: str) -> List[str]:
    if (not isinstance(value, list) or not value
            or not all(isinstance(part, str) and part.strip()
                       for part in value)):
        raise GenerationError(
            f"{label} must be a non-empty list of non-empty strings")
    return [str(part) for part in value]


def _iter_contract_source_paths(
    plan: Dict[str, Any], contract: Dict[str, Any]
):
    """Yield ``(label, full_path, must_end_on_class)`` from the contract."""
    entries = contract.get("source_paths")
    if not isinstance(entries, list) or not entries:
        raise GenerationError(
            "plan.contract.source_paths must be a non-empty list")
    for index, entry in enumerate(entries):
        entry_label = f"plan.contract.source_paths[{index}]"
        if not isinstance(entry, dict) or not entry:
            raise GenerationError(f"{entry_label} must be a non-empty mapping")
        ref = entry.get("ref")
        if not isinstance(ref, str) or not ref.strip():
            raise GenerationError(
                f"{entry_label}.ref must be a non-empty string")
        base_path = _require_path(
            _resolve_ref(plan, ref, f"{entry_label}.ref"),
            f"plan.{ref} (from {entry_label}.ref)")
        path = list(base_path)
        append_refs = entry.get("append_refs")
        if append_refs is not None:
            if not isinstance(append_refs, list) or not append_refs:
                raise GenerationError(
                    f"{entry_label}.append_refs must be a non-empty list")
            for append_index, append_ref in enumerate(append_refs):
                append_label = f"{entry_label}.append_refs[{append_index}]"
                if not isinstance(append_ref, str) or not append_ref.strip():
                    raise GenerationError(
                        f"{append_label} must be a non-empty string")
                value = _resolve_ref(plan, append_ref, append_label)
                if not isinstance(value, str) or not value.strip():
                    raise GenerationError(
                        f"{append_label} ({append_ref!r}) must resolve to a "
                        f"non-empty string")
                path.append(value)
        must_end_on_class = entry.get("must_end_on_class", False)
        if not isinstance(must_end_on_class, bool):
            raise GenerationError(
                f"{entry_label}.must_end_on_class must be a boolean")
        explicit_label = entry.get("label")
        if explicit_label is not None and (
                not isinstance(explicit_label, str)
                or not explicit_label.strip()):
            raise GenerationError(
                f"{entry_label}.label must be a non-empty string")
        if explicit_label:
            label = explicit_label
        elif append_refs:
            label = f"plan.{ref} + " + ", ".join(append_refs)
        else:
            label = f"plan.{ref}"
        yield label, path, must_end_on_class


def _validate_source_paths(
    sv: Any, source_class: str, plan: Dict[str, Any],
    contract: Dict[str, Any]
) -> None:
    for label, path, must_end_on_class in _iter_contract_source_paths(
            plan, contract):
        final_class = _walk_class_path(sv, source_class, path, label, "source")
        if must_end_on_class and final_class is None:
            raise GenerationError(
                f"{label}: path must end on a class, not a scalar slot")


def _validate_target_bindings(
    sv: Any, target_class: str, plan: Dict[str, Any]
) -> None:
    schema_label = "target"
    _require_class(sv, target_class, "target_class", schema_label)
    bindings = plan.get("target_bindings")
    if not isinstance(bindings, dict) or not bindings:
        raise GenerationError(
            "plan.target_bindings must be a non-empty mapping "
            "class -> role -> slot")
    for class_name, roles in bindings.items():
        if not isinstance(roles, dict) or not roles:
            raise GenerationError(
                f"plan.target_bindings.{class_name} must be a non-empty "
                f"mapping role -> slot")
        _require_class(
            sv, class_name,
            f"plan.target_bindings.{class_name}", schema_label)
        induced = _induced_slots(sv, class_name)
        for role, slot_name in roles.items():
            if not isinstance(slot_name, str) or not slot_name.strip():
                raise GenerationError(
                    f"plan.target_bindings.{class_name}.{role} must be a "
                    f"non-empty slot name")
            if slot_name not in induced:
                raise GenerationError(
                    f"target schema class {class_name} has no slot "
                    f"{slot_name!r} (plan.target_bindings.{class_name}.{role}); "
                    f"declared slots: {', '.join(sorted(induced))}")


def _validate_target_enums(sv: Any, plan: Dict[str, Any]) -> Dict[str, set]:
    """Validate plan.target_enums against the target schema; return permitted."""
    enums_spec = plan.get("target_enums")
    if enums_spec is None:
        return {}
    if not isinstance(enums_spec, dict) or not enums_spec:
        raise GenerationError("plan.target_enums must be a non-empty mapping")
    enums = sv.all_enums()
    permitted_by_enum: Dict[str, set] = {}
    for enum_name, spec in enums_spec.items():
        label = f"plan.target_enums.{enum_name}"
        if not isinstance(spec, dict) or not spec:
            raise GenerationError(f"{label} must be a non-empty mapping")
        enum_def = enums.get(enum_name)
        if enum_def is None:
            raise GenerationError(
                f"target schema has no enum {enum_name!r} ({label})")
        permitted = spec.get("permitted")
        if (not isinstance(permitted, list) or not permitted
                or not all(isinstance(value, str) and value
                           for value in permitted)):
            raise GenerationError(
                f"{label}.permitted must be a non-empty list of non-empty "
                f"strings")
        permissible_values = enum_def.permissible_values or {}
        for value in permitted:
            if value not in permissible_values:
                raise GenerationError(
                    f"target schema enum {enum_name} has no permissible value "
                    f"{value!r} ({label}.permitted)")
        slot_spec = spec.get("slot")
        if slot_spec is not None:
            if not isinstance(slot_spec, dict) or not slot_spec:
                raise GenerationError(
                    f"{label}.slot must be a non-empty mapping")
            slot_class = slot_spec.get("class")
            slot_name = slot_spec.get("slot")
            if not isinstance(slot_class, str) or not slot_class.strip():
                raise GenerationError(
                    f"{label}.slot.class must be a non-empty string")
            if not isinstance(slot_name, str) or not slot_name.strip():
                raise GenerationError(
                    f"{label}.slot.slot must be a non-empty string")
            _require_class(sv, slot_class, f"{label}.slot.class", "target")
            induced = _induced_slots(sv, slot_class)
            if slot_name not in induced:
                raise GenerationError(
                    f"target schema class {slot_class} has no slot "
                    f"{slot_name!r} ({label}.slot); declared slots: "
                    f"{', '.join(sorted(induced))}")
            slot_range = induced[slot_name].range
            if slot_range != enum_name:
                raise GenerationError(
                    f"target schema slot {slot_class}.{slot_name} range is "
                    f"{slot_range!r}, expected {enum_name!r} ({label}.slot)")
        permitted_by_enum[enum_name] = set(permitted)
    return permitted_by_enum


def _validate_contract_checks(
    plan: Dict[str, Any], contract: Dict[str, Any],
    permitted_by_enum: Dict[str, set]
) -> None:
    required_true = contract.get("required_true")
    if required_true is not None:
        if not isinstance(required_true, list):
            raise GenerationError(
                "plan.contract.required_true must be a list")
        for index, ref in enumerate(required_true):
            label = f"plan.contract.required_true[{index}]"
            if not isinstance(ref, str) or not ref.strip():
                raise GenerationError(f"{label} must be a non-empty reference")
            value = _resolve_ref(plan, ref, label)
            if value is not True:
                raise GenerationError(
                    f"plan.{ref} must be true (got {value!r} from {label})")
    enum_fields = contract.get("enum_fields")
    if enum_fields is not None:
        if not isinstance(enum_fields, dict):
            raise GenerationError(
                "plan.contract.enum_fields must be a mapping field -> enum")
        for field_ref, enum_name in enum_fields.items():
            label = f"plan.contract.enum_fields.{field_ref}"
            if not isinstance(field_ref, str) or not field_ref.strip():
                raise GenerationError(
                    "plan.contract.enum_fields keys must be non-empty "
                    "references")
            if not isinstance(enum_name, str) or not enum_name.strip():
                raise GenerationError(
                    f"{label} must be a non-empty enum name")
            if enum_name not in permitted_by_enum:
                raise GenerationError(
                    f"{label} references unknown enum {enum_name!r} "
                    f"(declare it in plan.target_enums)")
            value = _resolve_ref(plan, field_ref, label)
            if value not in permitted_by_enum[enum_name]:
                raise GenerationError(
                    f"plan.{field_ref} value {value!r} is not permitted by "
                    f"{enum_name} (permitted: "
                    f"{', '.join(sorted(permitted_by_enum[enum_name]))})")


# -- plan validation ----------------------------------------------------------

def _require_str(mapping: Dict[str, Any], key: str, label: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise GenerationError(f"{label}.{key} must be a non-empty string")
    return value


def _validate_plan_values(value: Any, label: str) -> None:
    """Generic non-empty validation of every plan scalar/collection."""
    if isinstance(value, dict):
        if not value:
            raise GenerationError(f"{label} must not be empty")
        for key, item in value.items():
            if not isinstance(key, str) or not key.strip():
                raise GenerationError(
                    f"{label} contains a non-string/empty key {key!r}")
            _validate_plan_values(item, f"{label}.{key}")
    elif isinstance(value, list):
        if not value:
            raise GenerationError(f"{label} must not be empty")
        for index, item in enumerate(value):
            _validate_plan_values(item, f"{label}[{index}]")
    elif isinstance(value, str):
        if value == "":
            raise GenerationError(f"{label} must be a non-empty string")
    elif isinstance(value, bool):
        pass
    elif isinstance(value, (int, float)):
        pass
    elif value is None:
        raise GenerationError(f"{label} must not be null")
    else:
        raise GenerationError(
            f"{label} has unsupported YAML value type "
            f"{type(value).__name__}")


def _load_plan(plan_path: Path, descriptor: Dict[str, Any]) -> Dict[str, Any]:
    plan = _mapping(_load_yaml(plan_path, "plan"), "plan", plan_path)
    if plan.get("plan_version") != 1:
        raise GenerationError(
            f"plan {plan_path}: unsupported plan_version "
            f"{plan.get('plan_version')!r} (expected 1)")
    for key in PLAN_METADATA_KEYS:
        if key not in plan:
            raise GenerationError(
                f"plan {plan_path} is missing required key {key!r}")
    _validate_plan_values(plan, "plan")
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
    contract = plan.get("contract")
    if not isinstance(contract, dict) or not contract:
        raise GenerationError(
            f"plan {plan_path}: contract must be a non-empty mapping")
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

    contract = _mapping(
        plan.get("contract"), "plan.contract", plan_path)

    source_class = _require_str(descriptor, "source_class", "descriptor")
    target_class = _require_str(descriptor, "target_class", "descriptor")
    _require_class(source_sv, source_class, "source_class", "source")
    _validate_source_paths(source_sv, source_class, plan, contract)
    _validate_target_bindings(target_sv, target_class, plan)
    permitted_by_enum = _validate_target_enums(target_sv, plan)
    _validate_contract_checks(plan, contract, permitted_by_enum)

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
        "plan": plan,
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
    env.filters["java_string"] = _java_string
    env.filters["java_string_list"] = _java_string_list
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
        description="Generate Java transformation classes from procedural "
                    "plans (java-class descriptors).")
    parser.add_argument(
        "--descriptor", default=None,
        help="path to a map.java-class.yaml descriptor (default: discover "
             f"all {_rel(TRANSFORMATIONS_DIR)}/{DESCRIPTOR_GLOB})")
    parser.add_argument(
        "--check", action="store_true",
        help="do not write; fail when the checked-in Java source drifts")
    args = parser.parse_args(argv)

    try:
        if args.descriptor:
            descriptors = [Path(args.descriptor)]
        else:
            descriptors = sorted(TRANSFORMATIONS_DIR.glob(DESCRIPTOR_GLOB))
            if not descriptors:
                raise GenerationError(
                    f"no {DESCRIPTOR_FILENAME} descriptors found under "
                    f"{_rel(TRANSFORMATIONS_DIR)}")
        ok = True
        for descriptor_path in descriptors:
            output_path, source = generate(descriptor_path)
            if args.check:
                if not _check_output(output_path, source):
                    ok = False
            else:
                _write_output(output_path, source)
        return 0 if ok else 1
    except GenerationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


def _check_output(output_path: Path, source: str) -> bool:
    if not output_path.is_file():
        print(
            f"DRIFT: generated Java source is missing: {output_path}",
            file=sys.stderr)
        return False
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
        return False
    print(f"OK: {_rel(output_path)} is up to date")
    return True


def _write_output(output_path: Path, source: str) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.is_file() and \
            output_path.read_text(encoding="utf-8") == source:
        print(f"unchanged: {_rel(output_path)}")
        return
    output_path.write_text(source, encoding="utf-8")
    print(f"generated: {_rel(output_path)}")


if __name__ == "__main__":
    raise SystemExit(main())
