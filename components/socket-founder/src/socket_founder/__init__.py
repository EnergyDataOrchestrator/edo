"""socket-founder — the ROR funder enrichment socket."""

from socket_founder.resolver import RORFunderResolver
from socket_founder.socket_wiring import (
    declaration,
    founder_socket,
)

__all__ = ["RORFunderResolver", "declaration", "founder_socket"]
