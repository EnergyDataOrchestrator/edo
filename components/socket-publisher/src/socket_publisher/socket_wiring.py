"""socket-publisher wiring — the ORCID/ROR publisher and person socket.

Identity declaration through the regimo_core :class:`Socket` framework
(pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The socket's conversation (planned):

* **consume** — a PID *request* Notification carrying what is already known
  about a person (name, affiliation, possibly an ORCID) or an organization
  (name, possibly a ROR id),
* **resolve** — against the ORCID public API (persons, employments, works)
  and the ROR REST API (organizations),
* **emit** — the resolved contributor/publisher knowledge as **Statements in
  regimo terms** — consumed statements become Records upon consumption.
  Ambiguous matches surface *loudly* (no fabricated answers, CF1-013 rule).

ROR serves two sockets by decree: this one (organizations behind
publishers/contributors) and socket-founder (funders). Both resolve against
the same ROR REST API but enrich different pigeon/maDMP families.

Topic wiring is deliberately **not** declared yet: the bus is restored
(``infrastructure/docker-compose.yml``), but the PID conversation design
(``edo.pid.request.v1`` / ``edo.pid.v1`` — proposals in the usability plan
§5) is confirmed with the steward first. Until then the declaration is
introspection-only: identity + description, no ingest/emit maps.

Ontology: ``schema/ontology/sockets/socket-publisher/`` (ORCID person/work
and ROR organization knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket


def publisher_socket() -> Socket:
    """The socket-publisher declaration (identity only, topics pending)."""
    return Socket(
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
    )


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return publisher_socket().declaration()
