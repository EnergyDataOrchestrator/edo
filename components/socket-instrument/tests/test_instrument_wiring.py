"""Wiring + reaction tests for socket-instrument."""

from __future__ import annotations

import json

import pytest

from regimo_core.notifications import Notification, Statement
from regimo_core.pid import instrument_iri
from regimo_core.registry import communication_model

from socket_instrument import declaration, instrument_socket
from socket_instrument.resolver import (
    HANDLE_API,
    PIDINSTResolver,
    ResolverError,
)
from socket_instrument.socket_wiring import (
    PID_REQUEST_TOPIC,
    PID_STATEMENTS_TOPIC,
    SOUGHT_SCHEME,
)


class FakeBusClient:
    def __init__(self) -> None:
        self.published: list[tuple] = []

    def publish(self, topic, payload, header, flush=True) -> None:
        self.published.append((topic, payload, header))


def _example_request(handle: str = "21.11157/abc-123") -> dict:
    """The declared request contract: a serialized pid-request Notification."""
    notification = Notification.emit(
        kind="pid-request",
        statements=[Statement(
            iri=instrument_iri(handle),
            content={"sought": SOUGHT_SCHEME, "handle": handle,
                     "attribute_uri": f"…/instrument/{SOUGHT_SCHEME}"})],
        project_id="16")
    return notification.to_dict()


def _legacy_request(handle: str = "21.11157/abc-123") -> dict:
    """The legacy plain form (transition-tolerated, nothing emits it)."""
    return {"request": {"sought": SOUGHT_SCHEME, "handle": handle},
            "known": {"attribute_uri": f"…/instrument/{SOUGHT_SCHEME}"},
            "project_id": "16"}


class _FakeResolver:
    """The resolver protocol: resolve(handle) -> statements (no network)."""

    def __init__(self) -> None:
        self.resolved: list[str] = []

    def resolve(self, handle: str) -> list:
        self.resolved.append(handle)
        return [Statement(iri=f"https://hdl.handle.net/{handle}",
                          content={"title": "Weather station",
                                   "identifier": {"identifier_value": handle,
                                                  "identifier_type":
                                                      "handle"}})]


def test_identity_is_declared() -> None:
    socket = instrument_socket()
    assert socket.socket_id == "socket-instrument"
    assert socket.state == "declared"


def test_declaration_is_json_serialisable() -> None:
    snapshot = declaration()
    assert json.loads(json.dumps(snapshot)) == snapshot
    assert snapshot["socket_id"] == "socket-instrument"
    assert "PIDINST" in instrument_socket()._spec.description


def test_topics_come_from_the_notification_registry() -> None:
    socket = instrument_socket().register(communication_model())
    assert {m.topic for m in socket.ingest_maps()} == {PID_REQUEST_TOPIC}
    assert {m.topic for m in socket.emit_maps()} == {PID_STATEMENTS_TOPIC}


def test_reaction_resolves_and_publishes_the_pid_notification() -> None:
    client = FakeBusClient()
    socket = instrument_socket(bus_client=client, resolver=_FakeResolver())
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    # the reaction is a serialized Notification (kind pid)…
    rehydrated = Notification.from_dict(result)
    assert rehydrated.kind == "pid"
    assert rehydrated.project_id == "16"
    assert rehydrated.statements[0].iri == \
        "https://hdl.handle.net/21.11157/abc-123"
    # …published on edo.pid.v1 with the regimo schema_id
    topic, payload, header = client.published[0]
    assert topic == PID_STATEMENTS_TOPIC
    assert header.schema_id == "regimo"
    assert Notification.from_dict(payload).notification_id == \
        rehydrated.notification_id


def test_reaction_dry_run_resolves_without_publishing() -> None:
    socket = instrument_socket(resolver=_FakeResolver())
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _example_request())
    assert Notification.from_dict(result).statements


def test_reaction_accepts_the_legacy_plain_request_form() -> None:
    client = FakeBusClient()
    socket = instrument_socket(bus_client=client, resolver=_FakeResolver())
    socket.register(communication_model())
    result = socket.handle(PID_REQUEST_TOPIC, _legacy_request())
    assert Notification.from_dict(result).statements


def test_reaction_is_loud_on_a_foreign_sought_scheme() -> None:
    socket = instrument_socket(resolver=_FakeResolver())
    socket.register(communication_model())
    notification = Notification.emit(
        kind="pid-request",
        statements=[Statement(iri=instrument_iri("21.11157/abc-123"),
                              content={"sought": "orcid",
                                       "handle": "21.11157/abc-123"})],
        project_id="16")
    with pytest.raises(ValueError, match="orcid"):
        socket.handle(PID_REQUEST_TOPIC, notification.to_dict())


def test_reaction_is_loud_on_a_request_without_a_handle() -> None:
    socket = instrument_socket(resolver=_FakeResolver())
    socket.register(communication_model())
    with pytest.raises(Exception):
        socket.handle(PID_REQUEST_TOPIC, {"request": {"sought": "pidinst"},
                                          "project_id": "16"})
    notification = Notification.emit(
        kind="pid-request",
        statements=[Statement(iri="https://example.org/thing",
                              content={"sought": "pidinst"})],
        project_id="16")
    with pytest.raises(Exception):
        socket.handle(PID_REQUEST_TOPIC, notification.to_dict())


def test_reaction_without_resolver_is_loud():
    socket = instrument_socket()
    socket.register(communication_model())
    with pytest.raises(NotImplementedError, match="no resolver"):
        socket.handle(PID_REQUEST_TOPIC, _example_request())


HANDLE = "21.11157/9b6cdfb9-a4fb-4269-af04-1ef94588f5a8"
SMS_URL = "https://sms.atmohub.kit.edu/backend/api/v1/devices/67/"
SMS_DEVICE = {"data": {"attributes": {
    "short_name": "Weather station",
    "persistent_identifier": HANDLE,
}}}


class FakeResponse:
    def __init__(self, data=None, status_code=200):
        self._data = data
        self.status_code = status_code

    def json(self):
        if self._data is None:
            raise ValueError("no body")
        return self._data


class FakeTransport:
    def __init__(self, routes):
        self.routes = routes

    def get(self, url: str) -> FakeResponse:
        for prefix, data in self.routes.items():
            if url.startswith(prefix):
                return FakeResponse(data)
        return FakeResponse(status_code=404)


def test_default_method_derives_linkml_map_from_schema() -> None:
    ingest = instrument_socket().declaration()["ingest"][0]
    assert ingest["spec_ref"] == "pidinst__to__regimo"
    assert ingest["impl_kind"] == "linkml-map"


def test_linkml_map_method_declares_impl_kind_and_resolves() -> None:
    client = FakeBusClient()
    transport = FakeTransport({
        HANDLE_API: {"values": [{"type": "URL",
                                 "data": {"value": SMS_URL}}]},
        SMS_URL: SMS_DEVICE,
    })
    resolver = PIDINSTResolver(transport=transport, method="linkml-map")
    socket = instrument_socket(bus_client=client, resolver=resolver,
                               pidinst_method="linkml-map")
    socket.register(communication_model())
    ingest = socket.declaration()["ingest"][0]
    assert ingest["spec_ref"] == "pidinst__to__regimo"
    assert ingest["impl_kind"] == "linkml-map"
    result = socket.handle(PID_REQUEST_TOPIC, _example_request(HANDLE))
    statement = Notification.from_dict(result).statements[0]
    assert statement.iri == instrument_iri(HANDLE)
    assert statement.content == {
        "title": "Weather station",
        "identifier": {"identifier_value": HANDLE,
                       "identifier_type": "handle"},
    }
    assert client.published[0][0] == PID_STATEMENTS_TOPIC


def test_unknown_method_is_loud() -> None:
    with pytest.raises(ResolverError,
                       match="unknown PIDINST resolution method"):
        instrument_socket(pidinst_method="regex-magic")
