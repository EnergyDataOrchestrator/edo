"""Wiring + reaction tests for socket-publisher."""

from __future__ import annotations

import json

import pytest

from regimo_core.registry import communication_model

from socket_publisher import declaration, publisher_socket
from socket_publisher.socket_wiring import (
    PID_REQUEST_TOPIC,
    PID_STATEMENTS_TOPIC,
)


class FakeBusClient:
    def __init__(self) -> None:
        self.published: list[tuple] = []

    def publish(self, topic, payload, header, flush=True) -> None:
        self.published.append((topic, payload, header))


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


def test_reaction_without_resolver_is_loud() -> None:
    socket = publisher_socket()
    socket.register(communication_model())
    with pytest.raises(NotImplementedError, match="no resolver"):
        socket.handle(PID_REQUEST_TOPIC, _example_request())
