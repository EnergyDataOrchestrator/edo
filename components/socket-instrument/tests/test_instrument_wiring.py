"""Identity declaration tests for socket-instrument."""

from __future__ import annotations

import json

from socket_instrument import declaration, instrument_socket


def test_identity_is_declared() -> None:
    socket = instrument_socket()
    assert socket.socket_id == "socket-instrument"
    assert socket.state == "declared"  # topics pending the PID conversation design


def test_declaration_is_json_serialisable() -> None:
    snapshot = declaration()
    assert json.loads(json.dumps(snapshot)) == snapshot
    assert snapshot["socket_id"] == "socket-instrument"
    assert snapshot["ingest"] == [] and snapshot["emit"] == []
    assert "PIDINST" in instrument_socket()._spec.description
