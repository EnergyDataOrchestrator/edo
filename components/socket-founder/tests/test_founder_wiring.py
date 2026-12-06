"""Wiring + reaction tests for socket-founder."""

from __future__ import annotations

import json

import pytest

from regimo_core.registry import communication_model

from socket_founder import declaration, founder_socket
from socket_founder.socket_wiring import (
    PID_REQUEST_TOPIC,
    PID_STATEMENTS_TOPIC,
)


class FakeBusClient:
    def __init__(self) -> None:
        self.published: list[tuple] = []

    def publish(self, topic, payload, header, flush=True) -> None:
        self.published.append((topic, payload, header))


def _example_request() -> dict:
    return {"project_id": "14", "pid_kind": "ror",
            "known": {"funder_name": "Deutsche Forschungsgemeinschaft"}}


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


def test_reaction_without_resolver_is_loud() -> None:
    socket = founder_socket()
    socket.register(communication_model())
    with pytest.raises(NotImplementedError, match="no resolver"):
        socket.handle(PID_REQUEST_TOPIC, _example_request())
