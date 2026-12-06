"""Identity declaration tests for socket-publisher."""

from __future__ import annotations

import json

from socket_publisher import declaration, publisher_socket


def test_identity_is_declared() -> None:
    socket = publisher_socket()
    assert socket.socket_id == "socket-publisher"
    assert socket.state == "declared"  # topics pending the PID conversation design


def test_declaration_is_json_serialisable() -> None:
    snapshot = declaration()
    assert json.loads(json.dumps(snapshot)) == snapshot
    assert snapshot["socket_id"] == "socket-publisher"
    assert snapshot["ingest"] == [] and snapshot["emit"] == []
    assert "ORCID" in publisher_socket()._spec.description
    assert "ROR" in publisher_socket()._spec.description
