"""Wiring + reaction tests for socket-publisher."""

from __future__ import annotations

import json

import pytest

from regimo_core.notifications import Notification
from regimo_core.registry import communication_model

from socket_publisher import declaration, publisher_socket
from socket_publisher.resolver import (
    ORCID_API,
    ORCID_SEARCH,
    ROR_API,
    ROR_IRI_BASE,
    PublisherResolver,
    ResolverError,
)
from socket_publisher.socket_wiring import (
    PID_REQUEST_TOPIC,
    PID_STATEMENTS_TOPIC,
)


class FakeBusClient:
    def __init__(self) -> None:
        self.published: list[tuple] = []

    def publish(self, topic, payload, header, flush=True) -> None:
        self.published.append((topic, payload, header))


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


ORCID_ID = "0000-0002-1825-0097"
ORCID_URL = ORCID_API + ORCID_ID
SEARCH_RESULT = {"expanded-result": [{"orcid-id": ORCID_ID}], "num-found": 1}
ORCID_RECORD = {
    "orcid-identifier": {"path": ORCID_ID},
    "person": {"name": {
        "given-names": {"value": "Jane"},
        "family-name": {"value": "Doe"},
        "credit-name": None,
    }},
    "activities-summary": {"employments": {"affiliation-group": [
        {"summaries": [{"employment-summary": {
            "organization": {"name": "KIT"}}}]}]}},
}


def _transport() -> FakeTransport:
    return FakeTransport({
        ORCID_SEARCH: SEARCH_RESULT,
        ORCID_URL: ORCID_RECORD,
    })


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


def _example_request() -> dict:
    return {"project_id": "14", "pid_kind": "orcid",
            "known": {"name": "Jane Doe", "affiliation": "KIT"}}


def _example_resolver(payload: dict) -> dict:
    return {"statements": [{"subject": "orcid:0000-0000-0000-0000",
                            "predicate": "is contributor of",
                            "object": "kit"}]}


def test_identity_is_declared() -> None:
    socket = publisher_socket()
    assert socket.socket_id == "socket-publisher"
    assert socket.state == "declared"


def test_declaration_is_json_serialisable() -> None:
    snapshot = declaration()
    assert json.loads(json.dumps(snapshot)) == snapshot
    assert snapshot["socket_id"] == "socket-publisher"
    description = publisher_socket()._spec.description
    assert "ORCID" in description and "ROR" in description


def test_topics_come_from_the_notification_registry() -> None:
    socket = publisher_socket().register(communication_model())
    assert {m.topic for m in socket.ingest_maps()} == {PID_REQUEST_TOPIC}
    assert {m.topic for m in socket.emit_maps()} == {PID_STATEMENTS_TOPIC}


def test_reaction_resolves_and_publishes() -> None:
    client = FakeBusClient()
    socket = publisher_socket(bus_client=client, resolver=_example_resolver)
    socket.register(communication_model())
    statements = socket.handle(PID_REQUEST_TOPIC, _example_request())
    assert statements["statements"]
    topic, payload, header = client.published[0]
    assert topic == PID_STATEMENTS_TOPIC
    assert header.schema_id == "regimo"


def test_reaction_with_default_resolver_is_loud_on_malformed_input() -> None:
    """The default resolver is real and loud: malformed input fails before
    any HTTP call (no network in tests)."""
    socket = publisher_socket()
    socket.register(communication_model())
    with pytest.raises(ResolverError, match="non-empty 'known'"):
        socket.handle(PID_REQUEST_TOPIC, {
            "project_id": "14", "pid_kind": "orcid", "known": {}})


def test_wiring_with_real_resolver_publishes_a_pid_notification() -> None:
    client = FakeBusClient()
    resolver = PublisherResolver(transport=_transport())
    socket = publisher_socket(bus_client=client, resolver=resolver)
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    notification = Notification.from_dict(result)
    assert notification.kind == "pid"
    assert notification.project_id == "14"
    assert notification.triggered_by == "socket-publisher"
    statement = notification.statements[0]
    assert statement.iri == "https://orcid.org/" + ORCID_ID
    assert statement.content["name"] == "Jane Doe"
    assert statement.content["affiliated_with"] == {"name": "KIT"}
    topic, payload, header = client.published[0]
    assert topic == PID_STATEMENTS_TOPIC
    assert header.schema_id == "regimo"
    assert "socket-publisher" in header.lineage
    assert Notification.from_dict(payload).notification_id == \
        notification.notification_id


def test_wiring_with_real_resolver_dry_run_returns_the_notification() -> None:
    socket = publisher_socket(
        resolver=PublisherResolver(transport=_transport()))
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    notification = Notification.from_dict(result)
    assert notification.statements[0].iri == \
        "https://orcid.org/" + ORCID_ID


def test_wiring_with_real_resolver_propagates_failure_loudly() -> None:
    socket = publisher_socket(
        resolver=PublisherResolver(transport=FakeTransport({})))
    socket.register(communication_model())
    with pytest.raises(ResolverError, match="not found"):
        socket.handle(PID_REQUEST_TOPIC, _example_request())


def test_default_method_derives_java_class_for_orcid_from_schema() -> None:
    ingest = publisher_socket().declaration()["ingest"][0]
    assert ingest["spec_ref"] == "orcid__to__regimo"
    assert ingest["impl_kind"] == "java-class"


def test_ror_default_derives_linkml_map_when_orcid_is_bespoke() -> None:
    ingest = publisher_socket(orcid_method="bespoke").declaration()["ingest"][0]
    assert ingest["spec_ref"] == "ror__to__regimo"
    assert ingest["impl_kind"] == "linkml-map"


def test_java_class_method_declares_impl_kind_and_resolves() -> None:
    client = FakeBusClient()
    resolver = PublisherResolver(transport=_transport(),
                                 orcid_method="java-class")
    socket = publisher_socket(bus_client=client, resolver=resolver,
                              orcid_method="java-class")
    socket.register(communication_model())
    ingest = socket.declaration()["ingest"][0]
    assert ingest["spec_ref"] == "orcid__to__regimo"
    assert ingest["impl_kind"] == "java-class"
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    statement = Notification.from_dict(result).statements[0]
    assert statement.content["name"] == "Jane Doe"
    assert statement.content["affiliated_with"] == {"name": "KIT"}
    assert client.published[0][0] == PID_STATEMENTS_TOPIC


def test_ror_linkml_map_method_declares_impl_kind_and_resolves() -> None:
    client = FakeBusClient()
    resolver = PublisherResolver(transport=FakeTransport({ROR_URL: ROR_RECORD}),
                                 orcid_method="bespoke",
                                 ror_method="linkml-map")
    socket = publisher_socket(bus_client=client, resolver=resolver,
                              orcid_method="bespoke",
                              ror_method="linkml-map")
    socket.register(communication_model())
    ingest = socket.declaration()["ingest"][0]
    assert ingest["spec_ref"] == "ror__to__regimo"
    assert ingest["impl_kind"] == "linkml-map"
    result = socket.handle(PID_REQUEST_TOPIC, {
        "project_id": "14", "pid_kind": "ror", "known": {"ror": ROR_ID}})
    statement = Notification.from_dict(result).statements[0]
    assert statement.iri == ROR_IRI_BASE + ROR_ID
    assert statement.content == {
        "name": "Deutsche Forschungsgemeinschaft",
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }
    assert client.published[0][0] == PID_STATEMENTS_TOPIC
