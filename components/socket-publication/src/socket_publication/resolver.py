"""The DataCite resolver — DOI → publication knowledge as regimo statements.

Declarative, FEAT-015 paradigm: the knowledge about *which DataCite fields
serve which regimo slots* lives in one mapping table
(:data:`DATACITE_MAPPING`), not in code branches. One round per DOI:

1. ``https://api.datacite.org/dois/<doi>`` fetches the DataCite kernel 4.5
   record (the same endpoint the FEAT-013 DOI drop-in uses through
   ``rdmo_steward.doi_plan``; this socket keeps the DOI handling local so it
   does not depend on the steward package).
2. The selected transformation method extracts the source fields and maps
   them onto the slots of the regimo ``Publication`` class
   (``schema/target_models/regimo/regimo-schema.yaml``). Two methods are
   selectable (REF-011 Wave 2): ``"bespoke"`` (default — the in-code
   declarative mapping table :data:`DATACITE_MAPPING`) or ``"linkml-map"``
   (the declarative map ``schema/transformations/doi__to__regimo/``
   executed via the shared runner in :mod:`regimo_core.socket`).
3. The result is one :class:`~regimo_core.notifications.Statement` whose
   ``iri`` is the resolvable DOI URI (``https://doi.org/<doi>``) and whose
   ``content`` is the LinkML instance — exactly the payload contract the
   core's recorder consumes on ``edo.pid.v1``.

Loud everywhere (CF1-013 — no fabricated answers): an empty DOI, an unknown
DOI (HTTP 404), an HTTP error, a non-JSON body, a record missing its title or
DOI, and a record whose DOI disagrees with the requested one all raise
:class:`ResolverError` instead of answering with silence. The transport is
injectable (anything with ``get(url)`` returning a response-like object with
``status_code``/``json()`` — e.g. ``httpx.Client``) so tests run without
network.

Only regimo schema slots are emitted (``title`` and the inlined typed
``identifier``); source fields without a regimo slot (publisher, year,
creators, resource type) stay in the socket ontology for the planned
linkml-map slice rather than inventing target keys.
"""

from __future__ import annotations

import urllib.parse
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Protocol

from regimo_core.notifications import Statement
from regimo_core.pid import PIDRequest

DATACITE_API = "https://api.datacite.org/dois/"
DOI_IRI_BASE = "https://doi.org/"

#: The registered transformation folder for the declarative DOI → regimo map
#: (REF-011, ``schema/transformations/doi__to__regimo/``).
DOI_TRANSFORMATION = "doi__to__regimo"

#: Accepted DOI resolution methods (REF-011 Wave 2).
DOI_METHODS = ("bespoke", "linkml-map")

#: The DOI schemes this socket serves (a request for anything else is refused
#: loudly instead of being ignored).
SOUGHT_SCHEMES = ("doi", "publication")

#: DOI prefixes tolerated on request payloads and normalised away.
_DOI_PREFIXES = (
    "https://doi.org/",
    "http://doi.org/",
    "https://dx.doi.org/",
    "http://dx.doi.org/",
    "doi:",
)


@dataclass(frozen=True)
class ServiceMapping:
    """One knowledge source: API prefix + declarative field paths.

    ``fields`` maps a regimo Publication slot to source paths tried in order
    (``/``-joined into the DataCite JSON; the first non-empty value wins;
    numeric segments index into JSON arrays). ``identifier_path`` names the
    source path that must repeat the requested DOI — the resolver verifies it
    (an enrichment must never attach knowledge of a *different* publication).
    """

    name: str
    api_prefix: str
    fields: Dict[str, List[str]]
    identifier_path: str = ""


#: The declarative DOI knowledge sources (extend per slice, loud gap).
DATACITE_MAPPING = ServiceMapping(
    name="datacite",
    api_prefix=DATACITE_API,
    fields={
        "title": ["data/attributes/titles/0/title"],
    },
    identifier_path="data/attributes/doi",
)

SERVICE_MAPPINGS = (DATACITE_MAPPING,)


class ResolverError(RuntimeError):
    """Raised when a DOI cannot be resolved honestly (loud, never silent)."""


class Transport(Protocol):
    """The HTTP half (duck-typed; satisfied by ``httpx.Client``)."""

    def get(self, url: str) -> Any: ...


def normalize_doi(doi: str) -> str:
    """Strip a known DOI resolver prefix and surrounding whitespace."""
    value = (doi or "").strip()
    lowered = value.lower()
    for prefix in _DOI_PREFIXES:
        if lowered.startswith(prefix):
            value = value[len(prefix):].strip()
            break
    return value


def _get_path(source: Any, path: str) -> Any:
    node: Any = source
    for part in path.split("/"):
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() \
                and int(part) < len(node):
            node = node[int(part)]
        else:
            return None
    return node


class DataCiteResolver:
    """Resolves a DOI into regimo Publication statements."""

    def __init__(self, transport: Optional[Transport] = None,
                 mapping: ServiceMapping = DATACITE_MAPPING,
                 method: str = "bespoke") -> None:
        if method not in DOI_METHODS:
            raise ResolverError(
                f"unknown DOI resolution method {method!r} — expected one "
                f"of {', '.join(DOI_METHODS)}")
        self._transport = transport
        self._mapping = mapping
        self._method = method

    @property
    def method(self) -> str:
        """The selected DOI transformation method."""
        return self._method

    # -- the one public operation ------------------------------------------------

    def resolve(self, doi: str) -> List[Statement]:
        """Resolve ``doi`` into regimo statements (loud on every gap)."""
        doi = normalize_doi(doi)
        if not doi:
            raise ResolverError("a DOI request needs a DOI to resolve")
        url = self._mapping.api_prefix + urllib.parse.quote(doi, safe="")
        source = self._get_json(url, f"DataCite record for {doi}")
        if self._method == "linkml-map":
            self._verify_identifier(source, doi)
            content = self._transform_linkml_map(source, doi)
        else:
            content = self._map_fields(source)
            self._verify_identifier(source, doi)
        if not content.get("title"):
            source_hint = (self._mapping.fields.get("title")
                           if self._method == "bespoke" else DOI_TRANSFORMATION)
            raise ResolverError(
                f"DataCite record for {doi} carries no title at "
                f"{source_hint!r} — refusing to emit a publication without "
                f"its title")
        # the DOI itself is verified knowledge — the typed Identifier of the
        # publication (identifier_type: doi); everything else is mapped.
        content["identifier"] = {"identifier_value": doi,
                                 "identifier_type": "doi"}
        return [Statement(iri=DOI_IRI_BASE + doi, content=content)]

    def resolve_payload(self, payload: Dict[str, Any]) -> List[Statement]:
        """Resolve a request payload from ``edo.pid.request.v1``.

        Accepts the declared Notification / legacy ``request`` forms via
        :meth:`regimo_core.pid.PIDRequest.from_payload` (wrapping parse errors
        in :class:`ResolverError`) and the socket's plain ``pid_kind`` +
        ``known`` form.
        """
        if not isinstance(payload, dict):
            raise ResolverError(
                f"malformed socket-publication request: expected a mapping, "
                f"got {type(payload).__name__}")
        if "request" in payload or "kind" in payload \
                or "notification_id" in payload:
            try:
                request = PIDRequest.from_payload(payload)
            except Exception as exc:
                raise ResolverError(
                    f"malformed pid-request payload: {exc}") from exc
            sought = request.sought.strip().casefold()
            if sought not in SOUGHT_SCHEMES:
                raise ResolverError(
                    f"socket-publication serves {SOUGHT_SCHEMES} requests, "
                    f"not {request.sought!r} — refuse loudly, never "
                    f"half-serve")
            doi = _known_doi(request.known) or request.handle
            return self.resolve(doi)
        return self._resolve_socket_payload(payload)

    def _resolve_socket_payload(self,
                               payload: Dict[str, Any]) -> List[Statement]:
        pid_kind = str(payload.get("pid_kind") or "").strip().casefold()
        if pid_kind and pid_kind not in SOUGHT_SCHEMES:
            raise ResolverError(
                f"socket-publication serves {SOUGHT_SCHEMES} requests, "
                f"not {pid_kind!r} — refuse loudly, never half-serve")
        known = payload.get("known")
        if not isinstance(known, dict) or not known:
            raise ResolverError(
                "malformed socket-publication request: expected a non-empty "
                "'known' mapping (e.g. {\"doi\": ...})")
        doi = _known_doi(known)
        if not doi:
            raise ResolverError(
                f"malformed socket-publication request: 'known' carries no "
                f"doi (got keys {sorted(known)})")
        return self.resolve(doi)

    # -- steps ---------------------------------------------------------------------

    def _http(self) -> Transport:
        if self._transport is None:
            import httpx
            self._transport = httpx.Client(timeout=30.0,
                                           follow_redirects=True)
        return self._transport

    def _get_json(self, url: str, what: str) -> Any:
        try:
            response = self._http().get(url)
        except Exception as exc:
            raise ResolverError(
                f"{what}: transport error: {exc}") from exc
        status = getattr(response, "status_code", 200)
        if status == 404:
            raise ResolverError(
                f"{what}: not found (HTTP 404 at {url}) — no publication "
                f"knowledge to enrich (CF1-013: no fabricated answers)")
        if status >= 400:
            raise ResolverError(f"{what}: HTTP {status}")
        try:
            data = response.json()
        except Exception as exc:
            raise ResolverError(f"{what} is not JSON: {exc}") from exc
        if not isinstance(data, dict):
            raise ResolverError(f"{what} is not a JSON object")
        return data

    def _transform_linkml_map(self, source: Any, doi: str) -> Dict[str, Any]:
        """Run the declarative DOI → regimo map through the shared runner.

        The mapping rules live in ``schema/transformations/doi__to__regimo/``;
        this driver only fetches, verifies and wraps the result.
        """
        try:
            from regimo_core.socket import MapRunError, run_transformation
        except ImportError as exc:
            raise ResolverError(
                f"DOI linkml-map transformation unavailable: {exc}") from exc
        try:
            result = run_transformation(DOI_TRANSFORMATION, source,
                                        class_derivation="Publication")
        except MapRunError as exc:
            raise ResolverError(
                f"DataCite record for {doi} transformation failed: "
                f"{exc}") from exc
        if not isinstance(result, dict):
            raise ResolverError(
                f"DataCite record for {doi} transformation returned "
                f"{type(result).__name__} instead of a mapping")
        return result

    def _map_fields(self, source: Any) -> Dict[str, Any]:
        content: Dict[str, Any] = {}
        for slot, paths in self._mapping.fields.items():
            value = self._first_non_empty(source, paths)
            if value not in (None, ""):
                content[slot] = value
        return content

    @staticmethod
    def _first_non_empty(source: Any, paths: List[str]) -> Any:
        for path in paths:
            node = _get_path(source, path)
            if node not in (None, ""):
                return node
        return None

    def _verify_identifier(self, source: Any, doi: str) -> None:
        if not self._mapping.identifier_path:
            return
        recorded = _get_path(source, self._mapping.identifier_path)
        recorded = str(recorded).strip() if recorded is not None else ""
        if not recorded:
            raise ResolverError(
                f"{self._mapping.name} record for {doi} carries no "
                f"persistent identifier at {self._mapping.identifier_path!r}"
                f" — refusing to enrich a publication I cannot identify")
        if recorded.casefold() != doi.casefold():
            raise ResolverError(
                f"DOI mismatch: requested {doi!r} but the "
                f"{self._mapping.name} record identifies {recorded!r} — "
                f"this knowledge belongs to a different publication")


def _known_doi(known: Dict[str, Any]) -> str:
    """Extract a DOI (or DOI-bearing value) from a ``known`` mapping."""
    if not isinstance(known, dict):
        return ""
    for key in ("doi", "identifier_value"):
        value = known.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    identifier = known.get("identifier")
    if isinstance(identifier, dict) and \
            str(identifier.get("identifier_type") or "").strip().casefold() \
            == "doi":
        value = identifier.get("identifier_value")
        if isinstance(value, str) and value.strip():
            return value.strip()
    handle = known.get("handle")
    if isinstance(handle, str) and handle.strip():
        return handle.strip()
    return ""
