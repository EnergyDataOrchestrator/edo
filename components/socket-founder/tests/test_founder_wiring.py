"""Wiring + reaction tests for socket-founder."""

from __future__ import annotations

import json

import pytest

from regimo_core.notifications import Notification
from regimo_core.registry import communication_model

from socket_founder import declaration, founder_socket
from socket_founder.resolver import (
    ROR_IRI_BASE,
    ROR_SEARCH,
    RORFunderResolver,
    ResolverError,
)
from socket_founder.socket_wiring import (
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


ROR_ID = "018mejw64"
ROR_NAME = "Deutsche Forschungsgemeinschaft"
FUNDER_ITEM = {
    "id": "https://ror.org/" + ROR_ID,
    "names": [{"value": ROR_NAME, "types": ["ror_display", "label"]}],
    "types": ["funder", "nonprofit"],
}


def _transport() -> FakeTransport:
    return FakeTransport({ROR_SEARCH + "?": {"items": [FUNDER_ITEM]}})


def _example_request() -> dict:
    return {"project_id": "14", "pid_kind": "ror",
            "known": {"funder_name": ROR_NAME}}


def _example_resolver(payload: dict) -> dict:
    return {"statements": [{"subject": "ror:00xxxxx",
                            "predicate": "funds",
                            "object": "project-14"}]}


def test_identity_is_declared() -> None:
    socket = founder_socket()
    assert socket.socket_id == "socket-founder"
    assert socket.state == "declared"


def test_declaration_is_json_serialisable() -> None:
    snapshot = declaration()
    assert json.loads(json.dumps(snapshot)) == snapshot
    assert snapshot["socket_id"] == "socket-founder"
    description = founder_socket()._spec.description
    assert "ROR" in description and "funder" in description.lower()


def test_topics_come_from_the_notification_registry() -> None:
    socket = founder_socket().register(communication_model())
    assert {m.topic for m in socket.ingest_maps()} == {PID_REQUEST_TOPIC}
    assert {m.topic for m in socket.emit_maps()} == {PID_STATEMENTS_TOPIC}


def test_reaction_resolves_and_publishes() -> None:
    client = FakeBusClient()
    socket = founder_socket(bus_client=client, resolver=_example_resolver)
    socket.register(communication_model())
    statements = socket.handle(PID_REQUEST_TOPIC, _example_request())
    assert statements["statements"]
    topic, payload, header = client.published[0]
    assert topic == PID_STATEMENTS_TOPIC
    assert header.schema_id == "regimo"


def test_reaction_with_default_resolver_is_loud_on_malformed_input() -> None:
    """The default resolver is real and loud: malformed input fails before
    any HTTP call (no network in tests)."""
    socket = founder_socket()
    socket.register(communication_model())
    with pytest.raises(ResolverError, match="non-empty 'known'"):
        socket.handle(PID_REQUEST_TOPIC, {
            "project_id": "14", "pid_kind": "ror", "known": {}})


def test_wiring_with_real_resolver_publishes_a_pid_notification() -> None:
    client = FakeBusClient()
    resolver = RORFunderResolver(transport=_transport())
    socket = founder_socket(bus_client=client, resolver=resolver)
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    notification = Notification.from_dict(result)
    assert notification.kind == "pid"
    assert notification.project_id == "14"
    assert notification.triggered_by == "socket-founder"
    statement = notification.statements[0]
    assert statement.iri == ROR_IRI_BASE + ROR_ID
    assert statement.content == {
        "name": ROR_NAME,
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }
    topic, payload, header = client.published[0]
    assert topic == PID_STATEMENTS_TOPIC
    assert header.schema_id == "regimo"
    assert "socket-founder" in header.lineage
    assert Notification.from_dict(payload).notification_id == \
        notification.notification_id


def test_wiring_with_real_resolver_dry_run_returns_the_notification() -> None:
    socket = founder_socket(
        resolver=RORFunderResolver(transport=_transport()))
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    notification = Notification.from_dict(result)
    assert notification.statements[0].iri == ROR_IRI_BASE + ROR_ID


def test_wiring_with_real_resolver_propagates_failure_loudly() -> None:
    socket = founder_socket(
        resolver=RORFunderResolver(transport=FakeTransport({})))
    socket.register(communication_model())
    with pytest.raises(ResolverError, match="not found"):
        socket.handle(PID_REQUEST_TOPIC, _example_request())


def test_default_method_derives_linkml_map_from_schema() -> None:
    ingest = founder_socket().declaration()["ingest"][0]
    assert ingest["spec_ref"] == "ror__to__regimo"
    assert ingest["impl_kind"] == "linkml-map"


def test_linkml_map_method_declares_impl_kind_and_resolves() -> None:
    client = FakeBusClient()
    resolver = RORFunderResolver(transport=_transport(), method="linkml-map")
    socket = founder_socket(bus_client=client, resolver=resolver,
                            ror_method="linkml-map")
    socket.register(communication_model())
    ingest = socket.declaration()["ingest"][0]
    assert ingest["spec_ref"] == "ror__to__regimo"
    assert ingest["impl_kind"] == "linkml-map"
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    statement = Notification.from_dict(result).statements[0]
    assert statement.iri == ROR_IRI_BASE + ROR_ID
    assert statement.content == {
        "name": ROR_NAME,
        "identifier": {"identifier_value": ROR_ID,
                       "identifier_type": "ror"},
    }
    assert client.published[0][0] == PID_STATEMENTS_TOPIC
