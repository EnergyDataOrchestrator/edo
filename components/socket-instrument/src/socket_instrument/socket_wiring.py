"""socket-instrument wiring — the PIDINST (SMS/B2INST) enrichment socket.

Identity declaration through the regimo_core :class:`Socket` framework
(pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The socket's conversation (planned):

* **consume** — a PID *request* Notification carrying what is already known
  about an instrument (name, manufacturer, possibly a PIDINST handle),
* **resolve** — against the PIDINST services (KIT **SMS** and HZDR
  **B2INST**), which mint instrument handles and expose instrument metadata,
* **emit** — the resolved instrument knowledge as **Statements in regimo
  terms** — consumed statements become Records upon consumption. An
  instrument that cannot be resolved surfaces *loudly* (no fabricated
  answers, CF1-013 rule); registering a *new* instrument PID is a
  follow-up capability (minting, not only resolving).

Note: SMS/B2INST instances need credentials — the steward provides them when
this socket is built out (usability plan §5, decision 5).

Topic wiring is deliberately **not** declared yet: the bus is restored
(``infrastructure/docker-compose.yml``), but the PID conversation design
(``edo.pid.request.v1`` / ``edo.pid.v1`` — proposals in the usability plan
§5) is confirmed with the steward first. Until then the declaration is
introspection-only: identity + description, no ingest/emit maps.

Ontology: ``schema/ontology/sockets/socket-instrument/`` (the PIDINST
instrument knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket


def instrument_socket() -> Socket:
    """The socket-instrument declaration (identity only, topics pending)."""
    return Socket(
        SocketSpec(
            socket_id="socket-instrument",
            name="socket-instrument",
            description=(
                "PIDINST (SMS/B2INST) enrichment socket: consumes PID "
                "requests carrying what is known about instruments, resolves "
                "them against the PIDINST services and emits instrument "
                "statements in regimo terms (ontology: "
                "schema/ontology/sockets/socket-instrument)."
            ),
        )
    )


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return instrument_socket().declaration()
