"""Wiring + reaction tests for socket-instrument."""

from __future__ import annotations

import json

import pytest

from regimo_core.registry import communication_model

from socket_instrument import declaration, instrument_socket
from socket_instrument.socket_wiring import (
    PID_REQUEST_TOPIC,
    PID_STATEMENTS_TOPIC,
)


class FakeBusClient:
    def __init__(self) -> None:
        self.published: list[tuple] = []

    def publish(self, topic, payload, header, flush=True) -> None:
        self.published.append((topic, payload, header))


def _example_request() -> dict:
    return {"project_id": "14", "pid_kind": "pidinst",
            "known": {"instrument_name": "Solar simulator X"}}   # noqa: AAA


def _example_resolver(payload: dict) -> dict:
    return {"statements": [{"subject": "pidinst:handle/20.5000/x",
                            "predicate": "is instrument of",
                            "object": "project-14"}]}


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


def test_reaction_resolves_and_publishes() -> None:
    client = FakeBusClient()
    socket = instrument_socket(bus_client=client, resolver=_example_resolver)
    socket.register(communication_model())
    statements = socket.handle(PID_REQUEST_TOPIC, _example_request())
    assert statements["statements"]
    topic, payload, header = client.published[0]
    assert topic == PID_STATEMENTS_TOPIC
    assert header.schema_id == "regimo"


def test_reaction_without_resolver_is_loud() -> None:
    socket = instrument_socket()
    socket.register(communication_model())
    with pytest.raises(NotImplementedError, match="no resolver"):
        socket.handle(PID_REQUEST_TOPIC, _example_request())
