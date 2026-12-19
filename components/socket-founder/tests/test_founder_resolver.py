"""Resolver tests for socket-founder (fake transport, no network)."""

from __future__ import annotations

import urllib.parse

import pytest

from regimo_core.notifications import Notification, Statement

from socket_founder.resolver import (
    ROR_API,
    ROR_FUNDER_MAPPING,
    ROR_IRI_BASE,
    ROR_SEARCH,
    SERVICE_MAPPINGS,
    RORFunderResolver,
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


ROR_ID = "018mejw64"
ROR_NAME = "Deutsche Forschungsgemeinschaft"
ROR_URL = ROR_API + ROR_ID
ROR_RECORD = {
    "id": "https://ror.org/" + ROR_ID,
    "names": [
        {"value": "DFG", "types": ["acronym"]},
        {"value": ROR_NAME, "types": ["ror_display", "label"]},
    ],
    "types": ["funder", "nonprofit"],
}
FUNDER_ITEM = {
    "id": "https://ror.org/" + ROR_ID,
    "names": [{"value": ROR_NAME, "types": ["ror_display", "label"]}],
    "types": ["funder", "nonprofit"],
}
NON_FUNDER_ITEM = {
    "id": "https://ror.org/0000000aa",
    "names": [{"value": ROR_NAME, "types": ["ror_display"]}],
    "types": ["nonprofit"],
}
ROR_SEARCH_URL_PREFIX = ROR_SEARCH + "?"


# -- direct resolution ----------------------------------------------------------


def test_founder_resolves_onto_a_regimo_funder():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    statements = RORFunderResolver(transport=transport).resolve(ROR_ID)
    assert len(statements) == 1
    statement = statements[0]
    assert statement.iri == ROR_IRI_BASE + ROR_ID
    assert statement.content == {
        "name": ROR_NAME,
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }
    assert transport.calls == [ROR_URL]


def test_founder_prefix_is_stripped_before_fetching():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    RORFunderResolver(transport=transport).resolve(
        "https://ror.org/" + ROR_ID)
    assert transport.calls == [ROR_URL]


def test_the_declarative_funder_mapping_table_is_declared():
    assert SERVICE_MAPPINGS == (ROR_FUNDER_MAPPING,)
    assert ROR_FUNDER_MAPPING.name == "ror-funder"
    assert ROR_FUNDER_MAPPING.api_prefix == ROR_API
    assert ROR_FUNDER_MAPPING.search_prefix == ROR_SEARCH
    assert ROR_FUNDER_MAPPING.identifier_path == "id"
    assert ROR_FUNDER_MAPPING.iri_base == ROR_IRI_BASE
    assert ROR_FUNDER_MAPPING.required_types == ("funder",)


def test_invalid_funder_ror_is_loud():
    with pytest.raises(ResolverError, match="not a valid ROR"):
        RORFunderResolver(transport=FakeTransport({})).resolve("not-a-ror")


def test_empty_funder_ror_is_loud():
    with pytest.raises(ResolverError, match="needs a ROR"):
        RORFunderResolver(transport=FakeTransport({})).resolve("   ")


def test_unknown_funder_ror_is_loud():
    with pytest.raises(ResolverError, match="not found"):
        RORFunderResolver(transport=FakeTransport({})).resolve(ROR_ID)


def test_founder_http_error_is_loud():
    transport = FakeTransport({ROR_URL: FakeResponse(status_code=500)})
    with pytest.raises(ResolverError, match="HTTP 500"):
        RORFunderResolver(transport=transport).resolve(ROR_ID)


def test_founder_transport_error_is_loud():
    class BoomTransport:
        def get(self, url):
            raise RuntimeError("connection refused")

    with pytest.raises(ResolverError, match="transport error"):
        RORFunderResolver(transport=BoomTransport()).resolve(ROR_ID)


def test_founder_non_json_body_is_loud():
    transport = FakeTransport({ROR_URL: FakeResponse(status_code=200)})
    with pytest.raises(ResolverError, match="not JSON"):
        RORFunderResolver(transport=transport).resolve(ROR_ID)


def test_founder_non_object_body_is_loud():
    transport = FakeTransport({ROR_URL: ["not", "an", "object"]})
    with pytest.raises(ResolverError, match="not a JSON object"):
        RORFunderResolver(transport=transport).resolve(ROR_ID)


def test_founder_direct_non_funder_record_is_loud():
    record = dict(ROR_RECORD, types=["nonprofit"])
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="not a funder record"):
        RORFunderResolver(transport=transport).resolve(ROR_ID)


def test_founder_record_without_types_is_loud():
    record = {k: v for k, v in ROR_RECORD.items() if k != "types"}
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="types"):
        RORFunderResolver(transport=transport).resolve(ROR_ID)


def test_founder_missing_name_is_loud():
    record = {"id": "https://ror.org/" + ROR_ID, "names": [],
              "types": ["funder"]}
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="no name"):
        RORFunderResolver(transport=transport).resolve(ROR_ID)


def test_founder_missing_identifier_is_loud():
    record = {"names": [{"value": ROR_NAME, "types": ["ror_display"]}],
              "types": ["funder"]}
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="no identifier"):
        RORFunderResolver(transport=transport).resolve(ROR_ID)


def test_founder_identifier_mismatch_is_loud():
    record = dict(ROR_RECORD, id="https://ror.org/0000000aa")
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="ROR mismatch"):
        RORFunderResolver(transport=transport).resolve(ROR_ID)


# -- name search ----------------------------------------------------------------


def test_founder_search_builds_the_query():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [FUNDER_ITEM]}})
    RORFunderResolver(transport=transport).resolve_name(ROR_NAME)
    assert transport.calls[0] == (
        ROR_SEARCH + "?" + urllib.parse.urlencode({"query": ROR_NAME}))


def test_founder_search_filters_out_non_funders_before_matching():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [NON_FUNDER_ITEM, FUNDER_ITEM]}})
    statements = RORFunderResolver(transport=transport).resolve_name(ROR_NAME)
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID


def test_founder_search_with_no_funder_candidates_is_loud():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [NON_FUNDER_ITEM]}})
    with pytest.raises(ResolverError, match="no ROR funder match"):
        RORFunderResolver(transport=transport).resolve_name(ROR_NAME)


def test_founder_search_prefers_the_exact_match_over_fuzzy_candidates():
    fuzzy = {
        "id": "https://ror.org/0000000aa",
        "names": [{"value": ROR_NAME + " e.V.", "types": ["ror_display"]}],
        "types": ["funder"],
    }
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [fuzzy, FUNDER_ITEM]}})
    statements = RORFunderResolver(transport=transport).resolve_name(ROR_NAME)
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID


def test_founder_search_with_ambiguous_exact_matches_is_loud():
    duplicate = dict(FUNDER_ITEM, id="https://ror.org/0000000aa")
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [FUNDER_ITEM, duplicate]}})
    with pytest.raises(ResolverError, match="ambiguous ROR match"):
        RORFunderResolver(transport=transport).resolve_name(ROR_NAME)


def test_founder_search_accepts_a_single_fuzzy_candidate():
    fuzzy = {
        "id": "https://ror.org/" + ROR_ID,
        "names": [{"value": ROR_NAME + " (DFG)", "types": ["ror_display"]}],
        "types": ["funder"],
    }
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": [fuzzy]}})
    statements = RORFunderResolver(transport=transport).resolve_name(ROR_NAME)
    assert statements[0].content["name"] == ROR_NAME + " (DFG)"


def test_founder_search_with_several_fuzzy_candidates_is_loud():
    items = [
        {"id": "https://ror.org/0000000aa",
         "names": [{"value": "Alpha Funder", "types": ["ror_display"]}],
         "types": ["funder"]},
        {"id": "https://ror.org/0000000bb",
         "names": [{"value": "Beta Funder", "types": ["ror_display"]}],
         "types": ["funder"]},
    ]
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": items}})
    with pytest.raises(ResolverError, match="ambiguous ROR match"):
        RORFunderResolver(transport=transport).resolve_name("Funder")


def test_founder_search_with_no_results_is_loud():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": []}})
    with pytest.raises(ResolverError, match="no ROR funder match"):
        RORFunderResolver(transport=transport).resolve_name("Nobody")


def test_founder_search_with_malformed_items_is_loud():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": "nope"}})
    with pytest.raises(ResolverError, match="malformed 'items'"):
        RORFunderResolver(transport=transport).resolve_name("Nobody")


def test_founder_search_candidate_with_an_invalid_id_is_loud():
    item = {"id": "not-a-ror",
            "names": [{"value": ROR_NAME, "types": ["ror_display"]}],
            "types": ["funder"]}
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": [item]}})
    with pytest.raises(ResolverError, match="without a valid id"):
        RORFunderResolver(transport=transport).resolve_name(ROR_NAME)


def test_founder_search_needs_a_name():
    with pytest.raises(ResolverError, match="needs a name"):
        RORFunderResolver(transport=FakeTransport({})).resolve_name("   ")


# -- payload handling -----------------------------------------------------------


def test_founder_payload_accepts_the_socket_pid_kind_shape():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [FUNDER_ITEM]}})
    statements = RORFunderResolver(transport=transport).resolve_payload({
        "project_id": "14",
        "pid_kind": "ror",
        "known": {"funder_name": ROR_NAME},
    })
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID


def test_founder_payload_accepts_a_direct_ror_known():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    statements = RORFunderResolver(transport=transport).resolve_payload({
        "project_id": "14",
        "pid_kind": "ror",
        "known": {"ror": ROR_ID},
    })
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID
    assert transport.calls == [ROR_URL]


def test_founder_payload_accepts_a_typed_ror_identifier():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    statements = RORFunderResolver(transport=transport).resolve_payload({
        "pid_kind": "ror",
        "known": {"identifier": {"identifier_type": "ror",
                                 "identifier_value": ROR_ID}},
    })
    assert statements[0].content["name"] == ROR_NAME


def test_founder_payload_accepts_a_pid_request_notification():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    notification = Notification.emit(
        kind="pid-request",
        statements=[Statement(
            iri="https://example.org/funder",
            content={"sought": "ror", "handle": ROR_ID})],
        project_id="14",
    ).to_dict()
    statements = RORFunderResolver(transport=transport).resolve_payload(
        notification)
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID
    assert transport.calls == [ROR_URL]


def test_founder_payload_accepts_the_legacy_request_form():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    statements = RORFunderResolver(transport=transport).resolve_payload({
        "request": {"sought": "ror", "handle": ROR_ID},
        "known": {},
        "project_id": "14",
    })
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID


def test_founder_payload_is_loud_on_a_foreign_pid_kind():
    resolver = RORFunderResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="not 'orcid'"):
        resolver.resolve_payload({
            "project_id": "14",
            "pid_kind": "orcid",
            "known": {"funder_name": ROR_NAME},
        })


def test_founder_payload_is_loud_on_a_foreign_sought_scheme():
    resolver = RORFunderResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="not 'orcid'"):
        resolver.resolve_payload({
            "request": {"sought": "orcid", "handle": ROR_ID},
            "known": {},
            "project_id": "14",
        })


def test_founder_payload_is_loud_on_an_empty_known():
    resolver = RORFunderResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="non-empty 'known'"):
        resolver.resolve_payload({
            "project_id": "14",
            "pid_kind": "ror",
            "known": {},
        })


def test_founder_payload_is_loud_on_known_without_a_funder():
    resolver = RORFunderResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="neither a ROR id nor a funder"):
        resolver.resolve_payload({
            "project_id": "14",
            "pid_kind": "ror",
            "known": {"title": "Headless"},
        })


def test_founder_payload_is_loud_on_a_non_mapping_payload():
    resolver = RORFunderResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="mapping"):
        resolver.resolve_payload("not a payload")  # type: ignore[arg-type]


# -- linkml-map method (REF-011 Wave 2) -----------------------------------------


def _funder_methods(record: dict) -> tuple:
    """Resolve ``record`` through the bespoke + linkml-map methods."""
    bespoke = RORFunderResolver(transport=FakeTransport({ROR_URL: record}),
                                method="bespoke")
    linkml_map = RORFunderResolver(transport=FakeTransport({ROR_URL: record}),
                                   method="linkml-map")
    return bespoke.resolve(ROR_ID), linkml_map.resolve(ROR_ID)


def test_founder_method_defaults_to_linkml_map():
    assert RORFunderResolver(transport=FakeTransport({})).method == \
        "linkml-map"


def test_founder_linkml_map_matches_bespoke_on_ror_record():
    bespoke, linkml_map = _funder_methods(ROR_RECORD)
    assert linkml_map == bespoke
    assert linkml_map[0].content == {
        "name": ROR_NAME,
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }


def test_founder_linkml_map_missing_name_is_loud():
    record = {"id": "https://ror.org/" + ROR_ID, "names": [],
              "types": ["funder"]}
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError,
                       match="no name|transformation failed"):
        RORFunderResolver(transport=transport, method="linkml-map").resolve(
            ROR_ID)


def test_founder_linkml_map_missing_identifier_is_loud():
    record = {"names": [{"value": ROR_NAME, "types": ["ror_display"]}],
              "types": ["funder"]}
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="no identifier"):
        RORFunderResolver(transport=transport, method="linkml-map").resolve(
            ROR_ID)


def test_founder_linkml_map_identifier_mismatch_is_loud():
    record = dict(ROR_RECORD, id="https://ror.org/0000000aa")
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="ROR mismatch"):
        RORFunderResolver(transport=transport, method="linkml-map").resolve(
            ROR_ID)


def test_founder_linkml_map_non_funder_record_is_loud():
    record = dict(ROR_RECORD, types=["nonprofit"])
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="not a funder record"):
        RORFunderResolver(transport=transport, method="linkml-map").resolve(
            ROR_ID)


def test_founder_linkml_map_resolve_name_maps_through_the_runner():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [FUNDER_ITEM]}})
    statements = RORFunderResolver(
        transport=transport, method="linkml-map").resolve_name(ROR_NAME)
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID
    assert statements[0].content == {
        "name": ROR_NAME,
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }


def test_unknown_founder_method_is_loud():
    with pytest.raises(ResolverError,
                       match="unknown ROR funder resolution method"):
        RORFunderResolver(transport=FakeTransport({}), method="regex-magic")
