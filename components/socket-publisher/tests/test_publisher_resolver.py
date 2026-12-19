"""Resolver tests for socket-publisher (fake transport, no network)."""

from __future__ import annotations

import urllib.parse

import pytest

from regimo_core.notifications import Notification, Statement

from socket_publisher.resolver import (
    ORCID_API,
    ORCID_IRI_BASE,
    ORCID_MAPPING,
    ORCID_SEARCH,
    ROR_API,
    ROR_IRI_BASE,
    ROR_MAPPING,
    ROR_SEARCH,
    SERVICE_MAPPINGS,
    ORCIDResolver,
    PublisherResolver,
    RORResolver,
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


# -- ORCID fixtures -------------------------------------------------------------

ORCID_ID = "0000-0002-1825-0097"
ORCID_URL = ORCID_API + ORCID_ID
ORG_RINGGOLD = {
    "name": "Wesleyan University",
    "disambiguated-organization": {
        "disambiguated-organization-identifier": "5468",
        "disambiguation-source": "RINGGOLD",
    },
}
ORG_ROR = {
    "name": "Karlsruhe Institute of Technology",
    "disambiguated-organization": {
        "disambiguated-organization-identifier": "https://ror.org/04t5xt781",
        "disambiguation-source": "ROR",
    },
}


def _orcid_record(orcid: str = ORCID_ID, given: str = "Josiah",
                  family: str = "Carberry", credit: str = "",
                  organization=None) -> dict:
    record = {
        "orcid-identifier": {"path": orcid},
        "person": {"name": {
            "given-names": {"value": given} if given else None,
            "family-name": {"value": family} if family else None,
            "credit-name": {"value": credit} if credit else None,
        }},
        "activities-summary": {"employments": {"affiliation-group": []}},
    }
    if organization is not None:
        record["activities-summary"]["employments"]["affiliation-group"] = [
            {"summaries": [{"employment-summary": {
                "organization": organization}}]}]
    return record


ORCID_RECORD = _orcid_record(organization=ORG_RINGGOLD)
SEARCH_RESULT = {"expanded-result": [{"orcid-id": ORCID_ID}], "num-found": 1}

# -- ROR fixtures ---------------------------------------------------------------

ROR_ID = "018mejw64"
ROR_URL = ROR_API + ROR_ID
ROR_RECORD = {
    "id": "https://ror.org/" + ROR_ID,
    "names": [
        {"value": "DFG", "types": ["acronym"]},
        {"value": "Deutsche Forschungsgemeinschaft",
         "types": ["ror_display", "label"]},
    ],
    "types": ["funder", "nonprofit"],
}
ROR_SEARCH_ITEM = {
    "id": "https://ror.org/" + ROR_ID,
    "names": [{"value": "Deutsche Forschungsgemeinschaft",
               "types": ["ror_display", "label"]}],
    "types": ["funder", "nonprofit"],
}
ROR_SEARCH_URL_PREFIX = ROR_SEARCH + "?"


# -- ORCID direct resolution ----------------------------------------------------


def test_orcid_resolves_onto_a_regimo_person():
    transport = FakeTransport({ORCID_URL: ORCID_RECORD})
    statements = ORCIDResolver(transport=transport).resolve(ORCID_ID)
    assert len(statements) == 1
    statement = statements[0]
    assert statement.iri == ORCID_IRI_BASE + ORCID_ID
    assert statement.content == {
        "name": "Josiah Carberry",
        "affiliated_with": {"name": "Wesleyan University"},
        "identifier": {"identifier_value": ORCID_ID,
                       "identifier_type": "orcid"},
    }
    assert transport.calls == [ORCID_URL]


def test_orcid_prefix_is_stripped_before_fetching():
    transport = FakeTransport({ORCID_URL: ORCID_RECORD})
    ORCIDResolver(transport=transport).resolve(
        "https://orcid.org/" + ORCID_ID)
    assert transport.calls == [ORCID_URL]


def test_orcid_credit_name_takes_precedence_over_given_and_family():
    record = _orcid_record(credit="J. Carberry")
    transport = FakeTransport({ORCID_URL: record})
    statements = ORCIDResolver(transport=transport).resolve(ORCID_ID)
    assert statements[0].content["name"] == "J. Carberry"


def test_orcid_affiliation_keeps_a_ror_identifier_only_from_a_ror_source():
    record = _orcid_record(organization=ORG_ROR)
    transport = FakeTransport({ORCID_URL: record})
    statements = ORCIDResolver(transport=transport).resolve(ORCID_ID)
    assert statements[0].content["affiliated_with"] == {
        "name": "Karlsruhe Institute of Technology",
        "identifier": {"identifier_value": "04t5xt781",
                       "identifier_type": "ror"},
    }


def test_orcid_affiliation_drops_a_ringgold_identifier():
    transport = FakeTransport({ORCID_URL: ORCID_RECORD})
    statements = ORCIDResolver(transport=transport).resolve(ORCID_ID)
    assert statements[0].content["affiliated_with"] == {
        "name": "Wesleyan University"}


def test_orcid_resolver_emits_only_regimo_person_slots():
    transport = FakeTransport({ORCID_URL: ORCID_RECORD})
    content = ORCIDResolver(transport=transport).resolve(ORCID_ID)[0].content
    assert set(content) <= {"name", "mbox", "identifier", "affiliated_with"}


def test_the_declarative_orcid_mapping_table_is_declared():
    assert ORCID_MAPPING in SERVICE_MAPPINGS
    assert ORCID_MAPPING.name == "orcid"
    assert ORCID_MAPPING.api_prefix == ORCID_API
    assert ORCID_MAPPING.search_prefix == ORCID_SEARCH
    assert ORCID_MAPPING.identifier_path == "orcid-identifier/path"
    assert ORCID_MAPPING.iri_base == ORCID_IRI_BASE


def test_invalid_orcid_is_loud():
    with pytest.raises(ResolverError, match="not a valid ORCID"):
        ORCIDResolver(transport=FakeTransport({})).resolve("1234")


def test_empty_orcid_is_loud():
    with pytest.raises(ResolverError, match="needs an ORCID"):
        ORCIDResolver(transport=FakeTransport({})).resolve("   ")


def test_unknown_orcid_is_loud():
    with pytest.raises(ResolverError, match="not found"):
        ORCIDResolver(transport=FakeTransport({})).resolve(ORCID_ID)


def test_orcid_http_error_is_loud():
    transport = FakeTransport({ORCID_URL: FakeResponse(status_code=500)})
    with pytest.raises(ResolverError, match="HTTP 500"):
        ORCIDResolver(transport=transport).resolve(ORCID_ID)


def test_orcid_transport_error_is_loud():
    class BoomTransport:
        def get(self, url):
            raise RuntimeError("connection refused")

    with pytest.raises(ResolverError, match="transport error"):
        ORCIDResolver(transport=BoomTransport()).resolve(ORCID_ID)


def test_orcid_non_json_body_is_loud():
    transport = FakeTransport({ORCID_URL: FakeResponse(status_code=200)})
    with pytest.raises(ResolverError, match="not JSON"):
        ORCIDResolver(transport=transport).resolve(ORCID_ID)


def test_orcid_non_object_body_is_loud():
    transport = FakeTransport({ORCID_URL: ["not", "an", "object"]})
    with pytest.raises(ResolverError, match="not a JSON object"):
        ORCIDResolver(transport=transport).resolve(ORCID_ID)


def test_orcid_missing_name_is_loud():
    record = _orcid_record(given="", family="", credit="")
    transport = FakeTransport({ORCID_URL: record})
    with pytest.raises(ResolverError, match="no name"):
        ORCIDResolver(transport=transport).resolve(ORCID_ID)


def test_orcid_missing_identifier_is_loud():
    record = _orcid_record()
    del record["orcid-identifier"]
    transport = FakeTransport({ORCID_URL: record})
    with pytest.raises(ResolverError, match="no persistent identifier"):
        ORCIDResolver(transport=transport).resolve(ORCID_ID)


def test_orcid_identifier_mismatch_is_loud():
    record = _orcid_record(orcid="0000-0002-1694-233X")
    transport = FakeTransport({ORCID_URL: record})
    with pytest.raises(ResolverError, match="ORCID mismatch"):
        ORCIDResolver(transport=transport).resolve(ORCID_ID)


# -- ORCID java-class method (REF-012 Wave 2) ------------------------------------


def _orcid_methods(record: dict) -> tuple:
    """Resolve ``record`` through the bespoke + java-class methods."""
    bespoke = ORCIDResolver(transport=FakeTransport({ORCID_URL: record}),
                            method="bespoke")
    java_class = ORCIDResolver(transport=FakeTransport({ORCID_URL: record}),
                               method="java-class")
    return bespoke.resolve(ORCID_ID), java_class.resolve(ORCID_ID)


def test_orcid_method_defaults_to_java_class():
    assert ORCIDResolver(transport=FakeTransport({})).method == "java-class"


def test_orcid_java_class_matches_bespoke_on_ringgold_affiliation():
    bespoke, java_class = _orcid_methods(ORCID_RECORD)
    assert java_class == bespoke
    assert java_class[0].content == {
        "name": "Josiah Carberry",
        "affiliated_with": {"name": "Wesleyan University"},
        "identifier": {"identifier_value": ORCID_ID,
                       "identifier_type": "orcid"},
    }


def test_orcid_java_class_matches_bespoke_on_ror_affiliation():
    bespoke, java_class = _orcid_methods(_orcid_record(organization=ORG_ROR))
    assert java_class == bespoke
    assert java_class[0].content["affiliated_with"] == {
        "name": "Karlsruhe Institute of Technology",
        "identifier": {"identifier_value": "04t5xt781",
                       "identifier_type": "ror"},
    }


def test_orcid_java_class_matches_bespoke_on_credit_name():
    bespoke, java_class = _orcid_methods(_orcid_record(credit="J. Carberry"))
    assert java_class == bespoke
    assert java_class[0].content["name"] == "J. Carberry"


def test_orcid_java_class_matches_bespoke_without_affiliation():
    bespoke, java_class = _orcid_methods(_orcid_record())
    assert java_class == bespoke
    assert java_class[0].content == {
        "name": "Josiah Carberry",
        "identifier": {"identifier_value": ORCID_ID,
                       "identifier_type": "orcid"},
    }


def test_orcid_java_class_missing_name_is_loud():
    record = _orcid_record(given="", family="", credit="")
    transport = FakeTransport({ORCID_URL: record})
    with pytest.raises(ResolverError, match="no name"):
        ORCIDResolver(transport=transport, method="java-class").resolve(
            ORCID_ID)


def test_orcid_java_class_missing_identifier_is_loud():
    record = _orcid_record()
    del record["orcid-identifier"]
    transport = FakeTransport({ORCID_URL: record})
    with pytest.raises(ResolverError, match="no persistent identifier"):
        ORCIDResolver(transport=transport, method="java-class").resolve(
            ORCID_ID)


def test_unknown_orcid_method_is_loud():
    with pytest.raises(ResolverError, match="unknown ORCID resolution method"):
        ORCIDResolver(transport=FakeTransport({}), method="regex-magic")


def test_publisher_resolver_forwards_the_orcid_method():
    transport = FakeTransport({ORCID_URL: ORCID_RECORD})
    resolver = PublisherResolver(transport=transport, orcid_method="java-class")
    statements = resolver.resolve_payload(
        {"pid_kind": "orcid", "known": {"orcid": ORCID_ID}})
    assert statements[0].content == {
        "name": "Josiah Carberry",
        "affiliated_with": {"name": "Wesleyan University"},
        "identifier": {"identifier_value": ORCID_ID,
                       "identifier_type": "orcid"},
    }


# -- ORCID name search ----------------------------------------------------------


def _query_of(url: str) -> dict:
    return urllib.parse.parse_qs(urllib.parse.urlparse(url).query)


def test_orcid_name_search_builds_the_verified_query_and_resolves():
    transport = FakeTransport({
        ORCID_SEARCH: SEARCH_RESULT,
        ORCID_URL: ORCID_RECORD,
    })
    statements = ORCIDResolver(transport=transport).resolve_name(
        "Josiah Carberry")
    assert statements[0].iri == ORCID_IRI_BASE + ORCID_ID
    query = _query_of(transport.calls[0])
    assert query["q"] == ['given-names:"Josiah" AND family-name:"Carberry"']
    assert query["rows"] == ["5"]
    assert transport.calls[1] == ORCID_URL


def test_orcid_name_search_adds_the_affiliation_condition():
    transport = FakeTransport({
        ORCID_SEARCH: SEARCH_RESULT,
        ORCID_URL: ORCID_RECORD,
    })
    ORCIDResolver(transport=transport).resolve_name(
        "Josiah Carberry", "Wesleyan University")
    query = _query_of(transport.calls[0])
    assert query["q"] == [
        'given-names:"Josiah" AND family-name:"Carberry" AND '
        'affiliation-org-name:"Wesleyan University"']


def test_orcid_name_search_accepts_comma_separated_names():
    transport = FakeTransport({
        ORCID_SEARCH: SEARCH_RESULT,
        ORCID_URL: ORCID_RECORD,
    })
    ORCIDResolver(transport=transport).resolve_name("Carberry, Josiah")
    query = _query_of(transport.calls[0])
    assert query["q"] == ['given-names:"Josiah" AND family-name:"Carberry"']


def test_orcid_name_search_without_a_match_is_loud():
    transport = FakeTransport({
        ORCID_SEARCH: {"expanded-result": [], "num-found": 0}})
    with pytest.raises(ResolverError, match="no ORCID match"):
        ORCIDResolver(transport=transport).resolve_name("Josiah Carberry")


def test_orcid_name_search_with_several_matches_is_loud():
    transport = FakeTransport({ORCID_SEARCH: {
        "expanded-result": [
            {"orcid-id": ORCID_ID},
            {"orcid-id": "0000-0002-1694-233X"},
        ],
        "num-found": 2,
    }})
    with pytest.raises(ResolverError, match="ambiguous ORCID match"):
        ORCIDResolver(transport=transport).resolve_name("Josiah Carberry")


def test_orcid_name_search_with_hidden_ambiguity_is_loud():
    transport = FakeTransport({ORCID_SEARCH: {
        "expanded-result": [{"orcid-id": ORCID_ID}],
        "num-found": 2,
    }})
    with pytest.raises(ResolverError, match="ambiguous ORCID match"):
        ORCIDResolver(transport=transport).resolve_name("Josiah Carberry")


def test_orcid_name_search_with_malformed_results_is_loud():
    transport = FakeTransport({ORCID_SEARCH: {"expanded-result": "nope"}})
    with pytest.raises(ResolverError, match="malformed 'expanded-result'"):
        ORCIDResolver(transport=transport).resolve_name("Josiah Carberry")


def test_orcid_name_search_with_malformed_num_found_is_loud():
    transport = FakeTransport({ORCID_SEARCH: {
        "expanded-result": [{"orcid-id": ORCID_ID}],
        "num-found": "many",
    }})
    with pytest.raises(ResolverError, match="malformed 'num-found'"):
        ORCIDResolver(transport=transport).resolve_name("Josiah Carberry")


def test_orcid_name_search_candidate_without_an_id_is_loud():
    transport = FakeTransport({ORCID_SEARCH: {
        "expanded-result": [{"given-names": "Josiah"}],
        "num-found": 1,
    }})
    with pytest.raises(ResolverError, match="without an orcid-id"):
        ORCIDResolver(transport=transport).resolve_name("Josiah Carberry")


def test_orcid_name_search_needs_a_full_name():
    transport = FakeTransport({})
    with pytest.raises(ResolverError, match="given name and a family name"):
        ORCIDResolver(transport=transport).resolve_name("Josiah")
    assert transport.calls == []


def test_orcid_name_search_needs_a_name():
    with pytest.raises(ResolverError, match="needs a name"):
        ORCIDResolver(transport=FakeTransport({})).resolve_name("   ")


# -- ROR direct resolution ------------------------------------------------------


def test_ror_resolves_onto_a_regimo_organization():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    statements = RORResolver(transport=transport).resolve(ROR_ID)
    assert len(statements) == 1
    statement = statements[0]
    assert statement.iri == ROR_IRI_BASE + ROR_ID
    assert statement.content == {
        "name": "Deutsche Forschungsgemeinschaft",
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }
    assert transport.calls == [ROR_URL]


def test_ror_prefix_is_stripped_before_fetching():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    RORResolver(transport=transport).resolve("https://ror.org/" + ROR_ID)
    assert transport.calls == [ROR_URL]


def test_ror_selects_the_ror_display_name_not_the_first_alias():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    content = RORResolver(transport=transport).resolve(ROR_ID)[0].content
    assert content["name"] == "Deutsche Forschungsgemeinschaft"


def test_ror_falls_back_to_label_then_first_name():
    label_only = {"id": "https://ror.org/" + ROR_ID, "names": [
        {"value": "Alias", "types": ["alias"]},
        {"value": "Label Name", "types": ["label"]},
    ]}
    transport = FakeTransport({ROR_URL: label_only})
    assert RORResolver(transport=transport).resolve(ROR_ID)[0].content[
        "name"] == "Label Name"
    first_only = {"id": "https://ror.org/" + ROR_ID,
                  "names": [{"value": "First Name", "types": ["alias"]}]}
    transport = FakeTransport({ROR_URL: first_only})
    assert RORResolver(transport=transport).resolve(ROR_ID)[0].content[
        "name"] == "First Name"


def test_the_declarative_ror_mapping_table_is_declared():
    assert ROR_MAPPING in SERVICE_MAPPINGS
    assert ROR_MAPPING.name == "ror"
    assert ROR_MAPPING.api_prefix == ROR_API
    assert ROR_MAPPING.search_prefix == ROR_SEARCH
    assert ROR_MAPPING.identifier_path == "id"
    assert ROR_MAPPING.iri_base == ROR_IRI_BASE


def test_invalid_ror_is_loud():
    with pytest.raises(ResolverError, match="not a valid ROR"):
        RORResolver(transport=FakeTransport({})).resolve("not-a-ror")


def test_empty_ror_is_loud():
    with pytest.raises(ResolverError, match="needs a ROR"):
        RORResolver(transport=FakeTransport({})).resolve("   ")


def test_unknown_ror_is_loud():
    with pytest.raises(ResolverError, match="not found"):
        RORResolver(transport=FakeTransport({})).resolve(ROR_ID)


def test_ror_http_error_is_loud():
    transport = FakeTransport({ROR_URL: FakeResponse(status_code=503)})
    with pytest.raises(ResolverError, match="HTTP 503"):
        RORResolver(transport=transport).resolve(ROR_ID)


def test_ror_transport_error_is_loud():
    class BoomTransport:
        def get(self, url):
            raise RuntimeError("connection refused")

    with pytest.raises(ResolverError, match="transport error"):
        RORResolver(transport=BoomTransport()).resolve(ROR_ID)


def test_ror_non_json_body_is_loud():
    transport = FakeTransport({ROR_URL: FakeResponse(status_code=200)})
    with pytest.raises(ResolverError, match="not JSON"):
        RORResolver(transport=transport).resolve(ROR_ID)


def test_ror_non_object_body_is_loud():
    transport = FakeTransport({ROR_URL: 42})
    with pytest.raises(ResolverError, match="not a JSON object"):
        RORResolver(transport=transport).resolve(ROR_ID)


def test_ror_missing_name_is_loud():
    transport = FakeTransport({
        ROR_URL: {"id": "https://ror.org/" + ROR_ID, "names": []}})
    with pytest.raises(ResolverError, match="no name"):
        RORResolver(transport=transport).resolve(ROR_ID)


def test_ror_missing_identifier_is_loud():
    transport = FakeTransport({
        ROR_URL: {"names": [{"value": "X", "types": ["ror_display"]}]}})
    with pytest.raises(ResolverError, match="no identifier"):
        RORResolver(transport=transport).resolve(ROR_ID)


def test_ror_identifier_mismatch_is_loud():
    record = dict(ROR_RECORD, id="https://ror.org/0000000aa")
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="ROR mismatch"):
        RORResolver(transport=transport).resolve(ROR_ID)


# -- ROR linkml-map method (REF-011 Wave 2) --------------------------------------


def _ror_methods(record: dict) -> tuple:
    """Resolve ``record`` through the bespoke + linkml-map methods."""
    bespoke = RORResolver(transport=FakeTransport({ROR_URL: record}),
                          method="bespoke")
    linkml_map = RORResolver(transport=FakeTransport({ROR_URL: record}),
                             method="linkml-map")
    return bespoke.resolve(ROR_ID), linkml_map.resolve(ROR_ID)


def test_ror_method_defaults_to_linkml_map():
    assert RORResolver(transport=FakeTransport({})).method == "linkml-map"


def test_ror_linkml_map_matches_bespoke():
    bespoke, linkml_map = _ror_methods(ROR_RECORD)
    assert linkml_map == bespoke
    assert linkml_map[0].content == {
        "name": "Deutsche Forschungsgemeinschaft",
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }


def test_ror_linkml_map_missing_name_is_loud():
    record = {"id": "https://ror.org/" + ROR_ID, "names": [],
              "types": ["funder"]}
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="no name|transformation failed"):
        RORResolver(transport=transport, method="linkml-map").resolve(ROR_ID)


def test_ror_linkml_map_missing_identifier_is_loud():
    record = dict(ROR_RECORD)
    del record["id"]
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="no identifier"):
        RORResolver(transport=transport, method="linkml-map").resolve(ROR_ID)


def test_ror_linkml_map_identifier_mismatch_is_loud():
    record = dict(ROR_RECORD, id="https://ror.org/0000000aa")
    transport = FakeTransport({ROR_URL: record})
    with pytest.raises(ResolverError, match="ROR mismatch"):
        RORResolver(transport=transport, method="linkml-map").resolve(ROR_ID)


def test_unknown_ror_method_is_loud():
    with pytest.raises(ResolverError, match="unknown ROR resolution method"):
        RORResolver(transport=FakeTransport({}), method="regex-magic")


def test_publisher_resolver_forwards_the_ror_method():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    resolver = PublisherResolver(transport=transport, ror_method="linkml-map")
    statements = resolver.resolve_payload(
        {"pid_kind": "ror", "known": {"ror": ROR_ID}})
    assert statements[0].content == {
        "name": "Deutsche Forschungsgemeinschaft",
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }


# -- ROR name search ------------------------------------------------------------


def test_ror_name_search_prefers_the_exact_match():
    other = {
        "id": "https://ror.org/0000000aa",
        "names": [{"value": "Other Org", "types": ["ror_display"]}],
        "types": ["nonprofit"],
    }
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [other, ROR_SEARCH_ITEM]}})
    statements = RORResolver(transport=transport).resolve_name(
        "Deutsche Forschungsgemeinschaft")
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID
    assert transport.calls[0] == (
        ROR_SEARCH + "?" + urllib.parse.urlencode(
            {"query": "Deutsche Forschungsgemeinschaft"}))


def test_ror_name_search_accepts_a_single_fuzzy_candidate():
    item = {"id": "https://ror.org/" + ROR_ID,
            "names": [{"value": "Deutsche Forschungsgemeinschaft (DFG)",
                       "types": ["ror_display"]}],
            "types": ["funder"]}
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": [item]}})
    statements = RORResolver(transport=transport).resolve_name(
        "Deutsche Forschungsgemeinschaft")
    assert statements[0].content["name"] == \
        "Deutsche Forschungsgemeinschaft (DFG)"


def test_ror_name_search_with_several_fuzzy_candidates_is_loud():
    items = [
        {"id": "https://ror.org/0000000aa",
         "names": [{"value": "Alpha Org", "types": ["ror_display"]}]},
        {"id": "https://ror.org/0000000bb",
         "names": [{"value": "Beta Org", "types": ["ror_display"]}]},
    ]
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": items}})
    with pytest.raises(ResolverError, match="ambiguous ROR match"):
        RORResolver(transport=transport).resolve_name("Org")


def test_ror_name_search_with_no_results_is_loud():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": []}})
    with pytest.raises(ResolverError, match="no ROR"):
        RORResolver(transport=transport).resolve_name("Nobody")


def test_ror_name_search_with_malformed_items_is_loud():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": "nope"}})
    with pytest.raises(ResolverError, match="malformed 'items'"):
        RORResolver(transport=transport).resolve_name("Nobody")


def test_ror_name_search_candidate_with_an_invalid_id_is_loud():
    item = {"id": "not-a-ror",
            "names": [{"value": "Deutsche Forschungsgemeinschaft",
                       "types": ["ror_display"]}]}
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {"items": [item]}})
    with pytest.raises(ResolverError, match="without a valid id"):
        RORResolver(transport=transport).resolve_name(
            "Deutsche Forschungsgemeinschaft")


# -- PublisherResolver dispatch -------------------------------------------------


def test_publisher_dispatch_legacy_orcid_name_with_affiliation():
    transport = FakeTransport({
        ORCID_SEARCH: SEARCH_RESULT,
        ORCID_URL: ORCID_RECORD,
    })
    statements = PublisherResolver(transport=transport).resolve_payload({
        "project_id": "14",
        "pid_kind": "orcid",
        "known": {"name": "Josiah Carberry",
                  "affiliation": "Wesleyan University"},
    })
    assert statements[0].iri == ORCID_IRI_BASE + ORCID_ID
    query = _query_of(transport.calls[0])
    assert "affiliation-org-name:" in query["q"][0]


def test_publisher_dispatch_legacy_ror_organization_name():
    transport = FakeTransport({ROR_SEARCH_URL_PREFIX: {
        "items": [ROR_SEARCH_ITEM]}})
    statements = PublisherResolver(transport=transport).resolve_payload({
        "project_id": "14",
        "pid_kind": "ror",
        "known": {"organization_name": "Deutsche Forschungsgemeinschaft"},
    })
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID


def test_publisher_dispatch_inferred_orcid_known():
    transport = FakeTransport({ORCID_URL: ORCID_RECORD})
    statements = PublisherResolver(transport=transport).resolve_payload({
        "known": {"orcid": ORCID_ID}})
    assert statements[0].iri == ORCID_IRI_BASE + ORCID_ID
    assert transport.calls == [ORCID_URL]


def test_publisher_dispatch_inferred_ror_known():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    statements = PublisherResolver(transport=transport).resolve_payload({
        "known": {"ror": ROR_ID}})
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID
    assert transport.calls == [ROR_URL]


def test_publisher_dispatch_inferred_person_name():
    transport = FakeTransport({
        ORCID_SEARCH: SEARCH_RESULT,
        ORCID_URL: ORCID_RECORD,
    })
    statements = PublisherResolver(transport=transport).resolve_payload({
        "known": {"name": "Josiah Carberry"}})
    assert statements[0].iri == ORCID_IRI_BASE + ORCID_ID


def test_publisher_dispatch_is_loud_on_a_foreign_pid_kind():
    resolver = PublisherResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="not 'doi'"):
        resolver.resolve_payload({
            "project_id": "14",
            "pid_kind": "doi",
            "known": {"doi": "10.5445/IR/1000162908"},
        })


def test_publisher_dispatch_is_loud_on_an_empty_known():
    resolver = PublisherResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="non-empty 'known'"):
        resolver.resolve_payload({
            "project_id": "14",
            "pid_kind": "orcid",
            "known": {},
        })


def test_publisher_dispatch_is_loud_when_the_scheme_is_indeterminate():
    resolver = PublisherResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="cannot tell whether"):
        resolver.resolve_payload({"known": {"title": "Headless"}})


def test_publisher_dispatch_is_loud_on_a_non_mapping_payload():
    resolver = PublisherResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="mapping"):
        resolver.resolve_payload("not a payload")  # type: ignore[arg-type]


def test_publisher_dispatch_accepts_the_legacy_request_form():
    transport = FakeTransport({ORCID_URL: ORCID_RECORD})
    statements = PublisherResolver(transport=transport).resolve_payload({
        "request": {"sought": "orcid", "handle": ORCID_ID},
        "known": {},
        "project_id": "14",
    })
    assert statements[0].iri == ORCID_IRI_BASE + ORCID_ID
    assert transport.calls == [ORCID_URL]


def test_publisher_dispatch_accepts_a_pid_request_notification_for_ror():
    transport = FakeTransport({ROR_URL: ROR_RECORD})
    notification = Notification.emit(
        kind="pid-request",
        statements=[Statement(
            iri="https://example.org/organization",
            content={"sought": "ror", "handle": ROR_ID})],
        project_id="14",
    ).to_dict()
    statements = PublisherResolver(transport=transport).resolve_payload(
        notification)
    assert statements[0].iri == ROR_IRI_BASE + ROR_ID
    assert transport.calls == [ROR_URL]


def test_publisher_dispatch_is_loud_on_a_foreign_sought_scheme():
    resolver = PublisherResolver(transport=FakeTransport({}))
    with pytest.raises(ResolverError, match="not 'doi'"):
        resolver.resolve_payload({
            "request": {"sought": "doi", "handle": "10.5445/IR/1000162908"},
            "known": {},
            "project_id": "14",
        })
