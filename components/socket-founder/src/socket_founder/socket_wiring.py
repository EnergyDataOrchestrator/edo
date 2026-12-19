"""socket-founder wiring — the ROR funder enrichment socket.

Identity + reaction declaration through the regimo_core :class:`Socket`
framework (pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The **reaction** (the reactive half, driven generically by
:func:`regimo_core.consume.run_consuming_loop` — the engine in core that
triggers actions as reactions, no bespoke driver here):

    request on ``edo.pid.request.v1``                 (funder/award knowns)
      → ``RORFunderResolver.resolve_payload(payload)`` (ROR funder mapping table)
      → statements published on ``edo.pid.v1``         (schema ``regimo``)

ROR serves two sockets by decree: this one (the *funder* side — funders and
funding awards) and socket-publisher (organizations behind
publishers/contributors). Both resolve against the same ROR REST API but
enrich different pigeon/maDMP families.

Default resolver: :class:`socket_founder.resolver.RORFunderResolver` (ROR REST
API v2, declarative funder mapping table, FEAT-015 paradigm).

Loud contract (CF1-013 — no fabricated answers): a non-funder record, an
unresolvable funder, an ambiguous name, a malformed request or a foreign
sought scheme raises :class:`socket_founder.resolver.ResolverError` instead of
answering with silence. A ``resolver`` may be injected (any object with
``resolve_payload(payload) -> List[Statement]``, or the legacy callable
returning the published mapping) for tests and dry runs. Without a
``bus_client`` the reaction resolves and returns the serialized notification
without publishing (dry-run).

Ontology: ``schema/ontology/sockets/socket-founder/`` (the ROR funder
knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional, cast

from regimo_core.notifications import Notification, notification_registry
from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket

from socket_founder.resolver import (
    ROR_TRANSFORMATION,
    RORFunderResolver,
    ResolverError,
    resolve_funder_method,
)

#: resolved from the notification registry (the SSOT for *what* is being
#: moved), not hardcoded — same pattern as the steward's DMP_TOPIC.
PID_REQUEST_TOPIC = notification_registry().kind("pid-request").topic
PID_STATEMENTS_TOPIC = notification_registry().kind("pid").topic

#: A resolver turns what is known into regimo statements; loud on
#: "cannot resolve" (raise) — never silent, never fabricated. Objects with
#: ``resolve_payload(payload) -> List[Statement]`` (e.g.
#: :class:`RORFunderResolver`) wrap the statements into a ``pid``
#: Notification; plain callables keep the legacy pass-through contract.
Resolver = Callable[[Dict[str, Any]], Dict[str, Any]]


def founder_socket(bus_client: Any = None,
                   resolver: Optional[Any] = None,
                   ror_method: Optional[str] = None) -> Socket:
    """The socket-founder declaration with its reaction wired.

    ``bus_client`` is the transport for the emit leg (duck-typed like
    :meth:`Socket.publish` expects — e.g. ``regimo_core.lib.bus.BusClient``);
    without it the reaction resolves and returns the statements without
    publishing (dry-run). ``resolver`` defaults to
    :class:`socket_founder.resolver.RORFunderResolver`; inject one with a
    fake transport to run deterministically without network.

    ``ror_method`` selects the ROR → regimo implementation (REF-011 Wave 2).
    The default is derived from the transformation folder under
    ``schema/transformations/`` (``linkml-map`` when
    ``map.linkml-map.yaml`` is present, else ``java-class``); ``bespoke``
    (legacy Python mapping) stays explicitly selectable. With
    ``linkml-map`` the ingest map declares ``spec_ref="ror__to__regimo"``
    and ``impl_kind="linkml-map"``.
    """
    ror_method = resolve_funder_method(ror_method)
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

    # the lazy HTTP client is only created on the first resolution request;
    # building the default resolver does no I/O.
    default_resolver = RORFunderResolver(method=ror_method)

    def react(payload: Dict[str, Any]) -> Dict[str, Any]:
        active = resolver if resolver is not None else default_resolver
        if hasattr(active, "resolve_payload"):
            statements = active.resolve_payload(payload)
            if not statements:
                raise ResolverError(
                    "socket-founder resolver returned no statements — "
                    "refuse loudly, never emit empty knowledge")
            result = Notification.emit(
                kind="pid",
                statements=statements,
                project_id=str(payload.get("project_id", "")),
                triggered_by="socket-founder",
            ).to_dict()
        elif callable(active):
            # legacy callable resolver: the returned mapping is published
            # as-is (transition-tolerated for injected test resolvers).
            result = cast(Dict[str, Any], active(payload))
        else:
            raise TypeError(
                f"socket-founder resolver must expose "
                f"resolve_payload(payload) or be callable, got "
                f"{type(active).__name__}")
        if bus_client is not None:
            socket.publish(bus_client, PID_STATEMENTS_TOPIC, result,
                           project_id=str(payload.get("project_id", "")))
        return result

    if ror_method == "linkml-map":
        return socket.ingests(
            PID_REQUEST_TOPIC, spec_ref=ROR_TRANSFORMATION,
            impl_kind="linkml-map", handler=react)
    return socket.ingests(PID_REQUEST_TOPIC, handler=react)


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return founder_socket().declaration()
