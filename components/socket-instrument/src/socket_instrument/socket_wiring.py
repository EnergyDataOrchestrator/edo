"""socket-instrument wiring — the PIDINST (SMS/B2INST) enrichment socket.

Identity + reaction declaration through the regimo_core :class:`Socket`
framework (pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The **reaction** (the reactive half, driven generically by
:func:`regimo_core.consume.run_consuming_loop` — the engine in core that
triggers actions as reactions, no bespoke driver here):

    request on ``edo.pid.request.v1``            (a serialized pid-request
                                                  Notification; parsed via
                                                  ``PIDRequest.from_payload``)
      → ``PIDINSTResolver.resolve(handle)``      (handle.net → SMS/B2INST,
                                                  declarative mapping table)
      → statements on ``edo.pid.v1``             (schema ``regimo``)

The reaction is a **Notification** (kind ``pid``): emitted here, marked
consumed and recorded by the core's recorder (``regimo-core pid-record``) —
its statements become Records immediately (Context Map §7.7) and are
serialized into the graph store with the regimo-schema-driven serializer.

Loud contract (CF1-013 — no fabricated answers): a request without a handle,
a sought scheme this socket does not serve, or an unresolvable handle raises
instead of answering with silence. Without a ``bus_client`` the reaction
resolves and returns the serialized notification without publishing
(dry-run). Registering a *new* instrument PID (minting) is a follow-up
capability beyond resolving.

Ontology: ``schema/ontology/sockets/socket-instrument/`` (the PIDINST
instrument knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from regimo_core.notifications import (
    Notification,
    Statement,
    notification_registry,
)
from regimo_core.pid import PIDRequest
from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket

#: resolved from the notification registry (the SSOT for *what* is being
#: moved), not hardcoded — same pattern as the steward's DMP_TOPIC.
PID_REQUEST_TOPIC = notification_registry().kind("pid-request").topic
PID_STATEMENTS_TOPIC = notification_registry().kind("pid").topic

#: the PID scheme this socket serves (a request for anything else is refused
#: loudly instead of being ignored).
SOUGHT_SCHEME = "pidinst"


def instrument_socket(bus_client: Any = None,
                      resolver: Optional[Callable[[Dict[str, Any]],
                                                  List[Statement]]] = None,
                      ) -> Socket:
    """The socket-instrument declaration with its reaction wired.

    ``bus_client`` is the transport for the emit leg (duck-typed like
    :meth:`Socket.publish` expects — e.g. ``regimo_core.lib.bus.BusClient``);
    without it the reaction resolves and returns the serialized notification
    without publishing (dry-run). ``resolver`` maps a request payload to the
    resolved statements — use :class:`socket_instrument.resolver.PIDINSTResolver`;
    without it the reaction raises loudly.
    """
    socket = Socket(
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
    ).emits(PID_STATEMENTS_TOPIC)

    def react(payload: Dict[str, Any]) -> Dict[str, Any]:
        if resolver is None:
            raise NotImplementedError(
                "socket-instrument has no resolver; wire one with "
                "instrument_socket(resolver=PIDINSTResolver(...))")
        # the request contract is a serialized pid-request Notification; the
        # plain legacy form is tolerated via the same parser (core-side SSOT).
        request = PIDRequest.from_payload(payload)
        if request.sought != SOUGHT_SCHEME:
            raise ValueError(
                f"socket-instrument serves {SOUGHT_SCHEME!r} requests, "
                f"not {request.sought!r} — refuse loudly, never half-serve")
        statements = resolver(request.payload())
        notification = Notification.emit(
            kind="pid",
            statements=statements,
            project_id=str(payload.get("project_id", "")),
            triggered_by="socket-instrument",
        )
        if bus_client is not None:
            socket.publish(bus_client, PID_STATEMENTS_TOPIC,
                           notification.to_dict(),
                           project_id=notification.project_id)
        return notification.to_dict()

    return socket.ingests(PID_REQUEST_TOPIC, handler=react)


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return instrument_socket().declaration()
