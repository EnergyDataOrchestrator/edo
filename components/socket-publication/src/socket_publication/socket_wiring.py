"""socket-publication wiring — the DOI (DataCite) enrichment socket.

Identity + reaction declaration through the regimo_core :class:`Socket`
framework (pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The **reaction** (the reactive half, driven generically by
:func:`regimo_core.consume.run_consuming_loop` — the engine in core that
triggers actions as reactions, no bespoke driver here):

    request on ``edo.pid.request.v1``               (what is known + context)
      → ``DataCiteResolver.resolve_payload(payload)`` (DataCite mapping table)
      → statements published on ``edo.pid.v1``       (schema ``regimo``)

Default resolver: :class:`socket_publication.resolver.DataCiteResolver`
(DataCite REST behind ``doi.org``, declarative mapping table). Machinery
precedent: the FEAT-013 DOI drop-in (``rdmo_steward.doi_plan``) — this socket
generalises it from "DOI → answers" to "DOI → bus knowledge".

Loud contract (CF1-013 — no fabricated answers): an unresolvable DOI, a
malformed request or a foreign sought scheme raises
:class:`socket_publication.resolver.ResolverError` instead of answering with
silence. A ``resolver`` may be injected (any object with
``resolve_payload(payload) -> List[Statement]``, or the legacy callable
returning the published mapping) for tests and dry runs. Without a
``bus_client`` the reaction resolves and returns the serialized notification
without publishing (dry-run).

Ontology: ``schema/ontology/sockets/socket-publication/`` (the LinkML
description of the DOI/DataCite knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional, cast

from regimo_core.notifications import Notification, notification_registry
from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket

from socket_publication.resolver import (
    DOI_TRANSFORMATION,
    DataCiteResolver,
    ResolverError,
    resolve_doi_method,
)

#: resolved from the notification registry (the SSOT for *what* is being
#: moved), not hardcoded — same pattern as the steward's DMP_TOPIC.
PID_REQUEST_TOPIC = notification_registry().kind("pid-request").topic
PID_STATEMENTS_TOPIC = notification_registry().kind("pid").topic

#: A resolver turns what is known into regimo statements; loud on
#: "cannot resolve" (raise) — never silent, never fabricated. Objects with
#: ``resolve_payload(payload) -> List[Statement]`` (e.g.
#: :class:`DataCiteResolver`) wrap the statements into a ``pid`` Notification;
#: plain callables keep the legacy pass-through contract.
Resolver = Callable[[Dict[str, Any]], Dict[str, Any]]


def publication_socket(bus_client: Any = None,
                       resolver: Optional[Any] = None,
                       doi_method: Optional[str] = None) -> Socket:
    """The socket-publication declaration with its reaction wired.

    ``bus_client`` is the transport for the emit leg (duck-typed like
    :meth:`Socket.publish` expects — e.g. ``regimo_core.lib.bus.BusClient``);
    without it the reaction resolves and returns the statements without
    publishing (dry-run). ``resolver`` defaults to
    :class:`socket_publication.resolver.DataCiteResolver`; inject one with a
    fake transport to run deterministically without network.

    ``doi_method`` selects the DOI → regimo implementation (REF-011
    Wave 2). The default is derived from the transformation folder under
    ``schema/transformations/`` (EDO rule: transformation knowledge lives in
    the schema): ``linkml-map`` when ``map.linkml-map.yaml`` is present,
    else ``java-class``; ``bespoke`` (legacy Python mapping table) stays
    explicitly selectable. With ``linkml-map`` the ingest map declares
    ``spec_ref="doi__to__regimo"`` and ``impl_kind="linkml-map"``.
    """
    doi_method = resolve_doi_method(doi_method)
    socket = Socket(
        SocketSpec(
            socket_id="socket-publication",
            name="socket-publication",
            description=(
                "DOI (DataCite) enrichment socket: consumes PID requests "
                "carrying what is known about a publication, resolves it "
                "against the DOI knowledge server and emits publication "
                "statements in regimo terms (ontology: "
                "schema/ontology/sockets/socket-publication)."
            ),
        )
    ).emits(PID_STATEMENTS_TOPIC)

    # the lazy HTTP client is only created on the first resolution request;
    # building the default resolver does no I/O.
    default_resolver = DataCiteResolver(method=doi_method)

    def react(payload: Dict[str, Any]) -> Dict[str, Any]:
        active = resolver if resolver is not None else default_resolver
        if hasattr(active, "resolve_payload"):
            statements = active.resolve_payload(payload)
            if not statements:
                raise ResolverError(
                    "socket-publication resolver returned no statements — "
                    "refuse loudly, never emit empty knowledge")
            result = Notification.emit(
                kind="pid",
                statements=statements,
                project_id=str(payload.get("project_id", "")),
                triggered_by="socket-publication",
            ).to_dict()
        elif callable(active):
            # legacy callable resolver: the returned mapping is published
            # as-is (transition-tolerated for injected test resolvers).
            result = cast(Dict[str, Any], active(payload))
        else:
            raise TypeError(
                f"socket-publication resolver must expose "
                f"resolve_payload(payload) or be callable, got "
                f"{type(active).__name__}")
        if bus_client is not None:
            socket.publish(bus_client, PID_STATEMENTS_TOPIC, result,
                           project_id=str(payload.get("project_id", "")))
        return result

    if doi_method == "linkml-map":
        return socket.ingests(
            PID_REQUEST_TOPIC, spec_ref=DOI_TRANSFORMATION,
            impl_kind="linkml-map", handler=react)
    return socket.ingests(PID_REQUEST_TOPIC, handler=react)


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return publication_socket().declaration()
