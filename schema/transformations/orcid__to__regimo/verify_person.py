#!/usr/bin/env python
"""verify_person.py — slice verification for the ORCID → regimo Person map (O1–O6).

Card REF-012 (procedural Java-class transformation for ORCID → regimo): the
declarative linkml-map attempt failed (hyphenated ORCID keys unreachable as
linkml-map expression variables, imperative control flow), so the mapping
rules live in a structured plan (``plan.yaml``) rendered by
``schema/codegen/generate_java_transformation.py`` into the checked-in Java
class ``OrcidToRegimo`` and executed through the shared runner in
``regimo_core.socket``.

Verifies:
  * descriptor discovery/validity via ``rdmo_steward.transform_registry``
  * descriptor contract (kind java-class, id, schemas, java_class,
    java_source, plan/template, README present)
  * generator ``--check`` (checked-in Java matches plan + template)
  * Java class contract (package, class, ``transform``, CLI ``main``)
  * plan rules O1–O6 are logged in ``../patterns_orcid.md``
  * A/B equivalence: the Java-class transformation result equals the bespoke
    ``ORCIDResolver`` content dict on the shared ORCID fixtures
    (Ringgold affiliation, ROR affiliation, credit-name precedence, no
    affiliation)
  * loud failures: missing name, missing identifier, identifier mismatch
    (driver-side verification), on both methods.

Run with the repo venv from the repo root:
  .venv/bin/python schema/transformations/orcid__to__regimo/verify_person.py
Exit 0 = pass, 1 = deviation (loud report).
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for _p in (REPO / "components/socket-rdmo/rdmo-steward/src",
           REPO / "components/socket-publisher/src", REPO):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import yaml  # noqa: E402
from rdmo_steward.transform_registry import discover  # noqa: E402
from socket_publisher.resolver import (  # noqa: E402
    ORCIDResolver,
    ResolverError,
)
from regimo_core.socket import (  # noqa: E402
    JavaClassRunError,
    resolve_transformation_path,
    run_transformation,
)

TRANSFORMATIONS = REPO / "schema" / "transformations"
DESCRIPTOR = HERE / "map.java-class.yaml"
PLAN = HERE / "plan.yaml"
TEMPLATE = HERE / "template" / "OrcidToRegimo.java.jinja2"
JAVA_SOURCE = HERE / "java" / "src" / "main" / "java" / "org" / "edo" / \
    "transformations" / "orcid" / "OrcidToRegimo.java"
GENERATOR = REPO / "schema" / "codegen" / "generate_java_transformation.py"
SRC_SCHEMA = REPO / "schema" / "ontology" / "sockets" / "socket-publisher" / \
    "orcid-schema.yaml"
TGT_SCHEMA = REPO / "schema" / "target_models" / "regimo" / "regimo-schema.yaml"
FIXTURE_DIR = REPO / "testing" / "sockets" / "orcid"
PATTERNS = TRANSFORMATIONS / "patterns_orcid.md"

MAP_ID = "https://w3id.org/edo/trafos/orcid-to-regimo"
JAVA_CLASS = "org.edo.transformations.orcid.OrcidToRegimo"
ORCID_ID = "0000-0002-1825-0097"
ORCID_URL = "https://pub.orcid.org/v3.0/" + ORCID_ID
ORCID_IRI = "https://orcid.org/" + ORCID_ID

EXPECTED_CONTENTS = {
    "orcid-record-ringgold.json": {
        "name": "Josiah Carberry",
        "affiliated_with": {"name": "Wesleyan University"},
        "identifier": {"identifier_value": ORCID_ID,
                       "identifier_type": "orcid"},
    },
    "orcid-record-ror.json": {
        "name": "Josiah Carberry",
        "affiliated_with": {
            "name": "Karlsruhe Institute of Technology",
            "identifier": {"identifier_value": "04t5xt781",
                           "identifier_type": "ror"},
        },
        "identifier": {"identifier_value": ORCID_ID,
                       "identifier_type": "orcid"},
    },
    "orcid-record-credit-name.json": {
        "name": "J. Carberry",
        "identifier": {"identifier_value": ORCID_ID,
                       "identifier_type": "orcid"},
    },
}

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(ok), detail))


class FakeResponse:
    def __init__(self, data=None, status_code=200):
        self._data = data
        self.status_code = status_code

    def json(self):
        if self._data is None:
            raise ValueError("no body")
        return self._data


class FakeTransport:
    def __init__(self, routes=None):
        self.routes = dict(routes or {})

    def get(self, url: str) -> FakeResponse:
        if url in self.routes:
            return FakeResponse(self.routes[url])
        return FakeResponse(status_code=404)


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURE_DIR / name).read_text(encoding="utf-8"))


def bespoke_content(record: dict) -> dict:
    resolver = ORCIDResolver(transport=FakeTransport({ORCID_URL: record}))
    statements = resolver.resolve(ORCID_ID)
    assert len(statements) == 1
    return statements[0].content


def java_content(record: dict) -> dict:
    return run_transformation("orcid__to__regimo", record,
                              roots=[TRANSFORMATIONS])


def check_discovery() -> None:
    result = discover([TRANSFORMATIONS])
    check("discovery:no_errors", not result.errors,
          f"errors={[(str(e.path), e.reason) for e in result.errors]}")
    specs = [s for s in result.specs if s.key == "orcid__to__regimo"]
    check("discovery:spec_found", len(specs) == 1,
          f"specs={[s.key for s in result.specs]}")
    if specs:
        spec = specs[0]
        check("discovery:spec_id", spec.id == MAP_ID, f"id={spec.id!r}")
        check("discovery:spec_kind", spec.kind == "java-class",
              f"kind={spec.kind!r}")
        check("discovery:spec_java_class", spec.java_class == JAVA_CLASS,
              f"java_class={spec.java_class!r}")


def check_contract() -> None:
    descriptor = yaml.safe_load(DESCRIPTOR.read_text(encoding="utf-8"))
    check("contract:descriptor", isinstance(descriptor, dict),
          f"type={type(descriptor).__name__}")
    if not isinstance(descriptor, dict):
        return
    check("contract:id", descriptor.get("id") == MAP_ID,
          f"id={descriptor.get('id')!r}")
    check("contract:kind", descriptor.get("kind") == "java-class",
          f"kind={descriptor.get('kind')!r}")
    for key, target in (("source_schema", SRC_SCHEMA),
                        ("target_schema", TGT_SCHEMA),
                        ("java_source", JAVA_SOURCE),
                        ("plan", PLAN),
                        ("template", TEMPLATE)):
        raw = descriptor.get(key)
        resolved = (DESCRIPTOR.parent / raw).resolve() if raw else None
        check(f"contract:{key}", resolved == target.resolve(),
              f"{raw!r} -> {resolved} (expected {target.resolve()})")
    check("contract:java_class", descriptor.get("java_class") == JAVA_CLASS,
          f"java_class={descriptor.get('java_class')!r}")
    check("contract:README", (HERE / "README.md").is_file(),
          "provenance README present")
    build = descriptor.get("build") or {}
    check("contract:build_main_class",
          build.get("main_class") == JAVA_CLASS,
          f"build.main_class={build.get('main_class')!r}")
    check("contract:build_jar",
          bool(str(build.get("jar") or "").endswith(".jar")),
          f"build.jar={build.get('jar')!r}")

    plan = yaml.safe_load(PLAN.read_text(encoding="utf-8"))
    if not isinstance(plan, dict):
        raise ValueError(f"{PLAN}: expected a YAML mapping")
    check("contract:plan_version", plan.get("plan_version") == 1,
          f"plan_version={plan.get('plan_version')!r}")
    rule_ids = [
        (plan.get("identifier") or {}).get("rule_id"),
        (plan.get("name") or {}).get("rule_id"),
        (plan.get("name") or {}).get("missing_error_rule_id"),
        (plan.get("affiliation") or {}).get("rule_id"),
        ((plan.get("affiliation") or {}).get("ror") or {}).get("rule_id"),
        ((plan.get("affiliation") or {}).get("ror") or {}).get("drop_rule_id"),
    ]
    check("contract:plan_rule_ids", rule_ids == ["O1", "O2", "O3", "O4",
                                                 "O5", "O6"],
          f"rule_ids={rule_ids}")


def check_generator_and_class() -> None:
    completed = subprocess.run(
        [sys.executable, str(GENERATOR), "--check"],
        capture_output=True, text=True)
    check("generator:check", completed.returncode == 0,
          f"exit={completed.returncode} "
          f"stderr={completed.stderr.strip()[-400:]}")
    source = JAVA_SOURCE.read_text(encoding="utf-8")
    for marker in ("package org.edo.transformations.orcid;",
                   "public final class OrcidToRegimo",
                   "public Map<String, Object> transform(",
                   "public static void main(String[] args)",
                   "class TransformationException"):
        check(f"java:contains:{marker.split('(')[0]}",
              marker in source, f"marker={marker!r}")
    check("java:resolves",
          resolve_transformation_path("orcid__to__regimo",
                                      roots=[TRANSFORMATIONS]) == DESCRIPTOR,
          "folder key resolves to map.java-class.yaml")


def check_patterns_log() -> None:
    text = PATTERNS.read_text(encoding="utf-8")
    for rule in ("O1", "O2", "O3", "O4", "O5", "O6"):
        check(f"patterns:{rule}", f"| {rule} |" in text,
              f"rule {rule} row present in patterns_orcid.md")
    for marker in ("pattern", "Provenance", "bespoke", "OrcidToRegimo"):
        check(f"patterns:mentions:{marker}",
              marker.lower() in text.lower(),
              f"patterns_orcid.md mentions {marker!r}")


def check_ab_equivalence() -> None:
    for name, expected in EXPECTED_CONTENTS.items():
        record = load_fixture(name)
        bespoke = bespoke_content(record)
        java = java_content(record)
        check(f"A:bespoke_expected:{name}", bespoke == expected,
              f"bespoke={bespoke!r} expected={expected!r}")
        check(f"A:java_matches_bespoke:{name}", java == bespoke,
              f"java={java!r} bespoke={bespoke!r}")
        statement = ORCIDResolver(
            transport=FakeTransport({ORCID_URL: record}),
            method="java-class").resolve(ORCID_ID)[0]
        check(f"A:statement_iri:{name}", statement.iri == ORCID_IRI,
              f"iri={statement.iri!r}")
        check(f"A:driver_content_equal:{name}",
              statement.content == expected,
              f"content={statement.content!r}")


def check_loud_failures() -> None:
    no_name = load_fixture("orcid-record-no-name.json")
    try:
        bespoke_content(no_name)
        bespoke_raised = ""
    except ResolverError as exc:
        bespoke_raised = str(exc)
    check("loud:bespoke_missing_name", "no name" in bespoke_raised,
          f"raised={bespoke_raised!r}")
    try:
        java_content(no_name)
        java_raised = ""
    except JavaClassRunError as exc:
        java_raised = str(exc)
    check("loud:java_missing_name", "no name" in java_raised,
          f"raised={java_raised!r}")

    no_identifier = copy.deepcopy(
        load_fixture("orcid-record-credit-name.json"))
    del no_identifier["orcid-identifier"]
    try:
        bespoke_content(no_identifier)
        bespoke_raised = ""
    except ResolverError as exc:
        bespoke_raised = str(exc)
    check("loud:bespoke_missing_identifier",
          "no persistent identifier" in bespoke_raised,
          f"raised={bespoke_raised!r}")
    try:
        java_content(no_identifier)
        java_raised = ""
    except JavaClassRunError as exc:
        java_raised = str(exc)
    check("loud:java_missing_identifier",
          "no persistent identifier" in java_raised,
          f"raised={java_raised!r}")

    mismatch = copy.deepcopy(
        load_fixture("orcid-record-credit-name.json"))
    mismatch["orcid-identifier"]["path"] = "0000-0002-1694-233X"
    for method in ("bespoke", "java-class"):
        transport = FakeTransport({ORCID_URL: mismatch})
        try:
            ORCIDResolver(transport=transport, method=method).resolve(ORCID_ID)
            raised = ""
        except ResolverError as exc:
            raised = str(exc)
        check(f"loud:{method}_identifier_mismatch",
              "ORCID mismatch" in raised, f"raised={raised!r}")


def main() -> int:
    check_discovery()
    check_contract()
    check_generator_and_class()
    check_patterns_log()
    check_ab_equivalence()
    check_loud_failures()

    failed = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("\nFAIL — deviations:")
        for name, _, detail in failed:
            print(f"  - {name}: {detail}")
        return 1
    print("PASS — ORCID → regimo Person slice (O1–O6) verified against "
          "testing/sockets/orcid/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
