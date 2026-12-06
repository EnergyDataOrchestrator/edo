"""socket-founder wiring — the ROR funder enrichment socket.

Identity + reaction declaration through the regimo_core :class:`Socket`
framework (pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The **reaction** (the reactive half, driven generically by
:func:`regimo_core.consume.run_consuming_loop` — the engine in core that
triggers actions as reactions, no bespoke driver here):

    request on ``edo.pid.request.v1``            (funder/award knowns)
      → ``resolver(payload)``                    (ROR funder mapping — pending)
      → statements published on ``edo.pid.v1``   (schema ``regimo``)

ROR serves two sockets by decree: this one (the *funder* side — funders and
funding awards) and socket-publisher (organizations behind
publishers/contributors). Both resolve against the same ROR REST API but
enrich different pigeon/maDMP families.

Until the resolver lands, the reaction is **loud**: a request without a
resolver raises ``NotImplementedError`` instead of answering with silence
(no fabricated answers, CF1-013 rule).

Ontology: ``schema/ontology/sockets/socket-founder/`` (the ROR funder
knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional

from regimo_core.notifications import notification_registry
from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket

#: resolved from the notification registry (the SSOT for *what* is being
#: moved), not hardcoded — same pattern as the steward's DMP_TOPIC.
PID_REQUEST_TOPIC = notification_registry().kind("pid-request").topic
PID_STATEMENTS_TOPIC = notification_registry().kind("pid").topic

#: A resolver turns what is known into regimo statements; loud on
#: "cannot resolve" (raise) — never silent, never fabricated.
Resolver = Callable[[Dict[str, Any]], Dict[str, Any]]


def founder_socket(bus_client: Any = None,
                   resolver: Optional[Resolver] = None) -> Socket:
    """The socket-founder declaration with its reaction wired.

    ``bus_client`` is the transport for the emit leg (duck-typed like
    :meth:`Socket.publish` expects — e.g. ``regimo_core.lib.bus.BusClient``);
    without it the reaction resolves and returns the statements without
    publishing (dry-run). ``resolver`` is the declarative ROR funder mapping
    (pending); without it the reaction raises loudly.
    """
    socket = Socket(
        SocketSpec(
            socket_id="socket-founder",
            name="socket-founder",
            description=(
                "ROR funder enrichment socket: consumes PID requests carrying "
                "what is known about funders and funding awards, resolves "
                "them against the ROR REST API and emits funder statements in "
                "regimo terms (ontology: "
                "schema/ontology/sockets/socket-founder)."
            ),
        )
    ).emits(PID_STATEMENTS_TOPIC)

    def react(payload: Dict[str, Any]) -> Dict[str, Any]:
        if resolver is None:
            raise NotImplementedError(
                "socket-founder has no resolver yet; the ROR funder "
                "mapping table is pending (FEAT-015 paradigm)")
        statements = resolver(payload)
        if bus_client is not None:
            socket.publish(bus_client, PID_STATEMENTS_TOPIC, statements,
                           project_id=str(payload.get("project_id", "")))
        return statements

    return socket.ingests(PID_REQUEST_TOPIC, handler=react)


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return founder_socket().declaration()
