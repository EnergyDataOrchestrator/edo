"""socket-publication wiring — the DOI (DataCite) enrichment socket.

Identity declaration through the regimo_core :class:`Socket` framework
(pigeon-to-regimo usability plan, Phase 4; Context Map §7.7).

The socket's conversation (planned):

* **consume** — a PID *request* Notification carrying what is already known
  about a publication (a DOI, or enough metadata to resolve one),
* **resolve** — against the DOI knowledge server (DataCite REST behind
  ``doi.org``; machinery precedent: the FEAT-013 DOI drop-in,
  ``rdmo_steward.doi_plan``),
* **emit** — the resolved publication knowledge as **Statements in regimo
  terms**, which become Records upon consumption (no fabricated answers —
  unresolvable PIDs surface *loudly*).

Topic wiring is deliberately **not** declared yet: the bus is restored
(``infrastructure/docker-compose.yml``), but the PID conversation design
(``edo.pid.request.v1`` / ``edo.pid.v1`` — proposals in the usability plan
§5) is confirmed with the steward first. Until then the declaration is
introspection-only: identity + description, no ingest/emit maps.

Ontology: ``schema/ontology/sockets/socket-publication/`` (the LinkML
description of the DOI/DataCite knowledge this socket brings onto the bus).
"""

from __future__ import annotations

from regimo_core.registry import SocketSpec
from regimo_core.socket import Socket


def publication_socket() -> Socket:
    """The socket-publication declaration (identity only, topics pending)."""
    return Socket(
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
    )


def declaration() -> dict:
    """JSON-serialisable snapshot for topology browsers and crate records."""
    return publication_socket().declaration()
