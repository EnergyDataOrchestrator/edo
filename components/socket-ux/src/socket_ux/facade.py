"""Facade read model — the browse + detail projection over published Records.

The Facade (AMT1 BrowseFacade, AMT2 ViewRecordDetail) is the read-only
projection of what the internal graph database actually holds: every
``edo:Project`` node is a *Record* (a persisted Statement set, glossary:
``projecting_spaces/EDO/Artefacts/02_Models/Context Map.md`` §4). This module
never invents data — an empty match is an honest empty list, and the detail
view only reports Statements the graph carries.

Split from ``fuseki.py`` so the Record vocabulary (search, pagination,
Statement flattening) stays separate from the raw SPARQL plumbing.
"""

from __future__ import annotations

from typing import Any

from .internal_format import project_doc

# Namespaces of the internal format (same prefixes as fuseki.py).
EDO = "https://w3id.org/edo/terms/"
DCTERMS = "http://purl.org/dc/terms/"
RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
# The internal-format context has no ``rdf`` prefix, so ``rdf:type`` survives
# compaction under its full URI (and the compact ``@type`` key stays empty).
RDF_TYPE_KEY = RDF_NS + "type"
FOAF = "http://xmlns.com/foaf/0.1/"
DCAT = "http://www.w3.org/ns/dcat#"

class FacadeError(RuntimeError):
    """Raised when a Facade query against the internal database fails."""


def _sparql_escape(text: str) -> str:
    """Escape a free-text value for use inside a SPARQL quoted string."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _match_filter(q: str) -> str:
    """FILTER clause for the free-text search (title + description, case-insensitive)."""
    needle = _sparql_escape(q.strip().lower())
    return (
        'FILTER (CONTAINS(LCASE(STR(?title)), "%s") || '
        'CONTAINS(LCASE(COALESCE(?description, "")), "%s"))' % (needle, needle)
    )


def _count_query(q: str) -> str:
    where = "OPTIONAL { ?project dcterms:description ?description }"
    if q.strip():
        where += " " + _match_filter(q)
    return f"""
    PREFIX edo:    <{EDO}>
    PREFIX dcterms: <{DCTERMS}>
    PREFIX rdf:    <{RDF_NS}>
    SELECT (COUNT(DISTINCT ?project) AS ?total) WHERE {{
      ?project rdf:type edo:Project ;
               dcterms:title ?title .
      {where}
    }}
    """


def _page_query(q: str, limit: int, offset: int, sort: str) -> str:
    where = "OPTIONAL { ?project dcterms:description ?description }"
    if q.strip():
        where += " " + _match_filter(q)
    order = "DESC(?title)" if sort == "-title" else "?title"
    return f"""
    PREFIX edo:    <{EDO}>
    PREFIX dcterms: <{DCTERMS}>
    PREFIX rdf:    <{RDF_NS}>
    PREFIX foaf:   <{FOAF}>
    PREFIX dcat:   <{DCAT}>
    SELECT ?project ?title ?description ?contactName ?dataset WHERE {{
      ?project rdf:type edo:Project ;
               dcterms:title ?title .
      {where}
      OPTIONAL {{ ?project dcat:dataset ?dataset }}
      OPTIONAL {{ ?project edo:hasContact ?contact .
                 ?contact foaf:name ?contactName }}
    }} ORDER BY {order}
    LIMIT {int(limit)} OFFSET {int(offset)}
    """


def _run(settings: Any, client: Any, query: str, accept: str = "application/sparql-results+json") -> Any:
    from .fuseki import FusekiError, _auth

    response = client.post(
        settings.dataset_query_url,
        data={"query": query},
        auth=_auth(settings),
        headers={"Accept": accept},
    )
    if response.status_code != 200:
        raise FacadeError(
            f"internal database query failed: HTTP {response.status_code}: {response.text[:200]}")
    return response.json()


def list_records(
    settings: Any,
    client: Any,
    q: str = "",
    limit: int = 20,
    offset: int = 0,
    sort: str = "title",
) -> dict[str, Any]:
    """Browse published Records: one entry per ``edo:Project`` in the graph.

    Returns ``{"records": [...], "total", "limit", "offset"}``. Only fields the
    graph actually holds are reported (title, description, contact, dataset
    count) — no invented facets.
    """
    from .fuseki import FusekiError, _run_select  # reuse the binding helper

    try:
        bindings = _run_select(settings, _count_query(q), client)
    except FusekiError as exc:
        raise FacadeError(str(exc)) from exc
    total = 0
    if bindings:
        raw = bindings[0].get("total", {}).get("value")
        total = int(raw) if raw else 0

    rows = _run(settings, client, _page_query(q, limit, offset, sort))
    page_bindings = rows.get("results", {}).get("bindings", [])

    records: dict[str, dict[str, Any]] = {}
    for row in page_bindings:
        pid = str(row.get("project", {}).get("value") or "")
        entry = records.setdefault(pid, {
            "id": pid,
            "title": str(row.get("title", {}).get("value") or ""),
            "description": str(row.get("description", {}).get("value") or ""),
            "contact": str(row.get("contactName", {}).get("value") or ""),
            "dataset_count": 0,
        })
        if row.get("dataset"):
            entry["dataset_count"] += 1

    ordered = sorted(records.values(), key=lambda r: r["title"].lower())
    return {"records": ordered, "total": total, "limit": limit, "offset": offset}


def _types(node: dict[str, Any]) -> list[str]:
    raw = node.get("@type") or node.get(RDF_TYPE_KEY) or []
    values = raw if isinstance(raw, list) else [raw]
    types: list[str] = []
    for value in values:
        if isinstance(value, dict):
            value = value.get("@id", "")
        if value:
            types.append(str(value))
    return types


def record_summary(doc: dict[str, Any]) -> dict[str, Any]:
    """The header fields of a Record detail view (AMT2) from the compact doc."""
    node_id = doc.get("@id", "")
    datasets = doc.get("dcat:dataset", [])
    if not isinstance(datasets, list):
        datasets = [datasets]
    contact = doc.get("edo:hasContact", {})
    contact_name = ""
    if isinstance(contact, dict):
        contact_name = str(contact.get("foaf:name", "") or "")
    elif isinstance(contact, list) and contact:
        first = contact[0]
        contact_name = str(first.get("foaf:name", "") or "") if isinstance(first, dict) else ""
    return {
        "id": node_id,
        "title": str(doc.get("dcterms:title", "") or ""),
        "description": str(doc.get("dcterms:description", "") or ""),
        "types": _types(doc),
        "dataset_count": len(datasets),
        "contact": contact_name,
    }


def record_statements(doc: dict[str, Any]) -> list[dict[str, Any]]:
    """Flatten the compact Record document into per-node Statement lists.

    Every node (the Record root and each embedded node) contributes its
    ``predicate → object`` pairs. Objects are typed honestly: ``literal``,
    ``iri`` (an ``@id`` reference without an embedded node in this document),
    or ``node`` (an embedded node — flattened as its own statement group).
    """
    groups: list[dict[str, Any]] = []

    def visit(node: dict[str, Any], depth: int, path: str) -> None:
        subject = str(node.get("@id", "") or "(blank)")
        statements: list[dict[str, Any]] = []
        for key in sorted(node):
            if key in ("@id", "@type", "@context", RDF_TYPE_KEY):
                continue
            values = node[key]
            if not isinstance(values, list):
                values = [values]
            for value in values:
                if isinstance(value, dict) and "@id" in value and "@value" not in value:
                    # Nested node — recorded as a reference here; its own
                    # statements appear as a separate group.
                    statements.append({
                        "predicate": key,
                        "object": value["@id"],
                        "object_type": "node",
                    })
                elif isinstance(value, dict) and "@value" in value:
                    statements.append({
                        "predicate": key,
                        "object": value.get("@value"),
                        "object_type": "literal",
                    })
                else:
                    statements.append({
                        "predicate": key,
                        "object": value,
                        "object_type": "literal",
                    })
        for t in _types(node):
            statements.append({"predicate": "rdf:type", "object": t, "object_type": "iri"})
        groups.append({
            "subject": subject,
            "path": path,
            "depth": depth,
            "statements": statements,
        })
        # Recurse into embedded nodes (depth-first, document order).
        for key in sorted(node):
            if key in ("@id", "@type", "@context", RDF_TYPE_KEY):
                continue
            values = node[key] if isinstance(node[key], list) else [node[key]]
            for value in values:
                if isinstance(value, dict) and "@id" in value and "@value" not in value:
                    visit(value, depth + 1, f"{path}/{key}" if path else key)

    visit(doc, 0, "")
    return groups


def record_detail(settings: Any, client: Any, record_iri: str) -> dict[str, Any]:
    """Full Record detail (AMT2): summary + Statements from the internal graph.

    Raises ``KeyError`` when the Record does not exist (the API layer maps that
    to ``404``) and ``FacadeError`` when the internal database fails.
    """
    from . import fuseki

    graph = fuseki.project_graph_jsonld(settings, record_iri, client)
    doc = project_doc(graph, record_iri)
    return {
        "summary": record_summary(doc),
        "statements": record_statements(doc),
    }
