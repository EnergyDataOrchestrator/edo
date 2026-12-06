"""Identity declaration tests for socket-publication."""

from __future__ import annotations

import json

from socket_publication import declaration, publication_socket


def test_identity_is_declared() -> None:
    socket = publication_socket()
    assert socket.socket_id == "socket-publication"
    assert socket.state == "declared"  # topics pending the PID conversation design


def test_declaration_is_json_serialisable() -> None:
    snapshot = declaration()
    assert json.loads(json.dumps(snapshot)) == snapshot
    assert snapshot["socket_id"] == "socket-publication"
    assert snapshot["ingest"] == [] and snapshot["emit"] == []
    assert "DataCite" in publication_socket()._spec.description
