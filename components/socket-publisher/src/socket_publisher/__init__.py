"""socket-publisher — the ORCID/ROR publisher and person enrichment socket."""

from socket_publisher.socket_wiring import (
    declaration,
    publisher_socket,
)

__all__ = ["declaration", "publisher_socket"]
