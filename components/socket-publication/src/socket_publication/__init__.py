"""socket-publication — the DOI (DataCite) enrichment socket."""

from socket_publication.resolver import DataCiteResolver
from socket_publication.socket_wiring import (
    declaration,
    publication_socket,
)

__all__ = ["DataCiteResolver", "declaration", "publication_socket"]
