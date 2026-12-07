"""Tests for the Facade read model (facade.py), using httpx.MockTransport."""

from __future__ import annotations

import urllib.parse

import httpx
import pytest

from socket_ux import facade
from socket_ux.config import Settings

from conftest import PROJECT_IRI

SETTINGS = Settings(fuseki_url="http://fuseki.test", fuseki_dataset="projects")

RECORDS = [
    {"iri": PROJECT_IRI, "title": "Measurement_02", "description": "Weatherstation test",
     "contact": "A. Koubaa", "datasets": 2},
    {"iri": "urn:uuid:aaa", "title": "Alpha campaign", "description": "",
     "contact": "", "datasets": 0},
]


def _handler_for(records, total=None, status=200):
    """MockTransport handler distinguishing COUNT and page SELECT queries."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/projects/query"
        query = urllib.parse.parse_qs(request.read().decode())["query"][0]
        if status != 200:
            return httpx.Response(status, text="boom")
        if "COUNT(DISTINCT" in query:
            return httpx.Response(200, json={"results": {"bindings": [
                {"total": {"type": "literal", "value": str(total if total is not None else len(records))}},
            ]}})
        if "ORDER BY" in query:
            bindings = []
            for r in records:
                base = {
                    "project": {"type": "uri", "value": r["iri"]},
                    "title": {"type": "literal", "value": r["title"]},
                    "description": {"type": "literal", "value": r["description"]},
                    "contactName": {"type": "literal", "value": r["contact"]},
                }
                if r["datasets"]:
                    base["dataset"] = {"type": "uri", "value": "edo:dataset:ds-1"}
                bindings.append(base)
            return httpx.Response(200, json={"results": {"bindings": bindings}})
        return httpx.Response(400, text="unexpected query")

    return handler


def _client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_list_records_shape():
    body = facade.list_records(SETTINGS, _client(_handler_for(RECORDS)))
    assert body["total"] == 2
    assert body["limit"] == 20 and body["offset"] == 0
    assert [r["title"] for r in body["records"]] == ["Alpha campaign", "Measurement_02"]  # sorted
    entry = body["records"][1]
    assert entry["id"] == PROJECT_IRI
    assert entry["dataset_count"] == 1
    assert entry["contact"] == "A. Koubaa"


def test_list_records_search_filter_reaches_sparql():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        query = urllib.parse.parse_qs(request.read().decode())["query"][0]
        captured.setdefault("queries", []).append(query)
        return _handler_for(RECORDS, total=1)(request)

    body = facade.list_records(SETTINGS, _client(handler), q="measurement")
    assert body["total"] == 1
    assert any('CONTAINS(LCASE(STR(?title)), "measurement")' in q for q in captured["queries"])


def test_list_records_search_escapes_quotes():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        query = urllib.parse.parse_qs(request.read().decode())["query"][0]
        captured.setdefault("queries", []).append(query)
        return _handler_for(RECORDS)(request)

    facade.list_records(SETTINGS, _client(handler), q='wea"ther')
    assert all('\\"' in q or 'wea' in q for q in captured["queries"])
    assert all('"wea\\"ther"' in q for q in captured["queries"])


def test_list_records_error_maps_to_facade_error():
    with pytest.raises(facade.FacadeError):
        facade.list_records(SETTINGS, _client(_handler_for(RECORDS, status=500)))


def _detail_graph() -> dict:
    """Full-URI graph with a project, an embedded contact node and a CV IRI."""
    return {"@graph": [
        {"@id": PROJECT_IRI,
         "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": [
             {"@id": "https://w3id.org/edo/terms/Project"}],
         "http://purl.org/dc/terms/title": [{"@value": "Measurement_02"}],
         "http://purl.org/dc/terms/description": [{"@value": "Weatherstation test"}],
         "https://w3id.org/edo/terms/hasContact": [{"@id": "urn:uuid:contact-1"}],
         "http://www.w3.org/ns/dcat#dataset": [{"@id": "urn:uuid:dataset-1"}]},
        {"@id": "urn:uuid:contact-1",
         "http://xmlns.com/foaf/0.1/name": [{"@value": "A. Koubaa"}]},
        {"@id": "urn:uuid:dataset-1",
         "http://purl.org/dc/terms/title": [{"@value": "Q3 2026"}]},
    ]}


def test_record_summary():
    from socket_ux.internal_format import project_doc

    doc = project_doc(_detail_graph(), PROJECT_IRI)
    summary = facade.record_summary(doc)
    assert summary["id"] == PROJECT_IRI
    assert summary["title"] == "Measurement_02"
    assert summary["contact"] == "A. Koubaa"
    assert summary["dataset_count"] == 1
    assert summary["types"] == ["edo:Project"]  # compacted by the internal context


def test_record_statements_groups_nodes():
    from socket_ux.internal_format import project_doc

    doc = project_doc(_detail_graph(), PROJECT_IRI)
    groups = facade.record_statements(doc)
    subjects = [g["subject"] for g in groups]
    assert subjects[0] == PROJECT_IRI
    root = groups[0]
    predicates = {s["predicate"] for s in root["statements"]}
    assert "dcterms:title" in predicates
    assert "rdf:type" in predicates
    type_stmt = next(s for s in root["statements"] if s["predicate"] == "rdf:type")
    assert type_stmt["object_type"] == "iri"
    contact_stmt = next(s for s in root["statements"] if s["predicate"] == "edo:hasContact")
    assert contact_stmt["object_type"] == "node"
    # the embedded contact node has its own statement group
    contact_group = next(g for g in groups if g["subject"] == "urn:uuid:contact-1")
    assert {s["object"] for s in contact_group["statements"]} == {"A. Koubaa"}


def test_record_detail_not_found(monkeypatch):
    from socket_ux import fuseki

    def empty_graph(settings, iri, client):
        return {"@graph": []}

    monkeypatch.setattr(fuseki, "project_graph_jsonld", empty_graph)
    with pytest.raises(KeyError):
        facade.record_detail(SETTINGS, _client(lambda req: httpx.Response(200, json={"@graph": []})),
                             "urn:uuid:missing")
