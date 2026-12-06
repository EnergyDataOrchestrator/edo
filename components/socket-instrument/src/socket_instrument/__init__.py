"""socket-instrument — the PIDINST (SMS/B2INST) enrichment socket."""

from socket_instrument.resolver import PIDINSTResolver
from socket_instrument.socket_wiring import (
    declaration,
    instrument_socket,
)

__all__ = ["PIDINSTResolver", "declaration", "instrument_socket"]
