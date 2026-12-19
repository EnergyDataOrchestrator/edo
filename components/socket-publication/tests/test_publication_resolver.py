"""Resolver tests for socket-publication (fake transport, no network)."""

from __future__ import annotations

import pytest

from regimo_core.notifications import Notification, Statement

from socket_publication.resolver import (
    DATACITE_API,
    DATACITE_MAPPING,
    DOI_IRI_BASE,
    SERVICE_MAPPINGS,
    DataCiteResolver,
    ResolverError,
)


class FakeResponse:
    def __init__(self, data=None, status_code=200):
        self._data = data
        self.status_code = status_code

    def json(self):
        if self._data is None:
            raise ValueError("no body")
        return self._data


class FakeTransport:
    """Routes fake GETs: exact URL first, then longest matching prefix."""

    def __init__(self, routes=None):
        self.routes = dict(routes or {})
        self.calls: list[str] = []

    def get(self, url: str) -> FakeResponse:
        self.calls.append(url)
        if url in self.routes:
            value = self.routes[url]
            return value if isinstance(value, FakeResponse) \
                else FakeResponse(value)
        matches = [prefix for prefix in self.routes if url.startswith(prefix)]
        if matches:
            prefix = max(matches, key=len)
            value = self.routes[prefix]
            return value if isinstance(value, FakeResponse) \
                else FakeResponse(value)
        return FakeResponse(status_code=404)


DOI = "10.5445/IR/1000162908"
TITLE = "Semantico – Toolchain for literature classification"
RECORD_URL = DATACITE_API + "10.5445%2FIR%2F1000162908"
RECORD = {
    "data": {"attributes": {
        "doi": DOI.lower(),
        "titles": [{"title": TITLE}],
    }},
}


def _transport(**routes) -> FakeTransport:
    base = {RECORD_URL: RECORD}
    base.update(routes)
    return FakeTransport(base)


# -- direct resolution ----------------------------------------------------------


def test_resolver_maps_the_seed_doi_onto_a_regimo_publication():
    transport = _transport()
    statements = DataCiteResolver(transport=transport).resolve(DOI)
    assert len(statements) == 1
    statement = statements[0]
    assert statement.iri == DOI_IRI_BASE + DOI
    assert statement.content == {
        "title": TITLE,
        "identifier": {"identifier_value": DOI, "identifier_type": "doi"},
    }
    # the API record stores the DOI lowercased; the requested DOI wins
    assert transport.calls == [RECORD_URL]


def test_doi_prefixes_are_stripped_before_fetching_and_emitting():
    transport = _transport()
    statements = DataCiteResolver(transport=transport).resolve(
        "https://doi.org/" + DOI)
    assert transport.calls == [RECORD_URL]
    assert statements[0].iri == DOI_IRI_BASE + DOI
    assert statements[0].content["identifier"] == {
        "identifier_value": DOI, "identifier_type": "doi"}


def test_doi_scheme_prefix_is_stripped():
    transport = _transport()
    statements = DataCiteResolver(transport=transport).resolve("doi:" + DOI)
    assert transport.calls == [RECORD_URL]
    assert statements[0].content["identifier"]["identifier_value"] == DOI


def test_the_declarative_mapping_table_covers_datacite():
    assert SERVICE_MAPPINGS == (DATACITE_MAPPING,)
    assert DATACITE_MAPPING.name == "datacite"
    assert DATACITE_MAPPING.api_prefix == DATACITE_API
    assert DATACITE_MAPPING.fields["title"] == \
        ["data/attributes/titles/0/title"]
    assert DATACITE_MAPPING.identifier_path == "data/attributes/doi"


# -- failure paths --------------------------------------------------------------


def test_empty_doi_is_loud():
    with pytest.raises(ResolverError, match="needs a DOI"):
        DataCiteResolver(transport=FakeTransport({})).resolve("   ")


def test_unknown_doi_is_loud():
    with pytest.raises(ResolverError, match="not found"):
        DataCiteResolver(transport=FakeTransport({})).resolve(DOI)


def test_http_error_is_loud():
    transport = FakeTransport({
        RECORD_URL: FakeResponse(status_code=500)})
    with pytest.raises(ResolverError, match="HTTP 500"):
        DataCiteResolver(transport=transport).resolve(DOI)


def test_transport_error_is_loud():
    class BoomTransport:
        def get(self, url):
            raise RuntimeError("connection refused")

    with pytest.raises(ResolverError, match="transport error"):
        DataCiteResolver(transport=BoomTransport()).resolve(DOI)


def test_non_json_body_is_loud():
    transport = FakeTransport({RECORD_URL: FakeResponse(status_code=200)})
    with pytest.raises(ResolverError, match="not JSON"):
        DataCiteResolver(transport=transport).resolve(DOI)


def test_non_object_body_is_loud():
    transport = FakeTransport({RECORD_URL: [1, 2, 3]})
    with pytest.raises(ResolverError, match="not a JSON object"):
        DataCiteResolver(transport=transport).resolve(DOI)


def test_missing_title_is_loud():
    record = {"data": {"attributes": {
        "doi": DOI, "titles": []}}}
    transport = FakeTransport({RECORD_URL: record})
    with pytest.raises(ResolverError, match="no title"):
        DataCiteResolver(transport=transport).resolve(DOI)


def test_missing_doi_in_record_is_loud():
    record = {"data": {"attributes": {"titles": [{"title": TITLE}]}}}
    transport = FakeTransport({RECORD_URL: record})
    with pytest.raises(ResolverError, match="no persistent identifier"):
        DataCiteResolver(transport=transport).resolve(DOI)


def test_doi_mismatch_is_loud():
    record = {"data": {"attributes": {
        "doi": "10.5445/IR/999999999",
        "titles": [{"title": TITLE}],
    }}}
    transport = FakeTransport({RECORD_URL: record})
    with pytest.raises(ResolverError, match="mismatch"):
        DataCiteResolver(transport=transport).resolve(DOI)


# -- payload handling -----------------------------------------------------------


def test_resolve_payload_accepts_the_socket_pid_kind_shape():
    transport = _transport()
    statements = DataCiteResolver(transport=transport).resolve_payload({
        "project_id": "14",
        "pid_kind": "doi",
        "known": {"doi": DOI},
    })
    assert statements[0].iri == DOI_IRI_BASE + DOI
    assert transport.calls == [RECORD_URL]


def test_resolve_payload_accepts_a_typed_doi_identifier():
    transport = _transport()
    statements = DataCiteResolver(transport=transport).resolve_payload({
        "pid_kind": "doi",
        "known": {"identifier": {"identifier_type": "doi",
                                 "identifier_value": DOI}},
    })
    assert statements[0].content["title"] == TITLE


def test_resolve_payload_accepts_the_legacy_request_form():
    transport = _transport()
    statements = DataCiteResolver(transport=transport).resolve_payload({
        "request": {"sought": "doi", "handle": DOI},
        "known": {},
        "project_id": "14",
    })
    assert statements[0].content["title"] == TITLE


def test_resolve_payload_accepts_a_pid_request_notification():
    transport = _transport()
    notification = Notification.emit(
        kind="pid-request",
        statements=[Statement(
            iri="https://example.org/publication",
            content={"sought": "doi", "handle": DOI})],
        project_id="14",
    ).to_dict()
    statements = DataCiteResolver(transport=transport).resolve_payload(
        notification)
    assert statements[0].iri == DOI_IRI_BASE + DOI


def test_resolve_payload_is_loud_on_a_foreign_pid_kind():
    resolver = DataCiteResolver(transport=_transport())
    with pytest.raises(ResolverError, match="orcid"):
        resolver.resolve_payload({
            "project_id": "14",
            "pid_kind": "orcid",
            "known": {"doi": DOI},
        })


def test_resolve_payload_is_loud_on_a_foreign_sought_scheme():
    resolver = DataCiteResolver(transport=_transport())
    with pytest.raises(ResolverError, match="orcid"):
        resolver.resolve_payload({
            "request": {"sought": "orcid", "handle": DOI},
            "known": {},
            "project_id": "14",
        })


def test_resolve_payload_is_loud_on_empty_known():
    resolver = DataCiteResolver(transport=_transport())
    with pytest.raises(ResolverError, match="non-empty 'known'"):
        resolver.resolve_payload({
            "project_id": "14",
            "pid_kind": "doi",
            "known": {},
        })


def test_resolve_payload_is_loud_on_known_without_a_doi():
    resolver = DataCiteResolver(transport=_transport())
    with pytest.raises(ResolverError, match="no doi"):
        resolver.resolve_payload({
            "project_id": "14",
            "pid_kind": "doi",
            "known": {"title": TITLE},
        })


def test_resolve_payload_is_loud_on_a_non_mapping_payload():
    resolver = DataCiteResolver(transport=_transport())
    with pytest.raises(ResolverError, match="mapping"):
        resolver.resolve_payload("not a payload")  # type: ignore[arg-type]


# -- DOI linkml-map method (REF-011 Wave 2) -------------------------------------


def _doi_methods(record: dict) -> tuple:
    """Resolve ``record`` through the bespoke + linkml-map methods."""
    bespoke = DataCiteResolver(transport=FakeTransport({RECORD_URL: record}),
                               method="bespoke")
    linkml_map = DataCiteResolver(transport=FakeTransport({RECORD_URL: record}),
                                  method="linkml-map")
    return bespoke.resolve(DOI), linkml_map.resolve(DOI)


def test_doi_method_defaults_to_linkml_map():
    assert DataCiteResolver(transport=FakeTransport({})).method == \
        "linkml-map"


def test_doi_linkml_map_matches_bespoke_on_the_record():
    bespoke, linkml_map = _doi_methods(RECORD)
    assert linkml_map == bespoke
    assert linkml_map[0].content == {
        "title": TITLE,
        "identifier": {"identifier_value": DOI, "identifier_type": "doi"},
    }


def test_doi_linkml_map_missing_title_is_loud():
    record = {"data": {"attributes": {"doi": DOI.lower(), "titles": []}}}
    transport = FakeTransport({RECORD_URL: record})
    with pytest.raises(ResolverError, match="no title"):
        DataCiteResolver(transport=transport, method="linkml-map").resolve(DOI)


def test_doi_linkml_map_doi_mismatch_is_loud():
    record = {"data": {"attributes": {
        "doi": "10.5445/IR/999999999",
        "titles": [{"title": TITLE}],
    }}}
    transport = FakeTransport({RECORD_URL: record})
    with pytest.raises(ResolverError, match="DOI mismatch"):
        DataCiteResolver(transport=transport, method="linkml-map").resolve(DOI)


def test_doi_linkml_map_missing_doi_is_loud():
    record = {"data": {"attributes": {"titles": [{"title": TITLE}]}}}
    transport = FakeTransport({RECORD_URL: record})
    with pytest.raises(ResolverError, match="no persistent identifier"):
        DataCiteResolver(transport=transport, method="linkml-map").resolve(DOI)


def test_unknown_doi_method_is_loud():
    with pytest.raises(ResolverError, match="unknown DOI resolution method"):
        DataCiteResolver(transport=FakeTransport({}), method="regex-magic")
