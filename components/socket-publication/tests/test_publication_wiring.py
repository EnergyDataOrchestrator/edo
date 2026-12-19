"""Wiring + reaction tests for socket-publication.

The reaction is driven by the engine in core
(:func:`regimo_core.consume.run_consuming_loop`) — these tests prove the
wiring feeds it: request in on ``edo.pid.request.v1``, resolver runs,
statements out on ``edo.pid.v1``.
"""

from __future__ import annotations

import json

import pytest

from regimo_core.consume import run_consuming_loop
from regimo_core.notifications import Notification
from regimo_core.registry import communication_model

from socket_publication import declaration, publication_socket
from socket_publication.resolver import (
    DATACITE_API,
    DataCiteResolver,
    ResolverError,
)
from socket_publication.socket_wiring import (
    PID_REQUEST_TOPIC,
    PID_STATEMENTS_TOPIC,
)


class FakeBusClient:
    """Records publications (the transport half, duck-typed)."""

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
    """Routes fake GETs by URL prefix (no network)."""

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
RECORD = {"data": {"attributes": {
    "doi": DOI.lower(),
    "titles": [{"title": TITLE}],
}}}


def _transport() -> FakeTransport:
    return FakeTransport({RECORD_URL: RECORD})


def _example_request() -> dict:
    return {
        "project_id": "14",
        "pid_kind": "doi",
        "known": {"doi": DOI},
    }


def _example_resolver(payload: dict) -> dict:
    # Stand-in for the legacy callable resolver contract (pass-through).
    return {"statements": [{"subject": "doi:" + payload["known"]["doi"],
                            "predicate": "is publication of",
                            "object": "kit"}]}


def test_identity_is_declared() -> None:
    socket = publication_socket()
    assert socket.socket_id == "socket-publication"
    assert socket.state == "declared"


def test_declaration_is_json_serialisable() -> None:
    snapshot = declaration()
    assert json.loads(json.dumps(snapshot)) == snapshot
    assert snapshot["socket_id"] == "socket-publication"
    assert "DataCite" in publication_socket()._spec.description


def test_topics_come_from_the_notification_registry() -> None:
    """Both maps name the registry-declared topics (SSOT), and registering
    against the communication model records subscription + publication."""
    model = communication_model()
    socket = publication_socket().register(model)
    assert {m.topic for m in socket.ingest_maps()} == {PID_REQUEST_TOPIC}
    assert {m.topic for m in socket.emit_maps()} == {PID_STATEMENTS_TOPIC}
    assert socket.socket_id in model.subscribers(PID_REQUEST_TOPIC)
    assert {p.topic for p in model.publications(socket.socket_id)} == {
        PID_STATEMENTS_TOPIC}


def test_reaction_resolves_and_publishes() -> None:
    client = FakeBusClient()
    socket = publication_socket(bus_client=client,
                                resolver=_example_resolver)
    socket.register(communication_model())
    statements = socket.handle(PID_REQUEST_TOPIC, _example_request())
    assert statements["statements"]
    assert len(client.published) == 1
    topic, payload, header = client.published[0]
    assert topic == PID_STATEMENTS_TOPIC
    assert header.schema_id == "regimo"
    assert "socket-publication" in header.lineage


def test_reaction_without_bus_client_is_a_dry_run() -> None:
    socket = publication_socket(resolver=_example_resolver)
    socket.register(communication_model())
    statements = socket.handle(PID_REQUEST_TOPIC, _example_request())
    assert statements["statements"]


def test_reaction_with_default_resolver_is_loud_on_malformed_input() -> None:
    """The default resolver is real and loud: malformed input fails before
    any HTTP call (no network in tests)."""
    socket = publication_socket()
    socket.register(communication_model())
    with pytest.raises(ResolverError, match="non-empty"):
        socket.handle(PID_REQUEST_TOPIC, {
            "project_id": "14", "pid_kind": "doi", "known": {}})


def test_wiring_with_real_resolver_publishes_a_pid_notification() -> None:
    client = FakeBusClient()
    resolver = DataCiteResolver(transport=_transport())
    socket = publication_socket(bus_client=client, resolver=resolver)
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    notification = Notification.from_dict(result)
    assert notification.kind == "pid"
    assert notification.project_id == "14"
    assert notification.triggered_by == "socket-publication"
    assert notification.statements[0].iri == "https://doi.org/" + DOI
    assert notification.statements[0].content["title"] == TITLE
    topic, payload, header = client.published[0]
    assert topic == PID_STATEMENTS_TOPIC
    assert header.schema_id == "regimo"
    assert "socket-publication" in header.lineage
    assert Notification.from_dict(payload).notification_id == \
        notification.notification_id


def test_wiring_with_real_resolver_dry_run_returns_the_notification() -> None:
    socket = publication_socket(
        resolver=DataCiteResolver(transport=_transport()))
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    notification = Notification.from_dict(result)
    assert notification.statements[0].content["title"] == TITLE


def test_wiring_with_real_resolver_propagates_failure_loudly() -> None:
    socket = publication_socket(
        resolver=DataCiteResolver(transport=FakeTransport({})))
    socket.register(communication_model())
    with pytest.raises(ResolverError, match="not found"):
        socket.handle(PID_REQUEST_TOPIC, _example_request())


def test_consuming_loop_triggers_the_reaction() -> None:
    """The engine in core drives the socket: one request event dispatched by
    ``run_consuming_loop`` triggers the resolver reaction end to end."""
    client = FakeBusClient()
    socket = publication_socket(bus_client=client, resolver=_example_resolver)
    socket.register(communication_model())

    class PollingClient:
        def __init__(self) -> None:
            self.events = [{"topic": PID_REQUEST_TOPIC,
                            "payload": _example_request()}]

        def subscribe(self, topics, **kwargs) -> None:
            pass

        def poll(self):
            return self.events.pop(0) if self.events else None

    handled = run_consuming_loop(socket, PollingClient(), max_events=1)
    assert handled == 1
    assert len(client.published) == 1
    assert client.published[0][0] == PID_STATEMENTS_TOPIC


def test_linkml_map_method_declares_impl_kind_and_resolves() -> None:
    socket = publication_socket(doi_method="linkml-map")
    ingest = socket.declaration()["ingest"][0]
    assert ingest["spec_ref"] == "doi__to__regimo"
    assert ingest["impl_kind"] == "linkml-map"
    resolver = DataCiteResolver(transport=_transport(), method="linkml-map")
    socket = publication_socket(resolver=resolver, doi_method="linkml-map")
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    notification = Notification.from_dict(result)
    assert notification.statements[0].content["title"] == TITLE


def test_default_method_derives_linkml_map_from_schema() -> None:
    ingest = publication_socket().declaration()["ingest"][0]
    assert ingest["spec_ref"] == "doi__to__regimo"
    assert ingest["impl_kind"] == "linkml-map"


def test_unknown_topic_is_loud() -> None:
    socket = publication_socket(resolver=_example_resolver)
    socket.register(communication_model())
    with pytest.raises(Exception):
        socket.handle("edo.unknown.v1", {})
