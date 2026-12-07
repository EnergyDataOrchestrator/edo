"""API-level tests for the Facade and Questionary Wizard endpoints."""

from __future__ import annotations

import urllib.parse

import httpx
import pytest
from fastapi.testclient import TestClient

from socket_ux import api, auth, facade, fuseki, questionary, transformations
from socket_ux.config import Settings
from socket_ux.databus import StoredMessage

from conftest import PROJECT_IRI


class FakeSettings(Settings):
    def __init__(self, role: str = "admin", schema_dir: str = "schema") -> None:
        super().__init__(fuseki_url="http://fuseki.test", role=role, schema_dir=schema_dir)


def _patch(monkeypatch, role: str = "admin", schema_dir: str = "schema") -> None:
    settings = FakeSettings(role=role, schema_dir=schema_dir)
    monkeypatch.setattr(api, "get_settings", lambda: settings)


def test_facade_records_endpoint(monkeypatch):
    _patch(monkeypatch)
    monkeypatch.setattr(facade, "list_records", lambda s, c, **kw: {
        "records": [{"id": PROJECT_IRI, "title": "Measurement_02", "description": "",
                     "contact": "", "dataset_count": 1}],
        "total": 1, "limit": kw["limit"], "offset": kw["offset"],
    })
    client = TestClient(api.app)
    body = client.get("/api/v1/facade/records?q=meas&limit=5&offset=0").json()
    assert body["total"] == 1
    assert body["records"][0]["title"] == "Measurement_02"
    assert body["limit"] == 5


def test_facade_records_validates_pagination(monkeypatch):
    _patch(monkeypatch)
    client = TestClient(api.app)
    assert client.get("/api/v1/facade/records?limit=0").status_code == 422
    assert client.get("/api/v1/facade/records?limit=1000").status_code == 422
    assert client.get("/api/v1/facade/records?sort=bogus").status_code == 422


def test_facade_record_detail_includes_provenance(monkeypatch):
    _patch(monkeypatch)

    def fake_detail(settings, client, iri):
        assert iri == PROJECT_IRI
        return {"summary": {"id": iri, "title": "T"}, "statements": []}

    monkeypatch.setattr(facade, "record_detail", fake_detail)
    stored = StoredMessage(
        topic="edo.sync.v1", payload={"record": PROJECT_IRI},
        header={"edi:emitter": "core"}, timestamp="2026-12-07T00:00:00Z")
    api._databus.record(stored)

    client = TestClient(api.app)
    iri = urllib.parse.quote(PROJECT_IRI, safe="")
    body = client.get(f"/api/v1/facade/records/{iri}").json()
    assert body["summary"]["title"] == "T"
    assert body["provenance"][0]["topic"] == "edo.sync.v1"


def test_facade_record_detail_404(monkeypatch):
    _patch(monkeypatch)

    def missing(settings, client, iri):
        raise KeyError(iri)

    monkeypatch.setattr(facade, "record_detail", missing)
    client = TestClient(api.app)
    iri = urllib.parse.quote("urn:uuid:missing", safe="")
    response = client.get(f"/api/v1/facade/records/{iri}")
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "record_not_found"


def test_facade_record_detail_db_down(monkeypatch):
    _patch(monkeypatch)

    def broken(settings, client, iri):
        raise fuseki.FusekiError("Fuseki query failed: HTTP 500")

    monkeypatch.setattr(facade, "record_detail", broken)
    client = TestClient(api.app)
    iri = urllib.parse.quote(PROJECT_IRI, safe="")
    assert client.get(f"/api/v1/facade/records/{iri}").status_code == 502


def test_variants_and_transformations_require_fellow(monkeypatch, tmp_path):
    _patch(monkeypatch, role="guest", schema_dir=str(tmp_path))
    client = TestClient(api.app)
    for path in ("/api/v1/questionary/variants", "/api/v1/transformations"):
        response = client.get(path)
        assert response.status_code == 403
        assert response.json()["detail"]["code"] == "insufficient_role"


def test_variants_read_from_schema_dir(monkeypatch, tmp_path):
    variant_xml = tmp_path / "source_models" / "pigeon" / "variants" / "kit" / "xml"
    variant_xml.mkdir(parents=True)
    (variant_xml / "catalog.xml").write_text(
        '<?xml version="1.0"?><rdmo><catalog><title lang="en">KIT Catalog</title>'
        "<sections/></catalog></rdmo>")
    _patch(monkeypatch, role="fellow", schema_dir=str(tmp_path))

    client = TestClient(api.app)
    body = client.get("/api/v1/questionary/variants").json()
    assert body["variants"][0]["key"] == "kit"
    assert body["variants"][0]["title"] == "KIT Catalog"


def test_transformations_read_from_schema_dir(monkeypatch, tmp_path):
    spec_dir = tmp_path / "transformations" / "pigeon__to__rdmo"
    spec_dir.mkdir(parents=True)
    (spec_dir / "map.linkml-map.yaml").write_text(
        "id: urn:t\ntitle: Pigeon to rdmo\nsource_schema: a.yaml\ntarget_schema: b.yaml\n"
        "class_mappings: [{target_class: A, populated_from: B}]\n")
    _patch(monkeypatch, role="fellow", schema_dir=str(tmp_path))

    client = TestClient(api.app)
    body = client.get("/api/v1/transformations").json()
    assert body["transformations"][0]["name"] == "pigeon__to__rdmo"
    assert body["transformations"][0]["class_mappings"] == 1


def test_new_capabilities_are_in_whoami():
    role = "steward"
    caps = auth.capabilities_for(role)
    assert "browseFacade" in caps
    assert "captureQuestionary" in caps
    assert "reviewRecords" in caps
    assert "manageSystem" not in caps
