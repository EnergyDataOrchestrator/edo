"""Identity declaration tests for socket-founder."""

from __future__ import annotations

import json

from socket_founder import declaration, founder_socket


def test_identity_is_declared() -> None:
    socket = founder_socket()
    assert socket.socket_id == "socket-founder"
    assert socket.state == "declared"  # topics pending the PID conversation design


def test_declaration_is_json_serialisable() -> None:
    snapshot = declaration()
    assert json.loads(json.dumps(snapshot)) == snapshot
    assert snapshot["socket_id"] == "socket-founder"
    assert snapshot["ingest"] == [] and snapshot["emit"] == []
    assert "ROR" in founder_socket()._spec.description
    assert "funder" in founder_socket()._spec.description.lower()
