"""socket-publisher wiring — the ORCID/ROR publisher and person socket.

Identity + reaction declaration through the regimo_core :class:`Socket`
framework (pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The **reaction** (the reactive half, driven generically by
:func:`regimo_core.consume.run_consuming_loop` — the engine in core that
triggers actions as reactions, no bespoke driver here):

    request on ``edo.pid.request.v1``               (person/organization knowns)
      → ``PublisherResolver.resolve_payload(payload)`` (ORCID/ROR mapping tables)
      → statements published on ``edo.pid.v1``        (schema ``regimo``)

ROR serves two sockets by decree: this one (organizations behind
publishers/contributors) and socket-founder (funders). Both resolve against
the same ROR REST API but enrich different pigeon/maDMP families.

Default resolver: :class:`socket_publisher.resolver.PublisherResolver`, which
routes persons to the ORCID public API and organizations to the ROR REST API
(declarative mapping tables, FEAT-015 paradigm).

Loud contract (CF1-013 — no fabricated answers): an unresolvable PID, an
ambiguous name, a malformed request or a foreign sought scheme raises
:class:`socket_publisher.resolver.ResolverError` instead of answering with
silence. A ``resolver`` may be injected (any object with
``resolve_payload(payload) -> List[Statement]``, or the legacy callable
returning the published mapping) for tests and dry runs. Without a
``bus_client`` the reaction resolves and returns the serialized notification
without publishing (dry-run).

Ontology: ``schema/ontology/sockets/socket-publisher/`` (ORCID person/work
and ROR organization knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional, cast

from regimo_core.notifications import Notification, notification_registry
from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket

from socket_publisher.resolver import (
    ORCID_TRANSFORMATION,
    ROR_TRANSFORMATION,
    PublisherResolver,
    ResolverError,
    resolve_orcid_method,
    resolve_ror_method,
)

#: resolved from the notification registry (the SSOT for *what* is being
#: moved), not hardcoded — same pattern as the steward's DMP_TOPIC.
PID_REQUEST_TOPIC = notification_registry().kind("pid-request").topic
PID_STATEMENTS_TOPIC = notification_registry().kind("pid").topic

#: A resolver turns what is known into regimo statements; loud on
#: "cannot resolve" (raise) — never silent, never fabricated. Objects with
#: ``resolve_payload(payload) -> List[Statement]`` (e.g.
#: :class:`PublisherResolver`) wrap the statements into a ``pid``
#: Notification; plain callables keep the legacy pass-through contract.
Resolver = Callable[[Dict[str, Any]], Dict[str, Any]]


def publisher_socket(bus_client: Any = None,
                     resolver: Optional[Any] = None,
                     orcid_method: Optional[str] = None,
                     ror_method: Optional[str] = None) -> Socket:
    """The socket-publisher declaration with its reaction wired.

    ``bus_client`` is the transport for the emit leg (duck-typed like
    :meth:`Socket.publish` expects — e.g. ``regimo_core.lib.bus.BusClient``);
    without it the reaction resolves and returns the statements without
    publishing (dry-run). ``resolver`` defaults to
    :class:`socket_publisher.resolver.PublisherResolver`; inject one with a
    fake transport to run deterministically without network.

    ``orcid_method`` selects the ORCID → regimo implementation (REF-012
    Wave 2). The default is derived from the transformation folder under
    ``schema/transformations/``: ``java-class`` when
    ``map.java-class.yaml`` is present, else ``linkml-map``; ``bespoke``
    stays explicitly selectable. With ``java-class`` the ingest map declares
    ``spec_ref="orcid__to__regimo"`` and ``impl_kind="java-class"``.

    ``ror_method`` selects the ROR → regimo implementation (REF-011 Wave 2),
    with its default derived the same way (``linkml-map`` when
    ``map.linkml-map.yaml`` is present). With ``linkml-map`` the ingest map
    declares ``spec_ref="ror__to__regimo"`` and ``impl_kind="linkml-map"``.

    The socket has one ingest map for the shared topic, so when both methods
    are non-bespoke the ORCID ``java-class`` declaration takes precedence.
    """
    orcid_method = resolve_orcid_method(orcid_method)
    ror_method = resolve_ror_method(ror_method)
    socket = Socket(
        SocketSpec(
            socket_id="socket-publisher",
            name="socket-publisher",
            description=(
                "ORCID/ROR enrichment socket: consumes PID requests carrying "
                "what is known about persons (ORCID) and organizations (ROR), "
                "resolves them against the ORCID public API and the ROR REST "
                "API and emits contributor/publisher statements in regimo "
                "terms (ontology: schema/ontology/sockets/socket-publisher)."
            ),
        )
    ).emits(PID_STATEMENTS_TOPIC)

    # the lazy HTTP client is only created on the first resolution request;
    # building the default resolver does no I/O.
    default_resolver = PublisherResolver(orcid_method=orcid_method,
                                         ror_method=ror_method)

    def react(payload: Dict[str, Any]) -> Dict[str, Any]:
        active = resolver if resolver is not None else default_resolver
        if hasattr(active, "resolve_payload"):
            statements = active.resolve_payload(payload)
            if not statements:
                raise ResolverError(
                    "socket-publisher resolver returned no statements — "
                    "refuse loudly, never emit empty knowledge")
            result = Notification.emit(
                kind="pid",
                statements=statements,
                project_id=str(payload.get("project_id", "")),
                triggered_by="socket-publisher",
            ).to_dict()
        elif callable(active):
            # legacy callable resolver: the returned mapping is published
            # as-is (transition-tolerated for injected test resolvers).
            result = cast(Dict[str, Any], active(payload))
        else:
            raise TypeError(
                f"socket-publisher resolver must expose "
                f"resolve_payload(payload) or be callable, got "
                f"{type(active).__name__}")
        if bus_client is not None:
            socket.publish(bus_client, PID_STATEMENTS_TOPIC, result,
                           project_id=str(payload.get("project_id", "")))
        return result

    if orcid_method == "java-class":
        return socket.ingests(
            PID_REQUEST_TOPIC, spec_ref=ORCID_TRANSFORMATION,
            impl_kind="java-class", handler=react)
    if ror_method == "linkml-map":
        return socket.ingests(
            PID_REQUEST_TOPIC, spec_ref=ROR_TRANSFORMATION,
            impl_kind="linkml-map", handler=react)
    return socket.ingests(PID_REQUEST_TOPIC, handler=react)


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return publisher_socket().declaration()
