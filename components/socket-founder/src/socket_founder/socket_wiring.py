"""socket-founder wiring — the ROR funder enrichment socket.

Identity declaration through the regimo_core :class:`Socket` framework
(pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The socket's conversation (planned):

* **consume** — a PID *request* Notification carrying what is already known
  about a funder or a funding award (funder name, grant number, possibly a
  ROR id or a Crossref Funder DOI),
* **resolve** — against the ROR REST API (funder records; funding awards
  when available from the funder's own services),
* **emit** — the resolved funder/funding knowledge as **Statements in regimo
  terms** — consumed statements become Records upon consumption. An
  unresolvable funder name surfaces *loudly* (no fabricated answers,
  CF1-013 rule).

ROR serves two sockets by decree: this one (the *funder* side — funders and
funding awards) and socket-publisher (organizations behind
publishers/contributors). Both resolve against the same ROR REST API but
enrich different pigeon/maDMP families.

Topic wiring is deliberately **not** declared yet: the bus is restored
(``infrastructure/docker-compose.yml``), but the PID conversation design
(``edo.pid.request.v1`` / ``edo.pid.v1`` — proposals in the usability plan
§5) is confirmed with the steward first. Until then the declaration is
introspection-only: identity + description, no ingest/emit maps.

Ontology: ``schema/ontology/sockets/socket-founder/`` (the ROR funder
knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket


def founder_socket() -> Socket:
    """The socket-founder declaration (identity only, topics pending)."""
    return Socket(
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
    )


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return founder_socket().declaration()
